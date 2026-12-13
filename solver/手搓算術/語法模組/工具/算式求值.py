# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
import math
import re
from fractions import Fraction
_詞數 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_詞數.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'dozen': 12, 'twice': 2, 'double': 2, 'triple': 3, 'half': Fraction(1, 2)})
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'fourth': 4, 'fourths': 4, 'quarter': 4, 'quarters': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
_分子詞 = '|'.join(list(_詞數)[:21] + ['a', 'an'])
_分詞 = re.compile(f"\\b({_分子詞})[\\s-]({'|'.join(_分母)})\\b", re.I)
_數 = re.compile('(?<![\\w.])\\$?(\\d[\\d,]*(?:\\.\\d+)?)(?:\\s*(%|percent))?|(?<![\\w])(\\d+)/(\\d+)(?![\\w])')

def 抽數(q):
    找 = []
    遮 = list(q)
    for m in _分詞.finditer(q):
        子 = m.group(1).lower()
        n = 1 if 子 in ('a', 'an') else _詞數[子]
        找.append((m.start(), Fraction(n, _分母[m.group(2).lower()]), f'{n}/{_分母[m.group(2).lower()]}'))
        遮[m.start():m.end()] = ' ' * (m.end() - m.start())
    s = ''.join(遮)
    for m in _數.finditer(s):
        if m.group(3):
            找.append((m.start(), Fraction(int(m.group(3)), int(m.group(4))), f'{m.group(3)}/{m.group(4)}'))
            continue
        v = Fraction(m.group(1).replace(',', '').rstrip('.') or '0')
        if m.group(2):
            找.append((m.start(), v / 100, f'{m.group(1)}%'))
        else:
            找.append((m.start(), v, m.group(1).replace(',', '')))
    for m in re.finditer('[A-Za-z]+', s):
        w = m.group(0).lower()
        if w in _詞數 and w not in ('zero',) and (not (w == 'one' and re.match('\\s+(of|another|day|more)\\b', s[m.end():]))):
            v = Fraction(_詞數[w])
            找.append((m.start(), v, str(v)))
    找.sort(key=lambda x: x[0])
    return [(v, t) for _, v, t in 找]

def 值(字):
    s = str(字).replace(',', '').strip()
    try:
        if s.endswith('%'):
            return Fraction(s[:-1]) / 100
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def 求值(n):
    h, a = n
    if h == 'atom':
        return 值(a)
    vs = [求值(x) for x in a]
    if any((v is None for v in vs)) or not vs:
        return None
    if h == 'add':
        return sum(vs, Fraction(0))
    if h == 'mul':
        return math.prod(vs, start=Fraction(1))
    if h == 'sub':
        return vs[0] - sum(vs[1:], Fraction(0))
    if h == 'div':
        r = vs[0]
        for v in vs[1:]:
            if v == 0:
                return None
            r /= v
        return r
    if h == 'floor':
        return Fraction(math.floor(vs[0]))
    if h == 'ceil':
        return Fraction(math.ceil(vs[0]))
    if h == 'neg':
        return -vs[0]
    return None

def _葉(t):
    return ('atom', t)

def 逆推(q, 標, 上限數=7, 每組上限=60):
    try:
        目標 = Fraction(str(標).replace(',', '').strip())
    except (ValueError, ZeroDivisionError):
        return None
    數們 = 抽數(q)[:上限數]
    r = _逆推(數們, 目標, 每組上限)
    if r is None and 1 <= len(數們) <= 5:
        候 = [x for x in (_逆推(數們 + [數們[i]], 目標, 每組上限, 要成本=True) for i in range(len(數們))) if x]
        r = min(候, key=lambda x: x[0])[1] if 候 else None
    if r is not None and 求值(r) != 目標:
        return None
    return r

def _逆推(數們, 目標, 每組上限, 要成本=False):
    n = len(數們)
    if n == 0:
        return None
    表 = {}
    for i, (v, t) in enumerate(數們):
        d = {v: (0, _葉(t))}
        if 0 < v < 1:
            d.setdefault(1 - v, (1, ('sub', [_葉('1'), _葉(t)])))
            d.setdefault(1 + v, (1, ('add', [_葉('1'), _葉(t)])))
        表[1 << i] = d
    for 大小 in range(2, n + 1):
        for 組 in itertools.combinations(range(n), 大小):
            m = sum((1 << i for i in 組))
            d = {}
            低 = m & -m
            rest = m ^ 低
            sub = rest
            while True:
                a = 低 | sub
                b = m ^ a
                if b:
                    for va, (ca, ea) in 表[a].items():
                        for vb, (cb, eb) in 表[b].items():
                            c = ca + cb + 1
                            for v, e in ((va + vb, ('add', [ea, eb])), (va * vb, ('mul', [ea, eb])), (va - vb, ('sub', [ea, eb])), (vb - va, ('sub', [eb, ea])), (va / vb if vb else None, ('div', [ea, eb])), (vb / va if va else None, ('div', [eb, ea]))):
                                if v is None or v < 0:
                                    continue
                                if v not in d or d[v][0] > c:
                                    d[v] = (c, e)
                if sub == 0:
                    break
                sub = sub - 1 & rest
            if len(d) > 每組上限:
                留 = sorted(d.items(), key=lambda kv: (kv[1][0], kv[0] != 目標))[:每組上限]
                if 目標 in d:
                    留.append((目標, d[目標]))
                d = dict(留)
            表[m] = d
    for 丟 in range(0, min(3, n)):
        候 = []
        for 組 in itertools.combinations(range(n), n - 丟):
            d = 表.get(sum((1 << i for i in 組)), {})
            if 目標 in d:
                候.append(d[目標])
            else:
                for v, (c, e) in d.items():
                    if v.denominator != 1 and (math.floor(v) == 目標 or math.ceil(v) == 目標):
                        候.append((c + 1, ('floor' if math.floor(v) == 目標 else 'ceil', [e])))
                        break
        if 候:
            最 = min(候, key=lambda x: x[0])
            return 最 if 要成本 else 最[1]
    return None

def 攤平(n):
    h, a = n
    if h in ('atom', 'list'):
        return n
    a = [攤平(x) for x in a]
    if h in ('add', 'mul'):
        平 = []
        for x in a:
            平.extend(x[1] if x[0] == h else [x])
        a = 平
    return (h, a)

def 樹字(n):
    h, a = n
    if h == 'atom':
        return a
    符 = {'add': '+', 'sub': '−', 'mul': '×', 'div': '÷'}
    if h in 符:
        return '(' + f' {符[h]} '.join((樹字(x) for x in a)) + ')'
    return f'{h}(' + ','.join((樹字(x) for x in a)) + ')'
