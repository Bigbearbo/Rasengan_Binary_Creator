# -*- coding: utf-8 -*-
from __future__ import annotations
import re
NUM = re.compile('(?<![\\w/.])\\d+(?:\\.\\d+)?(?:/\\d+)?')
TU = '\\b(second|minute|hour|day|week|month|year)s?\\b'
W2N = {'half': '1/2', 'twice': '2', 'double': '2', 'dozen': '12', 'every other': '1/2', 'triple': '3', 'quarter': '1/4', 'pair': '2', 'couple': '2'}

def _nums(ls):
    return set(NUM.findall(' '.join(ls)))

def args(line):
    m = re.match('\\s*(\\w+)\\((.*)\\)\\.?\\s*$', line or '')
    if not m:
        return (None, [])
    d, cur, out = (0, '', [])
    for ch in m.group(2):
        if ch == '(':
            d += 1
        if ch == ')':
            d -= 1
        if ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    out.append(cur.strip())
    return (m.group(1), out)

def _rate_tu(ls):
    o = set()
    for x in ls:
        for i in [m.start() for m in re.finditer('\\brate\\(', x)]:
            f, a = args(_balanced(x, i))
            if f == 'rate' and len(a) >= 4:
                o |= {t.lower() for t in re.findall(TU, a[3], re.I)}
    return o

def _balanced(x, i):
    d = 0
    for j in range(i, len(x)):
        if x[j] == '(':
            d += 1
        elif x[j] == ')':
            d -= 1
            if d == 0:
                return x[i:j + 1]
    return x[i:]

def check(orig, new, sent):
    orig, new, s = (list(orig or []), list(new or []), str(sent or ''))
    if not new:
        return []
    out = []
    sn = set(NUM.findall(s.replace(',', '')))
    lost = (_nums(orig) & sn) - _nums(new)
    if lost:
        out.append('數:' + ','.join(sorted(lost)))
    for w, v in W2N.items():
        if re.search('\\b' + w + '\\b', s, re.I) and v in _nums(orig) and (v not in _nums(new)):
            out.append('詞:' + w)
    st = {t.lower() for t in re.findall('\\b(?:a|an|per|each|every|of the)\\s+' + TU, s, re.I)}
    nt = {t.lower() for t in re.findall(TU, ' '.join(new), re.I)}
    lt = (_rate_tu(orig) & st) - nt
    if lt:
        out.append('時間:' + ','.join(sorted(lt)))
    po = {a[-1].lower() for f, a in map(args, orig) if f == 'price' and len(a) >= 3}
    pn = {a[-1].lower() for f, a in map(args, new) if f == 'price' and len(a) >= 3}
    if pn:
        keep = {u for u in po if u and re.search('\\b(a|per|each)\\s+' + re.escape(u.split()[-1]) + '\\b', s, re.I)}
        if keep and (not keep & pn):
            out.append('每單位:' + ','.join(sorted(keep)))
    hs = [args(x) for x in orig]
    cs = [args(x) for x in new]
    for f, a in hs:
        if f == 'have' and len(a) >= 4 and (a[3] == 'start'):
            if any((g == 'change' and b[:3] == a[:3] for g, b in cs)):
                out.append('時點:start→change')
                break
    return out
if __name__ == '__main__':
    t = [(['rate(bob, muffin, 12, day).', 'buy(bob, muffin, 12, price(muffin, 3/4, muffin)).'], ['buy(bob, muffin, 12, price(muffin, 3/4, muffin)).'], 'Bob orders a dozen muffins a day for $0.75 each.'), (['price(rice plate, 10/100, plate).'], ['price(rice plate, 10, cent).'], 'The rice cost ten cents a plate.'), (['have(bert, stamp, mul(1/2, x), start).'], ['change(bert, stamp, mul(1/2, x)).'], 'he had half'), (['differ(a, b, home run, -175).', 'times(a, b, home run, 2).'], ['differ(a, times(?, b, home run, 2), home run, -175).'], 'A has 175 fewer than twice B.')]
    for o, n, s in t:
        print(check(o, n, s))
