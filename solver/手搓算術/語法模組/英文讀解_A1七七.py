# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from 英文讀解_後備吸收 import _值, _句, _數, _乾淨
import 數詞 as _數詞表
from 集合名 import 集 as _集, 式 as _名式

def 開():
    return os.environ.get('A1七七', '1') != '0' and '--不要A1七七' not in sys.argv

def _子(名):
    return os.environ.get('A1七七' + 名, '1') != '0'
_數詞 = {**_數詞表.冠, **_數詞表.一到(10)}
_找數 = re.compile('(?<![\\w.])\\$?(' + _數 + ')(?![\\d.]*[A-Za-z])')

def _數們(s):
    return [_值(m.group(1)) for m in _找數.finditer(s)]

def _收(v, 說):
    值 = int(v) if v.denominator == 1 else float(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': [f'（A1七七 {說}）', f'答：{值}']}

def _幹(w):
    w = w.lower()
    return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w
_能力句 = re.compile("^(?:[A-Za-z']+ ){1,3}(?:still )?(?:" + _集('A1七七·能力句') + ")(?: still)? (?:enough [a-z ]+? (?:left )?to [a-z]+|room (?:left )?for|space (?:left )?for)\\b[^.]*?\\b\\d[\\d,]* more\\b[^.]*\\.$|^(?:[A-Za-z']+ ){1,3}can still (?:" + _集('A1七七·能力句_2') + ') \\d[\\d,]* more\\b[^.]*\\.$')
_問能力 = re.compile('(?i)\\b(?:can|could|enough|room|space|able|if|will|would|when|left to)\\b')

def _能力(q):
    s = _句(q)
    if len(s) < 3 or _問能力.search(s[-1]):
        return (q, [])
    中 = [i for i, t in enumerate(s[:-1]) if _能力句.match(t)]
    if len(中) != 1:
        return (q, [])
    t = s[中[0]]
    return (' '.join((x for i, x in enumerate(s) if i != 中[0])), [f'剩餘能力句標未用：{t}'])
_分動 = '(?:puts?|placed|places|divides|divided|splits?|packs|packed|sorts|sorted|separates|separated)'
_同量 = re.compile('^(?:He|She|They|[A-Z][a-z]+) (?:puts?|places|placed) (?:' + _集('A1七七·同量') + ')(?: of [a-z]+)? in(?:to)? each ([a-z]+)\\.$')

def _分組(q):
    s = _句(q)
    if len(s) < 3:
        return (q, [])
    for i, t in enumerate(s[:-1]):
        m = re.match('^(?:He|She|They|[A-Z][a-z]+) ' + _分動 + (' (?:them|all of them|(?:all )?(?:of )?(?:' + _集('A1七七·分組_字_2') + ') ([a-z]+))(?: equally| evenly)? into (\\d+|') + '|'.join(_數詞) + ') ([a-z]+)(?: equally| evenly)?(?: with the same number(?: of [a-z]+)? in each [a-z]+)?\\.$', t)
        if not m:
            continue
        N = _值(m.group(2)) if m.group(2)[0].isdigit() else Fraction(_數詞[m.group(2)])
        容 = m.group(3)
        均 = bool(re.search(_集('A1七七·分組_字'), t))
        刪 = {i}
        if i + 1 < len(s) - 1:
            m2 = _同量.match(s[i + 1])
            if m2 and _幹(m2.group(1)) == _幹(容):
                均 = True
                刪.add(i + 1)
        if not 均 or not N:
            return (q, [])
        M = X = None
        for t0 in reversed(s[:i]):
            ns = _數們(t0)
            if ns:
                mm = re.search('\\b(?:has|have|had|bought|buys|collected|picked|got|made|baked)\\s+(' + _數 + ') ([a-z]+)', t0)
                if len(ns) != 1 or not mm:
                    return (q, [])
                M, X = (_值(mm.group(1)), mm.group(2))
                break
        if M is None or (m.group(1) and _幹(m.group(1)) != _幹(X)):
            return (q, [])
        if M % N:
            return (q, [])
        每 = M / N
        問 = s[-1]
        if re.search('\\b' + re.escape(_幹(容)) + '', 問.lower()) or _幹(X) not in 問.lower():
            return (q, [])
        rest = [x for j, x in enumerate(s) if j not in 刪]
        用 = []
        for j in range(i, len(rest) - 1):
            x = rest[j]
            pat = re.compile('\\b(gives?|gave|donates?|donated|loses?|lost)( away)? (\\d+|' + '|'.join(_數詞) + (') (?:of (?:' + _集('A1七七·分組_字_3') + ') )?(') + re.escape(_幹(容)) + '(?:s|es)?)(?: of [a-z]+)?\\b')
            mx = pat.search(x)
            if mx:
                k = _值(mx.group(3)) if mx.group(3)[0].isdigit() else Fraction(_數詞[mx.group(3)])
                n = k * 每
                if n > M:
                    return (q, [])
                v = int(n)
                rest[j] = x[:mx.start()] + f"{mx.group(1)}{mx.group(2) or ''} {v} {X}" + x[mx.end():]
                用.append(f'分組送出：{N} {容} 每 {每}，送 {k} {容}＝{v} {X}')
                _改寫註(q, v, M, N, 容, k)
        if not 用:
            return (q, [])
        return (' '.join(rest), 用)
    return (q, [])

def _改寫註(q, v, M, N, 容, k):
    if os.environ.get('概念子檔旁路') == '0':
        return
    try:
        import 事實旁路 as 旁
        旁.註(q, v, [f'量 m1 = {旁.字(M)} ; 分裝前的量（題文）', f'量 k1 = {旁.字(N)} ; {容} 數', f'量 b1 = ? ; 每 {容}', f'量 g1 = {旁.字(k)} ; 送出的 {容} 數', 't0 比較(m1, b1, 物1, 倍 k1)   # 分成 k1 份、每份一樣（the same number in each）'], 'g1 * b1')
    except Exception:
        pass
_分數字 = {'half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'one-third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'one-fourth': Fraction(1, 4), 'a fifth': Fraction(1, 5), 'one fifth': Fraction(1, 5), 'one-fifth': Fraction(1, 5), 'two thirds': Fraction(2, 3), 'two-thirds': Fraction(2, 3), 'three quarters': Fraction(3, 4), 'three-quarters': Fraction(3, 4), 'three fourths': Fraction(3, 4), 'three-fourths': Fraction(3, 4)}

def _分數給(q):
    s = _句(q)
    if len(s) < 3:
        return (q, [])
    for i, t in enumerate(s[:-1]):
        m = re.match('^(' + _名式() + ') (' + _集('A1七七·分數給_字_2') + ') (' + '|'.join(sorted(_分數字, key=len, reverse=True)) + ('|\\d+/\\d+) of (?:' + _集('A1七七·分數給_字') + ') ([a-z]+) to (' + _名式() + ')\\.$'), t)
        if not m:
            continue
        A, 動, 分字, X, B = m.groups()
        f = _分數字.get(分字) if '/' not in 分字 else _值(分字)
        if not f or not 0 < f < 1:
            return (q, [])
        前 = ' '.join(s[:i])
        帳 = re.findall('\\b' + A + (' (?:' + _集('A1七七·分數給_字_3') + ') (') + _數 + ') ' + re.escape(X) + '\\b', 前)
        if len(帳) != 1:
            return (q, [])
        起 = max((j for j, x in enumerate(s[:i]) if re.search('\\b' + A + (' (?:' + _集('A1七七·分數給_字_3') + ') ') + re.escape(帳[0]), x)))
        for x in s[起 + 1:i]:
            if re.search('\\b(?:' + A + '|[Hh]e|[Ss]he|[Tt]hey)\\b', x):
                return (q, [])
        n = f * _值(帳[0])
        if n.denominator != 1:
            return (q, [])
        s2 = list(s)
        s2[i] = f'{A} {動} {int(n)} {X} to {B}.'
        return (' '.join(s2), [f'分數移轉：{分字} of {A} 的 {帳[0]} {X}＝{int(n)}'])
    return (q, [])
_方式 = [('skateboard(?:ed|s|ing)?|skated?|skates|skating', 'skate'), ('walk(?:ed|s)?', 'walk'), ('jogg?(?:ed|s)?', 'jog'), ('r[au]n(?:s)?', 'run'), ('biked?|bikes|cycled?|cycles', 'bike'), ('dr(?:o|i)ve(?:s)?|driven', 'drive'), ('sw[ai]m(?:s)?', 'swim'), ('hiked?|hikes', 'hike'), ('rowed|rows?', 'row')]
_方式式 = '|'.join((f'(?:{p})' for p, _ in _方式))
_距單 = '(miles?|kilometers?|km|meters?|blocks|laps|yards|feet)'

def _哪式(w):
    for p, 名 in _方式:
        if re.fullmatch(p, w.lower()):
            return 名
    return None

def _移動(q):
    s = _句(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    mq = re.match('^How (?:many ' + _距單 + ('|far) (?:' + _集('A1七七·移動_字') + ') (?:[A-Z][a-z]+|he|she|they) (') + _方式式 + ')(?: in total| in all| altogether| total)?\\?$', 問)
    if not mq:
        return None
    問式 = _哪式(mq.group(2))
    段 = []
    單 = mq.group(1)
    六四 = os.environ.get('英文讀解_六四', '1') != '0'
    for t in s[:-1]:
        ns = _數們(t)
        if 六四:
            ns = _數們(t[:1].lower() + t[1:])
            if re.search('(?i)\\beach\\b|\\bapiece\\b|\\bof them\\b', t):
                return None
        用數 = 0
        for m in re.finditer('\\b(' + _方式式 + ')\\b(?: for)?(?: another| an additional| a further)? (' + _數 + ') ' + _距單 + '|\\b(' + _方式式 + ')\\b (?:all )?(?:the way )?back(?: home| to [a-z ]+)?', t):
            if m.group(1):
                if 單 and _幹(m.group(3)) != _幹(單):
                    return None
                段.append((_哪式(m.group(1)), _值(m.group(2)), '去'))
                用數 += 1
            else:
                去 = sum((d for _, d, k in 段 if k == '去'))
                if not 去:
                    return None
                段.append((_哪式(m.group(4)), 去, '回'))
        if 用數 != len(ns):
            return None
    if len(段) < 2 or 問式 not in {x for x, _, _ in 段} or (len({x for x, _, _ in 段}) < 2 and (not any((k == '回' for *_, k in 段)))):
        return None
    v = sum((d for x, d, _ in 段 if x == 問式))
    return (v, '；'.join((f"{x} {d}{('（回程＝去程合）' if k == '回' else '')}" for x, d, k in 段)) + f'；問 {問式} → {v}')
_大 = {'more', 'longer', 'older', 'taller', 'heavier', 'bigger', 'larger', 'greater', 'higher'}
_小 = {'fewer', 'less', 'shorter', 'younger', 'lighter', 'smaller', 'lower'}
_合字 = re.compile('\\b(?:total|together|combined|sum|in all|altogether|both)\\b')
_虛 = {'the', 'a', 'an', 'one', 'of', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'pays', 'paid', 'earns', 'costs', 'weighs', 'he', 'she', 'they', 'it', 'his', 'her', 'their'}

def _錢(t):
    return bool(re.search('\\$\\s?\\d|\\b\\d[\\d,.]* (?:cents?|dollars?|pennies worth)\\b|\\bworth\\b', t))

def _和差(q):
    s = _句(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    mif = re.match('^(.*?)\\s*,?\\s+if (.+?)\\?$', 問)
    身 = list(s[:-1])
    if mif:
        問, 身 = (mif.group(1) + '?', 身 + [mif.group(2) + '.'])
    if _數們(問):
        return None
    S = D = None
    差 = None
    for t in 身:
        ns = [x for x in _數們(t) if x is not None]
        if not ns:
            if re.search('\\b(?:times|twice|half|thrice)\\b', t):
                return None
            continue
        if len(ns) == 1 and ns[0] == 2 and re.search('\\b2 [a-z]+\\b', t) and (not _合字.search(t)) and (' than ' not in t):
            continue
        if re.search('\\b(?:times|twice|half|thrice)\\b', t) or re.search('\\b[A-Z][a-z]+, [A-Z][a-z]+,? and [A-Z][a-z]+\\b', t):
            return None
        m = re.search('\\$?(' + _數 + ')(?: ([a-z]+))? (' + '|'.join(_大 | _小) + ')(?: ([a-z]+))? than (.+?)[.?]?$', t)
        if m and len(ns) == 1 and (D is None):
            if re.search('\\b(?:who|which|that|whose)\\b.*\\b(?:as (?:' + _集('A1七七·和差_字') + ')|times|twice|half|than)\\b', m.group(5)):
                return None
            D = _值(m.group(1))
            D錢 = _錢(t)
            比 = m.group(3)
            if m.group(4):
                A字, B字 = (m.group(4), m.group(5))
            else:
                A字 = t[:m.start()].strip()
                B字 = m.group(5)
            差 = (A字, B字, 比 in _大)
            continue
        if _合字.search(t) and len(ns) == 1 and (S is None) and (' than ' not in t):
            S = ns[0]
            S錢 = _錢(t)
            continue
        return None
    if S is None or D is None or (not 0 < D < S):
        return None
    if S錢 != D錢:
        return None
    if S錢 and re.match('How many (?!dollars|cents)', 問):
        return None
    A字, B字, A大 = 差
    ql = 問.lower()
    要大 = None
    for w in re.findall('[a-z]+', ql):
        if w in ('shorter', 'smaller', 'younger', 'lighter', 'lower'):
            要大 = False if 要大 is None else '衝'
        elif w in ('longer', 'larger', 'bigger', 'older', 'taller', 'heavier', 'greater', 'higher'):
            要大 = True if 要大 is None else '衝'
    if 要大 == '衝':
        return None
    if 要大 is None:
        a = {_幹(w) for w in re.findall('[a-z0-9]+', A字.lower())} - _虛
        b = {_幹(w) for w in re.findall('[a-z0-9]+', B字.lower())} - _虛
        a, b = (a - b, b - a)
        qw = {_幹(w) for w in re.findall('[a-z0-9]+', ql)}
        中a, 中b = (bool(a & qw), bool(b & qw))
        if 中a == 中b:
            return None
        要大 = A大 if 中a else not A大
    v = (S + D) / 2 if 要大 else (S - D) / 2
    if v <= 0 or (v.denominator != 1 and '$' not in q):
        return None
    return (v, f"合 {S}、差 {D}（{A字} {('大' if A大 else '小')}於 {B字}）；問{('大' if 要大 else '小')} → ({S}{('＋' if 要大 else '−')}{D})÷2＝{v}")
_等條 = ',? (?:so that|so) (?:' + _集('A1七七·等條') + ') (?:' + _集('A1七七·等條_2') + ')?(?:have|has) (?:' + _集('A1七七·等條_3') + ')(?: amount| number)?(?: of [a-z]+)?'

def _等量(q):
    s = _句(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    擴 = _子('等量擴')
    mq = re.match('^How (?:much(?: money)?|many ([a-z]+)) (?:' + _集('A1七七·等量_字_5') + ') (' + _名式() + ') (?:need to |have to )?(?:give|pay) (?:to )?(' + _名式() + ')' + (_等條 if 擴 else _等條.replace('they both|they each|', '').replace('each |both )', 'each )')) + '\\?$', 問)
    求 = '給'
    身 = s[:-1]
    if not mq and (not 擴):
        return None
    if not mq:
        句等 = [i for i, t in enumerate(身) if re.match('^(' + _名式() + ') (?:' + _集('A1七七·等量_字') + ') (' + _名式() + ') (?:just )?enough(?: ([a-z]+))?' + _等條 + '\\.?$', t)]
        if len(句等) != 1 or 句等[0] != len(身) - 1:
            return None
        m = re.match('^(' + _名式() + ') (?:' + _集('A1七七·等量_字') + ') (' + _名式() + ') (?:just )?enough(?: ([a-z]+))?', 身[-1])
        G, R, 物 = (m.group(1), m.group(2), m.group(3))
        m2 = re.match('^How many ([a-z]+) (?:' + _集('A1七七·等量_字_2') + ') (' + _名式() + ') (?:have|has) (?:' + _集('A1七七·等量_字_3') + ')\\?$', 問)
        m3 = re.match('^How many ([a-z]+) (?:does|did) (' + _名式() + ') (?:' + _集('A1七七·等量_字_4') + ') (?:to )?(' + _名式() + ')\\?$', 問)
        if m2 and m2.group(2) in (G, R):
            求, 物2 = ('有', m2.group(1))
        elif m3 and (m3.group(2), m3.group(3)) == (G, R):
            求, 物2 = ('給', m3.group(1))
        else:
            return None
        if 物 and _幹(物) != _幹(物2):
            return None
        物 = 物2
        身 = 身[:-1]
    else:
        物, G, R = mq.groups()
    帳 = {}
    for t in 身:
        for m in re.finditer('\\b(' + _名式() + ') (?:' + _集('A1七七·等量_字_6') + ') (\\$?)(' + _數 + ')(?: ([a-z]+))?', t):
            if m.group(1) in 帳:
                return None
            if 物 and _幹(m.group(4) or '') != _幹(物):
                return None
            帳[m.group(1)] = _值(m.group(3))
        if len(_數們(t)) != sum((1 for _ in re.finditer('\\b[A-Z][a-z]+ (?:' + _集('A1七七·等量_字_6') + ') \\$?' + _數, t))):
            return None
    if set(帳) != {G, R}:
        return None
    v = (帳[G] - 帳[R]) / 2
    if v <= 0 or (v.denominator != 1 and '$' not in q):
        return None
    if 求 == '有':
        return (帳[G] - v, f'{G} {帳[G]}、{R} {帳[R]}；{G} 給 x 使一樣：{帳[G]}−x＝{帳[R]}+x → x＝{v}，各有 {帳[G] - v}')
    return (v, f'{G} {帳[G]}、{R} {帳[R]}；給到一樣＝({帳[G]}−{帳[R]})÷2＝{v}')

def 解(q, 讀):
    for 名, f in (('能力', _能力), ('分組', _分組), ('分數給', _分數給)):
        if not _子(名):
            continue
        q2, 用 = f(q)
        if 用 and q2 != q:
            r = 讀(q2)
            if _乾淨(r):
                return dict(r, 過程=list(r['過程']) + [f"（A1七七 {'、'.join(用)}｜{q2[-200:]}）"])
    for 名, f, 說 in (('移動', _移動, '移動方式分帳'), ('和差', _和差, '和差兩未知'), ('等量', _等量, '等量移轉')):
        if not _子(名):
            continue
        x = f(q)
        if x and x[0] > 0:
            return _收(x[0], f'{說}：{x[1]}')
    import 英文讀解_A1七八 as _A78
    return _A78.救(q, 讀)
if __name__ == '__main__':
    import 英文讀解 as ER
    for q in sys.argv[1:]:
        if q.startswith('--'):
            continue
        print('能力：', _能力(q)[1], '分組：', _分組(q)[1], '分數給：', _分數給(q)[1])
        print('移動：', _移動(q), '和差：', _和差(q), '等量：', _等量(q))
        r = 解(q, ER.解)
        print('答：', r and r['value'])
        for l in (r or {}).get('過程', [])[-3:]:
            print('  ', l)
