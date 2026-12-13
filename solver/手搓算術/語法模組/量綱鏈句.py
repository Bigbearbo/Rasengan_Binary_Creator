# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
_事件 = {'change', 'transfer', 'buy', 'sell', 'give', 'lost', 'cost', 'progress'}

def 開():
    if os.environ.get('量綱鏈句') == '1':
        return True
    try:
        import sys as _s
        _s.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('量綱鏈句_開', 0)))
    except Exception:
        return False

def _切(body):
    mm = re.fullmatch('(\\w+)\\((.*)\\)', body.strip())
    if not mm:
        return None
    args, d, cur = ([], 0, '')
    for ch in mm[2]:
        if ch == ',' and d == 0:
            args.append(cur.strip())
            cur = ''
            continue
        d += ch == '('
        d -= ch == ')'
        cur += ch
    args.append(cur.strip())
    return (mm[1], args)

def _事實(lines):
    out = []
    for ln in lines:
        m = re.match('\\s*(?:\\d+\\.\\s*)?(.*?)\\.?\\s*("[^"]*"\\s*#\\d+)\\s*$', ln)
        body, tail = (m[1], m[2]) if m else (ln.strip().rstrip('.'), None)
        x = _切(body)
        if x:
            out.append((x[0], x[1], tail))
    return out

def _數(x):
    return bool(re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', x or ''))

def _名(x):
    return bool(re.fullmatch('[a-z][a-z ]*', x or '')) and x != '-'

def _提到(args, X):
    return any((re.search('(?<![a-z])' + re.escape(X) + '(?![a-z])', a) for a in args))

def _比例群(事, 比例行):
    g = set()
    for p, a, _ in 事:
        if p in ('subset', 'rest') and a:
            g.add(a[0] if p == 'subset' else a[1] if len(a) > 1 else '')
    for ln in 比例行 or []:
        x = _切(ln)
        if x and x[0] == 'subset' and x[1]:
            g.add(x[1][0])
        elif x and x[0] == 'rest' and (len(x[1]) > 1):
            g.add(x[1][1])
    return {w.split()[-1] for w in g if w}

def _容器單價(事, 問, 比例行):
    if not re.search('\\b(spend|spent|spends|pay|pays|paid|cost|costs)\\b', 問, flags=re.I):
        return []
    比例 = _比例群(事, 比例行)
    有價 = {a[0] for p, a, _ in 事 if p == 'price' and a}
    加 = []
    for p, a, _ in 事:
        if p != 'buy' or len(a) < 4 or (not _名(a[0])) or (not _名(a[1])) or (a[3] not in ('?', '？')):
            continue
        C = a[1]
        if C in 有價:
            continue
        rs = [r for q, r, _ in 事 if q == 'rate' and len(r) >= 4 and (r[0] == '-') and (r[3] == C) and _數(r[2]) and _名(r[1])]
        cand = []
        for r in rs:
            X = r[1]
            ps = [(pa, t) for q, pa, t in 事 if q == 'price' and len(pa) >= 2 and (pa[0] == X) and _數(pa[1]) and (len(pa) < 3 or pa[2] in (X, '-'))]
            if len(ps) == 1 and X.split()[-1] not in 比例 and (not any((q not in ('rate', 'price') and _提到(qa, X) for q, qa, _ in 事))):
                cand.append((X, ps[0][1]))
        if len(rs) != 1 or len(cand) != 1 or cand[0][1] is None:
            continue
        X, tail = cand[0]
        加.append(f'price({C}, mul(rate(-, {X}, ?, {C}), price({X}, ?, {X})), {C}). {tail}')
        有價.add(C)
    return 加

def _換算所求(事, ask):
    x = _切(ask or '')
    if not x or x[0] != 'have' or len(x[1]) < 3 or (x[1][2] not in ('?', '？')):
        return None
    P, X = (x[1][0], x[1][1])
    t = x[1][3] if len(x[1]) > 3 else 'now'
    if not _名(P) or not _名(X):
        return None
    if any((p != 'rate' and _提到(a, X) for p, a, _ in 事)):
        return None
    rs = [a for p, a, _ in 事 if p == 'rate' and len(a) >= 4 and (a[0] == '-') and (a[1] == X) and _數(a[2]) and _名(a[3])]
    if len(rs) != 1:
        return None
    C = rs[0][3]
    if any((p in _事件 and C in a for p, a, _ in 事)):
        return None
    定 = False
    for p, a, _ in 事:
        if p == 'have' and len(a) >= 3 and (a[0] == P) and (a[1] == C):
            定 = True
        elif p in ('times', 'differ') and len(a) == 4 and (a[2] == C) and (P in (a[0], a[1])):
            other = a[1] if a[0] == P else a[0]
            定 = 定 or any((q == 'have' and len(b) >= 3 and (b[0] == other) and (b[1] == C) and _數(b[2]) for q, b, _ in 事))
    if not 定:
        return None
    return f'mul(have({P}, {C}, ?, {t}), rate(-, {X}, ?, {C}))'
_每容器 = re.compile('"there (?:are|is|were|was) (\\d+) ([a-z][a-z ]*?) (?:in|on|inside) (?:each|every) ([a-z]+)\\.?"', re.I)

def _單(w):
    try:
        import 逐句多路 as M
        return M._sing(w)
    except Exception:
        return w[:-1] if w.endswith('s') else w

def _每容器句(行們):
    out, n = ([], 0)
    for ln in 行們:
        m = re.match('\\s*(?:\\d+\\.\\s*)?have\\(-, ([a-z][a-z ]*?), (\\d+), -\\)\\.?\\s*("[^"]*"\\s*#\\d+)\\s*$', ln)
        mm = _每容器.match(m[3]) if m else None
        if mm and mm[1] == m[2] and (_單(mm[2].lower().split()[-1]) == m[1].split()[-1]):
            out.append(f'rate(-, {m[1]}, {m[2]}, {_單(mm[3].lower())}). {m[3]}')
            n += 1
        else:
            out.append(ln)
    return (out, n)

def 補救(行們, ask, 問, 比例行=()):
    行們, 換 = _每容器句(行們)
    事 = _事實(行們)
    加 = _容器單價(事, 問, 比例行)
    新 = _換算所求(事, ask)
    if not 加 and 新 is None:
        return None
    return (行們 + 加, 新 if 新 is not None else ask)
