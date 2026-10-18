# How Far Can Small and Low-Cost LLMs Go in Automated Bug Fixing?

Master's thesis, M.Sc. Software Engineering, University of Europe for Applied Sciences.
Proposal: `FinalTopic.pdf`.

## Layout
```
data/QuixBugs/                  40 buggy Python programs + tests            (not in git, see Data)
data/humanevalfix_python.jsonl  164 buggy Python functions + tests
data/ConDefects/                400 sampled AtCoder bugs (condefects_ids.txt) (not in git, see Data)
data/RunBugRun/runbugrun.db     5,000 sampled CodeNet bugs + tests (runbugrun_ids.txt)
src/tasks.py                    loads the tasks, runs their tests
src/run.py                      runs models x configs x tasks
results/raw/                    one JSON per run (prompt, answer, patch, tokens, time)
results/summary.csv             one row per run, for analysis
```

## Configurations
| Config | What the model gets |
|---|---|
| C0 | buggy code, 1 attempt |
| C1 | C0 + input/output examples |
| C2 | C0 + up to 3 attempts with failing test output fed back |
| C3 | C1 + C2 |

## Data
Core set: QuixBugs + HumanEvalFix + ConDefects (~604 bugs). Large set: RunBugRun (5,000 bugs, local models, C0/C2).
The two cloned datasets are not committed; restore them at the pinned commits:
```bash
git clone https://github.com/jkoppel/QuixBugs data/QuixBugs && git -C data/QuixBugs checkout 4257f44b
git clone https://github.com/appmlk/ConDefects data/ConDefects && git -C data/ConDefects checkout 43f0834a
```
ConDefects tests: download `Test.zip` (22 GB) from the ConDefects README, then
`python3 src/tasks.py --sample-condefects PATH/Test.zip` (seed 42, reproduces `condefects_ids.txt`
and extracts only the needed 0.7 GB of tests).

## Setup (once)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Ollama must be running (`ollama serve` in a separate terminal, or `brew services start ollama`).

## Run
```bash
python3 src/tasks.py                                              # self-check: 204/204 tasks valid
python3 src/run.py --models qwen2.5-coder:1.5b --configs C0 --limit 5   # quick test
python3 src/run.py --datasets quixbugs humanevalfix condefects   # core set, 3 models x 4 configs
python3 src/run.py --models qwen2.5-coder:1.5b qwen2.5-coder:3b --configs C0 C2 --datasets runbugrun  # large set
python3 src/run.py --summary-only                                 # rebuild summary.csv
```
Finished runs are cached in `results/raw/`; re-running continues where it stopped.
If you change a prompt or setting, delete `results/raw/` so old runs are not mixed in.

Close heavy apps (Chrome) while the 7B model runs; the Mac has 8 GB RAM.
