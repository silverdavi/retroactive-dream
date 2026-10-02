# The retroactive dream: data and code

Data and analysis code for Silver, D. H., "The retroactive dream: dream content constructed
after waking" (submitted to *Consciousness and Cognition*).

## Data

- `data/recall_experiment.csv`: the online recall experiment (n = 241, 4 to 12 April 2023).
  One row per respondent, in shuffled order. Columns:
  - `respondent`: row id assigned at release
  - `form`: `open` (open question) or `checklist`
  - `submission_date`: date of the response (no time of day was recorded)
  - `age`: years
  - `screening_yes`: answer to the screening item (generally healthy, no severe sleep
    disorder, recalls dreams at least occasionally)
  - `open_any_animal`: open form only, answer to "Do you remember any animal that appeared in
    your dream last night?"
  - `animals_response`: the named animals (open form, up to four, free text) or the marked
    boxes (checklist form), in Hebrew as entered

  Names, email addresses, phone numbers, IP addresses and the optional comment box were
  removed before release, and two pet names written in the answers were replaced with
  `[name]`.
- `data/dreambank_corpora_summary.csv`: one row per DreamBank series (69 series, 22,415 English
  reports). The share of reports mentioning any animal and each of 21 species, scored with
  `analysis/dreambank/score_animals.py`. The report texts are not redistributed.
- `data/dream_evidence_landscape.csv`: the published study-level rates plotted in Figure 4,
  with the source of each row.

## Reproduce

```
pip install -r requirements.txt
python analysis/recall_experiment.py        # every recall-experiment number in the paper
python analysis/dreambank/build_corpora_summary.py   # rebuilds the DreamBank table (downloads DreamBank)
cd figures && python fetch_animal_icons.py && for f in fig*.py; do python $f; done
```

`analysis/recall_experiment.py` writes `results/recall_experiment.json`: the rates with
Wilson 95% CIs, the age summary, Spearman ρ for each condition against the dream-report
commonness ranking, the one-sided person-level permutation test (10,000 shuffles among
respondents who named at least one species), and the same analysis without the 13
respondents who answered no to the screening item.

## Sources and licences

Code is released under the MIT licence and data under CC BY 4.0 (see `LICENSE`). DreamBank
reports come from the Hugging Face set `DReAMy-lib/DreamBank-dreams-en`, a copy of
dreambank.net (Domhoff and Schneider). Figure 2 markers are OpenMoji icons (CC BY-SA 4.0),
downloaded by `figures/fetch_animal_icons.py` and not redistributed here.

The study was approved by the institutional research ethics committee, and participants gave
informed consent.
