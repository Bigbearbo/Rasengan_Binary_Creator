# -*- coding: utf-8 -*-
from __future__ import annotations
import math
import os
import re
import 題文正規
from fractions import Fraction as F
import 規則語言 as _R
_K字 = _R.編譯('運算·倍·字', 位置='倍數.方程.四字')
_K字2 = _R.編譯('運算·倍·字', 位置='倍數.方程.只twice')

def _開(名):
    return os.environ.get(名, '1') not in ('0', 'false', 'False')

def _流():
    import 思考迴圈_流水 as 流
    return 流

def _串(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else str(float(v)) if (v * 1000).denominator == 1 else f'{v.numerator}/{v.denominator}'

def _有限(v):
    d = F(v).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1

def _切(q):
    return _流()._切(q)

def _數(s):
    return _流()._數們(s)

def _值(w):
    return _流()._值(w)
_倍詞 = _R.值('運算·倍·字', '倍')

def _倍(w):
    w = w.lower().strip()
    if w in _倍詞:
        return F(_倍詞[w])
    m = re.match('(\\w+) times$', w)
    return _值(m.group(1)) if m else None

def _幹(w):
    w = w.lower().strip().replace("'s", '').replace('’s', '')
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w in ('children',):
        return 'child'
    if w in ('men', 'women'):
        return w[:-2] + 'an'
    if w in ('people',):
        return 'person'
    if w in ('geese',):
        return 'goose'
    if w in ('sheep', 'deer', 'fish'):
        return w
    _ves = {'shelves': 'shelf', 'leaves': 'leaf', 'loaves': 'loaf', 'halves': 'half', 'wolves': 'wolf', 'calves': 'calf', 'knives': 'knife', 'wives': 'wife', 'thieves': 'thief', 'scarves': 'scarf', 'elves': 'elf'}
    if w in _ves:
        return _ves[w]
    if re.search('(?:ches|shes|sses|xes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 2):
        return w[:-1]
    return w

def _字們(s):
    return [_幹(x) for x in re.findall("[A-Za-z][A-Za-z'’]*", s)]
_虛 = {'a', 'an', 'the', 'of', 'and', 'in', 'on', 'to', 'is', 'are', 'was', 'were', 'each', 'his', 'her', 'their', 'its', 'it', 'they', 'how', 'many', 'much', 'what', 'does', 'do', 'did', 'will', 'would', 'be', 'there', 'that', 'this', 'with', 'for', 'at', 'by'}
_比樣 = [re.compile('\\bratio\\s+(?:of\\s+)?(?P<r>\\d+(?:\\s*(?::|to)\\s*\\d+)+)', re.I), re.compile('\\b(?:a|the)\\s+(?P<r>\\d+(?:\\s*:\\s*\\d+)+)\\s+ratio\\b', re.I), re.compile('\\bratio\\b[^.?!]*?\\b(?:is|was|are|were)\\s+(?P<r>\\d+(?:\\s*(?::|to)\\s*\\d+)+)', re.I), re.compile('(?P<l>\\b[a-z]+(?: [a-z]+)?\\s*:\\s*[a-z]+(?: [a-z]+)?)\\s*(?:=|is|was|are|were)\\s*(?P<r>\\d+(?:\\s*:\\s*\\d+)+)', re.I)]
_名列 = '((?:[A-Z][a-z]+,\\s+)*[A-Z][a-z]+,?\\s+and\\s+[A-Z][a-z]+)'
_分動 = '(?:share|shares|shared|split|splits|divide|divides|divided|distribute|distributes|distributed)'
_合詞 = re.compile('\\b(?:together|altogether|in total|total|combined|in all|share|shared|split|divided|divide|distributed|sum)\\b', re.I)

def _名們拆(s):
    return [x.strip() for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', s) if x.strip()]
_每名 = '(?:[a-z]+ ){0,2}?[a-z]+?'
_場 = '(?: (?:in|on|at|inside) (?:the |a |an |his |her |their |this |that )?[a-z]+)?'
_止 = '(?=[.,;]| (?:in|on|at|inside|that|which)\\b|$)'

def _兩名(x, y):
    xs, ys = (x.split(), y.split())
    if _幹(xs[-1]) == _幹(ys[-1]):
        if len(xs) < 2 or len(ys) < 2 or xs[0].lower() == ys[0].lower():
            return None
        名 = [xs[0], ys[0]]
    else:
        名 = [xs[-1], ys[-1]]
    return None if any((w.lower() in _虛 for w in 名)) else 名

def _每比(本):
    import 概念詞
    連 = _R.編譯('運算·每·比', 位置='比率.方程.每比')
    新 = 概念詞.開('比率.方程.每比')
    樣們 = [f'\\b(?P<c>{連}) (?P<a>\\w+) (?P<x>{_每名}){_場},? there (?:are|is|were|was|will be) (?P<b>\\w+) (?P<y>{_每名}){_止}', f"(?<![\\w-])(?P<b>\\w+) (?P<y>{_每名}) {('(?:(?:are|is|were|was) [a-z]+ )?' if 新 else '')}(?P<c>{連}) (?P<a>\\w+) (?P<x>{_每名}){_止}"]
    樣們 += [f'(?<![\\w-])(?P<b>\\w+) (?:(?P<y>{_每名}) )?(?P<c>{連}) (?P<a>\\w+) (?P<x>{_每名}){_場} (?:are|is|were|was) (?P<z>[a-z]+)\\b'] if 新 else []
    基準 = _R.值('運算·每·比', '基準')
    for p in 樣們:
        m = re.search(p, 本, re.I)
        if not m or _值(m['a']) is None or _值(m['b']) is None:
            continue
        a, b, 位 = (_值(m['a']), _值(m['b']), (min(m.start('a'), m.start('b')), m.end()))
        if 基準.get(m['c'].lower()) == '全體':
            部 = m.groupdict().get('z') or (m['y'] and (_兩名(m['y'], m['x']) or [None])[0])
            if 部 and 部.lower() not in _虛:
                return ([b, a - b], [部, '其餘'], 位)
        elif not m.groupdict().get('z') and (名 := _兩名(m['x'], m['y'])):
            return ([a, b], 名, 位)
    return None

def 比例分配(q):
    if not _開('思考迴圈_比例分配'):
        return None
    本, 問 = _切(q)
    if not 問 or re.search('%|\\bpercent|\\bfraction\\b|\\bhalf\\b', q, re.I):
        return None
    m = None
    for p in _比樣:
        m = p.search(本)
        if m:
            break
    名 = None
    if m:
        份 = [F(x) for x in re.findall('\\d+', m.group('r'))]
        比位 = (m.start('r'), m.end('r'))
    else:
        mm = _每比(本) if _開('思考迴圈_每比') else None
        if not mm:
            return None
        份, 名, 比位 = mm
    if any((x <= 0 for x in 份)):
        return None
    for pat in (_名列 + '\\s+' + _分動, '\\b(?:among|between)\\s+' + _名列):
        if 名 is not None:
            break
        mm = re.search(pat, 本)
        if mm:
            名 = _名們拆(mm.group(1))
            break
    if 名 is None:
        mm = re.search("\\bratio\\s+of\\s+(?:the\\s+)?(?:number\\s+of\\s+)?(?P<l>[A-Za-z][\\w'’ ]*?(?:\\s+to\\s+(?:the\\s+)?(?:number\\s+of\\s+)?[A-Za-z][\\w'’ ]*?)+)(?:\\s+(?:in|at|on|is|was|are|were)\\b|,)", 本, re.I) or (m and m.groupdict().get('l') and m)
        if mm:
            片 = [re.sub("[’']s\\b.*$", '', x).strip() for x in re.split('\\s*:\\s*|\\s+to\\s+(?:the\\s+)?(?:number\\s+of\\s+)?', mm.group('l'))]
            名 = None if len(片) < 2 or not all(片) else len(片) == 2 and _兩名(*片) or [x.split()[-1] for x in 片]
    if not 名 or len(名) != len(份):
        return None
    幹名 = [_幹(x) for x in 名]
    if len(set(幹名)) != len(幹名):
        return None
    全數 = _數(本)
    if _數(問):
        return None
    他 = [x for x in 全數 if not 比位[0] <= x[0] < 比位[1]]
    if len(他) != 1:
        return None
    n0 = 他[0]
    N = n0[2]
    a = max(本.rfind('.', 0, n0[0]), 本.rfind('!', 0, n0[0])) + 1
    e = 本.find('.', n0[1])
    句 = 本[a:e if e != -1 else len(本)]
    句名 = [i for i, w in enumerate(幹名) if w in _字們(句)]
    後 = _字們(本[n0[1]:n0[1] + 30])[:2]
    誰 = None
    if 比位[0] >= a and (e == -1 or 比位[0] < e):
        誰 = None
    elif _合詞.search(句) or not 句名:
        誰 = None
    elif len(句名) == 1:
        誰 = 句名[0]
    else:
        hits = [i for i, w in enumerate(幹名) if w in 後]
        if len(hits) != 1:
            return None
        誰 = hits[0]
    if 誰 is None and 後 and (後[0] in 幹名):
        誰 = 幹名.index(後[0])
    總份 = sum(份)
    單份 = N / 總份 if 誰 is None else N / 份[誰]
    問名 = [i for i, w in enumerate(幹名) if w in _字們(問)]
    步 = [f"The ratio {':'.join((_串(x) for x in 份))} means {', '.join((f'{名[i]} = {_串(份[i])}k' for i in range(len(名))))}."]
    if 誰 is None:
        步.append(f"Total parts = {' + '.join((_串(x) for x in 份))} = {_串(總份)}; one part = {_串(N)} ÷ {_串(總份)} = {_串(單份)}.")
    else:
        步.append(f'{名[誰]} has {_串(份[誰])} parts = {_串(N)}, so one part = {_串(N)} ÷ {_串(份[誰])} = {_串(單份)}.')
    if len(問名) == 2 and re.search('\\b(?:more|less|fewer|than|difference)\\b', 問, re.I):
        i, j = 問名
        if re.search('\\bthan\\b', 問, re.I) and _字們(問).index(幹名[j]) < _字們(問).index(幹名[i]):
            i, j = (j, i)
        v = (份[i] - 份[j]) * 單份
        if v <= 0:
            return None
        步.append(f'{名[i]} − {名[j]} = ({_串(份[i])} − {_串(份[j])}) × {_串(單份)} = {_串(v)}.')
        問記 = ('差', i, j)
    elif len(問名) == 1 and 問名[0] != 誰 and (not re.search('\\b(?:more|less|fewer|than|together|altogether|total|all)\\b', 問, re.I)):
        i = 問名[0]
        v = 份[i] * 單份
        步.append(f'{名[i]} gets {_串(份[i])} × {_串(單份)} = {_串(v)}.')
        問記 = ('單', i)
    elif 誰 is not None and (not 問名 or len(問名) == len(名)) and re.search('\\b(?:together|altogether|in total|total|combined|in all|all)\\b', 問, re.I):
        v = 總份 * 單份
        步.append(f'Altogether {_串(總份)} × {_串(單份)} = {_串(v)}.')
        問記 = ('合',)
    else:
        return None
    if v.denominator != 1 and (not (n0[4] and _有限(v))):
        return None
    記 = {'名': list(名), '份': list(份), 'N': N, '誰': 誰, '問': 問記}
    return {'答': v, '步': 步, '工具': ['比例分配（一份＝全體÷總份數）'], '記': 記}
_長 = {'kilometer': 1000, 'km': 1000, 'meter': 1, 'm': 1, 'mile': 1609, 'mi': 1609, 'foot': F(3048, 10000), 'feet': F(3048, 10000), 'yard': F(9144, 10000)}
_時 = {'hour': 60, 'hr': 60, 'h': 60, 'minute': 1, 'min': 1, 'second': F(1, 60), 'sec': F(1, 60)}
_率長樣 = re.compile('(?P<r>\\d+(?:\\.\\d+)?)(?P<r2>\\s+and\\s+\\d+(?:\\.\\d+)?)?\\s*(?:-\\s*)?(?P<u>kilometers?|km|miles?|meters?|feet|foot|yards?)\\s*(?:per|an|a|each|/|every)\\s*(?P<t>hours?|hr|h|minutes?|min|seconds?|sec)\\b', re.I)
_率縮 = re.compile('(?P<r>\\d+(?:\\.\\d+)?)(?P<r2>\\s+and\\s+\\d+(?:\\.\\d+)?)?\\s*(?P<k>mph|km/h|kmh|kph|m/s)\\b', re.I)

def _單長(u):
    u = u.lower().rstrip('s') if u.lower() not in ('feet',) else 'feet'
    return {'km': 'kilometer', 'mi': 'mile', 'm': 'meter', 'foot': 'feet'}.get(u, u)

def _率們(本):
    out = []
    for m in _率長樣.finditer(本):
        rs = [F(m.group('r'))] + ([F(re.search('\\d+(?:\\.\\d+)?', m.group('r2')).group(0))] if m.group('r2') else [])
        t = m.group('t').lower().rstrip('s')
        for r in rs:
            out.append((m.start(), m.end(), r, _單長(m.group('u')), t))
    for m in _率縮.finditer(本):
        k = m.group('k').lower()
        u, t = {'mph': ('mile', 'hour'), 'km/h': ('kilometer', 'hour'), 'kmh': ('kilometer', 'hour'), 'kph': ('kilometer', 'hour'), 'm/s': ('meter', 'second')}[k]
        rs = [F(m.group('r'))] + ([F(re.search('\\d+(?:\\.\\d+)?', m.group('r2')).group(0))] if m.group('r2') else [])
        for r in rs:
            out.append((m.start(), m.end(), r, u, t))
    見, 去重 = (set(), [])
    for x in sorted(out):
        t = {'h': 'hour', 'hr': 'hour', 'min': 'minute', 'sec': 'second'}.get(x[4], x[4])
        if (x[0], x[2]) not in 見:
            見.add((x[0], x[2]))
            去重.append((x[0], x[1], x[2], x[3], t))
    return 去重

def 相對速率(q):
    if not _開('思考迴圈_相對速率'):
        return None
    本, 問 = _切(q)
    if not 問:
        return None
    率 = _率們(本)
    if len(率) != 2 or 率[0][3] != 率[1][3] or 率[0][4] != 率[1][4]:
        return None
    u, t單 = (率[0][3], 率[0][4])
    全數 = [x for x in _數(本) if not any((a <= x[0] < b for a, b, *_ in 率)) and (not (x[3].lower() in ('two', 'one') and (not re.match('(?:hours?|minutes?|seconds?|kilometers?|km|miles?|meters?|feet|yards?)$', x[5] or '', re.I))))]
    問數 = _數(問)
    r1, r2 = (率[0][2], 率[1][2])
    向 = re.search('\\b(?:towards?|toward) each other\\b|\\bapproach(?:es|ing)? each other\\b|\\bfrom (?:the )?opposite ends\\b', 本, re.I)
    背 = re.search('\\bopposite directions?\\b|\\baway from each other\\b', 本, re.I)
    同 = re.search('\\bsame direction\\b|\\bcatch(?:es)? up\\b|\\bhead start\\b|\\bahead\\b|\\bbehind\\b', q, re.I)
    步 = []
    if (向 or (同 and (not 背))) and len(全數) == 1 and (not 問數):
        D = 全數[0]
        du = re.match('\\s*(?:-\\s*)?(kilometers?|km|miles?|meters?|feet|foot|yards?)\\b', 本[D[1]:], re.I)
        if not du or _單長(du.group(1)) != u:
            return None
        mq = re.search('\\bhow (?:many (hours?|minutes?|seconds?)|long)\\b', 問, re.I)
        if not mq:
            return None
        if 向 and (not re.search('\\b(?:meet|meets|pass each other|cross paths)\\b', 問, re.I)):
            return None
        if 向 and (not re.search('\\bapart\\b|\\bbetween\\b|\\bdistance\\b|\\baway from each other\\b', 本, re.I)):
            return None
        if not 向 and (not re.search('\\b(?:catch(?:es)? up|overtake|reach)\\b', 問, re.I)):
            return None
        合 = r1 + r2 if 向 else abs(r1 - r2)
        if 合 <= 0:
            return None
        v = D[2] / 合
        問時 = (mq.group(1) or t單).lower().rstrip('s')
        v = v * _時[t單] / _時[問時]
        if 向:
            步.append(f'Moving toward each other, the gap closes by {_串(r1)} + {_串(r2)} = {_串(合)} {u}s per {t單}.')
        else:
            步.append(f'Moving the same way, the gap closes by {_串(max(r1, r2))} − {_串(min(r1, r2))} = {_串(合)} {u}s per {t單}.')
        步.append(f'Time = {_串(D[2])} ÷ {_串(合)} = {_串(D[2] / 合)} {t單}s' + (f' = {_串(v)} {問時}s.' if 問時 != t單 else '.'))
        記 = {'型': '向' if 向 else '同', 'D': D[2], 'r': (r1, r2), '換': _時[t單] / _時[問時], '長': u, '時': t單}
    elif 背 and (not 全數) and (len(問數) == 1):
        mq = re.search('\\bhow (?:far apart|many (kilometers?|km|miles?|meters?|feet|yards?) apart)\\b', 問, re.I)
        mt = re.match('\\s*(hours?|minutes?|seconds?)\\b', 問[問數[0][1]:], re.I)
        if not mq or not mt or (mq.group(1) and _單長(mq.group(1)) != u):
            return None
        t = 問數[0][2] * _時[mt.group(1).lower().rstrip('s')] / _時[t單]
        v = (r1 + r2) * t
        步.append(f'Moving in opposite directions, they separate by {_串(r1)} + {_串(r2)} = {_串(r1 + r2)} {u}s per {t單}.')
        步.append(f'After {_串(t)} {t單}s: {_串(r1 + r2)} × {_串(t)} = {_串(v)} {u}s apart.')
        記 = {'型': '背', 'T問': 問數[0][2], 'r': (r1, r2), '換': _時[mt.group(1).lower().rstrip('s')] / _時[t單], '長': u, '時': t單}
    else:
        return None
    if v <= 0 or not _有限(v):
        return None
    return {'答': v, '步': 步, '工具': ['相對速率（相向相加、同向相減）'], '記': 記}
_腳 = {'chicken': 2, 'hen': 2, 'duck': 2, 'goose': 2, 'bird': 2, 'rooster': 2, 'turkey': 2, 'ostrich': 2, 'peacock': 2, 'parrot': 2, 'rabbit': 4, 'cow': 4, 'pig': 4, 'horse': 4, 'dog': 4, 'cat': 4, 'sheep': 4, 'goat': 4, 'donkey': 4, 'lamb': 4, 'spider': 8, 'ant': 6, 'beetle': 6, 'insect': 6, 'octopus': 8}
_輪 = {'bicycle': 2, 'bike': 2, 'motorcycle': 2, 'tricycle': 3, 'car': 4, 'truck': 4, 'wagon': 4}

def _解二(N, a, b, T):
    if a == b:
        return None
    y = (T - a * N) / (b - a)
    x = N - y
    if x < 0 or y < 0 or x.denominator != 1 or (y.denominator != 1):
        return None
    return (x, y)

def _二答(問, 名, xs, 原名):
    問字 = _字們(問)
    hit = [i for i in range(2) if 名[i] in 問字]
    if len(hit) == 2:
        if re.search('\\b(?:more|less|fewer|than|difference|total|altogether|in all)\\b', 問, re.I):
            return None
        return f'{_串(xs[0])} {原名[0]}, {_串(xs[1])} {原名[1]}'
    if len(hit) == 1:
        if re.search('\\b(?:more|less|fewer|than|difference|total|altogether|in all|each)\\b', 問, re.I):
            return None
        return xs[hit[0]]
    return None

def 二元一次(q):
    if not _開('思考迴圈_二元一次'):
        return None
    本, 問 = _切(q)
    if not 問 or re.search('%|\\bpercent|\\bhalf\\b|\\btwice\\b|\\btimes\\b', q, re.I) or _數(問):
        return None
    全數 = _數(本)
    mh = re.search('(\\d+)\\s+(?:heads?)\\b', 本, re.I)
    ml = re.search('(\\d+)\\s+(legs?|feet|wheels?)\\b', 本, re.I)
    mv = None
    if not mh and ml and ml.group(2).lower().startswith('wheel'):
        mv = re.search('(\\d+)\\s+(?:vehicles?|bikes and \\w+|cycles)\\b', 本, re.I)
    if ml and (mh or mv) and (len(全數) == 2):
        表 = _輪 if ml.group(2).lower().startswith('wheel') else _腳
        名 = []
        for m in re.finditer('\\b([a-z]+)\\b', 本.lower()):
            w = _幹(m.group(1))
            if w in 表 and w not in 名:
                名.append(w)
        if len(名) != 2:
            return None
        N, L = (F((mh or mv).group(1)), F(ml.group(1)))
        a, b = (F(表[名[0]]), F(表[名[1]]))
        xy = _解二(N, a, b, L)
        if not xy:
            return None
        原名 = [re.search('\\b(' + re.escape(w) + '[a-z]*)\\b', 本, re.I).group(1) for w in 名]
        原名 = [w if w.lower().endswith('s') or xs != 1 else w for w, xs in zip(原名, xy)]
        v = _二答(問, 名, xy, 原名)
        if v is None:
            return None
        屬 = ml.group(2).lower()
        步 = [f'Each {名[0]} has {_串(a)} {屬}, each {名[1]} has {_串(b)} {屬}; {_串((mh or mv).group(1))} {名[0]}s and {名[1]}s in all.', f'If all {_串(N)} were {名[0]}s there would be {_串(N)} × {_串(a)} = {_串(N * a)} {屬}; the extra {_串(L)} − {_串(N * a)} = {_串(L - N * a)} come from {名[1]}s, {_串(b - a)} more each: {_串(L - N * a)} ÷ {_串(b - a)} = {_串(xy[1])} {名[1]}s.', f'{名[0]}s = {_串(N)} − {_串(xy[1])} = {_串(xy[0])}.']
        return {'答': v, '步': 步, '工具': ['二元一次（雞兔同籠：全當一種再補差）'], '記': {'名': 名, 'N': N, '每': (a, b), 'T': L, '屬': 屬, '問': [i for i in range(2) if 名[i] in _字們(問)]}}
    價 = []
    for m in re.finditer('\\b(?P<n>[a-z]+)(?:\\s+(?P<h>[a-z]+))?\\s+(?:(?P<c>cost|costs|sell for|sells for|are priced at|is priced at|were priced at)|are|is|were|was)\\s+(?P<d>\\$)?(?P<p>\\d+(?:\\.\\d+)?)(?(d)|\\s+dollars?)(?P<e>\\s+(?:each|apiece|a piece|per (?:ticket|item|piece)))?', 本, re.I):
        if not (m.group('c') or m.group('e')) or m.group('n').lower() in ('total', 'the', 'a', 'an'):
            continue
        價.append((m.group('n').lower(), m.group('h'), F(m.group('p')), m.start('p')))
    for m in re.finditer('(?P<d>\\$)?(?P<p>\\d+(?:\\.\\d+)?)(?(d)|\\s+dollars?)\\s+(?:for|per)\\s+(?:each\\s+|an?\\s+)?(?P<n>[a-z]+)\\b', 本, re.I):
        if m.group('n').lower() in ('each', 'the', 'a', 'an', 'all'):
            continue
        價.append((m.group('n').lower(), None, F(m.group('p')), m.start('p')))
    if len(價) != 2 or _幹(價[0][0]) == _幹(價[1][0]):
        return None
    價位 = {p[3] for p in 價}
    他 = [x for x in 全數 if x[0] not in 價位 and (not any((x[0] == p[3] - 1 for p in 價)))]
    if len(他) != 2:
        return None
    錢 = [x for x in 他 if x[4]]
    件 = [x for x in 他 if not x[4]]
    if len(錢) != 1 or len(件) != 1:
        return None
    if not re.search('\\b(?:total|altogether|in all|revenue|collected|earned|made|took in|raised|received|paid|spent|sales)\\b', 本, re.I):
        return None
    N, T = (件[0][2], 錢[0][2])
    名 = [_幹(p[0]) for p in 價]
    xy = _解二(N, 價[0][2], 價[1][2], T)
    if not xy:
        return None
    頭 = 價[0][1] or ''
    原名 = [p[0] + (' ' + p[1] if p[1] else '') for p in 價]
    v = _二答(問, 名, xy, [w + ('s' if not w.endswith('s') else '') for w in 原名])
    if v is None:
        return None
    a, b = (價[0][2], 價[1][2])
    步 = [f'{_串(N)} in all; {原名[0]} {_串(a)} dollars each, {原名[1]} {_串(b)} dollars each; total {_串(T)} dollars.', f'If all {_串(N)} were {原名[1]}: {_串(N)} × {_串(b)} = {_串(N * b)}; the difference {_串(T)} − {_串(N * b)} = {_串(T - N * b)} comes from {原名[0]} costing {_串(a - b)} more each: {_串(T - N * b)} ÷ {_串(a - b)} = {_串(xy[0])} {原名[0]}.', f'{原名[1]} = {_串(N)} − {_串(xy[0])} = {_串(xy[1])}.']
    _ = 頭
    return {'答': v, '步': 步, '工具': ['二元一次（兩種單價：全當一種再補差）'], '記': {'名': 名, 'N': N, '每': (a, b), 'T': T, '屬': 'dollar', '問': [i for i in range(2) if 名[i] in _字們(問)]}}
_序 = {'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'last': 0, 'remaining': 0, 'other': 0, 'missing': 0, 'final': 0}

def 平均反推(q):
    if not _開('思考迴圈_平均反推文'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or (re.search('\\b(?:average|mean)\\b', 問, re.I) and (not re.search('\\b(?:fourth|fifth|third|sixth|last|other|remaining|missing)\\b', 問, re.I))):
        return None
    句們 = [s for s in 題文正規.切句(本, '舊無問號') if s.strip()]
    均句 = [s for s in 句們 if re.search('\\b(?:average|mean)\\b', s, re.I)]
    if len(均句) != 1:
        return None
    s0 = 均句[0]
    ma = re.search('\\b(?:average|mean)\\b[^.]*?\\b(?:is|was|equals)\\s+(\\d+(?:\\.\\d+)?)\\b', s0, re.I) or re.search('\\b(?:average|mean)\\b[^.]*?\\bof\\s+(\\d+(?:\\.\\d+)?)\\b', s0, re.I)
    數0 = _數(s0)
    if not ma or len(數0) != 2:
        return None
    A = F(ma.group(1))
    Ns = [x for x in 數0 if x[3] != ma.group(1) or x[0] != ma.start(1)]
    if len(Ns) != 1 or Ns[0][2].denominator != 1:
        return None
    N = Ns[0][2]
    他句 = [s for s in 句們 if s is not s0]
    列 = [x for s in 他句 for x in _數(s)]
    列數 = []
    for s in 他句:
        ns = _數(s)
        if len(ns) >= 2 and (not re.match('\\d', ns[0][3])) and (ns[0][2] == len(ns) - 1):
            ns = ns[1:]
        列數 += ns
    if len(列數) != N - 1 or len(列) - len(列數) > len(他句):
        return None
    星 = re.search('\\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\\b', 問)
    if 星 and re.search('\\b' + 星.group(1) + '\\b', 本):
        星 = None
    if not 星 and (not re.search('\\b(?:fourth|fifth|third|second|sixth|seventh|eighth|ninth|tenth|last|other|remaining|missing|final|one more|next)\\b', 問, re.I)):
        return None
    m序 = re.search('\\b(second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\\b', 問, re.I)
    if m序 and _序[m序.group(1).lower()] != N:
        return None
    合 = N * A
    v = 合 - sum((x[2] for x in 列數))
    if v < 0:
        return None
    步 = [f'Average {_串(A)} over {_串(N)} means a total of {_串(N)} × {_串(A)} = {_串(合)}.', f"The other {_串(N - 1)} add up to {' + '.join((_串(x[2]) for x in 列數))} = {_串(sum((x[2] for x in 列數)))}.", f'The missing one is {_串(合)} − {_串(sum((x[2] for x in 列數)))} = {_串(v)}.']
    return {'答': v, '步': 步, '工具': ['平均反推（合計＝平均×筆數）']}

def 周長求邊(q):
    if not _開('思考迴圈_周長求邊'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or (not re.search('\\brectang', q, re.I)) or re.search('\\b(?:perimeter|square|same|diagonal|cost|fence|tiles?|half)\\b', 問, re.I):
        return None
    mp = re.search('\\bperimeter\\b[^.]*?\\b(?:is|of|was|measures)\\s+(\\d+(?:\\.\\d+)?)\\s*(?P<u>[a-z]+)?', 本, re.I)
    if not mp:
        return None
    P = F(mp.group(1))
    全數 = _數(本)
    差, 倍, 大 = (None, None, None)
    m = re.search('\\b(length|width)\\b[^.]*?\\b(?:is|are)\\s+(\\d+(?:\\.\\d+)?)\\s*(?:[a-z]+\\s+)?(?:longer|greater|more|larger|bigger|shorter|less|smaller)\\s+than\\s+(?:its|the)\\s+(length|width)\\b', 本, re.I)
    m2 = re.search('\\b(length|width)\\b[^.]*?\\b(?:is|are)\\s+(' + _K字 + '|three times|\\d+ times)\\s+(?:as long as\\s+)?(?:its|the)\\s+(length|width)\\b', 本, re.I)
    m3 = re.search('\\b(length|width)\\b[^.]*?\\b(?:is|are)\\s+(' + _K字2 + '|three times|\\d+ times)\\s+(?:its|the)\\s+(length|width)\\b', 本, re.I)
    if m and m.group(1).lower() != m.group(3).lower():
        d = F(m.group(2))
        負 = re.search('\\b(?:shorter|less|smaller)\\b', m.group(0), re.I)
        大 = m.group(1).lower() if not 負 else m.group(3).lower()
        差 = d
        if len(全數) != 2:
            return None
    elif (m2 or m3) and (m2 or m3).group(1).lower() != (m2 or m3).group(3).lower():
        mm = m2 or m3
        倍 = _倍(mm.group(2))
        大 = mm.group(1).lower()
        if 倍 is None or 倍 <= 1 or len(全數) != (1 if not re.match('\\d', mm.group(2)) else 2):
            return None
    else:
        return None
    半 = P / 2
    if 差 is not None:
        L = (半 + 差) / 2
        W = 半 - L
        步 = [f'Length + width = {_串(P)} ÷ 2 = {_串(半)}.', f'The longer side is {_串(差)} more: ({_串(半)} + {_串(差)}) ÷ 2 = {_串(L)}, the other side {_串(半)} − {_串(L)} = {_串(W)}.']
    else:
        W = 半 / (倍 + 1)
        L = 半 - W
        步 = [f'Length + width = {_串(P)} ÷ 2 = {_串(半)}.', f'One side is {_串(倍)} times the other: {_串(半)} ÷ ({_串(倍)} + 1) = {_串(W)}, the other side {_串(半)} − {_串(W)} = {_串(L)}.']
    長, 寬 = (L, W) if 大 == 'length' else (W, L)
    if 寬 <= 0 or 長 <= 0:
        return None
    if re.search('\\barea\\b', 問, re.I):
        v = 長 * 寬
        步.append(f'Area = {_串(長)} × {_串(寬)} = {_串(v)}.')
    elif re.search('\\blength\\b|\\bhow long\\b', 問, re.I) and (not re.search('\\bwidth\\b', 問, re.I)):
        v = 長
    elif re.search('\\bwidth\\b|\\bhow wide\\b', 問, re.I) and (not re.search('\\blength\\b', 問, re.I)):
        v = 寬
    else:
        return None
    if not _有限(v):
        return None
    return {'答': v, '步': 步, '工具': ['周長求邊（長＋寬＝周長÷2，和差／倍數）']}
_計動 = '(?:plann?(?:ed|s|ing)?|intend(?:ed|s)?|expect(?:ed|s)?|hop(?:ed|es|ing)|meant|want(?:ed|s)|aim(?:ed|s)?|wish(?:ed|es)?|assigned|asked|told|scheduled|budgeted|set a goal|set a target|set out|was hoping|were hoping)'
_計標 = re.compile('\\b(?:' + _計動 + '|(?:was|were|is|are|had been) (?:supposed|scheduled|going|expected|planned|meant|intended|assigned)|(?:plan|goal|target|aim) (?:was|is))(?:\\s+(?:for\\s+)?(?:[A-Za-z]+\\s+){0,4}?)?\\s*to\\s+(?P<v>[a-z]+)(?:\\s+(?:up|out|in|away|be\\s+[a-z]+))?|\\b(?:had |has |have )?(?:budgeted|reserved) (?:only\\s+)?(?:for|on)|\\b(?:plan|goal|target|quota) (?:was|is|of)|\\baim(?:ed|s)? (?:for|at)(?=\\s+(?:about\\s+|only\\s+)?\\$?\\d)|\\b(?:expected|projected|estimated|planned|predicted) (?:[a-z]+ ){0,2}?(?:was|were|is|are)(?=\\s+(?:about\\s+|only\\s+)?\\$?\\d)|\\b(?:expected|anticipated|was expecting|were expecting|planned for|planned on)(?=\\s+(?:about\\s+|only\\s+)?\\$?\\d)|\\b(?:budgeted|allotted|allocated|set aside|earmarked)(?=\\s+(?:about\\s+|only\\s+)?\\$?\\d)|\\b(?:a|an|her|his|their|its|our|my) (?:[a-z]+ )?budget of|\\bset (?:a|an|her|his|their|its|our|my) (?:[a-z]+ )?(?:goal|target)(?: of)?|\\b(?:estimated|predicted|projected|figured|promised)(?: (?:himself|herself|themselves|ourselves|myself))?(?: that)? (?:it|he|she|they|we|I|the [a-z]+)(?: would| will)\\b|\\b(?:had )?(?:originally )?called for\\b|\\b(?:requested|asked for)\\b', re.I)
_被動計 = re.compile('\\b(?:were|was|are|is|had been)\\s+(?:supposed|scheduled|expected|planned|meant|intended|going|due)\\s+to\\s+be\\s+[a-z]+', re.I)
_實標 = '\\b(?:but|yet|though|although|even though|whereas|instead|actually|actual|really|only|ended up|in the end|in reality|however|turned out|wound up|at the last minute|eventually|came to|a total of|in total|by the time|saw|found|recorded|logged|counted)\\b'
_計回 = '(?:than (?:(?:he|she|they|it|we|I|[A-Z][a-z]+|the [a-z]+|[A-Z][a-z]+ [A-Z][a-z]+) (?:had )?)?(?:originally )?(?:planned|expected|intended|hoped|wanted|budgeted|meant|assigned|scheduled|estimated|predicted|projected|planned for|expected to)|than (?:the |his |her |their |its |our )?(?:plan|goal|target|budget|expectation|assignment)|than that|than (?:originally )?planned|(?:on top of|above|over|beyond|below|under|short of) (?:the |his |her |their |its |our )?(?:plan|goal|target|budget|expectation))'
_比詞 = {'more': 1, 'extra': 1, 'higher': 1, 'above': 1, 'over': 1, 'beyond': 1, 'fewer': -1, 'less': -1, 'lower': -1, 'below': -1, 'short': -1, 'under': -1}
_停字 = {'of', 'for', 'to', 'in', 'on', 'at', 'into', 'the', 'a', 'an', 'and', 'but', 'yet', 'were', 'was', 'are', 'is', 'be', 'that', 'which', 'this', 'with', 'by', 'from', 'than', 'his', 'her', 'their', 'its', 'our', 'along', 'across', 'inside', 'around'}

def _名頭們(s):
    out = set()
    for w in re.findall('[A-Za-z]+(?:-[A-Za-z]+)*', re.split('[.;,!?]', s)[0])[:3]:
        if w.lower() in _停字 or w.lower() in ('however', 'whereas', 'though', 'although', 'while', 'yet', 'but') or (re.fullmatch('[a-z]+ed', w.lower()) and len(out)):
            break
        out.add(_幹(w.lower()))
    return out
_拒記 = {}

def _拒(名, 因):
    _拒記[名] = 因
    return None

def 拒因們():
    return dict(_拒記)

def _數正規(q):
    if not _開('思考迴圈_數正規'):
        return q
    import 句子成分 as _句成
    import 吸附 as _吸
    q = _吸._數詞轉(_句成.複合數詞正規(q)[0])
    q = re.sub('(?<![\\d.,/])(\\d+(?:\\.\\d+)?) dozen\\b', lambda m: str(v) if (v := (F(m.group(1)) * 12)).denominator == 1 else m.group(0), q)

    def 連(m):
        v = _值(m.group(1))
        if v is None and re.search('(?i)hundred|thousand', m.group(1)):
            x = _句成.複合數詞正規(m.group(1).replace('-', ' '))[0]
            v = F(x) if re.fullmatch('\\d+', x) else None
        return f'{_串(v)}-{m.group(2)}' if v is not None and v.denominator == 1 else m.group(0)
    q = re.sub('(?i)\\b([a-z]+(?:-[a-z]+)?)-(second|minute|hour|day|week|month|year|page|mile|block|lap)\\b', 連, q)

    def 連百(m):
        x = _句成.複合數詞正規(m.group(1).replace('-', ' '))[0]
        return f'{x}-{m.group(2)}' if re.fullmatch('\\d+', x) else m.group(0)
    q = re.sub('(?i)\\b((?:one|two|three|four|five|six|seven|eight|nine)-(?:hundred|thousand)(?:-[a-z]+){0,2})-([a-z]+)\\b', 連百, q)
    q = re.sub('(?i)\\ba quarter past (\\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\\b', lambda m: f'{(m.group(1) if m.group(1).isdigit() else _值(m.group(1)))}:15', q)
    q = re.sub('(?i)\\bhalf past (\\d{1,2})\\b', '\\1:30', q)
    return q
_和介 = {'on', 'in', 'at', 'near', 'during', 'before', 'after', 'by', 'from', 'across', 'along', 'for', 'over', 'under', 'inside', 'outside', 'behind'}
_和停 = _和介 | {'and', 'each', 'but', 'yet', 'while', 'then', 'of', 'to', 'were', 'was', 'had', 'have', 'has'}

def _和項(本, x):
    pos, 名 = (x[1], None)
    for m in re.finditer("\\s+([A-Za-z'-]+)", 本[x[1]:]):
        if m.start() != pos - x[1] or m.group(1).lower() in _和停 or (名 is not None and len(本[x[1]:x[1] + m.end()].split()) > 3):
            break
        名, pos = (m.group(1).lower(), x[1] + m.end())
    return (名, pos)

def _組和(本, 組):
    數們 = _數(本)
    i = 0
    while i < len(數們) - 1:
        鏈 = [數們[i]]
        名0, _ = _和項(本, 數們[i])
        if 名0 is None:
            i += 1
            continue
        j = i
        while j < len(數們) - 1:
            名, 尾 = _和項(本, 數們[j])
            間 = 本[尾:數們[j + 1][0]]
            if not re.fullmatch('(?:\\s+(?:' + '|'.join(_和介) + ")(?:\\s+[A-Za-z'-]+){1,4}?)?(?:\\s+each)?(?:,?\\s+and|,)\\s+(?:another\\s+|then\\s+)?", 間):
                break
            名2, _ = _和項(本, 數們[j + 1])
            if 名2 is not None and _幹(名2) != _幹(名0) or (名 is not None and _幹(名) != _幹(名0)):
                break
            鏈.append(數們[j + 1])
            j += 1
        if len(鏈) >= 2:
            名末, 尾末 = _和項(本, 鏈[-1])
            v = sum((x[2] for x in 鏈), F(0))
            部 = []
            for x in 鏈:
                g = next((g for g in 組 if g[0] == '積' and g[2] == x[2]), None)
                if g is not None:
                    組.remove(g)
                部.append(g[:2] if g is not None else x[2])
            組.append(('加總', tuple(部), v, 名0))
            尾末 = 尾末 if 名末 else 鏈[-1][1]
            本 = 本[:鏈[0][0]] + f'{_串(v)} {名0}' + 本[尾末:]
            數們 = _數(本)
            i = 0
            continue
        i += 1
    return 本
_N = '(?:\\d+(?:\\.\\d+)?|[a-z]+)'
_介 = '(?:on|in|during|before|after|at|by|from)'

def _組量(本):
    組, 器, 旁 = ([], set(), [])
    _序 = {'one': 'first', 'two': 'second', 'three': 'third', 'four': 'fourth', 'five': 'fifth', 'six': 'sixth', 'seven': 'seventh', 'eight': 'eighth', 'nine': 'ninth', 'ten': 'tenth'}
    本 = re.sub('(?i)\\b(day|week|night|round|game|stage|leg) (one|two|three|four|five|six|seven|eight|nine|ten)\\b', lambda m: f'the {_序[m.group(2).lower()]} {m.group(1)}', 本)
    本 = re.sub('(?i)\\b(?:every single one|each one|every one)\\b', 'all of them', 本)

    def 值(w):
        return _值(w) if w else None

    def 積(m):
        a, b = (值(m.group('a')), 值(m.group('b')))
        if a is None or b is None or (m.groupdict().get('c2') and _幹(m.group('c2').lower()) not in {_幹(w) for w in m.group('c').lower().split()}):
            return m.group(0)
        組.append(('積', (a, b), a * b, m.group('u')))
        器.add(_幹(m.group('c').split()[-1].lower()))
        return f"{_串(a * b)} {m.group('u')}"
    本 = re.sub('\\b(?P<a>' + _N + ') (?P<c>[a-z]+(?: [a-z]+){0,2}?),? (?:with|holding|containing|of|that held|each with|each holding|each containing) (?P<b>' + _N + ') (?P<u>[a-z]+)(?: (?:in|on|per|inside) (?:each|every) (?P<c2>[a-z]+)| each\\b)', 積, 本)
    本 = re.sub('\\b(?P<a>' + _N + ') (?P<c>[a-z]+(?: [a-z]+)?), each (?:with|holding|containing|of) (?P<b>' + _N + ') (?P<u>[a-z]+)', 積, 本)

    def 期(m):
        a, b = (值(m.group('a')), 值(m.group('b')))
        t, t2 = (m.group('t').lower(), m.group('t2').lower())
        if a is None or b is None or (_幹(t) != _幹(t2) and _時單(t) != _時單(t2)):
            return m.group(0)
        組.append(('積', (a, b), a * b, m.group('u')))
        return f"{_串(a * b)} {m.group('u')}"
    for m in list(re.finditer('(?i)(?:,\\s*)?\\b(?:across|over|in|during|within) (?P<n>' + _N + ') (?P<t>[a-z]+)(?:,\\s*)?', 本)):
        if 值(m.group('n')) and re.search('(?i)\\b(?:those|these|the same) ' + re.escape(m.group('n')) + ' ' + re.escape(m.group('t')) + '\\b', 本[m.end():]):
            本 = 本[:m.start()] + (' ' if m.group(0).endswith(' ') or m.start() == 0 else ', ' if m.group(0).startswith(',') else ' ') + 本[m.end():]
            本 = 本.strip()
            本 = 本[:1].upper() + 本[1:]
            break
    本 = re.sub('\\b(?P<a>' + _N + ') (?P<u>[a-z]+)(?: of [a-z]+)? (?:every|each|per|a) (?P<t>[a-z]+),? (?:for|during|over|across) (?:those |these |the |the next |the same |all |all of the |a |an )?(?P<b>' + _N + ')(?:-| )(?:(?!(?:days?|weeks?|hours?|minutes?|months?|years?|mornings?|afternoons?|evenings?|nights?)\\b)[a-z]+ )?(?P<t2>[a-z]+)', 期, 本)
    mw = re.search('(?i)\\b(?:during|over|across|for|throughout) (?:a|an|the) (?P<n>\\d+)-(?P<t>[a-z]+)\\b', 本)
    if mw:
        率們 = [m for m in re.finditer('\\b(?P<a>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) (?:every|each|per|a) (?P<t>[a-z]+)\\b(?!,? (?:for|during|over|across) )', 本) if m.start() > mw.end() and _時單(m.group('t')) == _時單(mw.group('t'))]
        if len(率們) == 1:
            m, n = (率們[0], F(mw.group('n')))
            a = F(m.group('a'))
            組.append(('積', (a, n), a * n, m.group('u')))
            本 = 本[:m.start()] + f"{_串(a * n)} {m.group('u')}" + 本[m.end():]
            本 = 本[:mw.start('n')] + 本[mw.end('t') + 1:]
    本 = re.sub('(?i)\\b(?:a|an|the) (\\d+)-(page|mile|kilometer|lap|block|word)\\b', lambda m: f'{m.group(1)} {m.group(2)}s of the', 本)
    本 = _組和(本, 組)
    mt = re.search('(?i)\\b(?:bringing|brought|making|for) (?:the|a) (?:real|actual|final) total (?:to|of) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+)|\\bthe (?:real|actual|final) total (?:reached|was|came to|hit|rose to|grew to) (?P<n2>\\d+(?:\\.\\d+)?) (?P<u2>[a-z]+)', 本)
    if mt:
        u = _幹((mt.group('u') or mt.group('u2')).lower())
        句頭 = max(本.rfind('.', 0, mt.start()), 本.rfind(';', 0, mt.start())) + 1
        for x in reversed(_數(本[句頭:mt.start()])):
            後 = re.match('\\s*[a-z]+(?:\\s+[a-z]+)?', 本[句頭 + x[1]:])
            if 後 and u not in _名頭們(後.group(0)) and (not re.search('\\b(?:each|per|every)\\b', 本[句頭 + x[1]:mt.start()])):
                旁.append(本[句頭 + x[0]:句頭 + x[1]] + 後.group(0))
                本 = 本[:句頭 + x[0]] + 'some' + 本[句頭 + x[1]:]
        if 旁:
            本 = re.sub('(?i)\\b(?:bringing|brought|making|for) (?:the|a) (?:real|actual|final) total (?:to|of) ', 'and the actual total was ', 本)
    return (本, 組, 器, 旁)

def 計畫對實際(q):
    if not _開('思考迴圈_計畫實際'):
        return None
    q0 = _數正規(q)
    本d, 問d = _切(q0)
    md = re.search('(?i)\\b(?:Over|In|During|Across|For) (?:a |the |those |these )?(?P<n>\\d+) (?P<t>days?|weeks?|months?)\\b,?\\s*', 本d or '')
    if md and 問d and re.search('(?i)\\b(?:daily|per (?:day|week|month)|each (?:day|week|month)|a (?:day|week|month)|weekly|monthly)\\b', 問d) and (not re.search('(?i)\\beach (?:day|week|month)\\b|\\bper (?:day|week|month)\\b|\\bevery\\b', 本d)):
        n = F(md.group('n'))
        本2 = (本d[:md.start()] + 本d[md.end():]).strip()
        本2 = 本2[:1].upper() + 本2[1:]
        本2 = re.sub('(?i)\\b' + md.group('n') + '-(?:day|week|month) ', '', 本2)
        問2 = re.sub('(?i)\\s*\\b(?:daily|weekly|monthly|per (?:day|week|month)|each (?:day|week|month)|a (?:day|week|month))\\b', '', 問d)
        r = 計畫對實際(本2 + ' ' + 問2)
        if r and r.get('答') is not None and ((r.get('記') or {}).get('問') == '計'):
            v = r['答'] / n
            return {'答': v, '步': list(r.get('步') or []) + [f"Per {md.group('t').rstrip('s')}: {_串(r['答'])} ÷ {_串(n)} = {_串(v)}."], '工具': list(r.get('工具') or []) + ['平分（÷ 期數）'], '記': dict(r['記'], 問='計每', 期=n)}
    _拒記.pop('計畫對實際', None)
    q = _數正規(q)
    本, 問 = _切(q)
    if not 問:
        return None
    mi = re.match('(?i)^(.*?\\b(?:how (?:many|much)|what)\\b[^?]*?),?\\s+(?:if|given that)\\s+([^?]+)\\?\\s*$', 問)
    if mi and _數(mi.group(2)):
        本 = (本 + ' ' if 本 else '') + mi.group(2)[0].upper() + mi.group(2)[1:] + '.'
        問 = mi.group(1) + '?'
    問 = re.sub('(?i)\\bdid (\\w+) (?:originally|initially|first) (order|request|plan|budget)\\b', lambda m: f'had {m.group(1)} {m.group(2)}ed', 問)

    def _補單位(m):
        前 = re.findall('\\b\\d+(?:\\.\\d+)? (?:[a-z-]+ )?([a-z]+s)\\b', 本[:m.start()])
        if not 前:
            return m.group(0)
        u = 前[-1]
        return f"{m.group('a')} {u} {m.group('p1')} and {m.group('b')} {u} {m.group('p2')}"
    本 = re.sub('\\b(?P<a>\\d+(?:\\.\\d+)?) (?P<p1>(?:on|in|during) (?:the )?[A-Za-z]+(?: [a-z]+)?) and (?P<b>\\d+(?:\\.\\d+)?) (?P<p2>(?:on|in|during) (?:the )?[A-Za-z]+(?: [a-z]+)?)', _補單位, 本)
    問 = re.sub('\\b(\\d+)-(?:day|week|hour|minute|month|year) ', lambda m: '' if re.search('\\b' + m.group(1) + '\\b', 本) else m.group(0), 問)
    本 = re.sub('\\s+(?:so that (?:there )?(?:would be|will be|is|was|are|were) )?(?P<一>(?:one|a|an|1)\\s+)?(?:to|for)\\s+(?:[a-z]+\\s+){0,4}?(?:every|each)\\s+(?:single\\s+)?[a-z]+(?=[\\s,.;—]|$)', lambda m: '' if not re.search('\\d', m.group(0)[m.end('一') - m.start() if m.group('一') else 0:]) and (not re.search('\\b(?:second|minute|hour|day|week|month|year|morning|night)s?\\b', m.group(0), re.I)) else m.group(0), 本)
    q = 本 + ' ' + 問
    mq = re.search('\\bhow many ([a-z]+) ([a-z]+)\\b', 問, re.I)
    if mq and mq.group(2).lower() not in _停字 | {'did', 'does', 'do', 'were', 'was', 'are', 'is', 'had', 'have', 'has', 'will', 'would', 'could', 'can'} and (mq.group(1).lower() not in {'more', 'fewer', 'less', 'extra', 'total', 'additional', 'actual', 'other', 'remaining', 'whole', 'new', 'of', 'original', 'missing', 'unused', 'leftover', 'spare'}) and (not mq.group(1).lower().endswith('ed')) and (not re.search('\\b' + re.escape(mq.group(1)) + '\\b', 本, re.I)) and any((w.lower() not in _停字 and (not _值(w)) and (not w.isdigit()) and (w.lower() not in ('more', 'fewer', 'extra', 'the')) for w in re.findall('\\b([A-Za-z]+) ' + re.escape(mq.group(2)) + '\\b', 本, re.I))):
        return _拒('計畫對實際', f'問的 {mq.group(1)} {mq.group(2)} 題身沒有')
    if re.search('(?i)\\b(?:off by|differ(?:ed|s)? by|deviat(?:ed|es) by|was out by)\\b', 本) and (not re.search('(?i)\\bby how (?:many|much)\\b|\\bdifference\\b', 問)):
        return _拒('計畫對實際', '只說差了 K（off by），沒說多還是少')
    mp = re.match('(?i)^\\s*(?:Both\\s+)?(?P<們>[A-Z][a-z]+(?:,\\s+[A-Z][a-z]+)*,?\\s+and\\s+[A-Z][a-z]+)\\s+(?P<v>(?:plann?ed|aimed|intended|expected|hoped|wanted|budgeted)\\s+to\\s+[a-z]+(?:\\s+[a-z]+)?)\\s+(?P<n>\\d+(?:\\.\\d+)?)\\s+(?P<u>(?:[a-z-]+\\s+){0,2}?[a-z]+?)\\s+(?:apiece|each)\\b', 本)
    if mp:
        人數 = len(re.findall('[A-Z][a-z]+', mp['們']))
        本 = 本[:mp.start()] + f"{mp['們']} {mp['v']} {_串(F(mp['n']) * 人數)} {mp['u']} in total" + 本[mp.end():]
        q = 本 + ' ' + 問
    if re.search('(?i)\\b(?:plann?ed|aim(?:ed)?|intended|expected|hoped|wanted|budgeted)\\b[^.;]*?\\d+(?:\\.\\d+)?\\s+(?:[a-z-]+\\s+){0,2}?(?:apiece|each(?!\\s+(?:of\\s+the\\s+)?[a-z]+)|per (?:person|player|student|child|kid))\\b', 本) or re.search('(?i)^\\s*(?:Both|Each of)\\b[^.;]*\\b(?:plann?ed|aim(?:ed)?|intended|expected|hoped|wanted)\\b', 本):
        return _拒('計畫對實際', '計畫是每人一份（apiece／each／both），合計計畫要乘人數')
    本2, 組, 器, 旁 = _組量(本)
    像 = bool(_計標.search(本) or _被動計.search(本))

    def 卡(本x):
        if not 像:
            return None
        if _數(問) or re.search('\\beach\\b(?! one\\b| of them\\b)|\\bper\\b|\\bevery\\b(?! single one\\b| one\\b)', 本x + ' ' + 問, re.I):
            return _拒('計畫對實際', '題身／問句還有 each／per／every 或問句帶數：組量沒組起來的率')
        n = len(_數(本x))
        if n not in (1, 2):
            return _拒('計畫對實際', f'組量後還有 {n} 個數 {[_串(x[2]) for x in _數(本x)][:5]}：要剛好計畫＋實際')
        if len(_計標.findall(本x)) + len(_被動計.findall(本x)) > 1:
            return _拒('計畫對實際', '計畫標記不只一個')
        return _拒('計畫對實際', '實際量或差的方向讀不出（沒有轉折／實際標記／比較詞對上）')
    if 本2 == 本:
        return _計畫對實際本(q) or _目標差(本, 問) or _計畫反推(本, 問) or _兩段計畫(本, 問) or 卡(本)
    if 器:
        if re.search('(?i)\\b(?:one|a|each|every|the|that|this|first|last|some) (?:of the )?(?:' + '|'.join((re.escape(c) for c in 器)) + ')s?\\b', 本2[_組尾(本2, 組):]):
            return _拒('計畫對實際', '實際量掛在單一容器上（one crate held …），不是全部')
    r = _計畫對實際本(本2 + ' ' + 問)
    if not r:
        return _目標差(本, 問) or _計畫反推(本, 問) or 卡(本2)
    N, 實 = (r['記']['N'], r['記']['實'])
    計組 = next((g for g in 組 if g[2] == N), None)
    實組 = next((g for g in 組 if 實[0] == '量' and g[2] == 實[1] and (g is not 計組)), None)
    if len([g for g in 組 if g is 計組 or g is 實組]) != len(組):
        return _拒('計畫對實際', '組好的量對不上計畫或實際')

    def 式(g):
        return ' × '.join((_串(x) for x in g[1])) if g[0] == '積' else ' + '.join((f'({式(x)})' if isinstance(x, tuple) else _串(x) for x in g[1]))
    for g, 名 in ((計組, 'Planned'), (實組, 'Actual')):
        if g:
            r['步'].insert(0, f'{名}: {式(g)} = {_串(g[2])} {g[3]}.')
    if 旁:
        r['步'].insert(0, f"Side detail, not counted: {'; '.join(旁)}.")
    r['記'] = dict(r['記'], 計組=計組 and 計組[:2], 實組=實組 and 實組[:2])
    return r
_人詞 = {'guest', 'visitor', 'neighbor', 'neighbour', 'hiker', 'people', 'person', 'student', 'kid', 'child', 'fan', 'runner', 'player', 'member', 'attendee', 'parent', 'customer'}
_詞類快 = {}

def _同類物(甲, 乙):
    if not 甲 or not 乙 or 甲 & 乙:
        return bool(甲 and 乙 and 甲 & 乙)
    if not _詞類快:
        try:
            import json as _j
            _詞類快.update(_j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '知識庫', '名詞類別_WordNet.json'), encoding='utf-8')).get('詞', {}))
        except Exception:
            _詞類快['_壞'] = {}

    def 類(w):
        return _詞類快.get(w) or _詞類快.get(w + 's') or {}
    for a in 甲:
        for b in 乙:
            ia, ib = (類(a), 類(b))
            if (a in _人詞 or ia.get('類別') == '人') and (b in _人詞 or ib.get('類別') == '人'):
                return True
            if any((x.split('.')[0] == b for x in ia.get('is_a') or [])) or any((x.split('.')[0] == a for x in ib.get('is_a') or [])):
                return True
    return False
_反上 = 'exceed(?:ed|ing|s)?|beat(?:ing|s)?|surpass(?:ed|ing)?|topp(?:ed|ing)|went over|more than|heavier than|longer than|over|extra|beyond|on top of|additional|bonus'
_反下 = 'short(?: of)?|missed|missing|fewer than|less than|lighter than|below|under'
_反標 = '(?:goal|target|quota|budget|plan|order|count|expectation|number|amount|collection|total|yield|request|hope|intention|mark|wish|estimate)'

def _計畫反推(本, 問):
    if not re.search('(?i)\\b(?:goal|target|quota|budget|budgeted|plan|planned|ordered|wanted|expected|hoped|aimed|had set|originally set|requested|counted on|intended|estimated)\\b', 問) or re.search('(?i)\\bactual(?:ly)?\\b|\\bhow many (?:more|fewer|less)\\b|\\bdifference\\b', 問):
        return None
    數們 = _數(本)
    if len(數們) != 2 or _數(問):
        return None
    m計比 = re.search('(?i)\\b(?:requested|ordered|planned(?: on| for)?|wanted|expected|hoped for|asked for|budgeted(?: for)?|counted on)\\s+(?:only\\s+|just\\s+)?\\$?(?P<k>\\d+(?:\\.\\d+)?)\\s+(?:[a-z-]+\\s+){0,2}?(?P<d>more|fewer|less)\\b[^.?!]*?\\bthan\\b', 本)
    if m計比 and len([x for x in 數們 if x[2] == F(m計比['k'])]) == 1:
        K = next((x for x in 數們 if x[2] == F(m計比['k'])))
        A = next((x for x in 數們 if x is not K))
        號 = 1 if m計比['d'].lower() == 'more' else -1
        v = A[2] + 號 * K[2]
        if v <= 0:
            return _拒('計畫對實際', '計畫算出不是正數')
        return {'答': v, '步': [f"Actual = {_串(A[2])}; the plan was {_串(K[2])} {m計比['d'].lower()} than that.", f"Plan = {_串(A[2])} {('+' if 號 > 0 else '−')} {_串(K[2])} = {_串(v)}."], '工具': ['計畫（不進帳，只當基準）', '反推（計畫＝實際 ± 差）'], '記': {'N': None, '單': 'item', '實': ('量', A[2]), '差': -號 * K[2], '問': '計'}}
    候 = []
    for x in 數們:
        前 = 本[max(0, x[0] - 50):x[0]]
        後 = 本[x[1]:x[1] + 50]
        m後 = re.match('(?i)\\s+(?:[a-z-]+\\s+){0,3}?(?P<w>more|fewer|less|short|heavier|lighter|longer|shorter|over|under|above|below|extra|bonus|additional|surplus|spare)\\b(?P<t>\\s+(?:than|of|the|his|her|their|its|our)\\b)?', 後)
        m前 = re.search('(?i)\\b(?P<w>exceed(?:ed|ing|s)?|beat(?:ing|s)?|surpass(?:ed|ing)?|topp(?:ed|ing)|went over|overshot|outdid|fell short|falling short|came up short|short|missed|missing|came in under|came in over|was over|was under)\\b[^.;]*?\\bby\\s+(?:only\\s+|just\\s+)?\\$?$', 前)
        if m後 and m後['w'].lower() in ('over', 'under') and re.match('(?i)\\s+(?:the |a |an |this |that |its |his |her )?(?:[a-z]+ )?(?:season|year|week|month|day|weekend|summer|winter|spring|fall|autumn|term|semester|holiday|break|course|period|span|night|morning|afternoon|evening|hours?|days?|weeks?|months?|years?)\\b', 後[m後.end():]):
            m後 = None
        if m前 or m後:
            強 = bool(m前) or bool(m後 and (m後['t'] or m後['w'].lower() == 'short'))
            候.append((x, 強, m前, m後))
    強們 = [c for c in 候 if c[1]]
    選 = 強們 if 強們 else 候
    if len(選) != 1:
        return _拒('計畫對實際', '只給實際和差、問計畫，但哪個數是差讀不出')
    K, _, m前, m後 = 選[0]
    詞 = (m前['w'] if m前 else m後['w']).lower()
    上 = bool(re.match('exceed|beat|surpass|topp|went over|overshot|outdid|came in over|was over|more|heavier|longer|over|above|extra|bonus|additional|surplus|spare', 詞))
    下 = bool(re.match('fell short|falling short|came up short|short|missed|missing|came in under|was under|fewer|less|lighter|shorter|under|below', 詞))
    if 上 == 下:
        return _拒('計畫對實際', '只給實際和差、問計畫，但差的方向讀不出')
    A = next((x for x in 數們 if x is not K))
    if not re.search('(?i)\\b' + _反標 + '\\b|\\b(?:had |originally )?(?:planned|ordered|wanted|expected|budgeted|requested|set|counted on|hoped|aimed|intended)\\b', 本):
        return None
    v = A[2] - K[2] if 上 else A[2] + K[2]
    if v <= 0:
        return _拒('計畫對實際', '計畫算出不是正數')
    步 = [f"Actual = {_串(A[2])}; it was {_串(K[2])} {('over' if 上 else 'under')} the plan.", f"Plan = {_串(A[2])} {('−' if 上 else '+')} {_串(K[2])} = {_串(v)}."]
    return {'答': v, '步': 步, '工具': ['計畫（不進帳，只當基準）', '反推（計畫＝實際 ∓ 差）'], '記': {'N': None, '單': 'item', '實': ('量', A[2]), '差': K[2] if 上 else -K[2], '問': '計'}}

def _兩段計畫(本, 問):
    if not re.search('(?i)\\b(?:total|altogether|in all|combined|both|together)\\b', 問) or not re.search('(?i)\\bhow many\\b|\\bwhat (?:was|is) the total\\b', 問):
        return None
    段們 = [x.strip(' ,;') for x in re.split('(?i),?\\s+(?:while|whereas)\\s+|;\\s+', 本) if x.strip(' ,;')]
    if len(段們) < 2 or any((len(_數(x)) != 2 for x in 段們)):
        return None
    記們, 實們 = ([], [])
    for x in 段們:
        mo = re.search('(?i)\\bhow many ((?:[a-z-]+ ){0,3}?[a-z]+?s)\\b|\\btotal number of ((?:[a-z-]+ ){0,3}?[a-z]+?s)\\b', 問)
        問2 = f"How many {((mo.group(1) or mo.group(2)).split()[-1] if mo else 'items')} did they actually get?"
        r = _計畫對實際本(x.rstrip('.') + '. ' + 問2) or _目標差(x.rstrip('.') + '.', 問2)
        if not r or not r.get('記') or r['記'].get('問') != '實' or (r['記']['實'] is None):
            return None
        記 = r['記']
        實 = 記['實'][1] if 記['實'][0] == '量' else 記['N'] + 記['實'][1] if 記['實'][0] == '差' else 記['N'] * 記['實'][1]
        記們.append(記)
        實們.append(實)
    v = sum(實們, F(0))
    return {'答': v, '步': [f"Part {i + 1}: planned {_串(m['N'])}, actually {_串(a)}." for i, (m, a) in enumerate(zip(記們, 實們))] + [f"Total actual = {' + '.join((_串(a) for a in 實們))} = {_串(v)}."], '工具': ['計畫（不進帳，只當基準）', '比較（實際＝計畫 ± 差）', '合計'], '記': {'段們': 記們, '問': '合', 'N': None, '單': 記們[0]['單'], '實': None}}

def _目標記(N, 計單, 差, 其餘, 問):
    單 = sorted(計單)[0] if isinstance(計單, (set, frozenset, list)) and 計單 else 計單 or 'item'
    if 差 is not None:
        return {'N': N, '單': 單, '實': ('差', 差[1] * 差[0][2]), '問': 問}
    部 = [x[2] for x in 其餘]
    if not 部:
        return None
    return {'N': N, '單': 單, '實': ('量', sum(部, F(0))), '實組': ('加', 部) if len(部) > 1 else None, '問': 問}

def _目標差(本, 問):
    if not _開('思考迴圈_目標差'):
        return None
    if re.search('%|\\bpercent\\b|\\beach\\b', 本 + ' ' + 問, re.I) or _數(問):
        return None
    樣 = ['\\b(?:goal|target|budget|quota|request) of (?:about |only )?\\$?(?P<n>\\d+)', '\\b(?P<n>\\d+)-(?P<u>[a-z]+) (?:goal|target|budget|quota)\\b', '\\b(?:expected|expecting|aimed|aiming|hoped|hoping|planned|planning|promised|promising|intended|meant)\\s+(?:for\\s+[^,.;]{0,30}?\\s+)?to\\s+(?:[a-z]+\\s+){1,2}?\\$?(?P<n>\\d+)', '\\b(?:expected|anticipated)\\s+\\$?(?P<n>\\d+)', '\\b(?:had\\s+)?(?:requested|asked for)\\s+\\$?(?P<n>\\d+)', '\\b(?:goal|target|plan|aim|quota|budget)\\s+(?:was|is|had been)\\s+(?:to\\s+(?:[a-z]+\\s+){1,2}?)?(?:about |only |exactly )?\\$?(?P<n>\\d+)', '\\b(?:wanted|was supposed|were supposed|set out|had set out)\\s+to\\s+(?:[a-z]+\\s+){1,2}?\\$?(?P<n>\\d+)', '\\b(?:hoped|hoping|aimed|aiming)\\s+for\\s+(?:about\\s+)?\\$?(?P<n>\\d+)', "\\b(?:the|a|an)\\s+\\$?(?P<n>\\d+)\\s+(?:[a-z]+\\s+){0,3}?(?:that|which)?\\s*(?:[A-Za-z'.]+\\s+){0,4}?(?:had\\s+)?(?:originally\\s+|quietly\\s+|carefully\\s+)?(?:requested|ordered|asked for|expected(?: to [a-z]+)?|planned(?: to [a-z]+)?)\\b", '\\$?(?P<n>\\d+)\\s+(?:[a-z-]+\\s+){0,3}?(?:had been|has been|was|were)\\s+(?:originally\\s+)?(?:budgeted|planned|requested|expected|allotted|set aside)\\b', '\\b(?:counted on|counting on)\\s+(?:about\\s+)?\\$?(?P<n>\\d+)', '\\b(?:goal|target|quota) of\\s+[a-z]+ing\\s+(?:about\\s+)?\\$?(?P<n>\\d+)']
    if re.search('(?i)\\b(?:extra|beyond|short|missed|fewer|exceed\\w*|on top of|original order)\\b', 本 + ' ' + 問):
        樣.append('\\b(?:had\\s+)?(?:originally\\s+)?ordered\\s+\\$?(?P<n>\\d+)')
    計們 = []
    for p in 樣:
        for m in re.finditer(p, 本, re.I):
            計們.append(m)
    位們 = {m.start('n') for m in 計們}
    if len(位們) != 1:
        return None
    m計 = next((m for m in 計們 if m.start('n') in 位們))
    N = F(m計.group('n'))
    計位 = {m計.start('n')}
    計單 = {_幹(m計.group('u'))} if m計.groupdict().get('u') else _名頭們(本[m計.end('n'):m計.end('n') + 40]) if not re.match('\\s*dollars?\\b', 本[m計.end('n'):]) and '$' not in 本[max(0, m計.start('n') - 1):m計.start('n')] else {'dollar'}
    後 = 本[m計.end('n'):]
    mp = re.match('\\s+(?:[a-z]+\\s+){0,2}?(?:rows?|boxes|bags|stacks|groups|packs) of (\\d+)\\s+((?:[a-z]+\\s+){0,2}[a-z]+)', 後, re.I) or re.match('\\s+((?:[a-z]+\\s+){0,2}?[a-z]+)\\s+(?:every|each|per|a)\\s+(?:week|day|month|hour|minute)\\s+for\\s+(\\d+)\\s+(?:weeks|days|months|hours|minutes)\\b', 後, re.I)
    步 = []
    if mp:
        a, b = (mp.group(1), mp.group(2)) if mp.group(1)[:1].isdigit() else (mp.group(2), mp.group(1))
        M = F(a)
        步.append(f'Planned: {_串(N)} × {_串(M)} = {_串(N * M)}.')
        計位.add(m計.end('n') + mp.start(1 if mp.group(1)[:1].isdigit() else 2))
        計單 = _名頭們(b) if not re.search('dollar', b, re.I) else {'dollar'}
        N = N * M
    數們 = [x for x in _數(本) if x[0] not in 計位 and (not any((x[0] == p for p in 計位)))]
    數們 = [x for x in 數們 if not re.search('\\b(?:those|these|the)\\s+$', 本[max(0, x[0] - 7):x[0]], re.I) or not re.match('\\s*(?:weeks|days|months|hours|minutes)\\b', 本[x[1]:])]
    數們 = [x for x in 數們 if not (str(x[3]).lower() in ('one', 'a', '1') and re.match('\\s+(?:[a-z]+\\s+){0,2}?(?:containing|holding|filled with|with)\\b', 本[x[1]:], re.I))]
    if re.search('\\bthan\\b[^?]*\\bplan\\w*[^?]*\\b(?:did|does|do)\\s+[^?]*\\b(?!have\\b|own\\b|hold\\b)[a-z]+\\s*\\?*\\s*$', 問, re.I):
        數們 = [x for x in 數們 if not re.search('(?:^|[.;!?]\\s*)(?:[A-Z][a-z]+|He|She|They|(?:The|His|Her) [a-z]+)\\s+(?:already\\s+)?(?:had|has|have|owned|owns)\\s+(?:only\\s+)?\\$?$', 本[:x[0]])]
        if not 數們:
            return None
    差 = None
    for x in 數們:
        後x = re.split('[.;—!?]', 本[x[1]:])[0]
        標的 = '(?:(?:the|that|this|their|his|her|its|our|my)\\s+(?:[a-z-]+\\s+){0,2}?)?(?:\\d+-[a-z]+\\s+)?(?:goal|target|budget|plan|expectation|request|quota|order|intention|estimate|projection|count|mark)\\b'
        標的2 = '|the\\s+' + re.escape(m計.group('n')) + '\\b|(?:what\\s+)?(?:he|she|they|it|[A-Z][a-z]+)\\s+(?:had\\s+)?(?:originally\\s+)?(?:expected|planned|requested|hoped|budgeted|ordered|asked for)'
        if re.match('\\s+(?:[a-z]+\\s+){0,2}?short of\\s+(?:' + 標的 + 標的2 + ')', 後x, re.I):
            差 = (x, -1)
        elif re.search('\\b(?:fell|falling|fall|falls|came|coming|come)?\\s*(?:up\\s+)?(?:short of|missed|missing|came in under|was under)\\s+(?:' + 標的 + 標的2 + ')[^.;]{0,30}\\bby\\s+(?:only\\s+|just\\s+)?\\$?$', 本[max(0, x[0] - 80):x[0]], re.I):
            差 = (x, -1)
        elif re.search('\\b(?:exceed(?:ed|s|ing)?|surpass(?:ed|ing)?|beat(?:ing)?|topped|went over|was over)\\s+(?:' + 標的 + 標的2 + ')[^.;]{0,30}\\bby\\s+\\$?$', 本[max(0, x[0] - 80):x[0]], re.I):
            差 = (x, 1)
        elif re.match('\\s+(?:[a-z]+\\s+){0,4}?(?:more|extra|fewer|less)\\b', 後x, re.I) and re.search('\\bthan\\s+(?:' + 標的 + 標的2 + ')', 後x, re.I):
            差 = (x, 1 if re.match('\\s+(?:[a-z]+\\s+){0,4}?(?:more|extra)\\b', 後x, re.I) else -1)
        elif re.match('\\s+(?:[a-z-]+,?\\s+){0,5}?(?:beyond|over|above|past|on top of|in addition to)\\s+(?:' + 標的 + 標的2 + ')', 後x, re.I) and (not re.match('\\s+(?:[a-z-]+\\s+){0,3}?(?:fewer|less)\\b', 後x, re.I)):
            差 = (x, 1)
        elif re.match('\\s+(?:[a-z-]+\\s+){0,2}?(?:extra|additional|more|surplus|bonus|spare)\\b', 後x, re.I) and re.search('(?:\\b(?:on top of|in addition to|beyond|besides|apart from)\\s+(?:' + 標的 + 標的2 + ')[^.;?!]*|,?\\s*\\bplus\\s+)$', 本[max(0, x[0] - 120):x[0]], re.I) and (m計.start('n') < x[0]):
            差 = (x, 1)
    其餘 = [x for x in 數們 if 差 is None or x is not 差[0]]
    if 差 is None and len(其餘) == 1 and (re.match('\\s+(?:[a-z-]+\\s+){0,2}?(?:extra|additional|surplus|bonus|spare)\\b|\\s+(?:[a-z-]+,?\\s+){0,3}?(?:beyond|on top of|in addition to)\\b', 本[其餘[0][1]:], re.I) or re.search('(?i)\\b(?:exceed\\w*|beat\\w*|surpass\\w*|short|missed|over|under)\\b[^.;]{0,60}\\bby\\s+$', 本[max(0, 其餘[0][0] - 90):其餘[0][0]]) or re.search('\\bplus\\s+$', 本[max(0, 其餘[0][0] - 8):其餘[0][0]], re.I)):
        return _拒('計畫對實際', f'{_串(其餘[0][2])} 寫成多出來的量，但接不到目標，問總量還是差額判不清')
    for x in 其餘:
        if re.match('\\s+(?:[a-z]+\\s+){0,4}?(?:more|fewer|less|extra)\\b', 本[x[1]:], re.I) and re.search('\\bthan\\b', re.split('[.;—!?]', 本[x[1]:])[0], re.I):
            return _拒('計畫對實際', f'{_串(x[2])} 是比較差（… than …），比較對象讀不出')
        名 = {'dollar'} if x[4] or re.match('\\s*dollars?\\b', 本[x[1]:]) else set() if re.match('\\s+(?:more\\s+)?(?:[a-z]+ed|came|went|showed up|ran|swam|rode)\\b', 本[x[1]:], re.I) else _名頭們(本[x[1]:x[1] + 40])
        if 名 and (not _同類物(名, 計單)) and (not re.match('\\s+more\\b', 本[x[1]:], re.I)):
            return _拒('計畫對實際', f'實際的數 {_串(x[2])} 的物跟目標不同')
    問限 = re.search('\\b(?:on|in|during)\\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|the (?:first|second|last) [a-z]+)\\b', 問, re.I)
    if 差 is not None:
        A = N + 差[1] * 差[0][2]
        步.append(f"Actual = {_串(N)} {('+' if 差[1] > 0 else '−')} {_串(差[0][2])} = {_串(A)}.")
        if 其餘:
            if not 問限:
                return _拒('計畫對實際', '差寫明了、又有別的部分量，問句卻沒問哪一部分')
            S = sum((x[2] for x in 其餘), F(0))
            v = A - S
            步.append(f'The asked part = {_串(A)} − {_串(S)} = {_串(v)}.')
            return {'答': v, '步': 步, '工具': ['計畫（不進帳，只當基準）', '比較（實際＝目標 ± 差）', '部分＝全部 − 其餘'], '記': None} if v > 0 else None
    else:
        if 問限:
            return None
        A = sum((x[2] for x in 其餘), F(0))
        步.append(f"Actual = {' + '.join((_串(x[2]) for x in 其餘))} = {_串(A)}." if len(其餘) > 1 else f'Actual = {_串(A)}.')
    mu = re.search('\\bhow (?:many|much)\\s+((?:[a-z-]+\\s+){0,2}[a-z-]+)', 問, re.I)
    if mu and (not re.match('(?:more|fewer|less|extra)\\b', mu.group(1), re.I)):
        問名 = {'dollar'} if re.search('\\bdollars?\\b|\\bmoney\\b', mu.group(1), re.I) else _名頭們(mu.group(1))
        if 問名 and (not _同類物(問名, 計單)):
            return _拒('計畫對實際', f'問的物 {mu.group(1)} 跟目標的物不同')
    if re.search('\\bby how (?:many|much)\\b|\\bhow (?:many|much)\\s+(?:[a-z]+\\s+){0,2}?(?:more|fewer|less|extra|below|under|above|over|beyond|short)\\b|\\bexceed|\\bfall short|\\bfell short|\\bmiss\\b|\\bremain\\b.*\\bunder\\b', 問, re.I):
        上 = re.search('\\b(?:more|extra|exceed\\w*|above|over|beyond|surpass\\w*)\\b', 問, re.I)
        下 = re.search('\\b(?:fewer|less|below|under|short|miss\\w*)\\b', 問, re.I)
        if 上 and (not 下) and (A <= N) or (下 and (not 上) and (A >= N)) or A == N:
            return _拒('計畫對實際', '問差的方向跟實際對不上')
        v = abs(A - N)
        步.append(f'Difference = |{_串(A)} − {_串(N)}| = {_串(v)}.')
        return {'答': v, '步': ['The goal is a plan, not something that happened: ' + _串(N) + '.'] + 步, '工具': ['計畫（不進帳，只當基準）', '比較（實際 vs 目標）'], '記': _目標記(N, 計單, 差, 其餘, '差')}
    if re.search('\\bhow (?:many|much)\\b', 問, re.I) and (差 is not None or re.search('\\bactual(?:ly)?\\b|\\bin total\\b|\\baltogether\\b|\\bin all\\b', 問, re.I)):
        return {'答': A, '步': ['The goal is a plan, not something that happened: ' + _串(N) + '.'] + 步, '工具': ['計畫（不進帳，只當基準）', '比較（實際＝目標 ± 差）'], '記': _目標記(N, 計單, 差, 其餘, '實')}
    return None

def _組尾(本, 組):
    if not 組:
        return 0
    s = f'{_串(組[-1][2])} {組[-1][3]}'
    i = 本.find(s)
    return i + len(s) if i >= 0 else 0

def _計畫對實際本(q):
    if not _開('思考迴圈_計畫實際'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or re.search('%|\\bpercent\\b|\\beach\\b(?! one\\b| of them\\b)|\\bper\\b|\\bevery\\b(?! single one\\b| one\\b)', q, re.I):
        return None
    全數 = _數(本)
    if len(全數) not in (1, 2):
        return None
    mr = re.search("(?P<k>\\d+(?:\\.\\d+)?)\\s+(?P<d>more|fewer|less|extra)\\s+(?P<x>(?:[a-z]+\\s+){0,2}?[a-z]+)\\s+than\\s+the\\s+(?P<n>\\d+(?:\\.\\d+)?)\\s+(?:[a-z]+\\s+){0,2}?(?:that|which)\\s+(?:[a-z']+\\s+){0,4}?(?:had\\s+)?(?:originally\\s+)?(?:requested|asked for|ordered|wanted|planned(?: on| for)?|expected|budgeted(?: for)?|reserved|booked)\\b", 本, re.I)
    if mr and len(全數) == 2 and _開('思考迴圈_計畫關係子句'):
        N, K = (F(mr.group('n')), F(mr.group('k')))
        號 = 1 if mr.group('d').lower() in ('more', 'extra') else -1
        A = N + 號 * K
        if A < 0:
            return None
        if re.search('\\bhow (?:many|much)\\s+(?:[a-z]+\\s+){0,2}?(?:more|fewer|less|extra)\\b|\\bby how\\b|\\bdifference\\b', 問, re.I):
            return None
        if not re.search('\\bhow (?:many|much)\\b', 問, re.I) or not _名頭們(mr.group('x')) & _名頭們(問[問.lower().find('how'):][:40]):
            return None
        return {'答': A, '步': [f'Requested (a plan, not what happened): {_串(N)}.', f"Actual = {_串(N)} {('+' if 號 > 0 else '−')} {_串(K)} = {_串(A)}."], '工具': ['計畫（不進帳，只當基準）', '比較（實際＝計畫 ± 差／倍）'], '記': {'N': N, '單': sorted(_名頭們(mr.group('x')))[0], '實': ('差', A - N), '問': '實'}}
    ms = list(_計標.finditer(本))
    被 = list(_被動計.finditer(本))
    if len(ms) + len(被) == 0:
        return None
    計 = None
    if 被 and len(被) == 1:
        前數 = [x for x in 全數 if x[1] <= 被[0].start() and (not re.search('[.;!?]', 本[x[1]:被[0].start()]))]
        if len(前數) == 1:
            計 = (前數[0], 被[0].end(), re.search('to\\s+be\\s+([a-z]+)', 被[0].group(0), re.I).group(1))
    if 計 is None:
        if len(ms) != 1:
            return None
        m = ms[0]
        mn = re.match('(?:\\s+[a-z]+){0,4}?\\s+(?:a total of\\s+|about\\s+|only\\s+|for\\s+)?\\$?(?P<n>\\d+(?:\\.\\d+)?)', 本[m.end():], re.I)
        x0 = mn and next((x for x in 全數 if x[0] == m.end() + mn.start('n') or x[0] == m.end() + mn.start('n') - 1), None)
        前同 = [x for x in 全數 if x[1] <= m.start() and (not re.search('[.;,!?]', 本[x[1]:m.start()]))]
        if 前同 and len(前同) == 1 and (x0 is None or re.search('[.;,!?]', 本[m.end():x0[0]])) and re.search('\\b(?:the|those|these)\\s+\\$?$', 本[max(0, 前同[0][0] - 7):前同[0][0]], re.I):
            x0 = 前同[0]
        if x0 is None:
            return None
        計 = (x0, x0[1], m.groupdict().get('v') or '')
    xN, 計尾, 計動 = 計
    N = xN[2]
    計單們 = {'dollar'} if xN[4] or re.match('\\s*dollars?\\b', 本[xN[1]:], re.I) else _名頭們(本[xN[1]:xN[1] + 40])
    if not 計單們:
        return None
    計動 = (計動 or '').lower()
    if 計動 in ('be', 'have', 'get', 'spend'):
        計動 = ''
    實記, 說, A = (None, '', None)
    if len(全數) == 2:
        x = next((y for y in 全數 if y is not xN))
        片 = 本[x[1]:x[1] + 70]
        mk = re.match('\\s*(?:(?P<u1>[a-z]+(?:\\s+[a-z]+)?)\\s+)?(?P<k>more|fewer|less|extra|higher|lower|above|below|beyond|over|short|under)\\b', 片)
        前 = 本[計尾:x[0]] if x[0] > 計尾 else 本[max(0, x[0] - 60):x[0]]
        補 = re.match('\\s*(?:[a-z]+\\s+){0,3}?(?:were|was|are|is|remained|stayed)\\s+(?:left\\s+)?(?:un[a-z]+ed|not\\s+[a-z]+(?:ed|en))\\b|\\s*(?:[a-z]+\\s+){0,3}?(?:were|was)\\s+left\\s+out\\b', 片, re.I)
        _標的 = '(?:(?:the |that |this |his |her |their |its |our |my )?(?:[a-z]+ ){0,2}?(?:plan|goal|target|budget|quota|mark|estimate|expectation|intention|count|order|request|hope|projection)s?|it|that|this)'
        錯過 = re.search('\\b(?P<k>missed|fell short of|exceeded|beat|surpassed|topped|overshot|went over|came in under|came in over|was over|was under)\\s+' + _標的 + '\\s+by\\s+(?:only\\s+|just\\s+)?\\$?$', 前, re.I) if x[0] > 計尾 else None
        if 錯過 is None and x[0] > 計尾:
            錯過 = re.search('\\b(?P<k>fell short|came up short|was short|ended up short)\\s+by\\s+(?:only\\s+|just\\s+)?\\$?$', 前, re.I)
        疊 = re.match('\\s*(?:[a-z]+\\s+){0,3}?(?:on top of|in addition to|beyond|over and above)\\s+' + _標的 + '\\b', 片, re.I)
        if 錯過 or 疊:
            號 = 1 if 疊 or re.search('exceed|beat|surpass|topped|overshot|\\bover\\b', 錯過.group('k'), re.I) else -1
            單 = _名頭們(片[:30])
            if 單 and (not 單 & 計單們) and (not ('dollar' in 計單們 and (x[4] or 'dollar' in 單))):
                return None
            A = N + 號 * x[2]
            實記 = ('差', A - N)
            說 = f"Actual = plan {('+' if 號 > 0 else '−')} {_串(x[2])} = {_串(N)} {('+' if 號 > 0 else '−')} {_串(x[2])} = {_串(A)}."
        elif mk:
            尾 = 片[mk.end():]
            回 = re.match('[^.;?]{0,30}?' + _計回, 尾, re.I) or re.match('\\s*' + _計回, 片[mk.start('k'):], re.I)
            if not 回 and (not re.search('\\b(?:ended up|wound up|in the end|actually|instead|only|turned out|but|yet)\\b', 前 + ' ' + 尾[:30], re.I)) and (not (x[0] > 計尾 and re.match('(?i)\\s*(?:in addition to|on top of|besides)\\b', 本[:xN[0]]))):
                return None
            if re.search('\\bthan\\b', 尾[:40], re.I) and (not 回):
                return None
            單 = (mk.group('u1') or '').split()
            if 單 and (not set((_幹(w.lower()) for w in 單)) & 計單們) and (not ('dollar' in 計單們 and 單[-1].lower().startswith('dollar'))) and (單[-1].lower() not in ('than', 'bars', 'pages')) and (_幹(單[-1].lower()) not in 計單們):
                return None
            號 = _比詞[mk.group('k').lower()]
            A = N + 號 * x[2]
            實記 = ('差', A - N)
            說 = f"Actual = plan {('+' if 號 > 0 else '−')} {_串(x[2])} = {_串(N)} {('+' if 號 > 0 else '−')} {_串(x[2])} = {_串(A)}."
        elif 補 and x[0] > 計尾:
            if not _名頭們(片[:30]) & 計單們:
                return None
            A = N - x[2]
            實記 = ('差', -x[2])
            說 = f'{_串(x[2])} of the planned {_串(N)} did not happen: actual = {_串(N)} − {_串(x[2])} = {_串(A)}.'
        elif re.search(_實標, 前, re.I) or re.search(_實標, 本[max(0, x[0] - 30):x[1] + 30], re.I) or (x[0] < xN[0] and re.search('\\b(?:originally|had (?:originally )?(?:planned|called for|expected|budgeted|hoped|aimed))\\b', 本[max(0, xN[0] - 70):xN[0]], re.I)) or (x[0] > 計尾 and ('.' in 前 or re.search('\\b(?:and|but|then)\\s+(?:(?:he|she|they|it|we|I)\\s+)?(?:only\\s+|just\\s+)?[a-z]+\\s+(?:only\\s+|just\\s+)?\\$?$', 前, re.I)) and re.search('\\b(?:[a-z]{3,}ed|read|ran|rode|swam|sold|made|ate|drove|wrote|built|grew|got|did|spent|took|gave|threw|caught)\\s+(?:only\\s+|just\\s+)?$', 前, re.I)) or (計動 and re.search('\\b(?:' + _動形(計動) + ')\\b', 前, re.I) and (not re.search('\\b(?:will|would|can|could|should|to)\\s+(?:[a-z]+\\s+)?$', 前, re.I))):
            mu = re.match('\\s*([a-z]+)', 本[x[1]:])
            錢x = bool(x[4]) or bool(mu and mu.group(1).lower().startswith('dollar'))
            if 錢x != ('dollar' in 計單們):
                return None
            if not 錢x and mu and (not re.fullmatch('[a-z]{3,}ed|came|went|did|were|was|got|ran|swam', mu.group(1).lower())) and (not _名頭們(本[x[1]:x[1] + 40]) & 計單們):
                return None
            if re.search('\\b(?:more|fewer|less|extra|another|each|every|times|higher|lower)\\b', 本[x[1]:x[1] + 25], re.I) or re.search('(?i)\\bby\\s+(?:only\\s+|just\\s+)?\\$?$', 本[max(0, x[0] - 12):x[0]]):
                return None
            A = x[2]
            實記 = ('量', A)
            說 = f'The actual amount is written out: {_串(A)}.'
        else:
            return None
    else:
        後 = 本[計尾:]
        mr = re.search('\\b(?P<k>half|twice|double|triple|three times|a third|one third|a quarter)\\b(?:\\s+(?:as\\s+(?:many|much)|of\\s+(?:that|what|the plan|it)|that(?: many| much| amount)?|the (?:planned|expected) (?:amount|number)))', 後, re.I)
        if not mr or not re.search(_實標 + '|\\b[a-z]{3,}ed\\b|\\b(?:got|made|sold|read|ran|did|won|ate|bought|built|grew|caught|wrote|drew|swam|rode|took|gave|spent|found)\\b', 後[:mr.start()] + ' ' + 後[mr.end():mr.end() + 40], re.I):
            return None
        k = {'half': F(1, 2), 'twice': F(2), 'double': F(2), 'triple': F(3), 'three times': F(3), 'a third': F(1, 3), 'one third': F(1, 3), 'a quarter': F(1, 4)}[mr.group('k').lower()]
        A = N * k
        實記 = ('倍', k)
        說 = f"Actual = {mr.group('k')} of the plan = {_串(k)} × {_串(N)} = {_串(A)}."
    計單 = sorted(計單們)[-1] if len(計單們) == 1 else next(iter(sorted(計單們, key=len, reverse=True)))
    if A < 0 or ('dollar' not in 計單們 and A.denominator != 1):
        return None
    差問 = re.search("\\bhow (?:many|much)\\s+(?:[a-z]+\\s+){0,2}?(?P<w>more|fewer|less)\\b|\\bfall short\\b|\\bfell short\\b|\\bshort of\\b|\\bby how (?:many|much)\\b|\\bdifference\\b|\\b(?:exceed(?:ed)?|beat|surpass(?:ed)?|beyond|over (?:the|his|her|their) (?:plan|goal|budget|target))\\b|\\bleft out\\b|\\bmissing\\b|\\bnot (?:[a-z]+ed)\\b|\\b(?:below|under|above) (?:the |his |her |their |its |our )?(?:[a-z']+ ){0,3}?(?:plan|goal|target|budget|checklist|estimate|quota)\\b", 問, re.I)
    剩問 = re.search('\\b(?:still )?(?:need|needs|have to|has to|must)\\b[^?]*\\b(?:reach|meet|hit|achieve|make|get to)\\b[^?]*\\b(?:goal|target|plan|quota)\\b|\\bstill (?:need|needs|have to|has to)\\b', 問, re.I)
    預剩 = re.search('\\bhow much (?:money )?(?:of|from) (?:the |his |her |their |its |our |my )?(?:[a-z]+ )?budget\\b[^?]*\\bleft\\b|\\bleft (?:in|from) (?:the |his |her |their |its |our |my )?(?:[a-z]+ )?budget\\b', 問, re.I) if 'dollar' in 計單們 else None
    if 剩問 and (not 差問 or (差問.groupdict().get('w') or '').lower() == 'more') or 預剩:
        if A >= N:
            return None
        差問 = None
        剩問 = 剩問 or 預剩
        v = N - A
        步 = [f"{('Budget' if 預剩 else 'Goal')}: {_串(N)} (a plan, not what happened yet).", 說.replace('actual amount', 'amount spent' if 預剩 else 'amount so far'), f"{('Left in the budget' if 預剩 else 'Still needed')} = {_串(N)} − {_串(A)} = {_串(v)}."]
    elif 差問:
        w = (差問.groupdict().get('w') or '').lower()
        if w == 'more' and A <= N or (w in ('fewer', 'less') and A >= N) or (re.search('short|left out|missing|\\bnot\\b|below|under', 差問.group(0), re.I) and A >= N) or (re.search('exceed|beat|surpass|beyond|\\bover\\b|above', 差問.group(0), re.I) and A <= N):
            return None
        if not re.search('\\b(?:than|plan|planned|expected|expectation|intended|hoped|budget|goal|target|aim|supposed|meant|assigned|scheduled|checklist|estimated|estimate|quota)\\b', 問, re.I) and (not re.search('short of|exceed|beat|surpass', 差問.group(0), re.I)):
            return None
        v = abs(A - N)
        步 = [f'Planned: {_串(N)} (a plan, not what happened).', 說, f'Difference = |{_串(A)} − {_串(N)}| = {_串(v)}.']
    else:
        if re.search('\\b(?:plan|planned|plans|intend|intended|expect|expected|hope|hoped|supposed|budget|budgeted|meant|want|wanted|going to|in all|total|altogether|together|left|remain)\\b', 問, re.I):
            return None
        if not re.search('\\bhow (?:many|much)\\b[^?]*(?:\\b(?:did|does|do|was|were|is|are|has|have|had)\\b|\\bended up\\b|\\b[a-z]{3,}ed\\b)', 問, re.I):
            return None
        mq = re.search('\\bhow many\\s+((?:[a-z]+\\s+){0,2}[a-z]+)', 問, re.I)
        if mq and (not set((_幹(w.lower()) for w in mq.group(1).split())) & 計單們) and (not ('dollar' in 計單們 and 'dollar' in mq.group(1).lower())):
            return None
        v = A
        步 = [f'Planned: {_串(N)} (a plan, not what happened).', 說]
    if v <= 0:
        return None
    return {'答': v, '步': 步, '工具': ['計畫（不進帳，只當基準）', '比較（實際＝計畫 ± 差／倍）'], '記': {'N': N, '單': 計單, '實': 實記, '問': '差' if 差問 or (剩問 and v == N - A and (A < N)) else '實'}}
_液 = '(?:liters?|litres?|gallons?|milliliters?|ml|cups?|quarts?|pints?)'
_進詞 = re.compile('\\b(?:flows? in(?:to)?|pours? in(?:to)?|poured in(?:to)?|pouring in(?:to)?|fills?|filled|adds?|added|adding|comes? in|enters?|pumped in(?:to)?|pumps? in(?:to)?|pumping in(?:to)?|runs? in(?:to)?|drips?|dripped|dripping|into (?:a|an|the) (?:cup|glass|jar|box|bowl|bottle|pot|can)|in(?:to)? the (?:tank|pool|tub|bucket|barrel)|gets?|receives?|from (?:a|the) (?:pipe|tap|hose|faucet)|earns?|earned|earning|saves?|saved|loaded onto|strung onto|onto|drops? into|dropped into|folds?|folded|makes?|made|bakes?|baked|collects?|collected|stacks?|stacked|grows?|grew|growing|rises?|rose|rising|climbs?|climbed|increases?|increased|delivers?|delivered|brings? in|brought in|arrives?|arrived|turn(?:s|ed)? out|churn(?:s|ed)? out|produc(?:es?|ed)|gain(?:s|ed)?|(?:were|was) (?:donated|dropped off|brought in|restocked)|(?:pour|pump|let|flow|carri|carry|bring|brought|ran|run|feed|fed|piped|pipe)[a-z]* (?:[a-z]+ )?in(?= at\\b| from\\b|,|\\.)|(?:per|every|each|an?) (?:second|minute|hour|day|week)\\s+in(?:to)?\\b|blow(?:s|n)? in\\b|ascend(?:s|ed|ing)?|(?:raise|raised|raises) the level|welcomes?|welcomed|fed onto|fed into|feeds? (?:in|into|onto)|carri(?:ed|es) (?:\\w+ )?(?:in|into|under)|carry (?:in|into)|pushe[sd]? (?:\\w+ )?into|into (?:a|an|the|that|its|his|her|their)\\b)\\b', re.I)
_出詞 = re.compile('\\b(?:(?:donated|given|sent|shipped|mailed|lent|handed) to (?:the|a|an|his|her|their|its|[A-Z][a-z]+)\\b|flows? out|drains?|drained|leaks?|leaked|leaking|empties|emptied|pumped out|pumps? out|pumping out|runs? out|out of the (?:tank|pool|tub|bucket|barrel)|evaporates?|removes?|removed|outlet|draining|loses?|lost|through (?:a|the) (?:leak|drain|hole)|lets? out|gives? out|gave out|giving out|hands? out|handed out|melts?|melted|melting|uses?|used|using|ladled out|ladles? out|sells?|sold|eats?|ate|eaten|spends?|spent|takes? out|took out|burns?(?: down)?|burned|burning|shrinks?|shrank|decreases?|decreased|sinks?|sank|spreads?|spread|spreading|ships? out|shipped(?: out)?|sends? out|sent out|(?:pour|pours|poured|pouring|flowed|gush(?:es|ed|ing)?|spill(?:s|ed|ing)?)(?: \\w+)? out|leak out|picked up|picks? up|transferred out|transfers? out|hauled out|hauls? out|carried away|carries away|borrowed|(?:scoop|dip|draw|drawn|spoon|siphon|ladle)(?:s|ed|ped|ping)? out\\b|descend(?:s|ed|ing)?|downward|(?:lower|lowered|lowers) the level|(?:customers|shoppers|buyers|visitors|guests|diners|patrons|readers|fans|hikers|campers|kids|children|students|people|passengers|tourists|players|workers|members|campers|runners|athletes)\\s+(?:[a-z]+\\s+){0,2}?(?:bought|buy|buys|purchased|purchase|purchases|took|take|takes|grabbed|grab|grabs|picked up|pick up|picks up|checked out|check out|borrowed|carried off|ate|eat|eats)|(?:took|takes|take|grabbed|removed) [^.,;]{0,30}?\\bfrom (?:the|that|this|its|his|her|their)\\b|(?:per|every|each|an?) (?:second|minute|hour|day|week)\\s+(?:out|away|off)\\b|[a-z]+(?:ed|pt|wn) out\\b(?! of the (?:truck|van|car|box|bag|oven)s?\\b)|(?:drinks?|drank|drunk|drinking) (?:it |them )?(?:down|up)?|load(?:s|ed|ing)?(?: [a-z]+){0,3} (?:onto|into) (?:the |waiting |delivery |departing |outgoing )*(?:trucks?|vans?|ships?|trains?|lorr(?:y|ies)|boats?|planes?))\\b', re.I)
_流單 = '(?:liters?|litres?|gallons?|milliliters?|millilitres?|ml|cups?|quarts?|pints?|ounces?|cubic (?:meters?|feet|centimeters?)|kilograms?|kg|pounds?|tons?|grams?)'
_分 = {'second': F(1, 60), 'minute': F(1), 'hour': F(60), 'day': F(1440), 'week': F(10080), 'month': F(43200), 'year': F(525600)}
_時字 = '(?:seconds?|minutes?|hours?|days?|weeks?|weekdays?|mornings?|afternoons?|evenings?|nights?|months?|years?)'
_日族 = {'weekday': 'day', 'morning': 'day', 'afternoon': 'day', 'evening': 'day', 'night': 'day', 'daily': 'day', 'nightly': 'day', 'hourly': 'hour', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year', 'annually': 'year'}
_週日 = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']

def _時單(w):
    w = w.lower().rstrip('s') if w.lower() not in ('hours', 'days') else w.lower()[:-1]
    return _日族.get(w, w)

def _向(s):
    mp = re.search('\\b(?:were|was|are|is|being|get|got)\\s+[a-z]+(?:ed|en)\\b[^.;]*?\\band\\s+(?:then\\s+)?(?=[a-z]+(?:ed|en)\\b)', s, re.I)
    if mp:
        r = _向(s[mp.end():])
        if r:
            return r
    a, b = (next((m for m in 詞.finditer(s) if not m[0][0].isupper()), None) for 詞 in (_進詞, _出詞))
    if a and (not b or a.start() < b.start()):
        return '入'
    return '出' if b else None
_名停 = {'of', 'per', 'each', 'every', 'a', 'an', 'into', 'onto', 'in', 'on', 'to', 'are', 'is', 'were', 'was', 'the', 'from', 'at', 'by', 'and', 'that', 'which', 'while', 'before', 'after', 'until', 'during', 'when', 'tall', 'high', 'deep', 'long', 'had', 'has', 'have', 'already', 'been', 'will', 'would', 'for', 'with', 'under', 'through', 'out', 'up', 'down', 'daily', 'hourly', 'weekly', 'nightly'}

def _鐘(h, mi, ap):
    h = int(h) % 12 + (12 if (ap or '').lower().startswith('p') else 0)
    return F(h * 60 + int(mi or 0))

def _時長們(s):
    出 = []
    for m in re.finditer('\\b(?:from|between)\\s+(\\d{1,2})(?::(\\d{2}))?\\s*([ap]\\.?m\\.?)?\\s+(?:to|and|until|till)\\s+(\\d{1,2})(?::(\\d{2}))?\\s*([ap]\\.?m\\.?)?', s, re.I):
        a, b = (_鐘(m.group(1), m.group(2), m.group(3) or m.group(6)), _鐘(m.group(4), m.group(5), m.group(6)))
        if b <= a and (not m.group(6)) and (b + 720 > a):
            b += 720
        if b <= a:
            return None
        出.append((b - a, m.start(), m.end()))
    for m in re.finditer('(?i)\\bfrom (' + '|'.join(_週日) + ') (?:through|to|until|thru) (' + '|'.join(_週日) + ')\\b', s):
        d = _週日.index(m.group(2).lower()) - _週日.index(m.group(1).lower()) + 1
        if d > 0:
            出.append((d * _分['day'], m.start(), m.end()))
    for m in re.finditer('\\b(?:for(?: all)?|after|in|within|over(?: the course of)?|during|throughout|at the end of|by the end of|once|when(?=\\s+the\\b)|before(?=\\s+(?:those|these)\\b))\\s+(?:those\\s+|these\\s+|the\\s+(?:next\\s+|first\\s+|following\\s+)?|next\\s+)?(?:(?P<n>\\d+(?:\\.\\d+)?)\\s+(?:(?!(?:a|an|per|each|every|of|the|more|extra)\\b)[a-z]+\\s+){0,2}?|(?P<a>an?|one)(?:\\s+full|\\s+whole)?\\s+|(?P<h>half an?)\\s+)(?P<t>' + _時字 + ')\\b(?!\\s+' + _時字 + '\\b)|\\b(?P<n2>\\d+(?:\\.\\d+)?)-(?P<t2>second|minute|hour|day|week)\\b', s, re.I):
        if any((a <= m.start() < b for _, a, b in 出)):
            continue
        if m.group('n2'):
            n, t = (F(m.group('n2')), m.group('t2'))
        else:
            n, t = (F(m.group('n')) if m.group('n') else F(1, 2) if m.group('h') else F(1), m.group('t'))
        出.append((n * _分[_時單(t)], m.start(), m.end()))
    return 出

def _流名(s):
    out = set()
    for w in re.findall('[A-Za-z]+', re.split('[.;,!?]', s)[0])[:5]:
        if w.lower() in _名停:
            break
        out.add(_幹(w.lower()))
    return out

def 進出水(q):
    if not _開('思考迴圈_進出水'):
        return None
    _拒記.pop('進出水', None)
    q = _數正規(q)
    q = re.sub('\\b([ap])\\.m\\.(?=\\s+[A-Z])', '\\1m.', q, flags=re.I)
    本, 問 = _切(re.sub('\\b([ap])\\.m\\.', '\\1m', q, flags=re.I))
    像 = bool(re.search('\\b(?:per|every|each|a|an)\\s+(?:single\\s+)?(?:second|minute|hour|day|week|weekday|morning|afternoon|evening|night)\\b|\\b(?:daily|hourly|weekly|nightly)\\b|\\brate\\b', q, re.I))
    if not 問 or re.search('%|\\bpercent|\\bcapacity\\b|\\bfull\\b(?!\\s+(?:day|week|hour|minute)s?\\b)', 本, re.I):
        return _拒('進出水', '有百分比／容量／滿（不是定速流動）') if 像 else None
    if re.search('\\bdozens?\\b', 本, re.I):
        return _拒('進出水', 'a dozen 沒換成數') if 像 else None
    m前 = re.match('(?i)^(.+?),\\s+(how (?:many|much)\\b.*)$', 問)
    if m前 and re.search('\\d', m前.group(1)):
        本, 問 = (f'{本} {m前.group(1)}.', m前.group(2)[0].upper() + m前.group(2)[1:])
    本 = re.sub('(?i)\\b(from|at|until|till|by) noon\\b', '\\1 12:00 pm', re.sub('(?i)\\b(from|at|until|till|by) midnight\\b', '\\1 12:00 am', 本))
    問 = re.sub('(?i)\\b(at|by) noon\\b', '\\1 12:00 pm', 問)
    _時T = '(?P<t>second|minute|hour|day|week|weekday|morning|afternoon|evening|night|month|year)'
    率們 = list(re.finditer("(?P<r>\\d+(?:\\.\\d+)?)\\s+(?P<np>(?:[a-z'-]+\\s+){0,3}?[a-z'-]+)(?P<mid>(?:\\s+(?!(?:per|every|each|daily|hourly|weekly|nightly|monthly|yearly|annually)\\b)(?!(?:a|an)\\s+(?:single\\s+|full\\s+|new\\s+)?(?:second|minute|hour|day|week|weekday|morning|afternoon|evening|night|month|year)\\b)[a-z'-]+){0,8}?)\\s+(?:(?:per|a|an|each|every)\\s+(?:single\\s+|full\\s+|new\\s+)?" + _時T + '\\b|(?P<adv>daily|hourly|weekly|nightly|monthly|yearly|annually)\\b)', 本, re.I))
    率們 += [m for m in re.finditer('\\b(?:every|each|per)\\s+' + _時T + "\\b(?:(?:\\s+[A-Za-z]+){0,4}?\\s*,?|[^.;?!]{0,30}?,)\\s*(?:[A-Za-z']+\\s+){0,4}?(?P<r>\\d+(?:\\.\\d+)?)(?!\\s+" + _時字 + "\\b)\\s+(?P<np>(?:[a-z'-]+\\s+){0,3}[a-z'-]+)", 本, re.I) if not any((m.start() <= x.start() < m.end() or x.start() <= m.start() < x.end() for x in 率們))]
    率們.sort(key=lambda m: m.start())
    if not 率們 or len(率們) > 2:
        return _拒('進出水', f'率句（N 物 per／every 時間）找到 {len(率們)} 個，要 1～2 個') if 像 else None

    def 率單(m):
        return _時單(m.groupdict().get('adv') or m.group('t'))
    for 段 in re.split('[.;,]|\\b(?:while|and|but|whereas)\\b', 本):
        if not re.search('\\d', 段) and (_進詞.search(段) or _出詞.search(段)) and re.search('\\b(?:more|some|additional|extra|also|too|another|rate|pace|speed|steadily)\\b', 段, re.I) and (not re.search("\\b(?:empty|empties|no|not|none|nothing|never)\\b|n't\\b", 段, re.I)):
            return _拒('進出水', f'另一道流沒給量：{段.strip()[:60]}')
    t單 = 率單(率們[0])
    if any((率單(m) != t單 for m in 率們)):
        return _拒('進出水', '兩個率的時間單位不同')
    率名們 = [_流名(本[m.start('np'):m.start('np') + 60]) for m in 率們]
    if any((not x for x in 率名們)):
        return _拒('進出水', '率的物讀不出')
    率位 = {m.start('r') for m in 率們}
    長們 = _時長們(本)
    問長 = _時長們(問)
    if 長們 is None or 問長 is None:
        return _拒('進出水', '鐘點區間倒過來')
    時位 = [(a, b) for _, a, b in 長們]
    起們 = [x for x in _數(本) if x[0] not in 率位 and (not any((a <= x[0] < b for a, b in 時位))) and (not re.match(':\\d', 本[x[1]:x[1] + 3])) and (not re.search('\\d:$', 本[max(0, x[0] - 2):x[0]])) and (not re.match("\\s*o'?clock\\b", 本[x[1]:x[1] + 10], re.I))]
    if len(起們) == 1:
        起名 = {'dollar'} if 起們[0][4] else _流名(本[起們[0][1]:起們[0][1] + 40])
        if not all((n & 起名 or ('dollar' in 起名 and 'dollar' in n) for n in 率名們)):
            return _拒('進出水', f'率的物 {sorted(率名們[0])} 跟起始量 {sorted(起名)} 不是同一個名詞')
        前 = 本[max(0, 起們[0][0] - 40):起們[0][0]]
        近 = 本[max(0, 起們[0][0] - 22):起們[0][0]]
        if re.search('\\bholds?\\b|\\bcan hold\\b|\\bcapacity\\b', 近, re.I) and (not re.search('\\balready\\b', 近, re.I)) and (not re.match('\\s*(?:[a-z]+\\s+){0,2}?(?:of\\s+[a-z]+\\s+)?(?:right\\s+)?now\\b', 本[起們[0][1]:], re.I)):
            return _拒('進出水', 'holds N 可能是容量不是起始量')
        if not re.search('\\b(?:has|had|have|contains?|contained|already|starts? (?:out )?with|started (?:out )?with|began(?: [A-Z][a-z]+)? with|begins with|beginning with|starting with|held|with)\\b', 近, re.I) and (_出詞.search(前) or _進詞.search(前)):
            return _拒('進出水', '唯一剩下的數前面是進出動詞，不像起始量')
        句頭 = max(本.rfind('.', 0, 起們[0][0]), 本.rfind('!', 0, 起們[0][0])) + 1
        if 起們[0][0] > 率們[0].start() and re.search('(?i)\\bnow\\b', 本[句頭:起們[0][0]]):
            return _拒('進出水', '唯一剩下的數在率句之後、寫 now＝結束量，不是起始量')
        V = 起們[0][2]
        u = sorted(起名)[0] if len(起名) == 1 else next(iter(率名們[0] & 起名), sorted(起名)[0])
    elif not 起們 and re.search("(?<!not )(?<!n't )\\b(?:an? |the )?empty\\b|\\bstarts? (?:out )?empty\\b", 本, re.I) and (not re.search("\\bnot\\s+(?:\\w+\\s+)?empty\\b|n't\\s+empty\\b|\\bnon-?empty\\b", 本, re.I)):
        V = F(0)
        u = sorted(率名們[0])[0]
    else:
        return _拒('進出水', f'起始量要剛好 1 個（率、時長以外的數有 {len(起們)} 個：{[_串(x[2]) for x in 起們][:4]}）')
    if not 長們 and (not 問長):
        b鐘 = re.findall('\\b(?:at|by)\\s+(\\d{1,2})(?::(\\d{2}))?\\s*([ap]m)\\b', 本, re.I)
        q鐘 = re.findall('\\b(?:at|by)\\s+(\\d{1,2})(?::(\\d{2}))?\\s*([ap]m)\\b', 問, re.I)
        if b鐘 and len(q鐘) == 1:
            d = _鐘(*q鐘[0]) - min((_鐘(*x) for x in b鐘))
            if d <= 0:
                return _拒('進出水', '起訖鐘點倒過來')
            問長 = [(d, 0, 0)]
    淨 = F(0)
    流記 = []
    步 = [f'It starts with {_串(V)} {u}s.']
    上 = 0
    for m in 率們:
        a = max([本.rfind('.', 0, m.start()), 本.rfind(',', 0, m.start()), 本.rfind(';', 0, m.start()), 上] + [本.rfind(w, 0, m.start()) + len(w) - 1 for w in (' and ', ' while ', ' but ', ' whereas ', ' yet ') if 本.rfind(w, 0, m.start()) >= 0])
        上 = m.end()
        前 = 本[max(0, a):m.start()]
        向 = _向(前)
        if 向 is None and m.start('r') > m.start():
            向 = _向(本[m.start():m.start('r')])
        if 向 is None:
            mm = re.match('[^.,;]*?(?=\\band\\b(?!\\s+(?:then\\s+)?[a-z]+ed\\b)|\\b(?:while|whereas|but)\\b|[.,;]|$)', 本[m.end():])
            後 = 本[m.start('np'):m.end()] + ' ' + (mm.group(0) if mm else '')
            向 = _向(後)
            if 向 is None and re.match('\\s*,', 本[m.end():]):
                mm2 = re.match('\\s*,\\s*([^.;!?]*)', 本[m.end():])
                向 = _向(mm2.group(1)) if mm2 and (not re.search('\\d', mm2.group(1)[:40])) else None
            if 向 is None and re.search('\\b(?:purchased|bought|took|grabbed|picked)\\b', 前, re.I) and re.search('\\bfrom (?:the|that|this|its|his|her|their)\\b', 後, re.I):
                向 = '出'
        if 向 is None:
            return _拒('進出水', f"率 {m.group('r')} 讀不出是進還是出（動詞不在表上）：{前.strip()[-50:]}")
        進 = 向 == '入'
        r = F(m.group('r'))
        淨 += r if 進 else -r
        流記.append((r, '入' if 進 else '出'))
        步.append(f"{('In' if 進 else 'Out')}: {_串(r)} {u}s per {t單}.")
    if len(率們) == 2:
        步.append(f'Net change = {_串(淨)} {u}s per {t單}.')
    問數 = [x for x in _數(問) if not any((a <= x[0] < b for _, a, b in 問長)) and (not re.match(':\\d', 問[x[1]:x[1] + 3])) and (not re.search('\\d:$', 問[max(0, x[0] - 2):x[0]]))]
    問鐘 = re.search('\\b(?:at|by)\\s+\\d{1,2}(?::\\d{2})?\\s*[ap]\\.?m\\.?', 問, re.I)
    長全 = 長們 + 問長
    if 問數 or len({x[0] for x in 長全}) > 1:
        return _拒('進出水', f'時長不只一段（{sorted({_串(x[0]) for x in 長全})} 分鐘）或問句另有數')
    if 長全:
        高問 = re.search("\\bhow (?:tall|high|deep)\\b|\\bwhat (?:is|was|will be|would be) (?:the |its |his |her |their )?(?:[a-z]+'s )?(?:[a-z]+ )?(?:height|depth|length)\\b|\\bhow many (?:centimeters|centimetres|meters|metres|inches|feet|millimeters|cm|mm|m) (?:tall|high|deep|long)\\b", 問, re.I)
        高問 = 高問 or re.search("\\bwhat (?:is|was|will be|would be) (?:the |its )?(?:[a-z]+'s )?(?:final |total |ending |remaining )?(?:[a-z]+ )?(?:height|level)\\b", 問, re.I)
        if 高問 and (not re.search('\\b(?:tall|high|deep|height|depth|long|length|level|above|centimeters?|millimeters?|inches|feet|meters?)\\b', 本, re.I)):
            return _拒('進出水', '問高度但題身沒說高度')
        量問 = re.search('\\bwhat (?:is|was|will be|would be) the (?:final |total |ending |remaining )?(?:[a-z]+ )?(?:weight|amount|volume|quantity|mass)\\b', 問, re.I)
        if not (re.search('\\bhow (?:much|many)\\b', 問, re.I) or 高問 or 量問) or re.search('\\b(?:more|less|fewer|than|each|per|flow(?:ed|s)? (?:in|out)|leak(?:ed|s)?|drain(?:ed|s)?|lose|lost|add(?:ed)?|pump(?:ed)?)\\b', 問, re.I):
            return _拒('進出水', '問句問流了多少／比較，不是結束量')
        if not re.search("\\b(?:in|inside|on)\\s+(?:the|her|his|their|a|an|[A-Z][a-z]+'s)\\b|\\bleft\\b|\\bremains?\\b|\\bremaining\\b|\\bremained\\b|\\b(?:have|has|contain|contains|hold|holds)\\b|\\bnow\\b|\\bthen\\b|\\bthere\\b|\\bstill\\b|\\bstays?\\b|\\bin total\\b|\\b(?:filled|fill|fills|sat|sit|sitting|stood|standing|occupied|occupy|rested|resting|lay|lying|piled|stayed|contained|held)\\b", 問, re.I) and (not 問鐘) and (not 高問) and (not 量問):
            return _拒('進出水', f'問句讀不出問持有／結束時的量：{問[:70]}')
        mu = re.search('\\bhow many\\s+((?:[a-z]+\\s+){0,2}[a-z]+)', 問, re.I)
        if mu and (not _流名(mu.group(1)) & ({u} | 率名們[0])) and (not ('dollar' in _流名(mu.group(1)) | {u} and re.search('dollar', mu.group(1), re.I))):
            return _拒('進出水', f'問的物 {mu.group(1)} 跟流的物 {u} 不同')
        if re.search('\\bhow much (?:money|cash)\\b', 問, re.I) and u != 'dollar':
            return _拒('進出水', '問錢但流的不是錢')
        t = 長全[0][0] / _分[t單]
        v = V + 淨 * t
        步.append(f"After {_串(t)} {t單}s: {_串(V)} {('+' if 淨 >= 0 else '−')} {_串(abs(淨))} × {_串(t)} = {_串(v)} {u}s.")
        記 = {'型': '末', 'V': V, '流': 流記, '時': t, 'u': u, 't': t單}
    elif re.search('\\b(?:empty|run dry|be emptied)\\b', 問, re.I) and re.search('\\bhow (?:long|many (?:minutes|hours|seconds))\\b', 問, re.I):
        if 淨 >= 0 or t單 not in _時:
            return None
        mq = re.search('\\bhow many (minutes|hours|seconds)\\b', 問, re.I)
        問時 = mq.group(1).lower().rstrip('s') if mq else t單
        v = V / -淨 * _時[t單] / _時[問時]
        記 = {'型': '空', 'V': V, '流': 流記, '換': F(_時[t單]) / F(_時[問時]), 'u': u, 't': t單}
        步.append(f'Time to empty = {_串(V)} ÷ {_串(-淨)} = {_串(V / -淨)} {t單}s' + (f' = {_串(v)} {問時}s.' if 問時 != t單 else '.'))
    else:
        return _拒('進出水', '沒有時長（for N T／鐘點區間／問句 after N T），也不是問多久流空')
    if v < 0 or not _有限(v):
        return _拒('進出水', f'結束量算出負數或無限小數（{_串(v)}）')
    return {'答': v, '步': 步, '工具': ['進出水（淨率＝進－出）'], '記': 記}
_百減 = re.compile('(?P<p>\\d+(?:\\.\\d+)?)%\\s+(?:discount|off|decrease|reduction|markdown|cut)\\b|\\b(?:discount|reduction|markdown) of (?P<p2>\\d+(?:\\.\\d+)?)%|\\b(?:decreases?|decreased|reduces?|reduced|lowers?|lowered|drops?|dropped|falls?|fell|cuts?|marked down|discounted)\\s+(?:it\\s+)?by\\s+(?P<p3>\\d+(?:\\.\\d+)?)%', re.I)
_百增 = re.compile('(?P<p>\\d+(?:\\.\\d+)?)%\\s+(?:increase|markup|rise|raise|(?:sales\\s+)?tax)\\b|\\b(?:increase|markup|tax|raise) of (?P<p2>\\d+(?:\\.\\d+)?)%|\\b(?:increases?|increased|raises?|raised|rises?|rose|goes up|went up|marked up|grows?|grew)\\s+(?:it\\s+)?by\\s+(?P<p3>\\d+(?:\\.\\d+)?)%', re.I)
_費 = re.compile('\\b(?:(?:shipping|delivery|service|handling|installation|additional|extra)\\s+)+(?:fee|charge|cost)s?\\s+(?:of|is|was|costs?)\\s+(?P<d>\\$)?(?P<f>\\d+(?:\\.\\d+)?)(?(d)|\\s+dollars?)|\\b(?:plus|additional|extra|an additional|an extra)\\s+(?P<d2>\\$)?(?P<f2>\\d+(?:\\.\\d+)?)(?(d2)|\\s+dollars?)\\s+(?:for\\s+)?(?:shipping|delivery|fee|charge|handling)', re.I)
_券 = re.compile('\\b(?:coupon|voucher|rebate|gift card)\\s+(?:for|of|worth)\\s+(?P<d>\\$)?(?P<f>\\d+(?:\\.\\d+)?)(?(d)|\\s+dollars?)|(?P<d2>\\$)?(?P<f2>\\d+(?:\\.\\d+)?)(?(d2)|\\s+dollars?)\\s+(?:off\\b|coupon)', re.I)
_費2 = re.compile('\\b(?:pays?|paid|paying)\\s+(?:an?\\s+)?(?:additional\\s+|extra\\s+|another\\s+)?(?P<d3>\\$)?(?P<f3>\\d+(?:\\.\\d+)?)(?(d3)|\\s+dollars?)\\s+(?:for|in)\\s+(?:the\\s+)?(?:shipping|delivery|handling|installation|service|setup|assembly)(?:\\s+(?:fees?|charges?|costs?))?\\b|(?P<d4>\\$)?(?P<f4>\\d+(?:\\.\\d+)?)(?(d4)|\\s+dollars?)\\s+(?:shipping|delivery|handling|installation|service|setup|assembly)\\s+(?:fee|charge|cost)s?\\b', re.I)

def 百分鏈(q):
    if not _開('思考迴圈_百分鏈'):
        return None
    本, 問 = _切(__import__('英文讀解_倒裝').正規(q))
    if not 問 or _數(問):
        return None
    if not re.search('\\b(?:final|new|pay|paid|cost now|costs? now|price now|total|now cost|end up paying|after)\\b', 問, re.I) or re.search('\\b(?:original|before|save|saved|discount|less|more|percent|how much did .* (?:increase|decrease)|profit|change)\\b', 問, re.I):
        return None
    mb = re.search('\\b(?:costs?|cost|priced at|price (?:is|was|of)|sells? for|sold for|is|was|for)\\s+(?P<d>\\$)?(?P<p>\\d+(?:\\.\\d+)?)(?(d)|\\s+dollars?)', 本, re.I)
    if not mb or re.search('\\b(?:dozens?|half|pairs?|several|some|a few|each|per)\\b', q, re.I):
        return None
    mi = re.search('\\b(?:a|an|one|the price of a|the price of an)\\s+([a-z]+)\\b', 本[:mb.start()], re.I)
    if mi and re.search('\\b' + re.escape(_複(_幹(mi.group(1)))) + '\\b', 問, re.I):
        return None
    P = F(mb.group('p'))
    操 = []
    for pat, 種 in ((_百減, '減'), (_百增, '增'), (_費, '費'), (_券, '券')) + (((_費2, '費'),) if _開('思考迴圈_費說法') else ()):
        for m in pat.finditer(本):
            if mb.start('p') - 1 <= m.start() < mb.end():
                continue
            g = next((x for x in (m.groupdict().get(k) for k in ('p', 'p2', 'p3', 'f', 'f2', 'f3', 'f4')) if x))
            gk = next((k for k in ('p', 'p2', 'p3', 'f', 'f2', 'f3', 'f4') if m.groupdict().get(k)))
            if pat is _費2 and any((o[4] == m.start(gk) for o in 操)):
                continue
            操.append((m.start(), 種, F(g), m.group(0), m.start(gk)))
    操.sort()
    if len(_數(本)) != 1 + len(操) or len({o[0] for o in 操}) != len(操) or (not 操):
        return None
    v = P
    步 = [f'Start with {_串(P)} dollars.']
    for _, 種, x, s, _p in 操:
        舊 = v
        if 種 == '減':
            v = v * (100 - x) / 100
            步.append(f'{_串(x)}% less: {_串(舊)} × {_串(100 - x)}% = {_串(v)}.')
        elif 種 == '增':
            v = v * (100 + x) / 100
            步.append(f'{_串(x)}% more: {_串(舊)} × {_串(100 + x)}% = {_串(v)}.')
        elif 種 == '費':
            v = v + x
            步.append(f'Plus the fee: {_串(舊)} + {_串(x)} = {_串(v)}.')
        else:
            v = v - x
            步.append(f'Minus the coupon: {_串(舊)} − {_串(x)} = {_串(v)}.')
    if v <= 0 or (v * 100).denominator != 1:
        return None
    記 = {'P': P, '操': [(種, x) for _, 種, x, _s, _p in 操]}
    return {'答': v, '步': 步, '工具': ['百分鏈（照文序：×(1±p)、＋費、－券）'], '記': 記}
_工人 = '(?:workers?|people|persons?|men|women|machines?|painters?|builders?|pumps?|robots?|printers?|employees?|chefs?|cooks?|bakers?|farmers?|students?|friends?|hoses?|taps?|tractors?)'

def 工作率(q):
    if not _開('思考迴圈_工作率'):
        return None
    本, 問 = _切(__import__('英文讀解_倒裝').正規(q))
    if not 問:
        return None
    m1 = re.search('\\b(?P<n>\\w+)\\s+(?P<w>' + _工人 + ')\\s+(?:can\\s+|could\\s+)?(?P<v>[a-z]+)\\s+(?P<q>\\w+)\\s+(?P<x>[a-z]+(?:\\s+[a-z]+)?)\\s+in\\s+(?P<t>\\w+)\\s+(?P<tu>hours?|days?|minutes?|weeks?)\\b', 本, re.I)
    if not m1:
        return None
    N1, Q1, T1 = (_值(m1.group('n')), _值(m1.group('q')), _值(m1.group('t')))
    if None in (N1, Q1, T1) or len(_數(本)) != 3:
        return None
    w = _幹(m1.group('w'))
    tu = m1.group('tu').lower().rstrip('s')
    物 = _幹(m1.group('x').split()[-1])
    問數 = _數(問)
    if len(問數) != 2:
        return None
    m2 = re.search('\\bhow many\\s+(?P<x>[a-z]+(?:\\s+[a-z]+)?)\\s+(?:can|could|will|would)\\s+(?P<n>\\w+)\\s+(?P<w>' + _工人 + ')\\s+[a-z]+\\s+in\\s+(?P<t>\\w+)\\s+(?P<tu>hours?|days?|minutes?|weeks?)\\b', 問, re.I)
    m3 = re.search('\\bhow (?:many (?P<tu>hours|days|minutes|weeks)|long)\\b.*?\\b(?P<n>\\w+)\\s+(?P<w>' + _工人 + ')\\b.*?\\b(?P<q>\\w+)\\s+(?P<x>[a-z]+(?:\\s+[a-z]+)?)\\s*\\?', 問, re.I)
    if m2 and _幹(m2.group('w')) == w and (_幹(m2.group('x').split()[-1]) == 物) and (m2.group('tu').lower().rstrip('s') == tu):
        N2, T2 = (_值(m2.group('n')), _值(m2.group('t')))
        if None in (N2, T2):
            return None
        單 = Q1 / (N1 * T1)
        v = 單 * N2 * T2
        步 = [f'{_串(N1)} {w}s × {_串(T1)} {tu}s = {_串(N1 * T1)} {w}-{tu}s make {_串(Q1)}, so one {w} makes {_串(單)} per {tu}.', f'{_串(N2)} {w}s × {_串(T2)} {tu}s: {_串(單)} × {_串(N2)} × {_串(T2)} = {_串(v)}.']
        if v.denominator != 1:
            return None
    elif m3 and _幹(m3.group('w')) == w and (_幹(m3.group('x').split()[-1]) == 物) and (not m3.group('tu') or m3.group('tu').lower().rstrip('s') == tu):
        N2, Q2 = (_值(m3.group('n')), _值(m3.group('q')))
        if None in (N2, Q2):
            return None
        單 = Q1 / (N1 * T1)
        v = Q2 / (單 * N2)
        步 = [f'One {w} makes {_串(Q1)} ÷ ({_串(N1)} × {_串(T1)}) = {_串(單)} per {tu}.', f'{_串(N2)} {w}s make {_串(單 * N2)} per {tu}; {_串(Q2)} ÷ {_串(單 * N2)} = {_串(v)} {tu}s.']
        if not _有限(v):
            return None
    else:
        return None
    if v <= 0:
        return None
    return {'答': v, '步': 步, '工具': ['工作率（人×時 成正比）']}

def 每件期率(q):
    if not _開('思考迴圈_每件期率'):
        return None
    本, 問 = _切(q)
    if not 問 or re.search('%|\\$|\\bdollars?\\b|\\bcents?\\b|\\bhalf\\b|\\btwice\\b', q, re.I):
        return None
    率們 = list(re.finditer('\\b(?:each|every)\\s+(?P<x>[a-z]+)\\s+(?P<v>[a-z]+)\\s+(?P<r>\\d+(?:\\.\\d+)?)\\s+(?P<u>[a-z]+(?:\\s+of\\s+[a-z]+)?)(?:\\s+(?:per|a|an|each|every)\\s+(?P<t>day|week|hour|month|minute))?', 本, re.I))
    if len(率們) < 2:
        return None
    率位 = {m.start('r') for m in 率們}
    件數 = [x for x in _數(本) if x[0] not in 率位]
    if len(件數) != len(率們):
        return None
    件 = {}
    for x in 件數:
        mw = re.match('\\s+([a-z]+)', 本[x[1]:], re.I)
        if not mw:
            return None
        件[_幹(mw.group(1))] = x[2]
    u0 = _幹(率們[0].group('u').split()[-1])
    t0 = 率們[0].group('t')
    if any((_幹(m.group('u').split()[-1]) != u0 or m.group('t') != t0 or m.group('v').lower().rstrip('s') != 率們[0].group('v').lower().rstrip('s') for m in 率們)):
        return None
    if set(件) != {_幹(m.group('x')) for m in 率們}:
        return None
    if not re.search('\\bhow many\\b[^?]*\\b' + re.escape(率們[0].group('u').split()[-1][:4]), 問, re.I):
        return None
    if re.search('\\b(?:each|per|more|less|fewer|than|left|remain)\\b', 問, re.I) and (not re.search('\\b(?:per|each|a) (?:day|week|hour|month|minute)\\b', 問, re.I)):
        return None
    合 = sum((件[_幹(m.group('x'))] * F(m.group('r')) for m in 率們))
    步 = [f"{_串(件[_幹(m.group('x'))])} {m.group('x')}s × {m.group('r')} = {_串(件[_幹(m.group('x'))] * F(m.group('r')))}" for m in 率們]
    步 = ['; '.join(步) + f"; together {_串(合)} {率們[0].group('u')}" + (f' per {t0}.' if t0 else '.')]
    問數 = _數(問)
    if 問數:
        if len(問數) != 1 or not t0:
            return None
        mt = re.match('\\s+(day|week|hour|month|minute)s?\\b', 問[問數[0][1]:], re.I)
        if not mt or mt.group(1).lower() != t0.lower():
            return None
        D = 問數[0][2]
        v = 合 * D
        步.append(f'In {_串(D)} {t0}s: {_串(合)} × {_串(D)} = {_串(v)}.')
    else:
        if t0 and (not re.search('\\b(?:per|each|a|every) ' + t0 + '\\b|\\bdaily\\b', 問, re.I)):
            return None
        v = 合
    return {'答': v, '步': 步, '工具': ['每件期率（Σ件數×每件率×期數）']}
_長單 = '(?:meters?|m|feet|foot|ft|yards?|centimeters?|cm|inches|inch|kilometers?|km)'

def 面積扣除(q):
    if not _開('思考迴圈_面積扣除'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or (not re.search('\\barea\\b', 問, re.I)):
        return None
    if not re.search('\\b(?:excluding|not (?:covered|including|occupied|taken up)|except|without|other than|outside|remaining|left|not counting|minus|apart from|uncovered|surrounding)\\b', 問, re.I):
        return None
    大 = re.search('(?P<a>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + '\\s+long\\s+and\\s+(?P<b>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + '\\s+wide\\b', 本, re.I) or re.search('(?P<a>\\d+(?:\\.\\d+)?)\\s*(?:-?\\s*' + _長單 + ')?\\s+(?:by|x|×)\\s+(?P<b>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單, 本, re.I)
    if not 大 or re.search('\\b(?:next to|beside|outside|around|along|surrounds?|surrounding)\\b', 本, re.I):
        return None
    剩 = 本[:大.start()] + ' ' * (大.end() - 大.start()) + 本[大.end():]
    小 = None
    ms = re.search('\\bsquare\\b[^.]*?\\b(?:sides?|edges?)\\s+(?:of\\s+|that (?:are|is)\\s+|measuring\\s+)?(?P<s>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單, 剩, re.I) or re.search('\\bsquare\\b[^.]*?\\bwith\\s+(?P<s>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + '\\s+(?:sides?|edges?)\\b', 剩, re.I) or re.search('(?P<s>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + '(?:\\s+by\\s+(?P=s)\\s*-?\\s*' + _長單 + ')?\\s+square\\b', 剩, re.I) or re.search('\\bsquare\\b[^.]*?\\b(?:is|measures|of side)\\s+(?P<s>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + '\\s+(?:on each side|per side|long|wide)', 剩, re.I)
    mr = re.search('(?P<a>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + '\\s+long\\s+and\\s+(?P<b>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + '\\s+wide\\b', 剩, re.I) or re.search('(?P<a>\\d+(?:\\.\\d+)?)\\s*(?:-?\\s*' + _長單 + ')?\\s+(?:by|x|×)\\s+(?P<b>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單, 剩, re.I)
    if ms and (not mr):
        s = F(ms.group('s'))
        小 = (s * s, f'{_串(s)} × {_串(s)} = {_串(s * s)}', 1 + (1 if ms.group(0).count(ms.group('s')) > 1 else 0))
    elif mr and (not ms):
        a, b = (F(mr.group('a')), F(mr.group('b')))
        小 = (a * b, f'{_串(a)} × {_串(b)} = {_串(a * b)}', 2)
    if not 小:
        return None
    if len([x for x in _數(本) if x[3].lower() != 'one']) != 2 + 小[2]:
        return None
    if not re.search('\\b(?:inside|in|within|on|at|middle|center|corner|covers?|occup\\w+|takes? up|built|dug|placed)\\b', 剩, re.I):
        return None
    A, B = (F(大.group('a')), F(大.group('b')))
    全 = A * B
    v = 全 - 小[0]
    if v <= 0:
        return None
    步 = [f'Whole area = {_串(A)} × {_串(B)} = {_串(全)}.', f'The part inside = {小[1]}.', f'Area left = {_串(全)} − {_串(小[0])} = {_串(v)}.']
    return {'答': v, '步': 步, '工具': ['面積扣除（全體面積－內部面積）']}

def 面積單價(q):
    if not _開('思考迴圈_面積單價'):
        return None
    新 = _開('量概念_面積')
    本, 問 = _切(__import__('英文讀解_倒裝').正規(q))
    if not 問 or _數(問) or (not re.search('\\b(?:cost|costs|pay|spend|price|how much)\\b', 問, re.I)):
        return None
    if re.search('%|\\bhalf\\b|\\bexcluding|\\bexcept|\\bnot\\b|\\bwithout\\b', q, re.I):
        return None
    if 新:
        長, 寬, 乘, 方, 每 = (_R.編譯(n) for n in ('量·面積·長', '量·面積·寬', '量·面積·乘', '量·面積·平方', '量·面積·每'))
        面, 擾, 每後 = (_R.編譯('量·面積'), _R.編譯('量·面積·干擾'), None)
    else:
        長, 寬, 乘, 方, 每 = ('long', 'wide', '(?:by|x|×)', 'square', '(?:each|every|one|a|per)')
        面, 擾, 每後 = ('(?:area|floor)', None, '(?:per|a|for each|for every|each)')
    大 = re.search('(?P<a>\\d+(?:\\.\\d+)?)\\s*-?\\s*(?P<u>' + _長單 + f')\\s+{長}\\s+and\\s+(?P<b>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單 + f'\\s+{寬}\\b', 本, re.I) or re.search('(?P<a>\\d+(?:\\.\\d+)?)\\s*(?:-?\\s*(?P<u>' + _長單 + f'))?\\s+{乘}\\s+(?P<b>\\d+(?:\\.\\d+)?)\\s*-?\\s*' + _長單, 本, re.I)
    if not 大:
        return None
    u = _幹(大.group('u') or '')
    價 = re.search(f'\\b{每}\\s+{方}\\s+(?P<u>[a-z]+)(?:\\s+of\\s+[a-z]+)?\\s+(?:costs?|is|sells for)\\s+(?P<d>\\$)?(?P<p>\\d+(?:\\.\\d+)?)(?(d)|\\s+dollars?)', 本, re.I) or re.search('(?P<d>\\$)?(?P<p>\\d+(?:\\.\\d+)?)(?(d)|\\s+dollars?)\\s+' + (每後 or 每) + f'\\s+{方}\\s+(?P<u>[a-z]+)', 本, re.I)
    if not 價:
        return None
    if u and _幹(價.group('u')) != u:
        if not 新:
            return None
        import 單位換算
        a單, b單 = (單位換算.單位(大.group('u')), 單位換算.單位(價.group('u')))
        if not a單 or not b單 or a單.canon != b單.canon:
            return None
    用位 = {大.start('a'), 大.start('b'), 價.start('p'), 價.start('p') - 1}
    多 = [x for x in _數(本) if x[0] not in 用位]
    if 多:
        句們 = 題文正規.切句(本, '舊無問號含分號')
        價句 = 本[max(0, 本.rfind('.', 0, 價.start()) + 1):價.end()]
        for x in 多:
            s = next((s for s in 句們 if s and 本.find(s) <= x[0] < 本.find(s) + len(s)), '')
            名 = _名頭(本[x[1]:])[0]
            if not 名 or 名 in _字們(問) or 名 in _字們(價句) or re.search(_長單, 本[x[1]:x[1] + 12], re.I):
                return None
            if 擾 and s and (價.group(0) not in s) and re.fullmatch(擾, 名, re.I):
                continue
            if not s or 大.group(0) in s or 價.group(0) in s:
                return None
            if re.search(_長單 + f'\\b|\\$|dollars?|{方}|{面}|cost|price', s, re.I) and (not re.search(f'\\b{擾}s?\\b' if 擾 else '\\b(?:doors?|windows?)\\b', s, re.I)):
                return None
    A, B, P = (F(大.group('a')), F(大.group('b')), F(價.group('p')))
    v = A * B * P
    步 = [f"Area = {_串(A)} × {_串(B)} = {_串(A * B)} square {(_複(u) if u else 'units')}.", f'Cost = {_串(A * B)} × {_串(P)} = {_串(v)} dollars.']
    if 多:
        步.insert(0, ('【未用：干擾】' if 新 else '') + f"The {', '.join((x[3] for x in 多))} ({', '.join((_名頭(本[x[1]:])[1] for x in 多))}) do not change the floor area.")
    return {'答': v, '步': 步, '工具': ['面積×單價（率×量）']}
_停 = {'of', 'with', 'in', 'on', 'for', 'and', 'to', 'from', 'that', 'which', 'each', 'per', 'into', 'at', 'before', 'after', 'outside', 'inside', 'the', 'a', 'an', 'is', 'are', 'was', 'were', 'he', 'she', 'they', 'it', 'his', 'her', 'their', 'its', 'there', 'but', 'so', 'then', 'than', 'more', 'altogether', 'total', 'all', 'every', 'by', 'as', 'while', 'or', 'be', 'will', 'can', 'would', 'should', 'do', 'does', 'did'}
_鏈動 = '(?:holds?|held|contains?|contained|has|have|had|needs?|needed|uses?|used|gets?|got|carries|carry|carried|includes?|included|is filled with|was filled with|comes with|came with|requires?|required|takes?|took|is made of|is made from)'

def _人群交易(前):
    if not _開('思考迴圈_鏈人群買'):
        return False
    m = re.search('(?:^|[,;]\\s*|\\b(?:then|later)\\s+)(?P<sp>[a-z]+) (?P<v>[a-z]+) $', 前)
    if not m:
        return False
    from 詞網帳 import wn
    import 事件框架 as _框
    sp, 原 = (m['sp'], wn.morphy(m['v'], 'v'))
    if wn.morphy(sp, 'n') in (None, sp) or not 原:
        return False
    return any((r.get('概念') == '移轉' and '前文唯一持有' in str((r.get('槽位對應') or {}).get('給方', '')) for r in _框.動詞概念(原)[0]))
_鏈排 = re.compile('%|\\$|\\bdollars?\\b|\\bcents?\\b|\\bpercent|\\bhalf\\b|\\bthirds?\\b|\\bquarters?\\b|\\btwice\\b|\\btimes\\b|\\bleft\\b|\\bremain|\\bgave\\b|\\bgives?\\b|\\bsold\\b|\\bsells?\\b|\\bate\\b|\\beats?\\b|\\blost\\b|\\bloses?\\b|\\bbroke\\b|\\bbreaks?\\b|\\baway\\b|\\bdonat|\\bshares?\\b|\\bshared\\b|\\bequally\\b|\\bevenly\\b|\\bdivide|\\bsplit\\b|\\baverage\\b|\\bfewer\\b|\\bless\\b|\\bremov|\\bspen[dt]\\b|\\bused up\\b|\\beaten\\b|\\bstolen\\b|\\btaken\\b|\\bused\\b|\\bput (?:in|into)\\b|\\badded\\b|\\bmore\\b', re.I)

def _複(w):
    if w in ('sheep', 'deer', 'fish'):
        return w
    if w in ('shelf', 'leaf', 'loaf', 'half', 'wolf', 'calf', 'thief', 'scarf', 'elf'):
        return w[:-1] + 'ves'
    if w.endswith('y') and len(w) > 2 and (w[-2] not in 'aeiou'):
        return w[:-1] + 'ies'
    if re.search('(?:s|x|z|ch|sh)$', w):
        return w + 'es'
    return w + 's'

def _名頭(s):
    m = re.match('\\s*(?:copies|copy) of (?:a|an|the) (?:[\\w-]+ )?([a-z]+)', s, re.I)
    if m:
        return (_幹(m.group(1)), m.group(0).strip())
    s = re.sub('^\\s*(?:more|extra|additional|other)\\s+', ' ', s, flags=re.I)
    ws = []
    for m in re.finditer('[A-Za-z][A-Za-z-]*|[^\\sA-Za-z]', s):
        w = m.group(0)
        if not re.match('[A-Za-z]', w) or w.lower() in _停 or (ws and w[0].isupper()):
            break
        ws.append(w)
        if len(ws) == 3:
            break
    if not ws:
        return (None, '')
    return (_幹(ws[-1]), ' '.join(ws))

def 乘法鏈(q):
    if not _開('思考迴圈_乘法鏈'):
        return None
    本, 問 = _切(q)
    if 問 and _開('思考迴圈_事件量加總') and _問動(問):
        return None
    if not 問 or _鏈排.search(本) or re.search("\\b(?:left|more|less|fewer|than|each|per|remain\\w*|average|cost|spend|not|without|except)\\b|n't\\b", 問, re.I):
        return None
    if re.search("\\b(?:unavailable|except|not|never|without|closed|broken|missing|than|every day|daily|weekly|from monday|a week)\\b|n't\\b", 本, re.I):
        return None
    mm = re.match('(?i)how many ([a-z]+) ([a-z]+)\\b', 問)
    if mm and re.search('\\d+ ' + re.escape(mm.group(1)) + ' ' + re.escape(mm.group(2)) + '\\b', 本, re.I) and re.search('(?<!' + re.escape(mm.group(1)) + ' )\\b' + re.escape(mm.group(2)) + '\\b', 本, re.I):
        return None
    import 每句出事實 as _每
    for m in re.finditer('\\b([a-z]+)\\s+\\d+(?:\\.\\d+)?\\s+(?:[a-z-]+\\s+){0,2}?(?:to|into|onto|from|out of)\\s+each\\s+(?!of\\b)[a-z]+', 本, re.I):
        if _每._向表('被動動向').get(m.group(1).lower()):
            return None
    組 = {}
    for x in _數(本):
        窗 = re.match('[^.,;]*?(?=\\s+(?:and|per|with|in|on|at|into|from|to|that|which|inside)\\b|[.,;]|$)', 本[x[1]:])
        ws = [_幹(w) for w in re.findall('[A-Za-z][A-Za-z-]*', 窗.group(0) if 窗 else '')]
        h = _名頭(本[x[1]:])[0]
        if not h:
            continue
        mods = frozenset((w for w in ws if w not in _停 and w != h))
        組.setdefault(h, []).append(mods)
    問字 = set(_字們(問))
    for h, ms in 組.items():
        ms = [m for m in ms if m]
        if len(ms) >= 2 and len(set(ms)) >= 2:
            共 = frozenset.intersection(*ms)
            分 = set().union(*ms) - 共
            if 分 & 問字:
                return None
    mq = re.search('\\bhow many ((?:[a-z-]+\\s+){0,3}?[a-z-]+?)\\s+(?:are|were|is|was|do|does|did|will|would|can|could|has|have|go|in|on|for|should|must|needed|altogether|in all|total)\\b', 問, re.I) or re.search('\\bhow many ((?:[a-z-]+\\s+){0,3}?[a-z-]+?)\\s*\\?', 問, re.I)
    if not mq:
        return None
    片 = mq.group(1)
    if re.search('\\b(?:and|or)\\b', 片, re.I):
        return None
    目 = _幹(片.split(' of ')[0].split()[-1]) if ' of ' in 片 else _幹(片.split()[-1])
    句們 = [s for s in 題文正規.切句(本, '舊無問號含分號') if s.strip()]
    計們, 鏈們, 局們, 用位 = ([], [], [], set())
    局因, 計因 = ([], {})
    倍們 = []
    for si, s in enumerate(句們):
        數們 = _數(s)
        for m in re.finditer('\\b(?:for|to|in) each of (?:the |their |his |her )?(\\w+) ([a-z]+)', s, re.I):
            k = _值(m.group(1))
            if k is None:
                return None
            倍們.append((si, k, m.start(1)))
            用位.add((si, m.start(1)))
        for m in re.finditer('\\beach of (?:the |their |his |her )?(\\w+) ([a-z][a-z -]*?) ' + _鏈動 + ' (?:exactly |about )?(\\w+) ([a-z][a-z -]*?)(?=[,.;]|$| to | for | and | in | on )', s, re.I):
            n, mm = (_值(m.group(1)), _值(m.group(3)))
            if n is None or mm is None:
                continue
            X = _名頭(m.group(2))[0]
            Y = _名頭(m.group(4))[0]
            局們.append((si, n * mm, Y, f'{_串(n)} {m.group(2)} × {_串(mm)} {m.group(4)}'))
            局因.append((n, mm))
            用位 |= {(si, m.start(1)), (si, m.start(3))}
        if _開('思考迴圈_鏈各含'):
            for m in re.finditer('(?<![\\w-])(\\w+) ([a-z][a-z -]*?),? (?:each )?(?:containing|with|holding|having|that (?:each )?(?:hold|contain|have)) (\\w+) ([a-z][a-z -]*?) (?:each|apiece|in each|inside each)\\b', s, re.I):
                n, mm = (_值(m.group(1)), _值(m.group(3)))
                if n is None or mm is None or (si, m.start(1)) in 用位 or ((si, m.start(3)) in 用位):
                    continue
                X, Y = (_名頭(m.group(2))[0], _名頭(m.group(4))[0])
                if not X or not Y or X == Y:
                    continue
                局們.append((si, n * mm, Y, f'{_串(n)} {_複(X)} × {_串(mm)} {_複(Y)}'))
                局因.append((n, mm))
                用位 |= {(si, m.start(1)), (si, m.start(3))}
        for m in re.finditer('\\beach (?:of (?:their|his|her|the|these|those) )?([a-z][a-z-]*(?: [a-z][a-z-]*)?) ' + _鏈動 + ' (?:exactly |about )?(\\w+)', s, re.I):
            if (si, m.start(2)) in 用位:
                continue
            X = _幹(m.group(1).split()[-1])
            pos = m.start(2)
            while True:
                mm = _值(s[pos:].split()[0].strip(',.;'))
                if mm is None:
                    return None
                e = pos + len(s[pos:].split()[0])
                Y, 片Y = _名頭(s[e:])
                if not Y:
                    return None
                鏈們.append((si, mm, Y, X, 片Y))
                用位.add((si, pos))
                nx = re.match('\\s*' + re.escape(片Y) + '(?: of [a-z-]+)?\\s+and\\s+(\\w+)\\s+(?=[a-z])', s[e:], re.I)
                if nx and _值(nx.group(1)) is not None and (not re.match('\\s*' + re.escape(片Y) + '(?: of [a-z-]+)?\\s+and\\s+each\\b', s[e:], re.I)):
                    pos = e + nx.start(1)
                    continue
                break
        for m in re.finditer('(?<![\\w-])(\\w+) ([a-z][a-z -]*?) (?:in|on|for|inside) each(?: (one|[a-z]+))?\\b|(?<![\\w-])(\\w+) ([a-z][a-z -]*?) per ([a-z]+)\\b', s, re.I):
            n0 = m.group(1) or m.group(4)
            st = m.start(1) if m.group(1) else m.start(4)
            if (si, st) in 用位 or _值(n0) is None:
                continue
            Y = _名頭(m.group(2) or m.group(5))[0]
            Xw = m.group(3) or m.group(6)
            if Xw is None or Xw.lower() == 'one':
                前計 = [c for c in 計們 if c[0] <= si] + [(si, x[2], _名頭(s[x[1]:])[0], x[0]) for x in 數們 if x[0] < st and (si, x[0]) not in 用位]
                if not 前計:
                    return None
                X = 前計[-1][2]
            else:
                X = _幹(Xw)
            鏈們.append((si, _值(n0), Y, X, m.group(2) or m.group(5)))
            用位.add((si, st))
        for m in re.finditer('\\b(\\d+)-([a-z]+) ([a-z]+)\\b', s, re.I):
            if (si, m.start(1)) in 用位:
                continue
            鏈們.append((si, F(m.group(1)), _幹(m.group(2)), _幹(m.group(3)), m.group(2)))
            用位.add((si, m.start(1)))
        for x in 數們:
            if (si, x[0]) in 用位:
                continue
            if _人群交易(s[:x[0]]):
                return None
            if re.search('(?i)\\b(?:them|it|these|those)\\b[^.;]*\\binto\\s+$', s[:x[0]]):
                return None
            h, 片X = _名頭(s[x[1]:])
            if not h:
                return None
            計們.append((si, x[2], h, x[0]))
            用位.add((si, x[0]))
    if not 鏈們 and (not 局們):
        return None
    if any((L[3] in ('second', 'minute', 'hour', 'day', 'week', 'month', 'year') for L in 鏈們)):
        return None
    for x in _數(問):
        h = _名頭(問[x[1]:])[0]
        首 = re.match('\\s*(?:of\\s+)?([a-z]+)', 問[x[1]:], re.I)
        if not re.match('\\d', x[3]) and 首 and (_幹(首.group(1)) in ('person', 'friend', 'child', 'kid', 'student', 'sibling', 'brother', 'sister', 'girl', 'boy', 'them', 'us')):
            continue
        if not any((c[1] == x[2] and c[2] == h for c in 計們)):
            return None
    剩鏈 = []
    已配 = set()
    for L in 鏈們:
        si, M, Y, X, _p = L
        cs = [c for c in 計們 if c[0] == si and c[2] == X and (id(c) not in 已配)]
        if len(cs) == 1:
            已配.add(id(cs[0]))
            局們.append((si, cs[0][1] * M, Y, f'{_串(cs[0][1])} {_複(X)} × {_串(M)} {_複(Y)}'))
            局因.append((cs[0][1], M))
        else:
            剩鏈.append(L)
    剩計 = [c for c in 計們 if id(c) not in 已配]
    for si, k, _p in 倍們:
        hit = False
        for i, t in enumerate(局們):
            if t[0] == si:
                局們[i] = (t[0], t[1] * k, t[2], f'({t[3]}) × {_串(k)}')
                局因[i] = 局因[i] + (k,)
                hit = True
        for i, c in enumerate(剩計):
            if c[0] == si:
                計因[c[0], c[3]] = 計因.get((c[0], c[3]), (c[1],)) + (k,)
                剩計[i] = (c[0], c[1] * k, c[2], c[3])
                hit = True
        if not hit:
            return None
    用計, 用鏈, 用局 = (set(), set(), set())
    說 = []

    def 量(Y, 深=0):
        if 深 > 4:
            raise ValueError
        v = F(0)
        for c in 剩計:
            if c[2] == Y:
                v += c[1]
                用計.add(id(c))
                if 深 == 0:
                    說.append(f'{_串(c[1])} more {_複(Y)} are counted directly.')
        for i, t in enumerate(局們):
            if t[2] == Y:
                v += t[1]
                用局.add(i)
                說.append(f'{t[3]} = {_串(t[1])} {_複(Y)}.')
        for i, L in enumerate(剩鏈):
            if L[2] == Y:
                x = 量(L[3], 深 + 1)
                if x == 0:
                    raise ValueError
                用鏈.add(i)
                v += L[1] * x
                說.append(f'{_串(x)} {_複(L[3])} × {_串(L[1])} {L[4]} each = {_串(L[1] * x)} {_複(Y)}.')
        return v
    try:
        v = 量(目)
    except ValueError:
        return None
    if v <= 0 or len(用計) != len(剩計) or len(用鏈) != len(剩鏈) or (len(用局) != len(局們)) or (not 用鏈 and (not 用局)):
        return None
    if len([t for t in 說]) > 1:
        說.append(f'Altogether {_串(v)} {_複(目)}.')

    def 樹(Y, 深=0):
        部 = [('積', 計因.get((c[0], c[3]), (c[1],)), None) for c in 剩計 if c[2] == Y]
        部 += [('積', 局因[i], None) for i, t in enumerate(局們) if t[2] == Y]
        部 += [('積', (L[1],), 樹(L[3], 深 + 1)) for L in 剩鏈 if L[2] == Y] if 深 < 5 else []
        return ('和', 部)
    try:
        記 = 樹(目)
    except Exception:
        記 = None
    return {'答': v, '步': 說, '工具': ['乘法鏈（件數×每件量，可串接）'], '記': 記}
_扣動 = '(?:selling|using|giving away|giving out|handing out|eating|losing|shipping|donating|breaking|mailing)'
_扣被 = '(?:sold|used|given away|given out|handed out|eaten|lost|shipped|donated|broken|mailed|removed|taken)'
_扣樣 = [re.compile('\\b(?:after|once)\\s+' + _扣動 + '\\s+(?P<n>\\w+)(?:\\s+of\\s+(?:the|them|those|these))?(?:\\s+(?P<y>[a-z]+))?\\s*,\\s*', re.I), re.compile('\\b(?:after|once)\\s+(?P<n>\\w+)(?:\\s+of\\s+(?:the|them|those|these))?(?:\\s+(?P<y>[a-z]+))?\\s+(?:were|are|was|is|have been|had been|got|get)\\s+' + _扣被 + '\\s*,\\s*', re.I)]
_扣句 = re.compile('(?:^|(?<=[.!;]\\s))(?:[A-Z][a-z]+|The [a-z]+|She|He|They|It)\\s+(?:then\\s+|later\\s+)?(?:sold|sells|used|uses|gave away|gives away|ate|eats|lost|loses|donated|donates|shipped|ships|broke|breaks)\\s+(?P<n>\\w+)(?:\\s+of\\s+(?:the|them|those|these))?(?:\\s+(?P<y>[a-z]+))?\\s*\\.\\s*$', re.I)

def 鏈扣(q):
    if not _開('思考迴圈_鏈扣') or not _開('思考迴圈_乘法鏈'):
        return None
    本, 問 = _切(q)
    if not 問 or not re.search('\\b(?:remain|remains|remained|remaining|left)\\b', 問, re.I):
        return None
    mq = re.search('\\bhow many\\s+([a-z]+)', 問, re.I)
    if not mq:
        return None
    目 = _幹(mq.group(1))
    扣 = None
    for p in _扣樣:
        m = p.search(問)
        if m:
            扣 = (m, '問')
            break
    if 扣 is None:
        句們 = [s for s in 題文正規.切句(本, '舊無問號含分號') if s.strip()]
        if 句們:
            m = _扣句.search(句們[-1])
            if m:
                扣 = (m, '本')
    if 扣 is None:
        return None
    m, 在 = 扣
    n = _值(m.group('n'))
    if n is None or n <= 0 or (m.group('y') and _幹(m.group('y')) != 目 and (m.group('y').lower() not in ('of',))):
        return None
    if 在 == '問':
        問2 = 問[:m.start()] + 問[m.end():]
        if _數(問2):
            return None
        本2 = 本
    else:
        本2 = 本[:len(本) - len(題文正規.切句(本, '舊無問號含分號')[-1])].strip()
        if _數(問):
            return None
    q2 = 本2 + f' How many {_複(目)} are there?'
    x = 乘法鏈(q2)
    擾 = []
    if not x:
        句們 = [s for s in 題文正規.切句(本2, '舊無問號含分號') if s.strip()]
        留 = []
        for s in 句們:
            ns = _數(s)
            if re.search('\\balso\\b', s, re.I) and len(ns) == 1:
                h = _名頭(s[ns[0][1]:])[0]
                他文 = ' '.join((t for t in 句們 if t is not s)) + ' ' + 問
                if h and h != 目 and (h not in _字們(他文)):
                    擾.append(f'{ns[0][3]} {_複(h)} are not {_複(目)}, so they are not counted.')
                    continue
            留.append(s)
        if not 擾:
            return None
        x = 乘法鏈(' '.join(留) + f' How many {_複(目)} are there?')
        if not x:
            return None
    v = x['答'] - n
    if v < 0 or F(v).denominator != 1:
        return None
    步 = 擾 + list(x['步']) + [f"After {_串(n)} {_複(目)} go out: {_串(x['答'])} − {_串(n)} = {_串(v)} {_複(目)} remain."]
    return {'答': v, '步': 步, '工具': ['乘法鏈（件數×每件量）', '扣除（移出）'], '記': {'鏈': x.get('記'), '扣': n}}
_口詞 = '(?:entrance|gate|gateway|opening|door|doorway|gap|path|driveway|entry)'

def 周長扣口(q):
    if not _開('思考迴圈_周長扣口'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or (not re.search('\\bfenc\\w*|\\bborder\\b|\\bedging\\b|\\btrim\\b|\\brope\\b|\\bwall\\b', q, re.I)):
        return None
    if not re.search('\\bhow (?:many|much|long)\\b', 問, re.I) or re.search('\\b(?:area|cost|price|dollars?|posts?|cents?)\\b', 問, re.I):
        return None
    u = '(?P<u{i}>meters?|m|feet|foot|ft|yards?|yd|centimeters?|cm|kilometers?|km|inches|inch|miles?)'
    口 = re.search('\\b(?:except(?: for)?|excluding|leaving(?: out)?|apart from|other than|but not|without)\\s+(?:an?\\s+|the\\s+|one\\s+)?(?P<g>\\d+(?:\\.\\d+)?)[- ]?' + u.format(i=0) + '(?:[- ](?:wide|long))?\\s+(?:wide\\s+)?(?:\\w+\\s+)?' + _口詞 + '\\b', 本, re.I)
    if not 口:
        return None
    L = W = None
    for pat in ('\\blength of (?P<a>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=1) + '[^.]*?\\bwidth of (?P<b>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=2), '\\bwidth of (?P<b>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=2) + '[^.]*?\\blength of (?P<a>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=1), '(?P<a>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=1) + '\\s+long\\b[^.]*?(?P<b>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=2) + '\\s+wide\\b', '(?P<a>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=1) + '\\s+(?:by|x|×)\\s+(?P<b>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=2) + '?'):
        mm = re.search(pat, 本, re.I)
        if mm:
            L, W = (F(mm.group('a')), F(mm.group('b')))
            us = [mm.group('u1'), mm.group('u2') or mm.group('u1')]
            break
    方 = None
    if L is None:
        方 = re.search('\\bsquare\\b[^.]*?\\bsides?\\b[^.]*?(?P<a>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=1) + '|\\bsquare\\b[^.]*?(?P<a2>\\d+(?:\\.\\d+)?)\\s*' + u.format(i=2) + '\\s+on (?:each|a) side', 本, re.I)
        if not 方:
            return None
        s = F(方.group('a') or 方.group('a2'))
        us = [方.group('u1') or 方.group('u2')]
    elif not re.search('\\brectang|\\bgarden\\b|\\byard\\b|\\bfield\\b|\\bpark\\b|\\bplot\\b|\\bpen\\b|\\bcourt\\b|\\bpool\\b|\\blawn\\b|\\bplayground\\b|\\bfarm\\b', 本, re.I):
        return None

    def 單(x):
        x = (x or '').lower()
        return {'m': 'meter', 'ft': 'foot', 'feet': 'foot', 'yd': 'yard', 'cm': 'centimeter', 'km': 'kilometer', 'inches': 'inch'}.get(x, x.rstrip('s'))
    if len({單(x) for x in us + [口.group('u0')]}) != 1:
        return None
    g = F(口.group('g'))
    if len(_數(本)) != (2 if 方 else 3):
        return None
    if 方:
        P = 4 * s
        步 = [f'Around the square: 4 × {_串(s)} = {_串(P)}.']
    else:
        P = 2 * (L + W)
        步 = [f'Around the rectangle: 2 × ({_串(L)} + {_串(W)}) = {_串(P)}.']
    v = P - g
    if v <= 0:
        return None
    步.append(f"Leave out the {_串(g)} {單(口.group('u0'))} opening: {_串(P)} − {_串(g)} = {_串(v)}.")
    return {'答': v, '步': 步, '工具': ['周長（繞一圈）', '扣掉開口']}
_名 = '[A-Z][a-z]+'
_給 = '(?:gives|gave|give|giving|hands|handed|passes|passed|lends|lent)'

def _人名(w, 題):
    return bool(re.fullmatch(_名, w)) and w not in ('If', 'Before', 'After', 'The', 'A', 'An', 'How', 'When', 'Then', 'They', 'He', 'She', 'Both', 'Each')

def 移轉差(q):
    if not _開('思考迴圈_移轉差'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or re.search('%|\\bpercent|\\bhalf\\b', q, re.I):
        return None
    全數 = _數(本)
    給們 = list(re.finditer('\\b(?:(?P<g>' + _名 + ')\\s+(?:then\\s+)?)?' + _給 + '\\s+(?P<n>\\w+)\\s+(?:of\\s+(?:his|her|their|the)\\s+)?(?:(?P<y>[a-z]+)\\s+)?(?:back\\s+)?to\\s+(?P<r>' + _名 + '|him|her)\\b', 本))
    if not 給們:
        return None
    md = re.search('\\b(?P<A>' + _名 + ')\\s+(?:has|had|have|owned|owns|collected)\\s+(?P<d>\\w+)\\s+more\\s+(?P<y>[a-z]+)\\s+than\\s+(?P<B>' + _名 + ')\\b', 本)
    mq = re.search('\\b(?i:how many more)\\s+(?P<y>[a-z]+)\\s+(?:does|did|will|would|do)\\s+(?P<P>' + _名 + ')\\s+have\\s+than\\s+(?P<Q>' + _名 + '|him|her)\\b', 問)
    if md and mq and _人名(md.group('A'), q) and _人名(md.group('B'), q):
        A, B = (md.group('A'), md.group('B'))
        d = _值(md.group('d'))
        if d is None or _幹(md.group('y')) != _幹(mq.group('y')):
            return None
        if not re.search('\\b(?:now|after|then|afterwards|at the end)\\b', 問, re.I):
            return None
        句首 = max(本.rfind('.', 0, md.start()), 本.rfind('!', 0, md.start())) + 1
        先 = re.match('\\s*Before\\b', 本[句首:])
        差 = d
        步 = [f"At first {A} has {_串(d)} more {_複(_幹(md.group('y')))} than {B}."]
        用 = {md.start('d')}
        for g in 給們:
            if g.start() < md.start() and (not 先):
                return None
            gv = _值(g.group('n'))
            if gv is None or (g.group('y') and _幹(g.group('y')) != _幹(md.group('y'))):
                return None
            giver = g.group('g') if g.group('g') and _人名(g.group('g'), q) else None
            rcv = g.group('r')
            if giver is None:
                giver = A if rcv in (B, 'him', 'her') and rcv != A else B if rcv == A else None
            if rcv in ('him', 'her'):
                rcv = B if giver == A else A
            if {giver, rcv} != {A, B}:
                return None
            差 += -2 * gv if giver == A else 2 * gv
            步.append(f'{giver} gives {_串(gv)} to {rcv}: {giver} has {_串(gv)} fewer and {rcv} {_串(gv)} more, so the gap changes by 2 × {_串(gv)} = {_串(2 * gv)}.')
            用.add(g.start('n'))
        if len(全數) != len(用):
            return None
        P, Q = (mq.group('P'), mq.group('Q'))
        if Q in ('him', 'her'):
            Q = B if P == A else A
        if {P, Q} != {A, B}:
            return None
        v = 差 if P == A else -差
        if v <= 0:
            return None
        步.append(f'Now {P} has {_串(v)} more than {Q}.')
        return {'答': v, '步': 步, '工具': ['移轉（給 n 個，差距變 2n）', '比較（差）']}
    mt = re.search('\\b(?P<A>' + _名 + ')\\s+and\\s+(?P<B>' + _名 + ')\\s+(?:have|had|own|owned|collected|share)\\s+(?:a\\s+total\\s+of\\s+)?(?P<t>\\w+)\\s+(?P<y>[a-z]+)(?P<w>\\s+(?:altogether|in total|in all|together|combined))?', 本)
    if not mt or not (mt.group('w') or 'total' in mt.group(0)):
        return None
    A, B = (mt.group('A'), mt.group('B'))
    T = _值(mt.group('t'))
    if T is None or len(給們) != 1:
        return None
    g = 給們[0]
    if not re.search('\\bif\\s+$', 本[max(0, g.start() - 4):g.start()], re.I):
        return None
    giver, rcv = (g.group('g') if g.group('g') and _人名(g.group('g'), q) else None, g.group('r'))
    if rcv in ('him', 'her'):
        rcv = B if giver == A else A
    if {giver, rcv} != {A, B}:
        return None
    n = _值(g.group('n'))
    if n is None or (g.group('y') and _幹(g.group('y')) != _幹(mt.group('y'))):
        return None
    後 = 本[g.end():]
    m同 = re.match(',?\\s*(?:then\\s+)?(?:they|both(?: of them)?)\\s+(?:will|would)\\s+(?:each\\s+|both\\s+)?have\\s+(?:the\\s+same|an\\s+equal|equal)\\s+(?:number|amount)', 後, re.I)
    m倍 = re.match(',?\\s*(?:then\\s+)?(?P<X>' + _名 + ')\\s+(?:will|would)\\s+have\\s+(?:(?P<k>' + _K字2 + '|three times|\\w+ times)\\s+as\\s+(?:many|much)(?:\\s+[a-z]+)?\\s+as|(?P<dd>\\w+)\\s+more(?:\\s+[a-z]+)?\\s+than)\\s+(?P<Z>' + _名 + '|him|her)\\b', 後)
    if m同:
        k, dd, X = (F(1), F(0), rcv)
        說 = 'they have the same number'
    elif m倍:
        X, Z = (m倍.group('X'), m倍.group('Z'))
        if Z in ('him', 'her'):
            Z = B if X == A else A
        if {X, Z} != {A, B}:
            return None
        k = _倍(m倍.group('k')) if m倍.group('k') else F(1)
        dd = _值(m倍.group('dd')) if m倍.group('dd') else F(0)
        if k is None or dd is None:
            return None
        說 = m倍.group(0).strip(', ')
    else:
        return None
    Zp = (T - dd) / (k + 1)
    Xp = T - Zp
    後值 = {X: Xp, ({A, B} - {X}).pop(): Zp}
    現 = {giver: 後值[giver] + n, rcv: 後值[rcv] - n}
    if any((v < 0 or F(v).denominator != 1 for v in 現.values())):
        return None
    if len(全數) != 2 + (1 if m倍 and m倍.group('dd') and re.match('\\d', m倍.group('dd')) else 0) + (1 if m倍 and m倍.group('k') and re.match('\\d', m倍.group('k')) else 0):
        return None
    問名 = [w for w in (A, B) if re.search('\\b' + w + '\\b', 問)]
    if len(問名) != 1 or re.search('\\b(?:more|fewer|less|than|after|altogether|together|total)\\b', 問, re.I):
        return None
    v = 現[問名[0]]
    步 = [f'After {giver} gives {_串(n)} to {rcv}, the total is still {_串(T)} and {說}.', f'So after the gift {X} has {_串(Xp)} and the other has {_串(Zp)}.', f'Before the gift: {giver} = {_串(後值[giver])} + {_串(n)} = {_串(現[giver])}, {rcv} = {_串(後值[rcv])} − {_串(n)} = {_串(現[rcv])}.']
    return {'答': v, '步': 步, '工具': ['移轉（給 n 個，合計不變）', '比較（相等／倍／差）']}
_倒問 = re.compile('\\b(?:at the (?:beginning|start)|at first|in the beginning|originally|initially|to (?:begin|start) with|(?:start|started|starts|begin|began|begins)(?: out)? with|before (?:spending|selling|giving|using|eating|losing|donating|paying|lending|buying|shopping)|before (?:he|she|they|it|[A-Z][a-z]+) (?:spent|sold|gave|used|ate|lost|donated|paid|went shopping))\\b')

def _讀回(題, 期, 記):
    import 思考迴圈 as T
    得 = T.讀回_英文讀解(題)
    判 = '一致' if 得 is not None and F(得) == F(期) else '未讀回' if 得 is None else '不一致'
    記.append({'讀回題': 題, '期': _串(期), '得': None if 得 is None else _串(得), '判': 判})
    return 判 == '一致'

def _複名(w):
    if w.endswith('s'):
        return w
    if w.endswith(('ch', 'sh', 'x', 'z')):
        return w + 'es'
    return w[:-1] + 'ies' if w.endswith('y') and w[-2:-1] not in 'aeiou' else w + 's'

def 兩類合計(q):
    if not _開('思考迴圈_兩類合計'):
        return None
    import 吸附 as _吸
    r = _吸.讀(q)
    關們 = r.get('關係') or []
    if not 關們 or not 關們[-1].get('問'):
        return None
    問 = 關們[-1]['槽']
    陳 = [k for k in 關們[:-1] if isinstance(k['槽'].get('量'), (int, F))]
    每們 = [k for k in 陳 if k['概念'] == '每份']
    if len(每們) == 2 and 每們[0]['槽']['類'] == 每們[1]['槽']['類'] and 每們[0]['槽'].get('類全') and 每們[1]['槽'].get('類全') and (每們[0]['槽']['類全'] != 每們[1]['槽']['類全']):
        每們 = [dict(k, 槽=dict(k['槽'], 類=k['槽']['類全'])) for k in 每們]
    if len(每們) != 2 or 每們[0]['槽']['物'] != 每們[1]['槽']['物'] or 每們[0]['槽']['類'] == 每們[1]['槽']['類']:
        return None
    P = 每們[0]['槽']['物']
    A, B = (每們[0]['槽']['類'], 每們[1]['槽']['類'])
    a, b = (F(每們[0]['槽']['量']), F(每們[1]['槽']['量']))
    其他 = [k for k in 陳 if k['概念'] != '每份']
    合們 = [k for k in 其他 if k['槽'].get('物') == P]
    總們 = [k for k in 其他 if k['槽'].get('物') not in (P, None)]
    if len(合們) != 1 or len(總們) != 1 or len(陳) != 4:
        return None
    句們 = r.get('句們') or []
    總 = 總們[0]
    C = 總['槽']['物']
    try:
        總句 = 句們[int(str(總.get('來源', '句-1'))[1:])].lower()
    except (ValueError, IndexError):
        return None
    並列 = f'\\b(?:{re.escape(_複名(A))}|{re.escape(A)})\\s+(?:and|or)\\s+(?:{re.escape(_複名(B))}|{re.escape(B)})\\b|\\b(?:{re.escape(_複名(B))}|{re.escape(B)})\\s+(?:and|or)\\s+(?:{re.escape(_複名(A))}|{re.escape(A)})\\b'
    if C in (A, B):
        if not re.search(並列, 總句):
            return None
    else:
        證 = [總句] + [s.lower() for s in 句們[:-1] if not re.search('\\d', s)]
        if not any((re.search(並列, s) for s in 證)):
            return None
    if 問.get('物') not in (A, B):
        return None
    N, T = (F(總['槽']['量']), F(合們[0]['槽']['量']))
    xy = _解二(N, a, b, T)
    if not xy:
        return None
    x, y = xy
    讀回 = []
    if not (_讀回(f'There are {_串(x)} {_複名(A)}. Each {A} has {_串(a)} {_複名(P)}. How many {_複名(P)} are there?', a * x, 讀回) and _讀回(f'There are {_串(y)} {_複名(B)}. Each {B} has {_串(b)} {_複名(P)}. How many {_複名(P)} are there?', b * y, 讀回)):
        return None
    v = x if 問['物'] == A else y
    步 = [f'There are {_串(N)} {_複名(C)} in all, each one is a {A} or a {B}; each {A} has {_串(a)} {_複名(P)} and each {B} has {_串(b)} {_複名(P)}.', f'If all {_串(N)} were {_複名(B)}, there would be {_串(N)} × {_串(b)} = {_串(N * b)} {_複名(P)}.', f'The other {_串(T)} − {_串(N * b)} = {_串(T - N * b)} {_複名(P)} come from {_複名(A)}, each {A} has {_串(a - b)} more: {_串(T - N * b)} ÷ {_串(a - b)} = {_串(x)} {_複名(A)}.' if a != b else '', f'{_複名(B).capitalize()}: {_串(N)} − {_串(x)} = {_串(y)}.', f'Check: {_串(x)} × {_串(a)} + {_串(y)} × {_串(b)} = {_串(a * x + b * y)} {_複名(P)}.']
    return {'答': v, '步': [s for s in 步 if s], '工具': ['吸附事實（總數＋每份＋合計）', '設未知數聯立（全當一種再補差）', '讀回驗算'], '讀回': 讀回}
_均問 = re.compile('\\baverage\\s+(?:speed|rate|velocity|pace)\\b', re.I)

def 平均速率(q):
    if not _開('思考迴圈_平均速率'):
        return None
    本, 問 = _切(q)
    if not 問 or not _均問.search(問):
        return None
    import 思考迴圈 as T
    b = T.讀格(q)
    if b.未讀:
        return None

    def _位(z):
        try:
            return float(z)
        except (TypeError, ValueError):
            return 1000000000.0

    def _種(u):
        return '率' if '/' in u else '時' if u.rstrip('s') in ('hour', 'minute', 'second', 'day') else '距'
    段, 目前 = ({}, [])
    for (主, 單, 位), c in sorted(b.格.items(), key=lambda kv: _位(kv[0][2])):
        if not 單 or (目前 and _種(目前[0][0]) == _種(單)):
            return None
        目前.append((單, F(c['值'])))
        if len(目前) == 2:
            段[len(段)] = 目前
            目前 = []
    if 目前 or len(段) < 2:
        return None
    距單 = 時單 = None
    總距, 總時, 讀回, 步 = (F(0), F(0), [], [])
    for 位 in sorted(段, key=lambda z: (isinstance(z, str), z)):
        距 = [v for u, v in 段[位] if u and '/' not in u and (u.rstrip('s') not in ('hour', 'minute', 'second', 'day'))]
        時 = [(u.rstrip('s'), v) for u, v in 段[位] if u and '/' not in u and (u.rstrip('s') in ('hour', 'minute', 'second', 'day'))]
        率 = [(u, v) for u, v in 段[位] if u and '/' in u]
        單們 = [u for u, _ in 段[位] if u and '/' not in u and (u.rstrip('s') not in ('hour', 'minute', 'second', 'day'))]
        if len(段[位]) != 2 or len(距) > 1 or len(時) > 1 or (len(率) > 1):
            return None
        if 率:
            u1, u2 = 率[0][0].split('/', 1)
            if 距單 and u1 != 距單 or (時單 and u2 != 時單):
                return None
            距單, 時單 = (u1, u2)
        if 單們:
            if 距單 and 單們[0] != 距單:
                return None
            距單 = 單們[0]
        if 時:
            if 時單 and 時[0][0] != 時單:
                return None
            時單 = 時[0][0]
        if 距 and 率:
            d, t = (距[0], 距[0] / 率[0][1])
            if not _讀回(f'A traveler goes {_串(d)} {_複名(距單)} at {_串(率[0][1])} {_複名(距單)} per {時單}. How many {_複名(時單)} does the traveler travel?', t, 讀回):
                return None
            步.append(f'{_串(d)} {_複名(距單)} at {_串(率[0][1])} {_複名(距單)} per {時單} takes {_串(d)} ÷ {_串(率[0][1])} = {_串(t)} {_複名(時單)}.')
        elif 距 and 時:
            d, t = (距[0], 時[0][1])
            步.append(f'{_串(d)} {_複名(距單)} in {_串(t)} {_複名(時單)}.')
        elif 率 and 時:
            t, d = (時[0][1], 率[0][1] * 時[0][1])
            if not _讀回(f'A traveler goes at {_串(率[0][1])} {_複名(距單)} per {時單} for {_串(t)} {_複名(時單)}. How many {_複名(距單)} does the traveler travel?', d, 讀回):
                return None
            步.append(f'{_串(率[0][1])} {_複名(距單)} per {時單} for {_串(t)} {_複名(時單)} covers {_串(率[0][1])} × {_串(t)} = {_串(d)} {_複名(距單)}.')
        else:
            return None
        if t <= 0:
            return None
        總距 += d
        總時 += t
    if not 距單 or not 時單:
        return None
    m = re.search('\\bin\\s+([a-z]+)\\s+per\\s+([a-z]+)', 問, re.I)
    if m and (_幹(m.group(1)) != _幹(距單) or _幹(m.group(2)) != _幹(時單)):
        return None
    v = 總距 / 總時
    if not _有限(v):
        return None
    步 += [f'Total distance {_串(總距)} {_複名(距單)}, total time {_串(總時)} {_複名(時單)}.', f'Average speed = total distance ÷ total time = {_串(總距)} ÷ {_串(總時)} = {_串(v)} {_複名(距單)} per {時單} (not the average of the speeds).']
    return {'答': v, '步': 步, '工具': ['每段時間＝距離÷速率', '合計', '平均速率＝總距離÷總時間', '讀回驗算'], '讀回': 讀回}
_長度cm = {'millimeter': F(1, 10), 'mm': F(1, 10), 'centimeter': F(1), 'cm': F(1), 'meter': F(100), 'm': F(100), 'kilometer': F(100000), 'km': F(100000)}
_長字 = '(millimeters?|centimeters?|meters?|kilometers?|mm|cm|km|m)\\b'

def _長(w):
    w = w.lower()
    return _長度cm.get(w) or _長度cm.get(w[:-1] if w.endswith('s') else w)

def _長名(w):
    w = w.lower()
    w = w[:-1] if w.endswith('s') and w[:-1] in _長度cm else w
    return {'mm': 'millimeter', 'cm': 'centimeter', 'm': 'meter', 'km': 'kilometer'}.get(w, w)
_實 = re.compile('\\b(?:actual|actually|real|really|in reality|in real life|on the ground)\\b', re.I)
_圖 = re.compile('\\b(?:on (?:the|a|this) (?:map|blueprint|drawing|plan|model|diagram|chart)|map|blueprint|drawing|plan|model)\\b', re.I)

def 比例尺(q):
    if not _開('思考迴圈_比例尺'):
        return None
    本, 問 = _切(q)
    if not 問:
        return None
    全 = q
    k = None
    m = re.search('\\bscale of 1\\s*(?::|to)\\s*([\\d,]+)\\b', 全, re.I)
    尺位 = []
    if m:
        k = F(m.group(1).replace(',', ''))
        尺位 = [m.span()]
    m2 = re.search('\\b(?:1|one|each|every) ' + _長字 + '(?: on (?:the|a|this) \\w+)? (?:represents|stands for|equals|is equal to|corresponds to|means|is) (\\d+(?:\\.\\d+)?) ' + _長字, 全, re.I)
    if m2:
        if k is not None:
            return None
        k = F(m2.group(2)) * _長(m2.group(3)) / _長(m2.group(1))
        尺位 = [m2.span()]
    if k is None or k <= 1:
        return None
    量們 = [x for x in re.finditer('(\\d+(?:\\.\\d+)?)[ -]' + _長字, 全, re.I) if not any((a <= x.start() < b for a, b in 尺位))]
    if len(量們) != 1:
        return None
    x = 量們[0]
    v, u = (F(x.group(1)), x.group(2))
    起 = max(全.rfind('.', 0, x.start()), 全.rfind(',', 0, x.start()), 全.rfind('?', 0, x.start())) + 1
    迄 = min([i for i in (全.find('.', x.end()), 全.find(',', x.end()), 全.find('?', x.end())) if i >= 0] or [len(全)])
    子 = 全[起:迄]
    句起 = max(全.rfind('.', 0, x.start()), 全.rfind('?', 0, x.start())) + 1
    句 = 全[句起:迄]
    if _實.search(子):
        給 = '實'
    elif _圖.search(子) or _圖.search(句):
        給 = '圖'
    else:
        return None
    問句 = 問 if 問 else ''
    if re.match('\\s*(?:If|When|Given that)\\b', 問句) and ',' in 問句:
        問句 = 問句.rsplit(',', 1)[1]
    mq = re.search('\\b(?:in|how many) ' + _長字, 問句, re.I)
    if not mq:
        return None
    uq = mq.group(1)
    要 = '實' if _實.search(問句) else '圖' if re.search('\\bon (?:the|a|this) (?:map|blueprint|drawing|plan|model|diagram)\\b', 問句, re.I) else None
    if 要 is None or 要 == 給:
        return None
    讀回 = []
    if 給 == '圖':
        圖cm = v * _長(u)
        實cm = 圖cm * k
        答 = 實cm / _長(uq)
    else:
        實cm = v * _長(u)
        圖cm = 實cm / k
        答 = 圖cm / _長(uq)
    if not _有限(答) or not _有限(圖cm) or (not _有限(實cm)):
        return None
    if not _讀回(f'One map centimeter is {_串(k)} real centimeters. How many real centimeters are in {_串(圖cm)} map centimeters?', 實cm, 讀回):
        return None
    if 給 == '圖' and _長名(uq) != 'centimeter':
        if not _讀回(f'One {_長名(uq)} is {_串(_長(uq))} centimeters. How many {_長名(uq)}s are in {_串(實cm)} centimeters?', 答, 讀回):
            return None
    if 給 == '實' and _長名(u) != 'centimeter':
        if not _讀回(f'One {_長名(u)} is {_串(_長(u))} centimeters. How many centimeters are in {_串(v)} {_長名(u)}s?', 實cm, 讀回):
            return None
    說尺 = f'The scale means 1 centimeter on the map is {_串(k)} centimeters in reality.'
    if 給 == '圖':
        步 = [說尺, f'{_串(v)} {_長名(u)}s on the map is {_串(圖cm)} centimeters; × {_串(k)} = {_串(實cm)} centimeters in reality.', f'{_串(實cm)} centimeters = {_串(答)} {_長名(uq)}s.']
    else:
        步 = [說尺, f'{_串(v)} {_長名(u)}s in reality is {_串(實cm)} centimeters; ÷ {_串(k)} = {_串(圖cm)} centimeters on the map.', f'{_串(圖cm)} centimeters = {_串(答)} {_長名(uq)}s.']
    return {'答': 答, '步': 步, '工具': ['比例尺＝換算率', '單位換算', '讀回驗算'], '讀回': 讀回}
_同時問 = re.compile('\\b(?:together again|next (?:\\w+ ){0,2}(?:together|at the same time)|again at the same (?:time|instant|moment)|together\\b.*\\b(?:again|next)|next (?:\\w+ ){0,3}same (?:time|instant)|(?:same|both) (?:\\w+ ){0,3}(?:meet|line up) again|meet again|line up again|coincide again|smallest square)\\b', re.I)

def 同時再遇(q):
    if not _開('思考迴圈_最小公倍數'):
        return None
    本, 問 = _切(q)
    if not 問 or not _同時問.search(q) or re.search('\\b(?:at )?what time\\b|\\bwhen\\b', 問, re.I):
        return None
    去 = re.sub('\\b\\d{1,2}:\\d{2}\\s*(?:a\\.?m\\.?|p\\.?m\\.?)?', ' ', q, flags=re.I)
    去 = re.sub('\\b(?:[Rr]oute|[Ll]ine|[Nn]o\\.|[Nn]umber|[Gg]ate|[Pp]latform|[Tt]rain|[Bb]us)\\s+[A-Z]?\\d+\\b', ' ', 去)
    數們 = list(re.finditer('(?<![\\w.])(\\d+)(?:\\s+|-)([a-z]+)', 去))
    全數 = re.findall('(?<![\\w.:])\\d+(?:\\.\\d+)?(?![\\w:])', 去)
    if len(數們) < 2 or len(數們) != len(全數) or len(數們) > 3:
        return None
    單們 = {_幹(m.group(2)) for m in 數們}
    if len(單們) != 1:
        return None
    單 = 數們[0].group(2)
    ps = [int(m.group(1)) for m in 數們]
    if min(ps) <= 0 or len(set(ps)) != len(ps):
        return None
    L = 1
    for p in ps:
        L = L * p // math.gcd(L, p)
    if L in ps:
        pass
    讀回 = []
    for p in ps:
        if not _讀回(f'A bus leaves every {p} minutes. How many buses leave in {L} minutes?', F(L, p), 讀回):
            return None
    名 = 單 if 單.endswith('s') else 單 + 's'
    步 = [f'One repeats every {ps[0]} {名}, the other every {ps[1]} {名}' + (f', the third every {ps[2]} {名}' if len(ps) > 2 else '') + '.', f"They line up again at the first common multiple: multiples of {max(ps)} are {', '.join((str(max(ps) * i) for i in range(1, L // max(ps) + 1)))}.", f'{L} is the first one that ' + ' and '.join((f'{p}' for p in ps if p != max(ps))) + f' also divides, so the answer is {L} {名}.']
    return {'答': F(L), '步': 步, '工具': ['週期們', '最小公倍數（列倍數找第一個共同的）', '讀回驗算'], '讀回': 讀回, '記': {'週期': ps, '單': _幹(單)}}
_持有動 = '(?:have|has|had|hold|holds|held|contain|contains|contained|keep|keeps|kept|own|owns|owned|be|is|are|was|were|there)'

def _問動(問):
    m = re.search('\\bhow (?:many|much)\\b(?:\\s+[a-z\\-]+){0,3}?\\s+(?:did|does|do|will|has|have|had)\\s+(?:[A-Za-z]+\\s+){1,2}?([a-z]+)(?:\\s+(up|out|away|off|in|down|back))?\\b', 問, re.I)
    if not m or re.fullmatch(_持有動, m.group(1), re.I):
        return None
    return (m.group(1).lower(), (m.group(2) or '').lower())

def _動形(v):
    不規則 = {'dig': 'dug', 'take': 'took|taken', 'give': 'gave|given', 'pick': 'picked', 'eat': 'ate|eaten', 'get': 'got|gotten', 'find': 'found', 'catch': 'caught', 'buy': 'bought', 'sell': 'sold', 'throw': 'threw|thrown', 'bring': 'brought', 'draw': 'drew|drawn', 'pull': 'pulled'}
    基 = v
    形們 = {基, 基 + 's', 基 + 'es', 基 + 'ed', 基 + 'd', 基 + 'ing', 基 + 基[-1] + 'ing' if re.search('[^aeiou][aeiou][^aeiouwxy]$', 基) else 基 + 'ing'}
    形們 |= set(不規則.get(基, '').split('|')) - {''}
    return '|'.join(sorted(形們, key=len, reverse=True))

def 事件量加總(q):
    if not _開('思考迴圈_事件量加總'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問):
        return None
    動 = _問動(問)
    if not 動:
        return None
    v, 副 = 動
    形 = _動形(v)
    子們 = [m for m in re.finditer('\\b(?:' + 形 + ')\\b' + ('\\s+' + 副 if 副 else '') + '\\b([^.;?!]*)', 本, re.I)]
    if not 子們:
        return None
    if re.search('\\b(?:more|fewer|less)\\b[^.;?!]*\\bthan\\b|\\bas\\s+(?:many|much)\\b[^.;?!]*\\bas\\b|\\b(?:twice|thrice|double|triple|half)\\b|\\b\\w+\\s+times\\s+(?:as|more|the)\\b', 本, re.I):
        return None
    件數 = {}
    for m in re.finditer('(?<![\\w.$])(\\d+)\\s+([a-z]+)\\b', 本):
        件數.setdefault(_幹(m.group(2)), F(m.group(1)))
    總, 步, 用, 乘過 = (F(0), [], set(), False)
    事記 = []
    for m in 子們:
        if re.search("\\b(?:plan(?:s|ned)?|intend(?:s|ed)?|want(?:s|ed)?|hop(?:es|ed)?|tr(?:y|ies|ied)|meant|going|wish(?:es|ed)?|expect(?:s|ed)?|need(?:s|ed)?|decided not)\\s+to\\s+$|\\b(?:would|could|should|might|will not|won't|didn't|did not|never)\\s+$", 本[max(0, m.start() - 20):m.start()], re.I):
            return None
        尾 = m.group(1)
        段們 = re.split(',?\\s*\\b(?:plus|and also|and then|and)\\b\\s*', 尾)
        for i, 段 in enumerate(段們):
            mm = re.match('\\s*(?:another\\s+)?(\\d+)\\s+([a-z]+)\\b(.*)$', 段, re.I)
            if not mm:
                if re.search('\\d', 段) or i == 0:
                    return None
                continue
            n, x, 餘 = (F(mm.group(1)), mm.group(2), mm.group(3))
            me = re.search('\\b(?:from|in|on|out of|off)\\s+each\\s+([a-z]+)\\b|\\bper\\s+([a-z]+)\\b|\\beach\\s+([a-z]+)\\b', 餘, re.I)
            if me:
                y = _幹(me.group(1) or me.group(2) or me.group(3))
                k = 件數.get(y)
                if k is None:
                    return None
                總 += n * k
                用 |= {n, k}
                乘過 = True
                事記.append((n, k))
                步.append(f'{_串(n)} {x} from each of the {_串(k)} {y}s: {_串(n)} × {_串(k)} = {_串(n * k)}.')
            else:
                if re.search('\\d', 餘):
                    return None
                總 += n
                用.add(n)
                事記.append((n, None))
                步.append(f'{_串(n)} more {x} {v} {副}'.rstrip() + '.')
    if not 步 or 總 <= 0:
        return None
    for 句 in 題文正規.切句(本):
        沒用 = [x for x in re.findall('(?<![\\w.$])\\d+(?:\\.\\d+)?(?![\\d])', 句) if F(x) not in 用]
        if 沒用 and (not re.search('\\b' + _持有動 + '\\b|\\bwith\\b', 句, re.I)):
            return None
    if not 乘過 and (len(步) == 1 or not re.search('\\b(?:in all|altogether|in total|total|combined|together)\\b', 問, re.I)):
        return None
    步.append(f'The question asks for the amount of the action ({v} {副}'.rstrip() + f') in all, not what is held: {_串(總)}.')
    主 = None
    try:
        ms = re.search('\\b(?:did|does|do|will|has|have|had)\\s+([A-Za-z]+)\\s', 問)
        if ms:
            主 = ms.group(1) if re.fullmatch(_名, ms.group(1)) and _人名(ms.group(1), q) else None
            if 主 is None and ms.group(1).lower() in ('he', 'she', 'they', 'it'):
                主 = next((w for w in re.findall('\\b' + _名 + '\\b', 本) if _人名(w, q)), None)
                if 主 is None:
                    mn = re.match('\\s*(?:A|An|The)\\s+([a-z]+)\\b', 本)
                    主 = mn.group(1) if mn else None
    except Exception:
        主 = None
    mo = re.search('\\bhow many\\s+([a-z]+)', 問, re.I)
    return {'答': 總, '步': 步, '工具': ['所求＝動作量（不是持有量）', '事件量加總（每件量 × 件數＋另外一筆）'], '記': {'事': 事記, '動': v, '副': 副, '主': 主, '物': _幹(mo.group(1)) if mo else None}}
_量綱 = {'milligram': ('重', F(1)), 'mg': ('重', F(1)), 'gram': ('重', F(1000)), 'g': ('重', F(1000)), 'kilogram': ('重', F(10 ** 6)), 'kg': ('重', F(10 ** 6)), 'milliliter': ('容', F(1)), 'ml': ('容', F(1)), 'liter': ('容', F(1000)), 'litre': ('容', F(1000)), 'l': ('容', F(1000)), 'millimeter': ('長', F(1)), 'mm': ('長', F(1)), 'centimeter': ('長', F(10)), 'cm': ('長', F(10)), 'meter': ('長', F(1000)), 'm': ('長', F(1000)), 'kilometer': ('長', F(10 ** 6)), 'km': ('長', F(10 ** 6))}
_量綱字 = '(milligrams?|grams?|kilograms?|milliliters?|liters?|litres?|millimeters?|centimeters?|meters?|kilometers?|mg|kg|ml|mm|cm|km)\\b'

def _綱(w):
    w = w.lower()
    return _量綱.get(w) or _量綱.get(w[:-1] if w.endswith('s') else w)

def _綱名(w):
    w = w.lower()
    w = w[:-1] if w.endswith('s') and w[:-1] in _量綱 else w
    return {'mg': 'milligram', 'g': 'gram', 'kg': 'kilogram', 'ml': 'milliliter', 'l': 'liter', 'litre': 'liter', 'mm': 'millimeter', 'cm': 'centimeter', 'm': 'meter', 'km': 'kilometer'}.get(w, w)
_換深 = [0]

def 單位統一(q):
    if not _開('思考迴圈_單位統一') or _換深[0]:
        return None
    本, 問 = _切(q)
    if not 問:
        return None
    量們 = list(re.finditer('(?<![\\w.])(\\d+(?:\\.\\d+)?)([ -])' + _量綱字, q, re.I))
    綱單 = {}
    for m in 量們:
        綱, _ = _綱(m.group(3))
        綱單.setdefault(綱, set()).add(_綱名(m.group(3)))
    多 = [綱 for 綱, s in 綱單.items() if len(s) > 1]
    if len(多) != 1:
        return None
    綱0 = 多[0]
    基名 = min(綱單[綱0], key=lambda u: _量綱[u][1])
    基倍 = _量綱[基名][1]
    mq = re.search('\\b(?:how many|in)\\s+' + _量綱字, 問, re.I)
    if not mq or _綱(mq.group(1))[0] != 綱0:
        return None
    問名 = _綱名(mq.group(1))
    讀回 = []
    改 = q
    for m in reversed(量們):
        if _綱(m.group(3))[0] != 綱0:
            continue
        名 = _綱名(m.group(3))
        v = F(m.group(1)) * _量綱[名][1] / 基倍
        if 名 != 基名:
            if not _讀回(f'One {名} is {_串(_量綱[名][1] / 基倍)} {基名}s. How many {基名}s are in {_串(F(m.group(1)))} {名}s?', v, 讀回):
                return None
        if v.denominator != 1:
            return None
        尾 = 基名 + ('s' if m.group(2) == ' ' else '')
        改 = 改[:m.start()] + f'{_串(v)}{m.group(2)}{尾}' + 改[m.end():]
    問起 = len(改) - len(問) if 改.endswith(問) else 改.rfind(問.split()[0])
    問改 = re.sub('\\b(how many|in)\\s+' + _量綱字, lambda mm: f'{mm.group(1)} {基名}s', 改[問起:], count=1, flags=re.I)
    改 = 改[:問起] + 問改
    改 = re.sub('\\b(an?) (\\d+(?:\\.\\d+)?)-(' + re.escape(基名) + ') ([a-z]+) of ([a-z]+)\\b', lambda mm: f'a {mm.group(4)} of {mm.group(2)} {mm.group(3)}s of {mm.group(5)}', 改)
    import 思考迴圈 as T
    import 吸附 as _吸
    _換深[0] = 1
    try:
        x = T.想(改, 讀回=T.讀回_英文讀解)
        if x.get('答') is not None and any((d.get('判') != '一致' for d in x.get('讀回') or [] if d.get('讀回題'))):
            x['答'] = None
        候 = []
        try:
            r吸 = _吸.解(改)
            if r吸 and r吸.get('值') is not None and (not r吸.get('拒')):
                候.append(('吸附', F(r吸['值'])))
        except Exception:
            pass
        v讀 = T.讀回_英文讀解(改)
        if v讀 is not None:
            候.append(('英文讀解', F(v讀)))
        if x.get('答') is not None:
            候.append(('思考迴圈', F(x['答'])))
    finally:
        _換深[0] = 0
    if not 候 or len({v for _, v in 候}) != 1:
        return None
    v基 = 候[0][1]
    x.setdefault('步', [])
    x['工具'] = [f"改寫後交 {'、'.join((n for n, _ in 候))}"] + (list(x.get('工具') or []) if x.get('答') is not None else [])
    if x.get('答') is None:
        x['步'] = []
    答 = v基 / (_量綱[問名][1] / 基倍)
    if not _有限(答):
        return None
    if 問名 != 基名 and (not _讀回(f'One {問名} is {_串(_量綱[問名][1] / 基倍)} {基名}s. How many {問名}s are in {_串(v基)} {基名}s?', 答, 讀回)):
        return None
    步 = [f"Use one unit for every {('weight' if 綱0 == '重' else 'volume' if 綱0 == '容' else 'length')}: {基名}s. Rewritten: {改}"] + list(x.get('步') or []) + ([f'{_串(v基)} {基名}s = {_串(答)} {問名}s.'] if 問名 != 基名 else [])
    return {'答': 答, '步': 步, '工具': ['單位統一（換成最小單位）'] + list(x.get('工具') or []) + ['換回問句單位', '讀回驗算'], '讀回': 讀回 + list(x.get('讀回') or [])}
_倒標 = '(?:Before (?:that|then|this)|Prior to (?:that|this)|Previously|Even earlier|Earlier still|Earlier(?: (?:that|this) [a-z]+| today| in the [a-z]+)?)'
_分詞過去 = {'given': 'gave', 'eaten': 'ate', 'taken': 'took', 'gotten': 'got', 'won': 'won', 'drawn': 'drew', 'written': 'wrote', 'thrown': 'threw', 'done': 'did', 'grown': 'grew', 'shown': 'showed', 'broken': 'broke', 'stolen': 'stole', 'chosen': 'chose', 'flown': 'flew', 'ridden': 'rode', 'drunk': 'drank', 'begun': 'began', 'sung': 'sang', 'swum': 'swam', 'blown': 'blew', 'known': 'knew', 'fallen': 'fell', 'forgotten': 'forgot', 'hidden': 'hid', 'worn': 'wore', 'torn': 'tore'}

def 倒敘順敘(q):
    _拒記.pop('倒敘', None)
    if os.environ.get('思考迴圈_倒敘順敘', '1') in ('0', 'false', 'False'):
        return None
    q = _數正規(q)
    句們 = [s for s in 題文正規.切句(q) if s]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    if not re.search('\\b(?:at first|originally|initially|to begin with|to start with|start(?:ed)? with|begin with|began with|in the beginning|at the (?:start|beginning) of|in the morning|before (?:he|she|they|it|[A-Z][a-z]+) (?:\\w+ ){0,2}(?:any|anything)|(?:begin|start|began|started|open|opened) (?:the|that|this|his|her|their|its) (?:\\w+ )?(?:day|morning|afternoon|evening|week|month|year|trip|game|season|shift|party|fair|sale)s? with|when (?:the|that|this|his|her|their|its) (?:\\w+ )?(?:day|morning|week|trip|game|season|shift|party|fair|sale) (?:started|began|opened)|at the (?:start|beginning)|to start|in the first place)\\b', 問, re.I):
        if re.search('\\b(?:before that|before then|earlier|previously|prior to)\\b', q, re.I):
            return _拒('倒敘', f'有倒敘標，但問句讀不出是問起始：{問[:70]}')
        return None
    本 = ' '.join(句們[:-1])
    本 = re.sub('[,;]\\s+(?:and\\s+)?(' + _倒標 + ')\\b', '. \\1', 本, flags=re.I)
    句們 = [s for s in 題文正規.切句(本) if s]
    if not any((re.match(_倒標 + '\\b', s, re.I) for s in 句們[1:])):
        return None
    現句 = 句們[0]
    nums = _數(現句)
    if len(nums) != 1 or not re.search('\\bnow\\b|\\bended\\b|\\bat the end of\\b|\\bby the end of\\b|\\bleft\\b|\\bcurrently\\b|\\bfinished\\b|\\bremain|\\bat the moment\\b|\\bright now\\b|\\bin the end\\b|\\bstill\\b|\\bat present\\b', 現句, re.I):
        return _拒('倒敘', '第一句不是「現在有 N」（倒敘要先給現在的量）')
    N = nums[0][2]
    mw = re.search('\\bhow (?:many|much)\\s+((?:[a-z]+\\s+){0,2}?[a-z]+?)\\s+(?:did|does|do|was|were|is|are|had|has)\\b', 問, re.I)
    物 = mw.group(1) if mw else None
    錢 = bool(re.search('\\bhow much money\\b|\\bdollars\\b', 問, re.I)) or bool(nums[0][4])
    if not 物 and (not 錢):
        return _拒('倒敘', '問句讀不出問哪一種東西')
    mz = re.match('(?:At the end of [^,]+,\\s*|By [^,]+,\\s*|Right now,\\s*|Now,\\s*)?(?P<主>.+?)\\s+(?:now\\s+|currently\\s+|still\\s+)?(?:has|have|had|holds|held|ended|ends|finished|is left with|was left with)\\b', 現句)
    if not mz:
        return _拒('倒敘', '第一句讀不出主詞')
    主 = mz.group('主')
    主 = re.sub('\\s+(?:now|currently)$', '', 主)
    段們, 有標 = ([[]], False)
    for s in 句們[1:]:
        m = re.match('(' + _倒標 + ')\\s*,?\\s*', s, re.I)
        if m:
            有標 = True
            段們.append([])
            s = s[m.end():]
        if s:
            段們[-1].append(s[0].upper() + s[1:])
    事件 = [s for 段 in reversed(段們) for s in 段]
    if not 事件:
        return None
    代, 所 = ('He', 'his') if re.search('\\b(?:he|his|him)\\b', q, re.I) else ('She', 'her')
    事件 = [re.sub('(?i)^(?:(?:his|her|their|its) (?:[a-z]+ )?(?:collection|savings|money|stash|pile|supply|total|amount|number of [a-z]+|[a-z]+s)) (?:had been|was|had) (doubled|tripled)\\b.*$', lambda m: f"{代} {m.group(1).lower()} {所} {物 or 'money'}.", s) for s in 事件]
    事件 = [re.sub('(?i)^(?:(?:but|and|then)\\s+)?(?:each of (?:his|her|their|the) (\\d+) ([a-z]+(?: [a-z]+)?)) (?:had )?(took|taken|grabbed|got|received|ate|eaten|borrowed) (\\d+) ([a-z]+)(.*)$', lambda m: f'{代} gave away {int(m.group(1)) * int(m.group(4))} {m.group(5)}' + re.sub('(?i)^ from (?:him|her|them)(?![a-z])', '', m.group(6)), s) for s in 事件]
    事件 = [re.sub('(?i)^(?:(?:but|and|then)\\s+)?(?:each of (?:his|her|their|the) (\\d+) ([a-z]+(?: [a-z]+)?)) (?:had )?(gave|given|brought|handed) (?:him|her|them) (\\d+) ([a-z]+)(.*)$', lambda m: f'{代} got {int(m.group(1)) * int(m.group(4))} {m.group(5)}{m.group(6)}', s) for s in 事件]
    if any((re.search('\\b(?:some|several|a few|(?<!as )many|a number of|a bunch of|a couple of)\\b', s, re.I) and (not _數(s)) for s in 事件)):
        return _拒('倒敘', '倒敘事件的量沒寫（some／a few）')

    def 順(s):
        s = re.sub('\\bhad (?:just |already )?been\\b', 'was', s)
        s = re.sub('\\bhad (?:just |already |also )?(made|sold|bought|paid|spent|lost|found|kept|sent|built|caught|brought|thought|fed|read|put|cut|won|got|left|held|told|taught)\\b', '\\1', s)
        s = re.sub('\\b(?:was|were) (?:paid|given|handed|sent|awarded)\\b', 'received', s)
        s = re.sub('\\bhad (?:just |already )?([a-z]+)\\b', lambda m: _分詞過去.get(m.group(1).lower(), m.group(1)) if re.search('(?:ed|en|t|ld|ght|id|ung|ew|ole|on|ne|um|unk|wn)$', m.group(1)) else m.group(0), s)
        return s
    事件 = [順(s) for s in 事件]
    主大 = 主[0].upper() + 主[1:]
    主小 = 主[0].lower() + 主[1:] if 主.split()[0] in ('The', 'the', 'A', 'a', 'An', 'an') else 主
    if 錢:
        首 = f'{主大} had {{P}} dollars.'
        問們 = [f'How much money does {主小} have now?']
    else:
        首 = f'{主大} had {{P}} {物}.'
        問們 = [f'How many {物} does {主小} have now?'] + ([f'How many {物} are on {主小} now?', f'How many {物} are in {主小} now?'] if 主小 != 主 else [])
    順們 = [' '.join([首] + 事件 + [x]) for x in 問們]
    if 主.split()[0].lower() in ('the', 'a', 'an'):
        事件2 = [re.sub('^(?:The|A|An|Its|Their|His|Her)\\s+(?:[a-z]+\\s+){0,2}?(?:bakers?|staff|workers?|employees?|owners?|clerks?|cooks?|chefs?|manager|team|crew|librarians?|volunteers?)\\s+', 'It ', s) for s in 事件]
        if 事件2 != 事件:
            順們 += [' '.join([首] + 事件2 + [x]) for x in 問們]
    return {'現': N, '順們': 順們, '物': 物 or 'dollars'}
_分字 = {'half': F(1, 2), 'a third': F(1, 3), 'one third': F(1, 3), 'one-third': F(1, 3), 'a quarter': F(1, 4), 'one quarter': F(1, 4), 'one-quarter': F(1, 4), 'two thirds': F(2, 3), 'two-thirds': F(2, 3), 'three quarters': F(3, 4), 'three-quarters': F(3, 4), 'a fourth': F(1, 4), 'a fifth': F(1, 5)}
for _子, _子值 in (('a', 1), ('one', 1), ('two', 2), ('three', 3), ('four', 4), ('five', 5)):
    for _母, _母值 in (('third', 3), ('fourth', 4), ('quarter', 4), ('fifth', 5), ('sixth', 6), ('seventh', 7), ('eighth', 8), ('ninth', 9), ('tenth', 10)):
        if _子值 < _母值:
            for _連 in (' ', '-'):
                _分字.setdefault(f"{_子}{_連}{_母}{('s' if _子值 > 1 else '')}", F(_子值, _母值))
_序入 = '(?:blew up|blown up|inflated|made|baked|picked|delivered|added|adds?|placed|put|returned|tucked(?: back)?(?: inside| in)?|dropped into|poured into|slipped into|folded and placed|received|receives?|got|gets|gained|found|won|earned|collected|picked up|bought|was given|were given|brought in|arrived|restocked|donated to|spotted|gathered|discovered|harvested|printed|surprised (?:him|her|them) with|rolled in|carried in|brought|dropping|placing|adding|tucking|dropped off|unloaded|unloading)'
_序出 = '(?:evaporated|leaked|spilled|melted|misplaced|giving|gives|gave|selling|spending|losing|using|eating|paying|donating|lending|mailing|sending|sold|sells?|given away|gave away|gives away|taken out|took out|eaten|ate|eats?|thrown away|threw away|checked out|borrowed|used|uses?|lost|loses?|spent|spends?|paid|pays?|handed out|removed|planted|mailed|sent|shipped|donated|lent|took|taken|bought by|got bought|were bought|was bought|snacked on|gobbled up|gobbled|snatched|stapled|pinned|taped|tied|traded away|trading|traded|slipped through|fell out|fallen out|loaned|set aside|handed|stacked against|leaned against|carried out|rolled out|wheeled out|moved out)'
_序中性 = '(?:tossed|placed|put|dropped|poured|slipped|strung|moved|transferred|hung|stacked|packed|loaded)'
_丟處 = '(?:trash|garbage|recycling|waste|bin at|compost)'

def _序排(t):
    t = t.strip().strip(',;')
    if not t:
        return []
    m = re.match('^(?P<a>.+?),\\s*(?:because|since|even though|though|as(?!\\s+well\\s+as\\b))\\s+(?P<b>.+)$', t, re.I)
    if m:
        return _序排(m.group('b')) + [m.group('a')]
    m = re.match('^(?P<a>.+?),\\s*having\\s+(?:earlier\\s+|just\\s+|already\\s+)?(?P<b>.+)$', t, re.I)
    if m:
        return _序排(m.group('b')) + [m.group('a')]
    m = re.match('^(?:After|Once|As soon as|(?:\\S+\\s+)?(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\s+after)\\s+(?P<b>[^,]+),\\s*(?P<a>.+)$', t, re.I)
    if m:
        return _序排(m.group('b')) + _序排(m.group('a'))
    m = re.match('^(?:[A-Z][a-z]+ing\\b[^,]*?\\bwith|Holding|Carrying|Clutching)\\s+(?P<n>\\$?\\d+[^,]*),\\s*(?P<s>(?:[A-Z][a-z]+\\s+){1,2}?|(?:he|she|they)\\s+)(?:realized|noticed|saw|found|discovered|knew|explained|said|remembered|recalled)\\s+(?:that\\s+)?(?P<b>.+)$', t)
    if m:
        return _序排(m.group('b')) + [m.group('s').strip() + ' now has ' + m.group('n').strip()]
    m = re.match('^(?P<a>[^,]+),\\s*(?:right\\s+|just\\s+)?after\\s+(?P<b>[^,]+),\\s*(?P<c>.+)$', t)
    if m:
        return _序排(m.group('b')) + _序排(m.group('a') + ' ' + m.group('c'))
    m = re.match('^(?P<a>.+?\\S)\\s+(?:right\\s+|just\\s+)?after\\s+(?P<b>.+)$', t)
    if m and re.search('\\d', m.group('b')) or (m and re.search('\\b(?:half|doubled|of the)\\b', m.group('b'))):
        return _序排(m.group('b')) + _序排(m.group('a'))
    段 = re.split(',\\s*(?:and then|then|and)\\s+|\\s+and then\\s+|,\\s+(?=(?:then\\s+)?(?:[a-z]+ed|gave|spent|sold|lost|took|ate|bought|got|won|found|lent|sent|threw|paid)\\b)|;\\s*|,\\s*whereas\\s+|,\\s+(?=which\\s+(?:left|leaves)\\b)|,?\\s+until\\s+|,?\\s+and\\s+(?=(?:later|afterwards?|finally|subsequently|soon after)\\b)|,?\\s+so that\\s+(?=[^,]*\\d)|,\\s+(?=leaving\\b|resulting in\\b)|\\s+while\\s+|\\.\\s+(?:Then\\s+)?|,\\s+(?=the (?:remaining|rest)\\b)|\\s+and\\s+(?=(?:was|were|is|are)\\s+left\\b|end(?:ed|s)\\s+(?:up\\s+)?with\\b|the (?:remaining|rest)\\b|\\$?\\d+\\s|(?:then\\s+)?(?:[a-z]+\\s+)?(?:twice|three times|four times|half) as)|,\\s+(?=\\$?\\d+\\s)', t)
    return [s.strip() for s in 段 if s and s.strip()]

def 時序帳倒推(q):
    if not _開('思考迴圈_時序帳倒推'):
        return None
    q = _數正規(q)
    本, 問 = _切(q)
    if not 問:
        return None
    m切 = re.search('\\s*(?:—|–|;)\\s*(?=(?:how|what)\\b)', 問, re.I)
    if m切:
        本, 問 = ((本 + ' ' + 問[:m切.start()] + '.').strip(), 問[m切.end():])
    if not (_倒問.search(問) or re.search('\\b(?:at the (?:very )?(?:beginning|start)|at first|originally|initially|to (?:begin|start) with|in the beginning|before (?:any|the|his|her|their|[A-Z][a-z]+|he|she|they|it|we|I|anyone|anything|[a-z]+ing)\\b|(?:starting|original|initial|opening|first) (?:number|amount|total|count|balance|supply|stock)\\b|(?:had|were|was) there (?:been )?(?:at first|first)\\b|when the [a-z]+ opened|\\bin all\\b|\\bin total\\b|\\baltogether\\b|(?:had|did) [A-Za-z ]+ (?:start(?:ed)? with|bring|own))', 問, re.I)):
        return None
    if re.search('%|\\bpercent|\\bper\\b|\\bevery\\b|\\bcosts?\\b|\\bprice|\\bpriced\\b|\\bthrice\\b', 本, re.I) or re.search('\\b(?:twice|\\d+ times|three times)\\b(?! as (?:many|much)\\b)', 本, re.I):
        return None
    mu = re.search('\\bhow (?:many|much)\\s+((?:[a-z-]+\\s+){0,2}?[a-z]+)\\s+(?:had|did|were|was|sat|lay|filled|are|is|does|do|in|on)\\b', 問, re.I) or re.search('\\bhow many\\s+([a-z-]+)', 問, re.I)
    錢 = bool(re.search('\\bhow much money\\b|\\bhow many dollars\\b', 問, re.I))
    _問人m = re.search('\\b(?:did|does|do|had|has|have|was|were)\\s+([A-Z][a-z]+)\\b', 問)
    問人 = _問人m.group(1) if _問人m else None
    if not mu and (not 錢):
        return None
    問詞 = mu.group(1).split() if mu else ['dollars']
    目 = 'dollar' if 錢 else _幹(問詞[-1])
    if len(問詞) >= 2 and (not re.search('\\b' + re.escape(問詞[0]) + '\\b', 本, re.I)) and re.search('\\b[a-z]+ ' + re.escape(問詞[-1]) + '\\b', 本, re.I):
        return _拒('時序帳倒推', f"問的 {' '.join(問詞)} 題身沒有")
    if re.search('\\b(?:some|several|a few|a number of|a couple of)\\b', re.sub('^\\s*(?:(?:The|A|An)\\s+(?:[a-z-]+\\s+){0,2}?[a-z]+|[A-Z][a-z]+) (?:had|has|started with|owned|collected) some\\b', '', 本), re.I):
        return _拒('時序帳倒推', '有一筆量沒寫（some／several／a few）')
    全數 = [x for x in _數(本) if not re.search('\\b(?:Room|Grade|Table|Bus|Building|Floor|Station|Lane|Route)\\s+$', 本[max(0, x[0] - 10):x[0]])]
    全數 = [x for x in 全數 if not re.match("(?i)-?(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?)\\b|/\\d|\\s*o'clock\\b|\\s*(?:a\\.m|p\\.m|am\\b|pm\\b)", 本[x[1]:]) and (not re.search('\\d/$', 本[max(0, x[0] - 2):x[0]]))]
    _時距 = '\\s+(?:[a-z-]+\\s+)?(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\s+(?:later|earlier|after|before|ago|afterward|afterwards)\\b'
    全數 = [x for x in 全數 if not re.match(_時距, 本[x[1]:], re.I)]
    if not 全數:
        return None
    for mv in re.finditer('\\b(?:a|an|one)\\s+(?:[a-z-]+\\s+){0,2}?(?:handful|bunch|pile|packet|batch|load|armful|stack|bundle|bag|box|sack|basket|bucket|pocketful|heap|crate|tray|jar|scoop|ream|roll|carton|case|pack)s?\\s+of\\b', 本, re.I):
        if mv.start() > 全數[0][0] or (re.search('\\b(?:handful|bunch|armful|pocketful)\\b', mv.group(0), re.I) and (not re.search('(?i)\\b(?:handful|bunch|armful|pocketful)\\b', 問))):
            return _拒('時序帳倒推', f'有一筆量沒寫數（未知量）：{mv.group(0)}')
    子們 = [c for s in 題文正規.切句(本, '舊無問號') for c in _序排(s.rstrip('.'))]
    子們 = [y for c in 子們 for y in re.split(',?\\s+and\\s+(?:then\\s+|later\\s+)?(?=(?:(?:in|on|at|during|by) (?:the )?[a-z]+,?\\s+)?(?:she|he|they|it|[A-Z][a-z]+)\\s+(?:also\\s+|then\\s+)?[a-z]+(?:ed|ld|ght|ew|ade|ost|ent|ave|ook|old|ut)\\b)', c) if y.strip()]
    _前序 = '^\\s*(?:and\\s+|whereas\\s+)?(?:before that|earlier still|prior to that|before then|earlier that (?:day|morning|week|afternoon|evening)|even earlier|earlier(?=[ ,]))\\b,?\\s*'
    併 = []
    for c in 子們:
        if 併 and (not re.search('\\d', 併[-1])) and re.fullmatch('(?i)\\s*(?:earlier|before that|prior to that|even earlier|earlier that \\w+|just before \\w+|before then)\\s*', 併[-1]):
            併[-1] = 併[-1] + ', ' + c
        else:
            併.append(c)
    子們 = 併
    _排, 插點, 不明 = ([], None, False)
    for c in 子們:
        mq = re.match(_前序, c, re.I)
        if mq:
            c2 = re.sub(_前序, '', c, flags=re.I)
            if re.match('(?i)\\s*(?:and\\s+|whereas\\s+)?(?:before that|prior to that|before then|earlier that (?:day|morning|week|afternoon|evening)|earlier(?=[ ,])(?! still))\\b', c):
                事位 = [i for i, y in enumerate(_排) if re.search('\\d|\\b(?:half|third|quarter|doubled|tripled)\\b', y) and (not re.search('(?i)\\b(?:counted|left|remain(?:s|ed|ing)?|rest(?:s|ed|ing)|sat|sitting|ended up|now (?:has|have|had)|still (?:has|have|had))\\b', y))]
                p = 插點 if 插點 is not None else 事位[-1] if 事位 else max(len(_排) - 1, 0)
            else:
                p, 不明 = (0, True)
            _排.insert(p, c2)
            插點 = p
        else:
            _排.append(c)
            插點 = None
    if 不明 and any((re.search('\\b(?:doubled|tripled|halved|half|third|quarter|fourth|fifth|twice|times)\\b|\\d+/\\d+', c, re.I) for c in _排)):
        return _拒('時序帳倒推', 'earlier 類倒敘沒說早到哪一步，有乘法／取分事件時順序會影響答案')
    子們 = _排
    a, b = (F(1), F(0))
    末 = None
    用 = 0
    步 = []
    事記, 只加減 = ([], True)
    前事 = None
    容 = re.findall("\\b(?:in|inside|on|at|into)\\s+(?:the|that|this|its|his|her|their|[A-Z][a-z]+'s)\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+)\\b", 問, re.I)
    容 = {_幹(w) for w in 容} | {_幹(w) for w in re.findall("\\b(?:his|her|their|[A-Z][a-z]+'s)\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+)\\b", 本)}
    末倍 = None
    操, 倒敘起 = ([], None)
    倍樣 = '\\b(?:left with|had|has|ended up with) (twice|three times|four times|half|\\d+ times) as (?:much|many)(?: [a-z]+)? as ([A-Z][a-z]+)\\b'
    mz = re.search(倍樣, 本)
    if not mz and re.search('\\bas (?:much|many)(?: [a-z]+)? as [A-Z][a-z]+\\b', 本):
        return _拒('時序帳倒推', '末量跟別人比（as much as 某人）讀不出')
    if mz:
        mzn = re.search('\\b' + mz.group(2) + '(?:,? who)? (?:has|had|have) (?:only )?\\$?(\\d+(?:\\.\\d+)?)', 本)
        if not mzn:
            return None
        末倍 = (_倍(mz.group(1)) if mz.group(1).lower() != 'half' else F(1, 2), F(mzn.group(1)))
    倒敘 = False
    for c in 子們:
        數c = [x for x in _數(c) if not re.search('\\b(?:Room|Grade|Table|Bus|Building|Floor|Station)\\s+$', c[max(0, x[0] - 10):x[0]])]
        數c = [x for x in 數c if not re.match("(?i)-?(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?)\\b|/\\d|\\s*o'clock\\b|\\s*(?:a\\.m|p\\.m|am\\b|pm\\b)", c[x[1]:]) and (not re.search('\\d/$', c[max(0, x[0] - 2):x[0]]))]
        數c = [x for x in 數c if not re.match(_時距, c[x[1]:], re.I)]
        人數們 = [x for x in 數c if re.match('\\s+(?:[a-z-]+\\s+)?(?:friends|kids|children|students|people|lifeguards|singers|campers|guests|neighbors|helpers|players|members|sisters|brothers|cousins|classmates|teammates|workers|volunteers|hikers|visitors)\\b', c[x[1]:], re.I)]
        if len(數c) == 2 and len(人數們) == 1 and (not re.search('\\beach\\b', c, re.I)) and (目 not in ('friend', 'kid', 'child', 'student', 'people', 'person')):
            數c = [x for x in 數c if x is not 人數們[0]]
            用 += 1
        if 末倍 and (re.search(倍樣, c) or (re.search('\\b(?:has|had) \\$?\\d', c) and len(數c) == 1 and (數c[0][2] == 末倍[1]) and (not re.search('\\b' + _序出 + '\\b|\\b' + _序入 + '\\b', c, re.I)))):
            if re.search(倍樣, c):
                if [x for x in 數c if x[2] != 末倍[1] and (not re.match('\\s*times\\b', c[x[1]:]))]:
                    return _拒('時序帳倒推', f'末量句另有事件數：{c[:50]}')
                末 = 末倍[0] * 末倍[1]
                步.append(f'At the end: {_串(末倍[0])} × {_串(末倍[1])} = {_串(末)}.')
            用 += len(數c)
            continue
        if 末 is not None and (數c or re.search('\\b(?:doubled|tripled|half|third|quarter)\\b', c, re.I)):
            if len(數c) == 1 and 數c[0][2] == 末 and re.search('\\b(?:left|remained|remaining|rest)\\b', c, re.I):
                用 += 1
                continue
            if not (倒敘 or re.search('\\bhad (?:been )?(?:[a-z]+ ){0,2}?[a-z]+(?:ed|en|t)\\b', c, re.I)):
                return _拒('時序帳倒推', f'末量之後還有事件：{c[:50]}')
            倒敘起 = len(操) if not 倒敘 else 倒敘起
            倒敘 = True
        elif len(數c) == 1 and (re.match('(?:leaving|resulting in|which left|which leaves)\\b', c, re.I) or re.search('\\b(?:remained|remain|remains|were left|was left|left (?:in|on|inside)|rested|resting|sat|sitting|sit|sits|stood|counted|held|holds|were kept|was kept|ended (?:up )?(?:[a-z]+ ){0,2}?with|is left|are left|stayed)\\b', c, re.I) or re.search('\\d+\\s+(?:[a-z-]+\\s+){0,3}?left\\b', c, re.I) or re.search('\\b(?:was|were|is) left with\\b|\\b(?:now|still|only) (?:has|have|had)\\b|\\b(?:was|were|are|is) (?:then |now |still )?(?:in|inside) (?:it|them|the|that|her|his|its)\\b', c, re.I) or re.search('\\bthe (?:remaining|rest)\\b', c, re.I) or (re.match('\\s*(?:[A-Z][a-z]+|He|She|They|It)\\s+(?:now\\s+)?(?:has|have)\\s+\\$?\\d', c) and (not re.search('\\b' + _序出 + '\\b|\\b' + _序入 + '\\b', c, re.I))) or (re.match("\\s*(?:By|At|Currently|Now|As of|At the end of)\\b[^,]*,\\s*(?:only\\s+)?(?:[\\w'.-]+\\s+){0,5}?(?:had|has|have|stood|sit|sits|sat|were|was|are|is)\\b", c) and (not re.search('\\b' + _序出 + '\\b|\\b' + _序入 + '\\b', c, re.I)))):
            if re.search('\\b(?:doubled|tripled|halved)\\b', c, re.I):
                return _拒('時序帳倒推', f'末量句同時有倍增，切不開：{c[:50]}')
            for mf末 in re.finditer('\\b(' + '|'.join(sorted(_分字, key=len, reverse=True)) + '|\\d+/\\d+)\\s+of\\s+', c[:數c[0][0]], re.I):
                f末 = _分字.get(mf末.group(1).lower()) or F(mf末.group(1))
                操.append(('乘', 1 - f末))
                只加減 = False
                步.append(f'Then {mf末.group(1)} was taken out, leaving {_串(1 - f末)} of it.')
            末主們 = re.findall('\\b([A-Z][a-z]+)\\s+(?:now\\s+|still\\s+|only\\s+)?(?:has|have|had|was|were|is|ended|kept|counted)\\b', c)
            if 問人 and 末主們 and (問人 not in 末主們):
                return _拒('時序帳倒推', f'末量是 {末主們[0]} 的，問的是 {問人}')
            末 = 數c[0][2]
            用 += 1
            步.append(f'At the end: {_串(末)}.')
            continue
        mh = re.search('\\b(half|twice|double|three times|four times|\\d+ times) the (?:number|amount) of (?:[a-z-]+ )?(?:that )?(?:she|he|they|[A-Z][a-z]+) (?:had )?(?:gave|sold|lost|gave away|ate|used|spent|received|got|bought|collected|baked|made)\\b', c, re.I)
        if mh and 前事 and (前事[0] in ('入', '出')) and (not 數c):
            k = {'half': F(1, 2), 'twice': F(2), 'double': F(2)}.get(mh.group(1).lower()) or _倍(mh.group(1))
            mg = re.match('\\s*(?:Then\\s+|then\\s+)?(?:(?:his|her|their|the|His|Her|Their|The) [a-z]+|[A-Z][a-z]+) (?:then |also )?(?:gave|handed|sent|lent|brought) (?P<r>[A-Z][a-z]+|him|her|them)\\b', c)
            向h = '入' if mg else '出' if re.search('\\b' + _序出 + '\\b', c, re.I) else '入' if re.search('\\b' + _序入 + '\\b', c, re.I) else None
            if 向h is None:
                return _拒('時序帳倒推', f'k × 前一筆的方向讀不出：{c[:50]}')
            v = k * 前事[1]
            操.append(('加', v if 向h == '入' else -v))
            事記.append((向h, v, None))
            步.append(f"{('In' if 向h == '入' else 'Out')}: {mh.group(1)} of the previous {_串(前事[1])} = {_串(v)}.")
            前事 = (向h, v)
            continue
        mt0 = re.match('\\s*(?:then\\s+)?(?:[a-z]+\\s+)?(twice|three times|four times|half|\\d+ times)\\s+as\\s+(?:many|much)\\b', c, re.I)
        if mt0 and 前事 and (len(數c) <= 1):
            k = _倍(mt0.group(1)) if mt0.group(1).lower() != 'half' else F(1, 2)
            向0 = '出' if re.search('\\b' + _序出 + '\\b', c, re.I) else '入' if re.search('\\b' + _序入 + '\\b', c, re.I) else 前事[0]
            操.append(('加', k * 前事[1] if 向0 == '入' else -k * 前事[1]))
            用 += len(數c)
            事記.append((向0, k, len(事記) - 1))
            步.append(f"{('In' if 向0 == '入' else 'Out')}: {mt0.group(1)} as many = {_串(k * 前事[1])}.")
            continue
        mk = re.search('\\b(doubled|tripled)\\b', c, re.I)
        if not mk and (not 數c) and re.search('\\bas many (?:[a-z-]+ ){0,4}?as (?:she|he|they|it|we|[A-Z][a-z]+) (?:already )?(?:had|has|have|owned)\\b|\\bas many (?:[a-z-]+ ){0,4}?as (?:were|was) already\\b', c, re.I) and re.search('\\b' + _序入 + '\\b|\\b(?:gave|given|printing|firing|making|gathering|buying|winning|adding)\\b', c, re.I):
            mk = re.match('(doubled)', 'doubled')
        if not mk and (not 數c) and re.search('\\bjust as many more\\b|\\b(?:an? )?(?:equal|identical|matching|same-sized) (?:batch|number|amount|stack|pile|set|load|quantity)\\b|\\bthe same (?:number|amount|quantity)(?: of [a-z]+)? (?:again|more)\\b|\\bthe same (?:number|amount)(?: of [a-z]+)?\\b(?=.*\\bagain\\b)|\\bas many again\\b', c, re.I):
            if not 前事 or 前事[0] not in ('入', '出'):
                return _拒('時序帳倒推', f'重複前一筆（same number again），前一筆不是有數的進出：{c[:50]}')
            向r = '出' if re.search('\\b' + _序出 + '\\b', c, re.I) else '入' if re.search('\\b' + _序入 + '\\b', c, re.I) else 前事[0]
            操.append(('加', 前事[1] if 向r == '入' else -前事[1]))
            事記.append((向r, 前事[1], None))
            步.append(f"{('In' if 向r == '入' else 'Out')} again, the same amount as before: {_串(前事[1])}.")
            前事 = (向r, 前事[1])
            continue
        if mk and (not 數c):
            k = F(2) if mk.group(1).lower() == 'doubled' else F(3)
            操.append(('乘', k))
            只加減 = False
            步.append(f'Then it was {mk.group(1).lower()}: × {_串(k)}.')
            前事 = None
            continue
        mfs = list(re.finditer('\\b(' + '|'.join(sorted(_分字, key=len, reverse=True)) + '|\\d+/\\d+)\\s+of\\s+', c, re.I))
        if mfs and (not 數c):
            for i, mf in enumerate(mfs):
                f = _分字.get(mf.group(1).lower()) or F(mf.group(1))
                後段 = c[mf.end():mfs[i + 1].start() if i + 1 < len(mfs) else len(c)]
                if re.match('\\s*(?:the|these|those|her|his|their)?\\s*(?:rest|remaining|remainder)\\b|\\s*what was left\\b', 後段, re.I):
                    if 前事 is None and (not 操):
                        return None
                elif i > 0:
                    return _拒('時序帳倒推', f'同一句第二個分數沒說是剩下的幾分之幾：{c[:50]}')
                操.append(('乘', 1 - f))
                只加減 = False
                步.append(f'Then {mf.group(1)} was taken out, leaving {_串(1 - f)} of it.')
                前事 = ('乘', f)
            前事 = None
            continue
        if not 數c:
            場景 = not 操 and 末 is None and (用 == 0) and (not re.search('\\b(?:more|another|extra|some|several|a few|additional)\\b', c, re.I))
            if re.search('\\b' + _序出 + '\\b|\\b' + _序入 + '\\b', c, re.I) and (not 場景):
                return _拒('時序帳倒推', f'這筆有進出動詞但沒寫量：{c[:50]}')
            if re.search('\\b(?:a|an|one)\\s+(?:[a-z-]+\\s+){0,2}?(?:handful|bunch|pile|packet|batch|load|armful|stack|bundle|bag|box|sack|basket|bucket|pocketful|heap|crate|tray|jar)s?\\s+of\\b', c, re.I) and (操 or 末 is not None or re.search('\\b(?:handful|bunch)\\b', c, re.I)):
                return _拒('時序帳倒推', f'這筆的量沒寫數（未知量）：{c[:50]}')
            continue
        me = re.search('(?P<p>\\d+)\\s+(?:[a-z-]+\\s+){0,3}?(?:had\\s+)?each\\s+(?:had\\s+)?(?:been\\s+)?(?:[a-z]+\\s+){0,1}?(?P<v>[a-z]+)\\s+(?P<m>\\d+)', c, re.I) or re.search("\\beach of (?:his|her|their|the|its|[A-Z][a-z]+'s)?\\s*(?P<p>\\d+)\\s+(?:[a-z-]+\\s+){0,2}?(?:had\\s+)?(?:been\\s+)?(?P<v>[a-z]+)\\s+(?P<m>\\d+)", c, re.I) or re.search('\\b(?P<v>[a-z]+)\\s+(?P<m>\\d+)\\s+(?:[a-z-]+\\s+){0,3}?(?:into|to|onto|in|for)\\s+each of (?:the\\s+|his\\s+|her\\s+|their\\s+)?(?P<p>\\d+)', c, re.I)
        if me and len(數c) == 2:
            v = F(me.group('p')) * F(me.group('m'))
            去 = re.search('\\b(?:into|to|onto|in|for)\\s+each of (?:the\\s+|his\\s+|her\\s+|their\\s+)?\\d+\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+)', c, re.I)
            向 = '入' if re.search('\\b(?:gave|added|put|brought|dropped|poured)\\b', c, re.I) and re.search('\\b(?:into|to)\\b', c, re.I) and (not (去 and _幹(去.group(1)) not in 容)) else '出'
            操.append(('加', v if 向 == '入' else -v))
            用 += 2
            事記.append((向, v, None))
            步.append(f"{('In' if 向 == '入' else 'Out')}: {me.group('p')} × {me.group('m')} = {_串(v)}.")
            前事 = (向, v)
            continue
        if len(數c) != 1:
            return _拒('時序帳倒推', f'一個子句有 {len(數c)} 個數：{c[:50]}')
        if re.search('\\b(?:doubled|tripled|halved)\\b', c, re.I) or re.search('\\b(?:' + '|'.join(sorted(_分字, key=len, reverse=True)) + '|\\d+/\\d+)\\s+of\\s+', c, re.I):
            return _拒('時序帳倒推', f'一個子句同時有量和倍／分數，切不開：{c[:50]}')
        x = 數c[0]
        後 = c[x[1]:]
        向 = None
        mn = re.search('\\b' + _序中性 + '\\b[^.;]*?\\b(?:into|onto|in|inside|on)\\s+(?:the|that|this|its|his|her|their|a|an)\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+)\\b', c, re.I)
        if re.search('\\b(?:gave|gives|given|giving|handed|hands|sent|sends|paid|pays|lent|lends|brought|bought) (?:him|her|them|me|us)\\s+(?:\\$?\\d|a |an |the |another )', c, re.I):
            向 = '入'
        elif re.search('\\b(?:been|was|were|got|get|gets) paid\\b', c, re.I):
            向 = '入'
        elif re.search('\\b(?:was|were|been) given to\\b|\\b(?:was|were) (?:sold|handed|lent|donated) to\\b', c, re.I):
            向 = '出'
        elif re.search('\\b' + _丟處, c, re.I):
            向 = '出'
        elif re.match('\\s*\\$?\\d', c) and 前事 and (not re.search('\\b' + _序出 + '\\b|\\b' + _序入 + '\\b|\\b' + _序中性 + '\\b|\\b[a-z]+ed\\b', c, re.I)):
            向 = 前事[0]
        elif re.search('\\bfrom (?:the|that|this|its|his|her|their)\\b', c, re.I) and re.search('\\b(?:took|taken|received|handed|got|checked out|removed|picked|grabbed)\\b', c, re.I):
            向 = '出'
        elif mn and (not re.search('\\b' + _序出 + '\\b', c, re.I)):
            放進 = re.search('\\b(?:placed|put|dropped|poured|slipped|stacked|packed|loaded)\\b', mn.group(0), re.I) and re.search('\\b(?:into|in|inside)\\s', mn.group(0), re.I)
            向 = '入' if 放進 or _幹(mn.group(1)) in 容 else '出'
        else:
            o, i = (re.search('\\b' + _序出 + '\\b', c, re.I), re.search('\\b' + _序入 + '\\b', c, re.I))
            if o and (not i or o.start() < i.start()) and (not re.search('\\b(?:returned|tucked back|put back)\\b', c, re.I)):
                向 = '出'
            elif i:
                向 = '入'
        if 向 is None:
            return _拒('時序帳倒推', f'這筆讀不出是進還是出：{c[:50]}')
        v = x[2]
        mt = re.search('\\b(?:and\\s+)?(twice|three times|half|\\d+ times)\\s+as\\s+(?:many|much)\\b', 後, re.I)
        操.append(('加', v if 向 == '入' else -v))
        用 += 1
        事記.append((向, v, None))
        步.append(f"{('In' if 向 == '入' else 'Out')}: {_串(v)}.")
        if mt:
            k = _倍(mt.group(1)) if mt.group(1).lower() != 'half' else F(1, 2)
            操.append(('加', k * v if 向 == '入' else -k * v))
            事記.append((向, k, len(事記) - 1))
            步.append(f"{('In' if 向 == '入' else 'Out')}: {mt.group(1)} as many = {_串(k * v)}.")
        前事 = (向, v)
    for 種, k in 操:
        a, b = (a * k, b * k) if 種 == '乘' else (a, b + k)
    if re.search('\\b(?:in all|in total|altogether)\\b', 問, re.I) and (not any((種 == '乘' for 種, _ in 操))):
        return None
    if 末 is None or 用 != len(全數) or a == 0:
        return None
    mq = [x for x in _數(問)]
    if mq:
        if len(mq) != 1 or not 事記 or 事記[0][1] != mq[0][2]:
            return _拒('時序帳倒推', '問句的時點不是第一筆事件之前')
    P = (末 - b) / a
    if P <= 0 or (目 != 'dollar' and P.denominator != 1):
        return _拒('時序帳倒推', f'起始量算出 {_串(P)}（不是正整數）')
    步.append(f"Working backward: start × {_串(a)} {('+' if b >= 0 else '−')} {_串(abs(b))} = {_串(末)}, so start = {_串(P)}.")
    帳 = {'操': list(操), '末': 末, '目': 目}
    if 只加減:
        return {'答': P, '步': 步, '工具': ['時序帳倒推（起＝末＋出－入）', '倍事（k × 前一筆）'], '記': {'末': ('量', 末), '事': 事記, '目': 目}, '帳': 帳}
    return {'答': P, '步': 步, '工具': ['時序帳倒推（倍增／取分，一次方程反解）'], '帳': 帳}
_段序 = [('\\b(?:at dawn|at sunrise|when (?:he|she|they|it|[A-Z][a-z]+) woke up|early in the morning|first thing|(?:started|began|starts|begins) the (?:morning|day))\\b', 0.5), ('\\b(?:in the morning|this morning|that morning|during the morning|each morning)\\b', 1), ('\\bbefore lunch(?! ended| was over| began| started)\\b', 2), ('\\bby (?:lunch(?:time)?|noon|midday)\\b', 2.5), ('\\bbefore lunch (?:ended|was over)\\b', 3.5), ('\\bbefore (?:the )?afternoon\\b', 3.9), ('\\bbefore (?:the )?evening\\b|\\bbefore dinner\\b', 4.9), ('\\b(?:at noon|at lunch(?:time)?|during lunch|when lunch began|lunch began)\\b', 3), ('\\b(?:after lunch|in the afternoon|this afternoon|that afternoon|during the afternoon)\\b', 4), ('\\b(?:in the evening|this evening|that evening|at dinner(?:time)?|after dinner)\\b', 5), ('\\b(?:at night|that night|tonight|before bed(?:time)?)\\b', 6), ('\\b[A-Za-z]+day morning\\b', 1), ('\\b[A-Za-z]+day afternoon\\b', 4), ('\\b[A-Za-z]+day evening\\b', 5), ('\\b[A-Za-z]+day night\\b', 6)]

def _時序值(s):
    鐘 = re.search('\\b(?:at|by|until|before|after)\\s+(\\d{1,2})(?::(\\d{2}))?\\s*([ap])\\.?m\\.?', s, re.I)
    if 鐘:
        return (F(_鐘(鐘.group(1), 鐘.group(2), 鐘.group(3) + 'm')), '鐘', 鐘.group(0).split()[0].lower())
    日 = re.search('\\b(?:on\\s+)?(' + '|'.join(_週日) + ')\\b', s, re.I)
    d = _週日.index(日.group(1).lower()) * 10 if 日 else None
    for rx, v in _段序:
        if re.search(rx, s, re.I):
            return (F(d or 0) + F(v), '段', '')
    if d is not None:
        return (F(d) + (F(6) if re.search('\\bnight\\b', s, re.I) else F(5)), '段', '')
    return None

def 中間時點(q):
    _拒記.pop('中間時點', None)
    if not _開('思考迴圈_中間時點'):
        return None
    q = _數正規(q)
    if re.search('\\d:\\d\\d\\s*[ap]\\.?m', q, re.I):
        q = re.sub('(?i)\\b(at|by|until|before|after) noon\\b', '\\1 12:00 pm', q)
    q = re.sub('\\b([ap])\\.m\\.(?=\\s+[A-Z])', '\\1m.', q, flags=re.I)
    q = re.sub('\\b([ap])\\.m\\.', '\\1m', q, flags=re.I)
    句們 = [s for s in 題文正規.切句(q) if s]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    if not re.search('\\bhow (?:many|much)\\b', 問, re.I) or re.search('\\b(?:now|in the end|at the end|left at the end|altogether|in all|in total)\\b', 問, re.I):
        return None
    問標 = re.sub('\\bbefore (?:the )?(\\w+) (?:sales|deliveries|delivery|rush|game|class|shift)\\b', 'before the \\1', 問)
    問時 = _時序值(問標)
    if not 問時:
        return None
    問值, 問種, 問介 = 問時
    if 問種 == '段':
        if re.search('\\b(?:right )?after lunch (?:began|started)\\b|\\bat noon\\b|\\bat lunch', 問, re.I):
            問值 = F(3) + F(1, 10)
        elif re.search('\\bbefore lunch (?:ended|was over)\\b', 問, re.I):
            問值 = F(3) + F(1, 2)
        elif re.search('\\bbefore lunch\\b', 問, re.I):
            問值 = F(29, 10)
        elif not re.search('\\bbefore\\b', 問標, re.I):
            問值 += F(1, 2)
    elif 問介 == 'before':
        問值 -= F(1, 2)
    首 = 句們[0]

    def 非鐘數(s):
        return [x for x in _數(s) if not re.match('\\s*(?::\\d|[ap]\\.?m\\b)', s[x[1]:x[1] + 5], re.I) and (not re.search('\\d:$', s[max(0, x[0] - 2):x[0]]))]
    nums = 非鐘數(首)
    t0 = _時序值(首)
    if len(nums) != 1 or not t0:
        return None
    if t0[0] >= 問值:
        return None
    事們 = []
    for s in 句們[1:-1]:
        片們 = re.split(',? and (?=\\d)', s)
        if len(片們) > 1:
            頭 = re.match('[^\\d]*', 片們[0]).group(0)
            for rx, _ in _段序:
                頭 = re.sub(rx + ',?\\s*', '', 頭, flags=re.I)
            片們 = [片們[0]] + [頭 + p for p in 片們[1:]]
        for p in 片們:
            t = _時序值(p) or (_時序值(s) if len(片們) == 1 else None)
            if not 非鐘數(p):
                if re.search('\\b(?:some|several|a few|many)\\b', p, re.I):
                    return _拒('中間時點', '有事件的量沒寫（some／a few）')
                continue
            if not t:
                return _拒('中間時點', f'事件沒有時點：{p.strip()[:60]}')
            事們.append((t[0], p.strip().rstrip('.') + '.'))
    if not 事們:
        return None
    if any((t == 問值 for t, _ in 事們)):
        return _拒('中間時點', '有事件跟問句同一個時點，先後不清')
    if 問種 == '段' and re.search('\\b(?:in|during) the (?:morning|afternoon|evening)\\b|\\bthis (?:morning|afternoon|evening)\\b', 問, re.I) and any((int(t) == int(問值) and t % 10 == 問值 % 10 - F(1, 2) for t, _ in 事們)):
        return _拒('中間時點', '問句問的時段裡就有事件（in the afternoon），是那段開始還是結束不清')
    前事 = [p for t, p in 事們 if t < 問值]
    後事 = [p for t, p in 事們 if t > 問值]
    if not 後事:
        return None

    def 去時(s):
        s = re.sub('(?i),?\\s*\\b(?:on (?:' + '|'.join(_週日) + ')(?: night| morning| afternoon| evening)?|(?:by|at|before|after) \\d{1,2}(?::\\d{2})?\\s*[ap]\\.?m\\.?)\\b,?', '', s)
        s = re.sub('(?i)\\b(started|began|starts|begins) the (?:morning|day)\\b', '\\1', s)
        for rx, _ in _段序:
            s = re.sub('(?i),?\\s*' + rx + ',?', '', s)
        s = s.strip()
        s = re.sub('\\bhad (taken|given|sold|eaten|used|added|made|bought)\\b', lambda m: {'taken': 'took', 'given': 'gave', 'eaten': 'ate'}.get(m.group(1), m.group(1)), s)
        return s[0].upper() + s[1:]
    首2 = 去時(首)
    mz = re.match("(?:(?:A|An|The)\\s+)?((?:[A-Za-z']+\\s+){0,3}?[A-Za-z']+)\\s+(?:had|has|have|held|holds|contained|contains|made|baked|stocked|started|began|kept)\\b", 首2)
    if not mz:
        return None
    主詞 = mz.group(1).lower()
    新前 = []
    for p in 前事:
        p2 = 去時(p)
        if not re.match('(?:She|He|They|It|I|We)\\b', p2) and (not p2.lower().startswith(主詞)) and (not re.match('(?:The|the)\\s+' + re.escape(主詞.split()[-1]) + '\\b', p2)):
            向 = _向(p2)
            mn = re.search('(\\d+(?:\\.\\d+)?)\\s+((?:[a-z]+\\s+){0,2}?[a-z]+s?)\\b', p2)
            if not 向 or not mn or len(非鐘數(p2)) != 1:
                return _拒('中間時點', f'事件主詞不是起始量的主人，進出讀不出（{p2[:40]}）')
            p2 = f"It {('got' if 向 == '入' else 'lost')} {mn.group(1)} {mn.group(2)}."
        新前.append(p2)
    前事 = 新前
    mw = re.search('\\bhow (?:many|much)\\s+((?:[a-z]+\\s+){0,2}?[a-z]+?)\\s+(?:did|does|do|was|were|is|are|had|has|could)\\b', 問, re.I)
    if not mw:
        return None
    問2 = re.sub('(?i)\\s*\\b(?:right )?(?:after|before) lunch (?:began|started|ended|was over)\\b', '', 問)
    問2 = re.sub('(?i)\\s*\\bbefore (?:the )?\\w+ (?:sales|deliveries|delivery|rush|game|class|shift)\\b', '', 問2)
    問2 = 去時(問2[:-1].rstrip()) + ' now?'
    return {'順': ' '.join([首2] + [去時(p) for p in 前事] + [問2]), '前': len(前事), '後': len(後事)}
_中快 = {}

def 中間時點解(q):
    鍵 = (q, os.environ.get('思考迴圈_中間時點', '1'), os.environ.get('思考迴圈_數正規', '1'))
    if 鍵 in _中快:
        r, 因 = _中快[鍵]
        if 因:
            _拒記['中間時點'] = 因
        return r
    _拒記.pop('中間時點', None)
    r = _中間時點解本(q)
    if len(_中快) >= 8:
        _中快.pop(next(iter(_中快)))
    _中快[鍵] = (r, _拒記.get('中間時點'))
    return r

def _中間時點解本(q):
    x = 中間時點(q)
    if not x:
        return None
    try:
        import 吸附 as _吸
        r = _吸._解內續(x['順'])
        v = F(r['值']) if r and r.get('值') is not None else None
        if v is None:
            return _拒('中間時點', f"改成到那時點為止的順敘後算不出：{x['順'][:90]}")
        for m數 in re.finditer('(?<![\\d.:])\\d+(?:\\.\\d+)?(?![\\d.:])', x['順']):
            改 = x['順'][:m數.start()] + str(F(m數.group(0)) + 1) + x['順'][m數.end():]
            r2 = _吸._解內續(改)
            if not r2 or r2.get('值') is None or F(r2['值']) == v:
                return _拒('中間時點', f'數 {m數.group(0)} 沒進帳（改它答案不變）')
    except Exception:
        return None
    if v < 0:
        return _拒('中間時點', '算出負數')
    return {'答': v, '步': [f"Only the events before the asked time count ({x['前']} before, {x['後']} after are left out).", f"Rewritten: {x['順']}", f'Answer: {_串(v)}.'], '工具': ['中間時點（只取那時點之前的事件）']}

def 求(q):
    for f in (比例分配, 相對速率, 二元一次, 兩類合計, 平均速率, 比例尺, 同時再遇, 事件量加總, 平均反推, 周長求邊, 進出水, 中間時點解, 時序帳倒推, 百分鏈, 工作率, 每件期率, 面積扣除, 面積單價, 乘法鏈, 鏈扣, 周長扣口, 移轉差, 單位統一):
        try:
            x = f(q)
        except Exception:
            x = None
        if x:
            return x
    return None
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print(求(' '.join(sys.argv[1:])))
