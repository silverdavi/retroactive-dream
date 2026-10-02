"""Figure 2. The form of the question changes reported animal content.

(a) Share of respondents reporting at least one animal, open question vs checklist, with
the 5-11% band of dream reports that contain an animal. (b) Each condition's species
profile against the commonness ranking of animals in dream reports. Reads
data/recall_experiment.csv; the statistics come from analysis/recall_experiment.py.
"""
import os, re, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import figstyle as fs

HERE = os.path.dirname(__file__)

sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
from recall_experiment import CSV, NORM_RANK, animals as _animals, reported_any as _reported_any  # noqa: E402


def _wilson(k, n, z=1.96):
    """Wilson 95% CI for a proportion (deterministic, good for small n)."""
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    half = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return p, max(0, c-half), min(1, c+half)


def load():
    df = pd.read_csv(CSV, keep_default_na=False)
    A, B = df[df.form == "open"], df[df.form == "checklist"]
    A_lists = [_animals(c) for c in A.animals_response]
    B_lists = [_animals(c) for c in B.animals_response]
    # panel-a rates: open form from explicit yes/no; checklist = any marked box (incl. 'other')
    A_yes = int((A.open_any_animal == "yes").sum())
    B_yes = int(sum(_reported_any(c) for c in B.animals_response))
    return A_lists, B_lists, len(A), len(B), A_yes, B_yes


def main():
    fs.use_house_style()
    import matplotlib.pyplot as plt

    A_lists, B_lists, nA, nB, A_yes, B_yes = load()

    # --- per-condition species shares (among reporters) ---
    def shares(lists):
        from collections import Counter
        c = Counter(a for x in lists if x for a in x)
        tot = sum(c.values())
        return {a: c[a] / tot for a in c}, c
    sA, cA = shares(A_lists)
    sB, cB = shares(B_lists)

    fig, (axA, axB) = plt.subplots(1, 2, figsize=(7.1, 3.2))

    # ===== Panel a: report rate + base-rate band =====
    fs.despine(axA)
    # real-world base-rate band for spontaneous animal mention in a dream
    axA.axhspan(5, 11, color=fs.NORM_FILL, zorder=0)
    axA.text(1.46, 12.5, "animals in dream reports\n(free narratives, 5–11%)",
             color="#9A7B1E", fontsize=7.4, va="bottom", ha="right", linespacing=1.25)

    xs = [0, 1]
    cols = [fs.FREE, fs.CUED]
    labs = ["open question", "checklist"]
    pA = 100 * A_yes / nA
    pB = 100 * B_yes / nB
    for x, k, n, col in zip(xs, [A_yes, B_yes], [nA, nB], cols):
        p, lo, hi = _wilson(k, n)
        axA.errorbar(x, 100*p, yerr=[[100*(p-lo)], [100*(hi-p)]],
                     fmt='o', color=col, ms=8, capsize=3, lw=1.4, mec="white", mew=0.8)
        # value above the upper whisker so the label never overlaps the error bar.
        axA.text(x, 100*hi + 3.0, f"{100*p:.0f}%", color=col, ha="center", va="bottom",
                 fontweight="semibold", fontsize=11.5)
    axA.set_xticks(xs)
    axA.set_xticklabels(labs, linespacing=1.3)
    axA.set_xlim(-0.55, 1.55)
    axA.set_ylim(0, 96)
    axA.set_ylabel("reported ≥1 animal  (%)")
    axA.set_title("a    The checklist raises the animal-report rate", loc="left")
    # arc showing the within-study inflation, routed clear of the value labels
    axA.annotate("", xy=(0.84, pB - 8), xytext=(0.22, pA + 9),
                 arrowprops=dict(arrowstyle="-|>", color=fs.MUTED, lw=1.0,
                                 connectionstyle="arc3,rad=-0.32"))
    axA.text(0.5, pA + 26, f"{pB/pA:.1f}× as often", color=fs.MUTED, ha="center",
             va="center", fontsize=8.2, style="italic")

    # ===== Panel b: correspondence to real-world dream norms =====
    import matplotlib.image as mpimg
    from matplotlib.offsetbox import OffsetImage, AnnotationBbox
    from collections import defaultdict
    fs.despine(axB)
    species = sorted(NORM_RANK, key=lambda a: NORM_RANK[a])

    # load the flat sticker icons (OpenMoji); fall back to a dot if any is missing
    ICON_DIR = os.path.join(HERE, "assets", "animals")
    icons = {}
    for a in species:
        fp = os.path.join(ICON_DIR, f"{a}.png")
        if os.path.exists(fp):
            icons[a] = mpimg.imread(fp)

    # spread tied ranks across an x-window that widens with how many species share the
    # rank, so the crowded "rare" tie (6 species) stops stacking into an unreadable pile
    groups = defaultdict(list)
    for a in species:
        groups[NORM_RANK[a]].append(a)
    xpos = {}
    for rank, members in groups.items():
        members = sorted(members)
        if len(members) == 1:
            xpos[members[0]] = float(rank)
        else:
            hw = min(0.95, 0.30 * (len(members) - 1))
            for a, o in zip(members, np.linspace(-hw, hw, len(members))):
                xpos[a] = rank + o

    # Faint monotone reference = what "tracking real dreams" looks like (common heavy,
    # rare light). Drawn as a guide only, not fit to either condition (avoids circularity).
    xx = np.linspace(0.5, 16.1, 50)
    ref = 30 * np.exp(-(xx - 1) / 5.0)
    axB.plot(xx, ref, color=fs.NORM, lw=1.1, ls=(0, (4, 3)), alpha=0.9, zorder=1)
    axB.text(7.7, 30*np.exp(-(7.7-1)/5.0) + 2.4, "reference profile",
             color="#9A7B1E", fontsize=7.5, ha="left", va="bottom", rotation=-11,
             rotation_mode="anchor")

    def sticker(a, x, y, ringcolor, z):
        # coin + its animal share adjacent z-levels so the pair occludes as ONE unit:
        # a front unit's coin (z) sits above the back unit's animal (z-0.5).
        axB.scatter([x], [y], s=210, color=ringcolor, edgecolor="white", lw=0.8,
                    alpha=1.0, zorder=z)
        if a in icons:
            ab = AnnotationBbox(OffsetImage(icons[a], zoom=0.152), (x, y),
                                frameon=False, zorder=z + 0.5, pad=0)
            axB.add_artist(ab)

    # one coin per condition per species it reported (>0 share); blue=free, red=cued.
    # (the colour-coded rho labels below double as the free/cued legend.) Draw smallest
    # share first so the prominent animals end up on top, each as a coin+icon unit.
    units = []
    for a in species:
        x = xpos[a]
        if sA.get(a, 0) > 0:
            units.append((a, x, 100*sA[a], fs.FREE))
        if sB.get(a, 0) > 0:
            units.append((a, x, 100*sB[a], fs.CUED))
    units.sort(key=lambda u: u[2])  # ascending share -> larger drawn last (on top)
    for i, (a, x, y, col) in enumerate(units):
        sticker(a, x, y, col, z=10.0 + i)

    # rho against the canonical norm ranking (full species set, no jitter); higher = more
    # norm-like. Negate because commonness rank rises as dreams get rarer.
    def rho(s):
        xs_ = [NORM_RANK[a] for a in species]
        ys_ = [s.get(a, 0.0) for a in species]
        return spearmanr(xs_, ys_)[0]
    rA, rB = -rho(sA), -rho(sB)
    axB.text(0.985, 0.96, f"open question   ρ = {rA:.2f}", transform=axB.transAxes,
             ha="right", va="top", color=fs.FREE, fontsize=8.8, fontweight="semibold")
    axB.text(0.985, 0.865, f"checklist   ρ = {rB:.2f}", transform=axB.transAxes,
             ha="right", va="top", color=fs.CUED, fontsize=8.8, fontweight="semibold")
    axB.text(0.985, 0.755, "difference  p = 0.014", transform=axB.transAxes,
             ha="right", va="top", color=fs.MUTED, fontsize=7.8)

    axB.set_xlim(0.4, 16.3)
    axB.set_ylim(-2, None)
    axB.set_xticks([1, 8, 15])
    axB.set_xticklabels(["common\n(dog)", "less common", "rare\n(giraffe)"],
                        linespacing=1.3)
    axB.set_xlabel("commonness in dream reports  (rank)")
    axB.set_ylabel("share of reports  (%)")
    axB.set_title("b    The checklist profile departs from the reference", loc="left")

    fig.tight_layout(w_pad=2.4)
    out = fs.save(fig, os.path.join(HERE, "fig2_question_reshapes_dream"))
    print("wrote", out)
    print(f"n: free recall={nA} (yes={A_yes}), checklist={nB} (yes={B_yes})")
    print(f"rho free={rA:.3f}  rho checklist={rB:.3f}")


if __name__ == "__main__":
    main()
