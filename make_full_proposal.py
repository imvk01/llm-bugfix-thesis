"""Full thesis proposal in the university template (sample proposal + "how to generate" guide)
-> Thesis_Proposal.docx, figures in results/proposal/.
    python3 src/analyze.py && python3 make_full_proposal.py
All numbers come from results/summary.csv, results/raw/ and results/analysis/*.csv."""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from analyze import CONFIGS, DATASETS, MODELS, load  # noqa: E402
from failures import CODEBOOK  # noqa: E402
from run import CONTEXT, FEEDBACK, PROMPT  # noqa: E402
from tasks import load_tasks  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

AN, FIG = ROOT / "results" / "analysis", ROOT / "results" / "proposal"
TITLE = ("Can Small and Low-Cost LLMs Fix Real Bugs? "
         "Context, Test Feedback and Cost on Old and New Benchmarks")
JOURNAL = "Empirical Software Engineering (Springer)"
# dataviz reference palette slots 1-5, one per model (validated light mode; contrast WARN -> every figure has a table)
MCOL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
BLUE = ["#86b6ef", "#3987e5", "#184f95"]  # sequential blue ramp, light -> dark
INK, MUTED = "#3d3d3a", "#8a8984"
SEQ = LinearSegmentedColormap.from_list("seq", ["#f0efec", "#86b6ef", "#184f95"])
NAMES, IDS = list(MODELS.values()), list(MODELS)
LOCAL = NAMES[:3]

# ---------------------------------------------------------------- data
read = lambda f: list(csv.DictReader((AN / f).open()))
RATE = {(r["model"], r["config"]): r for r in read("rates.csv")}
MC = read("mcnemar.csv")
BEN = {(r["model"], r["config"]): r for r in read("benchmarks.csv")}
COST = {(r["model"], r["config"]): r for r in read("cost.csv")}
runs, tasks = load()
N = len(tasks)
ok = {(MODELS[m], c): [int(runs[(m, c, t)]["passed"]) for t in tasks] for m in IDS for c in CONFIGS}
idx = defaultdict(list)
for i, t in enumerate(tasks):
    idx[t.split("/")[0]].append(i)
def rate(m, c): return 100 * sum(ok[(m, c)]) / N
def f1(x): return f"{x:.1f}"


def mc(m, ca, cb, mb=None):
    mb = mb or m
    return next(r for r in MC if (r["model_a"], r["config_a"], r["model_b"], r["config_b"]) == (m, ca, mb, cb))


def gain(m, ca, cb, mb=None): return rate(mb or m, cb) - rate(m, ca)
def sub(m, c, ids): return 100 * sum(ok[(m, c)][i] for i in ids) / len(ids)


KFIX = {c: Counter(sum(ok[(m, c)][i] for m in NAMES) for i in range(N)) for c in ("C0", "C3")}
OVER = {}
for m in NAMES:
    a, b = ok[(m, "C1")], ok[(m, "C2")]
    OVER[m] = dict(both=sum(x and y for x, y in zip(a, b)), c1=sum(x and not y for x, y in zip(a, b)),
                   c2=sum(y and not x for x, y in zip(a, b)),
                   union=sum(any(ok[(m, c)][i] for c in CONFIGS) for i in range(N)),
                   best=max(sum(ok[(m, c)]) for c in CONFIGS), c3=sum(ok[(m, "C3")]))
CUM = {m: [100 * sum(1 for t in tasks if runs[(mid, "C2", t)]["passed"] and int(runs[(mid, "C2", t)]["rounds"]) <= k) / N
           for k in (1, 2, 3)] for mid, m in MODELS.items()}
ROUNDS = {m: [sum(1 for t in tasks if runs[(mid, "C2", t)]["passed"] and runs[(mid, "C2", t)]["rounds"] == str(k))
              for k in (1, 2, 3)] for mid, m in MODELS.items()}

# ConDefects difficulty: AtCoder Beginner Contest problem letter (A easiest); ARC/AGC are harder contests
DIFF = defaultdict(list)
for i in idx["condefects"]:
    kind, letter = re.match(r"([a-z]+)\d+_([a-z0-9]+)", tasks[i].split("/")[1]).groups()
    DIFF[("ABC " + (letter.upper() if letter in "abcd" else "E-H")) if kind == "abc" else "ARC / AGC"].append(i)
DGROUPS = ["ABC A", "ABC B", "ABC C", "ABC D", "ABC E-H", "ARC / AGC"]

# RQ5: automatic outcome of every failed C3 run (the manual codebook labels refine a sample of these)
CATS = ["No change", "Gave up (no code)", "Broken code", "Runtime error", "Timeout", "Wrong result"]


def outcome(buggy, patch, fb):
    norm = lambda s: [l.strip() for l in s.splitlines() if l.strip()]
    if norm(buggy) == norm(patch):
        return "No change"
    if "imeout" in fb:
        return "Timeout"
    if "SyntaxError" in fb or "```" in patch or "no answer" in patch:
        prose = re.match(r"(I |I'|The |This |Without |Unfortunately|Sorry)", patch.lstrip())
        return "Gave up (no code)" if prose else "Broken code"
    if "AssertionError" in fb or "\nE   assert" in fb or ("Expected output" in fb and "Traceback" not in fb):
        return "Wrong result"
    return "Runtime error" if ("Traceback" in fb or "Error" in fb) else "Wrong result"


assert outcome("x=1", "x=1", "") == "No change" and outcome("a", "b", "AssertionError\nTraceback") == "Wrong result"
assert outcome("x=1", "I can't fix this", "SyntaxError") == "Gave up (no code)"
code = {t["id"]: t["code"] for t in load_tasks(list(DATASETS))}
FAIL = Counter()
for mid, m in MODELS.items():
    for f in (ROOT / "results" / "raw").glob(f"{mid.replace(':', '_')}__C3__*.json"):
        r = json.loads(f.read_text())
        if not r["passed"]:
            FAIL[(m, r["dataset"], outcome(code[r["task"]], r["patch"], r["feedback"]))] += 1
LABELS = list(csv.DictReader((ROOT / "results" / "failures" / "labels.csv").open()))

# ---------------------------------------------------------------- figures
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.grid": True,
                     "axes.grid.axis": "y", "grid.color": "#e8e7e2", "axes.axisbelow": True, "legend.frameon": False})
FIG.mkdir(parents=True, exist_ok=True)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)
    return FIG / name


def heat(ax, data, rows, cols, fmt):
    im = ax.imshow(data, cmap=SEQ, aspect="auto")
    ax.set_xticks(range(len(cols)), [c.replace(" (", "\n(") for c in cols])
    ax.set_yticks(range(len(rows)), rows)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    lo, hi = im.get_clim()
    for i, row in enumerate(data):
        for j, v in enumerate(row):
            ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=9,
                    color="white" if v > lo + 0.6 * (hi - lo) else INK)
    return im


def end_labels(ax, x, items, gap):
    """Direct labels at the line ends, pushed apart so they do not overlap."""
    ys = []
    for y, text in sorted(items):
        ys.append(max(y, ys[-1] + gap) if ys else y)
        ax.text(x, ys[-1], text, va="center", fontsize=8.5, color=INK)


def bars_ci(vals, cis, ylabel, name, ylim=None):
    fig, ax = plt.subplots(figsize=(7, 3.3))
    x = range(len(NAMES))
    ax.bar(x, vals, 0.6, color=MCOL)
    ax.errorbar(x, vals, yerr=[[v - l for v, l in zip(vals, cis[0])], [h - v for v, h in zip(vals, cis[1])]],
                fmt="none", ecolor=INK, lw=1, capsize=3)
    for i, v in enumerate(vals):
        ax.text(i, cis[1][i] + 1, f"{v:.1f}", ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_xticks(x, NAMES)
    ax.set_ylabel(ylabel)
    if ylim:
        ax.set_ylim(*ylim)
    return save(fig, name)


F = {}
# RQ1
F["1.1"] = bars_ci([rate(m, "C0") for m in NAMES], ([100 * float(RATE[(m, "C0")]["ci_low"]) for m in NAMES],
                   [100 * float(RATE[(m, "C0")]["ci_high"]) for m in NAMES]), "Bugs fixed with C0 (%)",
                   "fig1_1_c0_rates.png", (0, 70))
fig, ax = plt.subplots(figsize=(7, 3.3))
for k, (c, col, lab) in enumerate([("C0", BLUE[0], "C0 (code only)"), ("C3", BLUE[2], "C3 (examples + feedback)")]):
    v = [KFIX[c][n] for n in range(6)]
    ax.bar([n + (k - 0.5) * 0.38 for n in range(6)], v, 0.36, color=col, label=lab)
    for n, y in enumerate(v):
        ax.text(n + (k - 0.5) * 0.38, y + 3, str(y), ha="center", fontsize=8, color=INK)
ax.set_xticks(range(6), [f"{n}" for n in range(6)])
ax.set_xlabel("Number of the five models that fix the bug")
ax.set_ylabel("Bugs")
ax.legend(loc="upper right")
F["1.2"] = save(fig, "fig1_2_bug_difficulty.png")

# RQ2: strategies
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.grid(axis="x", visible=False)
for m, col in zip(NAMES, MCOL):
    ax.plot([1, 2, 3], CUM[m], color=col, lw=2, marker="o", ms=6, mec="white", mew=1.5)
end_labels(ax, 3.08, [(CUM[m][-1], f"{m}  {CUM[m][-1]:.1f}") for m in NAMES], 4)
ax.set_xticks([1, 2, 3], ["after round 1", "after round 2", "after round 3"])
ax.set_xlim(0.85, 3.75)
ax.set_ylabel("Bugs fixed with C2 (%)")
ax.set_ylim(0, 90)
F["2.2"] = save(fig, "fig2_2_feedback_rounds.png")

fig, ax = plt.subplots(figsize=(7, 3.4))
x = range(len(NAMES))
bot = [0] * len(NAMES)
for key, col, lab in [("both", MUTED, "fixed by both C1 and C2"), ("c2", BLUE[2], "only with test feedback (C2)"),
                      ("c1", BLUE[0], "only with examples (C1)")]:
    v = [100 * OVER[m][key] / N for m in NAMES]
    ax.bar(x, v, 0.6, bottom=bot, color=col, label=lab, edgecolor="white", linewidth=1)
    bot = [b + y for b, y in zip(bot, v)]
ax.scatter(x, [100 * OVER[m]["c3"] / N for m in NAMES], marker="D", s=36, color=INK, zorder=3, label="C3 (both combined)")
ax.set_xticks(x, NAMES)
ax.set_ylabel("Bugs (% of 604)")
ax.set_ylim(0, 100)
ax.legend(loc="upper left", fontsize=8)
F["2.1"] = save(fig, "fig2_1_c1_c2_overlap.png")

# RQ3: cost
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.grid(axis="x", visible=True, color="#e8e7e2")
for m, col in zip(NAMES, MCOL):
    for c, mk in zip(CONFIGS, "osD^"):
        xs, ys = float(COST[(m, c)]["sec_avg"]), rate(m, c)
        ax.scatter(xs, ys, s=46, color=col, marker=mk, edgecolor="white", linewidth=1.2, zorder=3)
    ax.text(float(COST[(m, "C0")]["sec_avg"]) * 0.93, rate(m, "C0"), m, ha="right", va="center", fontsize=8, color=INK)
for c, mk in zip(CONFIGS, "osD^"):
    ax.scatter([], [], marker=mk, color=MUTED, label=c)
ax.set_xscale("log")
ax.set_xlim(1, 70)
ax.set_xlabel("Average wall-clock seconds per bug (log scale)")
ax.set_ylabel("Bugs fixed (%)")
ax.legend(loc="upper right", ncol=4, fontsize=8, title="strategy (marker)", title_fontsize=8)
F["3.1"] = save(fig, "fig3_1_rate_vs_time.png")

fig, ax = plt.subplots(figsize=(7, 3.2))
for k, (m, col) in enumerate(zip(NAMES[3:], MCOL[3:])):
    v = [1000 * float(COST[(m, c)]["usd_per_fix"]) for c in CONFIGS]
    xs = [i + (k - 0.5) * 0.36 for i in range(4)]
    ax.bar(xs, v, 0.34, color=col, label=m)
    for xx, y in zip(xs, v):
        ax.text(xx, y + 0.05, f"{y:.2f}", ha="center", fontsize=8, color=INK)
ax.set_xticks(range(4), CONFIGS)
ax.set_ylabel("USD per 1,000 fixed bugs")
ax.legend(loc="upper left")
F["3.2"] = save(fig, "fig3_2_api_cost.png")

# RQ4: benchmarks
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.grid(axis="x", visible=False)
dn = list(DATASETS.values())
for i, (m, col) in enumerate(zip(NAMES, MCOL)):
    v = [sub(m, "C0", idx[d]) for d in DATASETS]
    offset = (i - (len(NAMES) - 1) / 2) * 0.09
    ax.scatter([j + offset for j in range(3)], v, color=col, s=42, edgecolor="white", linewidth=0.8,
               label=m, zorder=3)
ax.set_xticks(range(3), ["QuixBugs (n=40)", "HumanEvalFix (n=164)", "ConDefects (n=400)"])
ax.set_xlim(-0.4, 2.4)
ax.set_ylabel("Bugs fixed with C0 (%)")
ax.set_ylim(0, 100)
ax.legend(loc="upper right", ncol=2, fontsize=7)
F["4.1"] = save(fig, "fig4_1_benchmark_grouped.png")

fig, ax = plt.subplots(figsize=(7, 3.2))
ax.grid(axis="y", visible=False)
ax.grid(axis="x", visible=True, color="#e8e7e2")
for i, (m, col) in enumerate(zip(NAMES, MCOL)):
    g0, g3 = (100 * float(BEN[(m, c)]["gap"]) for c in ("C0", "C3"))
    y = len(NAMES) - 1 - i
    ax.plot([g0, g3], [y, y], color=MUTED, lw=2, zorder=1)
    ax.scatter(g0, y, s=60, facecolor="white", edgecolor=col, linewidth=2, zorder=3)
    ax.scatter(g3, y, s=60, color=col, zorder=3)
    ax.text(max(g0, g3) + 1.5, y, f"{g0:+.1f} to {g3:+.1f}", va="center", fontsize=8, color=INK)
ax.scatter([], [], s=50, facecolor="white", edgecolor=INK, label="C0")
ax.scatter([], [], s=50, color=INK, label="C3")
ax.set_yticks(range(len(NAMES)), NAMES[::-1])
ax.set_xlim(0, 65)
ax.set_xlabel("Gap: older benchmarks minus ConDefects (percentage points)")
ax.legend(loc="lower right")
F["4.2"] = save(fig, "fig4_2_gap_dumbbell.png")

# RQ5: failures
for key, rows, keyf, name in [("5.1", NAMES, lambda r, c: sum(v for (m, _, k), v in FAIL.items() if m == r and k == c),
                               "fig5_1_failures_model.png"),
                              ("5.2", dn, lambda r, c: sum(v for (_, d, k), v in FAIL.items()
                                                           if DATASETS[d] == r and k == c), "fig5_2_failures_bench.png")]:
    counts = [[keyf(r, c) for c in CATS] for r in rows]
    data = [[100 * v / max(1, sum(row)) for v in row] for row in counts]
    row_labels = [f"{r} (n={sum(row)})" for r, row in zip(rows, counts)]
    fig, ax = plt.subplots(figsize=(7, 0.55 * len(rows) + 1.2))
    heat(ax, data, row_labels, CATS, "{:.0f}%")
    F[key] = save(fig, name)

# ---------------------------------------------------------------- document
doc = Document()
for s in doc.sections:
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    s.left_margin = s.right_margin = Cm(2.3)
    s.top_margin = s.bottom_margin = Cm(2.0)
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(11)
st.paragraph_format.space_after = Pt(6)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
for h in ("Heading 1", "Heading 2", "Heading 3", "Title"):
    doc.styles[h].font.color.rgb = NAVY
    doc.styles[h].font.name = "Calibri"


def para(text, style=None, size=None, align=None, italic=False):
    p = doc.add_paragraph(style=style)
    for k, part in enumerate(re.split(r"\*\*", text)):
        r = p.add_run(part)
        r.bold, r.italic = k % 2 == 1, italic
        if size:
            r.font.size = Pt(size)
    if align:
        p.alignment = align
    return p


def bullets(items):
    for i in items:
        para(i, style="List Bullet")


def numbered(items):
    for i in items:
        para(i, style="List Number")


def H(text, lvl=1): doc.add_heading(text, lvl)
def pagebreak(): doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def shade(cell, hexcolor):
    tc = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexcolor)
    tc.append(sh)


def table(rows, widths=None, size=9):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.text = ""
            run = c.paragraphs[0].add_run(str(v))
            run.font.size = Pt(size)
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            if i == 0:
                run.bold, run.font.color.rgb = True, RGBColor(255, 255, 255)
                shade(c, "1F3A5F")
            elif i % 2 == 0:
                shade(c, "EEF2F7")
            if widths:
                c.width = Cm(widths[j])
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def caption(text):
    p = para(text, size=10)
    p.runs[0].bold = True
    p.paragraph_format.keep_with_next = True


def figure(num, title, text):
    doc.add_picture(str(F[num]), width=Cm(15.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(f"Figure {num}. {title}")
    para(text)


def tab(num, title, text, rows, widths=None):
    caption(f"Table {num}. {title}")
    table(rows, widths)
    para(text)


def ci(m, c):
    r = RATE[(m, c)]
    return f"{rate(m, c):.1f} [{100 * float(r['ci_low']):.1f}-{100 * float(r['ci_high']):.1f}]"


def sig(p): return f"{float(p):.1e}" + (" *" if float(p) < 0.05 else " n.s.")


H7, G7 = "Haiku 5.5", "GPT-5.4 mini"
api_total = sum(float(COST[(m, c)]["usd_total"]) for m in NAMES[3:] for c in CONFIGS)

# title page
for _ in range(4):
    doc.add_paragraph()
para(TITLE, size=20, align=WD_ALIGN_PARAGRAPH.CENTER).runs[0].bold = True
doc.paragraphs[-1].runs[0].font.color.rgb = NAVY
para("Master's Thesis Proposal", size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
for line in ["Submitted by: Vikash", "M.Sc. Software Engineering", "University of Europe for Applied Sciences", "",
             "Supervisor: Prof. Dr. Raja Hashim Ali", "Second Supervisor: Dr. Iftikhar Ahmed", "",
             f"Target journal: {JOURNAL}", "Date: 24 October 2026"]:
    para(line, size=12, align=WD_ALIGN_PARAGRAPH.CENTER).paragraph_format.space_after = Pt(2)
pagebreak()

H("Table of Contents")
for line in ["Abstract", "1. Introduction and Background", "2. Problem Statement", "3. Research Objectives",
             "4. Research Questions", "5. Theoretical Framework", "6. Methodology",
             "      6.1 Data Sources", "      6.2 Preprocessing Pipeline", "      6.3 Model and Strategy Design",
             "      6.4 Evaluation Metrics and Statistics", "      6.5 Tools and Infrastructure",
             "      6.6 Stepwise Methodology per Research Question", "7. Research Timeline",
             "8. Expected Contributions", "9. Results", "10. Threats to Validity",
             "References", "Appendix A-F"]:
    para(line).paragraph_format.space_after = Pt(1)
pagebreak()

H("Abstract")
para(f"Large language models (LLMs) can repair software bugs, but most reported results come from large commercial "
     f"models that many teams cannot afford or are not allowed to send their code to. This thesis asks how far small "
     f"open models that run on a laptop, and low-cost API models, can go in automated bug fixing, and which cheap "
     f"prompting strategies make the biggest difference. Five models are studied: Qwen2.5-Coder 1.5B, 3B and 7B, run "
     f"locally on a MacBook Air M1 with 8 GB RAM, and two low-cost API models, Claude Haiku 5.5 and GPT-5.4 mini. Each "
     f"model is tested on 604 Python bugs from three benchmarks (QuixBugs, HumanEvalFix and ConDefects) under four "
     f"strategies: the buggy code alone, code plus input/output examples, an iterative loop that returns failing test "
     f"output for up to three rounds, and both combined. A patch counts as a fix only if it passes all tests. In total "
     f"{len(runs):,} runs were executed for USD {api_total:.2f} in API fees. Results show that test feedback "
     f"is the strategy that helps every model (from +{gain('Qwen 1.5B', 'C0', 'C2'):.1f} to +{gain(G7, 'C0', 'C2'):.1f} points), "
     f"that input/output examples help the API models but not the small local ones, and that Qwen 7B fixes "
     f"{rate('Qwen 7B', 'C2'):.1f}% with C2 while Claude Haiku 5.5 reaches {rate(H7, 'C3'):.1f}% with C3 at USD "
     f"{1000 * float(COST[(H7, 'C3')]['usd_per_fix']):.2f} per 1,000 fixed bugs. All models score lower on ConDefects "
     f"than on the two older benchmarks; because benchmark composition differs, this is a benchmark-associated gap, not "
     f"a causal estimate of training-data contamination. The write-up is in progress for a journal article in {JOURNAL}.")

H("1. Introduction and Background")
para("Fixing bugs takes a large share of software maintenance time. Automated program repair (APR) tries to produce a "
     "patch for a faulty program without human help. Classic APR tools search for patches with templates or genetic "
     "programming and check each candidate against the test suite (Le Goues et al., 2019). Since 2021, LLMs trained on "
     "code (Chen et al., 2021) have changed the field: they can read a buggy function and write a corrected version "
     "directly, and studies report that they beat earlier APR tools on standard benchmarks (Xia et al., 2023; Jiang "
     "et al., 2023).")
para("Most of this evidence comes from large models behind paid APIs. For a small company, a student team or an "
     "organisation bound by data-protection rules such as the GDPR, two cheaper options matter more: small open-weight "
     "models that run on an ordinary laptop, and the low-cost tier of commercial APIs. How well these options work, and "
     "which simple strategies make them better, is much less studied. Two cheap strategies are promising. The first "
     "gives the model more context, for example input/output examples of the intended behaviour. The second runs the "
     "tests, sends the failure message back, and lets the model try again, similar to self-debugging (Chen et al., "
     "2024) and conversational repair (Xia and Zhang, 2024).")
para("A further concern is benchmark contamination. Public benchmarks such as QuixBugs (Lin et al., 2017) and "
     "HumanEvalFix (Muennighoff et al., 2024) may appear in model training data, so contamination is a plausible threat "
     "(Sallou et al., 2024). ConDefects (Wu et al., 2023), built from later AtCoder submissions, provides a newer "
     "comparison set. In this study, the results describe a benchmark-associated performance gap; because benchmark "
     "source, task type, size and tests also differ, the comparison cannot isolate contamination as its cause.")

H("2. Problem Statement")
para("Current knowledge about LLM-based bug fixing has four gaps:")
bullets(["Results are dominated by large, expensive models; small local models and low-cost API models are rarely "
         "compared under the same conditions.",
         "The benefit of cheap strategies (extra context, test feedback, or both) is usually reported for one model, so "
         "it is unclear whether it depends on model size.",
         "Cost, time and token use are seldom reported next to accuracy, although they decide whether a method is "
         "usable in practice.",
         "Many evaluations use older public benchmarks; differences in age, source, task type and tests make performance "
         "on newer bugs an open question."])
para("The central research problem is therefore: **How well can small local and low-cost API LLMs fix real bugs, which "
     "inexpensive strategies improve them, at what cost, and how do results vary across older public benchmarks and "
     "newer bugs?**")

H("3. Research Objectives")
bullets(["Build a reproducible pipeline that runs local and API models on validated Python bugs and checks every patch "
         "against its tests.",
         "Measure the baseline repair ability of five models of different size and type on 604 bugs.",
         "Quantify the effect of input/output examples, iterative test feedback and their combination, with paired "
         "significance tests.",
         "Report token use, monetary cost and run time per fixed bug, and derive practical recommendations.",
         "Compare repair results across older and newer benchmarks and summarize outcomes across the available ConDefects difficulty groups.",
         "Classify why generated patches fail, using automatic categories for all failures and a manual codebook for a "
         "random sample."])

H("4. Research Questions")
RQS = [("RQ1", "How well do the evaluated small local LLMs and low-cost API LLMs fix bugs from buggy code alone, and "
                "how does repair success vary across the evaluated model sizes and model/provider configurations?"),
       ("RQ2", "How much do input/output examples (context), an iterative test-feedback loop, and their combination "
                "improve repair success across the evaluated models?"),
       ("RQ3", "What are the costs in tokens, money and time per fixed bug, and which model-strategy pairs give the best "
                "cost-effectiveness for practitioners?"),
       ("RQ4", "How do repair results differ between the older public benchmarks and newer bugs in this study, and "
                "how do results vary across the available ConDefects difficulty groups?"),
       ("RQ5", "Why do generated patches fail, and do failure types differ between models and benchmarks?")]
bullets([f"**{k}:** {q}" for k, q in RQS])

H("5. Theoretical Framework")
bullets(["**Generate-and-validate program repair:** a candidate patch is produced and accepted only if it passes the "
         "test suite (Le Goues et al., 2019). This thesis uses the same acceptance rule; tests are the oracle.",
         "**Code language models and scaling:** larger models trained on more code generally perform better (Chen et al., "
         "2021; Hui et al., 2024). Comparing 1.5B, 3B and 7B models from one family supports a within-family size "
         "comparison; local/API differences also reflect model-family and provider characteristics.",
         "**In-context learning:** examples in the prompt can specify intended behaviour without retraining. Input/output "
         "examples act as a partial specification of the correct program.",
         "**Iterative refinement with execution feedback:** returning concrete failure messages lets the model correct "
         "itself, as in self-debugging (Chen et al., 2024) and ChatRepair (Xia and Zhang, 2024).",
         "**Benchmark contamination:** public benchmarks may overlap with training data; ConDefects offers a newer "
         "comparison, but benchmark differences cannot establish contamination as the cause (Wu et al., 2023; Sallou et al., 2024).",
         "**Paired experimental design:** every model and strategy is run on the same bugs, so differences are tested with "
         "the exact McNemar test (McNemar, 1947), Holm correction (Holm, 1979) and bootstrap confidence intervals "
         "(Efron and Tibshirani, 1993), following guidance for software engineering experiments (Wohlin et al., 2012)."])

H("6. Methodology")
H("6.1 Data Sources", 2)
table([["Benchmark", "Bugs", "Origin", "Tests"],
       ["QuixBugs (Lin et al., 2017)", "40", "Classic algorithms, one seeded bug each (2017)", "pytest cases"],
       ["HumanEvalFix (Muennighoff et al., 2024)", "164", "HumanEval functions with one injected bug (2023)",
        "assert-based checks"],
       ["ConDefects (Wu et al., 2023)", "400", "Real faulty AtCoder submissions, Oct 2021 - Jun 2024; random sample "
        "(seed 42) of the Python bugs", "stdin/stdout cases with time limit"]], [4.5, 1.2, 7.0, 3.5])
H("6.2 Preprocessing Pipeline", 2)
bullets(["Datasets are cloned at pinned commits; the ConDefects tests are extracted only for the 400 sampled bugs.",
         "Every bug is validated before use: the buggy version must fail and the reference fix must pass its tests.",
         "Each bug is converted into one prompt with the buggy code; for C1 and C3 a few input/output examples are "
         "taken from the tests.",
         "Model answers are parsed to extract the code block; the patched file is run from a temporary working "
         "directory with a time limit. Stdin/stdout tasks run with Python isolated mode (-I).",
         "Each run is saved as one JSON file (prompt, answer, patch, test output, tokens, time) so runs can be resumed "
         "and audited."])
H("6.3 Model and Strategy Design", 2)
table([["Model", "Type", "Setting"],
       ["Qwen2.5-Coder 1.5B / 3B / 7B (Hui et al., 2024)", "Small open-weight, local",
        "Ollama on MacBook Air M1 8 GB; temperature 0, seed 42, max. 1,500 output tokens, 4,096 context"],
       ["Claude Haiku 5.5 (claude-haiku-5-5)", "Low-cost API (Anthropic)",
        "Max. 1,500 output tokens; provider defaults for temperature and seed; USD 0.10 / 0.50 per 1M tokens in/out"],
       ["GPT-5.4 mini (gpt-5.4-mini-2026-03-17)", "Low-cost API (OpenAI)",
        "Max. 4,000 output tokens (room for hidden reasoning); provider defaults for temperature and seed; "
        "USD 0.75 / 4.50 per 1M tokens"]],
      [5.0, 3.6, 7.6])
table([["Strategy", "What the model receives"],
       ["C0 Baseline", "Buggy code and the instruction to fix it; one attempt"],
       ["C1 Context", "C0 plus input/output examples; one attempt"],
       ["C2 Test feedback", "C0; if the patch fails, the failing test output is sent back; up to 3 rounds"],
       ["C3 Combined", "C1 and C2 together"]], [3.5, 12.7])
H("6.4 Evaluation Metrics and Statistics", 2)
bullets(["**Resolve rate:** share of bugs whose final patch passes all tests, with 95% bootstrap confidence intervals "
         "(2,000 resamples over bugs, seed 42).",
         "**Paired comparisons:** exact McNemar test on bugs fixed by one condition but not the other; Holm correction "
         "over all 36 planned tests.",
         "**Feedback efficiency:** number of rounds needed per fixed bug.",
         "**Cost:** input/output tokens, USD at list prices, wall-clock seconds per bug and per fixed bug.",
         "**Benchmark gap:** resolve-rate difference between QuixBugs + HumanEvalFix and ConDefects, with bootstrap CI; "
         "report as benchmark-associated because age and composition are confounded. Summarize ConDefects outcomes by "
         "AtCoder difficulty group.",
         "**Failure analysis:** automatic outcome category for every failed run; manual codebook labels for a random "
         "sample of 100 failed C3 runs (20 per model)."])
H("6.5 Tools and Infrastructure", 2)
bullets(["Python 3, pytest, Ollama (local models), the official Anthropic and OpenAI Python SDKs.",
         "Analysis and figures: Python standard library, Matplotlib; documents generated by script.",
         "Hardware: MacBook Air M1, 8 GB RAM. Budget: EUR 50 for API calls (USD "
         f"{api_total:.2f} used).",
         "Code and results are maintained in github.com/imvk01/llm-bugfix-thesis (currently private; shared with the "
         "supervisors, public release after the licence checks in Appendix C). Every number in this proposal is "
         "reproduced by src/analyze.py and make_full_proposal.py."])
H("6.6 Stepwise Methodology per Research Question", 2)
numbered(["Prepare and validate the three benchmarks (604 bugs) and fix all random seeds.",
          "Run all 5 models x 4 strategies x 604 bugs (12,080 runs) with cached, resumable results.",
          "RQ1: compute C0 resolve rates with CIs per model and benchmark; compare neighbouring model sizes with McNemar.",
          "RQ2: compare C1, C2 and C3 with C0 and with each other per model (McNemar); record the feedback round in "
          "which each bug is fixed and measure C1/C2 overlap. Summarize variation across models; the current pairwise "
          "tests do not estimate a strategy-by-size interaction.",
          "RQ3: compute tokens, cost and time per fixed bug and derive recommendations for typical budgets.",
          "RQ4: report the older-benchmark/ConDefects performance gap with CIs and describe results across the available "
          "ConDefects difficulty groups; do not interpret this as a causal decomposition.",
          "RQ5: classify every failed C3 run automatically by model and benchmark; summarize the 100 codebook "
          "labels by model (20 per model). The sample is not benchmark-stratified. Labels are assigned by an AI "
          "assistant (Claude) with the codebook and re-checked once for consistency; there is no second rater.",
          "Write up results, threats to validity and practical guidance; prepare the journal manuscript."])

H("7. Research Timeline")
table([["Milestone", "Duration", "Period", "Status"],
       ["Literature review start, research design, benchmark preparation and validation", "2 weeks", "Weeks 1-2", "Done"],
       ["Experiment pipeline, local and API runs (12,080 runs)", "1 week", "Week 3", "Done"],
       ["Statistical analysis, figures, failure sample", "1 week", "Week 3", "Done"],
       ["Failure labelling (RQ5, done) and full literature review", "2 weeks", "Weeks 4-5", "In progress"],
       ["Methodology and Results chapters", "3 weeks", "Weeks 6-8", "Planned"],
       ["Discussion, Introduction, Conclusion; full draft to supervisor", "2 weeks", "Weeks 9-10", "Planned"],
       ["Revisions, reproducibility check, submission; journal manuscript", "2 weeks", "Weeks 11-12", "Planned"]],
      [8.0, 2.0, 2.8, 2.6])

H("8. Expected Contributions")
bullets(["A controlled comparison of small local and low-cost API LLMs for bug fixing on 604 validated bugs, with a "
         "reproducibility package for the 12,080-run study, subject to dataset and provider terms.",
         "Evidence on which cheap strategy (examples, test feedback, or both) is worth using for which model size, with "
         "paired significance tests.",
         "A cost model (tokens, USD, seconds per fixed bug) and concrete recommendations for teams with no budget, a "
         "small budget, or a need to keep code on their own machines.",
         "A comparison of repair performance across older benchmarks and newer bugs, alongside descriptive results for "
         "the available ConDefects difficulty groups.",
         "A failure taxonomy for patches from small and low-cost models, showing what to fix next.",
         "A pipeline designed to reproduce the study on an 8 GB laptop."])

H("9. Results")
para("The experiments are complete. The figures and tables report measured results; the RQ5 failure labels "
     "were assigned by an AI assistant (see Section 10). Percentages refer to the 604 bugs unless stated otherwise; * marks "
     "p < 0.05 after Holm correction.")

# RQ1
H("RQ1: Baseline repair ability and model scale", 2)
para(f"**{RQS[0][1]}**", italic=True)
para("Observed result: repair success rises within the Qwen family as model size increases. The low-cost API models "
     "outperform local models in this comparison, though cross-family differences are not attributable to size alone.")
figure("1.1", "Resolve rate with the buggy code only (C0), per model, with 95% bootstrap confidence intervals",
       f"The plain prompt already separates the models. Success grows from {rate('Qwen 1.5B', 'C0'):.1f}% for the "
       f"1.5B model to {rate('Qwen 7B', 'C0'):.1f}% for the 7B model, so each doubling of size adds roughly 8 to 13 "
       f"points. The two API models reach {rate(H7, 'C0'):.1f}% and {rate(G7, 'C0'):.1f}%, and their intervals overlap.")
tab("1.1", "C0 resolve rate per benchmark (%) and overall with 95% CI",
    "All models do worst on ConDefects. The local models keep the same order on every benchmark, while the two API "
    "models swap places: GPT-5.4 mini is ahead on QuixBugs and ConDefects, Haiku 5.5 on HumanEvalFix.",
    [["Model", "QuixBugs (40)", "HumanEvalFix (164)", "ConDefects (400)", "All 604 [95% CI]"]]
    + [[m] + [f1(sub(m, "C0", idx[d])) for d in DATASETS] + [ci(m, "C0")] for m in NAMES], [3.2, 2.6, 3.2, 3.0, 4.2])
figure("1.2", "How many of the five models fix each bug, with C0 and with C3",
       f"With the plain prompt, {KFIX['C0'][0]} bugs ({100 * KFIX['C0'][0] / N:.0f}%) are fixed by no model and only "
       f"{KFIX['C0'][5]} by all five. With examples and feedback (C3) the number of bugs that no model fixes falls to "
       f"{KFIX['C3'][0]}. This shows a hard core of bugs that remains out of reach for every model in the study.")
rows = [["Comparison (C0)", "Only smaller fixes", "Only larger fixes", "Difference (pts)", "p (Holm)"]]
for a, b in zip(NAMES, NAMES[1:]):
    r = mc(a, "C0", "C0", b)
    rows.append([f"{a} vs {b}", r["only_a"], r["only_b"], f"{gain(a, 'C0', 'C0', b):+.1f}", sig(r["p_holm"])])
tab("1.2", "Paired McNemar tests between neighbouring models with C0",
    "Every step up in local model size is significant, and so is the step from the 7B model to Haiku 5.5. The two API "
    "models do not differ significantly with the plain prompt.", rows, [4.6, 2.8, 2.8, 2.8, 3.2])

# RQ2
H("RQ2: Effect of context, test feedback and their combination", 2)
para(f"**{RQS[1][1]}**", italic=True)
para("Observed result: test feedback is the most effective strategy for every model. Input/output examples help the API "
     "models but not the small local models, and combining both (C3) beats feedback alone only for the strongest model.")
tab("2.1", "Resolve rate (%) of every model and strategy with 95% CI",
    "This is the main result table of the thesis. Every model reaches its best value with C2 or C3; the 1.5B model gains "
    "less than 3 points from any strategy, while Haiku 5.5 gains more than 27.",
    [["Model", *CONFIGS]] + [[m] + [ci(m, c) for c in CONFIGS] for m in NAMES], [3.2, 3.2, 3.2, 3.2, 3.2])
figure("2.1", "Overlap of bugs fixed with examples (C1) and with test feedback (C2); diamond = observed C3 result",
       "Most bugs fixed with examples are also fixed with feedback, and feedback adds more unique fixes. The union of "
       "C1/C2 fixes is an oracle upper bound: this experiment does not evaluate a selector that chooses a strategy per "
       "bug. Running multiple strategies also adds time and API cost (n=604 bugs per model).")
rows = [["Model", "C1 vs C0 (pts)", "p (Holm)", "C2 vs C0 (pts)", "p (Holm)", "C3 vs C2 (pts)", "p (Holm)"]]
for m in NAMES:
    rows.append([m] + [x for a, b in (("C0", "C1"), ("C0", "C2"), ("C2", "C3"))
                       for x in (f"{gain(m, a, b):+.1f}", sig(mc(m, a, b)["p_holm"]))])
tab("2.2", "Paired McNemar tests of each strategy step per model",
    "Feedback (C2) is significant for all five models. Examples (C1) are significant only for the two API models, and "
    "adding examples on top of feedback (C3 vs C2) only for Haiku 5.5.", rows, [2.8, 2.2, 2.3, 2.2, 2.3, 2.2, 2.3])
figure("2.2", "Cumulative resolve rate with test feedback (C2) after each round",
       f"For the local models round 1 equals the plain prompt and the second round adds most of the gain. The API models "
       f"keep improving in round 3: Haiku 5.5 goes from {CUM[H7][0]:.1f}% to {CUM[H7][1]:.1f}% to {CUM[H7][2]:.1f}%. "
       f"A fourth round could still help the API models, which the thesis will discuss.")

# RQ3
H("RQ3: Cost-effectiveness", 2)
para(f"**{RQS[2][1]}**", italic=True)
para("Observed result: the API models are both much more accurate and much faster than local models on this laptop, at "
     "a cost of fractions of a cent per fixed bug; local models remain useful when code must not leave the machine.")
figure("3.1", "Resolve rate against average time per bug for every model (colour) and strategy (marker)",
       f"Points further up and to the left are better. In this measured setup, API mean time per bug ranges from "
       f"{min(float(COST[(m, c)]['sec_avg']) for m in NAMES[3:] for c in CONFIGS):.1f} to "
       f"{max(float(COST[(m, c)]['sec_avg']) for m in NAMES[3:] for c in CONFIGS):.1f} seconds (per fixed bug: see "
       f"Table 3.1) and API models fix the most bugs. API and local runtimes were measured under different execution "
       f"conditions."
       " Among local models the 7B model is the best choice; the 1.5B model is not faster per fixed bug.")
rows = [["Model", "Config", "Fixed", "Tokens in / out (M)", "USD total", "USD / fixed bug", "s / fixed bug"]]
for m in NAMES:
    for c in CONFIGS:
        k = COST[(m, c)]
        rows.append([m, c, k["fixed"], f"{int(k['tokens_in']) / 1e6:.2f} / {int(k['tokens_out']) / 1e6:.2f}",
                     f"{float(k['usd_total']):.3f}", f"{float(k['usd_per_fix']):.5f}", k["sec_per_fix"]])
tab("3.1", "Tokens, cost and time for all 20 model-strategy pairs (604 bugs each)",
    f"Local models cost nothing in API fees (electricity is ignored). All API runs together cost USD {api_total:.2f}, "
    "about a tenth of the thesis budget.", rows, [2.8, 1.4, 1.4, 3.2, 2.2, 2.6, 2.4])
figure("3.2", "API cost per 1,000 fixed bugs by strategy",
       "Haiku 5.5 is five to six times cheaper per fixed bug than GPT-5.4 mini at every strategy. Feedback raises the "
       "cost per fix by half to two thirds, because failing bugs use extra rounds.")
best = lambda pool, key, rev: (max if rev else min)(((m, c) for m in pool for c in CONFIGS), key=key)
rec = [("Highest success, any budget", best(NAMES, lambda k: rate(*k), True)),
       ("Code must stay on the laptop (no API)", best(LOCAL, lambda k: rate(*k), True)),
       ("Lowest API cost per fixed bug", best(NAMES[3:], lambda k: float(COST[k]["usd_per_fix"]), False)),
       ("Fastest local option per fixed bug", best(LOCAL, lambda k: float(COST[k]["sec_per_fix"]), False))]
tab("3.2", "Recommended model and strategy for typical situations (derived from Table 3.1)",
    "These recommendations will be the practical guidance chapter of the thesis.",
    [["Situation", "Recommended", "Bugs fixed", "USD / 1,000 fixes", "s / fixed bug"]]
    + [[s, f"{m} {c}", f"{rate(m, c):.1f}%", f"{1000 * float(COST[(m, c)]['usd_per_fix']):.2f}",
        COST[(m, c)]["sec_per_fix"]] for s, (m, c) in rec], [5.4, 3.2, 2.2, 2.8, 2.4])

# RQ4: benchmarks
H("RQ4: Older benchmarks versus newer bugs", 2)
para(f"**{RQS[3][1]}**", italic=True)
para("Observed result: every model scores lower on ConDefects than on QuixBugs and HumanEvalFix. Difficulty-group "
     "results are descriptive within ConDefects; these data do not estimate how much difficulty explains the "
     "older/newer benchmark gap.")
figure("4.1", "C0 resolve rate on each benchmark (grouped dots; sample sizes shown)",
       f"Resolve rates are lower on ConDefects in this comparison. Qwen 7B fixes {100 * float(BEN[('Qwen 7B', 'C0')]['QuixBugs']):.0f}% "
       f"of QuixBugs but only {100 * float(BEN[('Qwen 7B', 'C0')]['ConDefects']):.1f}% of ConDefects bugs.")
rows = [["Model", "Gap C0 (pts) [95% CI]", "Gap C3 (pts) [95% CI]"]]
for m in NAMES:
    rows.append([m] + [f"{100 * float(BEN[(m, c)]['gap']):+.1f} [{100 * float(BEN[(m, c)]['gap_ci_low']):+.1f}, "
                       f"{100 * float(BEN[(m, c)]['gap_ci_high']):+.1f}]" for c in ("C0", "C3")])
tab("4.1", "Benchmark-associated gap between older benchmarks (QuixBugs + HumanEvalFix) and ConDefects",
    "The intervals summarize uncertainty in the measured gaps; they do not identify benchmark age or contamination as the cause.", rows, [4.0, 6.0, 6.0])
figure("4.2", "Benchmark-associated gap with C0 (open circle) and C3 (filled)",
       "Feedback and examples shrink the gap most for the API models, because they help most on ConDefects. For local "
       "models the gap barely changes.")
tab("4.2", "ConDefects C0 resolve rate by available AtCoder difficulty group (n shown; descriptive)",
    "These groups describe ConDefects outcomes. Difficulty is not measured comparably for the other benchmarks, so this "
    "table cannot separate difficulty from benchmark composition or test a contamination effect.",
    [["Group", "Bugs", *NAMES]] + [[g, len(DIFF[g])] + [f1(sub(m, "C0", DIFF[g])) for m in NAMES] for g in DGROUPS],
    [2.6, 1.4, 2.4, 2.4, 2.4, 2.4, 2.6])

# RQ5: failures
H("RQ5: Why patches fail", 2)
para(f"**{RQS[4][1]}**", italic=True)
nfail = sum(FAIL.values())
para("Observed result: the smallest model often fails to locate the bug and returns the code unchanged, while larger "
     "models mostly produce running code with a wrong result, that is, they misunderstand the task logic. Crashes, "
     "timeouts and broken code are rare for all models.")
figure("5.1", f"Automatic outcome of all {nfail:,} failed C3 runs, per model (% of that model's failures)",
       "Categories are assigned from the patch and the test output. About half of the 1.5B model's failures return the "
       "buggy code unchanged, so the model does not find the bug at all. The larger models fail mainly with code that "
       "runs but gives a wrong result. Haiku 5.5 is different: more than a third of its failures are answers where it "
       "declines to guess and asks for the problem statement instead of returning code.")
tab("5.1", "Codebook for the 100 sampled failures (20 per model)",
    "The codebook labels refine the automatic categories, for example by separating a wrong fix at the right location "
    "from an edit in the wrong place.", [["Label", "Meaning"]] + [
        [c.strip() for c in line.strip("|").split("|")] for line in CODEBOOK.splitlines()[2:]], [3.5, 12.7])
figure("5.2", "Automatic failure outcome per benchmark, all models pooled",
       "On every benchmark most failures are wrong results. ConDefects has by far the most unchanged code (a third of "
       "its failures), which shows that in competition code the models often do not locate the bug at all.")
done = [r for r in LABELS if r["label"].strip()]
labs = [line.split("|")[1].strip() for line in CODEBOOK.splitlines()[2:]]
cnt = Counter((r["model"], r["label"].strip().upper()) for r in done)
rows = [["Model"] + labs] + [[m] + [str(cnt[(mid, lab)]) if done else "-" for lab in labs] for mid, m in MODELS.items()]
rows.append(["All"] + [str(sum(cnt[(mid, lab)] for mid in MODELS)) for lab in labs])
tot = Counter(r["label"].strip().upper() for r in done)
cosmetic = sum(1 for r in done if r["label"] == "NO_CHANGE" and r["auto_hint"] != "NO_CHANGE")  # edited, but no real change
tab("5.2", f"Codebook labels of the sampled failures per model ({len(done)} of {len(LABELS)} cases)",
    f"The largest group is NO_CHANGE ({tot['NO_CHANGE']} cases). In {cosmetic} of them the model did edit the file, but "
    f"only reformatted it, removed comments or appended its own test calls, and then presented this as a fix. This is "
    f"most common for the local models. Haiku 5.5 gave up in half of its sampled failures, while GPT-5.4 mini most "
    f"often attempted a real fix at the right place that was wrong (WRONG_FIX) or rewrote the program. "
    f"The labels were assigned by an AI assistant (Claude) using the codebook and re-checked once for consistency; no independent human rating was done. The 100 cases and their labels are published so that others can check them.", rows)

H("10. Threats to Validity")
bullets(["**Internal:** passing all tests does not prove that a patch is correct (overfitting to tests). ConDefects uses "
         "the full AtCoder test sets, which reduces this risk; a manual check of a sample is planned.",
         "**Self-written tests:** on HumanEvalFix some models append their own test calls to the function; if "
         "their own test is wrong, a correct fix can still fail (seen in the failure sample). The thesis reports how often "
         "this happens.",
         "**Execution safety:** generated code runs in temporary directories with time limits (stdin/stdout tasks "
         "in Python isolated mode), not in a full operating-system sandbox or container.",
         "**Failure labels:** the codebook labels were assigned by an AI assistant and re-checked once for "
         "consistency; there is no independent human rating and no agreement measure, so the RQ5 label counts are "
         "exploratory. The codebook, cases and labels are published for checking.",
         "**Construct:** the API models do not allow temperature 0, so repeated runs may differ slightly; the local "
         "models are deterministic (temperature 0, seed 42).",
         "**External:** only Python, single-file programs and one open model family are studied; results may not "
         "transfer to large multi-file projects such as SWE-bench (Jimenez et al., 2024).",
         "**Contamination:** training data of the models is unknown; the old-versus-new comparison gives indirect "
         "evidence only.",
         "**Conclusion:** 36 paired tests are corrected with the Holm method; confidence intervals are reported for "
         "all rates."])

H("References")
for ref in [
    "Chen, M., Tworek, J., Jun, H., et al. (2021). Evaluating Large Language Models Trained on Code. arXiv:2107.03374.",
    "Chen, X., Lin, M., Schärli, N., & Zhou, D. (2024). Teaching Large Language Models to Self-Debug. ICLR 2024.",
    "Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall.",
    "Holm, S. (1979). A Simple Sequentially Rejective Multiple Test Procedure. Scandinavian Journal of Statistics, 6(2), "
    "65-70.",
    "Hui, B., Yang, J., Cui, Z., et al. (2024). Qwen2.5-Coder Technical Report. arXiv:2409.12186.",
    "Jiang, N., Liu, K., Lutellier, T., & Tan, L. (2023). Impact of Code Language Models on Automated Program Repair. "
    "ICSE 2023.",
    "Jimenez, C. E., Yang, J., Wettig, A., et al. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub "
    "Issues? ICLR 2024.",
    "Le Goues, C., Pradel, M., & Roychoudhury, A. (2019). Automated Program Repair. Communications of the ACM, 62(12), "
    "56-65.",
    "Lin, D., Koppel, J., Chen, A., & Solar-Lezama, A. (2017). QuixBugs: A Multi-Lingual Program Repair Benchmark Set "
    "Based on the Quixey Challenge. SPLASH Companion 2017.",
    "McNemar, Q. (1947). Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages. "
    "Psychometrika, 12(2), 153-157.",
    "Muennighoff, N., Liu, Q., Zebaze, A., et al. (2024). OctoPack: Instruction Tuning Code Large Language Models. "
    "ICLR 2024.",
    "Sallou, J., Durieux, T., & Panichella, A. (2024). Breaking the Silence: the Threats of Using LLMs in Software "
    "Engineering. ICSE-NIER 2024.",
    "Wohlin, C., Runeson, P., Höst, M., Ohlsson, M. C., Regnell, B., & Wesslén, A. (2012). Experimentation in Software "
    "Engineering. Springer.",
    "Wu, Y., Li, Z., Zhang, J. M., & Liu, Y. (2023). ConDefects: A New Dataset to Address the Data Leakage Concern for "
    "LLM-based Fault Localization and Program Repair. arXiv:2310.16253 (FSE 2024 Companion).",
    "Xia, C. S., Wei, Y., & Zhang, L. (2023). Automated Program Repair in the Era of Large Pre-trained Language Models. "
    "ICSE 2023.",
    "Xia, C. S., & Zhang, L. (2024). Automated Program Repair via Conversation: Fixing 162 out of 337 Bugs for $0.42 "
    "Each using ChatGPT. ISSTA 2024."]:
    p = para(ref, size=10)
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.8), Cm(-0.8)

H("Appendix")
H("A. Dataset Statistics", 2)
table([["Benchmark", "Bugs", "Language", "Bug source", "Years", "Avg. lines of buggy code"]]
      + [[DATASETS[d], len(idx[d]), "Python", s, y,
          f"{sum(len(code[tasks[i]].splitlines()) for i in idx[d]) / len(idx[d]):.0f}"]
         for d, s, y in [("quixbugs", "seeded", "2017"), ("humanevalfix", "injected", "2023"),
                         ("condefects", "real submissions", "2021-2024")]])
H("B. Generation Settings", 2)
table([["Setting", "Local models (Ollama)", "Claude Haiku 5.5", "GPT-5.4 mini"],
       ["Temperature / seed", "0 / 42", "default (not settable with thinking off)", "default"],
       ["Max. output tokens", "1,500", "1,500", "4,000"],
       ["Context window used", "4,096", "default", "default"],
       ["Feedback rounds (C2, C3)", "max. 3", "max. 3", "max. 3"],
       ["Retries on API errors", "-", "8 (SDK)", "8 (SDK)"],
       ["Model identifier", "qwen2.5-coder:1.5b / 3b / 7b (Ollama tags)", "claude-haiku-5-5", "gpt-5.4-mini-2026-03-17"],
       ["Run period", "16-21 October 2026", "21 October 2026", "21 October 2026"],
       ["Prices used for cost", "-", "list price, October 2026", "list price, October 2026"]])
H("C. Ethical Review and Data Use", 2)
bullets(["No human participants or personal data are involved; all benchmarks are public research datasets.",
         "Dataset code is treated as untrusted and executed in temporary working directories with time limits; this is not a full OS security sandbox.",
         "API keys are kept in environment variables and never stored in the repository.",
         "Running small models locally is evaluated explicitly as an option for teams that may not send code to third "
         "parties (e.g. GDPR); the thesis reports the accuracy cost of that choice.",
         "Dataset licences: QuixBugs (MIT), HumanEvalFix from HumanEvalPack (MIT), ConDefects data (CC BY-SA 4.0, "
         "toolkit MIT). A public release links to the upstream datasets, keeps their notices, and releases benchmark "
         "code contained in prompts and results only under the original licences with attribution.",
         "API use follows the providers' terms; outputs are used for evaluation only, not to train other models.",
         "Applicable university rules on AI tool use are followed, with disclosure where required (including the "
         "AI-assigned failure labels)."])
H("D. Model Evaluation Tables: all 36 paired McNemar tests", 2)
table([["A", "B", "Only A", "Only B", "B - A (pts)", "p (Holm)"]]
      + [[f"{r['model_a']} {r['config_a']}", f"{r['model_b']} {r['config_b']}", r["only_a"], r["only_b"],
          f"{gain(r['model_a'], r['config_a'], r['config_b'], r['model_b']):+.1f}", sig(r["p_holm"])] for r in MC],
      size=8)
H("E. Technical Environment", 2)
bullets(["MacBook Air M1 (2020), 8 GB RAM, macOS; Ollama 0.40.4 with Qwen2.5-Coder default (Q4 quantised) tags: "
         "qwen2.5-coder:1.5b (ID d7372fd82851), qwen2.5-coder:3b (f72c60cabf62), qwen2.5-coder:7b (dae161e27b0e).",
         "Python 3.14.4; pinned packages in requirements.txt (pytest 9.1.1, anthropic 1.17.0, openai 3.35.1, "
         "matplotlib 3.10.9, python-docx 1.2.0).",
         f"Total compute: about 49 hours for the 7,248 local runs; API runs a few hours; API cost USD {api_total:.2f}.",
         "Repository: github.com/imvk01/llm-bugfix-thesis (raw results in results/raw/, analysis in results/analysis/)."])

H("F. Prompts", 2)
para("The exact prompt templates from src/run.py. {code} is the buggy program, {examples} the input/output examples "
     "(C1, C3 only), and {feedback} the last 1,000 characters of the failing test output (C2, C3, rounds 2-3).")
for name, text in [("Initial prompt (all strategies)", PROMPT), ("Added for C1 and C3", CONTEXT),
                   ("Feedback message (C2 and C3, after a failed round)", FEEDBACK)]:
    para(f"**{name}**", size=10)
    mono = doc.add_paragraph()
    run_ = mono.add_run(text.strip("\n"))
    run_.font.name, run_.font.size = "Courier New", Pt(9)

out = ROOT / "Thesis_Proposal.docx"
doc.core_properties.title, doc.core_properties.author = TITLE, "Vikash"
doc.save(out)
print("wrote", out.name, "and", len(F), "figures in", FIG.relative_to(ROOT))
