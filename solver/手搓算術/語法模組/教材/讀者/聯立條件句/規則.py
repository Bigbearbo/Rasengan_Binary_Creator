# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_數欄 = ('s_val', 'd_val', 'd_val2', 'd_val3', 'k', 'n', 'tot', 'c1', 'c2', 'a1', 'b1', 'a2', 'b2')

def _去複數(w: str | None) -> str:
    s = (w or '').strip().lower()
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
    if any((w in s.lower().split() for w in _觸['速率字']['線索'])):
        from 概念 import 速率條件
        if (回 := 速率條件.交(讀者, 句號, 句, _觸['速率字'], _觸, M.數們, sim, _去複數)) != '不歸':
            return 回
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
            elif k in ('n1', 'n2', 'n1b', 'n2b', 't1', 't2') and v is not None:
                解析[k] = _去複數(v)
            else:
                解析[k] = v
        if 型 == 'diff_only_part':
            解析['d_val'] = 解析.get('d_val') or 解析.get('d_val2') or 解析.get('d_val3')
        結構 = {'型': 型, 'gd': 解析, '數們': [x for x in M.數們(句) if (x[5] or '').lower() != 'times'], '問型': {k: _觸.get(k) for k in ('問型_大數', '問型_小數', '問型_第一', '問型_第二', '問型_第三', '問型_項樣板')}}
        return sim(讀者, 句號, 句, 結構)
    return '不歸'
