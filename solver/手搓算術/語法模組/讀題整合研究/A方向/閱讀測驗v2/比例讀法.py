# -*- coding: utf-8 -*-
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import 規則語言 as R
_數詞 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20}
_數 = '(\\d+|' + '|'.join(_數詞) + ')'
_快 = {}

def _值(w):
    w = w.lower()
    return int(w) if w.isdigit() else _數詞.get(w)

def _時刻區間(句):
    spans = [m.span() for m in re.finditer(R.編譯('比率·時刻'), 句, re.I)]
    if not any((w in 句.lower() for w in R.說法('比率·否決語境'))):
        spans += [m.span() for m in re.finditer(R.編譯('比率·時刻·介詞'), 句, re.I)]
    return spans

def _是單位(w):
    from nltk.corpus import wordnet as wn
    目 = {wn.synset(s) for s in R.說法('比率·率單位')}
    lem = wn.morphy(w.lower(), wn.NOUN) or w.lower()
    for s in wn.synsets(lem, pos=wn.NOUN)[:3]:
        if 目 & (set(s.closure(lambda x: x.hypernyms())) | {s}):
            return True
    return False

def 量首(片語):
    p = re.sub("[^a-z' ]", ' ', 片語.lower()).split(' of ')[0].split()
    return p[-1] if p else ''

def 切從句(Y):
    從 = set(R.說法('比率·事件從句'))
    字 = Y.split()
    for i, w in enumerate(字):
        if w in 從 and i > 0:
            return (' '.join(字[:i]), True)
    return (Y, False)

def 是率(X, Y, 有數=False):
    k = (X, Y, 有數)
    if k not in _快:
        Y1, 事件 = 切從句(Y)
        _l = lambda w: __import__('nltk').corpus.wordnet.morphy(w, 'n') or w
        事件 = 事件 and (not (有數 and _l(Y1.split()[-1]) == _l(X.split()[-1])))
        x, y = (量首(X), 量首(Y1))
        ux, uy = (_是單位(x), _是單位(y))
        lem = lambda w: __import__('nltk').corpus.wordnet.morphy(w, 'n') or w
        _快[k] = 事件 or ux != uy or (ux and uy and (lem(x) != lem(y)))
    return _快[k]

def 找比例(句):
    時 = _時刻區間(句)
    重疊 = lambda m: any((m.start() < e and s < m.end() for s, e in 時))
    for m in re.finditer('\\b(\\d+)\\s*:\\s*(\\d+)\\s*:\\s*(\\d+)\\b', 句):
        if not 重疊(m):
            return {'類': '三項', '數': [m.group(1), m.group(2), m.group(3)]}
    for m in re.finditer('\\b(\\d+)\\s*:\\s*(\\d+)\\b', 句):
        if not 重疊(m):
            return {'類': 'ab', '數': [m.group(1), m.group(2)]}
    m = re.search('\\bratio of (\\d+) to (\\d+)\\b', 句, re.I)
    if m:
        return {'類': 'ab', '數': [m.group(1), m.group(2)]}
    m = re.search('\\b' + _數 + ' ([a-z& ]+?) for every (?:' + _數 + ' )?([a-z& ]+?)(?:,|\\.|\\?| and )', 句, re.I)
    if m:
        N, X, M, Y = (m.group(1), m.group(2).lower().strip(), m.group(3), m.group(4).lower().strip())
        Y = re.sub('^(?:one|a|an) ', '', Y)
        if 是率(X, Y, bool(M) and M.lower() not in ('one', '1')):
            return {'類': '率', 'X': X, 'Y': Y}
        return {'類': '每M', 'N': _值(N), 'X': X, 'M': _值(M) if M else 1, 'Y': Y}
    if re.match('\\s*for every ', 句, re.I):
        return {'類': '每首'}
    return None
