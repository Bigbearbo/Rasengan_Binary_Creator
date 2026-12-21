# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))

def _單(u: str | None) -> str:
    s = (u or 'unit').strip().lower()
    對 = {'cm': 'cm', 'centimeter': 'cm', 'centimeters': 'cm', 'm': 'm', 'meter': 'm', 'meters': 'm', 'km': 'km', 'kilometer': 'km', 'kilometers': 'km', 'ft': 'ft', 'foot': 'ft', 'feet': 'ft', 'in': 'in', 'inch': 'in', 'inches': 'in', 'mi': 'mi', 'mile': 'mi', 'miles': 'mi'}
    return 對.get(s, s)

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('畢氏定理')
    if sim is None:
        return '不歸'
    問句 = (讀者.句們[-1] if getattr(讀者, '句們', None) else '') or ''
    if 句號 == 0 and _觸.get('雙句梯子'):
        全文 = ' '.join(getattr(讀者, '句們', None) or [])
        ml = re.search(_觸['雙句梯子'], 全文)
        if ml:
            ua, uc = (_單(ml.group('ua')), _單(ml.group('uc')))
            if ua != uc:
                return '【規則守門】梯子與牆距單位不一致，未換算前拒答'
            讀者._梯子已吃 = True
            return sim(讀者, 句號, 全文, {'型': 'leg_hyp', 'a': F(ml.group('a')), 'b': None, 'c': F(ml.group('c')), '單位': ua, '數們': [F(ml.group('c')), F(ml.group('a'))], '問型_斜邊': _觸.get('問型_斜邊') or [], '問型_另一股': _觸.get('問型_另一股') or []})
    if getattr(讀者, '_梯子已吃', False) and 句號 == 1:
        return None
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], 句.strip())
        if not m:
            continue
        型 = 規['型']
        if 型 == 'missing_side':
            return '【規則守門】直角三角形僅提供一條邊，缺少另一邊長無法套用畢氏定理'
        if 型 == 'rect_diag' and (not re.search('(?i)\\bdiagonal\\b', 問句)):
            return '不歸'
        gd = m.groupdict()
        a_s = gd.get('a')
        b_s = gd.get('b')
        c_s = gd.get('c') or gd.get('c1') or gd.get('c2')
        ua = gd.get('ua')
        ub = gd.get('ub')
        uc = gd.get('uc') or gd.get('uc1') or gd.get('uc2')
        單位們 = {_單(u) for u in (ua, ub, uc) if u}
        if len(單位們) > 1:
            return '【規則守門】直角三角形各邊單位不一致，未換算前拒答'
        單位 = next(iter(單位們), 'length')
        數們 = M._數們(句)
        結構 = {'型': 型, 'a': F(a_s) if a_s else None, 'b': F(b_s) if b_s else None, 'c': F(c_s) if c_s else None, '單位': 單位, '數們': 數們, '問型_斜邊': _觸.get('問型_斜邊') or [], '問型_另一股': _觸.get('問型_另一股') or []}
        return sim(讀者, 句號, 句, 結構)
    return '不歸'
