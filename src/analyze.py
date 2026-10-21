"""Analysis of results/summary.csv -> results/analysis/ (report.md, CSV tables, figures).

    python3 src/analyze.py

- resolve rate per model x config, with 95% bootstrap CIs (tasks resampled, 2000x, seed 42)
- exact McNemar tests on paired outcomes (same 604 bugs), Holm-corrected:
  configs within a model (RQ2) and neighbouring models within a config (RQ1)
- per-benchmark rates and the old-vs-new gap (contamination check, RQ1)
- cost and time per fixed bug (RQ3), feedback rounds needed (RQ2)
"""
import csv
import random
from collections import defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "analysis"

# summary.csv model id -> short name, in size/strength order
MODELS = {"qwen2.5-coder:1.5b": "Qwen 1.5B", "qwen2.5-coder:3b": "Qwen 3B", "qwen2.5-coder:7b": "Qwen 7B",
          "claude-haiku-5-5": "Haiku 5.5", "gpt-5.4-mini-2026-03-17": "GPT-5.4 mini"}
CONFIGS = ["C0", "C1", "C2", "C3"]
DATASETS = {"quixbugs": "QuixBugs", "humanevalfix": "HumanEvalFix", "condefects": "ConDefects"}
PRICE = {"claude-haiku-5-5": (0.10, 0.50), "gpt-5.4-mini-2026-03-17": (0.75, 4.50)}  # $ per 1M tokens in/out, Oct 2026
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]  # dataviz reference palette, validated (light)
B, SEED = 2000, 42


def mcnemar(b, c):
    """Exact two-sided McNemar p-value; b, c = discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def holm(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def boot_ci(values, rng):
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return means[int(0.025 * B)], means[int(0.975 * B) - 1]


def pct(x):
    return f"{100 * x:.1f}"


def load():
    rows = list(csv.DictReader((ROOT / "results" / "summary.csv").open()))
    runs = {}
    for r in rows:
        if r["model"] in MODELS:
            r["passed"] = r["passed"] == "True"
            runs[(r["model"], r["config"], r["task"])] = r
    tasks = sorted({k[2] for k in runs})
    missing = [(m, c) for m in MODELS for c in CONFIGS for t in tasks if (m, c, t) not in runs]
    assert not missing, f"incomplete runs, e.g. {missing[:3]}"
    return runs, tasks


def main():
    assert mcnemar(0, 0) == 1.0 and abs(mcnemar(10, 0) - 2 / 1024) < 1e-12 and holm([0.01, 0.04]) == [0.02, 0.04]
    runs, tasks = load()
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    ok = {(m, c): [int(runs[(m, c, t)]["passed"]) for t in tasks] for m in MODELS for c in CONFIGS}
    md = [f"# Results analysis\n\n{len(tasks)} bugs x {len(MODELS)} models x {len(CONFIGS)} configs "
          f"= {len(runs)} runs. 95% CIs: bootstrap over bugs ({B} resamples, seed {SEED}).\n"]

    # --- resolve rates ---
    rates = {}
    with (OUT / "rates.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["model", "config", "fixed", "n", "rate", "ci_low", "ci_high"])
        md.append("## Resolve rate (% of bugs fixed, [95% CI])\n\n| Model | " + " | ".join(CONFIGS) + " |\n|---|"
                  + "---|" * len(CONFIGS))
        for m, name in MODELS.items():
            cells = []
            for c in CONFIGS:
                v = ok[(m, c)]
                lo, hi = boot_ci(v, rng)
                rates[(m, c)] = (sum(v) / len(v), lo, hi)
                w.writerow([name, c, sum(v), len(v), round(sum(v) / len(v), 4), round(lo, 4), round(hi, 4)])
                cells.append(f"{pct(sum(v) / len(v))} [{pct(lo)}-{pct(hi)}]")
            md.append(f"| {name} | " + " | ".join(cells) + " |")

    # --- McNemar ---
    pairs = [(m, a, m, b) for m in MODELS for a, b in [("C0", "C1"), ("C0", "C2"), ("C0", "C3"), ("C2", "C3")]]
    ms = list(MODELS)
    pairs += [(ms[i], c, ms[i + 1], c) for c in CONFIGS for i in range(len(ms) - 1)]
    tests = []
    for m1, c1, m2, c2 in pairs:
        x, y = ok[(m1, c1)], ok[(m2, c2)]
        b = sum(1 for p, q in zip(x, y) if p and not q)  # only the first fixes it
        c = sum(1 for p, q in zip(x, y) if q and not p)  # only the second fixes it
        tests.append([MODELS[m1], c1, MODELS[m2], c2, b, c, (sum(y) - sum(x)) / len(x), mcnemar(b, c)])
    for t, p in zip(tests, holm([t[-1] for t in tests])):
        t.append(p)
    with (OUT / "mcnemar.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["model_a", "config_a", "model_b", "config_b", "only_a", "only_b", "diff", "p", "p_holm"])
        w.writerows([*t[:6], round(t[6], 4), f"{t[7]:.2e}", f"{t[8]:.2e}"] for t in tests)
    md.append(f"\n## Paired comparisons (exact McNemar, Holm-corrected over {len(tests)} tests)\n\n"
              "`only A` / `only B` = bugs fixed by one side but not the other.\n\n"
              "| A | B | only A | only B | B - A (pts) | p (Holm) | |\n|---|---|---|---|---|---|---|")
    for a, ca, b_, cb, x, y, d, _, ph in tests:
        md.append(f"| {a} {ca} | {b_} {cb} | {x} | {y} | {100 * d:+.1f} | {ph:.1e} | {'*' if ph < 0.05 else 'n.s.'} |")

    # --- per benchmark + contamination gap ---
    idx = defaultdict(list)
    for i, t in enumerate(tasks):
        idx[t.split("/")[0]].append(i)
    old = idx["quixbugs"] + idx["humanevalfix"]
    md.append("\n## Per benchmark (C0 and C3, %) and old-vs-new gap\n\n"
              "Gap = (QuixBugs + HumanEvalFix) minus ConDefects, 95% bootstrap CI.\n\n"
              "| Model | Config | " + " | ".join(DATASETS.values()) + " | Gap (pts) |\n|---|---|" + "---|" * 4)
    with (OUT / "benchmarks.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["model", "config", *DATASETS.values(), "gap", "gap_ci_low", "gap_ci_high"])
        for m, name in MODELS.items():
            for c in CONFIGS:
                v = ok[(m, c)]
                r = {d: sum(v[i] for i in idx[d]) / len(idx[d]) for d in DATASETS}
                o, n = [v[i] for i in old], [v[i] for i in idx["condefects"]]
                gaps = sorted(sum(rng.choice(o) for _ in o) / len(o) - sum(rng.choice(n) for _ in n) / len(n)
                              for _ in range(B))
                gap = sum(o) / len(o) - sum(n) / len(n)
                lo, hi = gaps[int(0.025 * B)], gaps[int(0.975 * B) - 1]
                w.writerow([name, c, *(round(r[d], 4) for d in DATASETS), round(gap, 4), round(lo, 4), round(hi, 4)])
                if c in ("C0", "C3"):
                    md.append(f"| {name} | {c} | " + " | ".join(pct(r[d]) for d in DATASETS)
                              + f" | {100 * gap:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] |")

    # --- cost / time / rounds ---
    md.append("\n## Cost and time per fixed bug\n\nLocal models: $0 (electricity ignored), MacBook Air M1 8 GB. "
              "API prices: list price per 1M tokens, Oct 2026.\n\n"
              "| Model | Config | Fixed | Total $ | $ per fix | Avg s per bug | s per fix |\n|---|---|---|---|---|---|---|")
    with (OUT / "cost.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["model", "config", "fixed", "usd_total", "usd_per_fix", "sec_avg", "sec_per_fix",
                    "tokens_in", "tokens_out"])
        for m, name in MODELS.items():
            pin, pout = PRICE.get(m, (0, 0))
            for c in CONFIGS:
                rs = [runs[(m, c, t)] for t in tasks]
                ti, to = sum(int(r["tokens_in"]) for r in rs), sum(int(r["tokens_out"]) for r in rs)
                usd, sec, fixed = (ti * pin + to * pout) / 1e6, sum(float(r["seconds"]) for r in rs), sum(ok[(m, c)])
                w.writerow([name, c, fixed, round(usd, 4), round(usd / fixed, 6), round(sec / len(rs), 1),
                            round(sec / fixed, 1), ti, to])
                md.append(f"| {name} | {c} | {fixed} | {usd:.3f} | {usd / fixed:.5f} | {sec / len(rs):.1f} | {sec / fixed:.1f} |")

    md.append("\n## Feedback rounds needed (fixed bugs, C2 and C3)\n\n| Model | Config | round 1 | round 2 | round 3 |\n|---|---|---|---|---|")
    for m, name in MODELS.items():
        for c in ("C2", "C3"):
            n = [sum(1 for t in tasks if runs[(m, c, t)]["passed"] and runs[(m, c, t)]["rounds"] == str(k)) for k in (1, 2, 3)]
            md.append(f"| {name} | {c} | " + " | ".join(map(str, n)) + " |")

    (OUT / "report.md").write_text("\n".join(md) + "\n")
    figures(rates, ok, idx)
    print(f"wrote {OUT.relative_to(ROOT)}/: report.md, rates.csv, mcnemar.csv, benchmarks.csv, cost.csv, *.png")


def figures(rates, ok, idx):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#8a8984", "axes.labelcolor": "#3d3d3a", "xtick.color": "#3d3d3a",
                         "ytick.color": "#3d3d3a", "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#e8e7e2",
                         "axes.axisbelow": True})
    names = list(MODELS.values())
    width = 0.2

    def grouped(series, labels, title, path, err=None):
        fig, ax = plt.subplots(figsize=(8, 4.2))
        for k, (lab, vals) in enumerate(zip(labels, series)):
            xs = [i + (k - (len(series) - 1) / 2) * width for i in range(len(names))]
            ax.bar(xs, [100 * v for v in vals], width - 0.03, color=COLORS[k], label=lab)
            if err:
                lo, hi = err[k]
                ax.errorbar(xs, [100 * v for v in vals], yerr=[[100 * (v - l) for v, l in zip(vals, lo)],
                            [100 * (h - v) for v, h in zip(vals, hi)]], fmt="none", ecolor="#3d3d3a", lw=1, capsize=2)
        ax.set_xticks(range(len(names)), names)
        ax.set_ylabel("Bugs fixed (%)")
        ax.set_ylim(0, 105)
        ax.set_title(title, loc="left", fontsize=11)
        ax.legend(frameon=False, ncol=len(series), loc="upper left")
        fig.tight_layout()
        fig.savefig(OUT / path, dpi=200)
        plt.close(fig)

    ms = list(MODELS)
    grouped([[rates[(m, c)][0] for m in ms] for c in CONFIGS],
            ["C0 code only", "C1 + examples", "C2 + test feedback", "C3 both"],
            "Resolve rate by model and strategy (604 bugs, 95% CI)", "fig_rates.png",
            err=[([rates[(m, c)][1] for m in ms], [rates[(m, c)][2] for m in ms]) for c in CONFIGS])
    grouped([[sum(ok[(m, "C0")][i] for i in idx[d]) / len(idx[d]) for m in ms] for d in DATASETS],
            [f"{v} ({len(idx[d])})" for d, v in DATASETS.items()],
            "Resolve rate per benchmark, C0 (older benchmarks vs. ConDefects 2021-24)", "fig_benchmarks.png")


if __name__ == "__main__":
    main()
