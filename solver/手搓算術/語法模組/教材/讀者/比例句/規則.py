# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_分表 = _觸.get('分數詞表') or {}
_主鍵 = ('比例', 'main')
_NUM = '\\d+(?:\\.\\d+)?(?:[eE][+-]?\\d+)?'
_RE_缺總量 = re.compile('(?i)^(?:some\\s+(?:money|[a-z]+)|an?\\s+amount\\s+of\\s+[a-z]+)\\s+(?:is|are)\\s+(?:divided|shared|split)\\s+(?:(?:among|between)\\s+[A-Za-z, ]+\\s+)?in\\s+the\\s+ratio\\s+\\d+\\s*:\\s*\\d+(?:\\s*:\\s*\\d+)?\\.?$')
_RE_比例式丁 = re.compile(f'(?i)^the\\s+ratio\\s+of\\s+(?P<a>{_NUM})\\s+to\\s+(?P<b>{_NUM})\\s+(?:is\\s+equal\\s+to|equals?)\\s+the\\s+ratio\\s+of\\s+(?P<c>{_NUM})\\s+to\\s+(?:a|an\\s+unknown)\\s+number\\.?$')
_RE_比例式丙 = re.compile(f'(?i)^the\\s+ratio\\s+of\\s+(?P<a>{_NUM})\\s+to\\s+(?P<b>{_NUM})\\s+(?:is\\s+equal\\s+to|equals?)\\s+the\\s+ratio\\s+of\\s+(?:a|an\\s+unknown)\\s+number\\s+to\\s+(?P<d>{_NUM})\\.?$')
_RE_比例尺 = re.compile(f'(?i)^(?:a|the)\\s+(?:map|model|blueprint|drawing|plan)\\s+uses?\\s+a\\s+scale\\s+of\\s+(?P<a>{_NUM})\\s+(?P<ua>[a-z]+)\\s+to\\s+(?P<b>{_NUM})\\s+(?P<ub>[a-z]+)\\.?$')
_RE_對應基準 = re.compile(f'(?i)^(?:in\\s+a\\s+[a-z ]+,\\s*)?(?P<a>{_NUM})\\s+(?P<ua>[a-z]+)\\s+corresponds?\\s+to\\s+(?P<b>{_NUM})\\s+(?P<ub>[a-z]+)\\.?$')
_RE_配方基準 = re.compile(f'(?i)^(?:a|an|the)\\s+(?P<h>[a-z ]+?)\\s+(?:uses?|contains?|mixes?|combines?|has|needs?)\\s+(?P<ua>[a-z]+)\\s+and\\s+(?P<ub>[a-z]+)\\s+in\\s+the\\s+ratio\\s+(?P<a>{_NUM})\\s*:\\s*(?P<b>{_NUM})\\.?$')
_RE_對應量A = re.compile(f'(?i)^(?:you\\s+have|there\\s+(?:is|are|were)|a\\s+player\\s+has|she\\s+has|he\\s+has|the\\s+model\\s+has|(?:the|this)\\s+[a-z]+\\s+has)\\s+(?P<c>{_NUM})\\s+(?:[a-z]+\\s+of\\s+)?(?P<uc>[a-z]+)(?:\\s+(?:in\\s+(?:total|all)|altogether|in\\s+(?:the|this)\\s+[a-z]+))?\\.?$')
_RE_對應量B = re.compile(f'(?i)^(?:(?:two|2)\\s+[a-z]+\\s+are\\s+(?P<c1>{_NUM})\\s+(?P<uc1>[a-z]+)\\s+apart\\s+on\\s+the\\s+(?:map|drawing|plan|blueprint)|(?:if\\s+)?(?:it|the\\s+[a-z]+|a\\s+[a-z]+|they|we|you)\\s+(?:uses?|has|have|needs?|contains?)\\s+(?P<c2>{_NUM})\\s+(?:[a-z]+\\s+of\\s+)?(?P<uc2>[a-z]+))(?:,.*)?\\.?$')
_RE_比例列 = re.compile(f'(?i)\\bin\\s+the\\s+ratio\\s+(?P<r1>{_NUM})\\s*:\\s*(?P<r2>{_NUM})(?:\\s*:\\s*(?P<r3>{_NUM}))?\\b')
_RE_三名 = re.compile('\\b(?P<n1>[A-Z][a-z]+),\\s*(?P<n2>[A-Z][a-z]+),?\\s+and\\s+(?P<n3>[A-Z][a-z]+)\\b')
_RE_兩名 = re.compile('\\b(?P<n1>[A-Z][a-z]+)\\s+and\\s+(?P<n2>[A-Z][a-z]+)\\b')
_RE_分配總 = re.compile(f'(?i)\\b(?:a\\s+(?:sum|total)\\s+of\\s+)?\\$?(?P<total>{_NUM})\\s+(?P<unit>[a-z]+)\\s+(?:(?:is|are)\\s+(?:divided|shared|split)|in\\s+total)\\b')
_RE_錢總 = re.compile(f'(?i)(?:^|\\s)\\$(?P<total>{_NUM})\\s+(?:is|are|was|were)\\s+(?:divided|shared|split)\\b')
_RE_動詞總 = re.compile(f'(?i)\\b(?:share|divide|split|have)\\s+\\$?(?P<total>{_NUM})\\s+(?P<unit>[a-z]+)\\b')
_RE_分數移轉 = re.compile('(?i)\\b(?P<src>[A-Z][a-z]+)\\s+gives?\\s+(?P<frac>[a-z-]+|\\d+/\\d+)\\s+of\\s+(?:her|his|their)\\s+[a-z]+\\s+to\\s+(?P<dst>[A-Z][a-z]+)\\b')

def _單(w: str | None) -> str:
    s = (w or 'unit').strip().lower()
    對 = {'cm': 'cm', 'centimeter': 'cm', 'centimeters': 'cm', 'm': 'm', 'meter': 'm', 'meters': 'm', 'km': 'km', 'kilometer': 'km', 'kilometers': 'km', 'mi': 'mi', 'mile': 'mi', 'miles': 'mi', 'in': 'in', 'inch': 'in', 'inches': 'in'}
    return 對.get(s, s.rstrip('s') if len(s) > 3 and s.endswith('s') else s)

def _解分(raw: str) -> F | None:
    s = raw.strip().lower()
    if s in _分表:
        return F(_分表[s])
    if '/' in s:
        try:
            return F(s)
        except Exception:
            return None
    return None

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 子表
    import 每句出事實 as M
    sim = 教材.模擬('比與比例')
    if sim is None:
        return '不歸'
    表 = 子表.取(讀者.簿)
    s = 句.strip()
    句們 = getattr(讀者, '句們', None) or []
    全題 = ' '.join(句們)
    事實們: list[dict] = []
    if _RE_缺總量.match(s):
        return '【規則守門】僅提供比例但缺少總量或任一分項數值，無法求解'
    m = _RE_比例式丁.match(s)
    if m:
        事實們.append({'事實': '比例式', 'a': F(m.group('a')), 'b': F(m.group('b')), 'c': F(m.group('c')), 'd': None})
    elif (m := _RE_比例式丙.match(s)):
        事實們.append({'事實': '比例式', 'a': F(m.group('a')), 'b': F(m.group('b')), 'c': None, 'd': F(m.group('d'))})
    elif (m := (_RE_比例尺.match(s) or _RE_對應基準.match(s) or _RE_配方基準.match(s))):
        事實們.append({'事實': '比例基準', 'a': F(m.group('a')), 'b': F(m.group('b')), 'ua': _單(m.group('ua')), 'ub': _單(m.group('ub')), '原a': m.group('ua').lower(), '原b': m.group('ub').lower(), '容器': (m.groupdict().get('h') or '').split()[-1].lower() if m.groupdict().get('h') else None})
        if 句們 and s != 句們[-1].strip():
            mq = _RE_對應量B.match(句們[-1].strip())
            if mq:
                c_raw = mq.group('c1') or mq.group('c2')
                uc_raw = mq.group('uc1') or mq.group('uc2')
                if c_raw and uc_raw:
                    事實們.append({'事實': '比例對應', 'c': F(c_raw), 'uc': _單(uc_raw)})
    elif (m := (_RE_對應量A.match(s) or _RE_對應量B.match(s))) and any((_RE_比例尺.search(x) or _RE_對應基準.search(x) or _RE_配方基準.search(x) for x in 句們)):
        gd = m.groupdict()
        c_raw = gd.get('c') or gd.get('c1') or gd.get('c2')
        uc_raw = gd.get('uc') or gd.get('uc1') or gd.get('uc2')
        if c_raw and uc_raw:
            事實們.append({'事實': '比例對應', 'c': F(c_raw), 'uc': _單(uc_raw), '原c': uc_raw.lower()})
    elif (m := _RE_分數移轉.search(s)) and _RE_比例列.search(全題):
        fv = _解分(m.group('frac'))
        if fv is None:
            return '【規則守門】無法辨識移轉分數'
        事實們.append({'事實': '分數移轉', '給方': m.group('src'), '收方': m.group('dst'), '分': fv})
    elif _RE_比例列.search(全題):
        if re.fullmatch('[A-Z][a-z]+(?:,\\s*[A-Z][a-z]+)+\\.?', s):
            表.記('比例', _主鍵, '前置名', None, 句號, 註='|'.join(re.findall('[A-Z][a-z]+', s)))
            return None
        m_tot = _RE_錢總.search(s) or _RE_分配總.search(s) or _RE_動詞總.search(s)
        if m_tot:
            m3 = _RE_三名.search(s)
            m2 = _RE_兩名.search(s) if not m3 else None
            r_pre = 表.末('比例', _主鍵, '前置名')
            if m3:
                names = [m3.group('n1'), m3.group('n2'), m3.group('n3')]
            elif m2:
                names = [m2.group('n1'), m2.group('n2')]
            elif r_pre and r_pre.get('註'):
                m1 = re.match('^([A-Z][a-z]+)\\b', s)
                names = r_pre['註'].split('|') + ([m1.group(1)] if m1 else [])
                表.記('比例', _主鍵, '前置名', None, 句號, 註='')
            else:
                names = None
            錢 = _RE_錢總.search(s)
            事實們.append({'事實': '分配總量', '總': F(m_tot.group('total')), '單位': 'dollar' if 錢 else _單(m_tot.group('unit')), '名們': names})
        m_rat = _RE_比例列.search(s)
        if m_rat:
            rs = [F(m_rat.group('r1')), F(m_rat.group('r2'))]
            if m_rat.group('r3'):
                rs.append(F(m_rat.group('r3')))
            事實們.append({'事實': '比例列', '比們': rs})
    if not 事實們:
        return '不歸'
    結構 = {'事實們': 事實們}
    res = sim(讀者, 句號, 句, 結構)
    if res is not None:
        return res
    登量 = 結構.get('_登量') or '總量'
    登物 = 結構.get('_登物') or 'unit'
    for x in M._數們(句):
        讀者.登記(句號, x, 登量, '*', 登物, '比例數', '')
    return None
