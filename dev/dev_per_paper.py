"""Dev only: measure the blind per-paper check on two practice properties that are not in
the test set. Not used by run.py or score.py.

    python dev/dev_per_paper.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.checks import cross_paper  # noqa: E402
from src.registry import Property  # noqa: E402

PRACTICE = {
    "eval_gsm8k": Property(
        "Does {paper} report results on the GSM8K dataset?",
        "GSM8K appears in the paper's own experiments.",
    ),
    "uses_llama": Property(
        "Do {paper}'s own method or experiments run a Llama-family model?",
        "A Llama-family model (Llama, Llama 2/3, Meta-Llama) is run as part of the paper's own "
        "method or experiments. Models used only as baselines, or merely mentioned, do not count.",
    ),
}
EXPECTED = {
    "eval_gsm8k": {"du": "yes", "yang": "yes", "toolmad": "no",
                   "claimver": "no", "march": "no", "gsar": "no"},
    "uses_llama": {"du": "no", "yang": "yes", "toolmad": "yes",
                   "claimver": "no", "march": "yes", "gsar": "no"},
}


def main():
    # the check looks properties up by ID, so give it the practice ones instead of the catalogue
    cross_paper.properties = lambda: PRACTICE
    correct = total = 0
    for prop, expected in EXPECTED.items():
        for paper, want in expected.items():
            got, evidence = cross_paper.ask_paper(prop, paper)
            total += 1
            correct += got == want
            print(f"{'ok   ' if got == want else 'WRONG'} {prop:<11} {paper:<9} "
                  f"got {got:<8} expected {want:<4} {', '.join(evidence)}")
    print(f"accuracy: {correct}/{total}")


if __name__ == "__main__":
    main()
