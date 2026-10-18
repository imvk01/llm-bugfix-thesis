# Thesis project: context for Claude

M.Sc. Software Engineering thesis (University of Europe for Applied Sciences).
Title: "How Far Can Small and Low-Cost LLMs Go in Automated Bug Fixing? An Empirical Study of
Context and Test-Feedback Strategies". Limits: 12 weeks, €50 API budget, MacBook Air M1 with 8 GB RAM.

## Rules
- **Never `git commit` or `git push`.** Edit the files, then tell the user which files changed. The user commits.
- Never ask for API keys in chat. The user sets them as environment variables.
- Dataset and downloaded code is untrusted: run it with `python -I` in a temp dir.
- Don't run a second experiment in parallel with a running one. It causes false timeouts, wrong timings and Ollama model swapping.
- Explain things step by step in simple language. The user follows steps manually in VS Code and the terminal.

## Start of a new session
1. Run `./status.sh` to see whether the experiment is running and how far it has got.
2. For code questions, use graphify first: `graphify query "<question>"`, `graphify explain "<name>"`.
   After changing code, run `graphify update .`. The `graphify-out/` folder is gitignored.
3. Read `README.md` (setup, data, run commands) and `make_final.py` (the full proposal text for FinalTopic.pdf).

## Design
- **Configs:**
  - C0: buggy code only.
  - C1: plus input/output examples.
  - C2: up to 3 rounds with test feedback.
  - C3: C1 and C2 together.
- **Models (local, Ollama brew service, localhost:11434):** qwen2.5-coder 1.5b, 3b and 7b.
  Generation settings: temperature 0, seed 42.
  Later: 2 cheap API models (Haiku-class and mini-class). API support is not in `src/run.py` yet.
- **Core set (604 bugs):** QuixBugs 40, HumanEvalFix 164 and ConDefects 400 (`data/condefects_ids.txt`).
  Every model runs every config C0–C3, so 7,248 runs.
- **Large set:** 5,000 RunBugRun bugs, run only on 1.5b and 3b, and only with C0 and C2.
- **Code:**
  - `src/tasks.py` loads the datasets and runs the tests.
  - `src/run.py` runs the experiment.
  - Each run's result is saved as `results/raw/{model}__{config}__{task}.json`; re-running resumes from there.
  - `results/summary.csv` collects the results.

## Status (update this section when something changes)
- 2026-10-18: Core run started. Command:
  `caffeinate -i python3 src/run.py --datasets quixbugs humanevalfix condefects`. It should take about 30–35 h.
- Next, once the core run is done, start the large set (about 30 h):
  `caffeinate -i python3 src/run.py --models qwen2.5-coder:1.5b qwen2.5-coder:3b --configs C0 C2 --datasets runbugrun`
- Then:
  - API models (once the user buys credits).
  - Analysis script: resolve rates, McNemar's test, bootstrap CIs, charts.
  - Labelling about 100 failures.
- User to-dos:
  - Confirm the new title.
  - Email the supervisor.
  - Literature review.
  - Methodology chapter.
  - Delete `~/Desktop/Test.zip`.
