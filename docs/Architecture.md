# Architecture: Type-Routed Claim Verification

This document describes how the system is built: the components, how data moves between them, what each one takes in and returns, and how the code is organised.

**Two design rules run through everything:**
1. **The model reads; code decides.** LLMs extract and answer questions about text. Counting, comparing, quantifier checks, verdicts and scores are plain Python.
2. **The checker is blind.** Any step that checks a fact against a paper sees only the question and that paper's passages, never the sentence that made the claim.

---

## 1. System at a Glance

```mermaid
flowchart TD
    PDF[Paper PDFs<br/>fixed paper set] --> ING[Ingestion<br/>parse, chunk, embed]
    ING --> KS[(Knowledge store<br/>Qdrant + paper registry)]

    subgraph GEN [Generation pipeline]
        PL[Planner<br/>outline + sub-questions] --> RE[Researcher<br/>retrieve evidence]
        RE --> SY[Synthesizer<br/>draft with citations]
    end

    KS --> RE
    SY --> CH[Checker<br/>route, check, count, verdict]
    KS --> CH
    CH --> RV[Reviser<br/>apply fixes]
    RV -- re-check, max 2 rounds --> CH
    RV --> OUT[Final report + check log]
    OUT -.-> EV[Evaluation harness<br/>planted errors, baselines, metrics]
```

### Layers

| Layer | What it does | Runs |
|---|---|---|
| **Ingestion** | Turns PDFs into searchable chunks + a paper registry | Once per paper set |
| **Generation** | Plans, retrieves and drafts the report | Per report |
| **Checker** | Verifies every claim in the draft | Per report, per revision round |
| **Revision** | Applies fixes, re-checks | Up to 2 rounds |
| **Evaluation** | Plants errors, runs baselines, computes metrics | Offline experiments |
| **Serving** | API, UI, containers | Always on |

---

## 2. Ingestion (offline)

| Step | What happens | Tool (example) |
|---|---|---|
| **Parse** | PDF → text with section headings and page numbers | PyMuPDF or GROBID |
| **Chunk** | Split by section, then into ~300–500-token chunks with small overlap. A chunk never crosses a section boundary | Python |
| **Embed** | Each chunk → dense vector | sentence-transformers |
| **Store** | Vector + metadata into one Qdrant collection | Qdrant |
| **Register** | One entry per paper in the paper registry | JSON file |

### Chunk metadata (stored with every vector)

```json
{
  "chunk_id": "march_s3_p5_c02",
  "paper_id": "march",
  "section": "2.3 MARCH Implementation",
  "page": 5,
  "text": "..."
}
```

Every retrieval can be **filtered by `paper_id`**. This is what makes per-paper checking and "search only the uncited papers" possible.

### Paper registry

```json
{
  "paper_id": "march",
  "title": "MARCH: Multi-Agent Reinforced Self-Check for LLM Hallucination",
  "aliases": ["MARCH"],
  "year": 2026,
  "categories": ["framework", "multi-agent", "hallucination"]
}
```

The registry is how the checker works out which papers "the five frameworks" refers to: it matches the claim's wording against titles, aliases and categories.

---

## 3. Generation Pipeline

Built as a **LangGraph** graph. Every node reads from and writes to one shared state object.

| Node | Input | Output | Type |
|---|---|---|---|
| **Planner** | User topic | Outline + sub-questions per section | LLM |
| **Researcher** | Sub-questions | Top-k chunks per sub-question | Retrieval (code) |
| **Synthesizer** | Outline + chunks | Draft report; every factual sentence carries citations (`[march]`, `[gsar]`) | LLM |
| **Checker** | Draft + knowledge store | One verdict per claim | Subgraph (Section 4) |
| **Reviser** | Draft + verdicts | Revised draft | LLM + templates |

### Shared state

```python
class PipelineState(TypedDict):
    topic: str
    outline: list[Section]
    evidence: dict[str, list[Chunk]]   # sub-question -> chunks
    draft: str
    claims: list[Claim]
    verdicts: list[Verdict]
    revision_round: int                # stops at 2
    check_log: list[Verdict]           # every verdict from every round
```

### Edges

```
Planner → Researcher → Synthesizer → Checker → Reviser
Reviser → Checker        if revision_round < 2 and any verdict needs fixing
Reviser → END            otherwise
```

---

## 4. The Checker

```mermaid
flowchart TD
    SP[Claim splitter<br/>sentences to claims] --> RT{Router}
    RT -- signposting --> SKIP[Skipped]

    RT -- direct --> D1[Cited paper<br/>NLI + LLM check]
    D1 -- fails --> D2[Other papers<br/>misattribution]

    RT -- cross-paper --> C1[Resolve set<br/>which papers]
    C1 --> C2[Blind checks<br/>yes / no / unknown per paper]
    C2 --> C3[Count in code<br/>range + quantifier wording]

    RT -- open-ended --> O1[Uncited papers<br/>retrieve passages]
    O1 --> O2[Counterexample<br/>NLI + LLM check]

    RT -- interpretation --> I1[Contradiction search]
    I1 --> I2[Inference label<br/>if nothing found]

    D1 --> V[Verdict + evidence + fix]
    D2 --> V
    C3 --> V
    O2 --> V
    I2 --> V
    SKIP --> V
```

### 4.1 Claim splitter

| | |
|---|---|
| **Input** | Draft report |
| **Output** | List of claims, each with its sentence, citations and position |
| **How** | LLM splits each sentence into atomic claims; citations are carried over by code |
| **Rule** | A sentence that mixes a fact and an interpretation is split into two claims |

### 4.2 Router

| | |
|---|---|
| **Input** | One claim |
| **Output** | Claim type + confidence |
| **Types** | Direct · Cross-paper · Open-ended · Interpretation · Signposting |
| **How** | LLM classifier with few-shot examples; a keyword pre-check flags quantifiers ("all", "three of", "most", "unlike", "consistently") |
| **Safety rule** | If confidence is low, route up to the stronger check: cross-paper > direct > interpretation > signposting |

**Open-ended** means a sweeping claim with no fixed set of papers ("unlike prior work", "no existing system"). Sweeping claims over a **known** set ("all five frameworks") go to cross-paper counting instead.

### 4.3 Direct path

1. **Cited paper:** retrieve top-k chunks filtered to the cited `paper_id`. An NLI model scores entail / contradict / neutral; an LLM judge confirms borderline cases.
2. **Misattribution:** if not supported, run the same check on every other paper. If one supports it → `MISATTRIBUTED`, with the correct paper named.

### 4.4 Cross-paper path

**Step 1: Resolve set.** Match the claim against the paper registry to get the list of papers it covers.

**Step 2: Extract predicate and quantifier.** An LLM turns the claim into:

```json
{
  "predicate_question": "Does {paper} put an explicit cap on retry, replan or debate rounds?",
  "quantifier": "exactly",
  "claimed_count": 3
}
```

**Step 3: Blind per-paper checks.** For each paper, the checker gets **only** the filled-in question and that paper's chunks. It returns `yes`, `no` or `unknown`, plus the chunk IDs it used. It never sees the original sentence or the claimed count.

**Step 4: Count in code.**

```python
lo, hi = count_range(answers)              # unknowns become a range
fits = [holds(k, n) for k in range(lo, hi + 1)]
```

- all fit → `SUPPORTED`
- none fit → `REFUTED`, or `OVERSTATED` if only the quantifier word is wrong
- some fit → `UNRESOLVED`, with the unclear papers named

**Step 5: Fix.** A template builds the corrected sentence from the true count and the list of supporting papers.

### 4.5 Open-ended path

1. Retrieve chunks from papers the claim **did not cite**, using the claim's predicate as the query.
2. NLI looks for contradiction; an LLM confirms any hit.
3. Confirmed counterexample → `REFUTED`, with the breaking passage attached. None found → `SUPPORTED (no counterexample found)`.

### 4.6 Interpretation path

Search all papers for evidence that contradicts the interpretation. If none is found, the verdict is `INFERENCE`: the claim isn't proven, but nothing in the papers contradicts it.

### 4.7 Verdict

```python
class Verdict(BaseModel):
    claim_id: str
    claim_text: str
    claim_type: Literal["direct", "cross-paper", "open-ended",
                        "interpretation", "signposting"]
    route_confidence: float
    verdict: Literal["SUPPORTED", "REFUTED", "OVERSTATED", "MISATTRIBUTED",
                     "UNRESOLVED", "INFERENCE", "SKIPPED"]
    paper_set: list[str] | None          # cross-paper only
    per_paper: dict[str, str] | None     # paper_id -> yes / no / unknown
    count_range: tuple[int, int] | None
    evidence: list[str]                  # chunk IDs
    fix: str | None                      # suggested corrected sentence
    round: int
```

**Every verdict must carry evidence chunk IDs**, except `SKIPPED`. A verdict without evidence is treated as a bug.

---

## 5. Revision Loop

| Verdict | Reviser action |
|---|---|
| `SUPPORTED`, `SKIPPED` | Keep |
| `INFERENCE` | Keep, phrased as interpretation ("this suggests…") |
| `REFUTED` with a fix | Replace with the template fix |
| `REFUTED` without a fix | Remove the sentence, or rewrite it from the evidence |
| `OVERSTATED` | Replace the quantifier word with one that fits the count |
| `MISATTRIBUTED` | Swap the citation to the correct paper |
| `UNRESOLVED` | Hedge ("at least two of the five…") or remove |

After revising, the changed sentences go back through the checker. The loop stops when nothing needs fixing or after **2 rounds**. Anything still unresolved is flagged in the final check log rather than hidden.

---

## 6. Evaluation Harness (offline)

| Component | What it does |
|---|---|
| **Clean report set** | Reports verified by hand to contain no errors |
| **Error planter** | Inserts known errors at known positions: changed number, swapped citation, quantifier inflation, miscount, false contrast, reversed trend, false universal, fabricated detail. Saves an answer key |
| **Checker runner** | Runs any checker on any report with identical inputs |
| **Checkers** | Standard checker, long-context checker, + claim-type routing, + counting in code, full system, and re-built ClaimVerAgents-, RAGAS- and GSAR-style checkers |
| **Scorer** | Matches flagged claims against the answer key and computes metrics per error type |
| **Stats** | McNemar test / bootstrap 95% CIs across checkers on the same reports |

All checkers implement one interface, so swapping them changes nothing else:

```python
class BaseChecker(Protocol):
    def check(self, report: str, store: KnowledgeStore) -> list[Verdict]: ...
```

---

## 7. Serving and Deployment

### API (FastAPI)

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/papers/ingest` | Ingest a paper set |
| `POST` | `/reports` | Generate a report on a topic (runs the full pipeline) |
| `GET` | `/reports/{id}` | Final report |
| `GET` | `/reports/{id}/checks` | Check log with verdicts and evidence |
| `POST` | `/check` | Check any pasted text against the paper set |
| `POST` | `/eval/run` | Run an evaluation experiment |

### UI (Streamlit)

- Report view with every sentence coloured by verdict
- Click a sentence to see its type, per-paper answers, count range, evidence passages and fix
- Evaluation dashboard: recall and false-alarm rate per checker, per error type

### Containers (Docker Compose)

| Service | Contains |
|---|---|
| `api` | FastAPI, LangGraph pipeline, checker, NLI model, embedding model |
| `qdrant` | Vector store |
| `ui` | Streamlit |

---

## 8. Folder Structure

```
btp-1/
├── ingestion/
│   ├── parse.py            # PDF → sections
│   ├── chunk.py            # section-aware chunking
│   ├── embed.py            # embeddings + Qdrant upload
│   └── registry.json       # paper registry
├── pipeline/
│   ├── graph.py            # LangGraph wiring
│   ├── state.py            # PipelineState
│   ├── planner.py
│   ├── researcher.py
│   ├── synthesizer.py
│   └── reviser.py
├── checker/
│   ├── splitter.py         # claim splitter
│   ├── router.py           # claim types + route-up rule
│   ├── direct.py           # cited-paper check + misattribution
│   ├── cross_paper.py      # set resolution, predicate extraction, blind checks
│   ├── counting.py         # count ranges, quantifier table, verdict rules (pure Python)
│   ├── open_ended.py       # counterexample search
│   ├── interpretation.py   # contradiction search
│   ├── fixes.py            # correction templates
│   └── schemas.py          # Claim, Verdict
├── evaluation/
│   ├── planter.py          # error planting + answer keys
│   ├── baselines/          # standard, long-context, ClaimVerAgents-, RAGAS-, GSAR-style
│   ├── runner.py
│   ├── metrics.py
│   └── stats.py
├── api/main.py             # FastAPI
├── ui/app.py               # Streamlit
├── prompts/                # one file per prompt, versioned
├── tests/                  # counting.py fully unit-tested
└── docker-compose.yml
```

---

## 9. Engineering Rules

| Rule | Why |
|---|---|
| **Counting, quantifier checks and verdict rules live only in `counting.py`, with full unit tests** | The novelty claim is that this logic is exact; tests prove it |
| **Per-paper checks never receive the original sentence** | Keeps the checker blind; enforced by the function signature, not just the prompt |
| **Temperature 0, fixed seeds, LLM responses cached by input hash** | Re-runs give identical results; experiments are cheap to repeat |
| **Prompts stored as versioned files** | Every result can be traced to the exact prompt used |
| **Every verdict carries evidence chunk IDs** | Every decision can be audited in the UI and the report |
| **All checkers share one interface** | Baselines and ablations differ only in the checker, nothing else |
