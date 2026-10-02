"""Numbers reported for the recall experiment.

Reads data/recall_experiment.csv and prints the per-condition rates with Wilson 95% CIs,
the age summary, the Spearman correlation of each condition's species profile with the
dream-report commonness ranking, and the person-level permutation test of the gap.
Writes results/recall_experiment.json.
"""
import json
import os
import re
from collections import Counter

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = os.path.join(os.path.dirname(__file__), "..")
CSV = os.path.join(ROOT, "data", "recall_experiment.csv")

HE2EN = {'כלב': 'dog', 'חתול': 'cat', 'נחש': 'snake', 'ציפור': 'bird', 'סוס': 'horse',
         'עכביש': 'spider', 'אריה': 'lion', 'פיל': 'elephant', 'דוב': 'bear',
         'דולפין': 'dolphin', "ג'ירפ": 'giraffe', 'דג': 'fish', 'ארנב': 'rabbit',
         'זברה': 'zebra', 'פינגוין': 'penguin', 'ליוויתן': 'whale', 'לוויתן': 'whale',
         'כריש': 'shark', 'זאב': 'wolf', 'סנאי': 'squirrel', 'תוכי': 'parrot',
         "ג'וק": 'cockroach', 'חיה אחרת': 'other'}
NO = ['אף', 'לא הופיע', 'לא היו', 'לא זוכר', 'אין']
# Commonness rank of animals in dream reports (Hall-Van de Castle, Schredl); 1 = most common
NORM_RANK = {'dog': 1, 'cat': 2, 'horse': 3, 'bird': 4, 'snake': 5, 'fish': 6, 'spider': 7,
             'lion': 8, 'bear': 9, 'wolf': 9, 'rabbit': 9, 'elephant': 12, 'dolphin': 12,
             'parrot': 12, 'cockroach': 12, 'zebra': 15, 'penguin': 15, 'whale': 15,
             'shark': 15, 'squirrel': 15, 'giraffe': 15}
SPECIES = sorted(NORM_RANK, key=NORM_RANK.get)
N_PERM = 10_000


def animals(text):
    if not isinstance(text, str) or not text.strip():
        return []
    if any(k in text for k in NO) and len(text) < 60:
        return []
    out = []
    for part in re.split(r'[\n,/]+', text):
        for he, en in HE2EN.items():
            if he in part:
                out.append(en)
                break
    return [x for x in dict.fromkeys(out) if x != 'other']


def reported_any(text):
    """Checklist rate: any marked box, including an unclassified 'other animal'."""
    if not isinstance(text, str) or not text.strip():
        return False
    return not (any(k in text for k in NO) and len(text) < 60)


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def profile_rho(lists):
    c = Counter(a for x in lists for a in x)
    tot = sum(c.values())
    shares = [c[a] / tot if tot else 0.0 for a in SPECIES]
    return -spearmanr([NORM_RANK[a] for a in SPECIES], shares)[0]


def analyse(df):
    lists = [animals(t) for t in df.animals_response]
    is_open = (df.form == "open").to_numpy()
    k_open = int((df[is_open].open_any_animal == "yes").sum())
    k_check = int(sum(reported_any(t) for t in df[~is_open].animals_response))
    n_open, n_check = int(is_open.sum()), int((~is_open).sum())
    r_open = profile_rho([l for l, o in zip(lists, is_open) if o])
    r_check = profile_rho([l for l, o in zip(lists, is_open) if not o])
    # Respondents who named no species add nothing to either profile, so the labels are
    # shuffled among those who named at least one.
    named = [(l, o) for l, o in zip(lists, is_open) if l]
    n_lists = [l for l, _ in named]
    n_lab = np.array([o for _, o in named])
    rng = np.random.default_rng(0)
    null = np.empty(N_PERM)
    for i in range(N_PERM):
        lab = rng.permutation(n_lab)
        null[i] = (profile_rho([l for l, o in zip(n_lists, lab) if o])
                   - profile_rho([l for l, o in zip(n_lists, lab) if not o]))
    return {
        "n_open": n_open, "n_checklist": n_check,
        "open_any_animal": [k_open, *wilson(k_open, n_open)],
        "checklist_any_animal": [k_check, *wilson(k_check, n_check)],
        "rho_open": float(r_open), "rho_checklist": float(r_check),
        "n_named_species": len(n_lists),
        "permutation_p_one_sided": float((np.sum(null >= r_open - r_check) + 1) / (N_PERM + 1)),
        "n_permutations": N_PERM,
        "checklist_species_counts": dict(Counter(
            a for l, o in zip(lists, is_open) if not o for a in l).most_common()),
    }


def main():
    df = pd.read_csv(CSV, keep_default_na=False)
    res = analyse(df)
    res.update({
        "age_mean": float(df.age.mean()), "age_sd": float(df.age.std()),
        "age_min": int(df.age.min()), "age_max": int(df.age.max()),
        "collection_dates": [df.submission_date.min(), df.submission_date.max()],
        "screening_no": int((df.screening_yes == "no").sum()),
    })
    screened = analyse(df[df.screening_yes == "yes"])
    res["excluding_screening_no"] = {k: screened[k] for k in (
        "n_open", "n_checklist", "open_any_animal", "checklist_any_animal",
        "rho_open", "rho_checklist", "permutation_p_one_sided")}
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "recall_experiment.json"), "w") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
