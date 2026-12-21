# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))

def _單(w: str | None) -> str:
    s = (w or 'unit').strip().lower()
    對 = {'cm': 'cm', 'centimeter': 'cm', 'centimeters': 'cm', 'm': 'm', 'meter': 'm', 'meters': 'm', 'km': 'km', 'kilometer': 'km', 'kilometers': 'km', 'mi': 'mi', 'mile': 'mi', 'miles': 'mi', 'in': 'in', 'inch': 'in', 'inches': 'in'}
    return 對.get(s, s.rstrip('s') if len(s) > 3 and s.endswith('s') else s)

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('比與比例')
    if sim is None:
        return '不歸'
    s = 句.strip()
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], s)
        if not m:
            continue
        型 = 規['型']
        if 型 == 'ratio_missing_total':
            return '【規則守門】僅提供比例但缺少總量或任一分項數值，無法求解'
        gd = m.groupdict()
        數們 = M._數們(句)
        if 型 == 'split3':
            結構 = {'型': 'split', 'total': F(gd['total']), 'unit': _單(gd['unit']), 'names': [gd['n1'], gd['n2'], gd['n3']], 'ratios': [F(gd['r1']), F(gd['r2']), F(gd['r3'])], '數們': 數們}
            return sim(讀者, 句號, 句, 結構)
        if 型 == 'split2_named':
            結構 = {'型': 'split', 'total': F(gd['total']), 'unit': _單(gd['unit']), 'names': [gd['n1'], gd['n2']], 'ratios': [F(gd['r1']), F(gd['r2'])], '數們': 數們}
            return sim(讀者, 句號, 句, 結構)
        if 型 == 'split3_anon':
            結構 = {'型': 'split', 'total': F(gd['total']), 'unit': _單(gd['unit']), 'names': ['first', 'second', 'third'], 'ratios': [F(gd['r1']), F(gd['r2']), F(gd['r3'])], '數們': 數們}
            return sim(讀者, 句號, 句, 結構)
        if 型 == 'split2_anon':
            結構 = {'型': 'split', 'total': F(gd['total']), 'unit': _單(gd['unit']), 'names': ['first', 'second'], 'ratios': [F(gd['r1']), F(gd['r2'])], '數們': 數們}
            return sim(讀者, 句號, 句, 結構)
        if 型 == 'prop_eq_d':
            結構 = {'型': 'prop_eq', 'a': F(gd['a']), 'b': F(gd['b']), 'c': F(gd['c']), 'd': None, '數們': 數們}
            return sim(讀者, 句號, 句, 結構)
        if 型 == 'prop_eq_c':
            結構 = {'型': 'prop_eq', 'a': F(gd['a']), 'b': F(gd['b']), 'c': None, 'd': F(gd['d']), '數們': 數們}
            return sim(讀者, 句號, 句, 結構)
        if 型 in ('scale_base', 'recipe_base'):
            結構 = {'型': 'prop_base', 'a': F(gd['a']), 'b': F(gd['b']), 'ua': _單(gd['ua']), 'ub': _單(gd['ub']), '數們': 數們}
            res = sim(讀者, 句號, 句, 結構)
            if res is not None:
                return res
            句們 = getattr(讀者, '句們', None) or []
            if len(句們) == 2 and 句號 == 0:
                q_sent = 句們[-1].strip()
                mq = re.match('(?i)^if\\s+(?:it|the\\s+[a-z]+|a\\s+[a-z]+|they|we|you)\\s+(?:uses?|has|have|needs?|contains?)\\s+(?P<c>\\d+(?:\\.\\d+)?)\\s+(?:[a-z]+\\s+of\\s+)?(?P<uc>[a-z]+)\\s*,', q_sent)
                if mq:
                    return sim(讀者, 句號, 句, {'型': 'prop_second', 'c': F(mq.group('c')), 'uc': _單(mq.group('uc')), '數們': M._數們(q_sent)})
            return None
        if 型 == 'prop_second':
            if not getattr(讀者, '比例基準', None):
                return '不歸'
            c_raw = gd.get('c') or gd.get('c1') or gd.get('c2')
            uc_raw = gd.get('uc') or gd.get('uc1') or gd.get('uc2')
            結構 = {'型': 'prop_second', 'c': F(c_raw), 'uc': _單(uc_raw), '數們': 數們}
            return sim(讀者, 句號, 句, 結構)
    return '不歸'
