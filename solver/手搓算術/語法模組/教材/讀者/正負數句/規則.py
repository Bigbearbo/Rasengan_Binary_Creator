# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))

def _單(u: str | None) -> str:
    s = (u or 'unit').strip().lower()
    對 = {'degree': 'degree', 'degrees': 'degree', 'meter': 'meter', 'meters': 'meter', 'm': 'meter', 'foot': 'foot', 'feet': 'foot', 'ft': 'foot', 'dollar': 'dollar', 'dollars': 'dollar'}
    return 對.get(s, s)

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('正負數')
    if sim is None:
        return '不歸'
    s = 句.strip()
    for p in _觸.get('拒型') or []:
        if re.search(p, s):
            if getattr(讀者, '正負狀態', None) or re.search('(?i)\\b(?:temperature|elevation|altitude|submarine|balance|degrees?)\\b', s):
                return '【規則守門】正負數變化句缺少明確方向或數值，無法求解'
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], s)
        if not m:
            continue
        gd = m.groupdict()
        型 = 規['型']
        數們 = M._數們(句)
        原數 = (gd.get('v') or gd.get('v2') or '').replace(',', '')
        號 = -1 if gd.get('neg') else 1
        if 規.get('需問型'):
            問句 = (讀者.句們[-1] if getattr(讀者, '句們', None) else '') or ''
            if not any((re.search(p, 問句) for p in _觸.get('問型') or [])):
                continue
        if 型 == 'init':
            v = F(原數) * 號 * 規.get('sign', 1)
            unit = _單(gd.get('u_raw') or 規.get('unit'))
            結構 = {'型': 'init', 'v': v, 'unit': unit, 'domain': 規.get('domain'), '數們': 數們, '問型': _觸.get('問型') or []}
            return sim(讀者, 句號, 句, 結構)
        if 型 == 'delta':
            if not getattr(讀者, '正負狀態', None):
                問句 = (讀者.句們[-1] if getattr(讀者, '句們', None) else '') or ''
                if any((re.search(p, 問句) for p in _觸.get('問型') or [])):
                    return '【規則守門】缺少起始溫度／海拔／餘額，無法計算變化後數值'
                return '不歸'
            v = F(原數) * 號
            unit = _單(gd.get('u_raw') or 規.get('unit'))
            結構 = {'型': 'delta', 'v': v, 'dir': 規['dir'], 'unit': unit, '數們': 數們, '問型': _觸.get('問型') or []}
            return sim(讀者, 句號, 句, 結構)
    return '不歸'
