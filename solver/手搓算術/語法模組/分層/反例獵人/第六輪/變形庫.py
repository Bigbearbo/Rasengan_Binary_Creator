# -*- coding: utf-8 -*-
import re, random, sys
from fractions import Fraction as F

def 切頭(line):
    m = re.match('\\s*(\\w+)\\(', line)
    if not m:
        return (None, line)
    d = 0
    i = m.end() - 1
    for j in range(i, len(line)):
        c = line[j]
        if c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                return (line[m.start(1):j + 1], line[j + 1:])
    return (None, line)

def 切參(s):
    out, d, cur = ([], 0, '')
    for c in s:
        if c == '(':
            d += 1
        if c == ')':
            d -= 1
        if c == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += c
    if cur.strip():
        out.append(cur.strip())
    return out

def 解(term):
    m = re.match('(\\w+)\\((.*)\\)$', term.strip(), re.S)
    if not m:
        return term.strip()
    return (m.group(1), [解(a) for a in 切參(m.group(2))])

def 數(s):
    if isinstance(s, str):
        try:
            if '/' in s:
                a, b = s.split('/')
                return F(a) / F(b)
            return F(s)
        except Exception:
            return None
    return None
FUN = {'add', 'sub', 'mul', 'div', 'ceil'}

class 失敗(Exception):
    pass

def 求(t, 事, 深=0):
    if 深 > 12:
        raise 失敗('深')
    if isinstance(t, str):
        v = 數(t)
        if v is None:
            raise 失敗('非數:' + t)
        return v
    p, a = t
    if p == 'add':
        return sum((求(x, 事, 深 + 1) for x in a), F(0))
    if p == 'mul':
        r = F(1)
        for x in a:
            r *= 求(x, 事, 深 + 1)
        return r
    if p == 'sub':
        r = 求(a[0], 事, 深 + 1)
        for x in a[1:]:
            r -= 求(x, 事, 深 + 1)
        return r
    if p == 'div':
        if len(a) != 2:
            raise 失敗('div')
        d = 求(a[1], 事, 深 + 1)
        if d == 0:
            raise 失敗('÷0')
        return 求(a[0], 事, 深 + 1) / d
    if p == 'ceil':
        import math
        return F(math.ceil(求(a[0], 事, 深 + 1)))
    if p not in FUN:
        qs = [i for i, x in enumerate(a) if x == '?']
        if len(qs) != 1:
            raise 失敗('問號')
        q = qs[0]
        hit = []
        for pp, aa in 事:
            if pp != p or len(aa) != len(a):
                continue
            if all((i == q or aa[i] == a[i] or aa[i] == '-' or (a[i] == '-') for i in range(len(a)))):
                hit.append(aa)
        ex = [aa for aa in hit if all((i == q or aa[i] == a[i] for i in range(len(a))))]
        hit = ex or hit
        vs = {str(求(h[q], 事, 深 + 1)) if not isinstance(h[q], str) or 數(h[q]) is not None else h[q] for h in hit}
        if len(vs) != 1:
            raise 失敗(f'事實數{len(hit)}:{p}{a}')
        w = 數(vs.pop())
        if w is None:
            raise 失敗('非數值')
        return w
    raise 失敗('不認:' + p)

def 讀卡(卡):
    事, ask = ([], None)
    for l in 卡:
        term, _ = 切頭(l)
        if term is None:
            continue
        t = 解(term)
        if isinstance(t, str):
            continue
        if t[0] == 'ask':
            ask = t[1][0]
        elif t[0] != '參考算法':
            事.append(t)
    if ask is None:
        raise 失敗('無ask')
    return (事, ask)

def 算(卡):
    事, ask = 讀卡(卡)
    return 求(ask, 事)
NAMES = ['odalys', 'bram', 'ilse', 'tavish', 'lorcan', 'mirela', 'quillon', 'soren', 'anneke', 'dmitri', 'yara', 'ludo', 'perrin', 'tamsin', 'evander', 'rosalind', 'kestrel', 'wynn', 'jorund', 'calista']
ITEM = {'apple': 'plum', 'orange': 'pear', 'pencil': 'crayon', 'book': 'magazine', 'cookie': 'biscuit', 'marble': 'pebble', 'sticker': 'badge', 'card': 'ticket', 'candy': 'mint', 'cupcake': 'muffin', 'pen': 'marker', 'toy': 'puzzle', 'flower': 'tulip', 'bead': 'button', 'coin': 'token', 'stamp': 'postcard', 'ball': 'kite', 'cake': 'pie', 'shirt': 'scarf', 'hat': 'mitten'}
停 = {'The', 'He', 'She', 'They', 'Each', 'There', 'His', 'Her', 'It', 'A', 'An', 'How', 'If', 'In', 'On', 'At', 'Her', 'After', 'When', 'What'}
TOK = '(?<![\\w.,/$%-])\\$?{}(?![\\w.,/%]|-?\\w)'

def 題文(題):
    return 題

def 數字位(題文_, 卡):
    cand = {}
    for l in 卡:
        term, _ = 切頭(l)
        if not term:
            continue
        t = 解(term)
        if isinstance(t, str) or t[0] in ('ask', '參考算法'):
            continue
        if l.rstrip().endswith('常識'):
            continue
        for x in t[1]:
            if isinstance(x, str) and re.fullmatch('\\d+', x) and (int(x) > 1):
                cand.setdefault(x, 0)
                cand[x] += 1
    out = []
    for v, n in cand.items():
        if n != 1:
            continue
        occ = re.findall('(?<![\\w.,/$])\\$?' + v + '(?![\\w.,/%])', 題文_)
        occ2 = re.findall('(?<![\\w.,/$])\\$?' + v + '(?![\\w.,/%]|\\d)', 題文_)
        if len(occ2) == 1:
            out.append(int(v))
    return out

def 換行數(l, 舊, 新):
    term, rest = 切頭(l)
    if term is None:
        return l
    head = re.sub('(?<![\\w./])' + str(舊) + '(?![\\w./])', str(新), term)
    rest = re.sub('(?<![\\w.,/])(\\$?)' + str(舊) + '(?![\\w.,/%]|\\d)', lambda m: m.group(1) + str(新), rest)
    return l[:l.index(term)] + head + rest

def 換文數(文, 舊, 新):
    return re.sub('(?<![\\w.,/])(\\$?)' + str(舊) + '(?![\\w.,/%]|\\d)', lambda m: m.group(1) + str(新), 文)

def 換人物(卡們, 題, rng, 換名=True, 換物=True):
    allcard = [l for c in 卡們 for l in c]
    說明 = []
    映 = {}
    if 換名:
        前 = set()
        for l in allcard:
            term, _ = 切頭(l)
            if not term:
                continue
            t = 解(term)
            if isinstance(t, str):
                continue
            if t[0] in ('have', 'rate') and t[1] and isinstance(t[1][0], str):
                前.add(t[1][0])
            for x in re.findall('\\b([a-z]{3,})\\b', term):
                pass
        pool = NAMES[:]
        rng.shuffle(pool)
        for n in sorted(前):
            if not re.fullmatch('[a-z]{3,}', n):
                continue
            cap = n.capitalize()
            if cap in 停 or not re.search('(?<![\\w])' + cap + '(?![\\w])', 題):
                continue
            映[n] = pool.pop()
    物映 = {}
    if 換物:
        for l in allcard:
            term, _ = 切頭(l)
            if not term:
                continue
            t = 解(term)
            if isinstance(t, str):
                continue
            for x in t[1]:
                if isinstance(x, str) and x in ITEM and re.search('\\b' + x + '(s|es)?\\b', 題):
                    物映[x] = ITEM[x]

    def 套(s, 卡行=False):
        for n, m in 映.items():
            s = re.sub('\\b' + n.capitalize() + '\\b', m.capitalize(), s)
            s = re.sub('\\b' + n + '\\b', m, s)
        for o, nw in 物映.items():
            s = re.sub('\\b' + o.capitalize() + '(s|es)\\b', lambda mm: nw.capitalize() + ('es' if nw.endswith(('s', 'sh', 'ch', 'x')) else 's'), s)
            s = re.sub('\\b' + o + '(s|es)\\b', lambda mm: nw + ('es' if nw.endswith(('s', 'sh', 'ch', 'x')) else 's'), s)
            s = re.sub('\\b' + o.capitalize() + '\\b', nw.capitalize(), s)
            s = re.sub('\\b' + o + '\\b', nw, s)
        return s
    新 = [[套(l) for l in c] for c in 卡們]
    return (新, 套(題), {'人': 映, '物': 物映})
