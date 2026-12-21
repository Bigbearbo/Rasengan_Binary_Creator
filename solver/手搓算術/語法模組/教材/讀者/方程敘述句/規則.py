# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))

def _解數(tok: str | None) -> F | None:
    if not tok:
        return None
    s = tok.strip().lower()
    表 = _觸.get('數詞表') or {}
    if s in 表:
        return F(表[s])
    try:
        return F(s)
    except (ValueError, ZeroDivisionError):
        return None

def _正規算符(op: str | None) -> str:
    s = (op or '').strip().lower()
    if s in ('plus', 'add', 'adding', 'increased by', 'more', 'greater', 'sum'):
        return '+'
    if s in ('minus', 'subtract', 'subtracting', 'decreased by', 'less', 'fewer', 'difference'):
        return '-'
    return '+'

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    if not re.search('(?i)\\b(?:a|a\\s+certain|an\\s+unknown|some)\\s+number\\b', 句):
        return '不歸'
    for p in _觸.get('拒型') or []:
        if re.search(p, 句):
            return '【規則守門】方程敘述句含不等式或缺數值條件，無法唯一求解'
    sim = 教材.模擬('一元一次方程')
    if sim is None:
        return '不歸'
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], 句.strip())
        if not m:
            continue
        gd = m.groupdict()
        型 = 規['型']
        a = _解數(gd.get('a')) if 'a' in gd else F(1)
        b = _解數(gd.get('b')) if 'b' in gd else F(0)
        c = _解數(gd.get('c')) if 'c' in gd else None
        if c is None or ('a' in gd and a is None) or ('b' in gd and b is None):
            return '【規則守門】方程敘述句缺少必要數值欄'
        op = '+'
        if 型 in ('x_minus_b_eq_c',):
            op = '-'
        elif 'op' in gd:
            op = _正規算符(gd.get('op'))
        elif 'dir' in gd:
            op = _正規算符(gd.get('dir'))
        除 = 型 in ('x_div_a_op_b_eq_c', 'x_div_a_eq_c')
        數們 = [x for x in M._數們(句) if not re.match('\\s*times\\b', 句[x[1]:])]
        結構 = {'型': 型, 'a': a, 'b': b, 'c': c, 'op': op, '除': 除, '有b': 'b' in gd, '數們': 數們, '問型': _觸.get('問型') or []}
        return sim(讀者, 句號, 句, 結構)
    return '【規則守門】方程敘述句缺少可建立等式的必要條件'
