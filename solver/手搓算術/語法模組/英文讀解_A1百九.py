# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_我 = 'A1線第一〇九任'

def 開(名=''):
    if os.environ.get('A1百九', '1') in ('0', '', 'false', 'False'):
        return False
    return not 名 or os.environ.get(f'A1百九_{名}', '1') not in ('0', 'false', 'False')

def _ER():
    import 英文讀解 as ER
    return ER

def _A88():
    import 英文讀解_A1八八 as A88
    return A88
_星 = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'
_月 = '(?:January|February|March|April|May|June|July|August|September|October|November|December)'
_序 = '(?:first|second|third|fourth|fifth|sixth|seventh|last|next|final|following|other)'
_段 = '(?:day|night|week|month|year|morning|afternoon|evening|hour|bag|game|round|trip|visit|time|attempt|try|test|quiz|lap|race|box|season|semester)'
_錨首們 = [re.compile('^(?P<a>(?:On|One) (?:the |his |her |their |a )?(?:' + _星 + 's?|' + _序 + ' ' + _段 + '))(?:,\\s*|\\s+)(?P<r>.+)$'), re.compile('^(?P<a>In the ' + _序 + ' (?:hour|day|week|month|year|minute|half|quarter|round|game))(?: once [^,]+?(?= (?:he|she|they|we|I) [a-z]+ \\d))?,?\\s+(?P<r>.+)$'), re.compile('^(?P<a>(?:Last|This|Next) (?:year|week|month|season|weekend|morning|afternoon|evening|night)(?: on ' + _星 + ')?|Yesterday|Today|Tomorrow|At the (?:start|beginning|end) of (?:the )?(?:' + _月 + '|week|month|year|day|season)),?\\s+(?P<r>.+)$')]
_錨尾 = re.compile('^(?P<r>.+?),? (?P<a>(?:last|this|next) (?:week|month|year|season|weekend)|on the season|on a particular day|on ' + _星 + '|yesterday|today)$')
_狀態 = re.compile('(?i)\\b(?:has|have|had|is|are|was|were|there)\\b')
_全問 = re.compile('(?i)\\bfrom \\w+ (?:to|through|until) \\w+|\\bboth\\b|\\ball\\b|\\btotal\\b|\\baltogether\\b|\\bin all\\b|\\bcombined\\b')

def _時鍵(t):
    return _A88()._時鍵們(t)

def _身時們(w):
    全 = getattr(w, '十三全文', '') or ''
    問 = getattr(w, '問文', '') or ''
    身 = 全.replace(問, '')
    return _時鍵(身)

def _錨可(w, 錨, r):
    if re.search('\\d', 錨):
        return False
    鍵 = _時鍵(錨)
    問 = getattr(w, '問文', '') or ''
    Tq = _時鍵(問)
    if Tq and (not _全問.search(問)) and (not 鍵 & Tq):
        return False
    if _狀態.search(r) and len(_身時們(w) - 鍵) > 0:
        return False
    return True

def _拆錨(t):
    s = t.strip().rstrip('.')
    for rx in _錨首們:
        m = rx.match(s)
        if m:
            r = m.group('r').strip()
            return (m.group('a'), r[:1].upper() + r[1:])
    m = _錨尾.match(s)
    if m:
        return (m.group('a'), m.group('r').strip())
    return None

def _記時(w, n0, 鍵):
    B = _ER()._帳(w)
    for e in B.事[n0:]:
        e['A109時'] = set(鍵)

def 錨(w, t, 試讀):
    if not 開('錨'):
        return False
    x = _拆錨(t)
    if not x:
        return False
    a, r = x
    if not _錨可(w, a, r):
        return False
    ER = _ER()
    鍵 = _時鍵(a)
    n0 = len(ER._帳(w).事)
    說 = f"短句：（A1百九 時點錨「{a}」＝時間座標 {'／'.join(sorted(鍵)) or a.lower()}，事實照讀）"
    if 試讀(w, r, 說):
        _記時(w, n0, 鍵)
        return True
    k = ER._快(w)
    w.寫(說)
    try:
        if 倍事(w, r, 錨鍵=鍵) or 倍物(w, r, 試讀):
            _記時(w, n0, 鍵)
            return True
    except ER.拒:
        pass
    ER._還(w, k)
    return False
_K = '(?P<k>twice|double|triple|thrice|half|one[- ]half|one[- ]third|a third|one[- ]quarter|a quarter|one[- ]fourth|a fourth|(?P<kn>\\d+(?:\\.\\d+)?|two|three|four|five|six|seven|eight|nine|ten) times)'
_數字 = {'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10'}
_K值 = {'twice': Fraction(2), 'double': Fraction(2), 'triple': Fraction(3), 'thrice': Fraction(3), 'half': Fraction(1, 2), 'one half': Fraction(1, 2), 'one third': Fraction(1, 3), 'a third': Fraction(1, 3), 'one quarter': Fraction(1, 4), 'a quarter': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'a fourth': Fraction(1, 4)}
_主式 = '(?:(?:Then|Later|Next|After that|Afterwards),? )?(?P<s>(?!Then\\b|Later\\b|Next\\b)[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|I|[Ww]e)'
_事式們 = [('that', re.compile('^' + _主式 + ' (?:only |also |then |just )?(?P<v>[a-z]+) ' + _K + ' (?:that|this|the same)(?: amount| many| much| number)?$')), ('as', re.compile('^' + _主式 + ' (?:only |also |then |just )?(?P<v>[a-z]+) ' + _K + ' as (?:many|much|far|long)(?: (?P<x>(?!as\\b)[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?))?(?: as(?: (?P<r>he|she|they|we|I|[A-Z][a-z]+) (?:did|does|do|had|has|was|were))?(?: (?:on|in|during|at)(?: the)?)? ?(?P<T>[A-Za-z]+(?: [a-z]+)?)?)?$')), ('差', re.compile('^' + _主式 + ' (?:only |also |then |just )?(?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<d>more|fewer|less)(?: (?P<x>(?!than\\b)[a-z][a-z\\-]*(?: (?!than\\b)[a-z][a-z\\-]*)?))? than(?: (?P<r>he|she|they|we|I|[A-Z][a-z]+) (?:did|does|do))?(?: (?:on|in|during|at)(?: the)?)? ?(?P<T>[A-Za-z]+(?: [a-z]+)?)?$')), ('what', re.compile('^' + _主式 + ' (?:only |also |then |just )?(?P<v>[a-z]+) ' + _K + ' of what (?P<r>he|she|they|we|I|[A-Z][a-z]+) (?P<v2>[a-z]+)(?: (?:on|in|during|at))?(?: the)? (?P<T>[A-Za-z]+(?: [a-z]+)?)$'))]

def _k(m):
    if m.group('kn'):
        return (None, _數字.get(m.group('kn').lower(), m.group('kn')))
    return (_K值[m.group('k').lower().replace('-', ' ')], m.group('k'))

def _事時(w, e):
    if e.get('A109時'):
        return e['A109時']
    ER = _ER()
    鍵們 = [k for k in e.get('量', {}) if k != 1]
    if len(鍵們) != 1 or 鍵們[0] not in w.字:
        return set()
    v = w.字[鍵們[0]]
    vs = str(int(v)) if Fraction(v).denominator == 1 else str(float(v))
    全 = getattr(w, '十三全文', '') or ''
    句們 = [x for x in _句成.切句(全) if x and (not x.rstrip().endswith('?'))]
    含 = [x for x in 句們 if re.search('(?<![\\d.])' + re.escape(vs) + '(?![\\d])', x)]
    if len(含) != 1:
        return set()
    del ER
    return _時鍵(含[0])

def _乘量(w, 量, f, kn):
    ER = _ER()
    if f is not None:
        return ER.乘(量, f)
    n = ER._字(w, kn)
    p = w.新('p')
    w.eqs.append(ER.加(ER.變(p), 量, -1))
    q = w.新('q')
    w.積 = getattr(w, '積', []) + [(q, list(n)[0], p)]
    return ER.變(q)

def 倍事(w, t, 錨鍵=None):
    if not 開('倍事'):
        return False
    ER = _ER()
    B = ER._帳(w)
    s = t.strip().rstrip('.')
    for 名, rx in _事式們:
        m = rx.match(s)
        if m:
            break
    else:
        return False
    try:
        主 = ER._主(w, m.group('s'))
    except ER.拒:
        return False
    v = m.group('v')
    if v.lower() in ('is', 'are', 'was', 'were', 'has', 'have', 'had'):
        return False
    r = m.groupdict().get('r')
    if r:
        try:
            if ER._主(w, r) != 主:
                return False
        except ER.拒:
            return False
    if 名 == 'what' and (not ER._同動(m.group('v2'), v)):
        return False
    T = m.groupdict().get('T')
    T鍵 = _時鍵(T) if T else set()
    if T and (not T鍵):
        return False
    if 名 == '差' and (not T鍵):
        return False
    x = m.groupdict().get('x')
    候 = [e for e in B.事 if e['主'] == 主 and (ER._同動(e['動'], v) or e['動'] == ER._lem(v))]
    if x:
        物x = ER._物(x)
        候 = [e for e in 候 if e['物'] == 物x or ER._頭(e['物']) == ER._頭(物x) or e.get('帳物') == 物x]
    if 名 == 'that':
        if not B.事 or B.事[-1] not in 候:
            return False
        候 = [B.事[-1]]
    elif T鍵:
        候 = [e for e in 候 if T鍵 & _事時(w, e)]
    if 錨鍵 and len(候) > 1:
        候 = [e for e in 候 if not _事時(w, e) & 錨鍵]
    if len(候) != 1:
        return False
    e = 候[0]
    if 名 == '差':
        sgn = 1 if m.group('d') == 'more' else -1
        量 = ER.加(e['量'], ER._字(w, m.group('n')), sgn)
        關 = f"{('+' if sgn > 0 else '−')}{m.group('n')}"
    else:
        f, kn = _k(m)
        量 = _乘量(w, e['量'], f, kn)
        關 = f"{m.group('k')} ×"
    w.寫(f"短句：（A1百九 倍事：{關} 被指事件 {主} {e['動']} {ER._顯式(e['量'], w)} {e['物']}" + (f"（{'／'.join(sorted(T鍵))}）" if T鍵 else '') + '）')
    ER._事件(w, 主, e['物'], v, 量, e['類'], 對方=None)
    return True
_物式們 = [('並', re.compile('^There (?P<be>are|were|is|was) (?P<n>\\d+(?:\\.\\d+)?) (?P<y>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) and ' + _K + ' as (?:many|much) (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)(?P<loc> (?:in|at|on) (?:the |a |an )?[a-z][a-z ]*)?$')), ('有', re.compile('^There (?:are|were|is|was) ' + _K + ' as (?:many|much) (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) as (?:there (?:are|were) )?(?P<y>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)(?P<loc> (?:in|at|on) (?:the |a |an )?[a-z][a-z ]*)?$')), ('主', re.compile('^(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|(?:The|His|Her|Their) [a-z]+) (?:' + __import__('規則語言').編譯('量·持有動詞') + ') ' + _K + ' as (?:many|much) (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) as (?P<y>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)$'))]

def 倍物(w, t, 試讀):
    if not 開('倍物'):
        return False
    ER = _ER()
    B = ER._帳(w)
    s = t.strip().rstrip('.')
    for 名, rx in _物式們:
        m = rx.match(s)
        if m:
            break
    else:
        return False
    物x = ER._物(m.group('x'))
    物y = ER._物(m.group('y'))
    if not 物x or not 物y or 物x == 物y or (ER._頭(物x) == ER._頭(物y)):
        return False
    if 名 == '並':
        loc = m.group('loc') or ''
        if not 試讀(w, f"There {m.group('be')} {m.group('n')} {m.group('y')}{loc}"):
            return False
        主 = B.末主
        if not 主 or ER._頭(B.末物 or '') != ER._頭(物y):
            raise ER.拒('A1百九 倍物：前半句讀完帳主／物對不上')
        kY = ER._找帳(w, 主, 物y, 開新=False)
    elif 名 == '有':
        候 = sorted({k for k in B.帳 if k[1] == 物y or ER._頭(k[1]) == ER._頭(物y)})
        if len(候) != 1:
            return False
        kY = 候[0]
        主 = kY[0]
    else:
        try:
            主 = ER._主(w, m.group('s'))
        except ER.拒:
            return False
        kY = ER._找帳(w, 主, 物y, 開新=False)
    if not kY or kY not in B.帳:
        if 名 == '並':
            raise ER.拒('A1百九 倍物：被指的物沒有帳')
        return False
    f, kn = _k(m)
    式 = _乘量(w, B.帳[kY], f, kn)
    ER._比帳(w, 主, 物x, 式, f"（A1百九 倍物）{主} 的 {物x} = {m.group('k')} × 【{主} 的 {kY[1]}】")
    return True

def 補讀(w, t, 試讀):
    if not 開():
        return False
    問 = getattr(w, '問文', '') or ''
    if _時鍵(問) and (not _全問.search(問)):
        return False
    ER = _ER()
    for f in (lambda: 錨(w, t, 試讀), lambda: 倍事(w, t), lambda: 倍物(w, t, 試讀)):
        k = ER._快(w)
        try:
            if f():
                return True
        except ER.拒:
            ER._還(w, k)
    return False
