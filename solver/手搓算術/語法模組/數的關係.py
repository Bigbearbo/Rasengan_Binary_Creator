# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
from fractions import Fraction
from pathlib import Path
try:
    import sympy as sp
except ModuleNotFoundError as e:
    if e.name != 'sympy':
        raise
    sp = None
import 數詞 as _數詞表
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
NAME = '數的關係'

class _不讀(Exception):
    pass
_個 = {**_數詞表.一到(19, 含零=True)}
_十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_分母 = {'half': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_修飾 = {'positive': 'pos', 'negative': 'neg', 'even': 'even', 'odd': 'odd', 'whole': 'whole', 'natural': 'nat', 'consecutive': 'seq', 'successive': 'seq', 'certain': '', 'unknown': '', 'real': '', 'different': '', 'distinct': '', 'same': None}
_頭 = {'number', 'integer', 'numeral'}
_小 = {'small', 'least', 'low', 'first'}
_大 = {'large', 'great', 'big', 'high', 'last'}
_序數 = {'first': 0, 'second': 1, 'third': 2, 'fourth': 3}
_聚 = {'sum': 'sum', 'total': 'sum', 'difference': 'diff', 'product': 'prod', 'quotient': 'quot'}
_運算動詞 = {'multiply', 'divide', 'increase', 'decrease', 'reduce', 'add', 'subtract', 'square', 'double', 'triple', 'halve', 'raise', 'cube'}
_問動詞 = {'find', 'determine', 'calculate', 'compute', 'identify', 'state', 'solve', 'work', 'give', 'list', 'name'}
_充當 = {'value', 'result', 'number', 'fraction', 'total', 'answer', 'quantity'}
_功能 = {'DT', 'IN', 'PRP', 'PRP$', 'CC', 'WDT', 'TO', 'WP', 'WP$', 'WRB', 'EX', 'MD', 'POS', 'PDT', 'RP'}
_關係表 = [('EQ', 'give the same result as'), ('EQ', 'give the same value as'), ('EQ', 'give the same answer as'), ('EQ', 'yield the same result as'), ('EQ', 'produce the same result as'), ('EQ', 'be the same as'), ('EQ', 'result in the same value as'), ('EQ', 'be equal to'), ('EQ', 'equal'), ('SUCH', 'be such that'), ('SUM', 'add up to'), ('SUM', 'sum to'), ('SUM', 'sum up to'), ('SUM', 'total'), ('DIFF', 'differ by'), ('EXC', 'exceed'), ('HAVE', 'have'), ('EQ', 'to obtain|get|give|produce|make|yield'), ('EQ', 'result in'), ('EQ', 'give|obtain|produce|yield|become|be')]
_關係表 = [(k, [set(x.split('|')) for x in p.split()]) for k, p in _關係表]
_已知詞 = set(_個) | set(_十) | set(_分母) | set(_修飾) | _頭 | _小 | _大 | set(_序數) | set(_聚) | _運算動詞 | _問動詞 | _充當 | {w for _, p in _關係表 for s in p for w in s} | {'numerator', 'denominator', 'digit', 'ten', 'tens', 'one', 'ones', 'unit', 'units', 'multiple', 'square', 'cube', 'power', 'reciprocal', 'twice', 'thrice', 'quadruple', 'plus', 'minus', 'time', 'times', 'more', 'less', 'few', 'middle', 'other', 'original', 'new', 'same', 'combine', 'combined', 'both', 'all', 'each', 'below', 'above', 'then', 'also', 'up', 'by', 'consider', 'let', 'suppose', 'take', 'such', 'what', 'which', 'number', 'value', 'sum', 'hundred', 'when', 'if', 'much', 'how', 'squared', 'cubed', 'it', 'they', 'them', 'this', 'that', 'these', 'those', 'whose', 'together', 'lastly', 'finally', 'initially', 'equal', 'given', 'know', 'known', 'two-digit', 'integer', 'pair', 'set', 'obtain', 'new', 'smallest', 'largest', 'out', 'first', 'second'}

class _T:
    __slots__ = ('w', 'c', 'tag', 'v', 'k', '分')

    def __init__(self, w, c, tag, v=None, k='w', 分=False):
        self.w, self.c, self.tag, self.v, self.k, self.分 = (w, c, tag, v, k, 分)

    def __repr__(self):
        return f'{self.w}' if self.v is None else f'<{self.v}>'

def _原形們(w, lem, tag):
    c = {w, lem}
    if tag in _功能 or len(w) < 4:
        return c
    for suf, rep in (('ies', 'y'), ('ied', 'y'), ('ier', 'y'), ('iest', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ed', 'e'), ('d', ''), ('ing', ''), ('ing', 'e'), ('er', ''), ('est', ''), ('er', 'e'), ('est', 'e')):
        if w.endswith(suf) and len(w) - len(suf) >= 2:
            b = w[:-len(suf)] + rep
            c.add(b)
            if rep == '' and len(b) >= 3 and (b[-1] == b[-2]):
                c.add(b[:-1])
    return c
_nlp = None

def _剖(q):
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load('en_core_web_sm')
    return _nlp(q)

def _詞們(q):
    q = re.sub('[’‘]', "'", q)
    q = re.sub('(\\d),(\\d{3})\\b', '\\1\\2', q)
    doc = _剖(q)
    raw = [(t.text, t.lower_, t.lemma_.lower(), t.tag_) for t in doc]
    toks = []
    i = 0
    while i < len(raw):
        text, w, lem, tag = raw[i]
        v = None
        j = i + 1
        if re.fullmatch('-?\\d+(?:\\.\\d+)?', text):
            v = Fraction(text)
        elif re.fullmatch('-?\\d+/\\d+', text):
            v, j = (Fraction(text), i + 1)
            toks.append(_T(w, {w}, 'CD', v, 'num', 分=True))
            i = j
            continue
        elif w in _個 or w in _十:
            v = Fraction(_個.get(w, _十.get(w, 0)))
            if w in _十:
                k = j + 1 if j < len(raw) and raw[j][1] == '-' else j
                if k < len(raw) and raw[k][1] in _個 and (0 < _個[raw[k][1]] < 10):
                    v += _個[raw[k][1]]
                    j = k + 1
            if j < len(raw) and raw[j][1] == 'hundred':
                v *= 100
                j += 1
        if v is not None:
            k = j + 1 if j < len(raw) and raw[j][1] == '-' else j
            if k < len(raw) and (raw[k][2] in _分母 or raw[k][1] in _分母) and (v > 0):
                d = _分母.get(raw[k][2], _分母.get(raw[k][1]))
                toks.append(_T(f'{w}-{raw[k][1]}', {w}, 'CD', v / d, 'num', 分=True))
                i = k + 1
                continue
            if k < len(raw) and raw[k][1] == 'digit' and (k > j):
                toks.append(_T(f'{v}-digit', {f'{v}-digit'}, 'JJ', v, '位數'))
                i = k + 1
                continue
            toks.append(_T(w, {w}, 'CD', v, 'num'))
            i = j
            continue
        if w in ('a', 'an') and j < len(raw) and (raw[j][2] in _分母) and (j + 1 < len(raw)) and (raw[j + 1][1] == 'of'):
            toks.append(_T('a ' + raw[j][1], {raw[j][1]}, 'CD', Fraction(1, _分母[raw[j][2]]), 'num', 分=True))
            i = j + 1
            continue
        if w == 'half' and j < len(raw) and (raw[j][1] == 'of'):
            toks.append(_T(w, {w}, 'CD', Fraction(1, 2), 'num', 分=True))
            i = j
            continue
        if w == '-' and toks and (toks[-1].k == 'w') and (j < len(raw)) and (raw[j][1] == 'digit'):
            pass
        toks.append(_T(w, _原形們(w, lem, tag), tag))
        i = j
    句們, 當 = ([], [])
    for t in toks:
        if t.w in ('.', '?', '!', ';'):
            if 當:
                句們.append((當, t.w == '?'))
            當 = []
        else:
            當.append(t)
    if 當:
        句們.append((當, False))
    return 句們

def _有(t, i, *ws):
    return 0 <= i < len(t) and t[i].k == 'w' and bool(t[i].c & set(ws))

def _配(t, i, 片):
    for s in 片:
        if i >= len(t) or t[i].k != 'w' or (not (t[i].c & s or t[i].w in s)):
            return None
        i += 1
    return i

def _片(s):
    return [set(x.split('|')) for x in s.split()]

class 分數對:

    def __init__(self, n, d):
        self.n, self.d = (n, d)

    def 值(self):
        return self.n / self.d

def _純(a):
    if isinstance(a, 分數對):
        return a.值()
    if isinstance(a, list):
        raise _不讀('一串數不能當一個值')
    return a

def _攤(f, a, b, 加減=False):
    if isinstance(a, list) and isinstance(b, list):
        raise _不讀('兩串數不能直接運算')
    if isinstance(a, list):
        return [_攤(f, x, b, 加減) for x in a]
    if isinstance(b, list):
        return [_攤(f, a, y, 加減) for y in b]
    if 加減 and isinstance(a, 分數對) and (not isinstance(b, 分數對)):
        return 分數對(f(a.n, b), f(a.d, b))
    if 加減 and isinstance(b, 分數對) and (not isinstance(a, 分數對)):
        return 分數對(f(a, b.n), f(a, b.d))
    return f(_純(a), _純(b))

def _加(a, b):
    return _攤(lambda x, y: x + y, a, b, True)

def _減(a, b):
    return _攤(lambda x, y: x - y, a, b, True)

def _乘(a, b):
    return _攤(lambda x, y: x * y, a, b)

def _除(a, b):
    return _攤(lambda x, y: x / y, a, b)

def _冪(a, n):
    return _攤(lambda x, y: x ** y, a, n)

def _平(xs):
    out = []
    for x in xs:
        out.extend(_平(x) if isinstance(x, list) else [x])
    return out

def _合計(xs):
    xs = _平(xs if isinstance(xs, list) else [xs])
    if len(xs) < 2:
        raise _不讀('合計要兩個以上')
    return sum((_純(x) for x in xs), sp.Integer(0))

def _有理(v):
    return sp.Rational(v.numerator, v.denominator) if isinstance(v, Fraction) else v

class 群:

    def __init__(self, 類, 成員, 主, syms, 限, 序限=(), 說=''):
        self.類, self.成員, self.主, self.syms, self.限, self.序限, self.說 = (類, 成員, 主, syms, 限, list(序限), 說)

def _宣告型(t, i):
    j, 冠, 數 = (i, False, None)
    if _有(t, j, 'a', 'an'):
        冠, j = (True, j + 1)
    elif j < len(t) and t[j].k == 'num' and (not t[j].分) and (t[j].w != 'one') and (t[j].v == int(t[j].v)) and (t[j].v >= 2):
        數, j = (int(t[j].v), j + 1)
    修 = set()
    while j < len(t) and t[j].k == 'w' and t[j].c & set(_修飾) and (_修飾.get(next(iter(t[j].c & set(_修飾)))) is not None):
        修 |= {_修飾[x] for x in t[j].c & set(_修飾)} - {''}
        j += 1
    if j < len(t) and t[j].k == '位數':
        if not 冠 or t[j].v != 2:
            return None
        j += 1
        if _有(t, j, *_頭):
            j += 1
        return ({'類': 'digit', '修': 修}, j)
    if _有(t, j, 'fraction') and 冠 and (not 修):
        return ({'類': 'frac', '修': 修}, j + 1)
    if _有(t, j, *_頭):
        複 = t[j].tag == 'NNS'
        j += 1
        if 冠 and (not 複):
            return ({'類': 'seq' if 'seq' in 修 else 'single', '數': 1, '修': 修}, j)
        if 數 and 複:
            return ({'類': 'seq' if 'seq' in 修 else 'many', '數': 數, '修': 修}, j)
        return None
    if _有(t, j, 'multiple') and 數 and (t[j].tag == 'NNS') and _有(t, j + 1, 'of') and (j + 2 < len(t)) and (t[j + 2].k == 'num') and (t[j + 2].v == int(t[j + 2].v)) and (t[j + 2].v > 0):
        if 'seq' not in 修:
            return None
        return ({'類': 'mult', '數': 數, 'K': int(t[j + 2].v), '修': 修}, j + 3)
    return None

def _建群(規):
    類, 修 = (規['類'], 規['修'])
    基限 = set()
    if 修 & {'even', 'odd', 'whole', 'nat'}:
        基限.add('int')
    for m in ('even', 'odd', 'pos', 'neg'):
        if m in 修:
            基限.add(m)
    if 'nat' in 修:
        基限.add('pos')
    if 'whole' in 修:
        基限.add('nonneg')
    if 類 == 'single':
        x = sp.Symbol('x')
        return 群('single', [x], x, [x], {x: 基限 | ({'int'} if 規.get('整') else set())}, 說='一個數 x')
    if 類 == 'many':
        if 規['數'] != 2:
            raise _不讀('不相鄰的三個以上的數不收')
        a, b = (sp.Symbol('x1'), sp.Symbol('x2'))
        return 群('pair', [a, b], [a, b], [a, b], {a: set(基限), b: set(基限)}, [(a, b)], 說='兩數 x1 ≤ x2')
    if 類 == 'seq':
        x = sp.Symbol('x')
        步 = 2 if 修 & {'even', 'odd'} else 1
        成 = [x + k * 步 for k in range(規['數'])]
        return 群('seq', 成, 成 if len(成) > 1 else x, [x], {x: 基限 | {'int'}}, 說=f"相鄰 {規['數']} 個{('偶' if 'even' in 修 else '奇' if 'odd' in 修 else '')}整數 x, x+{步}…")
    if 類 == 'mult':
        n, K = (sp.Symbol('n'), 規['K'])
        成 = [K * (n + k) for k in range(規['數'])]
        限 = {'int'} | ({'pos'} if 'pos' in 修 else set())
        return 群('mult', 成, 成, [n], {n: 限}, 說=f"相鄰 {規['數']} 個 {K} 的倍數 {K}n, {K}(n+1)…（n 是整數）") if True else None
    if 類 == 'digit':
        t_, u = (sp.Symbol('t'), sp.Symbol('u'))
        g = 群('digit', [t_, u], 10 * t_ + u, [t_, u], {t_: {'int', ('range', 1, 9)}, u: {'int', ('range', 0, 9)}}, 說='兩位數 10t+u（t 1～9、u 0～9）')
        return g
    if 類 == 'frac':
        n, d = (sp.Symbol('n'), sp.Symbol('d'))
        return 群('frac', [n, d], 分數對(n, d), [n, d], {n: {'int'}, d: {'int', 'nonzero'}}, 說='分數 n/d')
    raise _不讀(f'對象 {類} 不收')

class _讀者:

    def __init__(self, 句們):
        self.句們 = 句們
        self.群 = None
        self.式 = []
        self.結果 = None
        self.問 = None
        self.當句 = []
        self.步 = []
        self.K和 = []

    def _先掃(self):
        for t, _ in self.句們:
            for i in range(len(t)):
                r = _宣告型(t, i)
                if r:
                    self.群 = _建群(r[0])
                    self.步.append(f"對象：{' '.join((x.w for x in t[i:r[1]]))} → {self.群.說}")
                    return
        raise _不讀('找不到對象（a number／two numbers／consecutive integers…）')

    def _群值(self):
        g = self.群
        return g.主 if g.類 in ('single', 'digit', 'frac') else list(g.成員)

    def _成員(self):
        g = self.群
        if g.類 == 'single':
            raise _不讀('只有一個數，沒有 smaller／larger')
        return g.成員

    def _停(self, t, i, 停):
        return i >= len(t) or (t[i].k == 'w' and (t[i].c & 停 or t[i].w in 停))

    def 全式(self, t):
        if not t:
            raise _不讀('空的式子')
        v, j = self.加(t, 0, frozenset())
        if j != len(t):
            raise _不讀(f"式子沒讀完：{' '.join((x.w for x in t[j:]))}")
        return v

    def 加(self, t, i, 停):
        v, i = self.乘(t, i, 停)
        while not self._停(t, i, 停):
            if (j := _配(t, i, _片('plus|+'))) is not None:
                w, i = self.乘(t, j, 停)
                v = _加(v, w)
            elif (j := _配(t, i, _片('minus|-'))) is not None:
                w, i = self.乘(t, j, 停)
                v = _減(v, w)
            elif t[i].tag == 'VBN' and (j := _配(t, i, _片('increase by'))) is not None:
                w, i = self.乘(t, j, 停 | {'and', ','})
                v = _加(v, w)
            elif t[i].tag == 'VBN' and (j := _配(t, i, _片('decrease|reduce by'))) is not None:
                w, i = self.乘(t, j, 停 | {'and', ','})
                v = _減(v, w)
            elif _有(t, i, 'be') and self._被動頭(t, i + 1):
                v, i = self.被動(v, t, i + 1, 停)
            else:
                break
        return (v, i)

    def 乘(self, t, i, 停):
        v, i = self.單(t, i, 停)
        while not self._停(t, i, 停):
            if (j := _配(t, i, _片('time'))) is not None and t[i].w == 'times':
                w, i = self.單(t, j, 停)
                v = _乘(v, w)
            elif t[i].tag == 'VBN' and (j := _配(t, i, _片('multiply by'))) is not None:
                w, i = self.單(t, j, 停)
                v = _乘(v, w)
            elif t[i].tag == 'VBN' and (j := _配(t, i, _片('divide by'))) is not None:
                w, i = self.單(t, j, 停)
                v = _除(v, w)
            else:
                break
        return (v, i)

    def 單(self, t, i, 停):
        if i >= len(t):
            raise _不讀('式子缺東西')
        x = t[i]
        if x.k == 'num' and (not self._代名one(t, i)) and (not _宣告型(t, i)):
            if _有(t, i + 1, 'time') and t[i + 1].w == 'times':
                w, j = self.單(t, i + 2, 停)
                return (_乘(_有理(x.v), w), j)
            if x.分 and _有(t, i + 1, 'of'):
                w, j = self.單(t, i + 2, 停)
                return (_乘(_有理(x.v), w), j)
            if (j := _配(t, i + 1, _片('more|great|large|big|high than'))) is not None or (j := _配(t, i + 1, _片('above'))) is not None:
                w, j = self.乘(t, j, 停)
                return (_加(w, _有理(x.v)), j)
            if (j := _配(t, i + 1, _片('less|few|small|low than'))) is not None or (j := _配(t, i + 1, _片('below'))) is not None:
                w, j = self.乘(t, j, 停)
                return (_減(w, _有理(x.v)), j)
        if _有(t, i, 'twice', 'double', 'triple', 'thrice', 'quadruple') and t[i].tag not in ('VBG', 'VB', 'VBN'):
            k = 2 if _有(t, i, 'twice', 'double') else 4 if _有(t, i, 'quadruple') else 3
            j = i + 1 + (1 if _有(t, i + 1, 'of') else 0)
            w, j = self.單(t, j, 停)
            return (_乘(sp.Integer(k), w), j)
        if _有(t, i, 'half') and (not _有(t, i + 1, 'of')):
            w, j = self.單(t, i + 1, 停)
            return (_乘(sp.Rational(1, 2), w), j)
        v, i = self.基(t, i, 停)
        while i < len(t):
            if _有(t, i, 'square', 'squared') and t[i].tag in ('VBN', 'VBD', 'JJ'):
                v, i = (_冪(v, 2), i + 1)
            elif _有(t, i, 'cube', 'cubed') and t[i].tag in ('VBN', 'VBD', 'JJ'):
                v, i = (_冪(v, 3), i + 1)
            elif (j := _配(t, i, _片('raise to the power of'))) is not None or (j := _配(t, i, _片('to the power of'))) is not None:
                n, j = self.基(t, j, 停)
                v, i = (_冪(v, n), j)
            else:
                break
        return (v, i)

    def _代名one(self, t, i):
        x = t[i]
        if x.w != 'one':
            return False
        if i > 0 and t[i - 1].k == 'w' and t[i - 1].c & (_小 | _大 | {'middle', 'the', 'other'} | set(_序數)):
            return True
        return any((_有(self.當句, k, 'other') for k in range(len(self.當句))))

    def 基(self, t, i, 停):
        x = t[i]
        if x.k == 'num' and (not _宣告型(t, i)):
            if self._代名one(t, i):
                return self._one(t, i)
            return (_有理(x.v), i + 1)
        if _有(t, i, 'when', 'if'):
            return self.加(t, i + 1, 停)
        if x.k == 'w' and x.c & _運算動詞 and (x.tag in ('VB', 'VBG', 'NNP', 'NN', 'VBP')) and (not _有(t, i, 'square', 'cube')) or (_有(t, i, 'square', 'cube') and x.tag in ('VB', 'VBG')):
            return self.祈使(t, i, 停)
        j = i + 1 if _有(t, i, 'the', 'a', 'an') else i
        if _有(t, j, *_聚) and _有(t, j + 1, 'of', 'between'):
            種 = _聚[next(iter(t[j].c & set(_聚)))]
            項, k = self._列(t, j + 2, 停)
            return (self._聚(種, 項), k)
        if _有(t, j, 'square', 'cube', 'reciprocal') and _有(t, j + 1, 'of'):
            w, k = self.單(t, j + 2, 停)
            if _有(t, j, 'reciprocal'):
                return (_除(sp.Integer(1), w), k)
            return (_冪(w, 2 if _有(t, j, 'square') else 3), k)
        if _有(t, i, 'its', 'their'):
            return self._屬(t, i + 1, 主=self._群值() if _有(t, i, 'its') else self._成員(), 他們=_有(t, i, 'their'))
        r = _宣告型(t, i)
        if r:
            j = r[1]
            if self.群 is None:
                self.群 = _建群(r[0])
            v = self._群值()
            if j < len(t) and t[j].w == "'s":
                return self._屬(t, j + 1, 主=v, 他們=isinstance(v, list))
            return (v, j)
        return self._指(t, i, 停)

    def _one(self, t, i):
        成 = self._成員()
        if len(成) != 2:
            raise _不讀('one／the other 只用在兩個數')
        少 = any((_有(self.當句, k, 'less', 'few', 'small', 'below', 'low') for k in range(len(self.當句))))
        j = i + 1
        if _有(t, j, *_頭, 'multiple', 'value'):
            j += 1
        if _有(t, j, 'of') and _有(t, j + 1, 'they', 'them'):
            j += 2
        return (成[0] if 少 else 成[1], j)

    def _指(self, t, i, 停):
        j = i
        原 = False
        if _有(t, j, 'the', 'this', 'that', 'these', 'those', 'a', 'an'):
            j += 1
        if _有(t, j, 'original'):
            原, j = (True, j + 1)
        if j >= len(t):
            raise _不讀('指稱缺詞')
        x = t[j]
        if _有(t, j, 'result', 'answer') and t[j].tag.startswith('NN'):
            if self.結果 is None:
                raise _不讀('the result 沒有前文')
            return (self.結果, j + 1)
        if _有(t, j, 'new') and _有(t, j + 1, *_充當):
            if self.結果 is None:
                raise _不讀('the new … 沒有前文')
            return (self.結果, j + 2)
        if _有(t, j, 'other'):
            成 = self._成員()
            少 = any((_有(self.當句, k, 'less', 'few', 'small', 'below', 'low') for k in range(len(self.當句))))
            k = j + 1 + (1 if _有(t, j + 1, *_頭, 'multiple', 'value', 'one') or (j + 1 < len(t) and t[j + 1].w == 'one') else 0)
            return (成[1] if 少 else 成[0], k)
        if x.k == 'w' and x.c & (_小 | _大 | {'middle'} | set(_序數)) and (j > i or x.tag in ('JJR', 'JJS', 'JJ', 'RB')):
            項 = []
            while True:
                成 = self._成員()
                y = t[j]
                if y.c & {'middle'}:
                    if len(成) % 2 == 0:
                        raise _不讀('偶數個沒有 middle')
                    項.append(成[len(成) // 2])
                elif y.c & set(_序數) and (not (y.c & _小 and y.w == 'first')) or y.w in ('second', 'third', 'fourth'):
                    k = _序數[next(iter(y.c & set(_序數)))]
                    if k >= len(成):
                        raise _不讀('序數超過個數')
                    項.append(成[k])
                elif y.c & _小:
                    項.append(成[0])
                elif y.c & _大:
                    項.append(成[-1])
                else:
                    raise _不讀('不認得的指稱')
                j += 1
                if j < len(t) and (t[j].c & (_頭 | {'multiple', 'value', 'term'}) if t[j].k == 'w' else t[j].w == 'one'):
                    j += 1
                if j < len(t) and _有(t, j, 'of') and (r := _宣告型(t, j + 1)):
                    j = r[1]
                if _有(t, j, 'and') and j + 1 < len(t):
                    k = j + 1 + (1 if _有(t, j + 1, 'the') else 0)
                    if k < len(t) and t[k].k == 'w' and t[k].c & (_小 | _大 | {'middle'} | set(_序數)):
                        j = k
                        continue
                break
            return (項[0] if len(項) == 1 else 項, j)
        if _有(t, j, 'it') and j == i:
            v = self._群值()
            if isinstance(v, list):
                raise _不讀('it 指不到單一的數')
            return (v, j + 1)
        if _有(t, j, 'they', 'them') and j == i:
            return (self._全員(), j + 1)
        if _有(t, j, 'both', 'all', 'each'):
            k = j + 1
            if k < len(t) and t[k].k == 'num' and (t[k].v == len(self._全員列())):
                k += 1
            if _有(t, k, 'of') and _有(t, k + 1, 'they', 'them', 'the'):
                k += 2 if _有(t, k + 1, 'they', 'them') else 1
                if _有(t, k - 1, 'the'):
                    k = self._跳名(t, k)
            elif _有(t, k, 'the') or (k < len(t) and t[k].k == 'w' and t[k].c & {'numerator', 'denominator'}):
                項, k2 = self._列(t, k, 停 | {'by'})
                if self.群.類 == 'frac' and len(項) == 2:
                    return (分數對(項[0] if 項[0] is self.群.主.n or 項[0] == self.群.主.n else 項[1], 項[1] if 項[1] == self.群.主.d else 項[0]), k2)
                return (項, k2)
            else:
                k = self._跳名(t, k)
            return (self._全員(), k)
        if j > i or 原:
            k = j
            if k < len(t) and t[k].k == 'num' and (t[k].v == len(self._全員列())) and (len(self._全員列()) > 1):
                k += 1
            if _有(t, k, *_頭, 'multiple', 'value'):
                if t[k].tag == 'NNS':
                    return (self._全員(), k + 1)
                v = self._群值()
                if isinstance(v, list) or isinstance(v, 分數對):
                    raise _不讀('the number 指不到單一的數')
                return (v, k + 1)
            if _有(t, k, 'fraction'):
                if self.群.類 != 'frac':
                    raise _不讀('沒有分數')
                if self.結果 is not None and isinstance(self.結果, 分數對) and (not 原):
                    return (self.結果, k + 1)
                return (self.群.主, k + 1)
            if _有(t, k, 'numerator', 'denominator', 'digit', 'digits', 'tens', 'ten', 'one', 'ones', 'unit', 'units', 'sum', 'total', 'difference', 'product', 'square', 'combined', 'combine') or (k < len(t) and t[k].w == 'one'):
                v, k = self._屬(t, k, 主=self._群值(), 他們=isinstance(self._群值(), list))
                if _有(t, k, 'of') and (r := _宣告型(t, k + 1)):
                    k = r[1]
                return (v, k)
        raise _不讀(f"讀不懂：{' '.join((y.w for y in t[i:i + 4]))}")

    def _跳名(self, t, k):
        if k < len(t) and t[k].k == 'w' and t[k].c & (_頭 | {'multiple', 'value', 'integer', 'fraction', 'part'}):
            return k + 1
        return k

    def _全員列(self):
        g = self.群
        return [g.主.n, g.主.d] if g.類 == 'frac' else list(g.成員) if g.類 != 'single' else [g.主]

    def _全員(self):
        g = self.群
        if g.類 == 'frac':
            return g.主
        if g.類 in ('single', 'digit'):
            raise _不讀('they／both 指不到')
        return list(g.成員)

    def _屬(self, t, j, 主, 他們=False):
        g = self.群
        if _有(t, j, 'combined', 'combine') and _有(t, j + 1, 'value', 'total', 'sum'):
            return (_合計(主), j + 2)
        if _有(t, j, 'sum', 'total') and (not _有(t, j + 1, 'of')):
            if g.類 == 'digit' and (not 他們):
                return (g.成員[0] + g.成員[1], j + 1)
            return (_合計(主), j + 1)
        if _有(t, j, 'difference') and (not _有(t, j + 1, 'of', 'between')):
            成 = 主 if isinstance(主, list) else None
            if not 成 or len(成) != 2:
                raise _不讀('difference 要兩個數')
            return (成[-1] - 成[0], j + 1)
        if _有(t, j, 'product') and (not _有(t, j + 1, 'of')):
            成 = _平(主 if isinstance(主, list) else [主])
            if len(成) < 2:
                raise _不讀('product 要兩個數')
            v = sp.Integer(1)
            for x in 成:
                v = v * x
            return (v, j + 1)
        if _有(t, j, 'square', 'squared', 'cube', 'cubed'):
            n = 2 if _有(t, j, 'square', 'squared') else 3
            k = j + 1
            if _有(t, k, 'value') and t[j].tag != 'NNS':
                k += 1
            return (_冪(主, sp.Integer(n)), k)
        if _有(t, j, 'reciprocal'):
            return (_除(sp.Integer(1), 主), j + 1)
        if g.類 == 'digit':
            if _有(t, j, 'digit') and t[j].tag == 'NNS' or t[j].w == 'digits':
                return (list(g.成員), j + 1)
            if _有(t, j, 'ten', 'tens') and _有(t, j + 1, 'digit', 'place'):
                return (g.成員[0], j + 2)
            if (_有(t, j, 'one', 'ones', 'unit', 'units') or (j < len(t) and t[j].w in ('one', 'ones'))) and _有(t, j + 1, 'digit', 'place'):
                return (g.成員[1], j + 2)
        if g.類 == 'frac':
            if _有(t, j, 'numerator'):
                return (g.主.n, j + 1)
            if _有(t, j, 'denominator'):
                return (g.主.d, j + 1)
        if _有(t, j, 'value') and (not 他們):
            return (主, j + 1)
        raise _不讀(f"不認得的屬性：{' '.join((y.w for y in t[j:j + 3]))}")

    def _列(self, t, i, 停):
        停2 = 停 | {'and', ','}
        v, j = self.加(t, i, 停2)
        項 = [v]
        while j < len(t) and t[j].w in (',', 'and'):
            k = j + 1
            if t[j].w == ',' and _有(t, k, 'and'):
                k += 1
            try:
                w, k2 = self.加(t, k, 停2)
            except _不讀:
                break
            項.append(w)
            j = k2
        return (項, j)

    def _聚(self, 種, 項):
        平 = _平(項)
        if 種 == 'sum':
            return _合計(平)
        if 種 == 'prod':
            if len(平) < 2:
                raise _不讀('product 要兩個數')
            v = sp.Integer(1)
            for x in 平:
                v = v * _純(x)
            return v
        if len(平) != 2:
            raise _不讀(f'{種} 要兩個數')
        if 種 == 'diff':
            if len(項) == 1:
                return _純(平[1]) - _純(平[0])
            return _純(平[0]) - _純(平[1])
        if 種 == 'quot':
            if len(項) == 1:
                raise _不讀('quotient 一串不知道誰除誰')
            return _純(平[0]) / _純(平[1])
        raise _不讀(種)

    def _被動頭(self, t, i):
        return i < len(t) and t[i].k == 'w' and (t[i].tag in ('VBN', 'VBD')) and bool(t[i].c & _運算動詞)

    def _一步(self, 動, v, t, j, 停, 被動=False):
        停2 = 停 | {'and', ',', 'then'}
        if 動 in ('multiply', 'divide', 'increase', 'decrease', 'reduce'):
            if not _有(t, j, 'by'):
                raise _不讀(f'{動} 後面缺 by')
            n, j = self.乘(t, j + 1, 停2)
            return ({'multiply': _乘, 'divide': _除, 'increase': _加}.get(動, _減)(v, n), j)
        if 動 == 'add':
            if _有(t, j, 'to'):
                y, j = self.加(t, j + 1, 停2)
                return (_加(y, v), j)
            raise _不讀('add 後面缺 to')
        if 動 == 'subtract':
            if _有(t, j, 'from'):
                y, j = self.加(t, j + 1, 停2)
                return (_減(y, v), j)
            raise _不讀('subtract 後面缺 from')
        if 動 in ('square', 'cube'):
            return (_冪(v, sp.Integer(2 if 動 == 'square' else 3)), j)
        if 動 in ('double', 'triple'):
            return (_乘(sp.Integer(2 if 動 == 'double' else 3), v), j)
        if 動 == 'halve':
            return (_乘(sp.Rational(1, 2), v), j)
        if 動 == 'raise':
            if (k := _配(t, j, _片('to the power of'))) is None:
                raise _不讀('raise 缺 to the power of')
            n, j = self.基(t, k, 停)
            return (_冪(v, n), j)
        raise _不讀(動)

    def _動(self, x):
        s = x.c & _運算動詞
        if not s:
            return None
        for 動 in ('multiply', 'divide', 'increase', 'decrease', 'reduce', 'add', 'subtract', 'square', 'cube', 'double', 'triple', 'halve', 'raise'):
            if 動 in s:
                return 動
        return None

    def 被動(self, v, t, i, 停):
        while True:
            動 = self._動(t[i])
            v, i = self._一步(動, v, t, i + 1, 停, 被動=True)
            k = i
            while k < len(t) and t[k].w in (',', 'and', 'then'):
                k += 1
            if _有(t, k, 'be'):
                k += 1
            if k > i and self._被動頭(t, k):
                i = k
                continue
            return (v, i)

    def 祈使(self, t, i, 停):
        停2 = 停 | {'and', ',', 'then'}
        動 = self._動(t[i])
        j = i + 1
        if 動 in ('multiply', 'divide', 'increase', 'decrease', 'reduce'):
            x, j = self.加(t, j, 停 | {'by'})
            v, j = self._一步(動, x, t, j, 停)
        elif 動 == 'subtract':
            x, j = self.加(t, j, 停 | {'from'})
            v, j = self._一步(動, x, t, j, 停)
        elif 動 == 'add':
            項, j = self._列(t, j, 停 | {'to'})
            if _有(t, j, 'to'):
                v, j = self._一步('add', _合計(項) if len(_平(項)) > 1 else 項[0], t, j, 停)
            else:
                v = _合計(項)
        elif 動 in ('square', 'cube', 'double', 'triple', 'halve'):
            x, j = self.單(t, j, 停2)
            v, j = self._一步(動, x, t, j, 停)
        else:
            raise _不讀(f'祈使 {動} 不收')
        while True:
            k = j
            while k < len(t) and t[k].w in (',', 'and', 'then'):
                k += 1
            if k == j or k >= len(t) or t[k].k != 'w' or (not self._動(t[k])) or (t[k].tag not in ('VBG', 'VB', 'VBP')):
                return (v, j)
            動 = self._動(t[k])
            k += 1
            if _有(t, k, 'it', 'this', 'that') or (_有(t, k, 'the') and _有(t, k + 1, 'result')):
                k += 1 if _有(t, k, 'it', 'this', 'that') else 2
            if 動 == 'add' and (not _有(t, k, 'to')):
                n, k = self.乘(t, k, 停2)
                v, j = (_加(v, n), k)
            elif 動 == 'subtract' and (not _有(t, k, 'from')):
                n, k = self.乘(t, k, 停2)
                v, j = (_減(v, n), k)
            else:
                v, j = self._一步(動, v, t, k, 停)

    def _找關係(self, t):
        for p in range(len(t)):
            if t[p].k != 'w':
                continue
            最 = None
            for 種, 片 in _關係表:
                q = _配(t, p, 片)
                if q is None:
                    continue
                if 片[0] & {'be'} and len(片) == 1 and (self._被動頭(t, p + 1) or _有(t, p + 1, 'such')):
                    continue
                if 片[0] & {'total', 'sum'} and (not t[p].tag.startswith('VB')):
                    continue
                if 片[0] & {'have', 'give', 'obtain', 'produce', 'yield', 'become', 'exceed', 'equal', 'differ'} and (not t[p].tag.startswith('VB')):
                    continue
                if 最 is None or q > 最[2]:
                    最 = (種, p, q)
            if 最:
                return 最
        return None

    def _只宣告(self, t):
        i = 0
        if _有(t, i, 'consider', 'let', 'take', 'suppose', 'there'):
            i += 1
            if _有(t, i, 'be'):
                i += 1
        r = _宣告型(t, i)
        return bool(r) and r[1] == len(t)

    def 子句(self, t, 主=None):
        while t and t[0].w in (',', 'and', 'then', 'also'):
            t = t[1:]
        if not t:
            if 主 is not None:
                raise _不讀('子句是空的')
            return
        self.當句 = t
        if _有(t, 0, 'in') and (r := _宣告型(t, 1)) and (r[1] < len(t)) and (t[r[1]].w == ','):
            t = t[r[1] + 1:]
        if 主 is None and self._只宣告(t):
            return
        if 主 is None and (r := _宣告型(t, 0)) and (r[1] < len(t)) and _有(t, r[1], 'whose', 'that', 'which'):
            k = r[1]
            if _有(t, k, 'whose'):
                return self.子句([_T('their', {'their'}, 'PRP$')] + t[k + 1:])
            return self.子句(t[k + 1:], 主=self._群值())
        r = self._找關係(t)
        if r is None:
            raise _不讀(f"這句沒有關係詞：{' '.join((x.w for x in t))}")
        種, p, q = r
        if p == 0:
            if 主 is None:
                raise _不讀('關係詞前面沒有主詞')
            左 = 主
        else:
            左 = self.全式(t[:p])
        self._右(種, 左, t[q:], t)

    def _右(self, 種, 左, R, 原):
        快 = (len(self.式), self.結果)
        try:
            self._右單(種, 左, R, 原)
            return
        except _不讀 as e:
            錯 = e
            del self.式[快[0]:]
            self.結果 = 快[1]
        for k in range(len(R)):
            if R[k].w not in (',', 'and'):
                continue
            try:
                self._右單(種, 左, R[:k], 原)
                self.子句(R[k:], 主=左)
                return
            except _不讀:
                del self.式[快[0]:]
                self.結果 = 快[1]
        raise 錯

    def _去充當(self, R):
        i = 1 if _有(R, 0, 'a', 'an', 'the') else 0
        if _有(R, i, *_充當) and (not (i < len(R) and R[i].tag == 'NNS')):
            for 尾 in ('that be', 'which be', 'equal to', 'of', 'that equal', 'which equal'):
                if (k := _配(R, i + 1, _片(尾))) is not None and k < len(R):
                    return R[k:]
        return R

    def _右單(self, 種, 左, R, 原):
        if not R:
            raise _不讀('關係詞後面是空的')
        if 種 == 'EQ':
            右 = self.全式(self._去充當(R))
            self._等(左, 右, 原)
        elif 種 == 'SUM':
            self._等(_合計(左), self.全式(R), 原)
        elif 種 == 'DIFF':
            if not isinstance(左, list) or len(左) != 2:
                raise _不讀('differ by 要兩個數')
            self._等(左[1] - 左[0], self.全式(R), 原)
        elif 種 == 'EXC':
            x, j = self.加(R, 0, frozenset({'by'}))
            if not _有(R, j, 'by'):
                raise _不讀('exceed 缺 by')
            self._等(_減(左, x), self.全式(R[j + 1:]), 原)
        elif 種 == 'SUCH':
            self.子句(R)
        elif 種 == 'HAVE':
            for k in range(len(R)):
                if _有(R, k, 'that', 'which') and k > 0:
                    主 = self.全式(R[:k])
                    self.子句(R[k + 1:], 主=主)
                    return
            i = 0
            while i < len(R):
                while i < len(R) and R[i].w in (',', 'and'):
                    i += 1
                if i >= len(R):
                    break
                j = i + (1 if _有(R, i, 'a', 'an') else 0)
                if not (_有(R, j, *_聚) and _有(R, j + 1, 'of')):
                    raise _不讀('have 後面讀不懂')
                種2 = _聚[next(iter(R[j].c & set(_聚)))]
                v, k = self.加(R, j + 2, frozenset({'and', ','}))
                if 種2 == 'sum':
                    self._等(_合計(左), v, 原)
                elif 種2 == 'diff':
                    if not isinstance(左, list) or len(左) != 2:
                        raise _不讀('difference 要兩個數')
                    self._等(左[1] - 左[0], v, 原)
                elif 種2 == 'prod':
                    self._等(self._聚('prod', [左]), v, 原)
                else:
                    raise _不讀('have a quotient 不收')
                i = k
        else:
            raise _不讀(種)

    def _等(self, a, b, 原):
        a, b = (_純(a), _純(b))
        self.式.append((sp.sympify(a), sp.sympify(b), ' '.join((x.w for x in 原))))

    def _問(self, t):
        i = 0
        if _有(t, 0, 'what', 'which'):
            i = 1
            if _有(t, i, 'be'):
                i += 1
        elif t and t[0].k == 'w' and t[0].c & _問動詞:
            i = 1
            if _有(t, i, 'out', 'for'):
                i += 1
        else:
            raise _不讀('不是問句')
        if (k := _配(t, i, _片('the value of'))) is not None:
            i = k
        R = t[i:]
        if not R:
            self.問 = self._群值()
            return
        if (r := _宣告型(R, 0)) and r[1] < len(R) and _有(R, r[1], 'whose', 'that', 'which'):
            self.子句(R)
            self.問 = self._全員() if self.群.類 not in ('single', 'digit') else self._群值()
            return
        if (r := _宣告型(R, 0)) and r[1] == len(R):
            self.問 = self._群值()
            return
        self.當句 = R
        self.問 = self.全式(R)

    def 讀(self):
        self._先掃()
        for t, 問號 in self.句們:
            if not t:
                continue
            if _有(t, 0, 'if', 'when'):
                k = next((k for k in range(len(t)) if t[k].w == ','), None)
                if k is None:
                    raise _不讀('條件子句沒有逗號')
                self._條件(t[1:k])
                t = t[k + 1:]
            if 問號 or _有(t, 0, 'what', 'which') or (t and t[0].k == 'w' and t[0].c & _問動詞 and (t[0].tag in ('VB', 'NNP', 'VBP'))):
                self._問(t)
            else:
                self.子句(t)
        if not self.式:
            raise _不讀('沒有讀到任何方程')
        if self.問 is None:
            self.問 = self._全員() if self.群.類 not in ('single', 'digit') else self._群值()

    def _條件(self, c):
        self.當句 = c
        try:
            v, j = self.加(c, 0, frozenset())
            if j == len(c) and any((self._被動頭(c, k) for k in range(len(c)))):
                self.結果 = v
                return
        except _不讀:
            pass
        self.子句(c)

def _卡式(e):
    e = sp.expand(e)
    if e.is_Symbol:
        return f'have({e.name}, number, ?, -)'
    if e.is_Number:
        r = sp.Rational(e)
        return str(r) if r >= 0 else f'neg({-r})'
    if e.is_Add:
        a = list(e.args)
        s = _卡式(a[0])
        for x in a[1:]:
            s = f'add({s}, {_卡式(x)})'
        return s
    if e.is_Mul:
        a = list(e.args)
        s = _卡式(a[0])
        for x in a[1:]:
            s = f'mul({s}, {_卡式(x)})'
        return s
    raise _不讀(f'卡式不收：{e}')

def _一次解(式們, syms):
    from 分層 import 方程反推 as E
    行 = [f'equation({_卡式(e)}, 0)' for e in 式們]
    r = E.展開(行)
    名 = {s.name: s for s in syms}
    解 = {}
    for k, v in r['解'].items():
        if k[2] in 名:
            解[名[k[2]]] = sp.Rational(str(Fraction(v)))
    return (解, 行)

def _合(g, sol, 分母們):
    for s, 限 in g.限.items():
        v = sol.get(s)
        if v is None:
            return f'{s} 沒解出來'
        if not v.is_real:
            return f'{s}={v} 不是實數'
        if 'int' in 限 and (not v.is_integer):
            return f'{s}={v} 不是整數'
        if 'pos' in 限 and (not v > 0):
            return f'{s}={v} 不是正數'
        if 'nonneg' in 限 and v < 0:
            return f'{s}={v} 是負數'
        if 'neg' in 限 and (not v < 0):
            return f'{s}={v} 不是負數'
        if 'even' in 限 and v.is_integer and (v % 2 != 0):
            return f'{s}={v} 不是偶數'
        if 'odd' in 限 and v.is_integer and (v % 2 != 1):
            return f'{s}={v} 不是奇數'
        if 'nonzero' in 限 and v == 0:
            return f'{s}=0 不能當分母'
        for x in 限:
            if isinstance(x, tuple) and x[0] == 'range' and (not x[1] <= v <= x[2]):
                return f'{s}={v} 不是一位數字（{x[1]}～{x[2]}）'
    if g.類 in ('mult', 'seq'):
        if 'pos' in g.限[g.syms[0]] and (not all((sp.sympify(m).subs(sol) > 0 for m in g.成員))):
            return '不是正數'
    for a, b in g.序限:
        if not a.subs(sol) <= b.subs(sol):
            return '大小順序不合'
    for d in 分母們:
        if d.subs(sol) == 0:
            return '分母是 0'
    return ''

def _值(x):
    v = sp.Rational(x)
    return Fraction(int(v.p), int(v.q))

def _字(v):
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def 解(q):
    out = {'status': 'unread', '答': [], '顯示': '', '方程': [], '拒因': '', '步驟': []}
    if sp is None:
        out.update(status='refuse', 拒因='缺套件 sympy，無法建立代數式')
        return out
    try:
        句們 = _詞們(q)
        讀者 = _讀者(句們)
        讀者.讀()
    except _不讀 as e:
        out['拒因'] = f'讀不出：{e}'
        return out
    except Exception as e:
        out['拒因'] = f'讀不出：{type(e).__name__} {str(e)[:80]}'
        return out
    g = 讀者.群
    步 = out['步驟']
    步.extend(讀者.步)
    式們, 分母們 = ([], [])
    for a, b, 原 in 讀者.式:
        out['方程'].append(f'{a} = {b}')
        步.append(f'方程：「{原}」→ {a} = {b}')
        n, d = sp.fraction(sp.together(a - b))
        n = sp.expand(n)
        if d.free_symbols:
            分母們.append(d)
        if not n.free_symbols:
            if n != 0:
                out.update(status='refuse', 拒因=f'方程矛盾：{a} = {b}')
                return out
            continue
        式們.append(n)
    syms = g.syms
    一次 = all((sp.Poly(n, *syms).total_degree() <= 1 for n in 式們))
    解們 = []
    try:
        if 一次:
            try:
                s1, 行 = _一次解(式們, syms)
                步.append(f"一次式 → 方程反推：{'；'.join(行)}")
                解們 = [s1]
            except Exception as e:
                步.append(f'方程反推不收（{str(e)[:40]}）→ sympy')
                解們 = sp.solve(式們, syms, dict=True)
        else:
            步.append('二次以上 → sympy')
            解們 = sp.solve(式們, syms, dict=True)
    except Exception as e:
        out.update(status='refuse', 拒因=f'解不出：{type(e).__name__} {str(e)[:60]}')
        return out
    全 = []
    for s in 解們:
        自由 = [x for x in syms if x not in s or sp.sympify(s[x]).free_symbols]
        if not 自由:
            全.append({k: sp.nsimplify(v) for k, v in s.items()})
            continue
        if g.類 == 'digit':
            import itertools
            for t_, u in itertools.product(range(1, 10), range(10)):
                sol = {g.syms[0]: sp.Integer(t_), g.syms[1]: sp.Integer(u)}
                if all((sp.expand(n.subs(sol)) == 0 for n in 式們)):
                    全.append(sol)
            continue
        out.update(status='refuse', 拒因=f"條件不夠，{', '.join(map(str, 自由))} 定不下來")
        return out
    好, 壞 = ([], [])
    for s in 全:
        因 = _合(g, s, 分母們)
        (壞 if 因 else 好).append((s, 因))
    if not 好:
        因們 = '；'.join((f"{', '.join((f'{k}={v}' for k, v in s.items()))}：{因}" for s, 因 in 壞)) or '方程沒有解'
        說 = ''
        if g.類 == 'mult' and len(g.成員) == 2:
            K = int(sp.sympify(g.成員[0]).coeff(g.syms[0]))
            說 = f'；兩個相鄰的 {K} 的倍數相加＝{K}(2n+1)，一定是 {K} 的奇數倍'
            for a, b, _ in 讀者.式:
                if b.is_Number and sp.Rational(b) % K == 0:
                    說 += f'，{b}＝{K}×{sp.Rational(b) / K} 是偶數倍'
        out.update(status='refuse', 拒因=f'沒有合條件的解（{因們}）{說}')
        步.append(out['拒因'])
        return out
    問 = 讀者.問
    答們 = []
    for s, _ in 好:
        if isinstance(問, 分數對):
            n, d = (_值(問.n.subs(s)), _值(問.d.subs(s)))
            a = ('frac', n, d)
        elif isinstance(問, list):
            a = ('list', tuple(sorted((_值(sp.sympify(x).subs(s)) for x in _平(問)))))
        else:
            a = ('one', _值(sp.sympify(問).subs(s)))
        if a not in 答們:
            答們.append(a)
    out['答'] = 答們

    def 顯(a):
        if a[0] == 'frac':
            return f'{a[1]}/{a[2]}'
        if a[0] == 'list':
            return '(' + ', '.join((_字(x) for x in a[1])) + ')'
        return _字(a[1])
    out['顯示'] = ' 或 '.join((顯(a) for a in 答們))
    out['status'] = 'ok'
    步.append(f"解：{'；'.join((', '.join((f'{k}={v}' for k, v in s.items())) for s, _ in 好))} → 答 {out['顯示']}")
    for s, 因 in 壞:
        步.append(f"篩掉：{', '.join((f'{k}={v}' for k, v in s.items()))}（{因}）")
    return out

def 適用(q):
    if re.search('[$%€£¥]', q):
        return False
    try:
        doc = _剖(re.sub('[’‘]', "'", q))
    except Exception:
        return False
    有數詞 = False
    for t in doc:
        if t.pos_ in ('NUM',) or t.like_num:
            continue
        if t.pos_ in ('NOUN', 'PROPN', 'VERB', 'ADJ', 'ADV', 'AUX'):
            c = _原形們(t.lower_, t.lemma_.lower(), t.tag_)
            if not c & _已知詞:
                return False
            if c & (_頭 | {'fraction', 'multiple', 'digit'}):
                有數詞 = True
    return 有數詞

def 掛(q, r):
    if r.get('欄') not in ('拒', '通報') or not 適用(q):
        return r
    x = 解(q)
    各 = r.setdefault('各路', {})
    if sp is None or x['status'] == 'unread':
        各[NAME] = {'判': '拒', '答': None, '拒因': x['拒因']}
        return r
    步 = [f'［{NAME}］{s}' for s in x['步驟']]
    if x['status'] == 'refuse':
        各[NAME] = {'判': '拒', '答': None, '拒因': x['拒因'], '步驟': 步}
        r['步驟'] = [*r.get('步驟', []), *步]
        r.update(答=None, 欄='拒', 路=None, 拒因=f"［{NAME}］{x['拒因']}")
        return r
    答們 = x['答']
    if len(答們) == 1 and 答們[0][0] in ('one', 'frac'):
        a = 答們[0]
        v = a[1] if a[0] == 'one' else Fraction(a[1], a[2])
        各[NAME] = {'判': '答', '答': v, '拒因': '', '步驟': 步}
        r.update(答=v, 欄='主', 路=NAME, 拒因='', 步驟=[*r.get('步驟', []), *步])
        if a[0] == 'frac':
            r['代碼'] = x['顯示']
        r['族'] = NAME
        return r
    各[NAME] = {'判': '文字', '答': None, '代碼': x['顯示'], '拒因': '', '步驟': 步}
    r.update(答=None, 欄='文字', 路=NAME, 拒因='', 代碼=x['顯示'], 步驟=[*r.get('步驟', []), *步])
    r['多答'] = [list(a[1]) if a[0] == 'list' else [a[1]] if a[0] == 'one' else [Fraction(a[1], a[2])] for a in 答們]
    return r
if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '解':
        q = sys.argv[2]
        print('適用：', 適用(q))
        x = 解(q)
        print(x['status'], x['顯示'] or x['拒因'])
        for s in x['步驟']:
            print(' ', s)
