import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from import_gold import validate  # noqa: E402


def test_complete_sheet_passes():
    df = pd.DataFrame({"ticket_id": ["a", "b"], "intent": ["technical_issue", "HR_Request "],
                       "urgency": ["high", "Low"]})
    assert validate(df) == []


def test_missing_and_bad_labels_fail():
    df = pd.DataFrame({"ticket_id": ["a", "b"], "intent": [None, "refunds"],
                       "urgency": ["urgent", "low"]})
    problems = validate(df)
    assert any("intent missing" in p for p in problems)
    assert any("intent not in label set" in p for p in problems)
    assert any("urgency not in label set" in p for p in problems)
