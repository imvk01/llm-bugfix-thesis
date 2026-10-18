"""Smoke test: one QuixBugs bug -> local Ollama model -> patch -> pytest.
Usage: python3 smoke_test.py qwen2.5-coder:1.5b [program_name]
Works on a temporary copy, so the original QuixBugs folder is never modified."""
import json, re, shutil, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

QUIX = Path.home() / "Desktop/thesis/QuixBugs"
model = sys.argv[1]
prog = sys.argv[2] if len(sys.argv) > 2 else "gcd"

buggy = (QUIX / "python_programs" / f"{prog}.py").read_text()
prompt = ("The following Python function contains exactly one bug. "
          "Return the complete fixed function in a single ```python code block, nothing else.\n\n"
          f"```python\n{buggy}\n```")

t0 = time.time()
req = urllib.request.Request("http://localhost:11434/api/generate",
    data=json.dumps({"model": model, "prompt": prompt, "stream": False,
                     "options": {"temperature": 0, "num_predict": 1500}}).encode(),
    headers={"Content-Type": "application/json"})
resp = json.load(urllib.request.urlopen(req, timeout=600))
secs = time.time() - t0

m = re.search(r"```(?:python)?\n(.*?)```", resp["response"], re.S)
patch = m.group(1) if m else resp["response"]

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp) / "QuixBugs"
    shutil.copytree(QUIX, work, ignore=shutil.ignore_patterns(".git", "java_*", "*.class"))
    (work / "python_programs" / f"{prog}.py").write_text(patch)
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x",
                            f"python_testcases/test_{prog}.py"], cwd=work, capture_output=True, text=True, timeout=60)
        passed, detail = r.returncode == 0, (r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1]
    except subprocess.TimeoutExpired:  # e.g. generated patch loops forever
        passed, detail = False, "timeout (60s): patch probably loops forever"

print(f"model={model} program={prog} passed={passed} time={secs:.1f}s "
      f"tokens_in={resp.get('prompt_eval_count')} tokens_out={resp.get('eval_count')}")
if not passed:
    print("  ->", detail)
