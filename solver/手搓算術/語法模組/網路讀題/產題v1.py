# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import math
import random
import re
import time
from collections import Counter
from fractions import Fraction as Fr
import 共用 as C
from 產題 import 男, 女, 物, 商品, low, Cap, numw, fs
C.WHO = 'Claude子代理-#354產題器v1'
OUT = C.HERE / '產題v1.json'
少見男 = ['Brayden', 'Jaxon', 'Tobias', 'Kendrick', 'Dashiell', 'Thaddeus', 'Quinlan', 'Ezekiel', 'Rowan', 'Caspian', 'Leander', 'Ignatius', 'Bastian', 'Ronan', 'Cyrus']
少見女 = ['Paityn', 'Kaylee', 'Marisol', 'Zola', 'Leilani', 'Anaya', 'Briar', 'Oakley', 'Reyna', 'Saoirse', 'Ximena', 'Imani', 'Jolyn', 'Maelle', 'Tindra']
色 = ['red', 'blue', 'green', 'yellow', 'small', 'large', 'striped', 'wooden', 'silver', 'plastic']
色物 = [('hat', 'hats'), ('marble', 'marbles'), ('ball', 'balls'), ('bead', 'beads'), ('button', 'buttons'), ('sock', 'socks'), ('block', 'blocks'), ('ribbon', 'ribbons'), ('crayon', 'crayons'), ('cup', 'cups')]
男親 = ['brother', 'cousin', 'friend', 'neighbor', 'classmate', 'uncle']
女親 = ['sister', 'cousin', 'friend', 'neighbor', 'classmate', 'aunt']
倍字 = {2: 'twice', 3: 'three times', 4: 'four times', 5: 'five times'}

def P(rng, g):
    if g == 'm':
        return (rng.choice(男), 'he', 'him', 'his', 'm')
    return (rng.choice(女), 'she', 'her', 'her', 'f')

def 兩人異性(rng):
    a = P(rng, 'm')
    b = P(rng, 'f')
    return (a, b) if rng.random() < 0.5 else (b, a)

def mw(rng, m):
    return 倍字[m] if rng.random() < 0.7 else f'{m} times'

def t9_代名詞(rng):
    A, B = 兩人異性(rng)
    others = [n for n in 男 + 女 if n not in (A[0], B[0])]
    s1, pl = rng.choice(物)
    v = {A[0]: rng.randint(10, 60), B[0]: rng.randint(10, 60)}
    S, L = ([], {})
    S.append(rng.choice([f'{A[0]} has {v[A[0]]} {pl}.', f'{A[0]} had {v[A[0]]} {pl}.']))
    L[1] = [f'have({low(A[0])}, {s1}, {v[A[0]]}, start).']
    S.append(rng.choice([f'{B[0]} has {v[B[0]]} {pl}.', f'{B[0]} has {v[B[0]]} {pl} too.', f'{B[0]} had {v[B[0]]} {pl}.']))
    L[2] = [f'have({low(B[0])}, {s1}, {v[B[0]]}, start).']
    used_they = False
    for _ in range(rng.randint(2, 3)):
        n = len(S) + 1
        k = rng.random()
        X, Y = (A, B) if rng.random() < 0.5 else (B, A)
        if k < 0.35 and v[X[0]] > 4:
            d = rng.randint(2, min(15, v[X[0]] - 1))
            S.append(rng.choice([f'{Cap(X[1])} gives {d} {pl} to {Y[2]}.', f'{Cap(X[1])} gives {Y[2]} {d} {pl}.', f'Then {X[1]} gave {Y[2]} {d} of {X[3]} {pl}.']))
            L[n] = [f'transfer({low(X[0])}, {low(Y[0])}, {s1}, {d}).']
            v[X[0]] -= d
            v[Y[0]] += d
        elif k < 0.55:
            d = rng.randint(2, 12)
            S.append(rng.choice([f'{Cap(X[1])} buys {d} more {pl}.', f'Then {X[1]} finds {d} more {pl}.']))
            L[n] = [f'change({low(X[0])}, {s1}, {d}).']
            v[X[0]] += d
        elif k < 0.7 and v[X[0]] > 4:
            d = rng.randint(2, min(10, v[X[0]] - 1))
            S.append(rng.choice([f'{Cap(X[1])} loses {d} {pl}.', f'Later {X[1]} sells {d} {pl}.']))
            L[n] = [f'change({low(X[0])}, {s1}, -{d}).']
            v[X[0]] -= d
        elif k < 0.85 and (not used_they):
            d = rng.randint(2, 10)
            S.append(rng.choice([f'They each buy {d} more {pl}.', f'Then they each get {d} more {pl}.']))
            L[n] = [f'change({low(A[0])}, {s1}, {d}).', f'change({low(B[0])}, {s1}, {d}).']
            v[A[0]] += d
            v[B[0]] += d
            used_they = True
        else:
            c = rng.choice(others)
            d = rng.randint(2, 10)
            S.append(rng.choice([f'{c} gives {Y[2]} {d} more {pl}.', f'{c} gives {d} {pl} to {Y[2]}.']))
            L[n] = [f'transfer({low(c)}, {low(Y[0])}, {s1}, {d}).']
            v[Y[0]] += d
    n = len(S) + 1
    hi, lo = (A, B) if v[A[0]] > v[B[0]] else (B, A)
    if v[A[0]] == v[B[0]] or rng.random() < 0.4:
        S.append(rng.choice([f'How many {pl} do they have altogether now?', f'How many {pl} do they have in total now?']))
        L[n] = [f'ask(add(have({low(A[0])}, {s1}, ?, now), have({low(B[0])}, {s1}, ?, now))).']
        return (S, L, v[A[0]] + v[B[0]])
    S.append(rng.choice([f'How many more {pl} does {hi[0]} have than {lo[0]} now?', f'How many more {pl} does {hi[1]} have than {lo[1]} does now?']))
    L[n] = [f'ask(sub(have({low(hi[0])}, {s1}, ?, now), have({low(lo[0])}, {s1}, ?, now))).']
    return (S, L, v[hi[0]] - v[lo[0]])

def rel(rng, tgt, base, s1, pl, val, pron=None):
    k = rng.random()
    bt = f'{pron} has' if pron and rng.random() < 0.5 else base[0]
    if k < 0.4:
        m = rng.choice([2, 3, 4])
        val[tgt] = val[base[1]] * m
        return (f'has {mw(rng, m)} as many {pl} as {bt}', f'times({tgt}, {base[1]}, {s1}, {m}).')
    if k < 0.5 and val[base[1]] % 2 == 0:
        val[tgt] = val[base[1]] / 2
        return (f'has half as many {pl} as {bt}', f'times({tgt}, {base[1]}, {s1}, 1/2).')
    d = rng.randint(2, 15)
    if rng.random() < 0.6 or val[base[1]] <= d:
        val[tgt] = val[base[1]] + d
        return (f'has {d} more {pl} than {bt}', f'differ({tgt}, {base[1]}, {s1}, {d}).')
    val[tgt] = val[base[1]] - d
    return (f'has {d} fewer {pl} than {bt}', f'differ({tgt}, {base[1]}, {s1}, -{d}).')

def t10_所有格(rng):
    g = rng.choice('mf')
    a, he, him, his, _ = P(rng, g)
    s1, pl = rng.choice(物 + 色物)
    x = rng.randint(4, 30) * 2
    S, L = ([], {})
    S.append(rng.choice([f'{a} has {x} {pl}.', f'{a} collected {x} {pl}.']))
    L[1] = [f'have({low(a)}, {s1}, {x}).']
    val = {low(a): Fr(x)}
    ents = [low(a)]
    g2 = rng.choice('mf')
    r2 = rng.choice(男親 if g2 == 'm' else 女親)
    form = rng.random()
    if form < 0.4:
        b = rng.choice([n for n in (男 if g2 == 'm' else 女) if n != a])
        subj, ent, he2 = (f'{Cap(his)} {r2} {b}', low(b), 'he' if g2 == 'm' else 'she')
    elif form < 0.7:
        b = rng.choice([n for n in (男 if g2 == 'm' else 女) if n != a])
        subj, ent, he2 = (f"{a}'s {r2} {b}", low(b), 'he' if g2 == 'm' else 'she')
    else:
        subj, ent, he2 = (f'{Cap(his)} {r2}', r2, 'he' if g2 == 'm' else 'she')
        b = None
    t, l = rel(rng, ent, (a, low(a)), s1, pl, val, pron=he)
    S.append(f'{subj} {t}.')
    L[2] = [l]
    ents.append(ent)
    last_name = b if b else f'{his} {r2}'
    if b and rng.random() < 0.5:
        g3 = rng.choice('mf')
        r3 = rng.choice(男親 if g3 == 'm' else 女親)
        c = rng.choice([n for n in (男 if g3 == 'm' else 女) if n not in (a, b)])
        t3, l3 = rel(rng, low(c), (b, ent), s1, pl, val, pron=None)
        S.append(rng.choice([f"{b}'s {r3} {c} {t3}.", f"{Cap('his' if g2 == 'm' else 'her')} {r3} {c} {t3}."]))
        L[3] = [l3]
        ents.append(low(c))
        last_name = c
    n = len(S) + 1
    if rng.random() < 0.5:
        S.append(f'How many {pl} does {last_name} have?')
        L[n] = [f'ask(have({ents[-1]}, {s1}, ?)).']
        ans = val[ents[-1]]
    else:
        S.append(rng.choice([f'How many {pl} do they have in total?', f'How many {pl} do they have altogether?']))
        e = f'have({ents[0]}, {s1}, ?)'
        for x_ in ents[1:]:
            e = f'add({e}, have({x_}, {s1}, ?))'
        L[n] = [f'ask({e}).']
        ans = sum((val[x_] for x_ in ents))
    if ans != int(ans) or ans <= 0 or any((val[x_] <= 0 for x_ in ents)):
        return None
    return (S, L, ans)
分數 = [(Fr(1, 2), 'half'), (Fr(1, 3), 'a third'), (Fr(1, 4), 'a quarter'), (Fr(2, 3), '2/3'), (Fr(3, 4), '3/4'), (Fr(1, 5), '1/5'), (Fr(2, 5), '2/5'), (Fr(3, 5), '3/5'), (Fr(1, 2), '1/2'), (Fr(1, 3), '1/3'), (Fr(1, 4), '1/4'), (Fr(1, 10), '10%'), (Fr(1, 5), '20%'), (Fr(1, 4), '25%'), (Fr(2, 5), '40%'), (Fr(1, 2), '50%')]

def t11_多步比例(rng):
    (a, she, _, her, _), = [P(rng, rng.choice('mf'))]
    b = rng.choice([n for n in 男 + 女 if n != a])
    s1, pl = rng.choice(物)
    k = rng.randint(2, 3)
    fr = [rng.choice(分數) for _ in range(k)]
    base = 1
    for f, _ in fr:
        base = base * f.denominator // math.gcd(base, f.denominator)
    x = None
    for m in range(1, 400):
        v = Fr(base * m)
        ok = True
        for f, _ in fr:
            if (v * f).denominator != 1:
                ok = False
                break
            v -= v * f
        if ok and base * m >= 12:
            x = base * m * rng.randint(1, 3)
            break
    if x is None or x > 3000:
        return None
    has_pct = any(('%' in t for _, t in fr))
    S, L = ([], {})
    S.append(rng.choice([f'{a} has {x} {pl}.', f'{a} had {x} {pl}.', f'{a} bought {x} {pl}.']))
    L[1] = [f'have({low(a)}, {s1}, {x}, start).']
    v = Fr(x)
    for i, (f, txt) in enumerate(fr):
        n = len(S) + 1
        give = rng.random() < 0.4 and (not has_pct)
        if i == 0:
            of = rng.choice(['of them', f'of {her} {pl}'])
        else:
            of = rng.choice(['of the rest', f'of the remaining {pl}', 'of the remaining ones', 'of what is left', f'of the rest of {her} {pl}'])
        lead = '' if i == 0 else rng.choice(['Then ', 'After that, ', 'Next, ', ''])
        sj = she if lead else Cap(she)
        if give:
            S.append(f'{lead}{sj} gives {txt} {of} to {b}.')
            L[n] = [f'transfer({low(a)}, {low(b)}, {s1}, mul({fs(f)}, have({low(a)}, {s1}, ?, now))).']
        else:
            verb = rng.choice(['sells', 'uses', 'loses', 'gives away'])
            S.append(f'{lead}{sj} {verb} {txt} {of}.')
            L[n] = [f'change({low(a)}, {s1}, neg(share(now, ?, {fs(f)}))).']
        v -= v * f
    if rng.random() < 0.3:
        d = rng.randint(2, 15)
        n = len(S) + 1
        S.append(rng.choice([f'Then {she} buys {d} more {pl}.', f'Finally, {she} finds {d} more {pl}.']))
        L[n] = [f'change({low(a)}, {s1}, {d}).']
        v += d
    n = len(S) + 1
    S.append(rng.choice([f'How many {pl} does {a} have left?', f'How many {pl} does {she} have now?', f'How many {pl} are left?']))
    L[n] = [f'ask(have({low(a)}, {s1}, ?, now)).']
    return (S, L, v)

def cmp_phrase(rng, tgt, base, s1, pl, val, cv):
    m = rng.choice([2, 3, 4, 5])
    d = rng.randint(1, 12)
    more = rng.random() < 0.6 or val[base] * m <= d
    mword = mw(rng, m)
    if more:
        txt = rng.choice([f'has {d} more than {mword} as many {pl} as {base}', f'has {d} more {pl} than {mword} the number {base} has', f"has {d} more than {mword} {base}'s number of {pl}"])
        val[tgt] = val[base] * m + d
        return (txt, f'differ({low(tgt)}, times(?, {low(base)}, {s1}, {m}), {s1}, {d}).')
    txt = rng.choice([f'has {d} fewer than {mword} as many {pl} as {base}', f'has {d} fewer {pl} than {mword} the number {base} has', f'has {d} less than {mword} as many {pl} as {base}'])
    val[tgt] = val[base] * m - d
    return (txt, f'differ({low(tgt)}, times(?, {low(base)}, {s1}, {m}), {s1}, -{d}).')

def t12_比較鏈(rng):
    a, b, c = rng.sample(男 + 女, 3)
    s1, pl = rng.choice(物 + [('point', 'points'), ('vote', 'votes')])
    x = rng.randint(3, 25)
    S, L = ([], {})
    S.append(rng.choice([f'{c} has {x} {pl}.', f'{c} collected {x} {pl}.', f'{c} got {x} {pl}.']))
    L[1] = [f'have({low(c)}, {s1}, {x}).']
    val = {c: Fr(x)}
    t1, l1 = cmp_phrase(rng, b, c, s1, pl, val, None)
    S.append(f'{b} {t1}.')
    L[2] = [l1]
    ents = [c, b]
    if rng.random() < 0.6:
        if rng.random() < 0.5:
            t2, l2 = cmp_phrase(rng, a, b, s1, pl, val, None)
        else:
            d = rng.randint(2, 15)
            if rng.random() < 0.6 or val[b] <= d:
                val[a] = val[b] + d
                t2, l2 = (f'has {d} more {pl} than {b}', f'differ({low(a)}, {low(b)}, {s1}, {d}).')
            else:
                val[a] = val[b] - d
                t2, l2 = (f'has {d} fewer {pl} than {b}', f'differ({low(a)}, {low(b)}, {s1}, -{d}).')
        S.append(f'{a} {t2}.')
        L[3] = [l2]
        ents.append(a)
    n = len(S) + 1
    if rng.random() < 0.55:
        S.append(f'How many {pl} does {ents[-1]} have?')
        L[n] = [f'ask(have({low(ents[-1])}, {s1}, ?)).']
        ans = val[ents[-1]]
    else:
        S.append(rng.choice([f'How many {pl} do they have in total?', f'How many {pl} do they have altogether?']))
        e = f'have({low(ents[0])}, {s1}, ?)'
        for z in ents[1:]:
            e = f'add({e}, have({low(z)}, {s1}, ?))'
        L[n] = [f'ask({e}).']
        ans = sum((val[z] for z in ents))
    if any((val[z] <= 0 for z in ents)):
        return None
    return (S, L, ans)
單位 = {'second': 1, 'minute': 60, 'hour': 3600, 'day': 86400, 'week': 604800}
機器 = [('A pump', 'pump', 'pumps', 'liter', 'liters'), ('A printer', 'printer', 'prints', 'page', 'pages'), ('A faucet', 'faucet', 'drips', 'drop', 'drops'), ('A machine', 'machine', 'makes', 'bottle', 'bottles'), ('A factory', 'factory', 'produces', 'toy', 'toys'), ('A bakery', 'bakery', 'bakes', 'loaf', 'loaves'), ('A robot', 'robot', 'packs', 'box', 'boxes'), ('A conveyor belt', 'belt', 'moves', 'crate', 'crates'), ('A hose', 'hose', 'sprays', 'gallon', 'gallons'), ('A website', 'website', 'gets', 'visitor', 'visitors')]
原形動 = {'pumps': 'pump', 'prints': 'print', 'drips': 'drip', 'makes': 'make', 'produces': 'produce', 'bakes': 'bake', 'packs': 'pack', 'moves': 'move', 'sprays': 'spray', 'gets': 'get'}
配對 = [('second', 'minute'), ('second', 'hour'), ('minute', 'hour'), ('hour', 'day'), ('day', 'week'), ('minute', 'day')]

def t13_時間換算(rng):
    u1, u2 = rng.choice(配對)
    fac = 單位[u2] // 單位[u1]
    Sub, ent, verb, s1, pl = rng.choice(機器)
    vb = 原形動[verb]
    r = rng.randint(2, 12) if fac >= 1000 else rng.randint(2, 40)
    n = rng.randint(2, 6) if fac < 1000 else rng.randint(1, 3)
    per = rng.choice([f'per {u1}', f'every {u1}', f'each {u1}', f'a {u1}' if u1 != 'hour' else f'an {u1}'])
    S, L = ([], {})
    S.append(f'{Sub} {verb} {r} {pl} {per}.')
    L[1] = [f'rate({ent}, {s1}, {r}, {u1}).']
    u2s = u2 + ('s' if n != 1 else '')
    nw = str(n) if n != 1 else rng.choice(['1', 'one'])
    k = rng.random()
    if k < 0.4:
        ph = f'{nw} {u2s}'
        S.append(rng.choice([f'How many {pl} does it {vb} in {ph}?', f'How many {pl} will it {vb} in {ph}?']))
        L[2] = [f'quantity({n}, {u2}, "{ph}").', f'ask(mul(rate({ent}, {s1}, ?, {u1}), convert(quantity(?, {u2}, "{ph}"), {u2}, {u1})))']
        L[2][1] += '.'
        return (S, L, r * n * fac)
    if k < 0.75:
        S.append(rng.choice([f'It runs for {nw} {u2s}.', f'It works for {nw} {u2s} without stopping.']))
        L[2] = [f'have({ent}, {u2}, {n}).']
        S.append(rng.choice([f'How many {pl} does it {vb} in total?', f'How many {pl} does it {vb} altogether?']))
        L[3] = [f'ask(mul(rate({ent}, {s1}, ?, {u1}), convert(have({ent}, {u2}, ?), {u2}, {u1}))).']
        return (S, L, r * n * fac)
    N = r * n * fac
    S.append(rng.choice([f'How many {u2}s does it take to {vb} {N} {pl}?', f'How many {u2}s will it need to {vb} {N} {pl}?']))
    L[2] = [f'have(job, {s1}, {N}).', f'ask(convert(div(have(job, {s1}, ?), rate({ent}, {s1}, ?, {u1})), {u1}, {u2})).']
    return (S, L, n)
可吃 = {'cookie', 'candy', 'apple', 'orange', 'cupcake', 'egg'}

def t14_事件序列(rng):
    a, she, her_o, her, g = P(rng, rng.choice('mf'))
    b = rng.choice(女 if g == 'm' else 男)
    s1, pl = rng.choice(物)
    x = rng.randint(40, 150)
    S, L = ([], {})
    S.append(rng.choice([f'{a} has {x} {pl}.', f'{a} baked {x} {pl}.' if s1 in ('cookie', 'cupcake') else f'{a} bought {x} {pl}.', f'{a} started the day with {x} {pl}.']))
    L[1] = [f'have({low(a)}, {s1}, {x}, start).']
    v = x
    leads = ['Then ', 'Later, ', 'After that, ', 'Next, ', '']
    each_used = False
    for i in range(rng.randint(3, 5)):
        n = len(S) + 1
        lead = rng.choice(leads) if i else ''
        sj = (she if lead else Cap(she)) if rng.random() < 0.7 else a
        k = rng.random()
        if k < 0.2 and v > 6:
            d = rng.randint(2, min(15, v - 1))
            S.append(rng.choice([f'{lead}{sj} gives {d} {pl} to {b}.', f'{lead}{sj} gives {b} {d} {pl}.']))
            L[n] = [f'transfer({low(a)}, {low(b)}, {s1}, {d}).']
            v -= d
        elif k < 0.35 and v > 6:
            verb = rng.choice(['eats', 'sells', 'loses', 'uses'] if s1 in 可吃 else ['sells', 'loses'])
            d = rng.randint(2, min(12, v - 1))
            S.append(f'{lead}{sj} {verb} {d} {pl}.')
            L[n] = [f'change({low(a)}, {s1}, -{d}).']
            v -= d
        elif k < 0.5:
            d = rng.randint(2, 20)
            verb = rng.choice(['buys', 'finds', 'picks up', 'gets'])
            S.append(f'{lead}{sj} {verb} {d} more {pl}.')
            L[n] = [f'change({low(a)}, {s1}, {d}).']
            v += d
        elif k < 0.62:
            d = rng.randint(2, 12)
            S.append(rng.choice([f'{lead}{b} gives {her_o} {d} more {pl}.', f'{lead}{b} gives {d} {pl} to {her_o}.']))
            L[n] = [f'transfer({low(b)}, {low(a)}, {s1}, {d}).']
            v += d
        elif k < 0.8 and v > 12 and (not each_used):
            each_used = True
            per = rng.randint(2, 6)
            kk = rng.randint(2, 6)
            if per * kk >= v:
                continue
            fr_ = rng.choice(['friends', 'classmates', 'cousins', 'neighbors'])
            S.append(f'{lead}{sj} gives {per} {pl} to each of {her} {kk} {fr_}.')
            f1 = fr_[:-1]
            L[n] = [f'each({f1}, {s1}, {per}).', f'have({low(a)}, {f1}, {kk}, start).', f'change({low(a)}, {s1}, neg(mul(have({low(a)}, {f1}, ?), rate(-, {s1}, ?, {f1})))).']
            v -= per * kk
        elif v > 12:
            d1 = rng.randint(2, min(10, v // 3))
            d2 = rng.randint(2, min(10, v // 3))
            verb = rng.choice(['sells', 'uses'] if s1 not in 可吃 else ['sells', 'eats', 'uses'])
            S.append(f'{lead}{sj} {verb} {d1} in the morning and {d2} in the afternoon.')
            L[n] = [f'change({low(a)}, {s1}, -{d1}).', f'change({low(a)}, {s1}, -{d2}).']
            v -= d1 + d2
        else:
            continue
    if len(S) < 4:
        return None
    n = len(S) + 1
    S.append(rng.choice([f'How many {pl} does {a} have left?', f'How many {pl} does {she} have now?', f'How many {pl} does {a} have at the end of the day?']))
    L[n] = [f'ask(have({low(a)}, {s1}, ?, now)).']
    return (S, L, v)
目的 = ['their art class', 'a school project', 'the science fair', 'a charity drive', 'their club', 'the spring festival']
集物 = [('bottle', 'bottles'), ('can', 'cans'), ('shell', 'shells'), ('leaf', 'leaves'), ('stamp', 'stamps'), ('book', 'books'), ('toy', 'toys'), ('rock', 'rocks'), ('card', 'cards'), ('pinecone', 'pinecones')]

def r1_共同目標(rng):
    k = 3 if rng.random() < 0.25 else 2
    ps = rng.sample(男 + 女, k)
    s1, pl = rng.choice(集物)
    xs = [rng.randint(5, 40) for _ in ps]
    N = sum(xs) + rng.randint(3, 40)
    grp = ' and '.join(ps) if k == 2 else f'{ps[0]}, {ps[1]}, and {ps[2]}'
    gid = ' and '.join((low(p) for p in ps))
    S, L = ([], {})
    verb = rng.choice(['are gathering', 'are collecting', 'need to collect', 'want to gather', 'plan to collect'])
    S.append(rng.choice([f'{grp} {verb} {N} {pl} for {rng.choice(目的)}.', f'{grp} {verb} {N} {pl}.']))
    L[1] = [f'goal({gid}, {s1}, {N}).']
    past = rng.choice(['gathered', 'collected', 'found'])
    hv = [f'have({low(p)}, {s1}, {x_}).' for p, x_ in zip(ps, xs)]
    prog = f'have({low(ps[0])}, {s1}, ?)'
    for p in ps[1:]:
        prog = f'add({prog}, have({low(p)}, {s1}, ?))'
    prog = f'progress({gid}, {s1}, {prog}).'
    if k == 2 and rng.random() < 0.5:
        S.append(f'{ps[0]} {past} {xs[0]} {pl} and {ps[1]} {past} {xs[1]} {pl}.')
        L[2] = hv + [prog]
    else:
        for i, (p, x_) in enumerate(zip(ps, xs)):
            n = len(S) + 1
            S.append(rng.choice([f'{p} {past} {x_} {pl}.', f'So far, {p} has {past} {x_} {pl}.']) if i == 0 else rng.choice([f'{p} {past} {x_} {pl}.', f'{p} {past} {x_} {pl} too.']))
            L[n] = [hv[i]] + ([prog] if i == len(ps) - 1 else [])
    n = len(S) + 1
    S.append(rng.choice([f'How many more {pl} must they gather?', f'How many more {pl} do they need?', f'How many more {pl} should they collect?']))
    L[n] = [f'ask(shortfall({gid}, {s1})).']
    return (S, L, N - sum(xs))
場所 = ['the amusement park', 'the zoo', 'the museum', 'the aquarium', 'the water park', 'the circus', 'the theater']
類 = [('adult', 'adults', 'child', 'children'), ('adult', 'adults', 'student', 'students'), ('senior', 'seniors', 'child', 'children'), ('adult', 'adults', 'kid', 'kids')]

def r2_票價(rng):
    c1, c1s, c2, c2s = rng.choice(類)
    p1, p2 = (rng.randint(8, 30), rng.randint(3, 20))
    n1, n2 = (rng.randint(1, 8), rng.randint(1, 8))
    grp = rng.choice(['family', 'group', 'class', 'club'])
    S, L = ([], {})
    if rng.random() < 0.5:
        S.append(f'A {grp} is going to {rng.choice(場所)}.')
        L[1] = []
    k = rng.random()
    n = len(S) + 1
    if k < 0.3:
        S.append(f'The {c1} tickets cost ${p1} for admission, and the tickets for {c2s} cost ${p2}.')
    elif k < 0.55:
        S.append(f'{Cap(c1)} tickets cost ${p1} each and {c2} tickets cost ${p2} each.')
    elif k < 0.8:
        S.append(f'Tickets cost ${p1} for {c1s} and ${p2} for {c2s}.')
    else:
        S.append(f'An {c1} ticket costs ${p1}, and a {c2} ticket costs ${p2}.' if c1[0] in 'aeiou' else f'A {c1} ticket costs ${p1}, and a {c2} ticket costs ${p2}.')
    L[n] = [f'price({c1} ticket, {p1}, ticket).', f'price({c2} ticket, {p2}, ticket).']
    n = len(S) + 1
    S.append(rng.choice([f'The {grp} consists of {n1} {(c1s if n1 > 1 else c1)} and {n2} {(c2s if n2 > 1 else c2)}.', f'There are {n1} {(c1s if n1 > 1 else c1)} and {n2} {(c2s if n2 > 1 else c2)} in the {grp}.']))
    L[n] = [f'have({grp}, {c1}, {n1}).', f'have({grp}, {c2}, {n2}).']
    expr = f'add(mul(have({grp}, {c1}, ?), price({c1} ticket, ?, ticket)), mul(have({grp}, {c2}, ?), price({c2} ticket, ?, ticket)))'
    tot = p1 * n1 + p2 * n2
    n = len(S) + 1
    S.append(rng.choice([f'What is the total price the {grp} will pay for admission?', f'How much does the {grp} pay for tickets in total?', f'How much will the tickets cost altogether?']))
    L[n] = [f'ask({expr}).']
    if not L.get(1):
        L.pop(1, None)
    return (S, L, tot)

def r3_少見人名(rng):
    g = rng.choice('mf')
    a = rng.choice(少見男 if g == 'm' else 少見女)
    she, her = ('he', 'his') if g == 'm' else ('she', 'her')
    o1, o2 = rng.sample(色, 2)
    s1, pl = rng.choice(色物)
    x, y = (rng.randint(5, 40), rng.randint(5, 40))
    S, L = ([], {})
    verb = rng.choice(['has', 'owns', 'keeps', 'has collected'])
    if rng.random() < 0.6:
        S.append(f'{a} {verb} {x} {o1} {pl} and {y} {o2} {pl}.')
        L[1] = [f'have({low(a)}, {o1} {s1}, {x}).', f'have({low(a)}, {o2} {s1}, {y}).']
    else:
        S.append(f'{a} {verb} {x} {o1} {pl}.')
        L[1] = [f'have({low(a)}, {o1} {s1}, {x}).']
        S.append(rng.choice([f'{Cap(she)} also has {y} {o2} {pl}.', f'{a} also has {y} {o2} {pl}.']))
        L[2] = [f'have({low(a)}, {o2} {s1}, {y}).']
    k = rng.random()
    n = len(S) + 1
    if k < 0.4:
        S.append(rng.choice([f'How many {pl} does {a} have in total?', f'How many {pl} does {she} have altogether?']))
        L[n] = [f'ask(add(have({low(a)}, {o1} {s1}, ?), have({low(a)}, {o2} {s1}, ?))).']
        return (S, L, x + y)
    g2 = rng.choice('mf')
    b = rng.choice([n_ for n_ in (少見男 if g2 == 'm' else 少見女) if n_ != a])
    val = {}
    m = rng.choice([2, 3])
    d = rng.randint(2, min(x, y) - 1) if min(x, y) > 2 else 1
    if rng.random() < 0.5:
        S.append(f'{Cap(her)} friend {b} has {mw(rng, m)} as many {o1} {pl} as {she} has and {d} fewer {o2} {pl}.')
        L[n] = [f'times({low(b)}, {low(a)}, {o1} {s1}, {m}).', f'differ({low(b)}, {low(a)}, {o2} {s1}, -{d}).']
        val = (x * m, y - d)
    else:
        S.append(f'{b} has {d} more {o1} {pl} than {a} and {mw(rng, m)} as many {o2} {pl}.')
        L[n] = [f'differ({low(b)}, {low(a)}, {o1} {s1}, {d}).', f'times({low(b)}, {low(a)}, {o2} {s1}, {m}).']
        val = (x + d, y * m)
    n = len(S) + 1
    S.append(rng.choice([f'How many {pl} does {b} have?', f'How many {pl} does {b} have in total?']))
    L[n] = [f'ask(add(have({low(b)}, {o1} {s1}, ?), have({low(b)}, {o2} {s1}, ?))).']
    return (S, L, sum(val))
題型 = {'V1跨句代名詞': t9_代名詞, 'V2所有格主詞': t10_所有格, 'V3多步比例': t11_多步比例, 'V4比較鏈': t12_比較鏈, 'V5時間換算': t13_時間換算, 'V6事件序列': t14_事件序列, 'R1共同目標': r1_共同目標, 'R2成人兒童票': r2_票價, 'R3少見人名色物': r3_少見人名}
_NUMRE = re.compile('(?<![\\w/.?])\\d+(?:/\\d+)?(?![\\w/])')

def 負控(rng, sents, L, ans):
    flat = [(n, b) for n in sorted(L) for b in L[n]]
    idx = [i for i, (_, b) in enumerate(flat) if not b.startswith('ask(')]
    out = []
    if idx:
        i = rng.choice(idx)
        st, v, _ = C.評(sents, flat[:i] + flat[i + 1:])
        out.append(st != 'ok' or Fr(v) != Fr(ans))
    else:
        out.append(None)
    cand = [(i, m) for i in idx for m in _NUMRE.finditer(flat[i][1]) if flat[i][1][:m.start()].count('"') % 2 == 0]
    if cand:
        i, m = rng.choice(cand)
        old = m.group(0)
        if '/' in old:
            a_, b_ = old.split('/')
            new = f'{int(a_) + 1}/{b_}' if int(a_) + 1 < int(b_) else f'{a_}/{int(b_) + 1}'
        else:
            new = str(int(old) + rng.randint(1, 3))
        b2 = flat[i][1][:m.start()] + new + flat[i][1][m.end():]
        st, v, _ = C.評(sents, flat[:i] + [(flat[i][0], b2)] + flat[i + 1:])
        out.append(st != 'ok' or Fr(v) != Fr(ans))
    else:
        out.append(None)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--每型', type=int, default=400)
    ap.add_argument('--seed', type=int, default=3541)
    ap.add_argument('--只', default='')
    a = ap.parse_args()
    t0 = time.time()
    rng = random.Random(a.seed)
    C.env()
    題, stat, 拒因, 例 = ([], {}, Counter(), {})
    seen = set()
    for name, fn in 題型.items():
        if a.只 and a.只 not in name:
            continue
        st = Counter()
        tries = 0
        while st['過'] < a.每型 and tries < a.每型 * 4:
            tries += 1
            r = fn(rng)
            if r is None:
                st['產不出'] += 1
                continue
            S, L, ans = r
            q = ' '.join(S)
            if q in seen:
                st['重複'] += 1
                continue
            seen.add(q)
            st['產'] += 1
            sents = C.sentences(q)
            if len(sents) != len(S):
                st['切句不同'] += 1
                拒因[name, '切句不同'] += 1
                continue
            lines = [(n, b) for n in sorted(L) for b in L[n]]
            status, v, why = C.評(sents, lines)
            if status != 'ok':
                st['程式腦拒'] += 1
                拒因[name, re.sub('\\d+', 'N', str(why))[:70]] += 1
                continue
            if Fr(v) != Fr(ans):
                st['值不同'] += 1
                拒因[name, f'值不同 {v}≠{ans}'] += 1
                continue
            st['過'] += 1
            d1, d2 = 負控(rng, sents, L, ans)
            for key, r_ in (('負控刪行', d1), ('負控改數', d2)):
                if r_ is not None:
                    st[key + '_做'] += 1
                    st[key + '_拒'] += int(r_)
            pid = f"gen1-{name}-{st['過']}"
            t = {'id': pid, '型': name, 'q': q, '句': sents, '行': {n: L[n] for n in L}, '答': fs(ans), '切': C.切(pid)}
            題.append(t)
            例.setdefault(name, {'q': q, '行': t['行'], '程式腦值': str(v), '答': fs(ans)})
        st['通過率'] = round(st['過'] / max(1, st['產']), 3)
        for key in ('負控刪行', '負控改數'):
            st[key + '_拒率'] = round(st[key + '_拒'] / max(1, st[key + '_做']), 3)
        stat[name] = dict(st)
        print(name, dict(st), f'{time.time() - t0:.0f}s', flush=True)
    doc = {'作者': C.WHO, 'seed': a.seed, '每型目標': a.每型, '依型': stat, '拒因前30': [[k[0], k[1], n] for k, n in 拒因.most_common(30)], '例': 例, '題': 題}
    out = OUT if not a.只 else C.HERE / f'產題v1_{a.只}.json'
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=0), encoding='utf-8')
    print(json.dumps({'依型': stat, '拒因前30': doc['拒因前30']}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
