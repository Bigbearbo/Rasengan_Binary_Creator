# -*- coding: utf-8 -*-
import math
import re
import sys
from fractions import Fraction
import 數詞 as _數詞表
import 題文正規
_NUM = '\\d[\\d,]*(?:\\.\\d+)?'

def _開(x):
    return f'--不要A1二九{x}' not in sys.argv

def _F(s):
    return Fraction(s.replace(',', ''))

def _ok(v, *過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程)}
_詞數 = {**_數詞表.一到(13, 含零=True), 'fifteen': 15, 'twenty': 20, 'sixteen': 16}
_序 = {'half': 2, 'third': 3, 'thirds': 3, 'fourth': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'tenth': 10}
_T = '(?:-?\\d+(?:\\.\\d+)?|x|§\\d+)'

def _代數式化(s):
    s = s.lower().strip().rstrip('.?!')
    s = re.sub('\\b(?:a|the|an) (?:certain |mystery |unknown |new )?number\\b(?: in my mind)?|\\bthe unknown number\\b|\\bnumber\\b|\\bthe same number\\b|\\bit\\b(?= (?:is|equals|gives))', 'x', s)
    s = re.sub('\\b(?:a |the )?x\\b', 'x', s)
    s = re.sub('\\bitself\\b', 'x', s)

    def 分(m):
        a, b = (m.group(1), m.group(2))
        if a in _詞數 and b in _序:
            return f'{_詞數[a]}/{_序[b]}'
        return m.group(0)
    s = re.sub('\\b([a-z]+)[- ](thirds?|fourths?|fifths?|sixths?|tenths?|halfs?)\\b', 分, s)
    s = re.sub('\\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fifteen|sixteen|twenty)\\b', lambda m: str(_詞數[m.group(1)]), s)
    s = s.replace(',', ' ')
    if re.search('[^a-z0-9§ .\\-/]', s):
        return None
    表 = []

    def new(e):
        表.append(e)
        return f'§{len(表) - 1}'
    規則 = [(f'\\b(?:twice|double|doubled) (?:of )?({_T})', lambda m: f'2*{m.group(1)}'), (f'\\b(?:thrice|triple) ({_T})', lambda m: f'3*{m.group(1)}'), (f'\\bhalf (?:of )?({_T})', lambda m: f'{m.group(1)}/2'), (f'(?<![\\w§.])({_T}) times ({_T})', lambda m: f'{m.group(1)}*{m.group(2)}'), (f'(?<![\\w§.])({_T}) of ({_T})', lambda m: f'{m.group(1)}*{m.group(2)}'), (f'\\bthe sum of ({_T}) and ({_T})', lambda m: f'{m.group(1)}+{m.group(2)}'), (f'\\bsum of ({_T}) and ({_T})', lambda m: f'{m.group(1)}+{m.group(2)}'), (f'\\bthe difference (?:between|of) ({_T}) and ({_T})', lambda m: f'{m.group(1)}-{m.group(2)}'), (f'\\bsubtract ({_T}) from ({_T})', lambda m: f'{m.group(2)}-{m.group(1)}'), (f'\\bsubtracted from ({_T})', None), (f'(?<![\\w§.])({_T}) less than ({_T})', lambda m: f'{m.group(2)}-{m.group(1)}'), (f'(?<![\\w§.])({_T}) more than ({_T})', lambda m: f'{m.group(2)}+{m.group(1)}'), (f'(?<![\\w§.])({_T}) (?:decreased|reduced|diminished) by ({_T})', lambda m: f'{m.group(1)}-{m.group(2)}'), (f'(?<![\\w§.])({_T}) (?:increased|added with|added to|plus) ({_T})', lambda m: f'{m.group(1)}+{m.group(2)}'), (f'(?<![\\w§.])({_T}) is subtracted from ({_T})', lambda m: f'{m.group(2)}-{m.group(1)}'), (f'(?<![\\w§.])({_T}) is added to ({_T})', lambda m: f'{m.group(2)}+{m.group(1)}'), (f'(?<![\\w§.])({_T}) minus ({_T})', lambda m: f'{m.group(1)}-{m.group(2)}'), (f'\\badd ({_T}) to ({_T})', lambda m: f'{m.group(2)}+{m.group(1)}'), (f'\\badd up ({_T}) to ({_T})', lambda m: f'{m.group(2)}+{m.group(1)}'), (f'\\badded to ({_T}) is', None)]
    s = re.sub('(?<![\\w.])(\\d+)/(\\d+)(?![\\w.])', lambda m: new(f'({m.group(1)}/{m.group(2)})'), s)
    s = re.sub('\\ba (§\\d+)', '\\1', s)
    for _ in range(12):
        變 = False
        for pat, f in 規則:
            if f is None:
                continue
            m = re.search(pat, s)
            if m:
                s = s[:m.start()] + new('(' + f(m) + ')') + s[m.end():]
                變 = True
                break
        if not 變:
            break
    s = re.sub('\\b(?:the )?result (?:is|as)\\b|\\byou will get\\b|\\bi will get\\b|\\bis equal to\\b|\\bequals?\\b|\\bgives?\\b|\\bis\\b|\\bgets?\\b|\\bwill be\\b', '=', s)
    s = re.sub('\\bthe result\\b', '', s)
    s = re.sub('\\s+', ' ', s).strip()
    if s.count('=') != 1:
        return None
    L, R = [t.strip() for t in s.split('=')]
    L, R = (re.sub('^(?:if |when |then |and )+', '', L).strip(), R.strip())

    def 展(t):
        t = t.strip()
        if not t:
            return None
        for _ in range(20):
            t2 = re.sub('§(\\d+)', lambda m: 表[int(m.group(1))], t)
            if t2 == t:
                break
            t = t2
        return t
    L, R = (展(L), 展(R))
    if not L or not R:
        return None
    if not re.fullmatch('[0-9x+\\-*/(). ]+', L) or not re.fullmatch('[0-9x+\\-*/(). ]+', R):
        return None
    return (L, R)

def _解線性(L, R):

    def f(v):
        return eval(re.sub('(\\d+(?:\\.\\d+)?)', "Fraction('\\1')", L), {'Fraction': Fraction, 'x': v}) - eval(re.sub('(\\d+(?:\\.\\d+)?)', "Fraction('\\1')", R), {'Fraction': Fraction, 'x': v})
    try:
        a, b = (f(Fraction(0)), f(Fraction(1)))
        c = f(Fraction(2))
        if c - b != b - a or b == a:
            return None
        return -a / (b - a)
    except Exception:
        return None

def 代數(q):
    if not _開('代數'):
        return None
    t = q.strip()
    if not re.search('(?i)\\bnumbers?\\b', t):
        return None
    句們 = [x.strip() for x in 題文正規.切句(t, '舊') if x.strip()]
    if len(句們) == 2 and re.fullmatch('(?i)(?:find|what is|what was|calculate) (?:the )?(?:number|unknown number)(?: in my mind)?\\s*[.?]|(?i:what number do you think .*)|(?i:find the (?:unknown )?number in my mind\\.)', 句們[1]) or (len(句們) == 2 and re.fullmatch('(?i)(?:find|what is) the (?:unknown |mystery |certain )?number\\s*[.?]', 句們[1])):
        答 = _代數句(句們[0])
        if 答 is not None:
            return 答
    m = re.fullmatch('(?s)(.*?)[.,]\\s*(?:find|what is) the (?:unknown )?number\\.?\\??', t, re.I)
    if m:
        答 = _代數句(m.group(1))
        if 答 is not None:
            return 答
    m = re.fullmatch(f'(?i)The (sum|difference) of two numbers is ({_NUM})\\. (?:One of the numbers is|The (smaller|larger) number is) ({_NUM})\\. What is the (other|larger|smaller) number\\?', t)
    if m:
        st, S, 給, K, 問 = (m.group(1).lower(), _F(m.group(2)), (m.group(3) or '').lower(), _F(m.group(4)), m.group(5).lower())
        if st == 'sum' and 給 == '':
            return _ok(S - K, f'兩數和 {S}，一個是 {K} → 另一個 {S}−{K}', f'答：{S - K}')
        if st == 'difference' and 給 in ('smaller', 'larger'):
            if 給 == 'smaller' and 問 in ('larger', 'other'):
                return _ok(K + S, f'差 {S}，小的 {K} → 大的 {K}+{S}', f'答：{K + S}')
            if 給 == 'larger' and 問 in ('smaller', 'other'):
                return _ok(K - S, f'差 {S}，大的 {K} → 小的 {K}−{S}', f'答：{K - S}')
    m = re.fullmatch(f'(?i)The sum of three consecutive (even |odd )?numbers is ({_NUM}|[a-z\\- ]+)\\. What is the (smallest|largest) of the three numbers ?\\?', t)
    if m:
        s = m.group(2)
        S = _F(s) if re.fullmatch(_NUM, s) else _英數(s)
        if S is not None:
            步 = 2 if m.group(1) else 1
            n = (S - 3 * 步) / 3
            if n.denominator == 1:
                n0 = n
                if m.group(3).lower() == 'largest':
                    n0 = n + 2 * 步
                return _ok(n0, f"三個連續{('偶／奇' if 步 == 2 else '')}數 n, n+{步}, n+{2 * 步}：和 {S} → n = {n}", f'答：{n0}')
    return None

def _英數(s):
    s = s.strip().lower()
    表 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
    m = re.fullmatch('(one )?hundred(?: and)? ?(.*)', s)
    for k, v in list(表.items()) + [(k, v) for k, v in _詞數.items()]:
        pass
    p = re.split('[ \\-]+', s)
    總 = 0
    for w in p:
        if w == 'and':
            continue
        if w == 'hundred':
            總 = (總 or 1) * 100
        elif w in 表:
            總 += 表[w]
        elif w in _詞數:
            總 += _詞數[w]
        else:
            return None
    return Fraction(總)

def _代數句(s):
    r = _代數式化(s)
    if not r:
        return None
    L, R = r
    x = _解線性(L, R)
    if x is None:
        return None
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:
        return None
    return _ok(x, f'短句：{s.strip()}', f'式：{L} = {R}（x＝這個數）', f'答：{x}')

def 比例(q):
    if not _開('比例'):
        return None
    if not re.search('(?i)\\bratio\\b', q):
        return None
    t = q.strip()
    m = re.fullmatch(f'(?is)Two numbers are in the ratio (\\d+):(\\d+)\\. (?:Their sum is|The difference between the numbers is) ({_NUM})\\. What is the (larger number|difference between the two numbers)\\?', t)
    if m:
        p, qq, V = (int(m.group(1)), int(m.group(2)), _F(m.group(3)))
        if 'sum' in t.split('.')[1].lower():
            u = V / (p + qq)
        else:
            u = V / abs(qq - p)
        if m.group(4) == 'larger number':
            return _ok(u * max(p, qq), f'比 {p}:{qq}，一份 {u}', f'答：{u * max(p, qq)}')
        if 'sum' in t.split('.')[1].lower():
            return _ok(u * abs(qq - p), f'比 {p}:{qq}，一份 {u}', f'答：{u * abs(qq - p)}')
    m = re.search('(?i)\\bratio of (?:the )?(?:number of )?([a-z ]+?) to (?:the )?(?:number of )?([a-z ]+?) (?:in [a-z ]+ )?(?:is|are) (\\d+):(\\d+)', t)
    if m:
        X, Y, p, qq = (m.group(1).strip().lower(), m.group(2).strip().lower(), int(m.group(3)), int(m.group(4)))
        問 = re.search('(?i)find (?:the )?(?:number of )?([a-z ]+?)\\s*[.?]\\s*$', t)
        if not 問:
            return None
        目 = 問.group(1).strip().lower()
        數們 = re.findall(_NUM, re.sub('\\d+:\\d+', '', t))
        if len(數們) != 1:
            return None
        N = _F(數們[0])
        if 目 == Y or 目 + 's' == Y or 目 == Y + 's':
            return _ok(N * qq / p, f'比 {X}:{Y} = {p}:{qq}，{X} 是 {N} → {Y} = {N}×{qq}÷{p}', f'答：{N * qq / p}')
        if 目 == X or 目 + 's' == X or 目 == X + 's':
            return _ok(N * p / qq, f'比 {X}:{Y} = {p}:{qq}，{Y} 是 {N} → {X} = {N}×{p}÷{qq}', f'答：{N * p / qq}')
    return None

def 最大公因數(q):
    if not _開('最大公因數'):
        return None
    t = q.strip()
    低 = t.lower()
    if not re.search('\\b(greatest|maximum|largest) (?:number of|square tile|tile)', 低) and (not re.search('what is the largest tile', 低)):
        return None
    if not re.search('\\b(same|identical|equal|each)\\b', 低):
        return None
    if not re.search('left over|leftover|no [a-z ]*left|same (?:number|combination)|identical|each (?:row|box|basket|bouquet|kit|table|set|platter|backpack|office)|per row|in each', 低):
        return None
    if re.search('\\b(least|smallest|minimum|fewest)\\b', 低):
        return None
    if re.search('\\d(?:st|nd|rd|th)\\b', 低):
        t = re.sub('\\d+(?:st|nd|rd|th)\\b', '', t)
    數們 = re.findall('(?<![\\d.,])\\d[\\d,]*(?:\\.\\d+)?(?![\\d.])(?!\\w)', t)
    if len(數們) < 2 or any(('.' in x for x in 數們)):
        return None
    ns = [int(x.replace(',', '')) for x in 數們]
    if any((n < 2 for n in ns)):
        return None
    g = 0
    for n in ns:
        g = math.gcd(g, n)
    mq = re.search('(?i)how many ([a-z]+) (?:will|would|are|can|does|do)?\\s*(?:be )?(?:in|on) each\\b', t)
    if mq:
        x = mq.group(1).lower().rstrip('s')
        命 = [int(n.replace(',', '')) for n, nn in re.findall(f'(\\d[\\d,]*) ([a-z]+)', t) if nn.lower().rstrip('s') == x]
        if len(命) != 1:
            return None
        return _ok(Fraction(命[0], g), f"短句：最多份數＝gcd({', '.join(map(str, ns))}) = {g}", f'式：{x} 共 {命[0]} ÷ {g} 份', f'答：{Fraction(命[0], g)}')
    if re.search('(?i)\\bhow many\\b', t) and (not re.search('(?i)greatest number of', t)):
        return None
    return _ok(g, f"短句：把 {'、'.join(map(str, ns))} 平均分給最多的份數／每份最多的量 → 公因數最大者", f"式：gcd({', '.join(map(str, ns))}) = {g}", f'答：{g}')
_PI = Fraction(314, 100)
_邊數 = {'triangle': 3, 'square': 4, 'pentagon': 5, 'hexagon': 6, 'hexagonal': 6, 'octagon': 8, 'octagonal': 8, 'decagon': 10}
_U = '(?:\\s*(?:inches|inch|feet|foot|feets|ft|meters|meter|m|yards|yard|yd|centimeters|centimeter|cm|miles|mile|mi))'
_SQ = '(?:\\s*(?:square|sq\\.?)\\s*(?:inches|inch|feet|foot|feets|ft|meters|meter|m|yards|yard|yd|centimeters|centimeter|cm|miles|mile|mi))'

def 面積周長(q):
    if not _開('面積周長'):
        return None
    t = q.strip().replace('Sq.', 'sq.')
    低 = t.lower()
    if not re.search('\\b(area|perimeter|distance around|circumference|rectangle|rectangular|square|circle|triangle|parallelogram|octagon|hexagon|pentagon)\\b', 低):
        return None
    if re.search('\\b(?:tiles?|border|pond|ratio|percent|%|times|twice|double|doubling|rate|per|minutes|cost|charges?|\\$)\\b|\\$', 低) and 'square tile' not in 低:
        return None
    if re.search('\\bthan\\b', 低) and __import__('os').environ.get('讀英文三十二面積比較') != '0':
        return None
    if re.search('\\bsquare (?:tile|piece|paper|sheet)s?\\b.*\\b(cut|tore|enlarge)|\\bcut\\b|\\bborder\\b|\\bsections?\\b|\\bfence\\b|\\bfencing\\b|\\blay\\b|\\bsod\\b|\\bcover the floor|\\bhow many\\b', 低):
        return None
    形 = None
    形低 = re.sub('\\b(?:square|sq\\.?) (?:inches|inch|feet|foot|feets|ft|meters|meter|yards|yard|miles|mile|centimeters|centimeter|cm|units)\\b', '', 低)
    if re.search('\\b(?:circle|circular|round|diameter|radius|circumference)\\b', 形低):
        形 = 'circle'
    elif re.search('\\b(equilateral triangle|regular (?:pentagon|hexagon|octagon)|hexagonal|octagonal)\\b|\\bsquare\\b', 形低) and (not re.search('\\brectang', 形低)):
        形 = 'regular'
    elif re.search('\\btriangle\\b', 低):
        形 = 'triangle'
    elif re.search('\\bparallelogram\\b', 低):
        形 = 'para'
    else:
        形 = 'rect'
    已 = {}
    吃 = []

    def 取(名, pat, 轉=lambda x: x):
        for m in re.finditer(pat, t, re.I):
            已.setdefault(名, 轉(_F(m.group(1))))
            吃.append(m.span(1))
    num = '(' + _NUM + ')'
    取('A', num + _SQ)
    取('A', '\\barea (?:of|is|was) (?:about )?(?:a |an )?(?:total )?(?:of )?' + num)
    取('A', '\\bis of area ' + num)
    取('A', '\\barea of size ' + num)
    取('A', '\\bsize ' + num + _SQ)
    取('P', '\\bperimeter (?:of|is|was) (?:about )?(?:a |an )?(?:total )?(?:of )?' + num)
    取('P', '\\bdistance around [a-z ]+? (?:is|was) ' + num)
    取('P', '\\btotal perimeter of the [a-z ]+? is ' + num)
    取('C', '\\bcircumference of ' + num)
    取('d', '\\bdiameter of ' + num)
    取('r', '\\bradius of ' + num)
    取('W', num + _U + '?\\s+(?:wide|in width)\\b')
    取('W', '\\bwidth (?:of|was|is) ' + num)
    取('W', '\\bwidth of ' + num)
    取('W', '\\b(?:was|is|be) ' + num + _U + '? width\\b')
    取('L', num + _U + '?\\s+(?:long|tall|in length|high)\\b')
    取('L', '\\blength (?:of|was|is) ' + num)
    取('L', '\\bheight (?:of|is|was) ' + num)
    取('L', '\\bbase (?:of the [a-z ]+? )?(?:is|was) ' + num)
    取('s', '\\b(?:each )?sides?(?: that| which| of the [a-z ]+?)?(?: (?:measure|measures|are|is|was|were))? ' + num)
    取('s', '\\bsides? measure ' + num)
    取('s', '\\beach side of [a-z ]+? (?:is|was) ' + num)
    取('s', num + _U + '? (?:on|for) each side')
    取('s', num + _U + ' each\\b')
    取('s', '\\bmeasure ' + num + _U + ' each')
    m = re.search(num + _U + '? by ' + num + _U + '?', t)
    if m and 形 == 'rect':
        已.setdefault('L', _F(m.group(1)))
        已.setdefault('W', _F(m.group(2)))
        吃.extend([m.span(1), m.span(2)])
    所有 = [m.span() for m in re.finditer('(?<![\\w.,])\\d[\\d,]*(?:\\.\\d+)?(?![\\w])', t)]
    for sp in 所有:
        if not any((a <= sp[0] and sp[1] <= b for a, b in 吃)):
            return None
    問 = None
    if re.search("(?i)\\bwhat is (?:the |its |their )?(?:[a-z']+(?: [a-z']+)?'s |of the [a-z ]+'s )?(?:total )?area\\b|\\bwhat is the area\\b|\\bwhat will the area\\b|\\barea\\?|(?:'s|its) area\\?", t):
        問 = 'A'
    if re.search("(?i)perimeter\\s*\\?|find the perimeter|what is (?:the |its )?[a-z' ]*perimeter|\\bperimeter of the [a-z ]+\\?", t):
        問 = 'P' if 問 is None else '?'
    if re.search('(?i)\\bhow (?:long|far) (?:is|was) (?:the |each |it\\b)|\\bhow (?:long|tall) is (?:it|each side)|\\bwhat is the length\\b|\\bfind the length of each side|\\bfind the (?:length|measure) of (?:each|the) side|\\bmeasure of each side|\\blength of the woods|\\bfind the height\\b|\\bwhat is the height\\b|find its height|\\bhow tall\\b|\\bhow long was it\\b|\\bhow long\\b|find the required length', t) and 問 is None:
        問 = 'L'
    if re.search('(?i)\\bhow wide\\b|\\bwhat is the width\\b|find the (?:required )?width\\b|find the width of', t) and 問 is None:
        問 = 'W'
    if re.search("(?i)\\bwhat is the circle's diameter\\b|\\bdiameter\\?", t) and 問 is None:
        問 = 'd'
    if 問 is None or 問 == '?':
        return None
    v = _幾何(形, 已, 問, 低)
    if v is None:
        return None
    名 = {'rect': '長方形', 'regular': '正多邊形（邊相等）', 'circle': '圓', 'triangle': '三角形', 'para': '平行四邊形'}[形]
    return _ok(v, f'短句：{名}，已知 ' + '、'.join((f'{k}={x}' for k, x in 已.items())) + f'；問 {問}', f'答：{v}')

def _幾何(形, 已, 問, 低):
    A, P, L, W, s = (已.get('A'), 已.get('P'), 已.get('L'), 已.get('W'), 已.get('s'))
    if 形 == 'circle':
        r = 已.get('r')
        d = 已.get('d')
        C = 已.get('C')
        if r is None and d is not None:
            r = d / 2
        if r is None and C is not None:
            r = C / (2 * _PI)
        if r is None:
            return None
        if 問 == 'A':
            return _PI * r * r
        if 問 == 'd':
            return 2 * r
        return None
    if 形 == 'regular':
        n = 4
        for k, v in _邊數.items():
            if re.search('\\b' + k, 低) and k != 'square':
                n = v
        if s is None and P is not None:
            s = P / n
        if s is None and A is not None and (n == 4):
            r = _開方(A)
            if r is None:
                return None
            s = r
        if s is None:
            return None
        if 問 == 'P':
            return n * s
        if 問 == 'A' and n == 4:
            return s * s
        if 問 == 'L':
            return s
        return None
    if 形 == 'triangle' or 形 == 'para':
        if 問 == 'L' and A is not None and (L is not None):
            return 2 * A / L if 形 == 'triangle' else A / L
        if 問 == 'A' and L is not None and (W is not None):
            return L * W / 2 if 形 == 'triangle' else L * W
        return None
    if s is not None and L is None and (W is None):
        return None
    if 問 == 'A':
        if L is not None and W is not None:
            return L * W
        if P is not None and L is not None:
            return L * (P / 2 - L)
        if P is not None and W is not None:
            return W * (P / 2 - W)
        return None
    if 問 == 'P':
        if L is not None and W is not None:
            return 2 * (L + W)
        if A is not None and L is not None:
            return 2 * (L + A / L)
        if A is not None and W is not None:
            return 2 * (W + A / W)
        return None
    if 問 == 'L':
        if W is not None and A is not None:
            return A / W
        if W is not None and P is not None:
            return P / 2 - W
        if L is None and W is None:
            return None
        return None
    if 問 == 'W':
        if L is not None and A is not None:
            return A / L
        if L is not None and P is not None:
            return P / 2 - L
        return None
    return None

def _開方(a):
    n = a.numerator
    d = a.denominator
    rn, rd = (math.isqrt(n), math.isqrt(d))
    if rn * rn == n and rd * rd == d:
        return Fraction(rn, rd)
    return None

def 成堆列量(q):
    if not _開('成堆列量'):
        return None
    t = q.strip()
    m = re.search(f'(?i)\\b(?:had|has|have|made|put|bought) (\\d+) (piles?|stacks?|rows?|groups?) of [a-z]+(?: and (\\d+) \\2 of [a-z]+)+', t)
    if not m:
        return None
    總堆 = sum((int(x) for x in re.findall('(\\d+) (?:piles?|stacks?|rows?|groups?) of', t)))
    mm = re.search(f'(?i)\\bif each (?:pile|stack|row|group) (?:had|has|have|contains?|contained) ({_NUM}) [a-z]+(?: [a-z]+)? in (?:it|them)?, how many [a-z ]+ (?:did|does|do) (?:he|she|they|[A-Z][a-z]+) (?:have )?(?:in )?(?:total|altogether)\\?|\\bif each (?:pile|stack|row|group) (?:had|has|have|contains?|contained) ({_NUM}) [a-z]+ in it, how many [a-z]+ did (?:he|she|they|[A-Z][a-z]+) have total\\?', t)
    if not mm:
        return None
    K = _F(mm.group(1) or mm.group(2))
    if len(re.findall(_NUM, t)) != len(re.findall('(\\d+) (?:piles?|stacks?|rows?|groups?) of', t)) + 1:
        return None
    return _ok(總堆 * K, f'短句：共 {總堆} 堆，每堆 {K}', f'式：{總堆}×{K}', f'答：{總堆 * K}')
_幾N = '(\\d[\\d,]*(?:\\.\\d+)?)'
_幾U = '(inches|inch|feet|foot|meters|meter|cm|centimeters|yards|miles|m|ft)'
_幾句RX = [('長', f'^the length of an? rectangular ([a-z]+) is {_幾N} {_幾U}$'), ('寬', f'^(?:its|the) width is {_幾N} {_幾U}$'), ('圈', f'^[a-z]+ (?:ran|walked|jogged|biked|rode|skated) around the [a-z]+ {_幾N} times$'), ('正周', f'^the perimeter of an? (hexagonal|octagonal|pentagonal) [a-z ]+? is {_幾N} {_幾U}$'), ('長寬多', f"^[a-z]+'s rooms are {_幾N} {_幾U} long and {_幾N} \\2 wide$"), ('長寬', f"^[a-z]+'s room is {_幾N} {_幾U} long and {_幾N} \\2 wide$"), ('間數', f'^if (?:she|he|they) (?:has|have) {_幾N} rooms(?: in all)?$'), ('磚面', f'^if each tile is of size {_幾N} square {_幾U}$'), ('by同', f"^[a-z' .]+ measures {_幾N} {_幾U} by {_幾N} \\2$"), ('磚邊', f'^the sides of the tiles are {_幾N} (inches|feet)$'), ('方周', f'^an? (?:square ([a-z]+)|piece of square paper) has a perimeter of {_幾N} {_幾U}$'), ('池', f'^an? [a-z]+ inside the [a-z]+ has an area of {_幾N} square {_幾U}$'), ('留邊', f'^a carpet placed on the floor leaves a border {_幾N} {_幾U} wide all around it$'), ('撕', "^[a-z' ,]+ tore off (\\d+)/(\\d+) of the paper$"), ('方面', f'^the area of (?:a )?square [a-z]+ is {_幾N} square {_幾U}$'), ('兩邊', f'^an? [a-z ]+? measures {_幾N} {_幾U} on one side and {_幾N} \\2 on another side$')]
_幾無數RX = ['\\b(?:has to be|is to be|will be) bordered\\b', '\\bwants? to cover the floor with square tiles\\b', '\\bby doubling the sides\\b']
_幾問RX = [('走', '^how far did (?:she|he|they) (?:run|walk|jog|bike|ride|skate)\\?$'), ('每邊', '^find the length of [a-z ]*?(?:each|one) side\\.?$'), ('全毯', '^how much carpet does (?:she|he|they) need to cover the floors of all (?:the )?rooms\\?$'), ('磚數', "^how many tiles (?:does|will|do) [a-z' .]+ need(?: to cover the whole floor)?\\?$"), ('剩面', '^what is the area of the [a-z]+ that is not taken up by the [a-z]+\\?$'), ('剩紙', '^what is the area of the remaining paper\\?$'), ('邊框', '^what is the area of the border\\?$'), ('新面', '^what will the new area be\\?$'), ('塊數', '^if the [a-z]+ is cut into square pieces 1 (?:inch|foot|cm|meter|centimeter) on each side, how many pieces of [a-z]+ does the [a-z]+ hold\\?$')]
_英寸 = {'inches': Fraction(1, 12), 'inch': Fraction(1, 12), 'feet': Fraction(1), 'foot': Fraction(1)}

def 幾何兩步(q):
    import os
    if not _開('幾何兩步') or os.environ.get('A1六十二') == '0':
        return None
    t = re.sub('\\s+', ' ', q.strip())
    t = re.sub('\\b(Mrs|Mr|Ms|Dr)\\. ', '\\1 ', t)
    句們 = [s.strip() for s in 題文正規.切句(t, '舊') if s.strip()]
    if len(句們) < 2 or (not 句們[-1].endswith('?') and (not re.match('(?i)find\\b', 句們[-1]))):
        return None
    問句 = 句們[-1]
    問 = None
    for 名, rx in _幾問RX:
        if re.match(rx, 問句, re.I):
            問 = 名
            break
    if 問 is None:
        return None
    事 = {}
    for s in 句們[:-1]:
        s0 = s.rstrip('.')
        讀到 = False
        for 名, rx in _幾句RX:
            m = re.match(rx, s0, re.I)
            if m:
                if 名 in 事:
                    return None
                事[名] = m
                讀到 = True
                break
        if 讀到:
            continue
        if re.search('\\d', s0):
            return None
        if any((re.search(rx, s0, re.I) for rx in _幾無數RX)):
            事.setdefault('無數', []).append(s0)
            continue
        if re.search('(?i)\\b(?:times|twice|half|more|less|than|each|per|every|cost|\\$|percent|left|cut|tore|tile|border|carpet)\\b', s0):
            return None
    F = lambda m, i: _F(m.group(i))
    v = None
    步 = []
    if 問 == '走' and set(事) == {'長', '寬', '圈'}:
        L, W, n = (F(事['長'], 2), F(事['寬'], 1), F(事['圈'], 1))
        if 事['長'].group(3).lower() != 事['寬'].group(2).lower():
            return None
        v = 2 * (L + W) * n
        步 = [f'短句：長方形 長 {L} 寬 {W} → 周長 {2 * (L + W)}', f'短句：繞 {n} 圈']
    elif 問 == '每邊' and set(事) - {'無數'} == {'正周'}:
        n = {'hexagonal': 6, 'octagonal': 8, 'pentagonal': 5}[事['正周'].group(1).lower()]
        P = F(事['正周'], 2)
        v = P / n
        步 = [f'短句：正 {n} 邊形 周長 {P}']
    elif 問 == '全毯' and set(事) == {'長寬多', '間數'}:
        L, W, n = (F(事['長寬多'], 1), F(事['長寬多'], 3), F(事['間數'], 1))
        v = L * W * n
        步 = [f'短句：每間 {L}×{W}＝{L * W}', f'短句：{n} 間']
    elif 問 == '磚數' and set(事) == {'長寬', '磚面'}:
        if 事['長寬'].group(2).lower() != 事['磚面'].group(2).lower():
            return None
        L, W, S = (F(事['長寬'], 1), F(事['長寬'], 3), F(事['磚面'], 1))
        v = L * W / S
        步 = [f'短句：地板 {L}×{W}＝{L * W}', f'短句：每塊 {S}']
    elif 問 == '磚數' and set(事) - {'無數'} == {'by同', '磚邊'} and (事['by同'].group(2).lower() in ('feet', 'foot')):
        A, B = (F(事['by同'], 1), F(事['by同'], 3))
        s = F(事['磚邊'], 1) * _英寸[事['磚邊'].group(2).lower()]
        v = A * B / (s * s)
        步 = [f'短句：地板 {A}×{B}＝{A * B} 平方英尺', f'短句：每塊 {s}×{s} 平方英尺']
    elif 問 == '剩面' and set(事) == {'方周', '池'}:
        if (事['方周'].group(3) or '').lower() != 事['池'].group(2).lower():
            return None
        s = F(事['方周'], 2) / 4
        v = s * s - F(事['池'], 1)
        步 = [f'短句：正方形 邊 {s}、面積 {s * s}', f"短句：扣 {F(事['池'], 1)}"]
    elif 問 == '剩紙' and set(事) == {'方周', '撕'}:
        s = F(事['方周'], 2) / 4
        f = Fraction(int(事['撕'].group(1)), int(事['撕'].group(2)))
        v = s * s * (1 - f)
        步 = [f'短句：正方形 面積 {s * s}', f'短句：剩 1−{f}']
    elif 問 == '邊框' and set(事) == {'by同', '留邊'}:
        if 事['by同'].group(2).lower() != 事['留邊'].group(2).lower():
            return None
        A, B, w = (F(事['by同'], 1), F(事['by同'], 3), F(事['留邊'], 1))
        if A <= 2 * w or B <= 2 * w:
            return None
        v = A * B - (A - 2 * w) * (B - 2 * w)
        步 = [f'短句：房間 {A}×{B}', f'短句：地毯 {A - 2 * w}×{B - 2 * w}']
    elif 問 == '新面' and set(事) - {'無數'} == {'方面'} and any(('doubling' in x for x in 事.get('無數', []))):
        A = F(事['方面'], 1)
        v = 4 * A
        步 = [f'短句：正方形 面積 {A}', '短句：邊長 ×2 → 面積 ×4']
    elif 問 == '塊數' and set(事) == {'兩邊'}:
        A, B = (F(事['兩邊'], 1), F(事['兩邊'], 3))
        v = A * B
        步 = [f'短句：{A}×{B}，每塊 1×1']
    if v is None or v <= 0 or (v.denominator != 1 and 問 in ('磚數', '塊數')):
        return None
    return _ok(v, *步, f'答：{v}')
族們 = (('代數', 代數), ('比例', 比例), ('最大公因數', 最大公因數), ('面積周長', 面積周長), ('成堆列量', 成堆列量), ('幾何兩步', 幾何兩步))
觸發詞 = {'面積周長': {'area', 'circle', 'circumference', 'distance around', 'hexagon', 'octagon', 'parallelogram', 'pentagon', 'perimeter', 'rectangle', 'rectangular', 'square', 'triangle'}, '最大公因數': {'greatest', 'largest', 'maximum', 'what is the largest tile'}, '代數': {'number', 'numbers'}, '比例': {'ratio'}, '成堆列量': {' in it, how many ', 'group', 'pile', 'row', 'stack'}}

def 試(q, 族們=族們):
    try:
        import 英文樣板_A1三十三 as _G64
        if _G64._問屬性沒出現64(q):
            return None
    except ImportError:
        pass
    for 名, f in 族們:
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return _出口67(q, 名, r)
    return None

def _出口67(q, 名, r):
    try:
        import 英文樣板_A1六十七 as _G67
        return _G67.出口(q, 名, r)
    except ImportError:
        return (名, r)
