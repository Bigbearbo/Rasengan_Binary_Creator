# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
複數 = {'marble': 'marbles', 'sticker': 'stickers', 'zib': 'zibs', 'book': 'books', 'blick': 'blicks', 'wug': 'wugs', 'apple': 'apples', 'pencil': 'pencils', 'cookie': 'cookies', 'cake': 'cakes', 'zop': 'zops', 'kib': 'kibs', 'notebook': 'notebooks', 'box': 'boxes', 'bag': 'bags', 'jar': 'jars', 'bus': 'buses', 'student': 'students', 'friend': 'friends', 'child': 'children', 'person': 'people', 'man': 'men', 'woman': 'women', 'shelf': 'shelves', 'loaf': 'loaves', 'knife': 'knives', 'leaf': 'leaves', 'peach': 'peaches', 'glass': 'glasses', 'class': 'classes', 'dish': 'dishes', 'sandwich': 'sandwiches', 'puppy': 'puppies', 'berry': 'berries', 'candy': 'candies', 'cherry': 'cherries', 'strawberry': 'strawberries', 'library': 'libraries', 'family': 'families', 'baby': 'babies', 'tomato': 'tomatoes', 'potato': 'potatoes', 'mouse': 'mice', 'goose': 'geese', 'tooth': 'teeth', 'foot': 'feet', 'sheep': 'sheep', 'fish': 'fish', 'deer': 'deer'}

def 複(x, n=2):
    if n == 1:
        return x
    if x in 複數:
        return 複數[x]
    if re.search('[^aeiou]y$', x):
        return x[:-1] + 'ies'
    if re.search('(?:s|x|z|ch|sh)$', x):
        return x + 'es'
    return x + 's'
說法表 = {'量': [('{P} has {n} {xs}.', '{P} had {n} {xs}.')], '量錢': [('{P} has ${n}.', '{P} had ${n}.')], '量合': [('{P} has {n} {xs} and {Q} has {c} {xs}.',)], '給': [('{PN} gives {n} {xs} to {Q}.', '{PN} gave {n} {xs} to {Q}.'), ('{PN} gives {Q} {n} {xs}.', '{PN} gave {Q} {n} {xs}.')], '給被': [('{n} {xs} are given to {Q} by {PN}.', '{n} {xs} were given to {Q} by {PN}.')], '得': [('{P} gets {n} more {xs} from {Q}.', '{P} got {n} more {xs} from {Q}.'), ('{P} receives {n} {xs} from {Q}.', '{P} received {n} {xs} from {Q}.'), ('{P} gets {n} {xs} from {Q}.', '{P} got {n} {xs} from {Q}.'), ('{Q} gives {Po} {n} {xs}.', '{Q} gave {Po} {n} {xs}.')], '得被': [('{PN} is given {n} {xs} by {Q}.', '{PN} was given {n} {xs} by {Q}.')], '花': [('{P} spends ${n} on a {th}.', '{P} spent ${n} on a {th}.'), ('{P} buys a {th} for ${n}.', '{P} bought a {th} for ${n}.'), ('{P} spends ${n}.', '{P} spent ${n}.'), ('{P} spends ${a} on a {th} and ${b} on a pen.', '{P} spent ${a} on a {th} and ${b} on a pen.')], '花被': [('${n} is spent on a {th}.', '${n} was spent on a {th}.')], '單價': [('Each {x} costs ${p}.',), ('{Xs} cost ${p} each.',), ('The {xs} cost ${p} each.',)], '買': [('{P} buys {n} {xs}{內}.', '{P} bought {n} {xs}{內}.')], '買被': [('{n} {xs} are bought by {P}{內}.', '{n} {xs} were bought by {P}{內}.')], '內價': ['', '', '', ' at ${p} each', ' for ${p} each', ' that cost ${p} each'], '付': [('{P} pays with a ${B} bill.', '{P} paid with a ${B} bill.'), ('{P} gives the cashier a ${B} bill.', '{P} gave the cashier a ${B} bill.'), ('{P} pays ${B}.', '{P} paid ${B}.')], '付併': [' and pays with a ${B} bill', ' and paid with a ${B} bill'], '付找': ['got ${C} in change', 'got ${C} back', 'received ${C} in change'], '花買': [('{P} spends ${S} on {xs}.', '{P} spent ${S} on {xs}.')], '等價': ['{Y冠} {y} costs the same as {k} {xs}.'], '群': ['{P} has {k} friends.', 'There are {k} children.'], '每份給': [('{P} gives {m} {xs} to each friend.', '{P} gave {m} {xs} to each friend.'), ('{P} gives each friend {m} {xs}.', '{P} gave each friend {m} {xs}.'), ('Each friend gets {m} {xs} from {PN}.', 'Each friend got {m} {xs} from {PN}.'), ('{PN} gives {m} {xs} to each child.', '{PN} gave {m} {xs} to each child.'), ('{P} gives {m} {xs} to each of them.', '{P} gave {m} {xs} to each of them.'), ('{P} gives {m} {xs} to each of {Pp} {k} friends.', '{P} gave {m} {xs} to each of {Pp} {k} friends.')], '容量': ['Each {cn} holds {c} {xs}.', 'Each {cn} can hold {c} {xs}.', 'A {cn} holds {c} {xs}.'], '表量': ['{H} has {n} {xs}.'], '表給': ['{A} gave {n} {xs} to {B}.'], '表給外': ['{A} gave away {n} {xs}.'], '表得外': ['{B} got {n} more {xs}.'], '表率': ['Each {y} has {c} {xs}.'], '表倍': ['{Y} has {k} times as many {xs} as {B}.'], '表多': ['{Y} has {d} more {xs} than {B}.'], '表少': ['{Y} has {d} fewer {xs} than {B}.']}

def 渲(句們, 問, P, Q, 時=0, 時句=0, 人名=frozenset(), 時片=('',)):
    名, 主, 受, 所 = P
    次 = [0]

    def 換(s):
        while '{P}' in s:
            i = s.index('{P}')
            s = s[:i] + (名 if 次[0] == 0 else 主) + s[i + 3:]
            次[0] += 1
        if 名 in s:
            次[0] = max(次[0], 1)
        return s.replace('{PN}', 名).replace('{Po}', 受).replace('{Pp}', 所).replace('{Q}', Q[0])
    出 = []
    for i, s in enumerate(句們):
        if '{PN}' in s and '{P}' not in s:
            次[0] = max(次[0], 1)
        s = 換(s)
        if 時 and i == 時句:
            首 = s.split(' ', 1)[0]
            if 首 not in 人名 and (not 首[:1].isdigit()) and (not 首.startswith('$')):
                s = s[0].lower() + s[1:]
            s = 時片[時] + s
        出.append(s[0].upper() + s[1:])
    q = 換(問)
    return ' '.join(出 + [q[0].upper() + q[1:]])

def 填(模, **k):
    x = k.get('x')
    if x:
        k.setdefault('xs', 複(x))
        k.setdefault('Xs', 複(x).capitalize())
    return 模.format(**{kk: v for kk, v in k.items()}).replace('{{', '{').replace('}}', '}')

def _P(s):
    for k in ('{PN}', '{Po}', '{Pp}', '{P}', '{Q}'):
        s = s.replace(k, '{' + k + '}')
    return s

def 說(模, **k):
    return 填(_P(模), **k)
_泛名 = {'item', 'items', 'thing', 'things', 'object', 'objects', 'unit', 'units', '?', ''}

def _幹(w):
    import 每句出事實 as M
    return ' '.join(sorted({M._幹(x) for x in re.findall('[a-z]+', (w or '').lower()) if x not in ('left', 'now', 'remaining', 'more', 'the', 'a', 'an')})) if w else ''

def _數字(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    f = float(v)
    return str(f) if abs(f * 1000 - round(f * 1000)) < 1e-09 else None

class _表:

    def __init__(self, 文字):
        import 因果模擬 as CM
        self.表 = CM.讀表(文字)
        self.名 = self.表['名們']
        self.量 = self.表['量們']

    def 值(self, p):
        p = str(p).strip()
        if re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', p):
            return Fraction(p)
        d = self.量.get(p)
        if d and d['值'] is not None and (not isinstance(d['值'], str)) and ('常識' not in str(d.get('註', ''))):
            return Fraction(d['值'])
        return None

    def 字(self, 號):
        d = self.名.get(str(號).strip())
        return d['字'].strip() if d else None

    def 標(self, 號):
        d = self.名.get(str(號).strip())
        return d['標'] if d else set()

    def 帳(self, p):
        m = re.fullmatch('([^.@\\s]+)\\.([^.@\\s]+)(?:@t\\d+(?:\\.\\d+)?)?', str(p).strip())
        return (m.group(1), m.group(2)) if m and m.group(1) in self.名 and (m.group(2) in self.名) else None

def _人(表, 號):
    if 號 == '外':
        return None
    w = 表.字(號)
    if not w or w.lower() in _泛名:
        return None
    return w if w[:1].isupper() else 'The ' + w

def _句數(句們):
    import 每句出事實 as M
    out = []
    for i, s in enumerate(句們):
        for x in M._數們(s):
            if x[2] is None:
                continue
            if re.match('[-\\s]?(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b|/\\d', s[x[1]:], re.I):
                continue
            out.append((i, Fraction(x[2]), (x[5] if len(x) > 5 else '') or ''))
    return out

def _名詞後(句數, 值, 句號們=None):
    for i, v, n in 句數:
        if v == 值 and (句號們 is None or i in 句號們) and n:
            return n
    return None

def _物字(表, 物號, 值, 句數):
    w = 表.字(物號)
    if w and w.lower() not in _泛名:
        return re.split(' (?:of|to|for|from|in|on|at|with|into) ', w)[0]
    n = _名詞後(句數, 值) if 值 is not None else None
    return _幹(n) if n else None

def 說行(表, L, 句數):
    型, 參 = (L.型, [str(p).strip() for p in L.參])
    if 型 == '量' and len(參) >= 3:
        n = 表.值(參[2])
        H = _人(表, 參[0])
        X = _物字(表, 參[1], n, 句數)
        if n is None or not H or (not X) or (_數字(n) is None):
            return None
        return (說法表['表量'][0].format(H=H, n=_數字(n), xs=複(X, n)), [(n, _幹(X), '入')])
    if 型 == '移轉' and len(參) >= 4:
        n = 表.值(參[3])
        X = _物字(表, 參[2], n, 句數)
        if n is None or not X or _數字(n) is None:
            return None
        A, B = (_人(表, 參[0]), _人(表, 參[1]))
        if A and B:
            s = 說法表['表給'][0].format(A=A, B=B, n=_數字(n), xs=複(X, n))
            return (s, [(n, _幹(X), '出')])
        if A and 參[1] == '外':
            return (說法表['表給外'][0].format(A=A, n=_數字(n), xs=複(X, n)), [(n, _幹(X), '出')])
        if B and 參[0] == '外':
            return (說法表['表得外'][0].format(B=B, n=_數字(n), xs=複(X, n)), [(n, _幹(X), '入')])
        return None
    if 型 == '率' and len(參) >= 4:
        c = 表.值(參[3])
        if c is None or _數字(c) is None:
            return None
        底帳 = 表.帳(參[1])
        if 底帳:
            Y = 表.字(底帳[1])
            底值 = None
        else:
            底值 = 表.值(參[1])
            Y = _幹(_名詞後(句數, 底值)) if 底值 is not None and _名詞後(句數, 底值) else None
        X = _物字(表, 參[2], c, 句數)
        if not Y or not X or Y.lower() in _泛名:
            return None
        簽 = [(c, _幹(X), '每')] + ([(底值, _幹(Y), '入')] if 底值 is not None else [])
        return (說法表['表率'][0].format(y=Y.split(' of ')[0], c=_數字(c), xs=複(X, c)), 簽)
    if 型 == '比較' and len(參) >= 5:
        y帳, 基帳 = (表.帳(參[0]), 表.帳(參[1]))
        if not y帳 or not 基帳 or y帳[1] != 基帳[1]:
            return None
        Y, B, X = (_人(表, y帳[0]), _人(表, 基帳[0]), 表.字(y帳[1]))
        m = re.fullmatch('(倍|差)\\s*(\\S+)', 參[3]) if len(參) == 4 else None
        種, 數 = (m.group(1), m.group(2)) if m else (參[3], 參[4] if len(參) > 4 else None)
        k = 表.值(數) if 數 is not None else None
        if not Y or not B or (not X) or (k is None) or (_數字(abs(k)) is None):
            return None
        if 種 == '倍' and k > 0 and (k != 1):
            return (說法表['表倍'][0].format(Y=Y, B=B, k=_數字(k), xs=複(X)), [(k, _幹(X), '倍')])
        if 種 == '差' and k != 0:
            模 = 說法表['表多' if k > 0 else '表少'][0]
            return (模.format(Y=Y, B=B, d=_數字(abs(k)), xs=複(X, abs(k))), [(abs(k), _幹(X), '差')])
        return None
    return None

def 歸句(表, 句數):
    組 = {}
    for L in 表.表['行們']:
        參 = [str(p).strip() for p in L.參]
        值們 = {v for v in (表.值(p) for p in 參) if v is not None}
        句號 = set()
        ok = bool(值們)
        for v in 值們:
            在 = {i for i, w, _ in 句數 if w == v}
            if len(在) != 1:
                ok = ok and len(在) == 0 and False
                break
            句號 |= 在
        if not ok or not 句號:
            continue
        組.setdefault(frozenset(句號), []).append(L)
    合 = True
    while 合:
        合 = False
        ks = list(組)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                if ks[i] & ks[j]:
                    組[ks[i] | ks[j]] = 組.pop(ks[i]) + 組.pop(ks[j])
                    合 = True
                    break
            if 合:
                break
    return 組

def 說組(表, 行們, 句號們, 句數):
    句子們, 簽 = ([], [])
    for L in sorted(行們, key=lambda L: (L.時, L.號)):
        r = 說行(表, L, 句數)
        if r is None:
            return None
        句子們.append(r[0])
        簽 += r[1]
    用到 = {v for v, _, _ in 簽}
    if any((v not in 用到 for i, v, _ in 句數 if i in 句號們)):
        return None
    return (句子們, 簽)

def _簽同(a, b):
    da, db = ({}, {})
    for v, n, r in a:
        da.setdefault(v, set()).add((n, r))
    for v, n, r in b:
        db.setdefault(v, set()).add((n, r))
    try:
        import 問句讀法
        物同 = 問句讀法.載().get('物同') or {}
    except Exception:
        物同 = {}

    def _幹集(n):
        return {物同.get(w2, w2) for w in n.split() for w2 in [re.sub('ie$', 'y', w)]}

    def _合(x, y):
        return any((r1 == r2 and _幹集(n1) & _幹集(n2) for n1, r1 in x for n2, r2 in y))
    for v in set(da) & set(db):
        if not _合(da[v], db[v]):
            return False
    return True

def 逐句改寫(句們, 來源表們, 讀不懂):
    敘 = 句們[:-1]
    句數 = _句數(敘)
    各源組 = []
    for 源, 文字 in 來源表們:
        try:
            表 = _表(文字)
        except Exception:
            continue
        for 句號們, 行們 in 歸句(表, 句數).items():
            r = 說組(表, 行們, 句號們, 句數)
            if r:
                各源組.append((源, 句號們, r[0], r[1]))
    for i, (源a, ka, _, 簽a) in enumerate(各源組):
        for 源b, kb, _, 簽b in 各源組[i + 1:]:
            if 源a != 源b and ka & kb and (not _簽同(簽a, 簽b)):
                return {'題': None, '改': [], '衝突': f'句{sorted(ka & kb)} {源a} 跟 {源b} 讀成不同意思'}
    改, 已 = ([], set())
    for 源, 句號們, 新, _ in 各源組:
        if not 句號們 & 讀不懂 or 句號們 & 已:
            continue
        改.append((sorted(句號們), 源, 新))
        已 |= 句號們
    if not 改:
        return {'題': None, '改': [], '衝突': None}
    出 = []
    首 = {min(k): 新 for k, _, 新 in 改}
    for i, s in enumerate(敘):
        if i in 首:
            出 += 首[i]
        elif i not in 已:
            出.append(s)
    return {'題': ' '.join(出 + [句們[-1]]), '改': 改, '衝突': None}
if __name__ == '__main__':
    import 指揮前置 as 指
    import 每句出事實 as M
    q = 指.題面正規化(sys.argv[1])
    句們 = M._句們(q)
    壞 = {句們.index(s) for s, _ in M.讀不出的句(q) if s in 句們[:-1]}
    來源 = [(源, 表) for 源, 表, _ in 指._卡源們(q) if 表 not in (None, '拒')]
    print('讀不懂句號：', sorted(壞))
    print(逐句改寫(句們, 來源, 壞))
