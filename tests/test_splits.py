"""Checks on the splits: sizes, no overlap, no near-duplicates, valid labels."""
import sys
from pathlib import Path

import pandas as pd
import pytest
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from labels import INTENT_TO_TEAM, INTENTS, QUEUE_TO_INTENT, URGENCIES  # noqa: E402

SPLITS = ROOT / "data" / "splits"
pytestmark = pytest.mark.skipif(not (SPLITS / "train.csv").exists(),
                                reason="run src/make_splits.py first")


def load():
    train = pd.read_csv(SPLITS / "train.csv")
    test = pd.read_csv(SPLITS / "test.csv")
    gold = pd.read_csv(SPLITS / "gold_text.csv")
    return train, test, gold


def test_sizes():
    train, test, gold = load()
    assert (len(train), len(test), len(gold)) == (700, 200, 100)


def test_no_id_overlap():
    train, test, gold = load()
    ids = [set(train.ticket_id), set(test.ticket_id), set(gold.ticket_id)]
    assert not (ids[0] & ids[1]) and not (ids[0] & ids[2]) and not (ids[1] & ids[2])


def test_no_near_duplicates_across_splits():
    train, test, gold = load()
    texts = pd.concat([train.text, test.text, gold.text]).tolist()
    X = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit_transform(texts)
    sims = (X @ X.T).toarray()
    n_tr, n_te = len(train), len(test)
    cross = [sims[:n_tr, n_tr:], sims[n_tr:n_tr + n_te, n_tr + n_te:]]
    assert max(c.max() for c in cross) < 0.9


def test_labels_valid():
    train, test, _ = load()
    for df in (train, test):
        assert df.intent.isin(INTENTS).all()
        assert df.urgency.isin(URGENCIES).all()


def test_label_maps_consistent():
    assert set(QUEUE_TO_INTENT.values()) == set(INTENTS)
    assert set(INTENT_TO_TEAM) == set(INTENTS)
