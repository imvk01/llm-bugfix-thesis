Subject: Master's thesis proposal: small and low-cost LLMs for automated bug fixing

Dear Prof. Dr. Ali,

I am Vikash Verma, M.Sc. Software Engineering. Please find attached my thesis proposal, "How Far Can
Small and Low-Cost LLMs Go in Automated Bug Fixing? An Empirical Study of Context and Test-Feedback
Strategies".

In short, I compare three small Qwen2.5-Coder models that run on my laptop with two low-cost API
models (Claude Haiku 5.5 and GPT-5.4 mini) on 604 Python bugs from QuixBugs, HumanEvalFix and
ConDefects. I test four prompting strategies: code only, added input/output examples, test feedback
for up to three rounds, and both combined.

All 12,080 runs are already finished, so the proposal shows real preliminary results. Test feedback
helps every model, the best local model fixes 42.9% of the bugs, and Claude Haiku 5.5 reaches 82.9%
for less than USD 0.001 per fixed bug. All models score much lower on the newer ConDefects bugs than
on the older benchmarks. The total API cost so far is USD 5.30.

I would be grateful for your feedback on three points:
1. Are the five research questions the right scope for the thesis?
2. Is Empirical Software Engineering (Springer) a suitable target journal?
3. Should I add anything before I start writing the chapters?

The code and all results are in my repository: github.com/imvk01/llm-bugfix-thesis

Kind regards,
Vikash Verma
M.Sc. Software Engineering
University of Europe for Applied Sciences
