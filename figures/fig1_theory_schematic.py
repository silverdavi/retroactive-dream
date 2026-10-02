"""
Figure 1: how is a dream report produced? (explanatory schematic, no data).

A single spectrum, not a binary. One axis runs from faithful playback (the report is a stored
episode read out verbatim) to construction at waking (the report is assembled from fragments
under the prompt). The two ends make opposite predictions about one test, asking the same sleep
two ways: at the playback end the report is the same however you ask; at the construction end
the open question and the checklist yield different reports. Where real dreams fall on this axis
is the empirical question Fig 2 takes up.

All orienting prose lives in the caption, not on the figure. House style (figstyle): teal =
open question, clay = checklist, as in Fig 2.
"""
import os
import numpy as np
import figstyle as fs


def main():
    fs.use_house_style()
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    from matplotlib.colors import LinearSegmentedColormap

    HERE = os.path.dirname(__file__)
    INK, MUTED = fs.INK, fs.MUTED
    FREE, CUED = fs.FREE, fs.CUED
    GREY = "#B0B0B0"
    GREY_TX = "#8C8C8C"

    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(30, 100)
    ax.axis("off")

    def node(x, y, w, h, *, ec=MUTED, fc="white", lw=1.0):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.8",
                                    linewidth=lw, edgecolor=ec, facecolor=fc, zorder=2))

    def lines(x0, cy, color, lengths, *, gap=2.2, lw=2.0):
        ys = cy + (np.arange(len(lengths)) - (len(lengths) - 1) / 2) * -gap
        for L, yy in zip(lengths, ys):
            ax.plot([x0, x0 + L], [yy, yy], color=color, lw=lw, solid_capstyle="round", zorder=4)

    def arrow(x1, y1, x2, y2, *, color=INK, lw=1.3, rad=0.0, ms=10):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=ms,
                                     lw=lw, color=color, zorder=3,
                                     connectionstyle=f"arc3,rad={rad}", shrinkA=1, shrinkB=1))

    # ---------- the question ----------
    ax.text(50, 96, "How is a dream report produced?", color=INK, fontsize=10.5,
            fontweight="semibold", ha="center", va="center")

    # ---------- the spectrum axis ----------
    ax.add_patch(FancyArrowPatch((10, 88), (90, 88), arrowstyle="<|-|>", mutation_scale=12,
                                 lw=1.4, color=INK, zorder=3))
    cmap = LinearSegmentedColormap.from_list("pb", [GREY, INK])
    ax.imshow(np.linspace(0, 1, 256)[None, :], extent=[10, 90, 84.8, 86.2], aspect="auto",
              cmap=cmap, zorder=1)
    ax.text(10, 82, "faithful playback", color=GREY_TX, fontsize=8.6, fontweight="semibold",
            ha="left", va="center")
    ax.text(90, 82, "construction at waking", color=INK, fontsize=8.6, fontweight="semibold",
            ha="right", va="center")

    # ================= left end: playback (ask two ways -> same report) =================
    node(7, 49, 15, 14, ec=GREY)
    ax.text(14.5, 59.5, "stored\nepisode", color=GREY_TX, fontsize=8.0, ha="center",
            va="center", linespacing=1.15)
    lines(9.5, 52.5, GREY, [10, 10, 10], lw=1.8)

    node(31, 57, 15, 11, ec=GREY)
    lines(33.5, 62.5, GREY, [10, 10, 10], lw=1.8)
    node(31, 40, 15, 11, ec=GREY)
    lines(33.5, 45.5, GREY, [10, 10, 10], lw=1.8)

    arrow(22, 57, 31, 62.5, color=GREY, rad=-0.15)
    arrow(22, 55, 31, 45.5, color=GREY, rad=0.15)
    ax.text(26.5, 61.5, "open", color=GREY_TX, fontsize=7.0, style="italic", ha="center", va="bottom")
    ax.text(26.5, 46.5, "checklist", color=GREY_TX, fontsize=7.0, style="italic", ha="center", va="top")
    ax.text(38.5, 54, "=", color=GREY_TX, fontsize=14, fontweight="bold", ha="center", va="center")

    # ================= right end: construction (ask two ways -> different reports) ======
    node(55, 49, 15, 14, ec=MUTED, fc=fs.NEUTRAL_FILL)
    ax.text(62.5, 59.5, "fragments", color=INK, fontsize=8.0, ha="center", va="center")
    rng = np.random.default_rng(3)
    ax.scatter(62.5 + rng.uniform(-5.5, 5.5, 11), 53 + rng.uniform(-2.6, 2.6, 11),
               s=5, color=MUTED, alpha=0.6, linewidths=0, zorder=3)

    node(78, 57, 17, 11, ec=FREE, fc=fs.FREE_FILL)
    lines(80.5, 62.5, FREE, [8, 4, 7])
    node(78, 38, 17, 13, ec=CUED, fc=fs.CUED_FILL)
    lines(80.5, 44.5, CUED, [13, 10, 14, 9])

    arrow(70, 57, 78, 62.5, color=FREE, lw=1.5, rad=-0.18)
    arrow(70, 55, 78, 44.5, color=CUED, lw=1.5, rad=0.18)
    ax.text(73, 62.0, "open", color=FREE, fontsize=7.0, style="italic", ha="center", va="bottom")
    ax.text(72.5, 45.0, "checklist", color=CUED, fontsize=7.0, style="italic", ha="center", va="top")
    ax.text(86.5, 54, "\u2260", color=MUTED, fontsize=14, fontweight="bold", ha="center", va="center")

    fig.tight_layout(pad=0.3)
    out = fs.save(fig, os.path.join(HERE, "fig1_theory_schematic"))
    print("wrote", out)


if __name__ == "__main__":
    main()
