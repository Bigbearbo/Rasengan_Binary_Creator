# -*- coding: utf-8 -*-
from __future__ import annotations
import math
import os
import re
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
    句們 = [s for s in re.split('(?<=[.!])\\s+', 本) if s.strip()]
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
_計標 = re.compile('\\b(?:plann?(?:ed|s|ing)?|intend(?:ed|s)?|expect(?:ed|s)?|hop(?:ed|es)|(?:was|were|is|are|had been) (?:supposed|scheduled|going)|meant|want(?:ed|s)|(?:plan|goal|target|aim) (?:was|is) to|aim(?:ed|s)?|wish(?:ed|es)?)\\s+to\\s+(?P<v>[a-z]+)(?:\\s+(?:up|out|in|away))?|\\b(?:had |has |have )?(?:budgeted|reserved) (?:for|on)|\\b(?:plan|goal|target) (?:was|is|of)|\\b(?:expected|anticipated|was expecting|were expecting|planned for|planned on)(?=\\s+(?:about\\s+)?\\$?\\d)', re.I)
_實標 = '\\b(?:but|instead|actually|really|only|ended up|in the end|in reality|however|turned out|wound up|at the last minute|eventually)\\b'
_計回 = '(?:than (?:(?:he|she|they|it|we|I|[A-Z][a-z]+|the [a-z]+) (?:had )?)?(?:planned|expected|intended|hoped|wanted|budgeted|meant|planned for|expected to)|than (?:the |his |her |their )?(?:plan|goal|target|budget)|than that|than (?:originally )?planned)'

def 計畫對實際(q):
    if not _開('思考迴圈_計畫實際'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or re.search('%|\\bpercent\\b|\\beach\\b|\\bper\\b', q, re.I):
        return None
    ms = list(_計標.finditer(本))
    if len(ms) != 1:
        return None
    m = ms[0]
    全數 = _數(本)
    if len(全數) not in (1, 2):
        return None
    mn = re.match('(?:\\s+[a-z]+){0,3}?\\s+(?:a total of\\s+|about\\s+)?(?P<d>\\$)?(?P<n>\\d+(?:\\.\\d+)?)\\s*(?P<x>[a-z]+)?', 本[m.end():], re.I)
    if not mn:
        return None
    N = F(mn.group('n'))
    計尾 = m.end() + mn.end()
    計單 = 'dollar' if mn.group('d') or (mn.group('x') or '').lower().startswith('dollar') else _幹((mn.group('x') or '').lower())
    if not 計單 or any((x[0] < m.start() for x in 全數)):
        return None
    後 = 本[計尾:]
    計動們 = [w.lower() for w in re.findall('[a-z]+', (m.groupdict().get('v') or '') + ' ' + 本[m.end():m.end() + mn.start('n')]) if w.lower() not in ('to', 'a', 'an', 'the', 'for', 'on', 'about', 'total', 'of', 'up', 'out', 'in', 'away', 'spend', 'have', 'get', 'be')]
    計動 = 計動們[-1] if 計動們 else None
    if len(全數) == 2:
        x = 全數[1]
        if x[0] < 計尾:
            return None
        片 = 本[x[1]:x[1] + 60]
        mk = re.match('\\s*(?:(?P<u1>[a-z]+)\\s+)?(?P<k>more|fewer|less|extra)\\b(?:\\s+(?P<u2>(?!than\\b)[a-z]+))?', 片)
        前 = 本[計尾:x[0]]
        if mk:
            尾 = 片[mk.end():]
            回 = re.match('[^.;?]{0,25}?' + _計回, 尾, re.I) or re.match('\\s*' + _計回, 片[mk.end('k'):], re.I)
            if not 回 and (not re.search('\\b(?:ended up|wound up|in the end|actually|instead|only|turned out|but)\\b', 前 + ' ' + 尾[:30], re.I)):
                return None
            if re.search('\\bthan\\b', 尾[:40], re.I) and (not 回):
                return None
            單 = mk.group('u1') or (mk.group('u2') if (mk.group('u2') or '').lower() not in ('in', 'at', 'on', 'for', 'to', 'of', 'by', 'this', 'that', 'the', 'and', 'than') else '') or ''
            if 單 and _幹(單.lower()) != 計單 and (not (計單 == 'dollar' and 單.lower().startswith('dollar'))):
                return None
            K = x[2]
            加 = mk.group('k').lower() in ('more', 'extra')
            A = N + K if 加 else N - K
            說 = f"Actual = plan {('+' if 加 else '−')} {_串(K)} = {_串(N)} {('+' if 加 else '−')} {_串(K)} = {_串(A)}."
        elif re.search(_實標, 前, re.I) or re.search(_實標, 本[x[0]:x[1] + 30], re.I) or (計動 and re.search('\\b(?:' + _動形(計動) + ')\\b', 前, re.I) and (not re.search('\\b(?:will|would|can|could|should|to)\\s+(?:[a-z]+\\s+)?$', 前, re.I))):
            mu = re.match('\\s*([a-z]+)', 本[x[1]:])
            錢x = bool(x[4]) or bool(mu and mu.group(1).lower().startswith('dollar'))
            if mu and re.fullmatch('[a-z]{3,}ed|came|went|did|were|was|got|ran|swam', mu.group(1).lower()):
                mu = None
            if 錢x != (計單 == 'dollar') or (not 錢x and mu and (_幹(mu.group(1).lower()) != 計單) and (mu.group(1).lower() not in ('of',))):
                return None
            if re.search('\\b(?:more|fewer|less|extra|another|each|every|times)\\b', 本[x[1]:x[1] + 25], re.I):
                return None
            A = x[2]
            說 = f'The actual amount is written out: {_串(A)}.'
        else:
            return None
    else:
        mr = re.search('\\b(?P<k>half|twice|double|triple|three times|a third|one third|a quarter)\\b(?:\\s+(?:as\\s+(?:many|much)|of\\s+(?:that|what|the plan|it)|that(?: many| much| amount)?|the (?:planned|expected) (?:amount|number)))', 後, re.I)
        if not mr or not re.search(_實標 + '|\\b[a-z]{3,}ed\\b|\\b(?:got|made|sold|read|ran|did|won|ate|bought|built|grew|caught|wrote|drew|swam|rode|took|gave|spent|found)\\b', 後[:mr.start()], re.I):
            return None
        k = {'half': F(1, 2), 'twice': F(2), 'double': F(2), 'triple': F(3), 'three times': F(3), 'a third': F(1, 3), 'one third': F(1, 3), 'a quarter': F(1, 4)}[mr.group('k').lower()]
        A = N * k
        說 = f"Actual = {mr.group('k')} of the plan = {_串(k)} × {_串(N)} = {_串(A)}."
    if A < 0 or (計單 != 'dollar' and A.denominator != 1):
        return None
    差問 = re.search('\\bhow (?:many|much)\\s+(?:[a-z]+\\s+)?(?P<w>more|fewer|less)\\b|\\bfall short\\b|\\bfell short\\b|\\bshort of\\b|\\bby how (?:many|much)\\b|\\bdifference\\b', 問, re.I)
    if 差問:
        w = (差問.group('w') or '').lower() if 差問.groupdict().get('w') else ''
        if w == 'more' and A <= N or (w in ('fewer', 'less') and A >= N) or (re.search('short', 差問.group(0), re.I) and A >= N):
            return None
        if not re.search('\\b(?:than|plan|planned|expected|intended|hoped|budget|goal|target|supposed|meant)\\b', 問, re.I):
            return None
        v = abs(A - N)
        步 = [f'Planned: {_串(N)} (a plan, not what happened).', 說, f'Difference = |{_串(A)} − {_串(N)}| = {_串(v)}.']
    else:
        if re.search('\\b(?:plan|planned|plans|intend|intended|expect|expected|hope|hoped|supposed|budget|budgeted|meant|want|wanted|going to|in all|total|altogether|together|left|remain)\\b', 問, re.I):
            return None
        if not re.search('\\bhow (?:many|much)\\b[^?]*\\b(?:did|does|do|was|were|is|are|has|have|had)\\b', 問, re.I):
            return None
        mq = re.search('\\bhow many\\s+([a-z]+)', 問, re.I)
        if mq and _幹(mq.group(1).lower()) != 計單 and (not (計單 == 'dollar' and mq.group(1).lower().startswith('dollar'))):
            return None
        v = A
        步 = [f'Planned: {_串(N)} (a plan, not what happened).', 說]
    if v <= 0:
        return None
    return {'答': v, '步': 步, '工具': ['計畫（不進帳，只當基準）', '比較（實際＝計畫 ± 差／倍）']}
_液 = '(?:liters?|litres?|gallons?|milliliters?|ml|cups?|quarts?|pints?)'
_進詞 = re.compile('\\b(?:flows? in(?:to)?|pours? in(?:to)?|poured in(?:to)?|fills?|filled|adds?|added|comes? in|enters?|pumped in(?:to)?|pumps? in(?:to)?|runs? in(?:to)?|drips?|dripped|dripping|into (?:a|an|the) (?:cup|glass|jar|box|bowl|bottle|pot|can)|in(?:to)? the (?:tank|pool|tub|bucket|barrel)|gets?|receives?|from (?:a|the) (?:pipe|tap|hose|faucet))\\b', re.I)
_出詞 = re.compile('\\b(?:flows? out|drains?|drained|leaks?|leaked|leaking|empties|emptied|pumped out|pumps? out|runs? out|out of the (?:tank|pool|tub|bucket|barrel)|evaporates?|removes?|removed|outlet|draining|loses?|lost|through (?:a|the) (?:leak|drain|hole)|lets? out)\\b', re.I)
_流單 = '(?:liters?|litres?|gallons?|milliliters?|millilitres?|ml|cups?|quarts?|pints?|ounces?|cubic (?:meters?|feet|centimeters?)|kilograms?|kg|pounds?|tons?|grams?)'
_分 = {'second': F(1, 60), 'minute': F(1), 'hour': F(60), 'day': F(1440)}

def _鐘(h, mi, ap):
    h = int(h) % 12 + (12 if (ap or '').lower().startswith('p') else 0)
    return F(h * 60 + int(mi or 0))

def _時長們(s):
    出 = []
    for m in re.finditer('\\b(?:from|between)\\s+(\\d{1,2})(?::(\\d{2}))?\\s*([ap]\\.?m\\.?)?\\s+(?:to|and|until|till)\\s+(\\d{1,2})(?::(\\d{2}))?\\s*([ap]\\.?m\\.?)?', s, re.I):
        a, b = (_鐘(m.group(1), m.group(2), m.group(3) or m.group(6)), _鐘(m.group(4), m.group(5), m.group(6)))
        if b <= a:
            return None
        出.append((b - a, m.start(), m.end()))
    for m in re.finditer('\\b(?:for|after|in|within|over)\\s+(?:(?P<n>\\d+(?:\\.\\d+)?)|(?P<a>an?|one)(?:\\s+full|\\s+whole)?|(?P<h>half an?))\\s+(?P<t>seconds?|minutes?|hours?|days?)\\b', s, re.I):
        if any((a <= m.start() < b for _, a, b in 出)):
            continue
        n = F(m.group('n')) if m.group('n') else F(1, 2) if m.group('h') else F(1)
        出.append((n * _分[m.group('t').lower().rstrip('s')], m.start(), m.end()))
    return 出

def 進出水(q):
    if not _開('思考迴圈_進出水'):
        return None
    q = re.sub('\\b([ap])\\.m\\.(?=\\s+[A-Z])', '\\1m.', q, flags=re.I)
    本, 問 = _切(re.sub('\\b([ap])\\.m\\.', '\\1m', q, flags=re.I))
    if not 問 or re.search('%|\\bpercent|\\bcapacity\\b|\\bfull\\b(?!\\s+day)', 本, re.I):
        return None
    率們 = list(re.finditer('(?P<r>\\d+(?:\\.\\d+)?)\\s+(?P<u>' + _流單 + ')(?:\\s+of\\s+[a-z]+)?\\s+(?:per|a|an|each|every)\\s+(?P<t>second|minute|hour|day)\\b', 本, re.I))
    率們 += [m for m in re.finditer('\\b(?:every|each|per)\\s+(?P<t>second|minute|hour|day)\\s*,?\\s+(?P<r>\\d+(?:\\.\\d+)?)\\s+(?P<u>' + _流單 + ')', 本, re.I) if not any((m.start() <= x.start() < m.end() or x.start() <= m.start() < x.end() for x in 率們))]
    率們.sort(key=lambda m: m.start())
    if not 率們 or len(率們) > 2:
        return None
    u = 率們[0].group('u').lower().rstrip('s')
    t單 = 率們[0].group('t').lower()
    if any((m.group('u').lower().rstrip('s') != u or m.group('t').lower() != t單 for m in 率們)):
        return None
    率位 = {m.start('r') for m in 率們}
    長們 = _時長們(本)
    問長 = _時長們(問)
    if 長們 is None or 問長 is None:
        return None
    時位 = [(a, b) for _, a, b in 長們]
    起們 = [x for x in _數(本) if x[0] not in 率位 and (not any((a <= x[0] < b for a, b in 時位))) and (not re.match(':\\d', 本[x[1]:x[1] + 3])) and (not re.search('\\d:$', 本[max(0, x[0] - 2):x[0]]))]
    if len(起們) == 1 and re.match('\\s*' + _流單, 本[起們[0][1]:], re.I):
        前 = 本[max(0, 起們[0][0] - 40):起們[0][0]]
        近 = 本[max(0, 起們[0][0] - 22):起們[0][0]]
        if re.search('\\bholds?\\b|\\bcan hold\\b|\\bcapacity\\b', 近, re.I) and (not re.match('\\s*' + _流單 + '(?:\\s+of\\s+[a-z]+)?\\s+(?:right\\s+)?now\\b', 本[起們[0][1]:], re.I)):
            return None
        if not re.search('\\b(?:has|had|have|contains?|contained|already|starts? (?:out )?with|started (?:out )?with|began with|begins with|held|with)\\b', 近, re.I) and (_出詞.search(前) or _進詞.search(前)):
            return None
        V = 起們[0][2]
    elif not 起們 and re.search('\\b(?:an? |the )?empty\\b|\\bstarts? (?:out )?empty\\b', 本, re.I):
        V = F(0)
    else:
        return None
    淨 = F(0)
    步 = [f'The tank starts with {_串(V)} {u}s.']
    上 = 0
    for m in 率們:
        a = max([本.rfind('.', 0, m.start()), 本.rfind(',', 0, m.start()), 上] + [本.rfind(w, 0, m.start()) + len(w) - 1 for w in (' and ', ' while ', ' but ', ' whereas ') if 本.rfind(w, 0, m.start()) >= 0])
        上 = m.end()
        前 = 本[max(0, a):m.start()]
        進, 出 = (bool(_進詞.search(前)), bool(_出詞.search(前)))
        if not 進 and (not 出):
            mm = re.match('[^.,;]*?(?=\\band\\b|[.,;]|$)', 本[m.end():])
            後 = mm.group(0) if mm else ''
            進, 出 = (bool(_進詞.search(後)), bool(_出詞.search(後)))
        if 進 == 出:
            return None
        r = F(m.group('r'))
        淨 += r if 進 else -r
        步.append(f"{('In' if 進 else 'Out')}: {_串(r)} {u}s per {t單}.")
    if len(率們) == 2:
        步.append(f'Net change = {_串(淨)} {u}s per {t單}.')
    問數 = [x for x in _數(問) if not any((a <= x[0] < b for _, a, b in 問長)) and (not re.match(':\\d', 問[x[1]:x[1] + 3])) and (not re.search('\\d:$', 問[max(0, x[0] - 2):x[0]]))]
    問鐘 = re.search('\\b(?:at|by)\\s+\\d{1,2}(?::\\d{2})?\\s*[ap]\\.?m\\.?', 問, re.I)
    if 問數 or len(長們) + len(問長) > 1:
        return None
    if len(長們) + len(問長) == 1:
        if not re.search('\\bhow (?:much|many)\\b', 問, re.I) or re.search('\\b(?:more|less|fewer|than|each|per|flow(?:ed|s)? (?:in|out)|leak(?:ed|s)?|drain(?:ed|s)?|lose|lost|add(?:ed)?|pump(?:ed)?)\\b', 問, re.I):
            return None
        if not re.search('\\b(?:in|inside)\\s+(?:the|her|his|their|a)\\b|\\bleft\\b|\\bremains?\\b|\\bremaining\\b|\\b(?:have|has|contain|contains|hold|holds)\\b|\\bnow\\b|\\bthen\\b|\\bthere\\b', 問, re.I) and (not 問鐘):
            return None
        mu = re.search('\\bhow many\\s+([a-z]+)', 問, re.I)
        if mu and (not re.match(_流單, mu.group(1), re.I)) and (mu.group(1).lower() != 'cubic'):
            return None
        if mu and mu.group(1).lower() != 'cubic' and (mu.group(1).lower().rstrip('s') != u):
            return None
        t = (長們 + 問長)[0][0] / _分[t單]
        v = V + 淨 * t
        步.append(f"After {_串(t)} {t單}s: {_串(V)} {('+' if 淨 >= 0 else '−')} {_串(abs(淨))} × {_串(t)} = {_串(v)} {u}s.")
    elif re.search('\\b(?:empty|run dry|be emptied)\\b', 問, re.I) and re.search('\\bhow (?:long|many (?:minutes|hours|seconds))\\b', 問, re.I):
        if 淨 >= 0:
            return None
        mq = re.search('\\bhow many (minutes|hours|seconds)\\b', 問, re.I)
        問時 = mq.group(1).lower().rstrip('s') if mq else t單
        v = V / -淨 * _時[t單] / _時[問時]
        步.append(f'Time to empty = {_串(V)} ÷ {_串(-淨)} = {_串(V / -淨)} {t單}s' + (f' = {_串(v)} {問時}s.' if 問時 != t單 else '.'))
    else:
        return None
    if v < 0 or not _有限(v):
        return None
    return {'答': v, '步': 步, '工具': ['進出水（淨率＝進－出）']}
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
        句們 = re.split('(?<=[.!;])\\s+', 本)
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
    from nltk.corpus import wordnet as wn
    import 事件框架 as _框
    sp, 原 = (m['sp'], wn.morphy(m['v'], 'v'))
    if wn.morphy(sp, 'n') in (None, sp) or not 原:
        return False
    return any((r.get('概念') == '移轉' and '前文唯一持有' in str((r.get('槽位對應') or {}).get('給方', '')) for r in _框.動詞概念(原)[0]))
_鏈排 = re.compile('%|\\$|\\bdollars?\\b|\\bcents?\\b|\\bpercent|\\bhalf\\b|\\bthirds?\\b|\\bquarters?\\b|\\btwice\\b|\\btimes\\b|\\bleft\\b|\\bremain|\\bgave\\b|\\bgives?\\b|\\bsold\\b|\\bsells?\\b|\\bate\\b|\\beats?\\b|\\blost\\b|\\bloses?\\b|\\bbroke\\b|\\bbreaks?\\b|\\baway\\b|\\bdonat|\\bshares?\\b|\\bshared\\b|\\bequally\\b|\\bevenly\\b|\\bdivide|\\bsplit\\b|\\baverage\\b|\\bfewer\\b|\\bless\\b|\\bremov|\\bspen[dt]\\b|\\bused up\\b', re.I)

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
    句們 = [s for s in re.split('(?<=[.!;])\\s+', 本) if s.strip()]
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
        句們 = [s for s in re.split('(?<=[.!;])\\s+', 本) if s.strip()]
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
        本2 = 本[:len(本) - len(re.split('(?<=[.!;])\\s+', 本)[-1])].strip()
        if _數(問):
            return None
    q2 = 本2 + f' How many {_複(目)} are there?'
    x = 乘法鏈(q2)
    擾 = []
    if not x:
        句們 = [s for s in re.split('(?<=[.!;])\\s+', 本2) if s.strip()]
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
_倒出 = '(?:sold|sells?|selling|spent|spends?|spending|gave away|gives away|giving away|gave|gives|giving|used|uses?|using|ate|eats?|eating|lost|loses?|losing|donated|donates?|donating|paid|pays?|paying|lent|lends?|mailed|sent|shipped|threw away|throws away|were borrowed|was borrowed|borrowed|took out|takes out)'
_倒入 = '(?:received|receives?|earned|earns?|found|finds?|was given|were given|collected|collects?|were returned|was returned|got|gets?)'
_倒問 = re.compile('\\b(?:at the (?:beginning|start)|at first|in the beginning|originally|initially|to (?:begin|start) with|(?:start|started|starts|begin|began|begins)(?: out)? with|before (?:spending|selling|giving|using|eating|losing|donating|paying|lending|buying|shopping)|before (?:he|she|they|it|[A-Z][a-z]+) (?:spent|sold|gave|used|ate|lost|donated|paid|went shopping))\\b')

def 倒推起點(q):
    if not _開('思考迴圈_倒推起點'):
        return None
    本, 問 = _切(q)
    if not 問 or _數(問) or (not _倒問.search(問)) or re.search('%|\\bpercent|\\bfraction|\\bhalf of\\b|\\beach\\b|\\bper\\b', q, re.I):
        return None
    if re.search('\\b(?:some|several|a few|a number of|a lot|others|the rest|more|fewer|less|than)\\b', 本, re.I):
        return None
    mu = re.search('\\bhow many ([a-z]+)', 問, re.I)
    錢 = bool(re.search('\\bhow much money\\b|\\bhow many dollars\\b|\\bhow much\\b.*\\b(?:have|had|start)', 問, re.I))
    if not mu and (not 錢):
        return None
    目 = 'dollar' if 錢 or (mu and _幹(mu.group(1)) == 'dollar') else _幹(mu.group(1))
    問人 = [w for w in re.findall(_名, 問) if _人名(w, q)]
    全數 = _數(本)
    if not 全數:
        return None
    句界 = [0] + [m.end() for m in re.finditer('[.!;]\\s+', 本)]
    末, 出, 入, 用 = ([], [], [], set())
    末記, 事記 = (None, [])
    步 = []
    for m in re.finditer('\\b(?:was|were|is|are)\\s+left\\s+with\\s+(?P<k>' + _K字2 + '|three times|\\w+ times|half)\\s+as\\s+(?:much|many)(?:\\s+[a-z]+)?\\s+as\\s+(?P<Z>' + _名 + ')\\b', 本):
        k = F(1, 2) if m.group('k').lower() == 'half' else _倍(m.group('k'))
        Z = m.group('Z')
        if k is None or not _人名(Z, q) or Z in 問人:
            return None
        zs = [x for x in 全數 if re.search('\\b' + Z + '\\s+(?:has|had|have|owns|owned|is left with|was left with)\\s+(?:only\\s+)?\\$?$', 本[max(0, x[0] - 30):x[0]])]
        if len(zs) != 1:
            return None
        末.append(k * zs[0][2])
        末記 = ('倍', k, zs[0][2], Z)
        用.add(zs[0][0])
        用 |= {x[0] for x in 全數 if m.start('k') <= x[0] < m.end('k')}
        步.append(f"{Z} has {_串(zs[0][2])}; at the end there is {m.group('k')} as much: {_串(k)} × {_串(zs[0][2])} = {_串(k * zs[0][2])}.")
    上 = None
    for x in 全數:
        if x[0] in 用:
            continue
        p0 = max((e for e in 句界 if e <= x[0]))
        前 = 本[p0:x[0]]
        後 = 本[x[1]:x[1] + 40]
        if x[4] and 目 != 'dollar' or (not x[4] and 目 == 'dollar' and (not re.match('\\s*dollars?\\b', 後, re.I))):
            return None
        if not x[4] and 目 != 'dollar' and (目 not in _字們(後)[:3]):
            return None
        if re.match('[^.,;]*?\\b(?:remained|remain|remains|were left|was left|are left|is left|left over|left)\\b', 後, re.I) or re.search('\\b(?:left with|remaining|still has|still had|only has|only had)\\s+(?:only\\s+)?\\$?$', 前, re.I):
            末.append(x[2])
            末記 = ('量', x[2])
            用.add(x[0])
            步.append(f'At the end: {_串(x[2])} {_複(目)}.')
            continue
        出s = [(m.end(), '出') for m in re.finditer('\\b' + _倒出 + '\\b', 前, re.I)] + [(m.end(), '入') for m in re.finditer('\\b' + _倒入 + '\\b', 前, re.I)]
        if not 出s:
            return None
        種 = max(出s)[1]
        (出 if 種 == '出' else 入).append(x[2])
        事記.append((種, x[2], None))
        基i = len(事記) - 1
        用.add(x[0])
        上 = (x[2], 種)
        步.append(f"{('Out' if 種 == '出' else 'In')}: {_串(x[2])} {_複(目)}.")
        句尾 = re.search('[.!;]', 本[x[1]:])
        句後 = 本[x[1]:x[1] + 句尾.start()] if 句尾 else 本[x[1]:]
        for mb in re.finditer('\\b(?:and|then|but)\\s+(?:\\w+\\s+)?(?P<k>' + _K字2 + '|three times|four times|\\w+ times|half)\\s+(?:as\\s+(?:many|much)|that\\s+(?:many|much)|that\\s+amount)\\b', 句後, re.I):
            k = F(1, 2) if mb.group('k').lower() == 'half' else _倍(mb.group('k'))
            if k is None:
                return None
            (出 if 種 == '出' else 入).append(k * x[2])
            事記.append((種, k, 基i))
            步.append(f"{('Out' if 種 == '出' else 'In')}: {mb.group('k')} as many = {_串(k)} × {_串(x[2])} = {_串(k * x[2])} {_複(目)}.")
            用 |= {y[0] for y in 全數 if x[1] + mb.start('k') <= y[0] < x[1] + mb.end('k')}
    _ = 上
    if len(末) != 1 or not (出 or 入) or len(用) != len(全數):
        return None
    if 問人 and (not re.search('\\b' + 問人[0] + '\\b', 本)):
        return None
    v = 末[0] + sum(出) - sum(入)
    if v <= 0 or (目 != 'dollar' and F(v).denominator != 1):
        return None
    步.append(f'Working backward: start = end + what went out − what came in = {_串(末[0])}' + ''.join((f' + {_串(a)}' for a in 出)) + ''.join((f' − {_串(a)}' for a in 入)) + f' = {_串(v)}.')
    return {'答': v, '步': 步, '工具': ['時序帳倒推（起＝末＋出－入）', '倍事（k × 前一筆）'], '記': {'末': 末記, '事': 事記, '目': 目}}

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
    for 句 in re.split('(?<=[.!?])\\s+', 本):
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

def 求(q):
    for f in (比例分配, 相對速率, 二元一次, 兩類合計, 平均速率, 比例尺, 同時再遇, 事件量加總, 平均反推, 周長求邊, 進出水, 百分鏈, 工作率, 每件期率, 面積扣除, 面積單價, 乘法鏈, 鏈扣, 周長扣口, 移轉差, 倒推起點, 單位統一):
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
