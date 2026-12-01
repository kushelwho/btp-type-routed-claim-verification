"""Run a checker on all 60 claims and write results/<checker>.json.

    python run.py full_system
    python run.py standard_checker
    python run.py debate_style                   # or toolmad_style, claimver_style, gsar_style
    python run.py all
    python run.py full_system --ids C04 D17      # try a few claims, print only
"""

import argparse
import json
import sys
import time
from pathlib import Path

from src import full_system, llm, standard_checker
from src.baselines import claimver_style, debate_style, gsar_style, toolmad_style
from src.registry import load_claims

RESULTS = Path(__file__).resolve().parent / "results"
CHECKERS = {
    "full_system": full_system.check,
    "standard_checker": standard_checker.check,
    "debate_style": debate_style.check,
    "toolmad_style": toolmad_style.check,
    "claimver_style": claimver_style.check,
    "gsar_style": gsar_style.check,
}
FIELDS = ["id", "verdict", "predicted_type", "per_paper", "count_range",
          "correct_paper", "fix", "evidence"]
EXPECTED_CLAIMS = 60


def run_claims(name, claims):
    """Return (results, traces, errors). A failed claim gets a null verdict, never a guess."""
    results, traces, errors = [], [], []
    for i, claim in enumerate(claims, 1):
        try:
            out = CHECKERS[name](claim)
        except llm.LLMError as exc:
            out = {"verdict": None, "trace": {"error": str(exc)}}
            errors.append(claim.id)
            print(f"  ERROR on {claim.id}: {exc}")
        out["id"] = claim.id
        results.append({f: out.get(f) for f in FIELDS})
        traces.append({"id": claim.id, **out["trace"]})
        print(f"[{name}] {i}/{len(claims)} {claim.id} {out['verdict']}", flush=True)
    return results, traces, errors


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def run_all_claims(name, allow_errors):
    claims = load_claims()
    if len(claims) != EXPECTED_CLAIMS:
        sys.exit(f"expected {EXPECTED_CLAIMS} claims, found {len(claims)}")
    run_id = f"{name}-{time.strftime('%Y%m%dT%H%M%S')}"
    llm.run_label.update(run_id=run_id, checker=name)
    start = time.perf_counter()
    results, traces, errors = run_claims(name, claims)

    if errors and not allow_errors:
        print(f"\n{len(errors)} claim(s) failed: {', '.join(errors)}. Nothing was written. Run again "
              f"(finished calls are cached), or pass --allow-errors to record null verdicts.")
        return False
    RESULTS.mkdir(exist_ok=True)
    write_json(RESULTS / f"{name}.json", results)
    write_json(RESULTS / f"{name}_trace.json", {
        "run_id": run_id, "model": llm.model_name(), "errors": errors,
        "wall_seconds": round(time.perf_counter() - start, 1), "claims": traces,
    })
    print(f"wrote results/{name}.json ({len(results)} entries)")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("checker", choices=[*CHECKERS, "all"])
    parser.add_argument("--ids", nargs="+", help="only these claims; prints, writes no results")
    parser.add_argument("--allow-errors", action="store_true",
                        help="write results even if some claims failed (null verdicts)")
    args = parser.parse_args()
    names = list(CHECKERS) if args.checker == "all" else [args.checker]

    if args.ids:
        wanted = [c for c in load_claims() if c.id in args.ids]
        for name in names:
            results, traces, _ = run_claims(name, wanted)
            for result, trace in zip(results, traces):
                print(json.dumps({**result, "trace": trace}, indent=1, ensure_ascii=False))
        return
    if not all([run_all_claims(name, args.allow_errors) for name in names]):
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except llm.LLMUnavailable as exc:
        sys.exit(f"stopped: {exc}\nFinished calls are cached, so running again continues from here.")
