# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_分表 = _表['分數詞表']
_數表 = _表['數字詞表']
_詞表 = _表['詞表']
_主鍵 = ('集合', 'main')

def _詞正(詞們: list[str]) -> str:
    return '(?:' + '|'.join((re.escape(w).replace('\\ ', '\\s+') for w in sorted(詞們, key=len, reverse=True))) + ')'
_NUM = '\\d+(?:\\.\\d+)?'
_SETV = _詞正(_詞表['集合動詞'])
_TOTV = _詞正(_詞表['全集動詞'])
_FRAC = _詞正(list(_分表.keys()))
_NWORD = _詞正(list(_數表.keys()))
_PCT_NUM = f'(?:{_NUM}|{_NWORD})'
_RE_全集A = re.compile(f'(?i)^(?:a|an|the)\\s+[a-z]+(?:\\s+[a-z]+)?\\s+(?:{_TOTV})\\s+(?P<tot>{_NUM})\\s+(?P<item>[a-z]+)\\.?$')
_RE_全集B = re.compile(f'(?i)^(?:there\\s+(?:are|were)\\s+|of\\s+(?:the\\s+)?|in\\s+(?:a|the)\\s+[a-z]+\\s+of\\s+)(?P<tot>{_NUM})\\s+(?P<item>[a-z]+)\\b')
_RE_全集內 = re.compile(f'(?i)\\b(?:in\\s+(?:a|the)\\s+[a-z]+|altogether|in\\s+total)\\b')
_RE_交集 = re.compile(f'(?i)^(?P<ab>{_NUM})\\s+(?:(?P<item>[a-z]+)\\s+)?(?:{_SETV})\\s+both(?:\\s+[a-z]+)?\\.?$')
_RE_子集動詞 = re.compile(f'(?i)^(?P<n>{_NUM})\\s+(?:(?P<item>[a-z]+)\\s+)?(?:{_SETV})\\s+(?P<label>[a-z]+)(?:\\s+[a-z]+)?\\.?$')
_RE_子集是 = re.compile(f'(?i)^(?P<n>{_NUM})\\s+(?:of\\s+them\\s+|(?P<item>[a-z]+)\\s+)?(?:are|were|is)\\s+(?P<label>[a-z]+)(?:\\s+[a-z]+)?\\.?$')
_RE_單子集持有 = re.compile(f'(?i)^(?:it|the\\s+[a-z]+)\\s+(?:{_TOTV})\\s+(?P<n>{_NUM})\\s+(?P<label>[a-z]+)\\s+(?P<item>[a-z]+)\\.?$')
_RE_百分子集 = re.compile(f'(?i)^(?P<p>{_PCT_NUM})\\s*(?:%|percent)\\s+(?:of\\s+(?:them|the\\s+(?P<parent>[a-z]+))\\s+)?(?:are\\s+(?:occupied\\s+by\\s+)?|{_SETV}\\s+)(?P<label>[a-z]+)(?:\\s+(?P<item>[a-z]+))?\\.?$')
_RE_分數子集 = re.compile(f'(?i)^(?P<f>{_FRAC}|\\d+/\\d+)\\s+of\\s+(?:them|the\\s+(?P<parent>[a-z]+))\\s+(?:(?P<is_be>are)\\s+(?P<label>[a-z]+)|(?P<v>{_SETV})\\s+(?P<obj>[a-z]+(?:\\s+[a-z]+)?))\\.?$')
_RE_餘類 = re.compile('(?i)^the\\s+(?:remaining|rest(?:\\s+of\\s+the)?)(?:\\s+(?P<item>[a-z]+))?\\s+(?:are|is)\\s+(?P<label>[a-z]+)(?:\\s+[a-z]+)?\\.?$')
_RE_缺數守門 = re.compile(f'(?i)^(?:some|several|many|a\\s+few|a\\s+fraction)\\s+of\\s+the\\s+[a-z]+\\s+(?:are|{_SETV})\\b')
_被動排除 = set(_詞表.get('被動排除詞') or [])
_PASSV = _詞正(list(_被動排除)) if _被動排除 else '(?!)'
_RE_被動分數移出 = re.compile(f'(?i)\\b(?:{_FRAC}|\\d+/\\d+)\\s+of\\s+the\\s+(?:remaining\\s+|leftover\\s+)?[a-z]+(?:\\s+(?:in|on|from)\\s+the\\s+[a-z]+)?\\s+(?:is|are|was|were)\\s+{_PASSV}\\b')
_RE_強排容線索 = re.compile('(?i)(?:\\bboth\\b|\\bat\\s+least\\s+(?:one|1)\\b|\\bneither\\b|\\bnone\\s+of\\b)')
_RE_集合線索 = re.compile(f'(?i)(?:\\bboth\\b|\\bat\\s+least\\s+(?:one|1)\\b|\\bneither\\b|\\bnone\\s+of\\b|\\bare\\s+not\\s+[a-z]+|\\b(?:remaining|rest)\\b|\\b(?:{_FRAC})\\s+of\\s+the\\b|\\d+/\\d+\\s+of\\s+the\\b)')

def _解百分(raw: str) -> F | None:
    s = raw.strip().lower()
    if s in _數表:
        return F(_數表[s])
    try:
        return F(s)
    except Exception:
        return None

def _解分數(raw: str) -> F | None:
    s = re.sub('\\s+', ' ', raw.strip().lower())
    if s in _分表:
        return F(_分表[s])
    m = re.match('^(\\d+)/(\\d+)$', s)
    if m and int(m.group(2)) != 0:
        return F(int(m.group(1)), int(m.group(2)))
    return None

def _拆子句(句: str) -> list[str]:
    s = 句.strip()
    m_of = re.match(f'(?i)^(of\\s+(?:the\\s+)?{_NUM}\\s+[a-z]+),\\s*(.+)$', s)
    前導 = []
    if m_of:
        前導 = [m_of.group(1).strip(' .')]
        s = m_of.group(2).strip()
    parts = re.split('(?i),\\s*and\\s+|,\\s*|\\s+and\\s+|\\s*;\\s*', s)
    parts = [p.strip(' .') for p in parts if p.strip(' .')]
    if 前導:
        return 前導 + parts
    if len(parts) <= 1:
        return [s.strip(' .')]
    有線索 = sum((1 for p in parts if any((r.match(p) for r in (_RE_交集, _RE_子集動詞, _RE_子集是, _RE_百分子集, _RE_分數子集, _RE_餘類)))))
    return parts if 有線索 >= 2 else [s.strip(' .')]

def _解子句(s: str, 狀態: dict, M) -> list[dict]:
    if _RE_缺數守門.match(s):
        return [{'事實': '缺數子集'}]
    m_t = _RE_全集A.match(s)
    if m_t:
        return [{'事實': '全集', '量': F(m_t.group('tot')), '物': M._幹(m_t.group('item'))}]
    m_t2 = _RE_全集B.match(s)
    if m_t2 and (s.lower().startswith('of ') or _RE_全集內.search(s) or re.match('(?i)^there\\s+(?:are|were)\\b', s)):
        return [{'事實': '全集', '量': F(m_t2.group('tot')), '物': M._幹(m_t2.group('item'))}]
    m_ab = _RE_交集.match(s)
    if m_ab:
        return [{'事實': '交集數', '量': F(m_ab.group('ab'))}]
    m_rm = _RE_餘類.match(s)
    if m_rm:
        return [{'事實': '餘類宣告', '名': m_rm.group('label').lower()}]
    m_pc = _RE_百分子集.match(s)
    if m_pc:
        pv = _解百分(m_pc.group('p'))
        if pv is not None:
            parent = M._幹(m_pc.group('parent')) if m_pc.group('parent') else None
            lbl = m_pc.group('label').lower()
            if lbl not in _被動排除:
                return [{'事實': '子集比例', '種': 'pct', '值': pv, '名': lbl, '幹名': M._幹(lbl), '母名': parent}]
    m_fr = _RE_分數子集.match(s)
    if m_fr:
        fv = _解分數(m_fr.group('f'))
        if fv is not None:
            parent = M._幹(m_fr.group('parent')) if m_fr.group('parent') else None
            label = (m_fr.group('label') or m_fr.group('obj') or '').strip().lower()
            if m_fr.group('is_be') and label.split()[0] in _被動排除:
                return []
            label_stem = M._幹(label.split()[0]) if m_fr.group('is_be') else label.split()[-1]
            return [{'事實': '子集比例', '種': 'frac', '值': fv, '名': label_stem, '母名': parent}]
    m_sh = _RE_單子集持有.match(s)
    if m_sh and 狀態.get('有全集'):
        return [{'事實': '子集數', '量': F(m_sh.group('n')), '名': m_sh.group('label').lower(), '物': M._幹(m_sh.group('item'))}]
    m_sv = _RE_子集動詞.match(s) or _RE_子集是.match(s)
    if m_sv and (狀態.get('有全集') or 狀態.get('有交集')):
        lbl = m_sv.group('label').lower()
        if lbl != 'both' and lbl not in _被動排除:
            return [{'事實': '子集數', '量': F(m_sv.group('n')), '名': lbl, '幹名': M._幹(lbl), '物': M._幹(m_sv.group('item')) if m_sv.group('item') else ''}]
    return []

def 讀(讀者, 句號: int, 句: str):
    import 子表
    import 教材
    import 每句出事實 as M
    模擬函 = 教材.模擬('集合排容')
    if 模擬函 is None:
        return '不歸：模擬教材 集合排容 沒上線'
    句們 = getattr(讀者, '句們', None) or []
    全題 = ' '.join(句們)
    if not _RE_集合線索.search(全題):
        return '不歸'
    if _RE_被動分數移出.search(全題) and (not _RE_強排容線索.search(全題)):
        return '不歸'
    表 = 子表.取(讀者.簿)
    狀態 = {'有全集': bool(表.末('排容', _主鍵, '總量')), '有交集': bool(表.末('排容', _主鍵, '交集'))}
    全事實: list[dict] = []
    for sub in _拆子句(句):
        fs = _解子句(sub, 狀態, M)
        for f in fs:
            if f['事實'] == '全集':
                狀態['有全集'] = True
            elif f['事實'] == '交集數':
                狀態['有交集'] = True
            全事實.append(f)
    if not 全事實:
        return '不歸'
    結構 = {'事實們': 全事實, '問型': _表['問型']}
    因 = 模擬函(讀者, 句號, 句, 結構)
    if 因:
        return 因
    登量 = 結構.get('_登量') or '集合量'
    登物 = 結構.get('_登物') or 'unit'
    for x in M._數們(句):
        讀者.登記(句號, x, 登量, '', 登物, '排容集合數', '')
    return None
