# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
import 規則語言 as _R
_我 = 'A1線第七十三任'
_讀中 = []
_序 = {'first': 1, '1st': 1, 'second': 2, '2nd': 2, 'third': 3, '3rd': 3, 'fourth': 4, '4th': 4, 'fifth': 5, '5th': 5}
_錨名 = '(?:transfer|exchange|trade|swap|gift|transaction|handoff|hand-off)'
_轉動 = '(?:gave|gives|sold|sells|lent|lends|handed|hands|passed|passes|paid|pays|traded|trades|returned|returns)'
_數 = '\\d+(?:\\.\\d+)?'
_名 = '(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey)'
_狀RX = re.compile(f'(?P<s>[A-Z][a-z]+) (?:had|has|owned|owns) (?P<n>{_數}) (?P<x>[a-z]+)\\.')
_後副 = '' if os.environ.get('A1七七then') == '0' else '(?: ' + _R.編譯('時序·全', 位置='時序.A1時點錨.後副') + ')?'
_首副 = _R.編譯('時序·全', 位置='時序.A1時點錨.句首', 不分大小寫=True)
_事RX = re.compile(f'(?:{_首副},? )?(?P<s>{_名}){_後副} (?P<v>{_轉動}) (?P<o>[A-Z][a-z]+|him|her|them) (?P<n>{_數}) (?P<x>[a-z]+)(?: back)?\\.')
_禁 = '(?i)\\b(?:each|every|per|half|twice|double|triple|times|percent|quarter|third of|more than|less than|fewer|some|all|rest|left)\\b|%|\\$'

def 關():
    return os.environ.get('A1時點錨') == '0' or '--不要A1時點錨' in sys.argv

def _錨(問):
    m = re.fullmatch(f'How many (?P<x>[a-z]+) (?:did|does|will|would) (?P<s>[A-Z][a-z]+) have (?P<pb>after|before) (?P<a>.+?)\\?', 問.strip())
    if not m:
        return None
    a = m.group('a').strip()
    m2 = re.fullmatch(f"the (?:(?P<o>{'|'.join(_序)}|last) )?{_錨名}s?", a, re.I)
    if m2:
        o = (m2.group('o') or '').lower()
        k = 'one' if not o else 'all' if o == 'last' else _序[o]
        return (m.group('pb'), k, m.group('x'), m.group('s'))
    m3 = re.fullmatch(f'(?:{_名}) (?P<v>{_轉動}|give|sell|lend|hand|pass|pay|trade|return) (?:[A-Z][a-z]+|him|her|them) (?P<n>{_數}) (?P<x>[a-z]+)(?: back)?', a)
    if m3:
        return (m.group('pb'), ('子句', m3.group('v')[:3].lower(), m3.group('n')), m.group('x'), m.group('s'))
    return None

def 時點錨(q):
    if 關() or _讀中:
        return None
    t = re.sub('\\s+', ' ', q).strip()
    if not re.search('(?i)\\b(?:after|before)\\b', t) or re.search(_禁, t):
        return None
    句 = [s for s in _句成.切句(t) if s]
    if len(句) < 3 or not 句[-1].endswith('?'):
        return None
    錨 = _錨(句[-1])
    if not 錨:
        return None
    前後, k, 物, 主 = 錨
    狀, 事 = ([], [])
    for s in 句[:-1]:
        if _狀RX.fullmatch(s) and (not 事):
            狀.append(s)
        elif _事RX.fullmatch(s):
            事.append(s)
        else:
            return None
    if not 狀 or not 事:
        return None
    if not any((_狀RX.fullmatch(s).group('s') == 主 for s in 狀)):
        return None
    n事 = len(事)
    if k == 'one':
        if n事 != 1:
            return None
        留 = 1 if 前後 == 'after' else 0
    elif k == 'all':
        留 = n事 if 前後 == 'after' else n事 - 1
    elif isinstance(k, tuple):
        _, v, n = k
        中 = [i for i, s in enumerate(事) if _事RX.fullmatch(s).group('n') == n and _事RX.fullmatch(s).group('v')[:3].lower() == v]
        if len(中) != 1:
            return None
        留 = 中[0] + 1 if 前後 == 'after' else 中[0]
    else:
        if k > n事:
            return None
        留 = k if 前後 == 'after' else k - 1
    新 = ' '.join(狀 + 事[:留]) + f' How many {物} does {主} have now?'
    import 英文讀解 as ER
    _讀中.append(1)
    try:
        r = ER.解(新)
    finally:
        _讀中.pop()
    if not r or r.get('status') != 'ok' or r.get('推測') or (r.get('value') is None):
        return None
    r = dict(r)
    丟 = [f"【未用：時點後】數字 {_事RX.fullmatch(s).group('n')}（錨點之後的第 {i + 1} 筆事件：{s}）" for i, s in enumerate(事) if i >= 留]
    r['過程'] = [f'時點錨（{_我}）：事件 {n事} 筆、{前後} 錨 → 帳本快照留前 {留} 筆；改寫後交英文讀解：{新}'] + list(r.get('過程') or []) + 丟
    return r

def 試(q):
    try:
        r = 時點錨(q)
    except Exception:
        r = None
    return ('時點錨', r) if r is not None else None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
