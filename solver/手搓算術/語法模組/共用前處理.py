# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
SPLIT_RE = re.compile('(?<=[.?!])\\s+(?=[A-Z0-9$\\"\'(])')
ABBR_RE = re.compile('\\b(Mr|Mrs|Ms|Dr|St|Jr|Sr|vs|etc)\\.$')

def 句位(q):
    n = re.sub('\\s+', ' ', q.strip())
    m, j = ([], 0)
    for ch in n:
        if ch == ' ':
            while j < len(q) and (not q[j].isspace()):
                j += 1
            m.append(j)
            while j < len(q) and q[j].isspace():
                j += 1
        else:
            while j < len(q) and q[j] != ch:
                j += 1
            m.append(j)
            j += 1
    out, pos = ([], 0)
    for s in sentences(q):
        k = n.find(s, pos)
        if k < 0:
            out.append((s, None))
            continue
        out.append((s, m[k:k + len(s)]))
        pos = k + len(s)
    return out

def 換題位(對位, 跨):
    if 對位 is None or 跨 is None:
        return None
    x, y = 跨
    if y <= x or y > len(對位):
        return None
    return [對位[x], 對位[y - 1] + 1]

def sentences(q):
    q = re.sub('\\s+', ' ', q.strip())
    out = [s.strip() for s in SPLIT_RE.split(q) if s.strip()]
    merged = []
    for s in out:
        if merged and ABBR_RE.search(merged[-1]):
            merged[-1] += ' ' + s
        else:
            merged.append(s)
    return merged
_個位 = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
基數 = {w: i for i, w in enumerate(_個位)}
基數.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90})
大數 = {'hundred': 100, 'thousand': 1000, 'million': 1000000, 'billion': 1000000000}
量詞數 = {'dozen': 12}
倍數_舊 = {'twice': 2, 'double': 2, 'doubled': 2, 'doubles': 2, 'doubling': 2, 'triple': 3, 'tripled': 3, 'triples': 3, 'tripling': 3, 'thrice': 3, 'quadruple': 4, 'quadrupled': 4, 'quadruples': 4, 'quadrupling': 4}

def _倍數表():
    import os
    if os.environ.get('概念詞_倍數', '1') == '0':
        return dict(倍數_舊)
    try:
        import 規則語言 as _R
        t = {w: v for w, v in _R.值('運算·倍', '倍').items() if ' ' not in w and isinstance(v, int)}
        return t or dict(倍數_舊)
    except Exception:
        return dict(倍數_舊)
倍數 = _倍數表()
分母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
大數_舊 = {'填表': ('hundred', 'thousand'), '收割': ('hundred', 'thousand'), '產卡': ('hundred',), '構式': ()}
量詞_舊 = {'填表': ('dozen',), '收割': ('dozen',), '產卡': ('dozen',), '構式': ()}

def 數字詞表(大=('hundred', 'thousand'), 量詞=('dozen',), 只取=None, 冠詞一=False):
    d = dict(基數)
    d.update({w: 大數[w] for w in 大})
    d.update({w: 量詞數[w] for w in 量詞})
    if 只取 is not None:
        d = {w: d[w] for w in 只取}
    if 冠詞一:
        d.update({'a': 1, 'an': 1})
    return d

def 倍數詞(詞, 字串=False):
    return {w: str(倍數[w]) if 字串 else 倍數[w] for w in 詞}

def 分數詞(詞, 字串=True):
    return {w: f'1/{分母[w]}' if 字串 else Fraction(1, 分母[w]) for w in 詞}
_R = {}
名詞ing優先 = False

def _還原():
    if 'm' not in _R:
        p = str(HERE / '語形')
        if p not in sys.path:
            sys.path.insert(0, p)
        import 還原 as R
        _R['m'] = R
    return _R['m']

def 原形_語形(word):
    recs = _還原().還原(word)
    return recs[0]['原形'].lower() if recs else word.lower()

def 原形(x):
    r = 原形_語形(x)
    if 名詞ing優先 and r != x and x.endswith('ing') and (x in _還原().表()['_名原']):
        r = x
    if r == x and len(x) > 3 and x.endswith('s') and (not x.endswith(('ss', 'us', 'is'))):
        if x.endswith(('sses', 'xes', 'ches', 'shes', 'zes')):
            r = x[:-2]
        elif x.endswith('ies'):
            r = x[:-3] + 'y'
        else:
            r = x[:-1]
    return r

def 說法正規化(q):
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import 說法正規化 as N
    return N.正規化(q)
