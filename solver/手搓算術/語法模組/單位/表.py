"""單位模組的兩張表：固定單位表（全隊共用、只讀）＋題目暫時單位（只活在一題）。

Claude 子代理（語法模組化）2026-11-25。
固定表唯一來源＝轉換庫\\轉換表.json 的「單位」「單位英文」；本資料夾 補充表.json 只補它還沒有的維度（貨幣）。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from 核心 import INCONSISTENT, Refusal, need  # noqa: E402

HERE = Path(__file__).resolve().parent
SHARED_TABLE = HERE.parent.parent / "轉換庫" / "轉換表.json"
EXTRA_TABLE = HERE / "補充表.json"

# 只當名詞、不當單位的字（共用表把 eggs 收成「個」，這裡不跟）
NOT_UNITS = {"eggs", "m", "l", "g"}  # 單字母縮寫太容易撞（m＝公尺／分，l＝公升／磅），交讀題器帶語境再傳全名

IRREGULAR = {"feet": "foot", "inches": "inch", "loaves": "loaf", "knives": "knife", "shelves": "shelf",
             "leaves": "leaf", "people": "person", "children": "child", "teeth": "tooth", "geese": "goose",
             "mice": "mouse", "men": "man", "women": "woman", "dozen": "dozen", "series": "series", "glasses": "glass",
             "boxes": "box", "dishes": "dish", "batches": "batch", "benches": "bench", "buses": "bus"}


def singular(word: str) -> str:
    w = word.strip().lower()
    if w in IRREGULAR:
        return IRREGULAR[w]
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith(("ches", "shes", "sses", "xes", "zes")):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


@dataclass(frozen=True)
class Unit:
    canon: str        # 正名（中文，固定表）或 題:bucket（暫時單位）
    dim: str          # 維度名；暫時單位＝"題內"
    factor: Fraction  # 對該維度最小單位的倍率；暫時單位＝1
    english: tuple    # (單數, 複數)


class FixedTable:
    """固定單位表：英文字 → Unit。只讀。"""

    def __init__(self, shared=SHARED_TABLE, extra=EXTRA_TABLE):
        dims, words, show = {}, {}, {}
        for path in (shared, extra):
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            for dim, units in data["單位"].items():
                dims.setdefault(dim, {}).update(units)
            words.update(data["單位英文"])
            show.update(data.get("顯示英文", {}))
        self.by_canon = {}
        for dim, units in dims.items():
            for canon, f in units.items():
                need(canon not in self.by_canon, "table_conflict", f"{canon} 在兩個維度")
                eng = tuple(show.get(canon, [canon, canon]))
                self.by_canon[canon] = Unit(canon, dim, Fraction(f), eng)
        self.by_word = {}
        for w, canon in words.items():
            if w in NOT_UNITS:
                continue
            need(canon in self.by_canon, "table_conflict", f"{w}→{canon} 沒有倍率")
            self.by_word[w.lower()] = self.by_canon[canon]
        self.sources = [str(shared), str(extra)]

    def lookup(self, word: str):
        w = word.strip().lower()
        return self.by_word.get(w) or self.by_word.get(singular(w))

    def dim_units(self, dim):
        return [u for u in self.by_canon.values() if u.dim == dim]


@dataclass
class Definition:
    amount: Fraction
    unit: str          # 定義用的單位（英文原字）
    evidence: str      # 原句
    item: str | None = None


@dataclass
class ProblemUnits:
    """題目暫時單位：盒、袋、桶……只存在這一題的狀態表裡。"""

    defs: dict = field(default_factory=dict)

    def define(self, name: str, amount, unit: str, evidence: str = "", item: str | None = None):
        key = singular(name)
        amount = Fraction(amount)
        need(amount > 0, "nonpositive_definition", f"1 {key} = {amount} {unit}", INCONSISTENT)
        new = Definition(amount, unit, evidence, item)
        old = self.defs.get(key)
        if old is not None and (old.amount, singular(old.unit)) != (amount, singular(unit)):
            raise Refusal("conflicting_problem_unit", f"{key}: {old.amount} {old.unit} vs {amount} {unit}", INCONSISTENT)
        self.defs[key] = new
        return new

    def get(self, name: str):
        return self.defs.get(singular(name))

    def as_state(self):
        """寫進 #315 狀態表用的樣子（英文短句層＋原句）。"""
        return [{"unit": k, "equals": str(d.amount), "of": d.unit, "item": d.item, "evidence": d.evidence}
                for k, d in self.defs.items()]


_TABLE = None


def fixed_table() -> FixedTable:
    global _TABLE
    if _TABLE is None:
        _TABLE = FixedTable()
    return _TABLE
