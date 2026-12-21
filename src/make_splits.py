"""Day 1, task 1.4: sample 1,000 English tickets and split 700 / 200 / 100.

Usage:
    python src/make_splits.py data/raw/aa_dataset-tickets-multi-lang-5-2-50-version.csv

Steps
1. English rows only; map queue -> intent and priority -> urgency (src/labels.py).
2. Clean text: <br> -> newline, collapse whitespace. Text = subject + body.
3. Drop exact duplicates and near-duplicates (same first 25 words).
4. Shuffle with a fixed seed, then walk the shuffled pool and keep a ticket only if
   its TF-IDF cosine similarity to every ticket already kept is below 0.9.
   That guarantees no near-duplicate pair across (or within) the three splits.
5. First 700 kept -> train, next 200 -> test, last 100 -> gold. Fully random,
   not stratified (decision 2026-12-21).

Outputs
- data/splits/train.csv, data/splits/test.csv     (text + dataset labels)
- data/splits/gold_dataset_labels.csv             (dataset labels for gold; DO NOT
                                                   open until hand-labelling is done)
- data/gold_100_labelling.xlsx                    (labelling sheet, no labels shown)
- results/split_report.md
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labels import INTENTS, PRIORITY_TO_URGENCY, QUEUE_TO_INTENT, URGENCIES  # noqa: E402

SEED = 42
N_TRAIN, N_TEST, N_GOLD = 700, 200, 100
SIM_THRESHOLD = 0.9
CANDIDATES = 1500  # pool to draw from before near-dup filtering


def clean(s: pd.Series) -> pd.Series:
    s = s.fillna("").str.replace("<br>", "\n", regex=False)
    s = s.str.replace(r"[ \t]+", " ", regex=True).str.replace(r"\n{3,}", "\n\n", regex=True)
    return s.str.strip()


def near_dup_key(text: pd.Series, n_words: int = 25) -> pd.Series:
    cleaned = text.str.lower().str.replace(r"[^a-z ]", " ", regex=True)
    return cleaned.str.split().str[:n_words].str.join(" ")


def load(path: str) -> pd.DataFrame:
    raw = pd.read_csv(path)
    raw["ticket_id"] = "row_" + raw.index.astype(str)  # row number in the raw file
    en = raw[raw["language"] == "en"].copy()
    en["subject"] = clean(en["subject"])
    en["body"] = clean(en["body"])
    en["text"] = (en["subject"] + "\n\n" + en["body"]).str.strip()
    en["intent"] = en["queue"].map(QUEUE_TO_INTENT)
    en["urgency"] = en["priority"].map(PRIORITY_TO_URGENCY)
    assert en["intent"].notna().all(), "unmapped queue value"
    assert en["urgency"].notna().all(), "unmapped priority value"
    return en


def dedupe(en: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    n0 = len(en)
    en = en.drop_duplicates(subset="text")
    n1 = len(en)
    en = en[~near_dup_key(en["body"]).duplicated(keep="first")]
    return en, {"english": n0, "after_exact": n1, "after_prefix": len(en)}


def pick_non_similar(pool: pd.DataFrame, n_needed: int) -> tuple[pd.DataFrame, int]:
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
    X = vec.fit_transform(pool["text"])
    kept, skipped = [], 0
    for i in range(X.shape[0]):
        if kept:
            sims = (X[kept] @ X[i].T).toarray().ravel()
            if sims.max() >= SIM_THRESHOLD:
                skipped += 1
                continue
        kept.append(i)
        if len(kept) == n_needed:
            break
    if len(kept) < n_needed:
        raise RuntimeError("not enough distinct tickets; raise CANDIDATES")
    return pool.iloc[kept], skipped


def write_labelling_sheet(gold: pd.DataFrame, path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "label_me"
    headers = ["ticket_id", "subject", "body", "intent", "urgency", "notes"]
    ws.append(headers)
    for _, r in gold.iterrows():
        ws.append([r["ticket_id"], r["subject"], r["body"], None, None, None])
    for c in ws[1]:
        c.font = Font(bold=True)
    widths = {"A": 11, "B": 35, "C": 90, "D": 20, "E": 12, "F": 30}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    n = len(gold) + 1
    dv_i = DataValidation(type="list", formula1='"' + ",".join(INTENTS) + '"', allow_blank=True)
    dv_u = DataValidation(type="list", formula1='"' + ",".join(URGENCIES) + '"', allow_blank=True)
    ws.add_data_validation(dv_i)
    ws.add_data_validation(dv_u)
    dv_i.add(f"D2:D{n}")
    dv_u.add(f"E2:E{n}")
    ws.freeze_panes = "B2"
    wb.save(path)


def main(path: str) -> None:
    en = load(path)
    en, counts = dedupe(en)
    pool = en.sample(n=CANDIDATES, random_state=SEED)
    total = N_TRAIN + N_TEST + N_GOLD
    picked, skipped = pick_non_similar(pool, total)

    train = picked.iloc[:N_TRAIN]
    test = picked.iloc[N_TRAIN:N_TRAIN + N_TEST]
    gold = picked.iloc[N_TRAIN + N_TEST:]

    out = Path("data/splits")
    out.mkdir(parents=True, exist_ok=True)
    cols = ["ticket_id", "subject", "body", "text", "type", "queue", "priority", "intent", "urgency"]
    train[cols].to_csv(out / "train.csv", index=False)
    test[cols].to_csv(out / "test.csv", index=False)
    gold[["ticket_id", "queue", "priority", "intent", "urgency"]].to_csv(
        out / "gold_dataset_labels.csv", index=False)
    gold[["ticket_id", "subject", "body", "text"]].to_csv(out / "gold_text.csv", index=False)
    write_labelling_sheet(gold, Path("data/gold_100_labelling.xlsx"))

    lines = ["# Split report\n",
             f"- Seed: {SEED}; near-duplicate cosine threshold: {SIM_THRESHOLD}",
             f"- English tickets: {counts['english']:,}",
             f"- After exact-duplicate removal: {counts['after_exact']:,}",
             f"- After same-first-25-words removal: {counts['after_prefix']:,}",
             f"- Candidates skipped as near-duplicates (cosine >= {SIM_THRESHOLD}): {skipped}",
             f"- Train / test / gold: {len(train)} / {len(test)} / {len(gold)}\n",
             "## Intent counts (dataset labels; gold column hidden until labelling is done)\n",
             "| intent | train | test |", "|---|---:|---:|"]
    for i in INTENTS:
        lines.append(f"| {i} | {(train.intent == i).sum()} | {(test.intent == i).sum()} |")
    lines += ["", "## Urgency counts\n", "| urgency | train | test |", "|---|---:|---:|"]
    for u in URGENCIES:
        lines.append(f"| {u} | {(train.urgency == u).sum()} | {(test.urgency == u).sum()} |")
    Path("results").mkdir(exist_ok=True)
    Path("results/split_report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
