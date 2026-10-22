# Literature notes (for the Related Work chapter)

These are reading notes, not thesis text. Read each paper (at least abstract, method and results),
then write the Related Work chapter in your own words. The last line of each note says where the
paper fits in your thesis.

## 1. LLMs for program repair

**Xia, Wei & Zhang (2023). Automated Program Repair in the Era of Large Pre-trained Language Models. ICSE 2023.**
arXiv: https://arxiv.org/abs/2210.14179 (arXiv title: "Practical Program Repair in the Era of Large Pre-trained Language Models")
- Tested 9 pre-trained models (125M to 20B parameters) on 5 benchmarks in 3 languages, with no fine-tuning.
- Directly applying the models beat earlier APR tools; larger models fixed more bugs.
- Code after the buggy line helped the models.
- Your thesis: support for "size matters" (RQ1); your study adds cheap API models, cost and newer bugs.

**Jiang, Liu, Lutellier & Tan (2023). Impact of Code Language Models on Automated Program Repair. ICSE 2023.**
arXiv: https://arxiv.org/abs/2302.05020
- Ten code language models on four benchmarks; the best model as-is fixed 72% more bugs than earlier deep-learning APR tools.
- They built a new benchmark to avoid training-data overlap, and fine-tuning helped.
- Your thesis: also worries about data leakage (RQ4); you use ConDefects for the same reason.

**Xia & Zhang (2024). Automated Program Repair via Conversation: Fixing 162 out of 337 Bugs for $0.42 Each using ChatGPT. ISSTA 2024.**
arXiv: https://arxiv.org/abs/2304.00385 (arXiv title: "Keep the Conversation Going ...")
- ChatRepair: failed patches plus their test failure output go back to the model as the next prompt.
- Reports cost per fixed bug ($0.42 on Defects4J with ChatGPT).
- Your thesis: closest to your C2 strategy and your cost analysis (RQ2, RQ3). Compare: Haiku 5.5 costs about $0.0006 per fixed bug in your study, on simpler single-file bugs.

**Chen, Lin, Schärli & Zhou (2024). Teaching Large Language Models to Self-Debug. ICLR 2024.**
arXiv: https://arxiv.org/abs/2304.05128
- The model explains its code and uses execution results to fix it, without human feedback.
- Your thesis: theory behind test feedback (C2); you test it on small models, where the gain is much smaller.

## 2. Models

**Chen et al. (2021). Evaluating Large Language Models Trained on Code. arXiv.**
arXiv: https://arxiv.org/abs/2107.03374
- Introduces Codex and the HumanEval benchmark (functions with unit tests, pass@k).
- Your thesis: origin of HumanEval, which HumanEvalFix is built from.

**Hui et al. (2024). Qwen2.5-Coder Technical Report. arXiv.**
arXiv: https://arxiv.org/abs/2409.12186
- Describes the Qwen2.5-Coder family (sizes from 0.5B to 32B), training data and benchmark results.
- Your thesis: describes your three local models (1.5B, 3B, 7B); cite it in the Methodology.

## 3. Benchmarks and contamination

**Lin, Koppel, Chen & Solar-Lezama (2017). QuixBugs: A Multi-Lingual Program Repair Benchmark Set Based on the Quixey Challenge. SPLASH Companion 2017.**
- 40 small classic algorithms, each with one bug, in Python and Java.
- Your thesis: your oldest benchmark; models score highest here (RQ4).

**Muennighoff et al. (2024). OctoPack: Instruction Tuning Code Large Language Models. ICLR 2024.**
arXiv: https://arxiv.org/abs/2308.07124
- Introduces HumanEvalPack, including HumanEvalFix: bugs injected by hand into HumanEval solutions, in 6 languages.
- Your thesis: source of your 164 HumanEvalFix bugs.

**Wu, Li, Zhang & Liu (2023). ConDefects: A New Dataset to Address the Data Leakage Concern for LLM-based Fault Localization and Program Repair. arXiv / FSE 2024 Companion.**
arXiv: https://arxiv.org/abs/2310.16253
- Faulty Java and Python programs from AtCoder, collected from October 2021 onward, to avoid overlap with older training data.
- Your thesis: your "new bugs" benchmark (400 bugs); central for RQ4.

**Sallou, Durieux & Panichella (2024). Breaking the Silence: the Threats of Using LLMs in Software Engineering. ICSE-NIER 2024.**
arXiv: https://arxiv.org/abs/2312.08055
- Lists validity threats of LLM-based SE research: closed models, training/test data overlap, reproducibility. Gives guidelines.
- Your thesis: cite in Threats to Validity and RQ4; you follow several guidelines (fixed seeds, open local models, published runs).

**Jimenez et al. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? ICLR 2024.**
arXiv: https://arxiv.org/abs/2310.06770
- Real GitHub issues from Python repositories; much harder, multi-file tasks.
- Your thesis: limitation; your bugs are single-file, and SWE-bench is where results might differ.

## 4. Background and statistics

**Le Goues, Pradel & Roychoudhury (2019). Automated Program Repair. Communications of the ACM 62(12).**
- Overview of APR: generate-and-validate, test suites as oracle, the overfitting problem.
- Your thesis: background chapter; your "passes all tests" rule and its weakness (overfitting).

**McNemar (1947); Holm (1979); Efron & Tibshirani (1993); Wohlin et al. (2012).**
- McNemar: test for paired yes/no outcomes (same bug, two conditions).
- Holm: correction when you run many tests (you run 36).
- Efron & Tibshirani: bootstrap confidence intervals.
- Wohlin et al.: how to plan and report SE experiments, including threats to validity.
- Your thesis: Methodology (statistics) and Threats to Validity.

## Papers worth adding (search Google Scholar)
- A survey of LLM-based program repair (search "large language models program repair survey").
- Studies on small or open models for code (search "small language models code repair").
- Studies on data contamination in code benchmarks (search "data contamination code benchmarks LLM").
Add 5 to 10 more papers; a master's thesis usually cites 30 to 50.
