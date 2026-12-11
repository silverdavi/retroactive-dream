"""Write the public recall-experiment table from the raw JotForm exports.

Keeps only the fields the analysis uses. Drops name, email, phone, IP address and the
free comment box. Pet names written in the animal answers are redacted.
Run locally only; the raw exports are not released.
"""
import json
import os
import pandas as pd

HERE = os.path.dirname(__file__)
RAW = os.path.join(HERE, "..", "data", "raw", "jotform")
OUT = os.path.join(HERE, "..", "data", "recall_experiment.csv")

# Text to redact (pet names) is kept with the raw exports, which are not released.
with open(os.path.join(HERE, "..", "data", "raw", "redactions.json"), encoding="utf-8") as f:
    REDACT = json.load(f)
YES_NO = {"כן": "yes", "לא": "no"}


def clean(text):
    if pd.isna(text):
        return ""
    s = str(text)
    for a, b in REDACT.items():
        s = s.replace(a, b)
    return s


def main():
    a = pd.read_excel(os.path.join(RAW, "Dreams_Type_A2026-06-07_18_30_49.xlsx"))
    b = pd.read_excel(os.path.join(RAW, "Dreams_Type_B2026-06-07_18_30_33.xlsx"))
    rows = []
    for form, df, any_col, ans_col in (("open", a, 7, 8), ("checklist", b, None, 7)):
        for _, r in df.iterrows():
            rows.append({
                "form": form,
                "submission_date": pd.to_datetime(r.iloc[0]).date().isoformat(),
                "age": int(r.iloc[4]),
                "screening_yes": YES_NO[str(r.iloc[5]).strip()],
                "open_any_animal": YES_NO[str(r.iloc[any_col]).strip()] if any_col is not None else "",
                "animals_response": clean(r.iloc[ans_col]),
            })
    out = pd.DataFrame(rows).sample(frac=1, random_state=0).reset_index(drop=True)
    out.insert(0, "respondent", range(1, len(out) + 1))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.to_csv(OUT, index=False, encoding="utf-8")
    print(len(out), "rows ->", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
