"""Report figures, generated only from committed result files (PNG + PDF in report/figures/).

Palette: the dataviz reference palette (validated): blue #257de0 = pre-specified methods,
orange #f47230 = exploratory methods, aqua #00b894 = third categorical slot (facet F3);
facets use slots 1-3 in fixed order. Random is a neutral gray dashed reference, not a series.
Diverging differences: blue (A better) / red (A worse). Values are printed on bars (contrast relief).

Usage:
    python -m src.make_figures
"""
from __future__ import annotations

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from src.data_io import ROOT  # noqa: E402

RES = ROOT / "results"
OUT = ROOT / "report" / "figures"
BLUE, ORANGE, AQUA, RED, GRAY = "#257de0", "#f47230", "#00b894", "#ec4647", "#9e9e9e"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
FACET = [BLUE, ORANGE, AQUA]
METRICS = ("ndcg", "s_recall", "alpha_ndcg")
NAMES = {"ndcg": "nDCG@5", "s_recall": "S-recall@5", "alpha_ndcg": "α-nDCG@5"}
RANDOM = "random (expected)"
ORDER = ["bm25:query", "dense:query", "dense:query+facets", "fusion:given", "xquad:given", "mmr:query"]
DISPLAY = {RANDOM: "Random (expected)", "bm25:query": "BM25", "dense:query": "Dense: query only",
           "dense:query+facets": "Dense: query + facets (concat.)", "fusion:given": "Static facet fusion",
           "xquad:given": "Coverage-aware rerank*", "mmr:query": "MMR*"}
GROUP = {"bm25:query": BLUE, "dense:query": BLUE, "dense:query+facets": BLUE, "fusion:given": BLUE,
         "xquad:given": ORANGE, "mmr:query": ORANGE}
QIDS = [f"Q{i}" for i in range(1, 11)]

plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK, "axes.titlesize": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
                     "figure.dpi": 100, "savefig.bbox": "tight", "pdf.fonttype": 42})


def load(name):
    return json.loads((RES / name).read_text())


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=200)
    plt.close(fig)


def hgrid(ax):
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ F1 overall results
def fig_overall(ex):
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4), sharey=True)
    labels = [DISPLAY[m] for m in ORDER]
    for ax, m in zip(axes, METRICS):
        vals = [ex["mean"][k][m] for k in ORDER]
        y = range(len(ORDER))
        ax.barh(y, vals, height=0.6, color=[GROUP[k] for k in ORDER], edgecolor="white", linewidth=2)
        r = ex["mean"][RANDOM][m]
        ax.axvline(r, color=GRAY, linestyle="--", linewidth=1.2)
        ax.text(r, -0.75, f"random {r:.3f}", color=INK2, fontsize=7.5, ha="center", va="bottom")
        for yi, v in zip(y, vals):
            ax.text(v + 0.012, yi, f"{v:.3f}", va="center", fontsize=8, color=INK,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
        ax.set_xlim(0.5, 1.0)
        ax.set_ylim(len(ORDER) - 0.5, -0.95)
        ax.set_title(NAMES[m], pad=14)
        hgrid(ax)
    axes[0].set_yticks(range(len(ORDER)), labels)
    fig.text(0.0, -0.04, "Mean over 10 queries; each method ranks the same 10 judged papers per query (batch1). "
             "Blue = pre-specified; orange* = exploratory (conceived after the ablation results). "
             "Axis starts at 0.5.", fontsize=7.5, color=INK2)
    save(fig, "fig1_overall_results")


# ------------------------------------------------------------------ F2 per-query heatmap
def fig_heatmap(ex):
    methods = [RANDOM, *ORDER]
    cmap = LinearSegmentedColormap.from_list("blue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
    for ax, m in zip(axes, METRICS):
        data = [[ex["per_query"][k][q][m] for q in QIDS] for k in methods]
        ax.imshow(data, cmap=cmap, vmin=0, vmax=1, aspect="auto")
        for i, row in enumerate(data):
            for jx, v in enumerate(row):
                ax.text(jx, i, f"{v:.2f}", ha="center", va="center", fontsize=6.5, color="white" if v > 0.62 else INK)
        ax.set_xticks(range(10), QIDS)
        ax.set_title(NAMES[m])
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_yticks(range(len(methods)), [DISPLAY[k] for k in methods])
    fig.text(0.0, -0.04, "Per-query scores (0 = light, 1 = dark). * exploratory. Q7 S-recall has denominator 2 "
             "(only F1 and F3 have a grade-2 paper in its judged pool).", fontsize=7.5, color=INK2)
    save(fig, "fig2_per_query_heatmap")


# ------------------------------------------------------------------ diverging per-query difference panels
def diff_panels(rows, title_fn, name, note):
    fig, axes = plt.subplots(len(rows), 3, figsize=(10, 2.1 * len(rows) + 0.4), sharex=True, sharey=True)
    if len(rows) == 1:
        axes = [axes]
    for r, (label, diffs) in enumerate(rows):
        for c, m in enumerate(METRICS):
            ax = axes[r][c]
            vals = [diffs[m][q] for q in QIDS]
            ax.bar(range(10), vals, color=[BLUE if v > 1e-9 else RED if v < -1e-9 else GRAY for v in vals],
                   width=0.65, edgecolor="white", linewidth=1)
            ax.axhline(0, color=INK2, linewidth=0.8)
            for x, v in enumerate(vals):
                if abs(v) <= 1e-9:
                    ax.text(x, 0.02, "0", ha="center", fontsize=6.5, color=INK2)
            ax.yaxis.grid(True, color=GRID, linewidth=0.6)
            ax.set_axisbelow(True)
            if r == 0:
                ax.set_title(NAMES[m])
            if c == 0:
                ax.set_ylabel(label, fontsize=8)
            ax.set_xticks(range(10), QIDS, fontsize=7)
    fig.text(0.0, -0.03, note, fontsize=7.5, color=INK2)
    save(fig, name)


def fig_ablation(ab):
    rows = []
    for name, c in ab["comparisons"].items():
        a, b = name.split(" vs ")
        lab = {"A2 vs A1": "Concat − query only", "A3 vs A1": "Fusion − query only", "A3 vs A2": "Fusion − concat"}[name]
        rows.append((lab, {m: c["metrics"][m]["per_query_diff"] for m in METRICS}))
    diff_panels(rows, None, "fig3_ablation_per_query",
                "Pre-specified facet ablation (D3). Bars = per-query difference; blue = first method better, red = worse, "
                "0 = tie. Arms: query only (dense), query + facets concatenated, static facet fusion.")


def fig_xquad_vs_fusion(ex):
    d = {m: {q: ex["per_query"]["xquad:given"][q][m] - ex["per_query"]["fusion:given"][q][m] for q in QIDS} for m in METRICS}
    diff_panels([("Coverage-aware − fusion", d)], None, "fig5_xquad_vs_fusion",
                "Exploratory: max-coverage semantic reranking inspired by xQuAD minus static facet fusion, per query. "
                "Blue = reranking better, red = worse.")


# ------------------------------------------------------------------ F4 entropy and facet distributions
def fig_entropy(en):
    pq = en["per_query"]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw={"width_ratios": [2.2, 1]}, sharey=True)
    y = range(10)
    left = [0] * 10
    for f in range(3):
        vals = [pq[q]["grade2_counts"][f] for q in QIDS]
        ax.barh(y, vals, left=left, color=FACET[f], height=0.62, edgecolor="white", linewidth=2, label=f"F{f + 1}")
        for yi, (l, v) in enumerate(zip(left, vals)):
            if v:
                ax.text(l + v / 2, yi, str(v), ha="center", va="center", fontsize=7.5, color="white")
        left = [l + v for l, v in zip(left, vals)]
    ax.set_yticks(list(y), [f"{q}" for q in QIDS])
    ax.invert_yaxis()
    ax.set_xlabel("Grade-2 judgments in the judged pool (10 papers per query)")
    ax.legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16), fontsize=8)
    hgrid(ax)
    ax.set_title("Facet distribution of substantive relevance")
    hn = [pq[q]["normalized_entropy"] for q in QIDS]
    sens = [pq[q]["sensitivity_normalized_entropy"] for q in QIDS]
    ax2.barh(y, hn, color=BLUE, height=0.62, edgecolor="white", linewidth=2)
    ax2.scatter(sens, list(y), marker="|", s=120, color=INK, zorder=3, label="grade ≥ 1 (sensitivity)")
    for yi, v in enumerate(hn):
        ax2.text(min(v + 0.02, 0.9), yi, f"{v:.2f}", va="center", fontsize=7.5, color=INK if v < 0.88 else "white",
                 ha="left" if v < 0.88 else "right")
    ax2.set_xlim(0, 1)
    ax2.set_xlabel("Normalized entropy H / log2 3", labelpad=2)
    ax2.set_title("Facet entropy (grade 2)")
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16), fontsize=7)
    hgrid(ax2)
    fig.text(0.0, -0.12, f"Post-hoc (D21). Mean normalized entropy {en['summary']['mean_normalized_entropy']:.3f}. "
             "Describes each query's judged candidate pool, not the corpus and not ranked-list coverage. "
             "A paper graded 2 on several facets counts once per facet. Q7 F2 has no grade-2 paper.",
             fontsize=7.5, color=INK2)
    save(fig, "fig4_facet_entropy")


# ------------------------------------------------------------------ F6 coverage at rank
def fig_coverage(ex):
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    colors = {"bm25:query": "#6a4ce2", "dense:query": "#00b894", "dense:query+facets": BLUE, "fusion:given": "#008a17",
              "xquad:given": ORANGE, "mmr:query": "#ee7fac"}
    markers = {"bm25:query": "s", "dense:query": "D", "dense:query+facets": "o", "fusion:given": "^",
               "xquad:given": "v", "mmr:query": "P"}
    for m in ORDER:
        ax.plot(range(1, 6), ex["coverage_at_rank_mean"][m], color=colors[m], marker=markers[m], markersize=6,
                linewidth=2, label=DISPLAY[m])
    ax.set_xticks(range(1, 6))
    ax.set_xlabel("Rank cut-off r")
    ax.set_ylabel("Mean actual facet coverage (S-recall@r)")
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    ax.set_title("How facet coverage develops down the ranking")
    fig.text(0.0, -0.05, "Coverage = share of coverable facets with a grade-2 paper among the top r. * exploratory. "
             "Marker shape and legend carry identity.", fontsize=7.5, color=INK2)
    save(fig, "fig6_coverage_at_rank")


# ------------------------------------------------------------------ F7 relevance vs coverage
def fig_tradeoff(ex):
    fig, ax = plt.subplots(figsize=(6.2, 4.4))
    r = ex["mean"][RANDOM]
    ax.axvline(r["ndcg"], color=GRAY, linestyle="--", linewidth=1)
    ax.axhline(r["s_recall"], color=GRAY, linestyle="--", linewidth=1)
    ax.scatter([r["ndcg"]], [r["s_recall"]], color=GRAY, s=60, zorder=3)
    ax.annotate("Random (expected)", (r["ndcg"], r["s_recall"]), xytext=(6, 6), textcoords="offset points",
                fontsize=8, color=INK2)
    offsets = {"bm25:query": (6, -12), "dense:query": (-8, 4), "dense:query+facets": (-8, 8),
               "fusion:given": (6, 4), "xquad:given": (6, -12), "mmr:query": (6, -12)}
    for m in ORDER:
        x, y = ex["mean"][m]["ndcg"], ex["mean"][m]["s_recall"]
        ax.scatter([x], [y], color=GROUP[m], s=40 + 260 * (ex["mean"][m]["alpha_ndcg"] - 0.6), zorder=3,
                   edgecolor="white", linewidth=2)
        ax.annotate(f"{DISPLAY[m]}\nα-nDCG {ex['mean'][m]['alpha_ndcg']:.3f}", (x, y), xytext=offsets[m],
                    textcoords="offset points", fontsize=7.5, color=INK,
                    ha="right" if offsets[m][0] < 0 else "left")
    ax.set_xlabel("Relevance: mean nDCG@5")
    ax.set_ylabel("Coverage: mean S-recall@5")
    ax.set_xlim(0.72, 0.97)
    ax.set_ylim(0.79, 0.95)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_title("Relevance vs. facet coverage")
    fig.text(0.0, -0.05, "Marker area ∝ α-nDCG@5. Dashed lines = exact random expectation. "
             "Blue = pre-specified, orange* = exploratory.", fontsize=7.5, color=INK2)
    save(fig, "fig7_relevance_vs_coverage")


# ------------------------------------------------------------------ F8 case-study traces
def fig_traces(cs):
    cases = cs["cases"]
    fig, axes = plt.subplots(1, len(cases), figsize=(11, 3.4), sharey=True)
    for ax, (q, c) in zip(axes, cases.items()):
        steps = [s["step"] for s in c["xquad_trace"]]
        for f in range(3):
            est = [s["estimated_coverage_after"][f] for s in c["xquad_trace"]]
            ax.plot(steps, est, color=FACET[f], linewidth=2, label=f"F{f + 1} estimated")
            covered = [(s["step"], s["estimated_coverage_after"][f]) for s in c["xquad_trace"]
                       if (f + 1) in s["actual_grade2_facets_after"]]
            not_cov = [(s["step"], s["estimated_coverage_after"][f]) for s in c["xquad_trace"]
                       if (f + 1) not in s["actual_grade2_facets_after"]]
            if covered:
                ax.scatter(*zip(*covered), color=FACET[f], s=48, zorder=3, edgecolor="white", linewidth=1.5)
            if not_cov:
                ax.scatter(*zip(*not_cov), facecolor="white", edgecolor=FACET[f], s=48, zorder=3, linewidth=1.5)
        ax.set_title(f"{q}: {c['query']}", fontsize=8.5)
        ax.set_xticks(steps)
        ax.set_xlabel("Greedy step (papers selected)")
        ax.set_ylim(0, 0.85)
        ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    axes[0].set_ylabel("Estimated coverage c_f (max clipped cosine)")
    axes[0].legend(frameon=False, fontsize=7, loc="lower right")
    fig.text(0.0, -0.06, "Exploratory coverage-aware reranking (xQuAD-inspired). Lines: the method's estimated coverage per facet. "
             "Filled marker = facet actually covered (a grade-2 paper selected); hollow = not covered.",
             fontsize=7.5, color=INK2)
    save(fig, "fig8_case_study_traces")


def main() -> int:
    ex, ab, en, cs = (load(n) for n in ("eval_exploratory.json", "ablation.json", "facet_entropy.json", "case_studies.json"))
    fig_overall(ex)
    fig_heatmap(ex)
    fig_ablation(ab)
    fig_entropy(en)
    fig_xquad_vs_fusion(ex)
    fig_coverage(ex)
    fig_tradeoff(ex)
    fig_traces(cs)
    print(f"wrote 8 figures (PNG + PDF) -> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
