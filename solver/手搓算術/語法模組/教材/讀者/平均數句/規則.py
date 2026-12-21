# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_數表 = _表['數詞表']
_NUM = '\\d+(?:\\.\\d+)?'
_NWORD = '(?:one|two|three|four|five|six|seven|eight|nine|ten|\\d+)'
_ORD = '(?:second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\\d+(?:st|nd|rd|th)?)'
_RE_原均 = re.compile(f'(?i)\\b(?:has|had|have|gets?|got|earns?|earned)\\s+an\\s+average(?:\\s+(?P<attr>[a-z]+))?\\s+of\\s+(?P<a1>{_NUM})(?:\\s+(?P<unit>[a-z]+))?\\s+(?:on|across|in|over|for)\\s+(?P<n1>{_NWORD})\\s+[a-z]+\\b')
_RE_增項後均 = re.compile(f'(?i)\\bafter\\s+(?:taking|adding|completing|including)\\s+(?:a|an|the)\\s+(?P<n2>{_ORD})\\s+[a-z]+,?\\s*the\\s+average(?:\\s+[a-z]+)?\\s+(?:becomes|is|rises\\s+to|drops\\s+to|increases\\s+to|decreases\\s+to)\\s+(?P<a2>{_NUM})\\b')
_RE_組均 = re.compile(f'(?i)\\b(?:a|the|one|another|first|second|third)\\s+(?:class|group|team|batch|section|set)\\s+of\\s+(?P<n>{_NUM})\\s+[a-z]+\\s+(?:has|had|have)\\s+an\\s+average(?:\\s+(?P<attr>[a-z]+))?\\s+of\\s+(?P<a>{_NUM})(?:\\s+(?P<unit>[a-z]+))?\\b')
_RE_問總人數 = re.compile(f'(?i)\\bof\\s+all\\s+(?P<nt>{_NUM})\\s+[a-z]+\\b')

def _轉數(raw: str) -> F:
    s = (raw or '').strip().lower()
    if s in _數表:
        return F(_數表[s])
    return F(re.sub('(?:st|nd|rd|th)$', '', s))

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    sim = 教材.模擬('平均數')
    if sim is None:
        return '不歸'
    s = 句.strip()
    事實們: list[dict] = []
    m_add = _RE_增項後均.search(s)
    if m_add:
        事實們.append({'事實': '增項後均', '新數': _轉數(m_add.group('n2')), '新均': F(m_add.group('a2'))})
    else:
        m_g = _RE_組均.search(s)
        if m_g:
            u = (m_g.group('unit') or m_g.group('attr') or 'point').lower().rstrip('s') or 'point'
            事實們.append({'事實': '組均', '數': F(m_g.group('n')), '均': F(m_g.group('a')), '單位': u})
        else:
            m_o = _RE_原均.search(s)
            if m_o:
                u = (m_o.group('unit') or m_o.group('attr') or 'point').lower().rstrip('s') or 'point'
                事實們.append({'事實': '組均', '數': _轉數(m_o.group('n1')), '均': F(m_o.group('a1')), '單位': u})
    if not 事實們:
        return '不歸'
    句們 = getattr(讀者, '句們', None) or []
    q_last = 句們[-1] if 句們 else ''
    mt = _RE_問總人數.search(q_last)
    if mt:
        事實們.append({'事實': '問總人數', 'nt': F(mt.group('nt'))})
    結構 = {'事實們': 事實們, '問型': _表['問型']}
    res = sim(讀者, 句號, 句, 結構)
    if res is not None:
        return res
    登量 = 結構.get('_登量') or '平均量'
    登物 = 結構.get('_登物') or 'point'
    for x in M._數們(句):
        讀者.登記(句號, x, 登量, '', 登物, '平均數數', '')
    return None
