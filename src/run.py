"""Run the experiment: models x configs x tasks.

Configs:
    C0  baseline        buggy code only, one attempt
    C1  + context       C0 + input/output examples
    C2  + feedback      C0 + up to MAX_ROUNDS attempts, failing test output fed back
    C3  combined        C1 + C2

Every run is cached in results/raw/, so re-running skips finished work
and an interrupted run continues where it stopped.

Examples:
    python3 src/run.py --models qwen2.5-coder:1.5b --configs C0 --limit 5
    python3 src/run.py                     # everything
    python3 src/run.py --summary-only      # rebuild results/summary.csv
"""
import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from tasks import load_tasks, run_tests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"
SUMMARY = ROOT / "results" / "summary.csv"

MODELS = ["qwen2.5-coder:1.5b", "qwen2.5-coder:3b", "qwen2.5-coder:7b"]
CONFIGS = ["C0", "C1", "C2", "C3"]
MAX_ROUNDS = 3
OPTIONS = {"temperature": 0, "seed": 42, "num_predict": 1500, "num_ctx": 4096}

PROMPT = """The following Python code contains exactly one bug. Fix it.
Return the complete fixed code in a single ```python code block and nothing else.

```python
{code}
```
"""
CONTEXT = "\nThe correct code must satisfy these examples:\n```python\n{examples}\n```\n"
FEEDBACK = """Your fix is still wrong. Running the tests gave:
```
{feedback}
```
Return the complete corrected code in a single ```python code block and nothing else.
"""


def chat(model, messages):
    if model.startswith("claude-"):
        return _chat_anthropic(model, messages)
    if model.startswith("gpt-"):
        return _chat_openai(model, messages)
    req = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps({"model": model, "messages": messages, "stream": False, "options": OPTIONS}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=900))
    except urllib.error.HTTPError as e:
        err = e.read().decode(errors="replace")
        if "repeat limit" not in err:
            raise  # Ollama down / out of memory: stop instead of recording a fake failure
        # the model got stuck repeating itself: a failed attempt, not a crash
        return f"(no answer: Ollama aborted the generation: {err})", 0, 0
    return r["message"]["content"], r.get("prompt_eval_count", 0), r.get("eval_count", 0)


# API models: keys come from ANTHROPIC_API_KEY / OPENAI_API_KEY. Sampling stays at the API default
# because these models reject temperature/seed; the SDKs retry 429/5xx, other errors stop the run.
def _chat_anthropic(model, messages):
    import anthropic
    r = anthropic.Anthropic(max_retries=8).messages.create(
        model=model, max_tokens=OPTIONS["num_predict"], messages=messages,
        thinking={"type": "disabled"})  # plain answers, like the local models
    text = "".join(b.text for b in r.content if b.type == "text")
    if r.stop_reason == "refusal":
        text = f"(no answer: refused) {text}"
    return text, r.usage.input_tokens, r.usage.output_tokens


def _chat_openai(model, messages):
    import openai
    r = openai.OpenAI(max_retries=8).chat.completions.create(
        model=model, messages=messages, max_completion_tokens=4000)  # room for hidden reasoning tokens
    return r.choices[0].message.content or "", r.usage.prompt_tokens, r.usage.completion_tokens


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    return max(blocks, key=len) if blocks else text


def run_one(model, config, task):
    prompt = PROMPT.format(code=task["code"])
    if config in ("C1", "C3") and task["examples"]:
        prompt += CONTEXT.format(examples=task["examples"])
    messages = [{"role": "user", "content": prompt}]
    rounds = MAX_ROUNDS if config in ("C2", "C3") else 1

    tok_in = tok_out = 0
    t0 = time.time()
    for rnd in range(1, rounds + 1):
        answer, i, o = chat(model, messages)
        tok_in, tok_out = tok_in + i, tok_out + o
        patch = extract_code(answer)
        passed, feedback = run_tests(task, patch)
        if passed:
            break
        messages += [{"role": "assistant", "content": answer},
                     {"role": "user", "content": FEEDBACK.format(feedback=feedback[-1000:])}]

    return {"task": task["id"], "dataset": task["dataset"], "model": model, "config": config,
            "passed": passed, "rounds": rnd, "tokens_in": tok_in, "tokens_out": tok_out,
            "seconds": round(time.time() - t0, 1), "bug_type": task["meta"].get("bug_type", ""),
            "feedback": "" if passed else feedback[-500:], "patch": patch, "messages": messages}


def write_summary():
    rows = [json.loads(f.read_text()) for f in sorted(RAW.glob("*.json"))]
    cols = ["task", "dataset", "model", "config", "passed", "rounds", "tokens_in", "tokens_out", "seconds", "bug_type", "feedback"]
    with SUMMARY.open("w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"\n{len(rows)} runs -> {SUMMARY.relative_to(ROOT)}")
    groups = {}
    for r in rows:
        groups.setdefault((r["model"], r["config"]), []).append(r["passed"])
    for (m, c), v in sorted(groups.items()):
        print(f"  {m:22} {c}  {sum(v):4}/{len(v):<4} = {100 * sum(v) / len(v):5.1f}%")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--configs", nargs="+", default=CONFIGS, choices=CONFIGS)
    ap.add_argument("--datasets", nargs="+", default=["quixbugs", "humanevalfix", "condefects"])
    ap.add_argument("--limit", type=int, help="only the first N tasks per dataset (for quick tests)")
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args()

    if not a.summary_only:
        RAW.mkdir(parents=True, exist_ok=True)
        tasks = [t for d in a.datasets for t in load_tasks([d])[:a.limit]]
        for model in a.models:  # model in the outer loop: Ollama keeps one model in RAM
            for config in a.configs:
                for n, task in enumerate(tasks, 1):
                    out = RAW / f"{model.replace(':', '_')}__{config}__{task['id'].replace('/', '_')}.json"
                    if out.exists():
                        continue
                    res = run_one(model, config, task)
                    out.write_text(json.dumps(res, indent=1))
                    print(f"[{model} {config} {n}/{len(tasks)}] {task['id']:28} "
                          f"{'PASS' if res['passed'] else 'fail'}  rounds={res['rounds']} {res['seconds']}s")
    write_summary()


if __name__ == "__main__":
    main()
