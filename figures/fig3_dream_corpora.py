"""Figure 3. The rate of animals in dream reports across 69 DreamBank series.

Reads data/dreambank_corpora_summary.csv (69 series, 22,415 English reports, scored with
the 21-species lexicon in analysis/dreambank/score_animals.py).
"""
import os
import numpy as np
import pandas as pd
import figstyle as fs

HERE = os.path.dirname(__file__)
CSV = os.path.join(HERE, "..", "data", "dreambank_corpora_summary.csv")

SPECIES = ["dog", "cat", "snake", "bird", "horse", "spider", "lion", "elephant", "bear",
           "dolphin", "giraffe", "fish", "rabbit", "zebra", "penguin", "whale", "shark",
           "wolf", "squirrel", "parrot", "cockroach"]


def main():
    fs.use_house_style()
    import matplotlib.pyplot as plt

    df = pd.read_csv(CSV)
    n = df["n_reports"].to_numpy(float)
    rate = df["any_animal_rate"].to_numpy(float) * 100
    pooled_rate = float((df["any_animal_rate"] * df["n_reports"]).sum() / n.sum() * 100)
    median_rate = float(np.median(rate))

    # report-weighted pooled species shares (the empirical real-dream profile)
    pooled = {sp: float((df[sp] * df["n_reports"]).sum() / n.sum() * 100) for sp in SPECIES}
    order = sorted(SPECIES, key=lambda s: -pooled[s])[:10]

    fig, (axA, axB) = plt.subplots(1, 2, figsize=(7.3, 3.4),
                                   gridspec_kw=dict(width_ratios=[1.05, 1.0]))

    # ===== Panel a: base-rate stability =====
    fs.despine(axA, left=False)
    axA.axvspan(5, 11, color=fs.NORM_FILL, zorder=0)
    axA.text(8, 4.55, "animals in dream reports\n(Hall–Van de Castle / Schredl, 5–11%)",
             color="#9A7B1E", fontsize=7.2, ha="center", va="bottom", linespacing=1.25)

    rng = np.random.default_rng(1)
    yj = rng.uniform(-2.2, 2.2, len(df))
    sizes = 6 + 70 * np.sqrt(n / n.max())
    axA.scatter(rate, yj, s=sizes, color=fs.FREE, alpha=0.45, edgecolor="white",
                linewidth=0.5, zorder=3)
    # pooled line stops short of the caption row so the two never touch
    axA.plot([pooled_rate, pooled_rate], [-2.7, 3.05], color=fs.INK, lw=1.3,
             ls=(0, (4, 2)), zorder=4)
    axA.text(pooled_rate + 0.5, 2.9, f"pooled\n{pooled_rate:.1f}%", color=fs.INK,
             fontsize=7.8, ha="left", va="top", fontweight="semibold", linespacing=1.2)
    axA.text(0.2, -3.7, f"median {median_rate:.1f}%   ·   {len(df)} corpora   ·   "
             f"{int(n.sum()):,} reports", color=fs.MUTED, fontsize=7.0, ha="left", va="bottom")

    axA.set_yticks([])
    axA.set_ylim(-4.3, 5.4)
    axA.set_xlim(0, 26)
    axA.set_xlabel("share of reports with ≥1 animal  (%)")
    axA.set_title("a    The animal rate is stable across dream collections", loc="left")

    # ===== Panel b: species profile reproduces =====
    fs.despine(axB, left=False)
    big = df["n_reports"] >= 50          # steady per-corpus estimates only, for the scatter
    ys = np.arange(len(order), 0, -1)    # top species at top
    for sp, y in zip(order, ys):
        xs = df.loc[big, sp].to_numpy() * 100
        jit = rng.uniform(-0.22, 0.22, xs.size)
        axB.scatter(xs, y + jit, s=7, color=fs.MUTED, alpha=0.35, linewidth=0, zorder=2)
    pooled_vals = [pooled[sp] for sp in order]
    axB.plot(pooled_vals, ys, color=fs.NORM, lw=1.2, alpha=0.7, zorder=3)
    axB.scatter(pooled_vals, ys, s=46, color=fs.NORM, edgecolor="white", linewidth=0.8,
                zorder=5)

    axB.set_yticks(ys)
    axB.set_yticklabels(order)
    axB.set_ylim(0.4, len(order) + 0.6)
    axB.set_xlim(0, max(df.loc[big, order].to_numpy().max() * 100, max(pooled_vals)) * 1.05)
    axB.set_xlabel("share of reports mentioning species  (%)")
    axB.set_title("b    The species ranking repeats across collections", loc="left")
    axB.text(0.97, 0.04, "ochre = pooled profile (used in Fig 2)\ngrey = one series (n ≥ 50)",
             transform=axB.transAxes, ha="right", va="bottom", color=fs.MUTED, fontsize=6.9,
             linespacing=1.3)

    fig.tight_layout(w_pad=2.0)
    out = fs.save(fig, os.path.join(HERE, "fig3_dream_corpora"))
    print("wrote", out)
    print(f"pooled any-animal {pooled_rate:.2f}%  median {median_rate:.2f}%  "
          f"corpora={len(df)}  reports={int(n.sum())}")
    print("top species:", ", ".join(f"{s} {pooled[s]:.2f}%" for s in order))


if __name__ == "__main__":
    main()
