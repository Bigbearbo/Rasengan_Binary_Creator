# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
import 構式讀題 as K
A, Z = (K.A, K.Z)
模式 = 'keep'
PRON = re.compile('\\b(he|she|they|his|her|their|him|them|it|its|we|our|i|my|you|your)\\b', re.I)
_W = re.compile("[a-z][a-z'-]*")
NOCHECK = {'?', '-', 'start', 'now', '.', 'total', 'usd', 'trip'}
SLOTS = {'have': ([0], [1]), 'times': ([0, 1], [2]), 'differ': ([0, 1], [2]), 'price': ([], [0]), 'rate': ([0], [1]), 'change': ([0], [1]), 'transfer': ([0, 1], [2]), 'partof': ([], [2])}

def _stem(w):
    w = w.lower()
    if len(w) > 4 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 4 and w.endswith(('ches', 'shes', 'sses', 'xes')):
        return w[:-2]
    if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _sent_nums(text):
    S = set()
    try:
        for n in K._num_tokens(K.doc(text)):
            if n.get('val') is not None:
                S.add(Fraction(n['val']))
    except Exception:
        pass
    for x in Z.text_nums(text):
        v = A.frac(x)
        if v is not None:
            S.add(Fraction(v))
    out = set(S)
    for v in S:
        out |= {-v, v / 100, v * 100}
    return out

def _args(ps):
    if len(ps) < 3 or ps[1] != '(':
        return []
    depth, out, cur = (0, [], [])
    for t in ps[1:]:
        if t in '([':
            depth += 1
            if depth == 1:
                continue
        if t in ')]':
            depth -= 1
            if depth == 0:
                out.append(cur)
                break
        if t == ',' and depth == 1:
            out.append(cur)
            cur = []
            continue
        cur.append(t)
    return [c[0] if len(c) == 1 else None for c in out]

def 屬於(ps, text, names=frozenset()):
    S = _sent_nums(text)
    for i, t in enumerate(ps):
        if t in K.STRUCT or (i + 1 < len(ps) and ps[i + 1] == '('):
            continue
        v = A.frac(t)
        if v is not None and Fraction(v) not in S:
            return False
    sl = SLOTS.get(ps[0])
    if not sl:
        return True
    words = _W.findall(text.lower())
    stems = {_stem(w) for w in words} | {K.lem(w) for w in words}
    args = _args(ps)
    pron = bool(PRON.search(text))
    for j in sl[0]:
        a = args[j] if j < len(args) else None
        if a is None or a in NOCHECK or A.frac(a) is not None:
            continue
        if not {_stem(w) for w in _W.findall(a.lower())} & stems and (not pron):
            return False
    for j in sl[1]:
        a = args[j] if j < len(args) else None
        if a is None or a in NOCHECK or A.frac(a) is not None:
            continue
        if not ({_stem(w) for w in _W.findall(a.lower())} | {K.lem(w) for w in _W.findall(a.lower())}) & stems:
            return False
    return True

def 合併(got, model_ps, text, names=frozenset()):
    if 模式 == 'off' or not model_ps:
        return (got, [])
    keep = [i for i, ps in enumerate(model_ps) if not 屬於(ps, text, names)]
    if not keep:
        return (got, [])
    if 模式 == 'skip':
        return (None, keep)
    return (list(got) + [model_ps[i] for i in keep], keep)
