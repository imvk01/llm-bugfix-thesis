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
  API models: `claude-haiku-5-5` and an OpenAI GPT mini model.
  - In `src/run.py`, model names starting with `claude-` or `gpt-` go to the API.
  - The keys are in the user's `~/.zshrc`.
  - Claude Code's shell doesn't have the keys, so the user runs the API commands in their own terminal.
- **Core set (604 bugs):** QuixBugs 40, HumanEvalFix 164 and ConDefects 400 (`data/condefects_ids.txt`).
  Every model runs every config C0–C3, so 7,248 runs.
- **No large set.** RunBugRun (5,000 bugs) was dropped on 2026-10-19 to save about 4 days. Its code and data have been removed.
- **Code:**
  - `src/tasks.py` loads the datasets and runs the tests.
  - `src/run.py` runs the experiment.
  - Each run's result is saved as `results/raw/{model}__{config}__{task}.json`; re-running resumes from there.
  - `results/summary.csv` collects the results.

## Status (update this section when something changes)
- 2026-10-18: Core run started. Command:
  `caffeinate -i python3 src/run.py --datasets quixbugs humanevalfix condefects`. It should take about 30–35 h.
- 2026-10-21 03:42: all 7,248 local runs finished (about 49 h of compute). `results/summary.csv` was rebuilt.
  Resolve rates for C0/C1/C2/C3:
  - 1.5b: 11.8 / 11.8 / 14.2 / 13.9%
  - 3b: 19.9 / 21.4 / 24.3 / 26.2%
  - 7b: 32.9 / 36.6 / 42.9 / 42.5%
- 2026-10-21 17:50: all 12,080 runs finished (7,248 local and 4,832 API). `results/summary.csv` was rebuilt.
  Resolve rates for C0/C1/C2/C3:
  - claude-haiku-5-5: 55.5 / 68.2 / 77.6 / 82.9%, cost $0.84
  - gpt-5.4-mini-2026-03-17: 51.7 / 57.5 / 75.7 / 76.0%, cost $4.46
- 2026-10-21: `src/analyze.py` writes `results/analysis/`:
  - `report.md`
  - the CSVs: rates, mcnemar, benchmarks, cost
  - `fig_rates.png` and `fig_benchmarks.png`
- 2026-10-21: `src/failures.py` samples 100 failed C3 runs (20 per model, seed 42).
  - Output: `results/failures/cases.md` and `labels.csv`.
  - The user fills the `label` and `note` columns. Re-running keeps their labels.
  - Next: count the labels per model, then write the thesis chapters.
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
