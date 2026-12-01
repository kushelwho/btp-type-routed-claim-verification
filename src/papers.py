"""Load, chunk, embed and search the six papers. Everything stays in memory (NumPy)."""

import hashlib
import re
import threading
import unicodedata
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pymupdf

from src.registry import short_name

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "data" / "papers"
CACHE_DIR = ROOT / "cache"

# a file is <id>.pdf, or any PDF whose name contains the keyword
TITLE_KEYWORDS = {
    "du": "Improving Factuality",
    "yang": "Minimizing Hallucinations",
    "toolmad": "Tool-MAD",
    "claimver": "ClaimVerAgents",
    "march": "MARCH",
    "gsar": "GSAR",
}

EMBED_MODEL = "BAAI/bge-small-en-v1.5"      # 512-token window, so whole chunks are embedded
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
# 300/60/0.7 meets both retrieval checks in docs/roadmap.md, Step 2. The Milvus check is stable
# for weights of 0.6 and up; the Kmax check depends on where chunk boundaries fall (rank 3 to 9
# for overlaps of 40 to 100).
CHUNK_TOKENS = 300
OVERLAP_TOKENS = 60
MIN_TAIL_TOKENS = 100                        # a shorter last chunk joins the one before it
TOP_K = 5                                    # the same for every checker
LEXICAL_WEIGHT = 0.7                         # share of BM25 in the final score

_lock = threading.RLock()                    # the tokenizer is not thread-safe
_model = None
_index = None


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    paper_id: str
    page: int
    text: str
    score: float = 0.0


# --- loading ---------------------------------------------------------------

def find_pdf(paper_id):
    exact = PAPERS_DIR / f"{paper_id}.pdf"
    if exact.exists():
        return exact
    def plain(s):
        return re.sub(r"[\s_]+", " ", s).lower()
    keyword = plain(TITLE_KEYWORDS[paper_id])
    matches = [p for p in sorted(PAPERS_DIR.glob("*.pdf")) if keyword in plain(p.stem)]
    if len(matches) != 1:
        raise FileNotFoundError(
            f"expected {exact.name} or one PDF named like '{TITLE_KEYWORDS[paper_id]}' "
            f"in {PAPERS_DIR}, found {len(matches)}")
    return matches[0]


def load_pages(paper_id):
    """Return [(page number, text)] without running headers and the reference list."""
    with pymupdf.open(find_pdf(paper_id)) as doc:
        pages = [[line.strip() for line in page.get_text().splitlines() if line.strip()]
                 for page in doc]

    def mask(line):
        return re.sub(r"\d+", "#", line)
    seen_on = Counter(m for lines in pages for m in {mask(x) for x in lines})
    headers = {m for m, count in seen_on.items()
               if count >= max(3, len(pages) / 2) and (len(m) >= 10 or m == "#")}

    result, in_references = [], False
    for number, lines in enumerate(pages, 1):
        kept = []
        for line in lines:
            if mask(line) in headers:
                continue
            if re.fullmatch(r"(\d+\.?\s*)?(references|bibliography)", line, re.I):
                in_references = True
            elif in_references and re.fullmatch(
                    r"A|Appendix.*|A\.?\s+[A-Z][\w –-]{3,50}", line):
                in_references = False           # appendices after the references are kept
            if not in_references:
                kept.append(line)
        text = unicodedata.normalize("NFKC", "\n".join(kept))
        text = re.sub(r"(\w)-\n(?=[a-z])", r"\1", text)      # re-join hyphenated words
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            result.append((number, text))
    return result


def chunk_paper(paper_id, count_tokens):
    """Split a paper into overlapping windows of about CHUNK_TOKENS tokens."""
    words, pages = [], []
    for page, text in load_pages(paper_id):
        for word in text.split():
            words.append(word)
            pages.append(page)
    # running token total, so a window's size is a subtraction
    total = np.concatenate([[0], np.cumsum([count_tokens(w) for w in words])])

    spans, start = [], 0
    while start < len(words):
        end = int(np.searchsorted(total, total[start] + CHUNK_TOKENS, side="right")) - 1
        end = max(end, start + 1)
        if total[-1] - total[end] < MIN_TAIL_TOKENS - OVERLAP_TOKENS:
            end = len(words)
        spans.append((start, end))
        if end == len(words):
            break
        back = int(np.searchsorted(total, total[end] - OVERLAP_TOKENS, side="left"))
        start = max(back, start + 1)

    chunks, on_page = [], Counter()
    for start, end in spans:
        page = pages[start]
        on_page[page] += 1
        chunks.append(Chunk(f"{paper_id}_p{page}_c{on_page[page]:02d}", paper_id, page,
                            " ".join(words[start:end])))
    return chunks


# --- index and search ------------------------------------------------------

def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def _embed(texts):
    return np.asarray(_get_model().encode(texts, normalize_embeddings=True,
                                          show_progress_bar=False), dtype=np.float32)


class Bm25:
    """Exact-term score. Cosine similarity alone ranks rare names and numbers ("Milvus",
    "Kmax = 2") too low, and those are most of what a fact check looks for."""

    K1, B = 1.2, 0.75

    def __init__(self, texts):
        docs = [Counter(self._terms(t)) for t in texts]
        doc_freq = Counter(term for d in docs for term in d)
        self.vocab = {term: i for i, term in enumerate(doc_freq)}
        self.tf = np.zeros((len(docs), len(self.vocab)), dtype=np.float32)
        for row, d in enumerate(docs):
            for term, n in d.items():
                self.tf[row, self.vocab[term]] = n
        df = np.array([doc_freq[t] for t in self.vocab])
        self.idf = np.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        length = self.tf.sum(axis=1, keepdims=True)
        self.length_norm = self.K1 * (1 - self.B + self.B * length / length.mean())

    @staticmethod
    def _terms(text):
        return re.findall(r"[a-z0-9]+(?:[.\-][a-z0-9]+)*", text.lower())

    def scores(self, query):
        cols = [self.vocab[t] for t in set(self._terms(query)) if t in self.vocab]
        tf = self.tf[:, cols]
        return (self.idf[cols] * tf * (self.K1 + 1) / (tf + self.length_norm)).sum(axis=1)


def _scale(scores):
    """Rescale to 0..1 so the two kinds of score can be added."""
    span = scores.max() - scores.min()
    return (scores - scores.min()) / span if span else np.zeros_like(scores)


def _build_index():
    tokenizer = _get_model().tokenizer
    counts = {}

    def count_tokens(word):
        if word not in counts:
            counts[word] = len(tokenizer.tokenize(word))
        return counts[word]

    chunks = [c for pid in TITLE_KEYWORDS for c in chunk_paper(pid, count_tokens)]
    digest = hashlib.sha256(
        "\n".join([EMBED_MODEL] + [c.chunk_id + c.text for c in chunks]).encode()
    ).hexdigest()[:16]
    path = CACHE_DIR / f"embeddings_{digest}.npy"
    if path.exists():
        vectors = np.load(path)
    else:
        vectors = _embed([c.text for c in chunks])
        CACHE_DIR.mkdir(exist_ok=True)
        np.save(path, vectors)
    return chunks, vectors, Bm25([c.text for c in chunks])


def index():
    global _index
    with _lock:
        if _index is None:
            _index = _build_index()
        return _index


def retrieve(query, k=TOP_K, paper_ids=None, exclude_paper_ids=None):
    """Top-k chunks by cosine similarity blended with BM25, optionally limited to or
    excluding papers."""
    with _lock:
        chunks, vectors, bm25 = index()
        query_vector = _embed([QUERY_PREFIX + query])[0]
    allowed = [i for i, c in enumerate(chunks)
               if (paper_ids is None or c.paper_id in paper_ids)
               and (exclude_paper_ids is None or c.paper_id not in exclude_paper_ids)]
    if not allowed:
        return []
    scores = ((1 - LEXICAL_WEIGHT) * _scale((vectors @ query_vector)[allowed])
              + LEXICAL_WEIGHT * _scale(bm25.scores(query)[allowed]))
    best = np.argsort(-scores, kind="stable")[:k]
    return [replace(chunks[allowed[i]], score=float(scores[i])) for i in best]


# --- helpers shared by the checks ------------------------------------------

def format_passages(chunks):
    return "\n\n".join(f"[{c.chunk_id}] (from {short_name(c.paper_id)}, page {c.page})\n{c.text}"
                       for c in chunks)


def evidence_ids(named, chunks):
    """Keep only IDs the model was really shown; if it named none, list everything it read."""
    shown = [c.chunk_id for c in chunks]
    named = {n.strip().strip("[]") for n in named}
    return [c for c in shown if c in named] or shown
