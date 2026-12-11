# Figure house style, Paper 2 (sleep, dreams, retroactive synthesis)

Same discipline as Paper 1: *Nature*-grade clarity with a Tuftean conscience, maximise
data-ink, erase chartjunk, label directly, use colour to mean something. All scripts live
in `papers/paper2_sleep_dreams/figures/` and import `figstyle.py`. Export both a vector
`.pdf` (manuscript) and a 300-dpi `.png` (review) via `fs.save`.

## The one rule
Never ship a matplotlib/seaborn default. If a reader can tell which library made it,
restyle it. (See Paper 1's `FIGURE_GUIDE.md` for the full checklist, it applies verbatim.)

## Colour = meaning (this paper's semantic palette)
Defined once in `figstyle.py`; never hand-pick a hex in a figure script.

| token | hex | meaning |
|---|---|---|
| `FREE` | `#2C6E8F` teal-blue | free / spontaneous recall (the less-distorted report) |
| `CUED` | `#B5482E` clay-red | checklist / suggestive prompt (the distorted report) |
| `NORM` | `#C8A53B` ochre | real-world dream base rate (the ground-truth reference) |
| `MUTED/GRID/INK` | greys | non-data ink only (ticks, faint guides, text) |

Free↔Cued is a colour-blind-safe blue↔red pair (prints in grey as light↔dark). The ochre
reference encodes "what real dreams look like," never a data series.

## Hard-won takeaways (from building the experiment figure, Fig 2)

Concrete rules that earned their place. Apply to every panel.

1. **Anchor labels to data features, not to markers.** Position a value or annotation
   relative to the thing it could collide with (a CI cap, a whisker), not at a fixed offset
   from the point. Fig 2a puts the value at `100*hi + pad` and the fold-label at
   `100*lo - pad`, so labels self-adjust and never cross the error bar even if the numbers
   change.
2. **Plot stats must equal manuscript stats, exactly.** Same estimator, same n, same
   inclusion rule. Fig 2b's rho is computed over the full canonical species set including
   zeros, matching the permutation test (0.89 / 0.66). A figure that disagrees with the
   text hands a referee a free objection.
3. **Never draw a model you did not fit.** We dropped per-condition linear fits (they
   implied "no difference") for one faint monotone reference profile, drawn as a guide and
   not fit to either condition. Show the comparison target, not a fake trend.
4. **Composite glyphs occlude as one unit.** An icon and its backing coin share adjacent
   z-levels (coin `z`, icon `z+0.5`) and are drawn in value order (smallest first), or
   overlapping markers look scrambled.
5. **Count consistently with the claim.** The panel-a "any animal" rate uses the same
   inclusive rule (counts the "other animal" box) as the rate test, so the 74% in the
   figure is the 74% in the text.
6. **Spread tied categorical ranks** across a small x-window so same-rank markers don't stack.
7. **Direct declarative panel labels; numbers live inside the panel.** Per `WRITING.md`:
   the label states the result, the annotations carry the effect size. No cutesy hooks.
8. Paper 1 defaults still hold: semantic palette only, despine, <=1 reference line, a CI on
   every estimate, vector + PNG via `fs.save`.

## The figures

**Fig 1, How is a dream report produced? (explanatory schematic).** *(built, `fig1_theory_schematic.py`)*
A single **spectrum**, not a binary choice and not a verdict. A double-headed axis (grey-to-ink
gradient) runs from *faithful playback* (left) to *reconstruction at waking* (right). Each end
makes a prediction about one test, asking the same sleep two ways:
- **Playback end:** a stored episode; open question and checklist both yield the *same* report
  (grey, identical line-stacks), joined by `=`.
- **Reconstruction end:** fragments; open question yields a sparse report (teal), checklist a
  fuller one (clay), joined by `≠`.
Where real dreams fall on the axis is the empirical question, taken up by Fig 2. The figure poses
it; it does not answer it.
- Build: rounded boxes + `FancyArrowPatch`, gradient axis via `imshow` + a grey-to-ink colormap.
  Report richness is carried by stacked line-length, the only motif. teal/clay = open/checklist
  as in Fig 2.
- Design rules learned here (author feedback): (1) no verdict labels on an exploratory figure,
  show it as a spectrum with two ends, not "X (rejected)"; (2) orienting prose ("same sleep, two
  reports", cross-refs to Paper 1) goes in the caption, not on the figure face; (3) earlier
  builds were chartjunk (filmstrips, sprocket holes, noise-dot boxes, caps-with-accent headings,
  "π = 0"/"reboot" in boxes), stripped to axis + two prediction vignettes.

**Fig 2, How the question reshapes the dream.** `fig2_question_reshapes_dream.py` *(built)*.
- (a) Share reporting ≥1 animal: free recall (33%) vs checklist (74%), Wilson 95% CIs, with
  the real-world dream base-rate band (5–11%, Hall–Van de Castle / Schredl) shaded.
- (b) Each condition's animal distribution vs real-world dream commonness against the
  real-dream profile: free recall tracks it (ρ = 0.89); the checklist distorts away from
  it (ρ = 0.66); person-level permutation distortion p = 0.014.
- One-line takeaway: *the form of the question drives what is reported as a dream, and
  cueing pulls reports away from genuine dream content.*

**Fig 3, The genuine dream profile across dozens of datasets (scale evidence).**
*(built, `fig3_dream_corpora.py`)*
Makes Fig 2's "real-dream profile" bulletproof: it is the pooled profile of 69 independent
DreamBank series (22,415 English reports), scored with the same 21-species lexicon.
- (a) *The animal base rate is stable across corpora.* One dot per corpus (size = report
  count) on the "share with ≥1 animal" axis, the Hall–Van de Castle / Schredl 5–11% band
  shaded, the report-weighted pooled rate (11.7%, median 9.9%) marked. The band falls out of
  the data, it is not assumed.
- (b) *The species profile reproduces across corpora.* Per corpus a faint dot per species
  (n ≥ 50); the ochre markers/line are the pooled profile dog > cat > horse > bird > fish.
  This is exactly the ground-truth ranking Fig 2 compares our two conditions against.

Honest scope, carried from the sourcing run: all 69 series come from one umbrella program
(DreamBank); SDDb's bulk API is auth-gated (see `datasets/dreams/MANIFEST.md`).
`collection_method` is our classification, diary-dominated, and the any-animal rate
co-varies with report length, so we deliberately do **not** headline an elicitation-method
effect (the confounded "cue-strength axis" idea is parked, length would have to be a
covariate). The earlier per-species free→checklist dumbbell stays as a supplementary panel.

### Dataset provenance for Fig 3
`datasets/dreams/` (built by the sourcing run):
- **DreamBank**, via the `DReAMy-lib/DreamBank-dreams-en` Hub mirror, preserves the `series`
  label per report. 69 series, 22,415 reports. Backbone of both panels.
- `corpora_summary.csv` (one row per series), `score_animals.py` (shared scorer),
  `build_corpora_summary.py` (re-runnable), `raw/dreambank_en.parquet`, `scored_reports.parquet`.
- **Not obtained:** SDDb (auth-gated bulk API), and published **Hall & Van de Castle /
  Schredl** norm tables (used only as the 5–11% reference band, not re-scored). Adding a
  second independent database is the obvious next strengthening.
Pipeline note: a small fetch script per source into `datasets/dreams/`, a `MANIFEST` row each, and a
shared `dream_corpora.py` that scores animal content uniformly so parts (a) and (b) run off
one pipeline.

**Fig 4, Dream recall and content shift with state, delay, elicitation, and presleep cue.**
*(built, `fig4_evidence_landscape.py`)*
An honest landscape, not a refutation chart. Four dumbbells, each two settings of one variable
with the report rate at each end joined by a bar (Δ = the shift). x = % of reports/awakenings
showing the queried feature; teal = sparser setting, clay = fuller setting (same teal/clay as
Figs 1–2); faint dots = individual studies behind each end. Rows are **not** sorted by gap.

The rows are split into two bands because they are not equal evidence for reconstruction:
- **Content (experimental, on-thesis).** *Presleep cue*: a randomized cue vs sham (Horowitz
  2023) puts the cued theme in 70% of reports vs 1% sham. A presleep cue ending up in the
  report is the strong evidence: it shows the report is assembled from available material.
- **Recall rate (weaker for the thesis).** *Sleep stage* (REM 82% vs NREM 43%, Nielsen 2000),
  *Retention delay* (lab arousal 83% vs daytime self-report 38%), *Elicitation* (lab awakening
  89% vs retrospective 54%). These move how *much* comes back. They are real, but a stored trace
  that is weakly encoded or forgotten would also show them, so they do not by themselves refute
  a recording.

Each row carries a one-line honest note on what kind of comparison it is. Two matter:
- **Retention delay is not within-subject.** Webb & Kersey's 83% is lab REM arousal (n=32); the
  37.5% is a *different* sample's daytime self-report (n=762). The bar is suggestive, not a clean
  paired contrast. (An earlier draft mislabeled this "within-subject", wrong.)
- **Elicitation compares different estimands.** 54% = share of *people* recalling ≥1 dream/week
  (a trait); 89% = share of *awakenings* yielding a report. Cross-study, not commensurable.

What changed and why (the author flagged the figure as "too strong"): the previous version drew
all four as equal "knobs a recording would ignore" with a Δ = 0 recording-null and gap-sorting.
That overstated both the size and the logic, because recall-rate effects are compatible with a
real-but-forgotten trace, and two of the gaps are confounded. The recording-null framing, the
gap-sort, and the strong title were removed. The genuine reconstruction signal lives in the
*content* band here and in Fig 2 (the prompt changes content), not in the rate effects.

Lucidity is not in the figure; it is a prose point for the text (the one confirmed case of
real-time experience in sleep, LaBerge 1981; Konkoly et al. 2021). A figure should read from
scratch, not carry an argument paragraph.

### Dataset provenance for Fig 4
`datasets/dream_literature/` (built by two sourcing runs): `dream_evidence_landscape.csv`
(95 study-level rate rows, `arm` column A–F) and `MANIFEST.md`. The figure draws on arm A
(Nielsen 2000 BBS Table 1, REM/NREM same-night recall), arm B (elicitation method, IJoDR/PMC),
arm E (presleep cue / incubation; the cue row anchors on Horowitz 2023, with other cue paradigms
as faint dots), and arm F (Webb & Kersey 1967). Arms C (lucid prevalence) and D (parasomnia
decoupling) stay in the CSV but are not plotted; C is a text point, D lives in Fig 1 and prose.
Every rate traces to a named study; review-quoted figures are flagged "as reported in".

Hard-won takeaways from Fig 4:
- Match the visual claim to the evidence. A dumbbell with a "recording predicts Δ = 0" null
  reads as a refutation; if the rows do not all refute a recording, do not draw that null.
- Group rows by what they actually show (content vs recall rate). Equal-looking bars imply equal
  evidence; a band split says which is the real argument.
- Put the confound in the row, not the footnotes. "different samples, not within-subject" and
  "different measures, cross-study" belong next to the bar that has the problem.
- Do not sort by gap. Gap-sorting dramatizes and invites the "too good" reaction; a fixed,
  meaningful order is more trustworthy.
- The strong reconstruction evidence is content-shaping (prompt changes content = Fig 2; cue
  woven in = Horowitz). Recall-rate effects are supporting, not load-bearing.
- Glyphs stay font-safe: Helvetica Neue has `Δ` and `●` but lacks `→`/`▲`; spell those out.

## Data provenance
Fig 1 (and the supplementary dumbbell) are computed directly from the behavioural data in
`jotform_data/` (open free-recall = Type A, n = 125; checklist = Type B, n = 116).
Statistics use a person-level Monte-Carlo permutation null (= the multivariate-hypergeometric
null), conditioning on reporting ≥1 animal so the rate effect is divided out of the
composition tests. Fig 2 is a schematic (no data). Fig 3 draws on the external dream corpora
listed above, scored with one shared pipeline.
