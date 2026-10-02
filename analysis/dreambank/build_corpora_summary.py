"""Score the DreamBank series with the shared scorer and write
data/dreambank_corpora_summary.csv.

Downloads DReAMy-lib/DreamBank-dreams-en from the Hugging Face Hub on first run and caches
it in data/raw/ (not redistributed).
"""

import os
import re
import pandas as pd

from score_animals import SPECIES, score_text, report_has_any_animal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
RAW = os.path.join(ROOT, "data", "raw")

# --- collection-method classification -------------------------------------
# DreamBank does not store an elicitation-method field. These labels are our
# best classification from each series' DreamBank documentation/description.
# Buckets: lab_awakening / diary / questionnaire / most_recent_dream / mixed /
# unknown. The DreamBank default is a long-term personal dream journal (diary);
# group/normative samples were collected as written recent-dream sets.
DREAMBANK_METHOD = {
    # lab REM/home-lab awakening collection
    "miami-lab": "lab_awakening",
    # Hall/Van de Castle and college normative samples: students wrote a set of
    # recent dreams (the classic most-recent / recent-dream report method).
    "norms-m": "most_recent_dream",
    "norms-f": "most_recent_dream",
    "hall_female": "most_recent_dream",
    "peru-m": "most_recent_dream",
    "peru-f": "most_recent_dream",
    "ucsc_women": "most_recent_dream",
    "bay_area_girls_456": "most_recent_dream",
    "bay_area_girls_789": "most_recent_dream",
    "midwest_teens-f": "most_recent_dream",
    "midwest_teens-m": "most_recent_dream",
    "west_coast_teens": "most_recent_dream",
    "seventh_graders": "most_recent_dream",
    # themed prompt collection
    "wedding": "questionnaire",
    # blind-dreamer studies: questionnaire/interview-elicited sets
    "blind-f": "mixed",
    "blind-m": "mixed",
}
# Everything else in DreamBank is an individual long-term dream journal.
DREAMBANK_METHOD_DEFAULT = "diary"


def summarize(df, source, method_of):
    """df needs columns: corpus, text. method_of: corpus -> method label."""
    rows = []
    scored = []
    for corpus, g in df.groupby("corpus", sort=False):
        texts = g["text"].fillna("").astype(str).tolist()
        sets = [score_text(t) for t in texts]
        words = [len(re.findall(r"\b\w+\b", t)) for t in texts]
        n = len(texts)
        any_animal = sum(1 for s in sets if s) / n
        row = {
            "corpus": corpus,
            "source": source,
            "collection_method": method_of(corpus),
            "n_reports": n,
            "any_animal_rate": round(any_animal, 4),
            "mean_report_words": round(sum(words) / n, 1),
        }
        for sp in SPECIES:
            row[sp] = round(sum(1 for s in sets if sp in s) / n, 4)
        rows.append(row)
        for t, s, w in zip(texts, sets, words):
            rec = {"corpus": corpus, "source": source, "n_words": w,
                   "any_animal": int(bool(s))}
            for sp in SPECIES:
                rec[sp] = int(sp in s)
            scored.append(rec)
    return pd.DataFrame(rows), pd.DataFrame(scored)


def load_dreambank():
    path = os.path.join(RAW, "dreambank_en.parquet")
    if not os.path.exists(path):
        from datasets import load_dataset
        os.makedirs(RAW, exist_ok=True)
        load_dataset("DReAMy-lib/DreamBank-dreams-en", split="train").to_parquet(path)
    df = pd.read_parquet(path)
    df = df.rename(columns={"series": "corpus", "dreams": "text"})
    return df[["corpus", "text"]].copy()


def main():
    frames_summary = []
    frames_scored = []

    # --- DreamBank (Hugging Face: DReAMy-lib/DreamBank-dreams-en) ---
    db = load_dreambank()
    s, sc = summarize(
        db, "dreambank_hf",
        lambda c: DREAMBANK_METHOD.get(c, DREAMBANK_METHOD_DEFAULT),
    )
    frames_summary.append(s)
    frames_scored.append(sc)

    summary = pd.concat(frames_summary, ignore_index=True)
    scored = pd.concat(frames_scored, ignore_index=True)

    summary = summary.sort_values(["source", "n_reports"], ascending=[True, False])
    out_csv = os.path.join(ROOT, "data", "dreambank_corpora_summary.csv")
    summary.to_csv(out_csv, index=False)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    scored.to_parquet(os.path.join(ROOT, "results", "dreambank_scored_reports.parquet"))

    # --- console report ---
    tot = len(scored)
    pooled = scored["any_animal"].mean()
    print(f"corpora: {len(summary)}  reports: {tot}")
    print(f"pooled any-animal rate: {pooled:.4f}")
    print("per species pooled share (top 12):")
    shares = {sp: scored[sp].mean() for sp in SPECIES}
    for sp, v in sorted(shares.items(), key=lambda kv: -kv[1])[:12]:
        print(f"  {sp:10s} {v*100:5.2f}%")
    print("wrote", out_csv)


if __name__ == "__main__":
    main()
