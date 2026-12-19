# -*- coding: utf-8 -*-
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
from fractions import Fraction as F
import 詞形通用 as G
import 子句拆 as _拆
import 問句提量 as _提
import 動向字典 as _向
import 數詞 as _數詞表
_數字 = {**_數詞表.一到(12), **_數詞表.冠}
_N = '(?P<N>\\$?\\d[\\d,]*(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_分 = '(?P<f>\\d+/\\d+|half|a third|one third|one-third|a quarter|one quarter|one-quarter|a fourth|one fourth|two thirds|two-thirds|three quarters|three-quarters|three fourths|\\d+%|\\d+ percent)'
_分值 = {'half': F(1, 2), 'a third': F(1, 3), 'one third': F(1, 3), 'one-third': F(1, 3), 'a quarter': F(1, 4), 'one quarter': F(1, 4), 'one-quarter': F(1, 4), 'a fourth': F(1, 4), 'one fourth': F(1, 4), 'two thirds': F(2, 3), 'two-thirds': F(2, 3), 'three quarters': F(3, 4), 'three-quarters': F(3, 4), 'three fourths': F(3, 4)}
_倍值 = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3, 'half': F(1, 2)}
_主 = "(?P<S>[A-Z][a-z]+(?: and [A-Z][a-z]+)?|The [a-z]+(?: [a-z]+)?|An? [a-z]+(?: [a-z]+)?|[A-Z][a-z]+'s [a-z]+(?: [a-z]+)?)"
_X = '(?P<X>(?:[a-z][a-z\\-]* ){0,2}[a-z][a-z\\-]*)'
_處 = '(?P<P>(?:the|a|an|his|her|their) (?:[a-z\\-]+ )?[a-z\\-]+)'

class 放棄(Exception):
    pass

def _數(s):
    s = s.replace(',', '').replace('$', '')
    if s in _數字:
        return F(_數字[s])
    return F(s)

def _f(s):
    s = s.lower()
    if s in _分值:
        return _分值[s]
    if s.endswith('%'):
        return F(s[:-1]) / 100
    if s.endswith(' percent'):
        return F(s.split()[0]) / 100
    return F(s)

def _物(x):
    ws = [w for w in x.lower().split() if w not in ('more', 'new', 'additional', 'extra', 'other', 'of', 'the', 'his', 'her', 'their', 'total')]
    if not ws:
        raise 放棄('沒有物名')
    h = ws[-1]
    r = G.讀法們(h)
    n = next((l for p, l, f in r if p == 'n'), None)
    return n or re.sub('s$', '', h)
_不定向 = {'assign', 'cast'}

def _方向(v):
    if v in _不定向 or (len(v) > 3 and v.rstrip('s') in _不定向):
        return None
    try:
        import 英文讀解 as ER
        r = ER._動類(v)
        L = ER._lem(v)
    except Exception:
        r, L = (None, v)
    if r in ('+', '到'):
        return '+'
    if r in ('-', '離'):
        return '-'
    try:
        import 字表 as _字表
        d字 = _字表.向(v)
        if d字:
            return d字
    except Exception:
        pass
    d, _ = _向.查(L, '')
    return d
_度量單位 = None

def _是度量(名):
    global _度量單位
    if _度量單位 is None:
        try:
            import 單位換算 as _U
            _度量單位 = set(_U.英文單位們()) - {'item', 'pair', 'dozen', 'cent', 'dime', 'nickel', 'day', 'week'}
        except Exception:
            _度量單位 = {'centimeter', 'meter', 'kilometer', 'millimeter', 'gram', 'kilogram', 'liter', 'milliliter'}
    w = 名.split()[-1].lower() if 名.split() else ''
    return w in _度量單位 or (w.endswith('s') and w[:-1] in _度量單位) or w in ('feet', 'inches')

class 表:

    def __init__(s):
        s.名 = {}
        s.行 = []
        s.t = 0
        s.有事件 = False
        s.x = 0
        s.持 = {}
        s.末物 = None
        s.末主 = None
        s.未知起 = []
        s.率 = []
        s.每 = []

    def 體(s, 字, 類='人'):
        k = 字.strip()
        k = re.sub('^(?:the|a|an|his|her|their) ', '', k, flags=re.I).lower()
        m所 = re.fullmatch("([a-z]+)'s? ([a-z]+(?: [a-z]+)?)", k) if "'" in k else None
        if m所:
            k = f'{m所.group(2)} of {m所.group(1)}'
        if k not in s.名 and 類 == '位置' and (' ' not in k):
            同頭 = [k2 for k2, v2 in s.名.items() if v2[1] == '位置' and k2.split()[-1] == k and (not k2.startswith('物:'))]
            if len(同頭) == 1:
                return s.名[同頭[0]][0]
        if k not in s.名:
            if k in ('they', 'he', 'she', 'them', 'him'):
                raise 放棄('代名詞指不回去（不替代名詞開帳）：' + k)
            s.名[k] = (f"{('處' if 類 == '位置' else '人')}{len(s.名) + 1}", 類)
        return s.名[k][0]

    def 物(s, x):
        ws = x.lower().split()
        if not hasattr(s, '別'):
            s.別 = {}
        if 'of' in ws[1:-1] or (len(ws) >= 3 and ws[-2] == 'of'):
            i = ws.index('of')
            try:
                s.別[_物(' '.join(ws[:i]))] = _物(' '.join(ws[i + 1:]))
            except 放棄:
                pass
        o = _物(x)
        o = s.別.get(o, o)
        if getattr(s, '帶形', False):
            前 = [w for w in ws if w not in ('more', 'new', 'additional', 'extra', 'other', 'of', 'the', 'his', 'her', 'their', 'total', 'a', 'an')]
            if 'of' not in ws and len(前) >= 2:
                o = ' '.join(前[:-1] + [o])
        s.末物 = o
        k = '物:' + o
        if k not in s.名:
            s.名[k] = (f'物{len(s.名) + 1}', '物')
        return (s.名[k][0], o)

    def 新(s, v=None):
        s.x += 1
        return f'x{s.x}={v}' if v is not None else f'y{s.x}'

    def 記持(s, o, e):
        s.持.setdefault(o, [])
        if e not in s.持[o]:
            s.持[o].append(e)

    def 文(s, 問行):
        有量 = set(re.findall('^t0 量\\((\\S+?), (\\S+?),', '\n'.join(s.行), re.M))
        比 = set()
        for a, b, o in re.findall('比較\\((\\S+?), (\\S+?), (\\S+?),', '\n'.join(s.行)):
            比 |= {(x_.split('.')[0], o) for x_ in (a, b) if '@t' not in x_ or x_.endswith('@t0')}
        補 = []
        for L in s.行:
            for 甲, 乙, o in re.findall('移[轉動]\\((\\S+?) -> (\\S+?), (\\S+?),', L):
                for e in (甲, 乙):
                    if e != '外' and (e, o) not in 有量 and ((e, o) not in 比):
                        有量.add((e, o))
                        補.append(f't0 量({e}, {o}, 0)        # 【預設】沒說起始量，從 0 算起')
        s.行 = 補 + s.行
        頭 = []
        for 字, (代, 類) in s.名.items():
            if 類 == '物':
                頭.append(f'名 {代} = {字[2:]} ; ' + ('可數 可分' if _是度量(字[2:]) else '可數 不可分') + (' 可負' if 字[2:] in getattr(s, '可負', ()) else ''))
            else:
                頭.append(f'名 {代} = {字} ; {類}')
        return '\n'.join(頭 + s.行 + 問行)

def _代名(句們):
    out, 末 = ([], None)
    for t in 句們:
        m = re.match('^(?:Then |Later |Next |After that,? |Afterwards,? )?(He|She|They)\\b', t)
        if m and m.group(1) == 'They' and re.match('^\\s+(?:all |both |each |also |then |normally |usually |only |just |now |originally )*(?:cost|costs|sell|sells|sold|are priced|were priced|are normally|are \\$|were \\$|are on sale|were on sale|go for|went for)\\b', t[m.end(1):]):
            m = None
        if m and 末:
            t = t[:m.start(1)] + 末 + t[m.end(1):]
        m2 = re.match("^(?:[A-Z][a-z]+ ){0,2}?([A-Z][a-z]+)(?:'s)?\\b", t)
        mm = re.match('^(?:Then |Later |On [A-Z][a-z]+,? |In the [a-z]+,? )?([A-Z][a-z]+)\\b(?= (?:has|had|have|is|was|[a-z]+s|[a-z]+ed|bought|ate|gave|took|found|lost|sold|made|got|read|ran|went)\\b)', t)
        if mm and mm.group(1) not in ('There', 'The', 'Each', 'Every', 'On', 'In', 'Then', 'Later', 'If', 'It', 'This', 'That', 'After', 'A', 'An'):
            末 = mm.group(1)
        out.append(t)
    return out
_時位 = '(?P<U>day|week|hour|month|year|minute|second|night|morning|weekday|trip|time|game|class|visit|session|shift)'
_換 = {('week', 'day'): 7, ('hour', 'minute'): 60, ('minute', 'second'): 60, ('year', 'month'): 12, ('year', 'week'): 52, ('day', 'hour'): 24}

def _套率(T, r, M, U):
    k = 1
    if U != r['U']:
        if (U, r['U']) in _換:
            k = _換[U, r['U']]
        else:
            return False
    T.t += 1
    n = T.新(M * k)
    甲, 乙 = ('外', r['主']) if r['方'] == '+' else (r['主'], '外')
    T.行.append(f"t{T.t} 重複({n}, 移轉({甲} -> {乙}, {r['物']}, {T.新(r['值'])}))")
    T.記持(r['物名'], r['主'])
    r['用'] = True
    T.有事件 = True
    return True

def _率(T, s):
    m = re.match('^(?:Each|Every) (?P<A>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:has|have|had|contains|holds|weighs|costs|is|needs|uses|takes|makes|gives|produces|comes with)(?: him| her| them| you)? ' + _N + ' ' + _X + '$', s)
    if m:
        T.每.append({'A': _物(m.group('A')), 'B': _物(m.group('X')), 'N': _數(m.group('N'))})
        T.末物 = _物(m.group('X'))
        return True
    m = re.match('^' + _主 + ' (?P<V>[a-z]+)(?: up| out| away)? ' + _N + '(?: ' + _X + ')? (?:per|each|every|a|an) ' + _時位 + 's?(?: for (?P<M>\\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?P<U2>[a-z]+?)s?)?$', s) or re.match('^' + _主 + ' (?P<V>[a-z]+)(?: up| out| away)? ' + _N + '(?: ' + _X + ')? (?:per|each|every|a|an) ' + _時位 + 's?(?P<M>)(?P<U2>)$', s)
    if m:
        V = m.group('V')
        方 = _方向(V)
        if 方 not in ('+', '-'):
            方 = '+' if V in ('earns', 'earn', 'earned', 'makes', 'make', 'made', 'reads', 'read', 'runs', 'run', 'ran', 'walks', 'walk', 'walked', 'writes', 'wrote', 'types', 'typed', 'drives', 'drove', 'paints', 'painted', 'bakes', 'baked', 'produces', 'produced', 'catches', 'caught', 'saves', 'saved', 'practices', 'works', 'worked', 'jogs', 'swims') else None
        if 方 is None:
            raise 放棄('率的動詞方向不知：' + V)
        X = m.group('X')
        if X is None and (not m.group('N').startswith('$')):
            raise 放棄('率沒有物名')
        o, on = T.物(X if X else 'dollar')
        類 = '位置' if re.match('^(?:The|A|An) (?!dog|cat|boy|girl|man|woman|teacher|farmer|baker)', m.group('S')) else '人'
        a = T.體(m.group('S'), 類)
        T.末主 = a
        r = {'主': a, '物': o, '物名': on, '值': _數(m.group('N')), 'U': m.group('U'), '方': 方, '用': False}
        T.率.append(r)
        T.記持(on, a)
        if m.group('M'):
            if not _套率(T, r, _數(m.group('M')), m.group('U2')):
                raise 放棄('率的時段單位對不上')
        return True
    m = re.match('^(?:' + _主 + ' (?:[a-z]+ )?)?(?:for|in|over|after) (?P<M>\\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?P<U2>[a-z]+?)s?$', s)
    if m and T.率:
        未 = [r for r in T.率 if not r['用']]
        if 未 and all((_套率(T, r, _數(m.group('M')), m.group('U2')) for r in 未)):
            return True
    return False

def _句(T, t):
    s = t.strip().rstrip('.')
    s = re.sub('^(?:Then|Later|Next|Finally|Also|So|Now|However|Afterwards|After that),? ', '', s)
    s = re.sub("^(?:On|In|At|During|Every|This|Last|That) [A-Za-z' ]{2,24}, ", '', s)
    s = re.sub('^(?:On (?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|In the (?:morning|afternoon|evening)|Yesterday|Today),? ', '', s)
    s = s[:1].upper() + s[1:]
    低 = s.lower()
    if not re.search('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|half|twice|third|quarter|double|triple)\\b', 低):
        return
    if _率(T, s):
        return
    if re.search('\\b(?:each|every|per|if|when|while|because|until|unless|average|ratio|percent of the time)\\b', 低) or re.search('\\ban? (?:day|week|hour|month|year|minute)\\b', 低):
        raise 放棄('率／條件句這版不寫：' + s[:50])
    m = re.match('^' + _主 + ' (?:has|have|had|[a-z]+(?:s|ed)|scored|ate|read|sold|bought|made|got|caught|found|picked) ' + _N + ' (?P<d>more|fewer|less) ' + _X + ' than ' + '(?P<T>[A-Z][a-z]+|the [a-z ]+?)(?: (?:does|did|has|had|do))?$', s)
    if m:
        a, b = (T.體(m.group('S')), T.體(m.group('T')))
        o, on = T.物(m.group('X'))
        v = _數(m.group('N'))
        if m.group('d') == 'more':
            T.行.append(f't{T.t} 比較({a}, {b}, {o}, 差 {T.新(v)})')
        else:
            T.行.append(f't{T.t} 比較({b}, {a}, {o}, 差 {T.新(v)})')
        T.記持(on, a)
        T.記持(on, b)
        return
    m = re.match('^' + _主 + ' (?:has|have|had|[a-z]+(?:s|ed)|scored|ate|read|sold|bought|made|got|caught|found|picked) (?P<k>' + '\\d+(?:\\.\\d+)?|two|three|four|five|six|seven|eight|nine|ten' + ')? ?(?P<w>times|twice|double|triple|thrice|half) as (?:many|much) ' + _X + ' as (?P<T>[A-Z][a-z]+|the [a-z ]+?)(?: (?:does|did|has|had|do))?$', s)
    if m and (m.group('k') or m.group('w') != 'times'):
        a, b = (T.體(m.group('S')), T.體(m.group('T')))
        o, on = T.物(m.group('X'))
        k = _數(m.group('k')) if m.group('k') else _倍值[m.group('w')]
        T.行.append(f't{T.t} 比較({a}, {b}, {o}, 倍 {k})')
        T.記持(on, a)
        T.記持(on, b)
        return
    if re.search('\\b(?:than|times|twice|as many|as much)\\b', 低):
        raise 放棄('比較寫法這版不認：' + s[:50])
    m = re.match('^' + _主 + ' (?P<V>[a-z]+)(?: (?:away|out|up))? ' + _分 + ' of (?:the |his |her |their |those |these )?(?P<R>them|it|what (?:is|was) left|the rest|the remaining [a-z]+|[a-z][a-z\\- ]*?)(?: (?:he|she|they|it) (?:has|had|have)(?: left)?)?(?: (?:to|from|for|with|on|in|at) .*)?$', s)
    if m:
        方 = _方向(m.group('V'))
        if 方 not in ('+', '-'):
            raise 放棄('分數事件的動詞方向不知：' + m.group('V'))
        a = T.體(m.group('S'))
        R = m.group('R')
        if R in ('them', 'it', 'the rest') or R.startswith('what ') or R.startswith('the remaining'):
            if not T.末物:
                raise 放棄('分數指代沒有前文的物')
            o, on = T.物(T.末物)
        else:
            o, on = T.物(R)
        主 = a if a in T.持.get(on, []) else (T.持.get(on) or [a])[0]
        f = _f(m.group('f'))
        y = T.新()
        T.行.append(f'量 {y} = ?')
        前 = T.t
        T.t += 1
        T.行.append(f't{T.t} 比較({主}.{o}@t{前}, {y}, {o}, 倍 {1 / f})')
        T.行.append(f't{T.t} ' + (f'移轉({主} -> 外, {o}, {y})' if 方 == '-' else f'移轉(外 -> {主}, {o}, {y})'))
        T.有事件 = True
        return
    if re.search('\\b(?:half|third|quarter|fourth)\\b|\\d/\\d|%', 低):
        raise 放棄('分數寫法這版不認：' + s[:50])
    m = re.match('^' + _N + '(?P<more> more| new| additional)? ' + _X.replace('{0,2}', '{0,1}?') + ' (?P<V>(?!away\\b|off\\b|out\\b|home\\b)[a-z]+)(?P<prt> away| off| out| home| in)?(?: (?:from|to|into|onto|on|in|at) .*)?$', s)
    if m and m.group('V') not in ('are', 'were', 'is', 'was', 'have', 'has', 'had'):
        o, on = T.物(m.group('X'))
        持 = T.持.get(on, [])
        prt = (m.group('prt') or '').strip()
        方 = '-' if prt in ('away', 'off', 'out', 'home') else '+' if m.group('more') or prt == 'in' else _方向(m.group('V'))
        if len(持) == 1 and 方 in ('+', '-'):
            e = 持[0]
            移 = '移動' if any((v == (e, '位置') for v in T.名.values())) else '移轉'
            T.t += 1
            v = T.新(_數(m.group('N')))
            T.行.append(f't{T.t} {移}({e} -> 外, {o}, {v})' if 方 == '-' else f't{T.t} {移}(外 -> {e}, {o}, {v})')
            T.有事件 = True
            return
    m = re.match('^There (?:are|were|is|was) (?:only |a total of |originally )?' + _N + ' ' + _X + '(?: (?:left )?(?:in|on|at|inside) ' + _處 + ')?$', s) or re.match('^' + _N + ' ' + _X + ' (?:are|were|is|was) (?:[a-z]+ing )?(?:in|on|at|inside) ' + _處 + '$', s)
    if m:
        e = T.體(m.group('P'), '位置') if m.groupdict().get('P') else T.體('那裡', '位置')
        o, on = T.物(m.group('X'))
        T.行.append(f"t{T.t} 量({e}, {o}, {T.新(_數(m.group('N')))})")
        T.記持(on, e)
        return
    m = re.match('^' + _主 + ' (?:has|have|had|owns|contains|holds|started with|starts with|began with) (?:a total of |only |exactly )?' + _N + ' ' + _X + "(?: (?:in|on|at) [a-z' ]+)?$", s)
    if m:
        類 = '位置' if re.match('^(?:The|A|An) ', m.group('S')) else '人'
        e = T.體(m.group('S'), 類)
        o, on = T.物(m.group('X'))
        T.行.append(f"t{T.t} 量({e}, {o}, {T.新(_數(m.group('N')))})")
        T.記持(on, e)
        T.末主 = e
        return
    m = re.match('^' + _主 + ' (?P<V>[a-z]+)(?P<prt> (?:away|out|up|off))? ' + _N + '(?: (?:more|additional|extra|new|of (?:the|his|her|their|those|these)))?(?: ' + _X + ')?(?: (?P<pp>to|from|for|with|on|in|at|off|into|out) (?P<T>.+))?$', s)
    if m:
        V, prt = (m.group('V'), (m.group('prt') or '').strip())
        X = m.group('X')
        if X and X.split()[0] in ('to', 'from', 'for', 'with', 'on', 'in', 'at', 'off', 'into', 'of'):
            X = None
        if X:
            o, on = T.物(X)
        elif T.末物:
            o, on = T.物(T.末物)
        else:
            raise 放棄('事件沒有物名')
        類 = '位置' if re.match('^(?:The|A|An) (?!dog|cat|boy|girl|man|woman|teacher|farmer|baker)', m.group('S')) else '人'
        a = T.體(m.group('S'), 類)
        方 = '-' if prt in ('away', 'out', 'off') else _方向(V)
        if 方 not in ('+', '-') and getattr(T, '問剩', False):
            方 = '-'
            T.推測 = getattr(T, '推測', []) + [f'動詞 {V} 方向不知，問句問剩下 → 當成用掉']
        if 方 not in ('+', '-'):
            raise 放棄('動詞方向不知：' + V)
        v = T.新(_數(m.group('N')))
        對 = None
        pp, tt = (m.group('pp'), m.group('T') or '')
        if pp in ('to', 'from') and re.match('^(?:his |her |their )?(?:[A-Z][a-z]+|friend|brother|sister|mother|father|mom|dad|neighbor|teacher)\\b', tt):
            對 = T.體(re.match('^(?:his |her |their )?([A-Za-z]+)', tt).group(1))
        T.t += 1
        持 = T.持.get(on, [])
        主 = a if a in 持 or not 持 or 對 else 持[0] if len(持) == 1 else a
        mp = re.search('\\b(?:from|off of|off|out of) (the [a-z]+(?: [a-z]+)?)$', (pp or '') + ' ' + tt) if tt else None
        if mp and a not in 持:
            k = re.sub('^the ', '', mp.group(1))
            if k in T.名 and T.名[k][1] == '位置':
                主, 方 = (T.名[k][0], '-')
        移 = '移轉' if not any((T.名[k][0] == 主 and T.名[k][1] == '位置' for k in T.名)) else '移動'
        if 方 == '-':
            T.行.append(f"t{T.t} {移}({主} -> {對 or '外'}, {o}, {v})")
        else:
            T.行.append(f"t{T.t} {移}({對 or '外'} -> {主}, {o}, {v})")
        T.記持(on, 主)
        if 對:
            T.記持(on, 對)
        T.有事件 = True
        T.末主 = a
        return
    raise 放棄('寫不成表：' + s[:60])

def _每乘(T, on):
    for e in T.每:
        if e['B'] == on and (not e.get('用')):
            持 = T.持.get(e['A'], [])
            if len(持) == 1:
                ok, _ = T.物(e['B'])
                ak, _ = T.物(e['A'])
                T.t += 1
                T.行.append(f"t{T.t} 重複({持[0]}.{ak}@t{T.t - 1}, 移轉(外 -> {持[0]}, {ok}, {T.新(e['N'])}))")
                T.記持(on, 持[0])
                e['用'] = True

def _問(T, q):
    s = q.strip()
    m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|will|would|can|could) (?P<S>[A-Z][a-z]+|the [a-z]+|he|she|they) (?P<V>[a-z]+)(?: [a-z]+)? (?:in|after|over|for|during) (?P<M>\\d+|one|two|three|four|five|six|seven|eight|nine|ten|a|an) (?P<U2>[a-z]+?)s?\\?$', s)
    if m and T.率:
        o, on = T.物('dollar' if m.group('X') in ('money', 'much money') else m.group('X'))
        未 = [r for r in T.率 if not r['用'] and r['物名'] == on]
        if not 未:
            raise 放棄('問的物沒有率')
        for r in 未:
            if not _套率(T, r, _數(m.group('M')), m.group('U2')):
                raise 放棄('問句時段的單位對不上')
        持 = T.持.get(on, [])
        if len(持) == 1:
            return [f'問 {持[0]}.{o} @ t{T.t}']
        y = T.新()
        return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{e}.{o}' for e in 持)) + ')', f'問 {y}']
    if any((not r['用'] for r in T.率)):
        raise 放棄('有率沒套上時段')
    mx = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|will|would|are|were|is|was)\\b', s)
    if mx and T.每:
        try:
            _每乘(T, _物(mx.group('X')))
        except 放棄:
            pass
    m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:does|did|do|will|would) (?P<S>[A-Z][a-z]+|the [a-z]+|he|she|they) (?:have|has|had|own|still have)(?: (?:left|now|remaining|in the end|at the end|altogether|in total|in all))*\\?$', s)
    if m and m.group('S') not in ('they',):
        o, on = T.物(m.group('X'))
        S = m.group('S')
        e = T.末主 if S in ('he', 'she') else T.體(S)
        if not e:
            raise 放棄('問句主詞沒有前文')
        return [f'問 {e}.{o} @ t{T.t}']
    m = re.match('^How (?:many|much) (?P<X>[a-z][a-z\\- ]*?) (?:are|were|is|was|will be|does|did|do) (?:there |they have |they |[A-Z][a-z]+ have |[a-z]+ )?(?:still |now )?(?:left|remaining|in total|altogether|in all|there|remain|have left)(?: (?:in|on|at|for|before|to) .*)?\\?$', s) or re.match('^How many (?P<X>[a-z][a-z\\- ]*?) (?:are|were) (?:left|remaining|there)(?: .*)?\\?$', s)
    if m:
        o, on = T.物(m.group('X'))
        持 = T.持.get(on, [])
        if not 持:
            raise 放棄('問的物沒有帳')
        if len(持) == 1:
            return [f'問 {持[0]}.{o} @ t{T.t}']
        y = T.新()
        return [f't{T.t} 加總({y}=?, ' + ', '.join((f'{e}.{o}' for e in 持)) + ')', f'問 {y}']
    raise 放棄('問句這版不認：' + s[:60])

def 造(q):
    q1, _r = _提.整題(q)
    句 = 題文正規.切句(re.sub('\\s+', ' ', q1).strip(), '舊一格前瞻錢數')
    if not 句 or not 句[-1].endswith('?'):
        return (None, '最後一句不是問句')
    短 = []
    for s in 句[:-1]:
        p, _說 = _拆.拆(s)
        短 += p
    短 = _代名(短)
    T = 表()
    T.問剩 = bool(re.search('\\b(?:left|remaining|remain|still)\\b', 句[-1]))
    try:
        for s in 短:
            _句(T, s)
        問行 = _問(T, 句[-1])
    except 放棄 as e:
        return (None, str(e))
    except Exception as e:
        return (None, '例外 ' + repr(e)[:60])
    if not T.行:
        return (None, '沒有可寫的句子')
    return (T.文(問行), 'ok')

def 解(q):
    表文, 說 = 造(q)
    if 表文 is None:
        return (None, 說)
    import 因果模擬 as CS
    try:
        R = CS.模擬(表文)
    except Exception as e:
        return (None, '模擬例外 ' + repr(e)[:80] + '\n' + 表文)
    if R and R[0].get('判') == '答':
        return (R[0].get('值'), 表文)
    return (None, '模擬不答：' + str(R[0].get('拒因') if R else '')[:60] + '\n' + 表文)
if __name__ == '__main__':
    import sys
    for x in sys.argv[1:]:
        v, t = 解(x)
        print(v)
        print(t)
