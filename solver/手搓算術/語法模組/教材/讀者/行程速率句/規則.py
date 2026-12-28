# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_數欄 = ('d', 'd1', 'd2', 'v', 'v1', 'v2', 'vf', 'vs', 't', 't1', 't2', 'lead', 'tlead', 'sh', 'sm', 'eh', 'em')
_距單位欄 = ('du', 'du1', 'du1b', 'du2', 'du2b', 'du3')
_時單位欄 = ('tu', 'tu1', 'tu2')

def _單(u: str | None) -> str:
    表 = _觸.get('單位正規') or {}
    s = (u or '').strip().lower()
    return 表.get(s, s)

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('速率時間距離')
    if sim is None:
        return '不歸'
    s = 句.strip()
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], s)
        if not m:
            continue
        型 = 規['型']
        if 型 == 'basic_v_only':
            return '【規則守門】僅給速率、缺少時間或距離，無法求行程距離或耗時'
        gd = dict(m.groupdict())
        if 型 == 'two_leg_roundtrip':
            gd['d2'] = gd['d1']
            gd['du2'] = gd['du1']
            型 = 'two_leg_dv'
        dus = {_單(gd.get(k)) for k in _距單位欄 if gd.get(k)}
        tus = {_單(gd.get(k)) for k in _時單位欄 if gd.get(k)}
        if len(dus) > 1 or len(tus) > 1:
            return '【規則守門】行程距離或時間單位不一致，未換算前拒答'
        結構 = {'型': 型, 'du': next(iter(dus), 'km'), 'tu': next(iter(tus), 'hr'), 'gd': {k: F(v) if k in _數欄 and v is not None else v for k, v in gd.items()}, '數們': M._數們(句), '問型': {k: _觸.get(k) or [] for k in ('問型_距離', '問型_時間', '問型_速率')}}
        return sim(讀者, 句號, 句, 結構)
    return '不歸'
