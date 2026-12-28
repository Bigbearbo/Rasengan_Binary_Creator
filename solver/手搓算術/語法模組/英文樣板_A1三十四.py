# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 英文樣板_A1三十一 as A31
D = A31._數字
_序 = ('first', 'second', 'third', 'fourth', 'fifth')

def _開(x):
    return '--不要A1三十四樣板' not in sys.argv and f'--不要A1三十四{x}' not in sys.argv

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}

def _句(q):
    return A31._句們(re.sub('\\s+', ' ', q.strip()).replace('’', "'"))

def _數(q):
    return len(A31._數們(q))

def _值(s):
    return A31._值(s.replace('$', '').replace(',', ''))

def _K(s):
    return A31._k(s)
_KRX = '(?:half|twice|double|triple|thrice|a third|one[- ]third|a quarter|one[- ]quarter|one[- ]fourth|\\d+/\\d+|(?:two|three|four|five|six|seven|eight|nine|ten|\\d+) times)'
_REF = '(?:[Tt]he (?:first|second|third|fourth|fifth)(?: [a-z]+)?|(?!The\\b|They\\b|He\\b|She\\b|Together\\b|If\\b|How\\b)[A-Z][a-z]+)'

def _ref(s):
    s = s.strip()
    m = re.match('[Tt]he (first|second|third|fourth|fifth)\\b', s)
    return m.group(1) if m else s
_移 = '(?:took|takes|ate|eats|spent|spends|gave|gives|transferred|transfers|sent|sends|used|uses|sold|sells|paid|pays|lost|loses|removed|removes|withdrew|withdraws|donated|donates)'

def 找零(q):
    if not _開('找零'):
        return None
    s = _句(q)
    全 = ' '.join(s)
    mp = re.search(f'\\b(?:Each|One|A|An) (?P<X>[a-z]+) (?:is|costs|cost) (?P<v>\\$?{D}) ?(?P<c>cents?|dollars?)?\\b', 全) or re.search(f'\\b(?P<X>[a-z]+) (?:cost|costs|are|is) (?P<v>\\$?{D}) ?(?P<c>cents?|dollars?)? (?:each|apiece)\\b', 全)
    mpay = re.search(f'\\b(?:paid|pays|gave|gives|handed|hands)(?: the [a-z]+)? \\$(?P<p>{D})\\b', 全)
    mch = re.search(f'\\b(?:got|gets|received|receives)(?: back)? \\$(?P<c>{D}) (?:in )?change\\b|\\b(?:got|gets|received|receives) \\$(?P<c2>{D}) back\\b', 全)
    if not mp or not mpay or (not mch):
        return None
    mq = re.fullmatch('How many (?P<X>[a-z]+) (?:did|does|do) (?:he|she|they|[A-Z][a-z]+) (?:buy|purchase|get)\\?', s[-1])
    if not mq or A31._單數(mq.group('X')) != A31._單數(mp.group('X')):
        return None
    價 = _值(mp.group('v'))
    if (mp.group('c') or '').startswith('cent') and (not mp.group('v').startswith('$')):
        價 = 價 / 100
    if _數(全) != 3:
        return None
    P, C = (_值(mpay.group('p')), _值(mch.group('c') or mch.group('c2')))
    v = (P - C) / 價
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：單價＝${價}', f'短句：付 ${P}、找回 ${C} → 花 ${P - C}', f'所求：個數＝{P - C}÷{價}'])
_日 = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')
_日RX = '|'.join(_日)

def _兩期合計表(X, U, T, a, 差):
    import 事實旁路 as 旁
    行 = [f'# 來源：A1三十四 兩期合計（樣板旁路；比較 差＋加總）', f'量 a1 = {旁.字(a)} ; this {U} {X}', f'量 b1 = ? ; {T} {U} {X}', '量 T1 = ? ; 兩期合計', f't0 比較(b1, a1, 數量, 差 {旁.字(差)})', 't0 加總(T1, a1, b1)', '問 T1']
    return '\n'.join(行) + '\n'
_需句 = re.compile(f'^(?P<S>[A-Z][a-z]+) (?:needs|requires|wants) (?P<N>{D}) (?P<X>[a-z]+(?: [a-z]+)?)(?: (?:for|to) [^.]*)?\\.$')
_比加 = '(?:more|longer|taller|older|heavier|bigger|larger|higher|farther|deeper|faster)'
_比減 = '(?:fewer|less|shorter|younger|lighter|smaller|lower|slower|cheaper)'
_同度 = '(?:many|much|long|tall|old|high|far|big|deep|heavy|fast)'
_動R = '(?:is|are|was|were|has|have|had|[a-z]+s|[a-z]+ed|ran|ate|sold|bought|made|got|swam|read|grew|saw|caught|drew|wrote|took|gave|won|spent)'
_E = "(?P<E>(?:(?:[A-Z][a-z]+'s|[Hh]is|[Hh]er|[Tt]heir|[Tt]he|[Aa]n?) (?:[a-z]+ ){0,3}?)?(?:[A-Z][a-z]+|[a-z]+))"

def _實(np):
    np = np.strip()
    m = re.search('([A-Z][a-z]+|[a-z]+)$', np)
    return m.group(1) if m else None

def _讀關(cl, 前主, 前客):
    cl = cl.strip().rstrip('.').strip()
    cl = re.sub('^(?:If|And|Then|So) ', '', cl)
    if cl.startswith('who '):
        if not 前客:
            return None
        cl = 前客 + ' ' + cl[4:]
    主m = re.match('(?:He|She|They|It)\\b', cl)
    if 主m:
        if not 前主:
            return None
        cl = 前主 + cl[主m.end():]
    E2 = "(?P<F>(?:(?:[A-Z][a-z]+'s|[Hh]is|[Hh]er|[Tt]heir|[Tt]he) (?:[a-z]+ ){0,3}?)?(?:[A-Z][a-z]+|[a-z]+))"
    尾 = '(?: (?:does|did|is|was|has|had|do|are|were|can|[a-z]+s|[a-z]+ed))?'
    m = re.fullmatch(f'{_E} {_動R} (?P<n>{D}) (?:[a-z]+ )?(?P<c>{_比加}|{_比減})(?: [a-z]+)? than {E2}{尾}', cl)
    if m:
        n = _值(m.group('n'))
        return ('關', _實(m.group('E')), Fraction(1), _實(m.group('F')), n if re.fullmatch(_比加, m.group('c')) else -n, 1)
    m = re.fullmatch(f'{_E} {_動R} (?P<k>{_KRX}) (?:as {_同度}(?: [a-z]+){{0,3}}? as|(?P<多>{_比加}) than) {E2}{尾}', cl)
    if m:
        k = _K(m.group('k'))
        if k is not None and m.group('多') and (k < 1):
            k = 1 + k
        return None if k is None else ('關', _實(m.group('E')), k, _實(m.group('F')), Fraction(0), _數(m.group('k')))
    m = re.fullmatch(f'{_E} {_動R} (?P<k>{_KRX}) (?:(?:her|his|their) (?:height|age|weight|size|length)|the number of [a-z ]+? (?:that )?{E2}{尾})', cl)
    if m:
        k = _K(m.group('k'))
        F = _實(m.group('F')) if m.groupdict().get('F') else 前主
        if k is None or not F:
            return None
        return ('關', _實(m.group('E')), k, F, Fraction(0), _數(m.group('k')))
    m = re.fullmatch(f'{_E} {_動R} \\$?(?P<n>{D})(?: [a-z]+){{0,3}}', cl)
    if m and (not re.search('\\b(?:than|as|times|half|twice)\\b', cl)):
        return ('知', _實(m.group('E')), _值(m.group('n')), 1)
    return None

def 關係鏈(q):
    if not _開('關係鏈'):
        return None
    if not re.search('(?i)\\b(?:than|times|twice|half|thrice|double|triple|quarter|third)\\b', q):
        return None
    s = _句(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    前 = s[:-1]
    m = re.match('(If [^,]+), (?=how|what)', 問, flags=re.I)
    if m:
        前 = 前 + [m.group(1)]
        問 = 問[m.end():]
    mq = re.fullmatch(f'(?i:how) (?:many|much|long|tall|old|far|deep|high)(?: [a-z]+){{0,3}}? (?:does|did|is|was|do|will|can) {_E}(?: [a-z]+){{0,2}}\\?', 問)
    if not mq:
        return None
    if re.search('\\bin (?:feet|inches|meters|centimeters|minutes|hours|seconds|days|weeks|dollars|cents|pounds|ounces)\\b', 問):
        return None
    目 = _實(mq.group('E'))
    新51 = __import__('os').environ.get('A1五十一') != '0'
    if 新51 and re.search('(?i)\\b(?:altogether|in total|in all|total|combined|together)\\b', 問):
        return None
    差 = None
    if __import__('os').environ.get('A1五十') != '0' and re.search('(?i)\\bthan\\b', 問):
        mc = re.fullmatch('(?i)how (?:many|much)(?: [a-z]+)? (older|younger|more|fewer|less|taller|shorter|longer|heavier|lighter|bigger|smaller|higher|farther|further) (?:[a-z]+ )?(?:is|was|are|were|does|did|will|do) (.+?)(?: (?:have|has|be|weigh|run|travel|measure|grow|earn|collect|own|get))? than (.+?)\\??', 問.strip())
        if not mc:
            return None
        X, Y = (_實(mc.group(2)), _實(re.sub('(?i)\\s+(?:is|was|does|did|has|have|do)$', '', mc.group(3))))
        if not X or not Y or X == Y:
            return None
        差 = (X, Y) if mc.group(1).lower() not in ('younger', 'fewer', 'less', 'shorter', 'lighter', 'smaller') else (Y, X)
        目 = 差[0]
    知, 關 = ({}, [])
    用 = 0
    前主 = 前客 = None
    for st in 前:
        for cl in re.split(',? and (?=[A-Z]|her |his |their )|, while |, (?=who )', st):
            r = _讀關(cl, 前主, 前客)
            if r is None:
                return None
            if r[0] == '知':
                if r[1] in 知:
                    return None
                if __import__('os').environ.get('A1四十六') != '0' and re.search('(?i)\\b[a-z]+ and (?:the |a |an |his |her )?[A-Za-z]+\\b[^\\d]*\\d', cl):
                    return None
                知[r[1]] = r[2]
                用 += r[3]
                前主 = r[1]
            else:
                if 新51 and r[1] in 知:
                    return None
                關.append(r[1:5])
                用 += r[5]
                前主, 前客 = (r[1], r[3])
    if not 關 or not 知:
        return None
    if __import__('os').environ.get('A1四十六') != '0' and any((E1 == E2 for E1, _a, E2, _b in 關)):
        return None
    if _數(' '.join(s)) != 用:
        return None
    for _ in range(len(關) + 1):
        for E1, a, E2, b in 關:
            if E2 in 知 and E1 not in 知:
                知[E1] = a * 知[E2] + b
            elif E1 in 知 and E2 not in 知 and (a != 0):
                知[E2] = (知[E1] - b) / a
    if 目 not in 知:
        return None
    if 差:
        if 差[1] not in 知:
            return None
        v = 知[差[0]] - 知[差[1]]
    else:
        v = 知[目]
    if v <= 0 or v.denominator != 1 or any((x <= 0 for x in 知.values())):
        return None
    名 = {E for r in 關 for E in (r[0], r[2])}
    if 目 not in 名:
        return None
    if 差:
        return _ok(v, [f"短句：{E1}＝{a}×{E2}{('＋' if b >= 0 else '−')}{abs(b)}" for E1, a, E2, b in 關] + [f'{差[0]}＝{知[差[0]]}、{差[1]}＝{知[差[1]]}', f'所求：差＝{差[0]}−{差[1]}＝{v}'])
    return _ok(v, [f"短句：{E1}＝{a}×{E2}{('＋' if b >= 0 else '−')}{abs(b)}" for E1, a, E2, b in 關] + [f'所求：{目}＝{v}'])
族們 = ()
觸發詞 = {'關係鏈': {'double', 'half', 'quarter', 'than', 'third', 'thrice', 'times', 'triple', 'twice'}}

def 試(q):
    if '--不要A1三十四樣板' in sys.argv:
        return None
    if __import__('os').environ.get('A1五十九') != '0' and re.search('(?i)\\b(?:\\d+|two|three|four|five|six|seven|eight|nine|ten) times (?:less|fewer|smaller|shorter|lower)\\b', q):
        return None
    for 名, f in 族們:
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
