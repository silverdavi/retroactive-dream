"""
House figure style for Paper 2 (sleep, dreams, retroactive synthesis). Import and call
`use_house_style()` at the top of every figure script so all panels share one visual
language. Mirrors the Paper 1 style infrastructure (same Tufte goals, same spines, fonts,
and save-both-formats behaviour) but with a semantic palette appropriate to this paper.

Design goals (Tufte): maximise data-ink, erase chartjunk, label directly instead of
legending, use a small perceptually-ordered palette with semantic meaning, and never ship
matplotlib defaults (no tab10, no boxed axes, no default DejaVu-in-a-grey-grid look).

Palette is semantic, not decorative:
  FREE  (spontaneous / free recall)   -> deep teal-blue  (the less-distorted report)
  CUED  (checklist / suggestive)      -> warm clay-red   (the distorted report)
  NORM  (real-world dream base rate)  -> ochre           (the ground-truth reference)
  MUTED / GRID / INK                  -> greys for non-data ink
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

INK = "#222222"        # primary text / axis
MUTED = "#8A8A8A"      # secondary text, ticks
GRID = "#E6E6E6"       # faint reference lines
FREE = "#2C6E8F"       # free / spontaneous recall (cool)
FREE_FILL = "#D7E6ED"
CUED = "#B5482E"       # checklist / cued recall (warm)
CUED_FILL = "#F0DBD2"
NORM = "#C8A53B"       # real-world dream base rate (reference)
NORM_FILL = "#F2EAD0"
NEUTRAL_FILL = "#F2EFE9"

PALETTE = {"free": FREE, "cued": CUED, "norm": NORM}
FILLS = {"free": FREE_FILL, "cued": CUED_FILL, "norm": NORM_FILL, "neutral": NEUTRAL_FILL}


def _pick_font():
    """Prefer a clean humanist sans that exists on the machine; fall back gracefully."""
    prefer = ["Helvetica Neue", "Helvetica", "Arial", "Inter", "Source Sans Pro",
              "TeX Gyre Heros", "DejaVu Sans"]
    have = {f.name for f in font_manager.fontManager.ttflist}
    for f in prefer:
        if f in have:
            return f
    return "sans-serif"


def use_house_style():
    f = _pick_font()
    mpl.rcParams.update({
        "figure.dpi": 130,
        "savefig.dpi": 300,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.03,
        "font.family": f,
        "font.size": 9,
        "axes.titlesize": 10.5,
        "axes.titleweight": "semibold",
        "axes.labelsize": 9.5,
        "axes.labelcolor": INK,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "text.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": MUTED,
        "axes.linewidth": 0.8,
        "axes.titlelocation": "left",
        "axes.titlepad": 8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelcolor": INK,
        "ytick.labelcolor": INK,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "axes.grid": False,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "legend.frameon": False,
        "axes.axisbelow": True,
    })
    return f


def despine(ax, left=True, bottom=True):
    """Keep only the spines we want; nudge them off the data (Tufte 'open' axes)."""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if not left:
        ax.spines["left"].set_visible(False)
    if not bottom:
        ax.spines["bottom"].set_visible(False)
    for side in ("left", "bottom"):
        if ax.spines[side].get_visible():
            ax.spines[side].set_position(("outward", 4))


def save(fig, path_noext):
    """Write both a vector PDF (for the manuscript) and a PNG (for quick view)."""
    fig.savefig(path_noext + ".pdf")
    fig.savefig(path_noext + ".png")
    return path_noext + ".png"
