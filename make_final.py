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
s += [p("<b>Title:</b> How Far Can Small and Low-Cost LLMs Go in Automated Bug Fixing? An Empirical Study of Context Retrieval and Test-Feedback Strategies"),
      Spacer(1, 4),
      p("<b>Problem:</b> Many companies cannot afford, or are not allowed (e.g. GDPR), to send code to large paid models. "
        "It is unclear how well small open-weight and low-cost models fix bugs, and which supporting strategies close the gap."),
      p("<b>Research questions:</b>")]
s += bullets([
    "RQ1: How much does adding retrieved code context improve bug-fix success over a plain prompt?",
    "RQ2: How much does an iterative test-feedback loop improve success, and at what cost (tokens, money, time)?",
    "RQ3: How do model size and type (small open vs. larger open vs. low-cost API) change these effects?",
    "RQ4: What are the dominant failure modes of generated patches?"])

s += [h("2. Requirements to Collect and Where")]
s += [table([
    ["Requirement", "What exactly", "Where to get it"],
    ["Main benchmark", "BugsInPy: real Python bugs with failing/passing tests. Use a random subset of 50 bugs (fixed seed).", "github.com/soarsmu/BugsInPy"],
    ["Backup / easy benchmark", "QuixBugs (40 small programs) or HumanEvalFix; use if BugsInPy setup is too slow.", "github.com/jkoppel/QuixBugs ; Hugging Face: bigcode/humanevalpack"],
    ["Open models (free)", "2 code models: one about 1.5-3B and one about 7B (e.g. Qwen2.5-Coder family).", "Hugging Face; run locally with Ollama"],
    ["API models (paid)", "2 low-cost tiers: a Claude Haiku-tier model and a GPT Luna/mini-tier model. Prepaid credits only, spending cap set.", "Anthropic Console, OpenAI Platform"],
    ["Retrieval tool", "BM25 library for code retrieval.", "pip: rank_bm25"],
    ["Compute", "Laptop (16 GB RAM recommended) for orchestration and local models; free GPU if needed.", "Local machine; Kaggle (about 30 GPU h/week) or Colab free tier"],
    ["Experiment tracking", "Logging of every run (prompt, output, tokens, cost).", "Plain JSON files + CSV (no paid tools)"],
    ["Literature", "20-30 papers: automated program repair, LLMs for code, RAG for code, small-model evaluation.", "Google Scholar, arXiv, ACM DL, IEEE Xplore, Semantic Scholar"],
    ["Approvals", "Supervisor sign-off on topic and scope; check university thesis guidelines.", "Supervisor / examination office"],
], [3.2, 7.3, 6.3])]

s += [h("3. Models")]
s += [p("Four models in total: two free open-weight models and two low-cost API models. "
        "Exact versions are pinned and recorded at the start of week 4 (API models change over time).")]
s += [table([
    ["#", "Model type", "Role", "Access / cost"],
    ["M1", "Open-weight code model, about 1.5-3B", "Smallest, runs on any laptop", "Local (Ollama) / free"],
    ["M2", "Open-weight code model, about 7B", "Main open baseline", "Local or Kaggle/Colab / free"],
    ["M3", "Low-cost Claude tier (Haiku-class)", "Closed model, vendor A", "API / about EUR 20-25"],
    ["M4", "Low-cost OpenAI tier (Luna / mini-class)", "Closed model, vendor B", "API / about EUR 10-15"],
], [1, 6.3, 5, 4.5])]

s += [h("4. Experimental Design")]
s += [p("Four configurations are applied to each model on the same 50 bugs.")]
s += [table([
    ["Config", "Description"],
    ["C0 Baseline", "Bug description + failing test + buggy file; model outputs a patch in one shot."],
    ["C1 + Retrieval", "C0 + top-k relevant code snippets from BM25 retrieval over the repository."],
    ["C2 + Feedback", "C0 + up to 3 repair rounds; failing test output is fed back to the model."],
    ["C3 Combined", "C1 + C2."],
], [3.5, 13.3])]
s += [Spacer(1, 4), p("<b>Total runs:</b> 4 models x 4 configs x 50 bugs = 800 runs (C2/C3 use up to 3 calls each). "
                      "Temperature fixed (0 or low), seed logged, prompts versioned in the repo.")]

s += [h("5. Budget (EUR 50, API credits only)")]
s += [table([
    ["Item", "Expected", "Worst case"],
    ["Claude Haiku 4.5 (about $1 / $5 per 1M tokens)", "about EUR 7", "about EUR 15"],
    ["OpenAI Luna/mini tier (about $0.20 / $1.20 per 1M tokens)", "about EUR 1.50", "about EUR 4"],
    ["2 open models, benchmarks, tooling", "EUR 0", "EUR 0"],
    ["Total", "about EUR 8-10", "about EUR 20"],
    ["Optional: Sonnet-tier upper reference on the same 50 bugs", "about EUR 20", "-"],
], [9.8, 3.5, 3.5])]
s += [Spacer(1, 4), p("Basis: about 300 API calls per model (50 bugs x 4 configs, C2/C3 average about 2 calls), "
      "about 4.7M input and 0.45M output tokens per model including 50% for pilot and reruns. "
      "Prices are from third-party trackers (Oct 2026); confirm on the official pricing pages before buying.")]
s += [Spacer(1, 4)]
s += bullets([
    "Do NOT buy chat subscriptions (Claude Pro / ChatGPT Plus): they do not include API access and cannot run automated experiments. Buy prepaid API credits instead.",
    "Set a hard spending limit in each console. Buy credits in two parts: about EUR 15 now, the rest after the week 4 pilot.",
    "Build and debug the whole pipeline on the free local models first; switch to API models only once it works end to end.",
    "Cap max_tokens at about 1,500 and cache every API response to disk so re-running the analysis never costs twice.",
    "Send only the relevant function or file, not whole repositories. Use the Batch API (about 50% cheaper) for C0 and C1.",
    "Log tokens and cost per call so overspending is visible immediately.",
    "Week 4 pilot on 10 bugs: multiply the measured cost by 5 to get the real total before running everything.",
    "Cost risks: reasoning/thinking modes can multiply output tokens 2-5x (keep them off); very long retrieved contexts raise input cost.",
    "Fallback if the pilot exceeds budget: keep both open models plus one API model, or reduce to 40 bugs."])

s += [h("6. Data Availability")]
s += [p("All data and models are public and free, and need no approval. They can be downloaded immediately.")]
s += [table([
    ["What", "Where", "When"],
    ["BugsInPy", "github.com/soarsmu/BugsInPy", "Week 1 (bug checkouts take a few hours)"],
    ["QuixBugs", "github.com/jkoppel/QuixBugs", "Week 1 (minutes)"],
    ["HumanEvalFix", "Hugging Face: bigcode/humanevalpack", "Week 1 (minutes)"],
    ["Open models", "Ollama / Hugging Face", "Week 1 (minutes to download)"],
    ["API access", "Anthropic Console, OpenAI Platform", "Right after buying credits (after the benchmark works)"],
], [3.2, 6.6, 7])]
s += [Spacer(1, 4), p("<b>Week 1 order:</b> clone repositories; install Ollama and pull the two open models; "
      "try to reproduce 5 BugsInPy bugs; decide the benchmark; only then buy API credits. "
      "A 7B model needs about 8-16 GB RAM; otherwise use Kaggle's free GPU.")]

s += [h("7. Project Structure")]
s += [Preformatted(
"""thesis-small-llm-bugfix/
  README.md                 how to reproduce everything
  requirements.txt
  config/
    models.yaml             model names, versions, params
    experiment.yaml         configs C0-C3, k, rounds, seed, bug subset
  data/
    bugs_subset.json        the 50 chosen bug IDs (fixed seed)
  src/
    load_bugs.py            load + sample benchmark
    retrieve.py             BM25 context retrieval
    prompts.py              prompt templates (versioned)
    run_model.py            call API / local model, save raw output
    repair_loop.py          test-feedback loop (C2, C3)
    evaluate.py             apply patch, run tests, collect pass/fail
  results/
    raw/                    one JSON per run (prompt, response, patch, tokens, cost, time)
    summary.csv             one row per (model, config, bug)
  analysis/
    analyze.ipynb           tables, plots, statistical tests
    failure_labels.csv      manual failure categorisation
  thesis/
    chapters/               LaTeX or Word chapters
    figures/""", CODE)]

s += [h("8. Output Structure")]
s += [p("<b>Per-run record</b> (results/raw/*.json): bug_id, model, config, prompt hash, patch, resolved (true/false), "
        "rounds used, input/output tokens, cost (EUR), wall time (s), error type.")]
s += [p("<b>Final deliverables:</b>")]
s += bullets([
    "Thesis document (about 60-80 pages).",
    "Repo with code, configs, and result CSV so results are reproducible.",
    "Figures: resolve-rate bar chart (model x config), cost vs. success scatter, failure-mode distribution.",
    "Defense slides (about 15-20 slides)."])

s += [h("9. Comparisons and Metrics")]
s += [table([
    ["Comparison", "Metric", "Method"],
    ["Config vs. config (C0 vs C1/C2/C3), per model", "Resolve rate (%)", "Paired comparison with McNemar's test; 95% bootstrap confidence intervals (wide with n=50, reported honestly)"],
    ["Model vs. model, per config", "Resolve rate (%)", "Same tests; report effect sizes"],
    ["Small open vs. larger open vs. API", "Resolve rate, cost per resolved bug", "Size/type comparison for RQ3"],
    ["Efficiency", "Tokens, latency, EUR per resolved bug", "Descriptive stats + cost/success trade-off plot"],
    ["Patch quality", "Patch size (lines changed), partial-pass rate", "Descriptive stats"],
    ["Failure analysis", "Category counts", "Manual labelling of failed patches into a taxonomy (wrong location, wrong logic, syntax/format error, test-overfit, hallucinated API)"],
], [5, 4.3, 7.5])]

s += [h("10. 12-Week Timeline")]
s += [table([
    ["Weeks", "Work", "Milestone"],
    ["1", "Finalise topic and RQs with supervisor; set up repo, Ollama, API credits with spending caps", "Approved proposal"],
    ["2-3", "Literature review; choose bug subset, metrics, prompts", "Related-work draft"],
    ["4", "Build pipeline; pilot on 10 bugs; measure cost; pin model versions", "Design frozen, budget confirmed"],
    ["5-8", "Run all 800 experiments; write Methodology while running", "Complete results data"],
    ["9", "Statistical analysis, plots, failure labelling", "Results tables and figures"],
    ["10-11", "Write Results, Discussion, Introduction, Conclusion", "Full draft"],
    ["12", "Supervisor feedback, revisions, formatting, submission", "Final thesis"],
], [2, 10.3, 4.5])]

s += [h("11. Thesis Outline")]
s += bullets(["1 Introduction (motivation, RQs, contributions)",
              "2 Background and Related Work (APR, LLMs for code, small models, RAG for code)",
              "3 Methodology (benchmark, models, configs, metrics, setup)",
              "4 Implementation (pipeline, retrieval, feedback loop)",
              "5 Results (RQ1-RQ4)",
              "6 Discussion (interpretation, practical guidance for cost-limited teams)",
              "7 Threats to Validity and Limitations",
              "8 Conclusion and Future Work"])

s += [h("12. Risks and Mitigation")]
s += [table([
    ["Risk", "Mitigation"],
    ["Small models solve very few bugs", "Use easier benchmark subsets (QuixBugs/HumanEvalFix) alongside BugsInPy; analyse failures, which is itself a result"],
    ["BugsInPy environment setup fails (old Python versions and dependencies)", "Test 5 bugs in week 1; if more than half fail to install, switch the main benchmark to QuixBugs + HumanEvalFix"],
    ["Retrieval (C1) is meaningless on single-function benchmarks (QuixBugs, HumanEvalFix)", "Keep some BugsInPy bugs, or redefine C1 as 'more context' (related tests and docstrings)"],
    ["Vague model names ('Haiku-class', 'Luna-class')", "Pin exact model IDs in week 1, before buying credits"],
    ["API cost overrun", "Spending caps, week 4 pilot, response caching, reasoning modes off"],
    ["Small sample (n=50) gives wide confidence intervals", "Report intervals honestly; use paired tests; state as limitation"],
    ["Benchmark contamination (data seen in training)", "State as limitation; optionally add a few recent bugs"],
    ["Model versions change or are retired", "Pin versions, log all raw outputs, include open-weight models"],
    ["Running out of time", "Freeze design in week 4; keep week 12 as buffer; write while experimenting"],
], [6.5, 10.3])]

import os
out = os.path.expanduser("~/Desktop/thesis")
os.makedirs(out, exist_ok=True)
SimpleDocTemplate(os.path.join(out, "FinalTopic.pdf"), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                  topMargin=2*cm, bottomMargin=2*cm, title="Master's Thesis Proposal").build(s)
