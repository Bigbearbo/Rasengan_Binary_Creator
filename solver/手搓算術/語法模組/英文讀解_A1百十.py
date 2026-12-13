# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
_我 = 'A1線第一一〇任'

def 開(名=''):
    if os.environ.get('A1百十', '1') in ('0', '', 'false', 'False'):
        return False
    return not 名 or os.environ.get(f'A1百十_{名}', '1') not in ('0', 'false', 'False')

def _A88():
    import 英文讀解_A1八八 as A88
    return A88

def _A87():
    import 英文讀解_A1八七 as A87
    return A87

def _ER():
    import 英文讀解 as ER
    return ER
_週 = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
_序 = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh']
_數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'both': 2}
_星R = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'
_段R = '(?:day|week|month|year|night|game|round|hour|session|trip|visit)'
_範圍式們 = [('星', re.compile('(?i),?\\s+(?:from|between) (?:on )?(?P<a>' + _星R + ') (?:to|through|thru|until|till|and) (?:on )?(?P<b>' + _星R + ')\\b')), ('序', re.compile('(?i),?\\s+(?:from|between) the (?P<a>first|second|third|fourth|fifth|sixth) (?:(?P<u>' + _段R + ') )?(?:to|through|until|and) the (?P<b>second|third|fourth|fifth|sixth|seventh|last) (?P<u2>' + _段R + ')s?\\b')), ('數', re.compile('(?i),?\\s+(?:in total |altogether )?(?:over|in|during|for|across|on) (?:the|these|those|all|all the|both)? ?(?P<n>two|three|four|five|six|seven|both|\\d) (?P<u>' + _段R + ')s\\b')), ('數', re.compile('(?i),?\\s+(?:on|over|in|during) (?P<n>both) (?P<u>' + _段R + ')s\\b')), ('週', re.compile('(?i),?\\s+(?:during|over|in|for|throughout) (?:the|this|that) (?:whole |entire )?(?P<w>week|weekend)\\b|,?\\s+(?P<w2>this week)\\b'))]

def 前寫(q):
    if not 開('範圍'):
        return q
    return re.sub('(^|[.!?]\\s+)One (' + _星R + '|morning|afternoon|evening|night)\\b', '\\1On \\2', q)

def _範圍(問):
    for 型, rx in _範圍式們:
        m = rx.search(問)
        if m:
            return (m, 型)
    return None

def _範圍鍵(m, 型, 身鍵):
    if 型 == '星':
        a, b = (_週.index(m.group('a').lower()), _週.index(m.group('b').lower()))
        if b <= a:
            return None
        return set(_週[a:b + 1])
    if 型 == '序':
        u = (m.group('u') or m.group('u2')).lower()
        a = _序.index(m.group('a').lower())
        bb = m.group('b').lower()
        if bb == 'last':
            同段 = sorted((_序.index(k.split()[0]) for k in 身鍵 if k.endswith(' ' + u) and k.split()[0] in _序))
            if not 同段:
                return None
            b = 同段[-1]
        else:
            b = _序.index(bb)
        if b <= a:
            return None
        return {f'{x} {u}' for x in _序[a:b + 1]}
    if 型 == '數':
        n = m.group('n').lower()
        n = _數.get(n) or int(n)
        u = m.group('u').lower()
        if len(身鍵) != n:
            return None
        if u == 'day' and (not all((k in _週 or k.endswith(' day') for k in 身鍵))):
            return None
        if u != 'day' and (not all((k.endswith(' ' + u) for k in 身鍵))):
            return None
        return set(身鍵)
    if 型 == '週':
        w = (m.group('w') or m.group('w2') or '').lower()
        if w == 'weekend':
            return set(身鍵) if 身鍵 and 身鍵 <= {'saturday', 'sunday'} else None
        return set(身鍵) if 身鍵 and 身鍵 <= set(_週) else None
    return None

def 範圍改寫(t):
    if not 開('範圍'):
        return None
    A87, A88 = (_A87(), _A88())
    句們 = A87._句(t)
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    x = _範圍(問)
    if not x:
        return None
    m, 型 = x
    問2 = (問[:m.start()] + 問[m.end():]).strip()
    if A88._時鍵們(問2):
        return None
    身鍵 = set()
    for s in 句們[:-1]:
        if re.search('\\d', s):
            k = A88._時鍵們(s)
            if len(k) > 1:
                return None
            身鍵 |= k
    if not 身鍵:
        return None
    範 = _範圍鍵(m, 型, 身鍵)
    if not 範 or 身鍵 != 範:
        return None
    for s in 句們[:-1]:
        if re.search('\\d', s) and (not A88._時鍵們(s)):
            return None
    問2 = re.sub('\\s*\\?$', '', 問2)
    if not A88._合問.search(問2):
        問2 += ' in total'
    t2 = ' '.join(句們[:-1] + [問2 + '?'])
    return A88._去時(t2)

def 範圍算(q):
    if not 開('範圍'):
        return None
    A87, A88 = (_A87(), _A88())
    if not _範圍(A87._句(q)[-1] if A87._句(q) else q):
        return None
    q1 = 前寫(q)
    try:
        s, 邊們 = A88.改寫(q1)
    except A88._拒 as e:
        if '沒有關係詞' not in str(e):
            return None
        s, 邊們 = (A87._正規(q1), [])
    t2 = 範圍改寫(s)
    if not t2:
        return None
    try:
        值, 說 = A87.算(t2, 准加=True)
    except A87._拒:
        return None
    邊說 = '；'.join((e['說'] for e in 邊們))
    return (值, f"A1百十 範圍：問句範圍尾巴＝時點標籤集合加總｜{(邊說 + '｜' if 邊說 else '')}{說}")
_代 = '(?:He|She|They|he|she|they)'

def _合帳式(ER):
    時 = '(?i:' + ER._時() + ')'
    return re.compile('^(?:(?P<a>' + 時 + '),?\\s+)?(?P<S>' + ER._NAME + '|' + _代 + ') (?P<v>[a-z]+) (?P<n>' + ER._NUM + ') (?P<o>[a-z][a-z ]*?)(?:,? (?P<a2>' + 時 + '))?$')

def 合帳(w, t0):
    if not 開('合帳'):
        return False
    ER = _ER()
    try:
        m = _合帳式(ER).fullmatch(t0.strip().rstrip('.'))
    except Exception:
        return False
    if not m:
        return False
    v = m.group('v')
    if v.lower() in ('is', 'are', 'was', 'were', 'has', 'have', 'had', 'will', 'would', 'can', 'could', 'did', 'does'):
        return False
    a = m.group('a') or m.group('a2')
    if m.group('a') and m.group('a2'):
        return False
    S = m.group('S')
    代 = S.lower() in ('he', 'she', 'they')
    try:
        主 = ER._人(w, S) if 代 and S.lower() != 'they' else S.lower()
    except Exception:
        return False
    if S.lower() == 'they':
        return False
    o = m.group('o').strip()
    if re.match('(?i)(?:more|fewer|less|extra|additional|times|of|percent|each|apiece|per)\\b', o):
        return False
    記 = [r for r in getattr(w, '記', []) if r.get('主') == 主 and ER._同動(r['動'], v)]
    if 記 and any((r.get('單位') != ER._單位字(o) for r in 記)):
        return False
    if 記:
        if not a or any((r.get('時段') is None for r in 記)):
            return False
        變名 = w.新('x')
        w.eqs.append(ER.加(ER.變(變名), ER.常(ER._n(m.group('n'))), -1))
        時段 = a.lower() if a else None
        w.記.append(dict(主=主, 動=v, 單位=ER._單位字(m.group('o')), 時段=時段, 式=ER.變(變名), 物=m.group('o')))
        w.末主, w.末動, w.末單位 = (主, v, ER._單位字(m.group('o')))
        w.寫(f"短句：（A1百十 合帳：{主} {v} 已記在時點小計帳，這句也記同一本）[{時段 or '同一時點'}] {S} {v} {m.group('n')} {m.group('o')}：{變名} = {m.group('n')}")
        return True
    if 代 or not m.group('a') or (not hasattr(w, '帳')):
        return False
    B = ER._帳(w)
    if not any((e.get('主') == 主 and (ER._同動(e['動'], v) or e['動'] == ER._lem(v)) for e in B.事)):
        return False
    import 英文讀解_A1八八 as A88
    鍵 = A88._時鍵們(a)
    n0 = len(B.事)
    r = f"{S} {v} {m.group('n')} {m.group('o')}"
    if ER._試讀(w, r, f'短句：（A1百十 合帳：{主} {v} 已記在帳本，這句「{a}」只當時間座標，也記帳本）'):
        for e in B.事[n0:]:
            e['A109時'] = set(鍵)
        return True
    return False
_N = '\\d+(?:\\.\\d+)?'
_換式 = re.compile('(?i)\\b(?:one|1|a|an) (?P<a>[a-z]+) (?:has|have|contains|is equal to|equals|is|=) (?P<n>' + _N + '|some|a certain number of|several) (?P<b>[a-z]+)')
_換式2 = re.compile('(?i)\\bthere (?:are|is) (?P<n>' + _N + '|some|a certain number of) (?P<b>[a-z]+) in (?:one|1|a|an|each) (?P<a>[a-z]+)')
_件式 = re.compile('(?i)^(?P<c>' + _N + ') [a-z]+(?: [a-z]+)*? (?:weighing|weighs|that weigh|each weighing|of) (?P<q>' + _N + ' [a-z]+(?:,? and ' + _N + ' [a-z]+)?) each\\b.*?\\b(?:capacity(?: of)?|total(?: weight)? of|weigh(?:s|ed)?(?: a total of)?) (?P<m>' + _N + ') (?P<mu>[a-z]+)$')
_換問 = re.compile('(?i)^how many (?P<b>[a-z]+) (?:are there |is there )?(?:are |is )?in (?:one|1|a|an|each) (?P<a>[a-z]+)\\??$')

def _單(u):
    u = u.lower()
    return {'feet': 'foot', 'inches': 'inch', 'ounces': 'ounce', 'pounds': 'pound', 'tons': 'ton', 'grams': 'gram', 'kilograms': 'kilogram'}.get(u, u[:-1] if u.endswith('s') and len(u) > 3 else u)

def 換算解(q):
    if not 開('換算'):
        return None
    A87 = _A87()
    句們 = A87._句(q.strip())
    if len(句們) < 3:
        return None
    mq = _換問.match(句們[-1].strip())
    if not mq:
        return None
    qa, qb = (_單(mq.group('a')), _單(mq.group('b')))
    換們, 件 = ([], None)
    for s in 句們[:-1]:
        s0 = s.strip().rstrip('.')
        讀到 = False
        for rx in (_換式, _換式2):
            for m in rx.finditer(s0):
                n = m.group('n').lower()
                換們.append((_單(m.group('a')), _單(m.group('b')), None if not re.match(_N, n) else Fraction(n)))
                讀到 = True
        if 讀到:
            continue
        m = _件式.match(s0)
        if m and 件 is None:
            部 = [(Fraction(x), _單(u)) for x, u in re.findall('(' + _N + ') ([a-z]+)', m.group('q'))]
            件 = (Fraction(m.group('c')), 部, Fraction(m.group('m')), _單(m.group('mu')))
            continue
        return None
    未 = [x for x in 換們 if x[2] is None]
    if len(未) != 1 or 件 is None or (未[0][0], 未[0][1]) != (qa, qb):
        return None
    單們 = {u for a, b, _ in 換們 for u in (a, b)}
    if not {u for _, u in 件[1]} | {件[3]} <= 單們:
        return None

    def f(k):
        表 = {(a, b): n if n is not None else k for a, b, n in 換們}

        def 值(u, 深=0):
            if 深 > 4:
                raise ValueError
            for (a, b), n in 表.items():
                if a == u:
                    return n * 值(b, 深 + 1)
            return Fraction(1)
        return 件[0] * sum((x * 值(u) for x, u in 件[1])) - 件[2] * 值(件[3])
    try:
        f1, f2, f3 = (f(Fraction(1)), f(Fraction(2)), f(Fraction(3)))
    except (ValueError, ZeroDivisionError):
        return None
    if f2 - f1 == 0 or f3 - f2 != f2 - f1:
        return None
    k = 1 - f1 / (f2 - f1)
    if k <= 0 or f(k) != 0:
        return None
    說 = '；'.join((f"1 {a} = {(n if n is not None else 'k')} {b}" for a, b, n in 換們))
    return (k, f'A1百十 換算未知：{說}｜{件[0]} ×（' + ' + '.join((f'{x} {u}' for x, u in 件[1])) + f'）＝ {件[2]} {件[3]}｜k＝{k}')
_形槽 = {'tall': 'height', 'high': 'height', 'wide': 'width', 'broad': 'width', 'long': 'length', 'deep': 'depth', 'thick': 'thickness'}
_名槽 = {'height': 'height', 'width': 'width', 'breadth': 'width', 'length': 'length', 'depth': 'depth', 'thickness': 'thickness'}
_反比 = {'narrower': 'width', 'lower': 'height', 'shallower': 'depth', 'thinner': 'thickness'}
_單位表 = {'foot': 'foot', 'feet': 'foot', 'ft': 'foot', 'inch': 'inch', 'inches': 'inch', 'meter': 'meter', 'meters': 'meter', 'm': 'meter', 'centimeter': 'centimeter', 'centimeters': 'centimeter', 'cm': 'centimeter', 'yard': 'yard', 'yards': 'yard', 'mile': 'mile', 'miles': 'mile', 'kilometer': 'kilometer', 'kilometers': 'kilometer', 'km': 'kilometer', 'millimeter': 'millimeter', 'millimeters': 'millimeter', 'mm': 'millimeter'}
_K = {'twice': Fraction(2), 'double': Fraction(2), 'half': Fraction(1, 2), 'three times': Fraction(3), 'triple': Fraction(3)}
_N = '\\d+(?:\\.\\d+)?'
_U = '(?P<u>feet|foot|ft|inches|inch|meters?|m|centimeters?|cm|yards?|miles?|kilometers?|km|millimeters?|mm)'

def _比較形(w):
    w = w.lower()
    if w in _反比:
        return (_反比[w], -1)
    for 形, 槽 in _形槽.items():
        if w in (形 + 'er', 形 + 'r', 形 + 形[-1] + 'er'):
            return (槽, 1)
    return None

def _槽(w):
    w = w.lower()
    return _形槽.get(w) or _名槽.get(w)

def _數(x):
    return Fraction(x)

def _讀子句(c, 槽們, 用數, 單們):
    c = c.strip().strip(',').strip()
    c = re.sub('^(?:is|was|stands|measures)\\s+', '', c)
    m = re.fullmatch('(?P<n>' + _N + ') ' + _U + ' (?P<c>[a-z]+) than (?P<m>' + _N + ') (?P<u2>[a-z]+)', c)
    if m and _比較形(m.group('c')):
        槽, sg = _比較形(m.group('c'))
        if _單位表.get(m.group('u')) != _單位表.get(m.group('u2')):
            return False
        單們.add(_單位表[m.group('u')])
        用數 += [m.group('n'), m.group('m')]
        槽們[槽] = ('值', _數(m.group('m')) + sg * _數(m.group('n')), f"{槽}＝增量({m.group('m')}, {('+' if sg > 0 else '−')}{m.group('n')}, {m.group('u')})")
        return True
    m = re.fullmatch('(?P<n>' + _N + ') ' + _U + ' (?P<c>[a-z]+) than (?:it|he|she|they) (?:is|was|are|were) (?P<a>[a-z]+)', c)
    if m and _比較形(m.group('c')) and _槽(m.group('a')):
        槽, sg = _比較形(m.group('c'))
        基 = _槽(m.group('a'))
        if 基 == 槽:
            return False
        單們.add(_單位表[m.group('u')])
        用數.append(m.group('n'))
        槽們[槽] = ('加', 基, sg * _數(m.group('n')), f"{槽}＝{基} {('+' if sg > 0 else '−')} {m.group('n')} {m.group('u')}")
        return True
    m = re.fullmatch('(?P<k>twice|double|half|triple|three times|(?P<kn>' + _N + ') times) as (?P<c>[a-z]+) as (?:it|he|she|they) (?:is|was|are|were) (?P<a>[a-z]+)', c)
    if m and _形槽.get(m.group('c').lower()) and _槽(m.group('a')):
        槽, 基 = (_形槽[m.group('c').lower()], _槽(m.group('a')))
        if 基 == 槽:
            return False
        k = _數(m.group('kn')) if m.group('kn') else _K[m.group('k').lower()]
        槽們[槽] = ('乘', 基, k, f"{槽}＝{m.group('k')} × {基}")
        return True
    m = re.fullmatch('(?P<n>' + _N + ') ' + _U + ' (?P<c>[a-z]+)', c)
    if m and _形槽.get(m.group('c').lower()):
        槽 = _形槽[m.group('c').lower()]
        單們.add(_單位表[m.group('u')])
        用數.append(m.group('n'))
        槽們[槽] = ('值', _數(m.group('n')), f"{槽}＝{m.group('n')} {m.group('u')}")
        return True
    return False
_屬問們 = [('和', re.compile('(?i)^what (?:is|was|are) the (?:sum|total) of (?:the |its )?(?P<a>[a-z]+) and (?:the |its )?(?P<b>[a-z]+)(?: of (?P<X>.+?))?(?: in (?P<u>[a-z]+))?\\??$')), ('和', re.compile('(?i)^what (?:is|was|are) (?:the |its )?(?:combined|total) (?P<a>[a-z]+) and (?P<b>[a-z]+)(?: of (?P<X>.+?))?(?: in (?P<u>[a-z]+))?\\??$')), ('差', re.compile('(?i)^what (?:is|was) the difference between (?:the |its )?(?P<a>[a-z]+) and (?:the |its )?(?P<b>[a-z]+)(?: of (?P<X>.+?))?(?: in (?P<u>[a-z]+))?\\??$')), ('一', re.compile('(?i)^what (?:is|was) (?:the |its )(?P<a>[a-z]+)(?: of (?P<X>.+?))?(?: in (?P<u>[a-z]+))?\\??$')), ('一', re.compile('(?i)^how (?P<a>[a-z]+) (?:is|was) (?P<X>.+?)(?: in (?P<u>[a-z]+))?\\??$'))]

def _主名(s):
    m = re.match("^(?P<X>It|it|(?:The|the|A|An|Her|His|Their) [A-Za-z' -]+?|[A-Z][a-z]+(?: [A-Z][a-z]+)*) (?=is\\b|was\\b|stands\\b|measures\\b)", s)
    return m.group('X') if m else None

def _同物(a, b):
    a, b = (a.lower().strip(), b.lower().strip())
    if a == b or a == 'it' or b == 'it':
        return True
    去 = lambda x: re.sub('^(?:the|a|an|her|his|their) ', '', x)
    return 去(a) == 去(b)

def 屬性解(q):
    if not 開('屬性'):
        return None
    A87 = _A87()
    句們 = A87._句(q.strip())
    if len(句們) < 2:
        return None
    問 = 句們[-1].strip()
    for 型, rx in _屬問們:
        mq = rx.match(問)
        if mq:
            break
    else:
        return None
    問槽們 = [_槽(mq.group('a'))] + ([_槽(mq.group('b'))] if 型 in ('和', '差') else [])
    if not all(問槽們) or len(set(問槽們)) != len(問槽們):
        return None
    槽們, 用數, 單們, 說們, 物 = ({}, [], set(), [], None)
    for s in 句們[:-1]:
        s0 = s.strip().rstrip('.')
        X = _主名(s0)
        讀到 = False
        if X:
            rest = s0[len(X):].strip()
            子們 = re.split(',? and (?=(?:it |he |she )?(?:is |was )?(?:\\d|twice|double|half|triple|three times))', rest)
            試 = []
            ok = True
            for c in 子們:
                c = re.sub('^(?:it|he|she) ', '', c.strip())
                if not _讀子句(c, 槽們, 試, 單們):
                    ok = False
                    break
            if ok:
                if 物 and (not _同物(物, X)):
                    return None
                if not 物 or 物.lower() == 'it':
                    物 = X
                用數 += 試
                讀到 = True
        if 讀到:
            continue
        數們 = re.findall('(?<![\\w.])(' + _N + ')(?: ([a-z]+))?', s0)
        for n, u in 數們:
            if (u or '').lower() in _單位表 or u.lower() not in ('years', 'year', 'centuries', 'century', 'decades', 'months', 'days', 'hours', 'minutes', 'seconds', 'people', 'workers', 'tons', 'pounds', 'dollars'):
                return None
            說們.append(f'背景量 {n} {u}（單位不是長度，不入屬性帳）')
        if re.search('(?i)\\b(?:taller|wider|longer|deeper|higher|than|as)\\b', s0) and 數們:
            return None
    if not 槽們 or len(單們) != 1:
        return None
    值 = {}
    for _ in range(6):
        for 槽, e in 槽們.items():
            if 槽 in 值:
                continue
            if e[0] == '值':
                值[槽] = e[1]
            elif e[0] == '加' and e[1] in 值:
                值[槽] = 值[e[1]] + e[2]
            elif e[0] == '乘' and e[1] in 值:
                值[槽] = 值[e[1]] * e[2]
    if not all((x in 值 for x in 問槽們)) or len(值) != len(槽們):
        return None
    if any((v <= 0 for v in 值.values())):
        return None
    題數 = [n for s in 句們[:-1] for n, u in re.findall('(?<![\\w.])(' + _N + ')(?: ([a-z]+))?', s) if (u or '').lower() in _單位表 or not u]
    if sorted(題數) != sorted(用數):
        return None
    單 = next(iter(單們))
    if mq.group('u') and _單位表.get(mq.group('u').lower()) != 單:
        return None
    if 型 == '一':
        X = mq.group('X')
        if X and 物 and (not _同物(物, X)):
            return None
        r = 值[問槽們[0]]
        式 = f'{問槽們[0]}＝{r}'
    elif 型 == '和':
        r = 值[問槽們[0]] + 值[問槽們[1]]
        式 = f'{問槽們[0]} {值[問槽們[0]]} ＋ {問槽們[1]} {值[問槽們[1]]}＝{r}'
    else:
        r = abs(值[問槽們[0]] - 值[問槽們[1]])
        式 = f'|{問槽們[0]} {值[問槽們[0]]} − {問槽們[1]} {值[問槽們[1]]}|＝{r}'
    槽說 = '；'.join((e[-1] for e in 槽們.values()))
    return (r, f"A1百十 屬性槽（{物 or 'it'}）：{槽說}" + (f"｜{'；'.join(說們)}" if 說們 else '') + f'｜{式} {單}')
