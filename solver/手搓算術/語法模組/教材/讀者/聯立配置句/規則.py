# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_詞表 = _表['詞表']
_腳表 = _表['常識腳數']

def _詞正(詞們: list[str]) -> str:
    return '(?:' + '|'.join((re.escape(w).replace('\\ ', '\\s+') for w in sorted(詞們, key=len, reverse=True))) + ')'
_NUM = '\\d+(?:\\.\\d+)?'
_CNTV = _詞正(_詞表['總數動詞'])
_UNITV = _詞正(_詞表['單值動詞'])
_VALN = _詞正(_詞表['總值詞'])
_RE_頭腳總 = re.compile(f'(?i)\\b(?:there\\s+are|has|had|counts?)\\s+(?P<n>{_NUM})\\s+heads\\s+and\\s+(?P<v>{_NUM})\\s+legs\\b')
_RE_雙類總 = re.compile(f'(?i)\\b(?:{_CNTV})\\s+(?P<n>{_NUM})\\s+(?P<k1>[a-z]+)\\s+and\\s+(?P<k2>[a-z]+)\\b')
_RE_單類總 = re.compile(f'(?i)\\b(?:{_CNTV})\\s+(?P<n>{_NUM})\\s+(?P<item>coins?|bills?|notes?|stamps?|tickets?|items?)\\b')
_RE_類別宣 = re.compile('(?i)^(?:a|an|the)\\s+[a-z]+\\s+(?:has|had|owns?|keeps?|raises?)\\s+(?P<k1>[a-z]+)\\s+and\\s+(?P<k2>[a-z]+)\\.?$')
_RE_面額二選 = re.compile(f'(?i)\\beach\\s+(?:coin|bill|note|stamp)\\s+is\\s+worth\\s+either\\s+\\$?(?P<a>{_NUM})\\s+(?P<u1>cents?|dollars?)\\s+or\\s+\\$?(?P<b>{_NUM})\\s+(?P<u2>cents?|dollars?)\\b')
_RE_單類屬性 = re.compile(f'(?i)\\beach\\s+(?P<k>[a-z]+)\\s+(?:{_UNITV})\\s+\\$?(?P<v>{_NUM})\\s+(?P<u>[a-z]+)\\b')
_RE_總值A = re.compile(f'(?i)\\b(?:the\\s+)?total\\s+(?:{_VALN})\\s+(?:is|was|equals?)\\s+\\$?(?P<v>{_NUM})\\s+(?P<u>[a-z]+)\\b')
_RE_總值B = re.compile(f'(?i)\\b(?:together|altogether|in\\s+total)\\s+(?:they\\s+)?(?:have|cost|weigh|are\\s+worth)\\s+\\$?(?P<v>{_NUM})\\s+(?P<u>[a-z]+)\\b')
_RE_總值C = re.compile(f'(?i)\\b(?:they\\s+)?(?:have|cost|weigh)\\s+\\$?(?P<v>{_NUM})\\s+(?P<u>legs|wheels|dollars?|cents?|kilograms?|grams?|pounds?)\\s+(?:in\\s+total|altogether)\\b')
_RE_日耗 = re.compile(f'(?i)\\beach\\s+(?P<who>[a-z]+)\\s+(?:eats?|consumes?|uses?|drinks?|needs?)\\s+(?P<per>{_NUM})\\s+(?P<food>[a-z]+)\\s+per\\s+day\\b')
_RE_日耗問 = re.compile(f'(?i)\\bin\\s+(?P<days>{_NUM})\\s+days?\\b')
_RE_類增 = re.compile(f'(?i)\\b(?:buys?|bought|gets?|got|adds?|added|receives?|received|acquires?|acquired|brings?|brought)\\s+(?P<d>{_NUM})\\s+(?:more\\s+|additional\\s+|new\\s+)?(?P<k>[a-z]+)\\b')
_RE_類減 = re.compile(f'(?i)\\b(?:sells?|sold|loses?|lost|removes?|removed|gives?\\s+away|gave\\s+away)\\s+(?P<d>{_NUM})\\s+(?:of\\s+the\\s+)?(?P<k>[a-z]+)\\b')

def _已知類(表) -> set[str]:
    類集: set[str] = set()
    for r in 表.查('聯立', None, '類名'):
        註 = r.get('註') or ''
        if 註:
            類集.add(註.split('|', 1)[0])
    for r in 表.查('聯立', None, '單類屬性'):
        註 = r.get('註') or ''
        parts = 註.split('|')
        if len(parts) >= 3 and parts[2] != '面額':
            類集.add(parts[0])
    return 類集

def _拆子句(句: str) -> list[str]:
    parts = re.split('(?i)(?:,|;)?\\s+\\band\\b\\s+|\\s*;\\s*', 句.strip())
    parts = [p.strip(' .') for p in parts if p.strip(' .')]
    if len(parts) <= 1:
        return [句.strip(' .')]
    if _RE_頭腳總.search(句) or _RE_雙類總.search(句) or _RE_類別宣.search(句):
        return [句.strip(' .')]
    有線索 = sum((1 for p in parts if any((r.search(p) for r in (_RE_單類屬性, _RE_總值A, _RE_總值B, _RE_總值C, _RE_日耗, _RE_類增, _RE_類減)))))
    return parts if 有線索 >= 2 else [句.strip(' .')]

def _解子句(s: str, 已知類: set[str], M) -> list[dict]:
    m = _RE_頭腳總.search(s)
    if m:
        return [{'事實': '總數', '量': F(m.group('n'))}, {'事實': '總值', '量': F(m.group('v')), '單位': 'leg'}]
    m = _RE_面額二選.search(s)
    if m:
        u1, u2 = (M._幹(m.group('u1')), M._幹(m.group('u2')))
        return [{'事實': '單類屬性', '類': f"{m.group('a')}-{u1}", '值': F(m.group('a')), '單位': u1, '面額型': True}, {'事實': '單類屬性', '類': f"{m.group('b')}-{u2}", '值': F(m.group('b')), '單位': u2, '面額型': True}]
    m = _RE_日耗.search(s)
    if m:
        return [{'事實': '日耗', '類': M._幹(m.group('who')), '每量': F(m.group('per')), '物': M._幹(m.group('food'))}]
    m = _RE_單類屬性.search(s)
    if m:
        return [{'事實': '單類屬性', '類': M._幹(m.group('k')), '值': F(m.group('v')), '單位': M._幹(m.group('u')), '面額型': False}]
    m = _RE_總值A.search(s) or _RE_總值B.search(s) or _RE_總值C.search(s)
    if m:
        return [{'事實': '總值', '量': F(m.group('v')), '單位': M._幹(m.group('u'))}]
    m = _RE_雙類總.search(s)
    if m:
        return [{'事實': '雙類總數', '量': F(m.group('n')), '類們': [M._幹(m.group('k1')), M._幹(m.group('k2'))], '原類們': [m.group('k1').lower(), m.group('k2').lower()]}]
    m = _RE_單類總.search(s)
    if m:
        return [{'事實': '總數', '量': F(m.group('n'))}]
    m = _RE_類別宣.match(s)
    if m:
        return [{'事實': '類別宣告', '類們': [M._幹(m.group('k1')), M._幹(m.group('k2'))], '原類們': [m.group('k1').lower(), m.group('k2').lower()]}]
    if 已知類:
        m_add = _RE_類增.search(s)
        if m_add and M._幹(m_add.group('k')) in 已知類:
            return [{'事實': '類增減', '類': M._幹(m_add.group('k')), '方向': '增', '量': F(m_add.group('d'))}]
        m_sub = _RE_類減.search(s)
        if m_sub and M._幹(m_sub.group('k')) in 已知類:
            return [{'事實': '類增減', '類': M._幹(m_sub.group('k')), '方向': '減', '量': F(m_sub.group('d'))}]
        for k in 已知類:
            if re.search(f'(?i)\\b{re.escape(k)}s?\\b', s) and re.search('(?i)\\b(?:\\d+|half|third|quarter|double|twice|leave|leaves|left|escape|died|die|born|arrive|arrives)\\b', s):
                return [{'事實': '未辨異動', '類': k}]
    return []

def _兩類同單位(全題: str, M) -> bool:
    類單 = {(M._幹(m['k'].lower()), M._幹(m['u'].lower())) for m in _RE_單類屬性.finditer(全題)}
    return len({k for k, _ in 類單}) >= 2 and len({u for _, u in 類單}) < len(類單)

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 子表
    import 每句出事實 as M
    模擬函 = 教材.模擬('聯立配置')
    if 模擬函 is None:
        return '不歸：模擬教材 聯立配置 沒上線'
    句們 = getattr(讀者, '句們', None) or []
    全題 = ' '.join(句們)
    有配置線索 = bool(_RE_頭腳總.search(全題) or _RE_面額二選.search(全題) or (_RE_雙類總.search(全題) and (_RE_總值A.search(全題) or _RE_總值B.search(全題) or _RE_總值C.search(全題) or _RE_單類屬性.search(全題))) or _兩類同單位(全題, M))
    if not 有配置線索:
        return '不歸'
    表 = 子表.取(讀者.簿)
    已知類 = _已知類(表)
    全事實: list[dict] = []
    for sub in _拆子句(句):
        fs = _解子句(sub, 已知類, M)
        for f in fs:
            if f['事實'] in ('雙類總數', '類別宣告'):
                已知類.update(f['類們'])
            elif f['事實'] == '單類屬性' and (not f.get('面額型')):
                已知類.add(f['類'])
            全事實.append(f)
    if not 全事實:
        return '不歸'
    q_last = 句們[-1] if 句們 else ''
    m_days = _RE_日耗問.search(q_last)
    if m_days:
        全事實.append({'事實': '天數', '天': F(m_days.group('days'))})
    結構 = {'事實們': 全事實, '常識腳數': _腳表}
    因 = 模擬函(讀者, 句號, 句, 結構)
    if 因:
        return 因
    登量 = 結構.get('_登量') or '甲類數'
    登物 = 結構.get('_登物') or 'unit'
    for x in M._數們(句):
        讀者.登記(句號, x, 登量, '', 登物, '聯立配置數', '')
    return None
