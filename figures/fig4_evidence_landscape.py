"""Figure 4. Recall and content shift with sleep stage, delay, elicitation and presleep cue.

Reads data/dream_evidence_landscape.csv (published study-level rates, one row per data
point, with the source citation in each row).
"""
import os
import numpy as np
import pandas as pd
import matplotlib.transforms as mtransforms
import figstyle as fs

HERE = os.path.dirname(__file__)
CSV = os.path.join(HERE, "..", "data", "dream_evidence_landscape.csv")

SPARSE = fs.FREE        # teal: the sparser-report setting
FULL = fs.CUED          # clay: the fuller-report setting

# study_id assignments for the faint study dots behind each end
STATE_LOW = ["A-niel00-nrem-total", "A-niel00-nrem-pre62", "A-niel00-nrem-post62",
             "A-niel00-stage34", "A-foulkes1967", "A-dementkleitman1957",
             "A-goodenough1959", "A-foulkesrecht1964"]
STATE_HIGH = ["A-niel00-rem-total", "A-niel00-rem-pre62", "A-niel00-rem-post62",
              "A-dement1965", "A-herman1978", "A-schredl2009", "A-schredlerlacher2010"]
METHOD_LOW = ["B-schredlgoeritz2017-rep", "B-schredlgoeritz2017-online", "B-stepansky1998",
              "B-schredlgoeritz2022", "B-mazzetti2025-cd", "B-mazzetti2025-any",
              "B-nielsen2010-wording"]
METHOD_HIGH = ["B-schredlerlacher2010", "B-schredl2009", "B-erlacher2020-rem",
               "B-hall1966-lab", "B-hartmann1965", "B-erlacher2020-nap"]
CUE_OTHER = ["E-konkoly2025-tmr", "E-nielsen1993-cuff", "E-nielsen1993-pain",
             "E-sauvageau1998-gymnast", "E-wamsley2010-alpine", "E-picarddeland2021-personnel"]


def main():
    fs.use_house_style()
    import matplotlib.pyplot as plt

    df = pd.read_csv(CSV)

    def rate(sid):
        return float(df.loc[df.study_id == sid, "rate_pct"].iloc[0])

    def rates(ids):
        return df[df.study_id.isin(ids)]["rate_pct"].dropna().to_numpy(float)

    # rows, in fixed order (content band first, then recall band); never gap-sorted
    rows = [
        dict(y=4.6, band="content",
             name="Presleep cue", sub="randomized cue vs sham",
             note="Horowitz 2023 (dots: other cue paradigms)",
             low=dict(lab="sham", val=1.4, dots=np.array([1.4])),
             high=dict(lab="cued", val=rate("E-horowitz2023-tdi"), dots=rates(CUE_OTHER))),
        dict(y=3.2, band="recall",
             name="Sleep stage", sub="REM vs NREM, same nights",
             note="Nielsen 2000 meta-analysis (29 + 33 studies)",
             low=dict(lab="NREM", val=rate("A-niel00-nrem-total"), dots=rates(STATE_LOW)),
             high=dict(lab="REM", val=rate("A-niel00-rem-total"), dots=rates(STATE_HIGH))),
        dict(y=2.4, band="recall",
             name="Retention delay", sub="immediate vs delayed",
             note="different samples, not within-subject (Webb & Kersey 1967)",
             low=dict(lab="daytime self-report", val=rate("F-webbkersey1967"),
                      dots=np.array([rate("F-webbkersey1967")])),
             high=dict(lab="lab arousal", val=83.0, dots=np.array([83.0]))),
        dict(y=1.6, band="recall",
             name="Elicitation", sub="retrospective vs lab",
             note="different measures, cross-study (trait freq. vs per-awakening)",
             low=dict(lab="retrospective", val=float(np.median(rates(METHOD_LOW))),
                      dots=rates(METHOD_LOW)),
             high=dict(lab="lab awakening", val=float(np.median(rates(METHOD_HIGH))),
                       dots=rates(METHOD_HIGH))),
    ]

    fig, ax = plt.subplots(figsize=(7.7, 4.8))
    fig.subplots_adjust(left=0.30, right=0.965, top=0.83, bottom=0.115)
    fs.despine(ax, left=False)
    ax.spines["left"].set_visible(False)
    ax.set_yticks([])
    blend = mtransforms.blended_transform_factory(ax.transAxes, ax.transData)
    rng = np.random.default_rng(4)

    for r in rows:
        y, lo, hi = r["y"], r["low"], r["high"]
        for end, col in ((lo, SPARSE), (hi, FULL)):
            d = end["dots"]
            if d.size > 1:
                ax.scatter(d, y + rng.uniform(-0.15, 0.15, d.size), s=24, color=col,
                           alpha=0.30, edgecolor="none", zorder=2)
        ax.plot([lo["val"], hi["val"]], [y, y], color=fs.INK, lw=2.3, alpha=0.85,
                zorder=3, solid_capstyle="round")
        ax.scatter([lo["val"]], [y], s=88, color=SPARSE, edgecolor="white", linewidth=1.0,
                   zorder=5)
        ax.scatter([hi["val"]], [y], s=88, color=FULL, edgecolor="white", linewidth=1.0,
                   zorder=5)
        ax.text(lo["val"], y + 0.20, f"{lo['lab']}\n{lo['val']:.0f}%", ha="center",
                va="bottom", color=SPARSE, fontsize=7.4, fontweight="semibold",
                linespacing=1.1, zorder=6)
        ax.text(hi["val"], y + 0.20, f"{hi['lab']}\n{hi['val']:.0f}%", ha="center",
                va="bottom", color=FULL, fontsize=7.4, fontweight="semibold",
                linespacing=1.1, zorder=6)
        ax.text((lo["val"] + hi["val"]) / 2, y - 0.15, f"\u0394 {hi['val'] - lo['val']:.0f}",
                ha="center", va="top", color=fs.MUTED, fontsize=7.0, zorder=6)
        # gutter label: name, what is varied, and an honest note on the comparison
        ax.text(-0.40, y + 0.08, r["name"], transform=blend, ha="left", va="bottom",
                fontsize=8.8, fontweight="semibold", color=fs.INK)
        ax.text(-0.40, y - 0.06, r["sub"], transform=blend, ha="left", va="top",
                fontsize=7.0, color=fs.MUTED)
        ax.text(-0.40, y - 0.30, r["note"], transform=blend, ha="left", va="top",
                fontsize=6.5, color=fs.MUTED, style="italic")

    # band headers
    def band_header(y, text, gloss):
        ax.text(-0.40, y, text, transform=blend, ha="left", va="center", fontsize=8.6,
                fontweight="bold", color=fs.INK)
        ax.text(-0.40 + 0.005, y - 0.32, gloss, transform=blend, ha="left", va="top",
                fontsize=6.6, color=fs.MUTED)
    band_header(5.45, "Content", "what gets woven in (experimental)")
    band_header(3.95, "Recall rate", "how much comes back (weaker for the thesis)")

    # colour key
    ax.scatter([2.5], [5.45], s=64, color=SPARSE, edgecolor="white", linewidth=0.8, zorder=6)
    ax.text(5, 5.45, "sparser report", va="center", ha="left", color=SPARSE, fontsize=7.2)
    ax.scatter([26], [5.45], s=64, color=FULL, edgecolor="white", linewidth=0.8, zorder=6)
    ax.text(28.5, 5.45, "fuller report", va="center", ha="left", color=FULL, fontsize=7.2)
    ax.text(99, 5.45, "\u0394 = shift in the report between the two settings", ha="right",
            va="center", color=fs.MUTED, fontsize=7.0, style="italic")

    ax.set_xlim(0, 100)
    ax.set_ylim(1.1, 5.75)
    ax.set_xlabel("reports / awakenings showing the queried feature  (%)")
    ax.set_title("Dream recall and content shift with state, delay, elicitation, and presleep cue",
                 loc="left", pad=12, fontsize=11.0)

    out = fs.save(fig, os.path.join(HERE, "fig4_evidence_landscape"))
    print("wrote", out)
    for r in rows:
        print(f"  [{r['band']:7s}] {r['name']:15s}  {r['low']['lab']} {r['low']['val']:.1f}%"
              f"  ->  {r['high']['lab']} {r['high']['val']:.1f}%   (delta {r['high']['val'] - r['low']['val']:.0f})")


if __name__ == "__main__":
    main()
