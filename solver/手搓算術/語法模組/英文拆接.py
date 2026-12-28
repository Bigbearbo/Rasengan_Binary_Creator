# -*- coding: utf-8 -*-
from __future__ import annotations
import 數詞 as _數詞表
import os
import re
import sys

def 開(型=None):
    if '--不要英文拆接' in sys.argv:
        return False
    if 型 and f'--不要拆接_{型}' in sys.argv:
        return False
    if 型 and os.environ.get(f'英文拆接_{型}') in ('0', '1'):
        return os.environ[f'英文拆接_{型}'] == '1'
    e = os.environ.get('英文拆接')
    if e in ('0', '1'):
        return e == '1'
    import 載入
    return bool(int(載入.參數('英文拆接_開', 0)))
_個 = dict(_數詞表.個)
_十 = dict(_數詞表.十)
_倍 = dict(_數詞表.倍)
_分母 = '(?:halves|half|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)'
_T = '|'.join(sorted(_十, key=len, reverse=True))
_O = '|'.join(sorted((w for w in _個 if w != 'one'), key=len, reverse=True))
_O19 = '|'.join(sorted((w for w in _個 if 1 <= _個[w] <= 9), key=len, reverse=True))
_M = '|'.join(_倍)
_RE數 = re.compile('(?<![\\w-])(?:(?P<half>half an?)\\s+(?P<hd>dozen)|(?P<art>an?)\\s+(?P<am>hundred|thousand|dozen)|(?:(?P<t>' + _T + ')(?:[- ](?P<o1>' + _O19 + '))?|(?P<o>' + _O + '|one(?=\\s+(?:' + _M + ')\\b)))(?:\\s+(?P<m>' + _M + ')\\b)?)(?![\\w])', re.I)
_一段數 = '(?:(?:' + _T + ')(?:[- ](?:' + _O19 + '|one)\\b)?|(?:one|' + _O + '))'
_RE大 = re.compile('(?<![\\w-])(?:an?\\s+(?=hundred|thousand)|' + _一段數 + '\\s+(?=hundred|thousand))?(?:(?:hundred|thousand)(?:\\s+(?:and\\s+)?(?:' + _一段數 + ')(?:\\s+hundred(?:\\s+(?:and\\s+)?' + _一段數 + ')?)?)?|' + _一段數 + ')(?!\\w)(?!\\s+(?:' + _分母[3:-1] + ')\\b)', re.I)
_分母值 = dict(_數詞表.分母值)
_RE連分 = re.compile('(?<![\\w-])(' + '|'.join(sorted((w for w in _個 if 2 <= _個[w] <= 9), key=len, reverse=True)) + ')-(' + _分母 + ')(?![\\w-])', re.I)
_RE空分 = re.compile('(?<![\\w-])(' + '|'.join(sorted((w for w in _個 if 2 <= _個[w] <= 9), key=len, reverse=True)) + ') (halves|thirds|quarters|fourths|fifths|sixths|sevenths|eighths|ninths|tenths)(?= of\\b)', re.I)

def _數值(m):
    if m.group('half'):
        return 6
    if m.group('art'):
        return _倍[m.group('am').lower()]
    v = _十[m.group('t').lower()] + (_個[m.group('o1').lower()] if m.group('o1') else 0) if m.group('t') else _個[m.group('o').lower()]
    if m.group('m'):
        v *= _倍[m.group('m').lower()]
    return v
_RE第幾尾 = re.compile('-(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)\\b', re.I)
_小 = '(?:an?|' + '|'.join((w for w in _個 if 1 <= _個[w] <= 19)) + '|\\d+)'
_合成 = [(re.compile(式, re.I), 算) for 式, 算 in (('\\ba couple (?:of )?dozen\\b', lambda m: '24'), (f'\\b(?P<n>{_小}) dozen and (?:a|one) half\\b', lambda m: str(_幾(m['n']) * 12 + 6)), (f'(?<!the )(?<!first )(?<!last )\\b(?P<n>two|three|four|five|six|seven|eight|nine) score(?: and (?P<又>{_小}))?(?= [a-z]+)(?! (?:points?|goals?|runs?|an?|the|more|less|fewer|as)\\b)', lambda m: str(_幾(m['n']) * 20 + (_幾(m['又']) if m['又'] else 0))), (f'\\b(?P<n>{_小}) and (?:a|one) half(?= [a-z]+s\\b)', lambda m: f"{_幾(m['n'])}.5"), ('(?<=[a-z], )(?P<n>one|two|three|four|five|six|seven|eight|nine)-(?P<d>half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)(?![\\w-])', lambda m: f"{_幾(m['n'])}/{_數詞表.分母字[m['d'].lower()]}"))]

def _幾(w: str) -> int:
    return int(w) if w.isdigit() else 1 if w.lower() in ('a', 'an') else _個[w.lower()]

def 合成一個數(q: str) -> str:
    for 式, 算 in _合成:
        q = 式.sub(算, q)
    return q

def 大數字(q, 起=10):
    出, i = ([], 0)
    for m in _RE大.finditer(q):
        新 = 數字詞(m[0])
        頭 = not q[:m.start()].strip() or q[:m.start()].rstrip()[-1] in '.?!:;"“'
        if not 新.isdigit() or int(新) < 起 or 'dozen' in m[0].lower() or _RE第幾尾.match(q, m.end()) or (m[0][0].isupper() and (not 頭)):
            continue
        出.append(q[i:m.start()] + 新)
        i = m.end()
    return ''.join(出) + q[i:]

def 數字詞(s):
    分 = lambda m: f"{_個[m.group(1).lower()]}/{_分母值[m.group(2).lower().rstrip('s') if m.group(2).lower() not in ('halves',) else 'half']}"
    s = _RE連分.sub(分, s)
    if os.environ.get('讀英文二十空白分數', '1') != '0':
        s = _RE空分.sub(分, s)

    def f(m):
        後 = s[m.end():m.end() + 12].lstrip().lower()
        if re.match(_分母 + '\\b', 後):
            return m.group(0)
        if re.match('(?:of|or)\\b', 後) and (not m.group('art')) and (not m.group('half')):
            return m.group(0)
        return str(_數值(m))
    if '--不要讀解_三二複合數' in sys.argv:
        return _RE數.sub(f, s)
    out, i = ([], 0)
    ms = list(_RE數.finditer(s))
    k = 0
    while k < len(ms):
        m = ms[k]
        out.append(s[i:m.start()])
        r = f(m)
        if r == m.group(0) or not r.isdigit():
            out.append(r)
            i = m.end()
            k += 1
            continue
        v = int(r)
        級 = _倍.get((m.group('m') or m.group('am') or '').lower()) if not m.group('half') else None
        end = m.end()
        while 級 in (100, 1000) and k + 1 < len(ms):
            n = ms[k + 1]
            if not re.fullmatch('\\s+(?:and\\s+)?', s[end:n.start()], re.I):
                break
            r2 = f(n)
            if not r2.isdigit() or r2 == n.group(0) or int(r2) >= 級 or n.group('art') or n.group('half'):
                break
            v += int(r2)
            級2 = _倍.get((n.group('m') or '').lower())
            end = n.end()
            k += 1
            級 = 級2 if 級2 in (100,) and 級 == 1000 else None
        out.append(str(v))
        i = end
        k += 1
    out.append(s[i:])
    return ''.join(out)
_稱 = re.compile('\\b(Mr|Mrs|Ms|Dr)\\.?\\s+([A-Z][a-z]+)\\b')

def 稱謂(s):
    return _稱.sub(lambda m: m.group(1) + m.group(2).lower(), s)
_月日 = '(?:January|February|March|April|May|June|July|August|September|October|November|December|(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day)'
_數後大寫 = re.compile('(?<=\\d )([A-Z][a-z]{2,})\\b(?! [A-Z][a-z])')

def 物名小寫(s):
    return _數後大寫.sub(lambda m: m.group(1) if re.fullmatch(_月日, m.group(1)) else m.group(1).lower(), s)
_冠主 = re.compile('(?:(?<=^)|(?<=[.!?] ))(?:A|An|The) ([a-z]{3,}) (?=(?:had|has|have|bought|picked|found|received|made|sold|ate|lost|collected)\\b)')

def 冠詞主詞(s):
    return _冠主.sub(lambda m: m.group(1).capitalize() + ' ', s)
_問詞 = '(?:how|what|which|who)'

def 斷句(s):
    s = re.sub('(?<=\\w)\\s+\\.\\s+(' + _問詞 + ')\\b', lambda m: '. ' + m.group(1).capitalize(), s)
    return re.sub('((?:How|What|Which|Who)\\b[^.?]*\\?)\\s+(If\\s+' + 詞('總共', 只=('total',)) + '[^.?]*\\.)\\s*$', '\\2 \\1', s)

def 前處理(q):
    log = []
    s = q
    if 開('物名'):
        s2 = 物名小寫(s)
        if s2 != s:
            log.append(('物名', s, s2))
            s = s2
    if os.environ.get('英文拆接_冠詞主詞') == '1' and 開('冠詞主詞'):
        s2 = 冠詞主詞(s)
        if s2 != s:
            log.append(('冠詞主詞', s, s2))
            s = s2
    if 開('倒裝總數'):
        s2 = 斷句(s)
        if s2 != s:
            log.append(('斷句', s, s2))
            s = s2
    if 開('稱謂'):
        s2 = 稱謂(s)
        if s2 != s:
            log.append(('稱謂', s, s2))
            s = s2
    if 開('數字詞'):
        s2 = 數字詞(s)
        if s2 != s:
            log.append(('數字詞', s, s2))
            s = s2
    import 英文讀解_七九 as _七九
    s2, 型們 = _七九.前寫(s)
    if s2 != s:
        log.append(('讀英七九_' + '／'.join(型們), s, s2))
        s = s2
    return (s, log)
_行頭 = re.compile('^\\s*(?:\\d+\\.\\s*)?([a-z_]+)\\((.*?)\\)\\.\\s+"')

def _拆參(a):
    out, d, cur = ([], 0, '')
    for ch in a:
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
        if ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    out.append(cur.strip())
    return out

def _事實(前文行):
    out = []
    for ln in 前文行 or []:
        m = _行頭.match(ln)
        if m and m.group(1) != 'ask':
            out.append((m.group(1), _拆參(m.group(2))))
    return out
_非人 = {'-', '?', 'usd', 'dollar', 'start', 'now', 'everyone', 'all'}

def _有帳的人(前文行):
    out = []
    for p, a in _事實(前文行):
        if p in ('have', 'change', 'buy', 'get', 'sell', 'spend') and len(a) >= 2 and re.fullmatch('[a-z][a-z ]*', a[0]) and (a[0] not in _非人):
            out.append((a[0], a[1]))
        elif p == 'transfer' and len(a) >= 3 and re.fullmatch('[a-z][a-z ]*', a[1]) and (a[1] not in _非人):
            out.append((a[1], a[2]))
    return out

def _指(代, 本句主, 前文行):
    if 代 not in ('him', 'her'):
        return 代.lower()
    人 = {p for p, _ in _有帳的人(前文行) if p != 本句主}
    return next(iter(人)) if len(人) == 1 else None

def _借單位(人, 前文行):
    for p, u in reversed(_有帳的人(前文行)):
        if p == 人 and u not in _非人:
            return u
    return None
_數詞 = '\\d+(?:\\.\\d+)?'
_名 = '[A-Z][a-z]+(?: [A-Z][a-z]+)?'
_副 = '(?:(?:also|then|just|later|again|now)\\s+)*'

class _非動集(set):

    def __contains__(self, v):
        if set.__contains__(self, v):
            return True
        if '--不要未完成移轉' in sys.argv or not isinstance(v, str):
            return False
        return bool(re.fullmatch(詞('未完成移轉'), v, re.I))
_非動 = _非動集({'has', 'had', 'have', 'is', 'was', 'are', 'were', 'does', 'did', 'will', 'would', 'can', 'could', 'see', 'saw'})
_物 = '(?i:[a-z][a-z-]*(?: [a-z][a-z-]*)?)'

def _單(w):
    import 逐句多路 as M
    return M._sing(w.lower())
_RG = re.compile('^(?P<S>' + _名 + ')\\s+' + _副 + '(?P<v>[a-z]{3,})\\s+(?P<r>him|her|' + _名 + ')\\s+(?P<n>' + _數詞 + ')\\s+more(?:\\s+(?P<u>' + _物 + '))?\\s*[.!]?$')
_RT = re.compile('^(?P<S>' + _名 + ')\\s+' + _副 + '(?P<v>[a-z]{3,})\\s+(?P<n>' + _數詞 + ')(?:\\s+(?P<u>(?!from\\b)' + _物 + '))?\\s+from\\s+(?P<r>him|her|' + _名 + ')\\s*[.!]?$')

def _給(t, q, 主體, 前文行):
    m = _RG.match(t)
    if not m or m.group('v') in _非動:
        return None
    S = m.group('S').lower()
    R = _指(m.group('r'), S, 前文行)
    if not R or R == S:
        return None
    U = _單(m.group('u')) if m.group('u') else _借單位(R, 前文行)
    if not U:
        return None
    return [f"transfer({S}, {R}, {U}, {m.group('n')}, -)"]

def _取(t, q, 主體, 前文行):
    m = _RT.match(t)
    if not m or m.group('v') in _非動:
        return None
    S = m.group('S').lower()
    R = _指(m.group('r'), S, 前文行)
    if not R or R == S:
        return None
    U = _單(m.group('u')) if m.group('u') else _借單位(R, 前文行)
    if not U:
        return None
    return [f"transfer({R}, {S}, {U}, {m.group('n')}, -)"]
_RS = re.compile('^(?P<S>' + _名 + ')\\s+(?:(?:wants|decides|plans|needs|tries|likes|has) to\\s+|would like to\\s+|will\\s+|can\\s+)?(?P<v>[a-z]{3,})\\s+(?P<n>' + _數詞 + ')\\s+(?P<u>' + _物 + ')\\s+(?:(?:equally|evenly|fairly)\\s+)?(?:among|between)\\s+(?P<m>' + _數詞 + ')\\s+(?P<x>' + _物 + ')\\s*[.!]?$')

def _均分(t, q, 主體, 前文行):
    m = _RS.match(t)
    if not m or m.group('v') in _非動:
        return None
    S = m.group('S').lower()
    U, X = (_單(m.group('u')), _單(m.group('x')))
    if any((p == S and u == U for p, u in _有帳的人(前文行))) or U == X:
        return None
    return [f"have({S}, {U}, {m.group('n')}, start)", f"have({S}, {X}, {m.group('m')}, -)"]
_RP = re.compile('^(?:(?:' + _名 + '|He|She|They|I|We)\\s+)?' + _副 + '(?P<v>[a-z]{3,}(?: up| out)?)\\s+each\\s+(?:of the\\s+)?(?P<x>' + _物 + ')\\s+into\\s+(?P<n>' + _數詞 + ')\\s+(?:equal\\s+)?(?P<y>' + _物 + ')\\s*[.!]?$')

def _切片(t, q, 主體, 前文行):
    m = _RP.match(t)
    if not m or m.group('v').split()[0] in _非動:
        return None
    X, Y = (_單(m.group('x')), _單(m.group('y')))
    if X == Y:
        return None
    return [f"rate(-, {Y}, {m.group('n')}, {X})"]
_RU = re.compile('^(?P<S>' + _名 + ')\\s+had\\s+some\\s+(?P<x>' + _物 + ')\\s*[.!]?$')
_RF = re.compile('^(?:Now|Then|Finally|At the end),?\\s+(?P<S>' + _名 + ')\\s+(?:has|have|had)\\s+(?P<n>' + _數詞 + ')\\s+(?P<x>' + _物 + ')\\s*[.!]?$')

def _未知起點(t, q, 主體, 前文行):
    m = _RU.match(t)
    if not m:
        return None
    S, X = (m.group('S').lower(), _單(m.group('x')))
    if any((p == 'have' and a[:2] == [S, X] and (a[2] == '?') for p, a in _事實(前文行))):
        return None
    return [f'have({S}, {X}, ?, start)']

def _最終量(t, q, 主體, 前文行):
    m = _RF.match(t)
    if not m:
        return None
    S, X = (m.group('S').lower(), _單(m.group('x')))
    if not any((p == 'have' and a[:2] == [S, X] and (a[2] == '?') and (a[3:4] == ['start']) for p, a in _事實(前文行))):
        return None
    return [f"have({S}, {X}, {m.group('n')}, now)"]
_詞表 = {}

def 詞(概念, 只=None):
    if not _詞表:
        try:
            import json
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念詞表.json')
            _詞表.update(json.load(open(p, encoding='utf-8'))['概念'])
        except Exception:
            _詞表['_壞'] = True
    d = _詞表.get(概念)
    if not d:
        return '(?!)'
    ws = [x['詞'] for x in d['詞'] if not 只 or x['詞'] in 只]
    return '(?:' + '|'.join(ws) + ')' if ws else '(?!)'
_更多 = lambda: 詞('未知', 只=('some more',))

def _給未知(t, q, 主體, 前文行):
    m = re.match('^(?P<S>' + _名 + ')\\s+' + _副 + '(?P<v>[a-z]{3,})\\s+(?P<r>him|her|' + _名 + ')\\s+' + _更多() + '(?:\\s+(?P<u>' + _物 + '))?\\s*[.!]?$', t)
    if not m or m.group('v') in _非動:
        return None
    S = m.group('S').lower()
    R = _指(m.group('r'), S, 前文行)
    if not R or R == S:
        return None
    U = _單(m.group('u')) if m.group('u') else _借單位(R, 前文行)
    if not U:
        return None
    return [f'transfer({S}, {R}, {U}, ?, -)']

def _得未知(t, q, 主體, 前文行):
    m = re.match('^(?P<S>He|She|' + _名 + ')\\s+' + _副 + '(?P<v>[a-z]{3,})\\s+' + _更多() + '(?:\\s+(?P<u>' + _物 + '))?\\s*[.!]?$', t)
    if not m or m.group('v') in _非動:
        return None
    s = m.group('S')
    if s in ('He', 'She'):
        人 = {p for p, _ in _有帳的人(前文行)}
        if len(人) != 1:
            return None
        P = next(iter(人))
    else:
        P = s.lower()
    U = _單(m.group('u')) if m.group('u') else _借單位(P, 前文行)
    if not U:
        return None
    return [f'change({P}, {U}, ?, -)']
_未知流 = ('transfer', 'change')

def _有未知流(前文行):
    for p, a in _事實(前文行):
        if p in _未知流 and '?' in a:
            return (p, a)
    return None
_RN = re.compile('^(?:(?:Now|Then|Finally|At the end),?\\s+)?(?P<S>[Hh]e|[Ss]he|' + _名 + ')\\s+(?:has|have|had|owns)\\s+(?P<n>\\$?' + _數詞 + ')(?:\\s+(?P<x>(?!now\\b)' + _物 + '))?(?:\\s+(?:on|in|at) (?:his|her|the|their) [a-z]+)?(?:\\s+now)?\\s*[.!]?$')

def _有起點的人(前文行):
    return {a[0] for p, a in _事實(前文行) if p == 'have' and len(a) >= 4 and (a[3] == 'start') and (a[2] != '?')}

def _有事件(前文行, S):
    return any((p in ('change', 'transfer') and S in a[:2] for p, a in _事實(前文行)))

def _現有量(t, q, 主體, 前文行):
    m = _RN.match(t)
    if not m:
        return None
    s = m.group('S')
    if s.lower() in ('he', 'she'):
        人 = _有起點的人(前文行) or {p for p, _ in _有帳的人(前文行)}
        S = next(iter(人)) if len(人) == 1 else None
    else:
        S = s.lower()
    if not S:
        return None
    if not (_有未知流(前文行) or (_有事件(前文行, S) and S not in _有起點的人(前文行))):
        return None
    n = m.group('n')
    x = re.sub('\\s+now$', '', m.group('x') or '', flags=re.I)
    if n.startswith('$'):
        n, U = (n[1:], 'usd')
    else:
        U = _單(x) if x else _借單位(S, 前文行)
    if not U:
        return None
    return [f'have({S}, {U}, {n}, now)']

def _偷未知(t, q, 主體, 前文行):
    m = re.match('^(?P<S>' + _名 + ')\\s+' + _副 + '(?P<v>[a-z]{3,})\\s+some of (?:his|her)\\s+(?P<u>' + _物 + ')(?:\\s+(?:on|in|at) (?:his|her|the) [a-z]+)?\\s*[.!]?$', t)
    if not m or m.group('v') in _非動:
        return None
    S = m.group('S').lower()
    人 = _有起點的人(前文行) - {S}
    if len(人) != 1:
        return None
    R = next(iter(人))
    U = _單(m.group('u'))
    if not any((p == R and u == U for p, u in _有帳的人(前文行))):
        return None
    return [f'transfer({R}, {S}, {U}, ?, -)']

def _多N(t, q, 主體, 前文行):
    m = re.match('^(?P<S>' + _名 + ')\\s+' + _副 + '(?P<v>[a-z]{3,})\\s+(?P<n>' + _數詞 + ')\\s+more(?:\\s+(?:during|in|on|at|over|for)\\s+[a-z ]+)?\\s*[.!]?$', t)
    if not m or not re.fullmatch(詞('增加動詞'), m.group('v'), re.I):
        return None
    S = m.group('S').lower()
    U = _借單位(S, 前文行)
    if not U:
        return None
    return [f"change({S}, {U}, {m.group('n')}, -)"]

def _倒總(t, q, 主體, 前文行):
    m = re.match('^If\\s+' + 詞('總共', 只=('total',)) + '\\s+(?P<n>' + _數詞 + ')\\s+(?P<x>' + _物 + ')\\s+(?P<S>' + _名 + ')\\s+(?P<v>[a-z]{3,})\\s*[.!]?$', t)
    if not m or m.group('v') in _非動:
        return None
    x = m.group('x')
    return [f"have({m.group('S').lower()}, {_單(x)}, {m.group('n')}, now)"]

def _容器量(t, q, 主體, 前文行):
    m = re.match('^(?P<S>' + _名 + ')\\s+' + _副 + '(?P<v>[a-z]{3,})\\s+(?P<n>' + _數詞 + ')\\s+(?P<c>' + 詞('容器') + ')\\s+of\\s+(?P<x>' + _物 + ')\\s*[.!]?$', t)
    if not m or m.group('v') in _非動:
        return None
    return [f"have({m.group('S').lower()}, {_單(m.group('c'))}, {m.group('n')}, -)"]
最近型 = None

def 讀(t, q, 主體=None, 前文行=None):
    global 最近型
    最近型 = None
    t = str(t).strip()
    if not t or t.endswith('?'):
        return None
    for 型, 開型, f in (('給取', '給取', lambda: _給(t, q, 主體, 前文行)), ('給取', '給取', lambda: _取(t, q, 主體, 前文行)), ('均分', '均分', lambda: _均分(t, q, 主體, 前文行)), ('切片', '切片', lambda: _切片(t, q, 主體, 前文行)), ('未知起點', '未知起點', lambda: _未知起點(t, q, 主體, 前文行)), ('最終量', '未知起點', lambda: _最終量(t, q, 主體, 前文行)), ('未知量', '未知量', lambda: _給未知(t, q, 主體, 前文行)), ('未知量', '未知量', lambda: _得未知(t, q, 主體, 前文行)), ('現有量', '未知量', lambda: _現有量(t, q, 主體, 前文行)), ('未知量', '未知量', lambda: _偷未知(t, q, 主體, 前文行)), ('多N', '增加量', lambda: _多N(t, q, 主體, 前文行)), ('倒裝總數', '倒裝總數', lambda: _倒總(t, q, 主體, 前文行)), ('倒裝總數', '倒裝總數', lambda: _容器量(t, q, 主體, 前文行))):
        if not 開(開型):
            continue
        try:
            r = f()
        except Exception:
            r = None
        if r:
            最近型 = 型
            return r
    return None

def 所求(qs, lines, ask_old=None, 型們=()):
    if not 型們 or not 開('所求'):
        return None
    qs = str(qs).strip()
    ql = qs.lower()
    if not re.match('(?:now,?\\s+)?how (?:many|much)\\b', ql):
        return None
    facts = _事實(lines)
    if '未知量' in 型們:
        流 = _有未知流(lines)
        if 流 and re.match('(?:now,?\\s+)?how (?:many|much)\\b', ql):
            U = 流[1][2] if 流[0] == 'transfer' else 流[1][1]
            mw = re.match('(?:now,?\\s+)?how (?:many|much) ([a-z]+)', ql)
            if mw and mw.group(1) not in ('did', 'does', 'do', 'more', 'are', 'is', 'was', 'were', 'has', 'have', 'had', 'will') and (_單(mw.group(1)) != U):
                return None
            for 位, R in ((1, 流[1][1]), (0, 流[1][0])) if 流[0] == 'transfer' else ((1, 流[1][0]),):
                有 = [(p, a) for p, a in facts if p == 'have' and a[:2] == [R, U]]
                動 = [(p, a) for p, a in facts if p in ('transfer', 'change') and (R in a[:2] and U in a[:3])]
                起 = [a for p, a in 有 if a[3:4] == ['start'] and a[2] != '?']
                現 = [a for p, a in 有 if a[3:4] == ['now'] and a[2] != '?']
                if len(起) == 1 and len(現) == 1 and (len(動) == 1):
                    if 位 == 1:
                        want = f'sub(have({R}, {U}, ?, now), have({R}, {U}, ?, start))'
                    else:
                        want = f'sub(have({R}, {U}, ?, start), have({R}, {U}, ?, now))'
                    return want if _norm(ask_old) != _norm(want) else None
            return None
    if '倒裝總數' in 型們:
        m = re.search('how many (?P<x>[a-z][a-z-]*(?: [a-z][a-z-]*)?) (?:are |is )?(?:in|per|for) each (?P<c>[a-z]+)', ql)
        if m:
            c = _單(m.group('c'))
            for p, a in facts:
                if p == 'have' and len(a) >= 4 and (a[1] == c) and (a[2] != '?'):
                    S = a[0]
                    for p2, a2 in facts:
                        if p2 == 'have' and a2[0] == S and (a2[3:4] == ['now']) and (a2[1] != c) and (_單(m.group('x')).split()[-1] in a2[1]):
                            want = f'div(have({S}, {a2[1]}, ?, now), have({S}, {c}, ?, -))'
                            return want if _norm(ask_old) != _norm(want) else None
    if '均分' in 型們 and (not ask_old):
        for i, (p, a) in enumerate(facts):
            if p == 'have' and len(a) >= 4 and (a[3] == 'start') and (i + 1 < len(facts)):
                p2, a2 = facts[i + 1]
                if p2 == 'have' and a2[0] == a[0] and (len(a2) >= 4) and (a2[3] == '-') and (a2[1] != a[1]) and re.search('\\beach\\s+' + re.escape(a2[1]) + 's?\\b', ql):
                    return f'div(have({a[0]}, {a[1]}, ?, start), have({a[0]}, {a2[1]}, ?, -))'
    if '切片' in 型們:
        for p, a in facts:
            if p == 'rate' and len(a) == 4 and (a[0] == '-'):
                Y, X = (a[1], a[3])
                if re.search('how many (?:' + re.escape(X) + 's? )?' + re.escape(Y) + 's?\\b', ql):
                    人 = {pp for pp, u in _有帳的人(lines) if u == X}
                    if len(人) == 1:
                        want = f'have({next(iter(人))}, {Y}, ?, now)'
                        return want if _norm(ask_old) != _norm(want) else None
    if {'給取', '未知起點', '最終量'} & set(型們) and re.search('\\b(?:have|has|had)\\b', ql):
        人們 = {p for p, _ in _有帳的人(lines) if re.search('\\b' + re.escape(p) + '\\b', ql)}
        if len(人們) != 1:
            return None
        S = next(iter(人們))

        def _見(u):
            return re.search('\\b' + re.escape(u) + '(?:s|es)?\\b', ql) or (u.endswith('y') and re.search('\\b' + re.escape(u[:-1]) + 'ies\\b', ql))
        物們 = {u for p, u in _有帳的人(lines) if p == S and u not in _非人 and _見(u)}
        if len(物們) != 1:
            return None
        U = next(iter(物們))
        未知 = any((p == 'have' and a[:3] == [S, U, '?'] and (a[3:4] == ['start']) for p, a in facts))
        want = f'have({S}, {U}, ?, ' + ('start' if 未知 else 'now') + ')'
        if 未知 and (not re.search('\\b(?:had|have|has)\\b', ql)):
            return None
        if _norm(ask_old) != _norm(want):
            return want
    return None

def _norm(x):
    return re.sub('\\s+', '', str(x or '').lower())
