# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_數欄 = ('s_val', 'd_val', 'd_val2', 'd_val3', 'k', 'n', 'tot', 'c1', 'c1s', 'c2', 'a1', 'b1', 'a2', 'b2', 'v', 'vs', 'total')
_不規則複數 = {'cookies': 'cookie', 'pies': 'pie', 'ties': 'tie', 'movies': 'movie', 'brownies': 'brownie', 'smoothies': 'smoothie', 'beanies': 'beanie', 'hoodies': 'hoodie'}
_貨幣正規 = {'dollar': 'dollars', 'dollars': 'dollars', 'cent': 'cents', 'cents': 'cents', 'euro': 'euros', 'euros': 'euros', 'pound': 'pounds', 'pounds': 'pounds', '$': 'dollars'}

def _去複數(w: str | None) -> str:
    s = (w or '').strip().lower()
    if s in _不規則複數:
        return _不規則複數[s]
    if s.endswith('ies') and len(s) > 4:
        return s[:-3] + 'y'
    if s.endswith('es') and len(s) > 3 and (s[-3] in ('s', 'x', 'z', 'h')):
        return s[:-2]
    if s.endswith('s') and len(s) > 2:
        return s[:-1]
    return s

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('二元一次聯立')
    if sim is None:
        return '不歸'
    s = 句.strip()
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], s)
        if not m:
            continue
        型 = 規['型']
        gd = m.groupdict()
        解析 = {}
        for k, v in gd.items():
            if k in _數欄 and v is not None:
                解析[k] = F(v)
            elif k in ('n1', 'n1b', 'n2', 'n2b', 't1', 't2') and v is not None:
                解析[k] = _去複數(v)
            else:
                解析[k] = v
        if 型 == 'diff_only_part':
            解析['d_val'] = 解析.get('d_val') or 解析.get('d_val2') or 解析.get('d_val3')
        if 型 == 'linear_2x2_eq':
            if 解析.get('c1') is None and 解析.get('c1s') is not None:
                解析['c1'] = 解析['c1s']
            raw_curr = (解析.get('curr') or 解析.get('sym') or 'dollars').strip().lower()
            解析['curr'] = _貨幣正規.get(raw_curr, 'dollars')
        if 型 == 'linear_unit_price':
            if 解析.get('n1') is None and 解析.get('n1b') is not None:
                解析['n1'] = 解析['n1b']
            if 解析.get('v') is None and 解析.get('vs') is not None:
                解析['v'] = 解析['vs']
            raw_curr = (解析.get('curr') or 解析.get('sym') or 'dollars').strip().lower()
            解析['curr'] = _貨幣正規.get(raw_curr, 'dollars')
        結構 = {'型': 型, 'gd': 解析, '數們': [x for x in M._數們(句) if (x[5] or '').lower() != 'times'], '問型': {k: _觸.get(k) for k in ('問型_大數', '問型_小數', '問型_第一', '問型_第二', '問型_第三', '問型_項樣板')}}
        return sim(讀者, 句號, 句, 結構)
    return '不歸'
