"""yfinance 0.1.63 互換層のテスト.

既存テストは yf.Ticker をモックするため、yfinance 内部の pandas 非互換を検出できない。
ここでは HTTP 応答だけを差し替え、yfinance 本体の history() を実際に通す。
"""

from unittest.mock import MagicMock

import pandas as pd
import pytest

from src.external.yfinance_compat import yf

DAY = 86400
BASE_TS = 1735776000  # 2025-01-02 00:00:00 UTC


def _chart_payload(events=None):
    timestamps = [BASE_TS + i * DAY for i in range(3)]
    result = {
        "meta": {"exchangeTimezoneName": "Asia/Tokyo", "priceHint": 2},
        "timestamp": timestamps,
        "indicators": {
            "quote": [
                {
                    "open": [100.0, 101.0, 102.0],
                    "high": [101.0, 102.0, 103.0],
                    "low": [99.0, 100.0, 101.0],
                    "close": [100.5, 101.5, 102.5],
                    "volume": [1000, 1100, 1200],
                }
            ],
            "adjclose": [{"adjclose": [100.5, 101.5, 102.5]}],
        },
    }
    if events is not None:
        result["events"] = events
    return {"chart": {"result": [result], "error": None}}


def _session_returning(payload):
    response = MagicMock()
    response.text = "{}"
    response.json.return_value = payload
    session = MagicMock()
    session.get.return_value = response
    return session


@pytest.mark.parametrize(
    "events",
    [
        None,
        {"dividends": {str(BASE_TS + DAY): {"amount": 5.0, "date": BASE_TS + DAY}}},
        {
            "splits": {
                str(BASE_TS + DAY): {
                    "date": BASE_TS + DAY,
                    "numerator": 2,
                    "denominator": 1,
                }
            }
        },
    ],
    ids=["no_events", "dividends_only", "splits_only"],
)
def test_history_returns_rows_when_actions_are_missing(events):
    ticker = yf.Ticker("1615.T", session=_session_returning(_chart_payload(events)))

    df = ticker.history(start="2025-01-01", end="2025-01-10", auto_adjust=False)

    assert len(df) == 3
    assert isinstance(df.index, pd.DatetimeIndex)
    assert df["Close"].tolist() == [100.5, 101.5, 102.5]
    assert df["Dividends"].notna().all()
    assert df["Stock Splits"].notna().all()


def test_history_keeps_actions_values():
    events = {
        "dividends": {str(BASE_TS + DAY): {"amount": 5.0, "date": BASE_TS + DAY}},
        "splits": {
            str(BASE_TS + 2 * DAY): {
                "date": BASE_TS + 2 * DAY,
                "numerator": 2,
                "denominator": 1,
            }
        },
    }
    ticker = yf.Ticker("1615.T", session=_session_returning(_chart_payload(events)))

    df = ticker.history(start="2025-01-01", end="2025-01-10", auto_adjust=False)

    assert df["Dividends"].tolist() == [0.0, 5.0, 0.0]
    assert df["Stock Splits"].tolist() == [0.0, 0.0, 2.0]
