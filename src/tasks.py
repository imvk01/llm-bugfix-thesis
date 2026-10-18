"""Benchmark tasks (QuixBugs + HumanEvalFix + RunBugRun + ConDefects) and their test runners.

Each task is a dict:
    id        unique id, e.g. "quixbugs/gcd" or "humanevalfix/Python/0"
    dataset   "quixbugs" | "humanevalfix" | "runbugrun" | "condefects"
    code      the buggy code shown to the model
    examples  a few input -> output examples (extra context for C1/C3), may be ""
    meta      dataset-specific fields used by the test runner

run_tests(task, code) -> (passed: bool, feedback: str)

Self-check: `python3 src/tasks.py` verifies that every correct solution passes
and every buggy version fails.
`python3 src/tasks.py --sample-runbugrun` builds data/runbugrun_ids.txt (once, ~1 h; needs the full
database restored from runbugrun.sql.lrz -- the shipped runbugrun.db holds only the 5,000 sampled bugs).
`python3 src/tasks.py --sample-condefects PATH/Test.zip` builds data/condefects_ids.txt and extracts
only the needed test cases into data/ConDefects/Test (once, ~10 min).
"""
import json
import random
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from contextlib import closing
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
QUIX = DATA / "QuixBugs"
HEF = DATA / "humanevalfix_python.jsonl"
RBR = DATA / "RunBugRun" / "runbugrun.db"
RBR_IDS = DATA / "runbugrun_ids.txt"
TIMEOUT = 60  # seconds; a generated patch may loop forever
RBR_TIMEOUT = 5  # per stdin/stdout test; AtCoder/AIZU limits are ~2 s
CD = DATA / "ConDefects"
CD_IDS = DATA / "condefects_ids.txt"
CD_MAX_TEST_BYTES = 20_000_000  # ponytail: skips problems with huge tests (all py problems = 38 GB); biases toward easier problems


def _run(cmd, cwd):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT)
        return r.returncode == 0, (r.stdout + r.stderr)[-1500:]
    except subprocess.TimeoutExpired:
        return False, f"Timeout after {TIMEOUT}s (the code probably loops forever)"


# ---------- QuixBugs ----------

def _quix_tasks():
    tasks = []
    for f in sorted((QUIX / "python_programs").glob("*.py")):
        name = f.stem
        if not (QUIX / "python_testcases" / f"test_{name}.py").exists():
            continue  # helper files (node.py, *_test.py)
        examples = ""
        js = QUIX / "json_testcases" / f"{name}.json"
        if js.exists():
            cases = [json.loads(line) for line in js.read_text().splitlines()[:3] if line.strip()]
            examples = "\n".join(f"{name}(*{inp!r}) == {out!r}" for inp, out in cases)
        tasks.append({"id": f"quixbugs/{name}", "dataset": "quixbugs", "code": f.read_text(),
                      "examples": examples, "meta": {"name": name}})
    return tasks


def _quix_test(task, code):
    name = task["meta"]["name"]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "QuixBugs"
        shutil.copytree(QUIX, work, ignore=shutil.ignore_patterns(".git", "java_*", "correct_java_programs", "*.class"))
        (work / "python_programs" / f"{name}.py").write_text(code)
        return _run([sys.executable, "-m", "pytest", "-q", "-x", "--tb=short", "-p", "no:cacheprovider",
                     f"python_testcases/test_{name}.py"], work)


# ---------- HumanEvalFix ----------

def _hef_tasks():
    tasks = []
    for line in HEF.read_text().splitlines():
        r = json.loads(line)
        decl, entry = r["declaration"], r["entry_point"]
        # everything before the target function (imports, helper functions) is not part of the bug
        prefix = decl[:decl.rfind(f"def {entry}")]
        tasks.append({"id": f"humanevalfix/{r['task_id']}", "dataset": "humanevalfix",
                      "code": decl + r["buggy_solution"], "examples": r["example_test"].strip(),
                      "meta": {"prefix": prefix, "test": r["test"], "entry": entry,
                               "correct": decl + r["canonical_solution"], "bug_type": r["bug_type"]}})
    return tasks


def _hef_test(task, code):
    m = task["meta"]
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "solution.py"
        f.write_text(f"{m['prefix']}\n{code}\n\n{m['test']}\ncheck({m['entry']})\n")
        return _run([sys.executable, str(f)], tmp)


# ---------- RunBugRun (stdin/stdout programs, CodeNet) ----------

def _query(sql, args=()):
    with closing(sqlite3.connect(f"file:{RBR}?mode=ro", uri=True)) as db:  # closing: one leaked fd per call crashed a 2 h run
        return db.execute(sql, args).fetchall()


def _rbr_tasks(ids=None):
    ids = ids or [int(x) for x in RBR_IDS.read_text().split()]
    tasks = []
    for i in ids:
        (pid, buggy, fixed, desc), = _query(
            "select b.problem_id, b.buggy_code, b.fixed_code, p.text from bugs b "
            "left join problems p using(problem_id) where b.id=?", (i,))
        ex = _query("select input, output from tests where problem_id=? and active=1 "
                    "and length(input) < 300 and length(output) < 300 order by test_id limit 2", (pid,))
        # ponytail: description cut at 1500 chars to fit num_ctx 4096
        examples = f"# Task description\n{(desc or '').strip()[:1500]}\n" + "".join(
            f"\n# Example\nInput:\n{a.strip()}\nOutput:\n{b.strip()}\n" for a, b in ex)
        tasks.append({"id": f"runbugrun/{i}", "dataset": "runbugrun", "code": buggy, "examples": examples,
                      "meta": {"problem": pid, "correct": fixed}})
    return tasks


def _same(out, expected):
    """Judge-style: compare whitespace-separated tokens; numbers may differ by 1e-6 (abs or rel)."""
    a, b = out.split(), expected.split()
    if a == b:
        return True
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x != y:
            try:
                fx, fy = float(x), float(y)
            except ValueError:
                return False
            if abs(fx - fy) > 1e-6 * max(1.0, abs(fy)):
                return False
    return True


def _rbr_test(task, code):
    return _stdio_test(code, _query("select input, output from tests where problem_id=? and active=1 "
                                    "order by test_id", (task["meta"]["problem"],)))


def _stdio_test(code, tests):
    """Run code on each (stdin, expected stdout) pair, stop at the first failure."""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "main.py"
        f.write_text(code)
        for n, (inp, exp) in enumerate(tests, 1):
            try:
                r = subprocess.run([sys.executable, "-I", str(f)], cwd=tmp, input=inp or "",
                                   capture_output=True, text=True, timeout=RBR_TIMEOUT)
            except subprocess.TimeoutExpired:
                return False, f"Test {n}/{len(tests)}: timeout after {RBR_TIMEOUT}s\nInput:\n{(inp or '')[:200]}"
            if r.returncode != 0 or not _same(r.stdout, exp or ""):
                # sized to fit run.py's feedback[-1000:] cut, so the header and input survive
                return False, (f"Test {n}/{len(tests)} failed.\nInput:\n{(inp or '')[:200]}\nExpected output:\n"
                               f"{(exp or '')[:200]}\nYour output:\n{r.stdout[:200]}\n{r.stderr[-300:]}")
    return True, f"all {len(tests)} tests passed"


def sample_runbugrun(n=5000, seed=42):
    """Shuffle single-hunk Python test-split bugs, keep the first n where buggy fails and fixed passes.
    Each check is appended to data/runbugrun_checked.tsv, so an interrupted run resumes."""
    from concurrent.futures import ThreadPoolExecutor
    ids = [r[0] for r in _query(
        "select id from bugs where language=5 and split=2 and active=1 and hunk_count=1 order by id")]
    random.Random(seed).shuffle(ids)
    log = DATA / "runbugrun_checked.tsv"
    done = dict(map(int, l.split("\t")) for l in log.read_text().splitlines()) if log.exists() else {}

    def check(i):
        t, = _rbr_tasks([i])
        return int(not run_tests(t, t["code"])[0] and run_tests(t, t["meta"]["correct"])[0])

    todo = [i for i in ids if i not in done]
    with log.open("a") as fh, ThreadPoolExecutor(6) as ex:
        for k, (i, ok) in enumerate(zip(todo, ex.map(check, todo)), 1):
            done[i] = ok
            fh.write(f"{i}\t{ok}\n"); fh.flush()
            if k % 200 == 0:
                print(f"{len(done)}/{len(ids)} checked, {sum(done.values())} valid", flush=True)
            if sum(done.get(j, 0) for j in ids[:ids.index(i) + 1]) >= n:
                ex.shutdown(cancel_futures=True)
                break
    keep = [i for i in ids if done.get(i)][:n]
    RBR_IDS.write_text("\n".join(map(str, keep)) + "\n")
    print(f"{sum(done.values())}/{len(done)} checked valid; kept {len(keep)} -> {RBR_IDS.relative_to(DATA.parent)}")


# ---------- ConDefects (AtCoder Python, Oct 2021 - Jun 2024, post-dates most training data) ----------

def _cd_testdir(problem):  # abc221_f -> Test/abc221/F, falling back to Test/abc221/Ex like the official RunTest.py
    contest, letter = problem.split("_")
    d = CD / "Test" / contest / letter.upper()
    return d if d.exists() else CD / "Test" / contest / "Ex"


def _cd_tasks(ids=None):
    ids = ids or CD_IDS.read_text().split()
    tasks = []
    for i in ids:  # i = "abc221_f/40898300"
        problem, sub = i.split("/")
        d = CD / "Code" / problem / "Python" / sub
        tests = sorted(_cd_testdir(problem).glob("in/*.txt"))
        # sample names vary (example_00, 00_sample_00, sample_01); else the first small tests, like RunBugRun
        ex = ([f for f in tests if "ample" in f.name] or [f for f in tests if f.stat().st_size < 300])[:2]
        examples = "".join(f"\n# Example\nInput:\n{f.read_text().strip()}\nOutput:\n"
                           f"{(f.parent.parent / 'out' / f.name).read_text().strip()}\n" for f in ex)
        tasks.append({"id": f"condefects/{i}", "dataset": "condefects", "code": (d / "faultyVersion.py").read_text(),
                      "examples": examples, "meta": {"problem": problem, "correct": (d / "correctVersion.py").read_text(),
                                                     "fault_line": int((d / "faultLocation.txt").read_text().split()[0])}})
    return tasks


def _cd_test(task, code):
    d = _cd_testdir(task["meta"]["problem"])
    tests = [(f.read_text(), (d / "out" / f.name).read_text())
             for f in sorted((d / "in").glob("*.txt")) if (d / "out" / f.name).exists()]
    return _stdio_test(code, tests)


def sample_condefects(zip_path, n=400, seed=42, spare=1.3):
    """Shuffle Python bugs whose tests fit CD_MAX_TEST_BYTES, extract tests for the first n*spare,
    keep the first n where buggy fails and correct passes."""
    from concurrent.futures import ThreadPoolExecutor
    z = zipfile.ZipFile(zip_path)
    size = {}
    for m in z.infolist():
        p = m.filename.split("/")
        if len(p) >= 5 and not m.is_dir():
            size[(p[1], p[2])] = size.get((p[1], p[2]), 0) + m.file_size
    def key(problem):
        c, l = problem.split("_")
        return (c, l.upper()) if (c, l.upper()) in size else (c, "Ex")
    ids = sorted(f"{d.parent.parent.name}/{d.name}" for d in (CD / "Code").glob("*/Python/*"))
    ids = [i for i in ids if 0 < size.get(key(i.split("/")[0]), 0) <= CD_MAX_TEST_BYTES]
    random.Random(seed).shuffle(ids)
    cand = ids[:int(n * spare)]
    dirs = {"Test/%s/%s/" % key(i.split("/")[0]) for i in cand}
    members = [m for m in z.infolist() if any(m.filename.startswith(d) for d in dirs)]
    print(f"{len(ids)} eligible bugs; extracting tests of {len(dirs)} problems "
          f"({sum(m.file_size for m in members) / 1e9:.1f} GB) ...", flush=True)
    z.extractall(CD, members)  # zipfile drops '..' and absolute paths

    def check(i):
        t, = _cd_tasks([i])
        return not run_tests(t, t["code"])[0] and run_tests(t, t["meta"]["correct"])[0]

    with ThreadPoolExecutor(6) as ex:
        ok = list(ex.map(check, cand))
    keep = [i for i, good in zip(cand, ok) if good][:n]
    if len(keep) < n:
        sys.exit(f"only {len(keep)} valid of {len(cand)} candidates; raise spare")
    CD_IDS.write_text("\n".join(keep) + "\n")
    print(f"{sum(ok)}/{len(cand)} candidates valid; kept {n} -> {CD_IDS.relative_to(DATA.parent)}")


# ---------- public API ----------

def load_tasks(datasets=("quixbugs", "humanevalfix")):
    loaders = {"quixbugs": _quix_tasks, "humanevalfix": _hef_tasks, "runbugrun": _rbr_tasks, "condefects": _cd_tasks}
    return [t for d in datasets for t in loaders[d]()]


def run_tests(task, code):
    return {"quixbugs": _quix_test, "humanevalfix": _hef_test, "runbugrun": _rbr_test,
            "condefects": _cd_test}[task["dataset"]](task, code)


def correct_code(task):
    if task["dataset"] == "quixbugs":
        return (QUIX / "correct_python_programs" / f"{task['meta']['name']}.py").read_text()
    return task["meta"]["correct"]


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor

    if "--sample-runbugrun" in sys.argv:
        sys.exit(sample_runbugrun())
    if "--sample-condefects" in sys.argv:
        sys.exit(sample_condefects(sys.argv[sys.argv.index("--sample-condefects") + 1]))

    tasks = load_tasks()
    print(f"{len(tasks)} tasks loaded; checking that correct passes and buggy fails ...")

    def check(t):
        return t["id"], run_tests(t, correct_code(t))[0], run_tests(t, t["code"])[0]

    with ThreadPoolExecutor(4) as ex:
        bad = [(i, ok, buggy) for i, ok, buggy in ex.map(check, tasks) if not ok or buggy]
    for i, ok, buggy in bad:
        print(f"  PROBLEM {i}: correct_passes={ok} buggy_passes={buggy}")
    print(f"{len(tasks) - len(bad)}/{len(tasks)} tasks are valid")
