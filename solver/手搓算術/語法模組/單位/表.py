# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from 核心 import INCONSISTENT, Refusal, need
HERE = Path(__file__).resolve().parent
SHARED_TABLE = HERE.parent.parent / '轉換庫' / '轉換表.json'
EXTRA_TABLE = HERE / '補充表.json'
NOT_UNITS = {'eggs', 'm', 'l', 'g'}
IRREGULAR = {'feet': 'foot', 'inches': 'inch', 'loaves': 'loaf', 'knives': 'knife', 'shelves': 'shelf', 'leaves': 'leaf', 'people': 'person', 'children': 'child', 'teeth': 'tooth', 'geese': 'goose', 'mice': 'mouse', 'men': 'man', 'women': 'woman', 'dozen': 'dozen', 'series': 'series', 'glasses': 'glass', 'boxes': 'box', 'dishes': 'dish', 'batches': 'batch', 'benches': 'bench', 'buses': 'bus'}

def singular(word: str) -> str:
    w = word.strip().lower()
    if w in IRREGULAR:
        return IRREGULAR[w]
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'sses', 'xes', 'zes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

@dataclass(frozen=True)
class Unit:
    canon: str
    dim: str
    factor: Fraction
    english: tuple

class FixedTable:

    def __init__(self, shared=SHARED_TABLE, extra=EXTRA_TABLE):
        dims, words, show = ({}, {}, {})
        self.after_number = {}
        self.rate_abbrev = {}
        for path in (shared, extra):
            data = json.loads(Path(path).read_text(encoding='utf-8'))
            self.after_number.update(data.get('數後縮寫', {}))
            self.rate_abbrev.update(data.get('速率縮寫', {}))
            for dim, units in data['單位'].items():
                dims.setdefault(dim, {}).update(units)
            words.update(data['單位英文'])
            show.update(data.get('顯示英文', {}))
        self.by_canon = {}
        for dim, units in dims.items():
            for canon, f in units.items():
                need(canon not in self.by_canon, 'table_conflict', f'{canon} 在兩個維度')
                eng = tuple(show.get(canon, [canon, canon]))
                self.by_canon[canon] = Unit(canon, dim, Fraction(f), eng)
        self.by_word = {}
        for w, canon in words.items():
            if w in NOT_UNITS:
                continue
            need(canon in self.by_canon, 'table_conflict', f'{w}→{canon} 沒有倍率')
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
    unit: str
    evidence: str
    item: str | None = None

@dataclass
class ProblemUnits:
    defs: dict = field(default_factory=dict)

    def define(self, name: str, amount, unit: str, evidence: str='', item: str | None=None):
        key = singular(name)
        amount = Fraction(amount)
        need(amount > 0, 'nonpositive_definition', f'1 {key} = {amount} {unit}', INCONSISTENT)
        new = Definition(amount, unit, evidence, item)
        old = self.defs.get(key)
        if old is not None and (old.amount, singular(old.unit)) != (amount, singular(unit)):
            raise Refusal('conflicting_problem_unit', f'{key}: {old.amount} {old.unit} vs {amount} {unit}', INCONSISTENT)
        self.defs[key] = new
        return new

    def get(self, name: str):
        return self.defs.get(singular(name))

    def as_state(self):
        return [{'unit': k, 'equals': str(d.amount), 'of': d.unit, 'item': d.item, 'evidence': d.evidence} for k, d in self.defs.items()]
_TABLE = None

def fixed_table() -> FixedTable:
    global _TABLE
    if _TABLE is None:
        _TABLE = FixedTable()
    return _TABLE
