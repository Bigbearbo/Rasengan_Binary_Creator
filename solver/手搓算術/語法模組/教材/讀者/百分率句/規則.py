# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_數欄 = ('p', 'r', 'r2', 't', 'intr', 'old', 'new', 'final', 'final2', 'orig', 'whole', 'part')

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('百分率')
    if sim is None:
        return '不歸'
    s = 句.strip()
    for 規 in _觸.get('句型') or []:
        m = re.match(規['regex'], s)
        if not m:
            continue
        型 = 規['型']
        if 型 == 'simple_interest_q_time':
            問句 = (讀者.句們[-1] if getattr(讀者, '句們', None) else '') or ''
            mt = re.search('(?i)\\b(?:in|over|for|after)\\s+(?P<t>\\d+(?:\\.\\d+)?)\\s+years?\\b', 問句)
            if not mt:
                return '【規則守門】單利題缺少存款／借款年數，無法計算利息'
            gd = m.groupdict()
            解析 = {'p': F(gd['p']), 'r': F(gd['r']), 't': F(mt.group('t'))}
            結構 = {'型': 'simple_interest_full', 'gd': 解析, '數們': M._數們(句), '問型': {k: _觸.get(k) or [] for k in ('問型_利息', '問型_本利和', '問型_本金', '問型_原價', '問型_售價', '問型_百分率')}}
            return sim(讀者, 句號, 句, 結構)
        if 型 == 'simple_interest_missing_t':
            return '【規則守門】單利題缺少存款／借款年數，無法計算利息'
        if 型 == 'discount_missing_price':
            return '【規則守門】僅給折扣率、缺少原價或折後價，無法計算金額'
        gd = m.groupdict()
        解析 = {k: F(v) if k in _數欄 and v is not None else v for k, v in gd.items()}
        if 解析.get('r') is None and 解析.get('r2') is not None:
            解析['r'] = 解析['r2']
        if 解析.get('final') is None and 解析.get('final2') is not None:
            解析['final'] = 解析['final2']
        結構 = {'型': 型, 'gd': 解析, '數們': M._數們(句), '問型': {k: _觸.get(k) or [] for k in ('問型_利息', '問型_本利和', '問型_本金', '問型_原價', '問型_售價', '問型_百分率')}}
        return sim(讀者, 句號, 句, 結構)
    return '不歸'
