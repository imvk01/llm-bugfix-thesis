# Thesis outline (chapter by chapter)

This is a plan for writing, not thesis text. For each chapter it lists what to cover, which
figure or table to use (all in `results/proposal/` and `results/analysis/`), and the key numbers.
Write every sentence yourself. Check the university's rules on AI use and follow them.

Suggested length: about 50-70 pages. Check the official page limit at the meeting.

## Abstract (1 page, write last)
Problem, what you did (5 models, 4 strategies, 604 bugs, 12,080 runs), 3-4 key numbers, main message.

## 1. Introduction (4-5 pages)
- Why bug fixing matters; LLMs can fix bugs, but evidence comes mainly from big, expensive models.
- Why small and cheap models matter: cost, data protection (code must not leave the company), offline use.
- Cheap strategies to improve them: examples (context), test feedback.
- Problem: old benchmarks may be in the training data (contamination).
- Research questions RQ1-RQ5 (copy from the proposal).
- Contributions (copy and shorten from the proposal, section 8).
- Structure of the thesis (one paragraph).

## 2. Background and related work (8-10 pages)
Use `notes/literature_notes.md`.
- 2.1 Automated program repair: generate-and-validate, tests as oracle, overfitting (Le Goues et al.).
- 2.2 LLMs for code: Codex/HumanEval, Qwen2.5-Coder, how chat models are used for repair.
- 2.3 LLM-based repair: Xia et al. 2023, Jiang et al. 2023 (size and model comparisons).
- 2.4 Iterative repair with feedback: Self-Debug, ChatRepair (closest to your C2).
- 2.5 Benchmarks and contamination: QuixBugs, HumanEvalFix, ConDefects, SWE-bench, Sallou et al.
- 2.6 Gap: no study compares small local and low-cost API models with the same strategies, cost and
  old-versus-new benchmarks. That gap is your thesis.

## 3. Methodology (10-12 pages)
Use proposal section 6; describe what you did, in the past tense.
- 3.1 Research design: controlled experiment, paired design (every model x strategy on the same bugs).
- 3.2 Benchmarks: table of the 3 benchmarks, how bugs were validated (buggy fails, fix passes), ConDefects sample (400, seed 42).
- 3.3 Models: 3 Qwen sizes (Ollama, temperature 0, seed 42) and 2 API models; settings table (proposal Appendix B).
- 3.4 Strategies C0-C3: write out the prompt shapes; show one real prompt example from `results/raw/` in an appendix.
- 3.5 Patch extraction and testing: code block parsing, isolated temp dir, time limit, pytest/assert/stdin-stdout.
- 3.6 Metrics and statistics: resolve rate, bootstrap CI (2,000 resamples), exact McNemar, Holm over 36 tests, cost model (list prices), time.
- 3.7 Failure analysis: automatic categories (all failures) and codebook labels (100 sampled C3 failures, 20 per model, seed 42).
- 3.8 Reproducibility: GitHub repo, scripts (`src/run.py`, `src/analyze.py`, `src/failures.py`), raw results.

## 4. Results (15-20 pages, one section per RQ)
Same order as the proposal. For each RQ: state the answer in one sentence first, then show the evidence.

### 4.1 RQ1: baseline and model size
- Figure 1.1 + Table 1.1 + Table 1.2 (proposal).
- C0: 11.8% (1.5B), 19.9% (3B), 32.9% (7B), 55.5% (Haiku 5.5), 51.7% (GPT-5.4 mini).
- Every size step is significant; Haiku vs GPT at C0 is not.
- Figure 1.2: 210 bugs fixed by no model at C0; 76 at C3.

### 4.2 RQ2: context and test feedback
- Table 2.1 (main table), Figure 2.1, Table 2.2, Figure 2.2.
- Feedback (C2) is significant for all models: +2.5 (1.5B) to +24.0 points (GPT).
- Examples (C1) are significant only for the API models (+12.7 Haiku, +5.8 GPT).
- C3 beats C2 only for Haiku (82.9% vs 77.6%).
- Most feedback gain comes in round 2; API models still improve in round 3.

### 4.3 RQ3: cost and time
- Figure 3.1, Table 3.1, Figure 3.2, Table 3.2.
- Total API cost USD 5.30 (Haiku 0.84, GPT 4.46).
- Haiku is 5-6 times cheaper per fixed bug than GPT (about $0.0004-0.0006 vs $0.002-0.0035).
- Local 7B: about 48-113 s per fixed bug on the laptop; API: about 4-6 s.
- Recommendations table (Table 3.2).

### 4.4 RQ4: old versus new benchmarks
- Figure 4.1, Table 4.1, Figure 4.2, Table 4.2.
- Gap of +19 to +49 points, all CIs above zero.
- Example: Qwen 7B fixes 80% of QuixBugs but 17.8% of ConDefects (C0).
- Even easy ConDefects problems (ABC A) are far below the old-benchmark scores, so difficulty alone does not explain the gap.

### 4.5 RQ5: why patches fail
- Figure 5.1, Table 5.1 (codebook), Figure 5.2, Table 5.2 (labels).
- Automatic: about half of the 1.5B model's failures return the code unchanged; larger models fail mostly with wrong results.
- Haiku 5.5 gives up and asks for the problem statement in about a third of its failures (no code returned).
- Labels (100 cases): NO_CHANGE 47, WRONG_FIX 21, WRONG_LOCATION 13, FORMAT 10, REWRITE 6, PARTIAL 2, CRASH 1.
- Many "fixes" only reformat code or append the model's own tests.
- Show 3-4 short examples from `results/failures/cases.md` (e.g. F026 self-test, F062 gave up but named the bug, F031 formatting only).

## 5. Discussion (6-8 pages)
- What the results mean for practitioners: if code may leave the company, a cheap API model with feedback is the best value; if not, use the 7B model with feedback.
- Why small models do not use examples: they often do not find the bug at all (NO_CHANGE).
- Haiku giving up: a good behaviour (honest) or a bad one (no fix)? Discuss both sides.
- Benchmark inflation: what this means for papers that report only QuixBugs/HumanEval numbers.
- Compare with related work (ChatRepair cost, Xia et al. size effect).

## 6. Threats to validity (2-3 pages)
Use the proposal section 10: internal (test overfitting, self-written tests), construct (API sampling not
deterministic), external (Python only, single-file bugs, one open model family), contamination evidence is
indirect, conclusion validity (Holm correction, CIs).

## 7. Conclusion and future work (2 pages)
Answer RQ1-RQ5 in one or two sentences each. Future work: more model families, multi-file bugs
(SWE-bench), more feedback rounds, several samples per bug, fine-tuning small models.

## Appendices
Full McNemar table, generation settings, prompt examples, codebook, link to the repository.

## Before submission checklist
- [ ] State in Methodology and Threats that the failure labels were assigned by an AI assistant (no second rater).
- [ ] All numbers in the text match `results/analysis/report.md`.
- [ ] Every figure and table is mentioned in the text and has a caption.
- [ ] Every reference is cited in the text, and every citation is in the reference list.
- [ ] Spell check; one consistent spelling (British or American).
- [ ] Code and data pushed to GitHub; README explains how to reproduce.
- [ ] AI-use statement, if the university requires one.
