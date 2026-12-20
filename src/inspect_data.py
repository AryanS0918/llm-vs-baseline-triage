"""Day 1, task 1: profile the raw ticket dataset.

Usage:
    python src/inspect_data.py data/raw/<file>.csv

Writes results/data_profile.md. Read-only: does not change the raw file.
"""
import re
import sys
from pathlib import Path

import pandas as pd

PII_PATTERNS = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "phone": r"\+?\d[\d\s().-]{8,}\d",
    "url": r"https?://\S+",
    "placeholder_tag": r"<(?:name|email|tel_num|acc_num)>",
}


def text_of(df: pd.DataFrame) -> pd.Series:
    return df["subject"].fillna("") + " " + df["body"].fillna("")


def near_dup_key(body: pd.Series, n_words: int = 25) -> pd.Series:
    """Lower-cased, letters only, first n words. Crude but catches templated repeats."""
    cleaned = body.str.lower().str.replace(r"[^a-z ]", " ", regex=True)
    return cleaned.str.split().str[:n_words].str.join(" ")


def main(path: str) -> None:
    df = pd.read_csv(path)
    en = df[df["language"] == "en"].copy()
    t = text_of(en)
    key = near_dup_key(en["body"])

    out = []
    out.append("# Data profile\n")
    out.append(f"Source file: `{Path(path).name}`\n")
    out.append(f"- Total rows: {len(df):,}")
    out.append(f"- Columns: {', '.join(df.columns)}")
    out.append(f"- Languages: {df['language'].value_counts().to_dict()}")
    out.append(f"- English rows: {len(en):,}")
    out.append(f"- English rows by `version`: {en['version'].value_counts().to_dict()}")
    out.append(f"- Missing subject (EN): {en['subject'].isna().sum():,}")
    out.append(f"- Body length (chars, EN): median {en['body'].str.len().median():.0f}, "
               f"min {en['body'].str.len().min()}, max {en['body'].str.len().max()}")
    out.append(f"- Exact duplicate bodies (EN): {en['body'].duplicated().sum()}")
    out.append(f"- Rows sharing first 25 words with another row (EN): "
               f"{key.duplicated(keep=False).sum():,}\n")

    for col in ["type", "queue", "priority"]:
        vc = en[col].value_counts()
        out.append(f"## `{col}` (EN)\n")
        out.append("| value | count | share |\n|---|---:|---:|")
        for k, v in vc.items():
            out.append(f"| {k} | {v:,} | {v / len(en):.1%} |")
        out.append("")

    out.append("## queue x priority (EN)\n")
    out.append(pd.crosstab(en["queue"], en["priority"]).to_markdown())
    out.append("")

    out.append("## PII scan (EN, subject + body)\n")
    out.append("| pattern | rows matching |\n|---|---:|")
    for name, pat in PII_PATTERNS.items():
        out.append(f"| {name} | {t.str.contains(pat, regex=True).sum():,} |")
    out.append("")

    Path("results").mkdir(exist_ok=True)
    Path("results/data_profile.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
