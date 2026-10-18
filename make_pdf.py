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
      Paragraph("Duration: 12 weeks", ParagraphStyle("s2", parent=B, alignment=1)), Spacer(1, 10)]

s += [h("1. Thesis Topic")]
s += [p("<b>Title:</b> Evaluating the Impact of Context Retrieval and Test-Feedback Strategies on LLM-Based Automated Bug Fixing"),
      Spacer(1, 4),
      p("<b>Problem:</b> LLMs can propose code fixes, but it is unclear which supporting strategies (what code context "
        "the model sees, whether it can use test results) actually improve success, and at what cost."),
      p("<b>Research questions:</b>")]
s += bullets([
    "RQ1: How much does adding retrieved code context improve bug-fix success over a plain prompt?",
    "RQ2: How much does an iterative test-feedback loop improve success, and at what cost (tokens, money, time)?",
    "RQ3: Do the effects hold across different models (closed API vs. open-weight)?",
    "RQ4: What are the dominant failure modes of generated patches?"])

s += [h("2. Requirements to Collect and Where")]
s += [table([
    ["Requirement", "What exactly", "Where to get it"],
    ["Benchmark data", "SWE-bench Lite (300 real GitHub issues with tests). Use a random subset of 100 (fixed seed).", "huggingface.co/datasets/princeton-nlp/SWE-bench_Lite"],
    ["Backup benchmark", "BugsInPy (Python bugs with tests), if SWE-bench setup is too heavy.", "github.com/soarsmu/BugsInPy"],
    ["Evaluation harness", "Official SWE-bench Docker harness to run tests on generated patches.", "github.com/SWE-bench/SWE-bench"],
    ["Closed model APIs", "2 API keys with a small budget (about 100-200 EUR total).", "Anthropic Console, OpenAI Platform"],
    ["Open-weight model", "One code model of 7B-ish size (e.g. a Qwen2.5-Coder or DeepSeek-Coder variant).", "Hugging Face; run via Ollama locally or a free/cheap GPU (Colab, Kaggle)"],
    ["Retrieval tool", "BM25 library for code retrieval.", "pip: rank_bm25"],
    ["Compute", "Laptop for orchestration; Docker (about 100 GB disk) for the harness; optional cloud GPU.", "Local machine / Colab / university lab"],
    ["Literature", "20-30 papers: automated program repair, SWE-bench, LLM agents, RAG for code.", "Google Scholar, arXiv, ACM DL, IEEE Xplore, Semantic Scholar"],
    ["Approvals", "Supervisor sign-off on topic and scope; check university thesis guidelines.", "Your supervisor / examination office"],
], [3.2, 7.3, 6.3])]

s += [h("3. Models")]
s += [p("Three models in total, chosen to cover two closed and one open-weight model. "
        "Exact versions are pinned and recorded at the start of week 4 (API models change over time).")]
s += [table([
    ["#", "Model type", "Role", "Access"],
    ["M1", "Closed frontier model (e.g. Claude Sonnet tier)", "Strong upper reference", "API"],
    ["M2", "Closed frontier model from a different vendor (e.g. GPT tier)", "Cross-vendor comparison", "API"],
    ["M3", "Open-weight code model, about 7B", "Cost-free, privacy-friendly, reproducible baseline", "Local (Ollama) or Colab"],
], [1, 7, 5.5, 3.3])]

s += [h("4. Experimental Design")]
s += [p("Four configurations are applied to each model on the same 100 tasks.")]
s += [table([
    ["Config", "Description"],
    ["C0 Baseline", "Issue text + file list; model outputs a patch in one shot."],
    ["C1 + Retrieval", "C0 + top-k relevant code snippets from BM25 retrieval over the repository."],
    ["C2 + Feedback", "C0 + up to 3 repair rounds; failing test output is fed back to the model."],
    ["C3 Combined", "C1 + C2."],
], [3.5, 13.3])]
s += [Spacer(1, 4), p("<b>Total runs:</b> 3 models x 4 configs x 100 tasks = 1,200 runs (C2/C3 use up to 3 calls each). "
                      "Temperature fixed (0 or low), seed logged, prompts versioned in the repo.")]

s += [h("5. Project Structure")]
s += [Preformatted(
"""thesis-llm-bugfix/
  README.md                 how to reproduce everything
  requirements.txt
  config/
    models.yaml             model names, versions, params
    experiment.yaml         configs C0-C3, k, rounds, seed, task subset
  data/
    tasks_subset.json       the 100 chosen task IDs (fixed seed)
  src/
    load_tasks.py           load + sample benchmark
    retrieve.py             BM25 context retrieval
    prompts.py              prompt templates (versioned)
    run_model.py            call API / local model, save raw output
    repair_loop.py          test-feedback loop (C2, C3)
    evaluate.py             run SWE-bench harness, collect pass/fail
  results/
    raw/                    one JSON per run (prompt, response, patch, tokens, cost, time)
    summary.csv             one row per (model, config, task)
  analysis/
    analyze.ipynb           tables, plots, statistical tests
    failure_labels.csv      manual failure categorisation
  thesis/
    chapters/               LaTeX or Word chapters
    figures/""", CODE)]

s += [h("6. Output Structure")]
s += [p("<b>Per-run record</b> (results/raw/*.json): task_id, model, config, prompt hash, patch, resolved (true/false), "
        "rounds used, input/output tokens, cost (EUR), wall time (s), error type.")]
s += [p("<b>Final deliverables:</b>")]
s += bullets([
    "Thesis document (about 60-80 pages).",
    "Public or university-hosted repo with code, configs, and result CSV so results are reproducible.",
    "Figures: resolve-rate bar chart (model x config), cost vs. success scatter, failure-mode distribution.",
    "Defense slides (about 15-20 slides)."])

s += [h("7. Comparisons and Metrics")]
s += [table([
    ["Comparison", "Metric", "Method"],
    ["Config vs. config (C0 vs C1/C2/C3), per model", "Resolve rate (%)", "Paired comparison with McNemar's test; 95% bootstrap confidence intervals"],
    ["Model vs. model, per config", "Resolve rate (%)", "Same tests; report effect sizes"],
    ["Efficiency", "Cost per resolved issue, tokens, latency", "Descriptive stats + cost/success trade-off plot"],
    ["Patch quality", "Patch size (lines changed), partial-pass rate", "Descriptive stats"],
    ["Failure analysis", "Category counts", "Manual labelling of about 60 failed patches into a taxonomy (e.g. wrong location, wrong logic, syntax/format error, test-overfit, hallucinated API)"],
], [5, 4.3, 7.5])]

s += [h("8. 12-Week Timeline")]
s += [table([
    ["Weeks", "Work", "Milestone"],
    ["1", "Finalise topic and RQs with supervisor; set up repo, Docker, API keys", "Approved proposal"],
    ["2-3", "Literature review; choose subset, metrics, prompts", "Related-work draft"],
    ["4", "Build harness; pilot on 10 tasks; pin model versions", "Design frozen"],
    ["5-8", "Run all 1,200 experiments; write Methodology while running", "Complete results data"],
    ["9", "Statistical analysis, plots, failure labelling", "Results tables and figures"],
    ["10-11", "Write Results, Discussion, Introduction, Conclusion", "Full draft"],
    ["12", "Supervisor feedback, revisions, formatting, submission", "Final thesis"],
], [2, 10.3, 4.5])]

s += [h("9. Thesis Outline")]
s += bullets(["1 Introduction (motivation, RQs, contributions)",
              "2 Background and Related Work (APR, LLMs for code, SWE-bench, RAG)",
              "3 Methodology (benchmark, models, configs, metrics, setup)",
              "4 Implementation (pipeline, retrieval, feedback loop)",
              "5 Results (RQ1-RQ4)",
              "6 Discussion (interpretation, practical guidance)",
              "7 Threats to Validity and Limitations",
              "8 Conclusion and Future Work"])

s += [h("10. Risks and Mitigation")]
s += [table([
    ["Risk", "Mitigation"],
    ["Docker harness setup takes too long", "Start in week 1; fall back to BugsInPy or a smaller subset"],
    ["API cost overrun", "Pilot first to estimate cost; cap subset size; cache responses"],
    ["Benchmark contamination (data seen in training)", "State as limitation; optionally add a few recent issues"],
    ["Model versions change or are retired", "Pin versions, log all raw outputs, include one open-weight model"],
    ["Results show no improvement", "Still a valid finding; failure analysis carries the contribution"],
    ["Running out of time", "Freeze design in week 4; keep week 12 as buffer; write while experimenting"],
], [6.5, 10.3])]

SimpleDocTemplate("Thesis_Proposal.pdf", pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                  topMargin=2*cm, bottomMargin=2*cm, title="Master's Thesis Proposal").build(s)
