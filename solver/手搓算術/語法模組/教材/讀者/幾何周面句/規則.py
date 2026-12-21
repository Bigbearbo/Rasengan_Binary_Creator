# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))

def _單(u: str | None) -> str:
    s = (u or 'unit').strip().lower()
    對 = {'cm': 'cm', 'centimeter': 'cm', 'centimeters': 'cm', 'm': 'm', 'meter': 'm', 'meters': 'm', 'km': 'km', 'kilometer': 'km', 'kilometers': 'km', 'ft': 'ft', 'foot': 'ft', 'feet': 'ft', 'in': 'in', 'inch': 'in', 'inches': 'in'}
    return 對.get(s, s)

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('周長面積')
    if sim is None:
        return '不歸'
    s = 句.strip()
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], s)
        if not m:
            continue
        型 = 規['型']
        if 型 == 'trap_missing_h':
            return '【規則守門】梯形僅給上下底、缺少高度，無法求面積'
        gd = m.groupdict()
        us = {_單(gd.get(k)) for k in ('u', 'u1', 'u2', 'u3') if gd.get(k)}
        if len(us) > 1:
            return '【規則守門】幾何邊長與面積單位不一致，未換算前拒答'
        unit = next(iter(us), 'cm')
        結構 = {'型': 型, 'unit': unit, 'gd': {k: F(v) if k in ('s', 'area', 'perim', 'v', 'b', 'h', 'b1', 'b2') and v else v for k, v in gd.items()}, '數們': M._數們(句), '問型': {k: _觸.get(k) or [] for k in ('問型_面積', '問型_周長', '問型_邊長', '問型_長', '問型_寬', '問型_高', '問型_底')}}
        return sim(讀者, 句號, 句, 結構)
    return '不歸'
