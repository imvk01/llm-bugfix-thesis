"""RQ4 failure sample: 100 failed C3 runs (20 per model, seed 42) for manual labelling.

    python3 src/failures.py

Writes results/failures/:
  cases.md    one section per case: reference fix, the model's final patch (both as diffs
              against the buggy code) and the last test output
  labels.csv  one row per case with an automatic hint; fill in `label` (codebook below) and `note`
Re-running keeps labels already filled in.
"""
import csv
import difflib
import json
import random
from pathlib import Path

from tasks import correct_code, load_tasks

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"
OUT = ROOT / "results" / "failures"
MODELS = ["qwen2.5-coder:1.5b", "qwen2.5-coder:3b", "qwen2.5-coder:7b", "claude-haiku-5-5", "gpt-5.4-mini-2026-03-17"]
PER_MODEL, CONFIG, SEED = 20, "C3", 42

CODEBOOK = """| Label | Meaning |
|---|---|
| NO_CHANGE | patch is (almost) identical to the buggy code |
| WRONG_LOCATION | edits code, but not where the bug is |
| WRONG_FIX | edits the buggy spot, but the change is wrong |
| PARTIAL | fixes the bug but breaks something else / fixes only part |
| REWRITE | rewrites the program (other algorithm) and it is wrong |
| CRASH | patch raises an error (syntax, name, index, ...) |
| TIMEOUT | patch is too slow or loops forever |
| FORMAT | no usable code: truncated, missing parts, wrong I/O format, extra output |
| OTHER | none of the above (explain in note) |"""


def diff(a, b):
    return "\n".join(difflib.unified_diff(a.splitlines(), b.splitlines(), "buggy", "fixed", n=1, lineterm="")) or "(no change)"


def hint(buggy, patch, feedback):
    norm = lambda s: [l.strip() for l in s.splitlines() if l.strip()]
    if norm(buggy) == norm(patch):
        return "NO_CHANGE"
    if "imeout" in feedback:
        return "TIMEOUT"
    if "Traceback" in feedback or "Error" in feedback:
        return "CRASH"
    if "no answer" in patch:
        return "FORMAT"
    ratio = difflib.SequenceMatcher(None, buggy, patch).ratio()
    return "REWRITE?" if ratio < 0.6 else ""


def main():
    assert hint("a = 1\n", " a = 1", "") == "NO_CHANGE" and hint("x", "y", "Timeout after 5s") == "TIMEOUT"
    tasks = {t["id"]: t for t in load_tasks(["quixbugs", "humanevalfix", "condefects"])}
    rng = random.Random(SEED)
    cases = []
    for m in MODELS:
        failed = sorted(f for f in RAW.glob(f"{m.replace(':', '_')}__{CONFIG}__*.json")
                        if not json.loads(f.read_text())["passed"])
        cases += [json.loads(f.read_text()) for f in rng.sample(failed, min(PER_MODEL, len(failed)))]

    OUT.mkdir(parents=True, exist_ok=True)
    labels_path = OUT / "labels.csv"
    old = {r["case"]: r for r in csv.DictReader(labels_path.open())} if labels_path.exists() else {}
    md = [f"# Failure cases ({len(cases)} failed {CONFIG} runs, {PER_MODEL} per model, seed {SEED})\n\n"
          f"Label each case in `labels.csv`.\n\n{CODEBOOK}\n"]
    rows = []
    for n, r in enumerate(cases, 1):
        case = f"F{n:03d}"
        t = tasks[r["task"]]
        h = hint(t["code"], r["patch"], r["feedback"])
        prev = old.get(case, {})
        rows.append({"case": case, "model": r["model"], "dataset": r["dataset"], "task": r["task"],
                     "rounds": r["rounds"], "auto_hint": h, "label": prev.get("label", ""), "note": prev.get("note", "")})
        md += [f"\n---\n\n## {case}: {r['task']} | {r['model']} | {r['rounds']} rounds | hint: {h or '-'}\n",
               "**Reference fix**\n```diff", diff(t["code"], correct_code(t)).rstrip(), "```",
               "**Model's final patch**\n```diff", diff(t["code"], r["patch"]).rstrip(), "```",
               "**Last test output**\n```", r["feedback"].strip()[-600:], "```"]
    (OUT / "cases.md").write_text("\n".join(md) + "\n")
    with labels_path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} cases -> {OUT.relative_to(ROOT)}/cases.md + labels.csv")


if __name__ == "__main__":
    main()
