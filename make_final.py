from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted, PageBreak

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, textColor=colors.HexColor("#1f3a5f"), spaceBefore=14)
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14)
CELL = ParagraphStyle("C", parent=B, fontSize=9, leading=12)
CODE = ParagraphStyle("K", fontName="Courier", fontSize=8.5, leading=11, backColor=colors.HexColor("#f4f4f4"), borderPadding=6)
TITLE = ParagraphStyle("T", parent=ss["Title"], fontSize=21, textColor=colors.HexColor("#1f3a5f"))

def h(t): return Paragraph(t, H1)
def p(t): return Paragraph(t, B)
def bullets(items): return [Paragraph("&bull; " + i, B) for i in items]

def table(rows, widths):
    data = [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f7")]),
    ]))
    # header row text must be white
    for c in data[0]:
        c.style = ParagraphStyle("hc", parent=CELL, textColor=colors.white, fontName="Helvetica-Bold")
    return t

s = []
s += [Paragraph("Master's Thesis Proposal", TITLE),
      Paragraph("Master of Software Engineering &mdash; University of Europe for Applied Sciences", ParagraphStyle("s", parent=B, alignment=1)),
      Paragraph("Duration: 12 weeks &nbsp;|&nbsp; Budget: EUR 50 (API credits only)", ParagraphStyle("s2", parent=B, alignment=1)), Spacer(1, 10)]

s += [h("1. Thesis Topic")]
s += [p("<b>Title:</b> How Far Can Small and Low-Cost LLMs Go in Automated Bug Fixing? An Empirical Study of Context and Test-Feedback Strategies"),
      Spacer(1, 4),
      p("<b>Problem:</b> Many companies cannot afford, or are not allowed (e.g. GDPR), to send code to large paid models. "
        "It is unclear how well small open-weight and low-cost models fix bugs, and which supporting strategies close the gap."),
      p("<b>Research questions:</b>")]
s += bullets([
    "RQ1: How much does extra context (task description, input/output examples) improve bug-fix success over a plain prompt?",
    "RQ2: How much does an iterative test-feedback loop improve success, and at what cost (tokens, money, time)?",
    "RQ3: How do model size and type (1.5B / 3B / 7B open models vs. low-cost API models) change these effects?",
    "RQ4: What are the dominant failure modes of generated patches?"])

s += [h("2. Benchmarks (two-tier design)")]
s += [p("All bugs are Python, have executable tests, and were verified before use: the buggy version fails its tests "
        "and the fixed version passes. Samples are drawn with a fixed seed (42) and stored as ID lists in the repository.")]
s += [table([
    ["Tier", "Benchmark", "Bugs", "Source / selection"],
    ["Core", "QuixBugs", "40", "github.com/jkoppel/QuixBugs; all Python programs (pytest tests)"],
    ["Core", "HumanEvalFix", "164", "Hugging Face bigcode/humanevalpack; all Python tasks"],
    ["Core", "ConDefects", "400", "github.com/appmlk/ConDefects; AtCoder submissions Oct 2021 - Jun 2024 (after most models' training data). "
                                   "Random 400 of 1,874 Python bugs whose test data is at most 20 MB"],
    ["Core total", "", "604", "Run on all 5 models and all 4 configs"],
    ["Large", "RunBugRun", "5,000", "CodeNet-based; random 5,000 single-hunk Python bugs from the test split. "
                                    "Local 1.5B and 3B models, configs C0 and C2 only (for statistical power on RQ2/RQ3)"],
], [2.2, 2.8, 1.4, 10.4])]
s += [Spacer(1, 4), p("BugsInPy was evaluated in week 1 and dropped: its projects need Python 3.7 and a separate "
                      "environment per bug, which was too costly to set up reliably within 12 weeks.")]

s += [h("3. Models")]
s += [p("Five models: three free open-weight models of increasing size from one family (isolates the effect of size) "
        "and two low-cost API models. Exact API model IDs are pinned before buying credits.")]
s += [table([
    ["#", "Model", "Role", "Access / cost"],
    ["M1", "Qwen2.5-Coder 1.5B", "Smallest, runs on any laptop", "Local (Ollama) / free"],
    ["M2", "Qwen2.5-Coder 3B", "Mid-size open model", "Local (Ollama) / free"],
    ["M3", "Qwen2.5-Coder 7B", "Largest open model that fits 8 GB RAM", "Local (Ollama) / free"],
    ["M4", "Low-cost Claude tier (Haiku-class)", "Closed model, vendor A", "API / prepaid credits"],
    ["M5", "Low-cost OpenAI tier (mini-class)", "Closed model, vendor B", "API / prepaid credits"],
], [1, 5.5, 5.8, 4.5])]
s += [Spacer(1, 4), p("Settings for every model: temperature 0, seed 42, max 1,500 output tokens, 4,096-token context.")]

s += [h("4. Experimental Design")]
s += [table([
    ["Config", "What the model gets"],
    ["C0 Baseline", "The buggy code only; one attempt."],
    ["C1 + Context", "C0 + the task's own context: input/output examples (QuixBugs, HumanEvalFix, ConDefects) "
                     "and the problem description (RunBugRun)."],
    ["C2 + Feedback", "C0 + up to 3 attempts; after a failed attempt the failing test (input, expected and actual output, error) is fed back."],
    ["C3 Combined", "C1 + C2."],
], [3.5, 13.3])]
s += [Spacer(1, 4), p("C1 was originally planned as BM25 retrieval over a repository. Because all benchmarks are "
                      "single-file programs, there is no repository to retrieve from; the context is therefore the "
                      "examples and description that come with each task.")]
s += [table([
    ["Experiment", "Calculation", "Runs"],
    ["Core, local models", "604 bugs x 4 configs x 3 models", "7,248"],
    ["Core, API models", "604 bugs x 4 configs x 2 models", "4,832"],
    ["Large set", "5,000 bugs x 2 configs x 2 models", "20,000"],
    ["Total", "", "about 32,000"],
], [5, 8.3, 3.5])]
s += [Spacer(1, 4), p("A patch counts as resolved only if it passes all tests. Generated code runs in a temporary "
                      "directory with a time limit (60 s per test suite, 5 s per stdin/stdout test).")]

s += [h("5. Budget (EUR 50, API credits only)")]
s += [p("Local models are free; on a MacBook Air M1 (8 GB) the 1.5B model takes about 3 s per bug (measured), "
        "the 7B model is expected to be about 5x slower. Only the two API models cost money.")]
s += [table([
    ["Item", "Estimate"],
    ["API calls per model", "2,416 runs, about 3,600 calls (C2/C3 average about 2 calls)"],
    ["Tokens per model", "about 3.6M input + 1.1M output"],
    ["Claude Haiku-class", "about EUR 10-15"],
    ["OpenAI mini-class", "about EUR 2-4"],
    ["Total incl. 50% reserve for pilot and reruns", "about EUR 20-30 of EUR 50"],
], [7.3, 9.5])]
s += [Spacer(1, 4)]
s += bullets([
    "Prepaid API credits with a hard spending limit; no chat subscriptions (they have no API access).",
    "Pilot each API model on 20 bugs, measure the real cost, then run the rest.",
    "Every response is cached to disk, so re-running the analysis never costs twice; reasoning/thinking modes off.",
    "Fallback if the pilot is too expensive: run the API models on C0 and C2 only."])

s += [h("6. Project Structure")]
s += [Preformatted(
"""llm-bugfix-thesis/                (private GitHub repository)
  README.md                 how to reproduce everything
  requirements.txt
  src/
    tasks.py                loads the 4 benchmarks, runs their tests, sampling with seed 42
    run.py                  models x configs x bugs, feedback loop, caching, summary
  data/
    condefects_ids.txt      the 400 sampled ConDefects bugs
    runbugrun_ids.txt       the 5,000 sampled RunBugRun bugs
    RunBugRun/runbugrun.db  the sampled RunBugRun bugs and tests (8.8 MB)
  results/
    raw/                    one JSON per run (prompt, answer, patch, tokens, time, feedback)
    summary.csv             one row per (model, config, bug)
  analysis/                 statistics, figures, failure labels (week 9)""", CODE)]

s += [h("7. Comparisons and Metrics")]
s += [table([
    ["Comparison", "Metric", "Method"],
    ["Config vs. config (C0 vs C1/C2/C3), per model", "Resolve rate (%)", "Paired McNemar's test; 95% bootstrap confidence intervals"],
    ["Model vs. model, per config", "Resolve rate (%)", "Same tests; effect sizes"],
    ["Size and type (RQ3)", "Resolve rate, cost per resolved bug", "1.5B vs 3B vs 7B vs API; large set confirms the trend at n=5,000"],
    ["Efficiency (RQ2)", "Tokens, attempts, time, EUR per resolved bug", "Descriptive stats + cost/success trade-off plot"],
    ["Per benchmark", "Resolve rate", "Older benchmarks vs. ConDefects (post-2021) as a contamination check"],
    ["Failure analysis (RQ4)", "Category counts", "Manual labelling of a stratified sample of about 100 failed patches "
                                                  "(syntax/format error, wrong location, wrong logic, timeout/infinite loop, test overfit)"],
], [5, 4.3, 7.5])]

s += [h("8. 12-Week Timeline")]
s += [table([
    ["Weeks", "Work", "Milestone"],
    ["1-2", "Topic and RQs; benchmarks downloaded and verified; pipeline built and tested on local models", "Working pipeline (done)"],
    ["2-3", "Supervisor sign-off; literature review", "Approved proposal, related-work draft"],
    ["3-5", "Core runs on local models; large RunBugRun runs; API pilot, then API runs; write Methodology", "Complete results data"],
    ["6-8", "Statistical analysis, figures, failure labelling", "Results tables and figures"],
    ["9-11", "Write Results, Discussion, Introduction, Conclusion", "Full draft"],
    ["12", "Supervisor feedback, revisions, formatting, submission", "Final thesis"],
], [2, 10.3, 4.5])]

s += [h("9. Thesis Outline")]
s += bullets(["1 Introduction (motivation, RQs, contributions)",
              "2 Background and Related Work (APR, LLMs for code, small models, feedback loops)",
              "3 Methodology (benchmarks, models, configs, metrics, setup)",
              "4 Implementation (pipeline, test runners, feedback loop)",
              "5 Results (RQ1-RQ4)",
              "6 Discussion (practical guidance for cost-limited teams)",
              "7 Threats to Validity and Limitations",
              "8 Conclusion and Future Work"])

s += [h("10. Risks and Mitigation")]
s += [table([
    ["Risk", "Mitigation"],
    ["Small models solve very few bugs", "Mix of easy (QuixBugs, HumanEvalFix) and harder (ConDefects) bugs; failures are analysed (RQ4)"],
    ["Benchmark contamination (bugs seen in training)", "ConDefects is from 2021-2024; compare its results with the older benchmarks"],
    ["Single-file programs only, no large projects", "Stated as a limitation; BugsInPy (project-level bugs) was too costly to set up"],
    ["ConDefects sample skips problems with very large tests", "Stated as a limitation (may favour easier problems); 1,874 of 2,864 bugs remain eligible"],
    ["7B model is slow on 8 GB RAM", "Large set uses only 1.5B and 3B; runs are cached and resumable"],
    ["API cost overrun", "Spending caps, pilot first, response caching, reasoning modes off"],
    ["Model versions change or are retired", "Pin versions, log all raw outputs, open models stay available"],
    ["Running out of time", "Experiments run unattended while writing; week 12 kept as buffer"],
], [6.5, 10.3])]

from pathlib import Path
SimpleDocTemplate(str(Path(__file__).resolve().parent / "FinalTopic.pdf"), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                  topMargin=2*cm, bottomMargin=2*cm, title="Master's Thesis Proposal").build(s)
