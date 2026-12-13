# -*- coding: utf-8 -*-
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 詞形 as W
_空 = {'-', '', '—'}

def _走(x, 出):
    if isinstance(x, EQ.呼):
        if x.名 == 'have' and len(x) >= 3:
            出.append(x)
        for a in x:
            _走(a, 出)

def 補行(lines):
    行們 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            t = None
        行們.append((raw, t if isinstance(t, EQ.呼) else None))
    樹 = [t for _, t in 行們 if t is not None and t.名 not in ('ask', '參考算法')]
    群們 = []
    for t in 樹:
        if t.名 == 'have' and EQ._事實位(t) == 2 and (len(t) >= 3):
            G = str(t[0]).strip().lower()
            g = W.詞組單數(G)
            if g != G:
                群們.append((t, G, g, EQ._格(t[1]), EQ._格(t[3]) if len(t) > 3 else '-'))
    if len(群們) != 1:
        return None
    群, G, g, U, 標 = 群們[0]
    人數 = [t for t in 樹 if t.名 == 'have' and EQ._事實位(t) == 2 and (len(t) >= 3) and (EQ._格(t[1]) == EQ._格(g))]
    if len(人數) != 1:
        return None
    N = Z.數值(人數[0][2])
    if N is None or N.denominator != 1 or N < 2:
        return None
    P = EQ._格(人數[0][0])
    有U = []
    for t in 樹:
        _走(t, 有U)
    主們, 標們 = ([], set())
    for h in 有U:
        if EQ._格(h[1]) != U:
            continue
        o = EQ._格(h[0])
        if o in (EQ._格(G), P, '所求') or o in _空:
            if o == EQ._格(G) and h is not 群:
                return None
            continue
        if o not in 主們:
            主們.append(o)
        標們.add(EQ._格(h[3]) if len(h) > 3 else '-')
    if len(主們) != N or len(標們) != 1:
        return None
    tg = next(iter(標們))
    式 = 'add(' + ', '.join((f'have({o}, {U}, ?, {tg})' for o in 主們)) + ')'
    新 = [raw for raw, _ in 行們]
    群行 = next((raw for raw, t in 行們 if t is 群))
    k = Z.T.J._body_end(群行)
    新.insert(新.index(群行) + 1, f"have({G}, {EQ._印(群[1])}, {式}, {(EQ._印(群[3]) if len(群) > 3 else '-')})" + 群行[k:])
    return 新
