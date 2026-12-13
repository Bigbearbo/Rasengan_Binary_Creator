# -*- coding: utf-8 -*-
import re
from 分層 import 產出層 as P, 詞形 as W
from 分層.事實換手 import _解
單位欄 = {'have': 1, 'buy': 1, 'get': 1, 'change': 1, 'sell': 1, 'give': 2}
_內 = re.compile('\\b(\\w+)\\(([^()]*)\\)')
_組 = re.compile('^\\s*(\\w+?)s?\\s+of\\s+(.+?)\\s*$', re.I)

def _單(w):
    return W.詞組單數(str(w).strip().lower())
import sys as _sys
量詞事實 = '--不要A2量詞事實' not in _sys.argv
_空 = {'-', '—', '', '名值'}

def _事實換組(卡):
    ps = [_解(l) for l in 卡]
    新, 記 = (list(卡), [])
    for i, p in enumerate(ps):
        if not p or p[0] != 'have' or len(p[1]) != 4:
            continue
        主, 單, 值, 時 = (x.strip() for x in p[1])
        g = _組.match(單)
        if 主 in _空 or not g or (not re.fullmatch('\\d+(?:\\.\\d+)?', 值)):
            continue
        W = _單(g.group(2))
        常 = [q[1][2].strip() for q in ps if q and q[0] == 'have' and (len(q[1]) >= 3) and (_單(q[1][0]) == _單(g.group(1))) and (_單(q[1][1]) == W) and re.fullmatch('\\d+', q[1][2].strip())]
        n = int(常[0]) if len(set(常)) == 1 else P.組大小(g.group(1), p[2])
        if n is None:
            continue
        引 = set()
        for j, l in enumerate(卡):
            if j == i:
                continue
            for m in re.finditer(f'have\\(\\s*{re.escape(主)}\\s*,\\s*([^,()]+?)\\s*,\\s*\\?\\s*,\\s*{re.escape(時)}\\s*\\)', l):
                if _單(m.group(1)) == W:
                    引.add(m.group(1).strip())
        if len(引) != 1:
            continue
        物 = 引.pop()
        if any((q and q[0] == 'have' and (len(q[1]) >= 3) and (q[1][0].strip() == 主) and (_單(q[1][1]) == W) and (q[1][2].strip() not in ('?', '？')) for q in ps)):
            continue
        新[i] = f'have({主}, {物}, mul({n}, {值}), {時}).{p[2]}'
        記.append(f'量詞事實（暫解）：{單} {值}＝{n}×{值} {物}')
    return (新, 記)

def 改(卡):
    卡 = list(卡)
    記0 = []
    if 量詞事實:
        卡, 記0 = _事實換組(卡)
    新卡, 記1 = _改引用(卡)
    記 = 記0 + 記1
    return (新卡, 記) if 記 else (卡, [])

def _改引用(卡):
    卡 = list(卡)
    記, 新 = ([], [])
    for l in 卡:
        p = _解(l)
        if not p or p[0] not in 單位欄 or len(p[1]) <= 單位欄[p[0]] + 1:
            新.append(l)
            continue
        v, a, 尾 = p
        k = 單位欄[v]
        U = _單(a[k])
        原文 = 尾
        改了 = []

        def 換(m):
            f, args = (m.group(1), [x.strip() for x in m.group(2).split(',')])
            if f not in 單位欄 or len(args) <= 單位欄[f] or '?' not in args:
                return m.group(0)
            g = _組.match(args[單位欄[f]])
            if not g:
                return m.group(0)
            n = P.組大小(g.group(1), 原文)
            if n is None or _單(g.group(2)) != U:
                return m.group(0)
            改了.append(f'{args[單位欄[f]]}＝{n} {U}')
            return f'mul({n}, {m.group(0)})'
        值 = [_內.sub(換, x) if i > k else x for i, x in enumerate(a)]
        if 改了:
            新.append(f"{v}({', '.join(值)}).{尾}")
            記.append(f"量詞引用（暫解）：{'；'.join(改了)}")
        else:
            新.append(l)
    return (新, 記) if 記 else (卡, [])

def 載入(R, 是保留):
    out = {}
    for k, x in R.items():
        if 是保留(k):
            continue
        新, 記 = 改(x['卡'])
        if 記:
            out[k] = (新, 記)
    return out
