"""yfinance 0.1.63 を pandas 2.x で動かすための互換層.

yfinance は必ずこのモジュール経由で import する（``from src.external.yfinance_compat import yf``）。

0.1.63 の ``utils.parse_actions`` は、期間内に配当・分割が無いと object 型 index の空
DataFrame を返す。pandas 2.x では ``history()`` 内の ``pd.concat`` の結果も object 型
Index になり、直後の ``df.index.tz_localize`` が AttributeError で落ちる（pandas 1.3.5
では DatetimeIndex に寄せられていた）。空のときだけ DatetimeIndex の空フレームに差し替える。

yfinance を最新版へ上げないのは、1.x が curl_cffi 必須で本番（FreeBSD）に wheel が無いため。
版を上げるときはこの互換層ごと見直す。
"""

import pandas as pd
import yfinance as yf
import yfinance.utils as _yf_utils

# 元の関数は yfinance.utils 側に1回だけ退避する。reload でこのモジュールの辞書が使い回されても
# 差し替え済みの関数を「元」と取り違えず、自分自身を呼び続けないようにするため
if not hasattr(_yf_utils, "_compat_original_parse_actions"):
    _yf_utils._compat_original_parse_actions = _yf_utils.parse_actions
_original_parse_actions = _yf_utils._compat_original_parse_actions


def _empty_actions(column, tz):
    index = pd.DatetimeIndex([])
    if tz is not None:
        index = index.tz_localize(tz)
    return pd.DataFrame({column: pd.Series(dtype="float64")}, index=index)


def _parse_actions(data, tz=None):
    dividends, splits = _original_parse_actions(data, tz)
    if dividends.empty:
        dividends = _empty_actions("Dividends", tz)
    if splits.empty:
        splits = _empty_actions("Stock Splits", tz)
    return dividends, splits


_yf_utils.parse_actions = _parse_actions

__all__ = ["yf"]
