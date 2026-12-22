"""Turn the filled-in labelling sheet into data/gold_100.csv, with validation.

Usage:
    python src/import_gold.py data/gold_100_labelled.csv      (CSV export, or .tsv / .txt paste)
    python src/import_gold.py data/gold_100_labelling.xlsx    (Excel sheet "label_me")

Fails loudly if any ticket is unlabelled or has a label outside data/labels.md.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labels import INTENTS, URGENCIES  # noqa: E402


def validate(df: pd.DataFrame) -> list[str]:
    problems = []
    for col, allowed in [("intent", INTENTS), ("urgency", URGENCIES)]:
        vals = df[col].astype("string").str.strip().str.lower()
        missing = df.loc[vals.isna() | (vals == ""), "ticket_id"].tolist()
        bad = df.loc[vals.notna() & (vals != "") & ~vals.isin(allowed), "ticket_id"].tolist()
        if missing:
            problems.append(f"{col} missing for {len(missing)} tickets, e.g. {missing[:5]}")
        if bad:
            problems.append(f"{col} not in label set for {bad[:5]}")
    if df["ticket_id"].duplicated().any():
        problems.append("duplicate ticket_id rows")
    return problems


def main(path: str) -> None:
    if path.lower().endswith((".csv", ".tsv", ".txt")):
        df = pd.read_csv(path, dtype=str, sep=None, engine="python")  # sniffs comma or tab
    else:
        df = pd.read_excel(path, sheet_name="label_me", dtype=str)
    df.columns = [c.strip().lower() for c in df.columns]
    if "notes" not in df.columns:
        df["notes"] = ""
    problems = validate(df)
    if problems:
        sys.exit("Not saved:\n- " + "\n- ".join(problems))
    df["intent"] = df["intent"].str.strip().str.lower()
    df["urgency"] = df["urgency"].str.strip().str.lower()
    out = df[["ticket_id", "intent", "urgency", "notes"]]
    out.to_csv("data/gold_100.csv", index=False)
    print(f"Saved data/gold_100.csv ({len(out)} tickets)")
    print(out["intent"].value_counts().to_string())
    print(out["urgency"].value_counts().to_string())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
