"""輸出格式模組 API（Claude 子代理（語法模組化）2026-11-25）。

  render(Fraction(9, 4))                      → "2.25"
  render(Fraction(7, 3))                      → "7/3"
  render(Fraction(7, 3), style="帶分數")       → "2 1/3"
  render(Fraction(2, 3), style="小數", digits=2) → "0.67"（notes 有 approx）
  render(Fraction(8000), unit=("milliliter", "milliliters")) → "8000 milliliters"

內部一律存精確 Fraction；只有最後輸出才選格式。style：自動／整數／小數／分數／帶分數。
策略在 策略\，一條一個檔；各檔宣告 STYLES（它接哪些 style），依 PRIORITY 依序試，第一個回字串的勝。
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from 核心 import INCONSISTENT, INSUFFICIENT, UNSUPPORTED, Refusal, load_strategies  # noqa: E402

STRATEGIES = HERE / "策略"


def render(value, style: str = "自動", unit=None, digits=None, detail=False):
    value = Fraction(value)
    req = {"Refusal": Refusal, "INCONSISTENT": INCONSISTENT, "INSUFFICIENT": INSUFFICIENT,
           "UNSUPPORTED": UNSUPPORTED, "digits": digits, "notes": []}
    text = None
    used = None
    for strat in load_strategies(STRATEGIES):
        if style not in strat.STYLES:
            continue
        text = strat.render(value, style, req)
        if text is not None:
            used = strat.NAME
            break
    if text is None:
        raise Refusal("no_format_strategy", f"value={value} style={style}", UNSUPPORTED)
    if unit:
        singular, plural = unit if isinstance(unit, (tuple, list)) else (unit, unit)
        text = f"{text} {singular if value == 1 else plural}"
    if detail:
        return {"text": text, "strategy": used, "notes": req["notes"]}
    return text
