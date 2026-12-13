# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import random
import time
from collections import Counter
from fractions import Fraction as Fr
import 共用 as C
OUT = C.HERE / '產題.json'
男 = ['Tom', 'Jack', 'Liam', 'Noah', 'Ethan', 'Mason', 'Lucas', 'Ben', 'Owen', 'Carlos', 'Ravi', 'Kenji', 'Omar', 'Peter', 'Sam']
女 = ['Mia', 'Emma', 'Olivia', 'Ava', 'Sophia', 'Lily', 'Grace', 'Zoe', 'Nina', 'Maria', 'Aisha', 'Yuki', 'Rosa', 'Kate', 'Ella']
物 = [('apple', 'apples'), ('marble', 'marbles'), ('sticker', 'stickers'), ('pencil', 'pencils'), ('cookie', 'cookies'), ('card', 'cards'), ('book', 'books'), ('toy car', 'toy cars'), ('shell', 'shells'), ('balloon', 'balloons'), ('orange', 'oranges'), ('candy', 'candies'), ('stamp', 'stamps'), ('egg', 'eggs'), ('cupcake', 'cupcakes')]
容器 = [('box', 'boxes'), ('bag', 'bags'), ('pack', 'packs'), ('crate', 'crates'), ('jar', 'jars'), ('basket', 'baskets')]
商品 = [('notebook', 'notebooks'), ('shirt', 'shirts'), ('ticket', 'tickets'), ('sandwich', 'sandwiches'), ('pen', 'pens'), ('candle', 'candles'), ('mug', 'mugs'), ('plant', 'plants'), ('toy', 'toys'), ('cake', 'cakes')]
工作 = ['babysitting', 'tutoring', 'mowing lawns', 'walking dogs', 'washing cars', 'painting']
字數 = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}

def 人(rng, k=1):
    xs = rng.sample([(n, 'she', 'her') for n in 女] + [(n, 'he', 'his') for n in 男], k)
    return xs

def low(n):
    return n.lower()

def Cap(s):
    return s[0].upper() + s[1:]

def numw(rng, v):
    return 字數[v] if v in 字數 and rng.random() < 0.3 else str(v)

def fs(v):
    v = Fr(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def t1_庫存(rng):
    (a, she, her), (b, _, _) = 人(rng, 2)
    s1, pl = rng.choice(物)
    x = rng.randint(20, 90)
    S, L = ([], {})
    S.append(rng.choice([f'{a} has {x} {pl}.', f'{a} had {x} {pl}.', f'{a} collected {x} {pl}.', f"There are {x} {pl} in {a}'s room."]))
    L[1] = [f'have({low(a)}, {s1}, {x}, start).']
    v = x
    for _ in range(rng.randint(1, 3)):
        k = rng.random()
        n = len(S) + 1
        if k < 0.35:
            d = rng.randint(2, 25)
            S.append(rng.choice([f'{Cap(she)} buys {d} more {pl}.', f'Then {she} finds {d} more {pl}.', f'{Cap(her)} mom gives {her} {d} more {pl}.', f'{Cap(she)} got another {d} {pl}.']))
            L[n] = [f'change({low(a)}, {s1}, {d}).']
            v += d
        elif k < 0.7 and v > 5:
            d = rng.randint(1, min(20, v - 1))
            S.append(rng.choice([f'{Cap(she)} gives {d} {pl} to {b}.', f'{Cap(she)} gave {b} {d} {pl}.', f'{a} gives {d} of the {pl} to {her} friend {b}.']))
            L[n] = [f'transfer({low(a)}, {low(b)}, {s1}, {d}).']
            v -= d
        elif v > 5:
            d = rng.randint(1, min(15, v - 1))
            verb = rng.choice(['loses', 'eats', 'sells', 'uses']) if s1 in ('cookie', 'candy', 'apple', 'orange', 'cupcake', 'egg') else rng.choice(['loses', 'sells'])
            S.append(f'{Cap(she)} {verb} {d} {pl}.')
            L[n] = [f'change({low(a)}, {s1}, -{d}).']
            v -= d
    n = len(S) + 1
    S.append(rng.choice([f'How many {pl} does {a} have left?', f'How many {pl} does {she} have now?', f'How many {pl} does {a} have in the end?']))
    L[n] = [f'ask(have({low(a)}, {s1}, ?, now)).']
    return (S, L, v)

def t2_倍數(rng):
    p = 人(rng, 3)
    (a, _, _), (b, _, _), (c, _, _) = p
    s1, pl = rng.choice(物 + [('vote', 'votes'), ('point', 'points')])
    x = rng.randint(3, 30)
    S, L = ([], {})
    S.append(rng.choice([f'{c} has {x} {pl}.', f'{c} got {x} {pl}.', f'{c} collected {x} {pl}.']))
    L[1] = [f'have({low(c)}, {s1}, {x}).']
    val = {c: Fr(x)}

    def rel(tgt, base):
        k = rng.random()
        if k < 0.4:
            m = rng.choice([2, 3, 4, 5])
            w = {2: 'twice', 3: 'three times', 4: 'four times', 5: '5 times'}[m] if rng.random() < 0.6 else f'{m} times'
            val[tgt] = val[base] * m
            return (f'{tgt} has {w} as many {pl} as {base}', f'times({low(tgt)}, {low(base)}, {s1}, {m}).')
        if k < 0.55 and val[base] % 2 == 0:
            val[tgt] = val[base] / 2
            return (f'{tgt} has half as many {pl} as {base}', f'times({low(tgt)}, {low(base)}, {s1}, 1/2).')
        d = rng.randint(2, 15)
        if rng.random() < 0.6 or val[base] <= d:
            val[tgt] = val[base] + d
            return (f'{tgt} has {d} more {pl} than {base}', f'differ({low(tgt)}, {low(base)}, {s1}, {d}).')
        val[tgt] = val[base] - d
        return (f'{tgt} has {d} fewer {pl} than {base}', f'differ({low(tgt)}, {low(base)}, {s1}, -{d}).')
    t1, l1 = rel(b, c)
    t2, l2 = rel(a, b)
    if rng.random() < 0.4:
        S.append(f'{t1}, and {t2}.')
        L[2] = [l1, l2]
    else:
        S += [t1 + '.', t2 + '.']
        L[2], L[3] = ([l1], [l2])
    n = len(S) + 1
    if rng.random() < 0.5:
        S.append(f'How many {pl} does {a} have?')
        L[n] = [f'ask(have({low(a)}, {s1}, ?)).']
        ans = val[a]
    else:
        S.append(rng.choice([f'How many {pl} do they have in total?', f'How many {pl} do the three of them have altogether?']))
        L[n] = [f'ask(add(add(have({low(a)}, {s1}, ?), have({low(b)}, {s1}, ?)), have({low(c)}, {s1}, ?))).']
        ans = val[a] + val[b] + val[c]
    return (S, L, ans)

def t3_時薪(rng):
    (a, she, her), = 人(rng, 1)
    job = rng.choice(工作)
    r = rng.randint(8, 25)
    h = rng.randint(2, 8)
    S, L = ([], {})
    S.append(rng.choice([f'{a} earns ${r} per hour {job}.', f'{a} makes ${r} an hour {job}.', f'{a} gets paid ${r} per hour for {job}.']))
    L[1] = [f'rate({low(a)}, usd, {r}, hour).']
    if rng.random() < 0.5:
        d = rng.randint(2, 6)
        S.append(rng.choice([f'{Cap(she)} works {h} hours a day for {d} days.', f'{Cap(she)} works {h} hours each day for {d} days.']))
        L[2] = [f'rate({low(a)}, hour, {h}, day).', f'have({low(a)}, day, {d}).']
        S.append(rng.choice([f'How much money does {she} earn?', f'How much does {a} make in total?']))
        L[3] = [f'ask(mul(mul(rate({low(a)}, usd, ?, hour), rate({low(a)}, hour, ?, day)), have({low(a)}, day, ?))).']
        ans = r * h * d
    else:
        w = rng.randint(2, 9)
        S.append(rng.choice([f'{Cap(she)} works {h} hours a week.', f'Every week, {she} works {h} hours.']))
        L[2] = [f'rate({low(a)}, hour, {h}, week).']
        S.append(rng.choice([f'How much money will {she} earn in {w} weeks?', f'How much does {a} earn after {w} weeks?']))
        L[3] = [f'have({low(a)}, week, {w}).', f'ask(mul(mul(rate({low(a)}, usd, ?, hour), rate({low(a)}, hour, ?, week)), have({low(a)}, week, ?))).']
        ans = r * h * w
    return (S, L, ans)

def t4_購物(rng):
    (a, she, her), = 人(rng, 1)
    (i1, p1), (i2, p2) = rng.sample(商品, 2)
    c1, c2 = (rng.randint(2, 15), rng.randint(2, 15))
    n1, n2 = (rng.randint(2, 9), rng.randint(2, 9))
    S, L = ([], {})
    if rng.random() < 0.5:
        S.append(f'{Cap(p1)} cost ${c1} each and {p2} cost ${c2} each.')
        L[1] = [f'price({i1}, {c1}, {i1}).', f'price({i2}, {c2}, {i2}).']
        S.append(rng.choice([f'{a} buys {n1} {p1} and {n2} {p2}.', f'{a} bought {n1} {p1} and {n2} {p2}.']))
        L[2] = [f'have({low(a)}, {i1}, {n1}).', f'have({low(a)}, {i2}, {n2}).']
    else:
        S.append(f'{a} buys {n1} {p1} for ${c1} each.')
        L[1] = [f'have({low(a)}, {i1}, {n1}).', f'price({i1}, {c1}, {i1}).']
        S.append(f'{Cap(she)} also buys {n2} {p2} that cost ${c2} each.')
        L[2] = [f'have({low(a)}, {i2}, {n2}).', f'price({i2}, {c2}, {i2}).']
    tot = c1 * n1 + c2 * n2
    expr = f'add(mul(have({low(a)}, {i1}, ?), price({i1}, ?, {i1})), mul(have({low(a)}, {i2}, ?), price({i2}, ?, {i2})))'
    if rng.random() < 0.5:
        S.append(rng.choice([f'How much does {she} spend in all?', f'How much money did {a} spend?']))
        L[3] = [f'ask({expr}).']
        return (S, L, tot)
    m = rng.choice([x for x in (50, 100, 150, 200, 300) if x > tot] or [tot + 20])
    S.insert(0, rng.choice([f'{a} has ${m}.', f'{a} went to the store with ${m}.']))
    L = {k + 1: v for k, v in L.items()}
    L[1] = [f'have({low(a)}, usd, {m}, start).']
    S.append(rng.choice([f'How much money does {she} have left?', f'How much change does {a} get?']))
    L[4] = [f'ask(sub(have({low(a)}, usd, ?, start), {expr})).']
    return (S, L, m - tot)

def t5_容器(rng):
    (a, she, her), = 人(rng, 1)
    s1, pl = rng.choice(物)
    b1, bl = rng.choice(容器)
    per = rng.randint(3, 24)
    k = rng.randint(2, 12)
    S, L = ([], {})
    if rng.random() < 0.5:
        S.append(rng.choice([f'Each {b1} holds {per} {pl}.', f'There are {per} {pl} in each {b1}.', f'Every {b1} has {per} {pl}.']))
        L[1] = [f'rate(-, {s1}, {per}, {b1}).']
        S.append(rng.choice([f'{a} has {numw(rng, k)} {bl}.', f'{a} bought {numw(rng, k)} {bl}.']))
        L[2] = [f'have({low(a)}, {b1}, {k}).']
    else:
        kw = numw(rng, k)
        S.append(f'{a} has {kw} {bl} of {pl}.')
        L[1] = [f'have({low(a)}, {b1}, {k}).']
        S.append(f'Each {b1} has {per} {pl} in it.')
        L[2] = [f'rate(-, {s1}, {per}, {b1}).']
    expr = f'mul(have({low(a)}, {b1}, ?), rate(-, {s1}, ?, {b1}))'
    ans = per * k
    if rng.random() < 0.4:
        e = rng.randint(2, 20)
        S.append(rng.choice([f'{Cap(she)} also has {e} loose {pl}.', f'{Cap(she)} also has {e} more {pl} on the table.']))
        L[3] = [f'have({low(a)}, loose {s1}, {e}).']
        expr = f'add({expr}, have({low(a)}, loose {s1}, ?))'
        ans += e
    n = len(S) + 1
    S.append(rng.choice([f'How many {pl} does {a} have in total?', f'How many {pl} does {she} have altogether?']))
    L[n] = [f'ask({expr}).']
    return (S, L, ans)

def t6_比例(rng):
    (a, she, her), (b, _, _) = 人(rng, 2)
    s1, pl = rng.choice(物)
    fr, txt = rng.choice([(Fr(1, 2), 'half'), (Fr(1, 3), 'a third'), (Fr(1, 4), 'a quarter'), (Fr(1, 5), 'one-fifth')] + [(Fr(p, 100), f'{p}%') for p in (10, 20, 25, 40, 50, 60, 75)])
    x = rng.randint(2, 20) * fr.denominator
    S, L = ([], {})
    S.append(rng.choice([f'{a} has {x} {pl}.', f'{a} had {x} {pl}.']))
    L[1] = [f'have({low(a)}, {s1}, {x}, start).']
    if rng.random() < 0.5:
        S.append(rng.choice([f'{Cap(she)} gives {txt} of them to {b}.', f'{Cap(she)} gave {txt} of {her} {pl} to {b}.']))
        L[2] = [f'transfer({low(a)}, {low(b)}, {s1}, mul({fs(fr)}, have({low(a)}, {s1}, ?))).']
    else:
        verb = rng.choice(['loses', 'sells', 'uses'])
        S.append(f'{Cap(she)} {verb} {txt} of them.')
        L[2] = [f'change({low(a)}, {s1}, neg(share(now, ?, {fs(fr)}))).']
    v = x - x * fr
    if rng.random() < 0.4:
        d = rng.randint(2, 15)
        S.append(rng.choice([f'Then {she} buys {d} more {pl}.', f'Then {she} finds {d} more {pl}.']))
        L[3] = [f'change({low(a)}, {s1}, {d}).']
        v += d
    n = len(S) + 1
    S.append(rng.choice([f'How many {pl} does {a} have left?', f'How many {pl} does {she} have now?']))
    L[n] = [f'ask(have({low(a)}, {s1}, ?, now)).']
    return (S, L, v)

def t7_合計(rng):
    (a, _, _), (b, _, _) = 人(rng, 2)
    s1, pl = rng.choice(物)
    x, y = (rng.randint(5, 60), rng.randint(5, 60))
    S, L = ([], {})
    tot = x + y
    S.append(rng.choice([f'{a} and {b} have {tot} {pl} combined.', f'{a} and {b} have {tot} {pl} in total.', f'Together, {a} and {b} have {tot} {pl}.']))
    L[1] = [f'have(total, {s1}, {tot}).', f'partof(total, [{low(a)}, {low(b)}], {s1}).']
    S.append(rng.choice([f'{a} has {x} {pl}.', f'{a} has {x} of them.']))
    L[2] = [f'have({low(a)}, {s1}, {x}).']
    S.append(f'How many {pl} does {b} have?')
    L[3] = [f'ask(have({low(b)}, {s1}, ?)).']
    return (S, L, y)

def t8_花費(rng):
    (a, she, her), = 人(rng, 1)
    (i1, _), (i2, _), (i3, _) = rng.sample(商品, 3)
    k = rng.randint(1, 3)
    cs = [rng.randint(3, 40) for _ in range(k)]
    m = sum(cs) + rng.randint(1, 60)
    S, L = ([], {})
    S.append(rng.choice([f'{a} has ${m}.', f'{a} had ${m} in {her} wallet.', f"{a}'s mom gave {her} ${m}."]))
    L[1] = [f'have({low(a)}, usd, {m}, start).']
    its = [i1, i2, i3][:k]
    if k == 1:
        S.append(f'{Cap(she)} spent ${cs[0]} on a {its[0]}.')
    else:
        parts = [f'${c} on a {it}' for c, it in zip(cs, its)]
        S.append(f'{Cap(she)} spent ' + ', '.join(parts[:-1]) + f' and {parts[-1]}.')
    L[2] = [f'cost({low(a)}, {it}, {c}).' for c, it in zip(cs, its)]
    S.append(rng.choice([f'How much money does {a} have left?', f'How much money does {she} have now?']))
    L[3] = [f'ask(have({low(a)}, usd, ?, now)).']
    return (S, L, m - sum(cs))
題型 = {'T1庫存增減給': t1_庫存, 'T2倍數差鏈': t2_倍數, 'T3時薪時數': t3_時薪, 'T4單價購物': t4_購物, 'T5容器每份': t5_容器, 'T6比例給用': t6_比例, 'T7合計求部分': t7_合計, 'T8花費剩餘': t8_花費}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--每型', type=int, default=400)
    ap.add_argument('--seed', type=int, default=354)
    a = ap.parse_args()
    t0 = time.time()
    rng = random.Random(a.seed)
    C.env()
    題, stat, 拒因 = ([], {}, Counter())
    seen = set()
    for name, fn in 題型.items():
        st = Counter()
        tries = 0
        while st['過'] < a.每型 and tries < a.每型 * 3:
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
                continue
            lines = [(n, b) for n in sorted(L) for b in L[n]]
            status, v, why = C.評(sents, lines)
            if status != 'ok':
                st['程式腦拒'] += 1
                拒因[name, str(why)[:60]] += 1
                continue
            if Fr(v) != Fr(ans):
                st['值不同'] += 1
                拒因[name, f'值不同 {v}≠{ans}'] += 1
                continue
            st['過'] += 1
            題.append({'id': f"gen-{name}-{st['過']}", '型': name, 'q': q, '句': sents, '行': {n: L[n] for n in L}, '答': fs(ans), '切': C.切(f"gen-{name}-{st['過']}")})
        st['通過率'] = round(st['過'] / max(1, st['產']), 3)
        stat[name] = dict(st)
        print(name, dict(st), f'{time.time() - t0:.0f}s', flush=True)
    doc = {'作者': C.WHO, 'seed': a.seed, '每型目標': a.每型, '依型': stat, '拒因前20': [[k[0], k[1], n] for k, n in 拒因.most_common(20)], '題': 題}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=0), encoding='utf-8')
    print(json.dumps({'依型': stat, '拒因前20': doc['拒因前20']}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
