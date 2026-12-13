# -*- coding: utf-8 -*-
import os, re, sys, math
import 句子成分 as _句成
from fractions import Fraction
import 英文樣板_A1四十七 as A
_我 = 'A1線第五十七任'
_N = '\\d+(?:\\.\\d+)?(?:/\\d+)?'

def _ok(v, 過程):
    return A._ok(v, 過程)

def _拒(因):
    return A._拒(因)

def _F(x):
    x = str(x).strip().rstrip('%')
    return Fraction(x)

def _分(x):
    x = str(x).strip()
    return Fraction(x[:-1]) / 100 if x.endswith('%') else Fraction(x)

def _t(q):
    t = q.replace('’', "'").replace('‘', "'")
    t = re.sub('(?i)\\b(\\d+)(?:st|nd|rd|th)-grade\\b', 'grade-\\1', t)
    t = re.sub('(?i)\\b(?:first|second|third|fourth|fifth|sixth|seventh|eighth)-grade\\b', 'grade', t)
    t = re.sub('(?<![\\d.])\\.(\\d+)\\b', '0.\\1', t)
    t = A.正48(t)
    t = re.sub('(?i)\\b(\\d+(?:\\.\\d+)?)/(gallon|hour|pound|day|week|minute|kg|kilogram|ounce|mile)\\b', '\\1 per \\2', t)
    return t
_數RX = '(?<![\\w./])\\d+(?:\\.\\d+)?(?:/\\d+)?%?(?![\\w/])'

def _數位(s):
    return list(re.finditer(_數RX, s))

def _句(t):
    return [x.strip() for x in _句成.切句(t, '舊前瞻大寫數') if x.strip()]

def _拆(t):
    s = _句(t)
    if not s or (len(s) < 2 and (not re.match('(?i)if\\b', s[0]))):
        return None
    q = s[-1]
    if not (q.endswith('?') or re.match('(?i)(?:how|what|find|calculate|determine|compute)\\b', q)):
        return None
    陳 = s[:-1]
    m = re.match('(?i)(?:if|given that|assuming|considering) (.+?), (?:then )?((?:how|what|find|calculate|determine)\\b.+)', q)
    if m:
        陳 = 陳 + [m.group(1)]
        q = m.group(2)
    m = re.match('(?i)((?:how|what)\\b.+?) if (.+?)\\?$', q)
    if m:
        陳 = 陳 + [m.group(2)]
        q = m.group(1) + '?'
    return (' '.join(陳), q)

def _整正(v):
    return v > 0 and v.denominator == 1

def _錢(v):
    return v >= 0 and (v * 100).denominator == 1

def _幹(w):
    return A._幹(w)
_群57 = '(?:people|persons|students|employees|workers|children|kids|members|players|animals|pets|individuals|staff|guests|attendees|participants|campers|pupils|fish|birds|cars|vehicles|books|fruits|items|toys|marbles|coins|balls|flowers|trees|in total|total|altogether|combined|in all)'
_容48 = '(?:bag|box|jar|basket|bowl|bin|bucket|crate|tank|pot|drawer|shelf|case|pouch|purse|chest|vase|tray|carton|sack|pile|pocket|room|cabinet|closet|container|barrel|garden|pond|cage|aquarium|classroom|library|store|shop|farm|park|field|yard|zoo|truck|bus|boat)'

def _容於(s):
    m = re.match(f'(?i)\\s*(?:the|a|an|this|that|one|another)\\s+(?:[a-z]+\\s+)?({_容48})e?s?\\s+(?:has|have|had|contains?|contained|holds?|held)\\b', s) or re.search(f'(?i)\\b(?:in|inside|into|on|at)\\s+(?:the|a|an|this|that|one|another|her|his|their|its)\\s+(?:[a-z]+\\s+)?({_容48})e?s?\\b', s)
    return m.group(1).lower() if m else None

def _和差同袋(全, 問):
    ms = list(re.finditer('\\b(\\d+) (fewer|more|less) ([a-z]+) ([a-z]+) than (?:the )?([a-z]+) ([a-z]+)\\b', 全))
    if len(ms) != 1:
        return None
    m = ms[0]
    a, 頭, b, 頭2 = (m.group(3).lower(), _幹(m.group(4)), m.group(5).lower(), _幹(m.group(6)))
    if 頭 != 頭2 or a == b or a in ('the', 'a', 'an') or (b in ('the', 'a', 'an')):
        return None
    if re.search('(?i)\\b(?:times|twice|half|double|triple)\\b|%|\\d/\\d', 全) or _數位(問):
        return None
    ns = _數位(全)
    if len(ns) != 2:
        return None
    T = [x for x in ns if x.start() != m.start(1)]
    if len(T) != 1:
        return None
    T = T[0]
    兩 = f'(?:{a}|{b})'
    前 = 全[max(0, T.start() - 60):T.start()]
    後 = 全[T.end():]
    和句 = re.search(f'(?i)\\b(?:sum|total)(?: number)? of (?:the |all the )?{兩}(?: {頭}s?)? (?:and|plus) {兩}(?: {頭}s?)? (?:is|was|are|were|equals?|comes to) $', 前)
    整 = re.match(f'\\s+{頭}s?\\b', 後) and re.search(f'(?i)\\bonly {兩}(?: {頭}s?)? (?:or|and) {兩} {頭}s?\\b', 全)
    if not (和句 or 整):
        return None
    if 和句 and len(set(re.findall(兩, 和句.group(0)))) != 2:
        return None
    if 整 and len(set(re.findall(兩, 整.group(0)))) != 2:
        return None
    mq = re.search(f'(?i)\\bhow many ({a}|{b}) {頭}s?\\b', 問)
    if not mq:
        return None
    句們 = [s for s in re.split('(?<=[.!?])\\s+', 全) if s]
    比容 = _容於(next((s for s in 句們 if m.group(0) in s), ''))
    總容 = _容於(next((s for s in 句們 if T.group(0) in s and m.group(0) not in s), ''))
    問容 = _容於(問)
    容們 = {c for c in (比容, 總容, 問容) if c}
    if len(容們) > 1:
        return _拒('和差：比較、總數、問句不在同一個容器')
    D, Tv = (_F(m.group(1)), _F(T.group(0)))
    少 = m.group(2) in ('fewer', 'less')
    v = ((Tv - D) / 2 if 少 else (Tv + D) / 2) if mq.group(1).lower() == a else (Tv + D) / 2 if 少 else (Tv - D) / 2
    if not _整正(v):
        return _拒('和差：答不是正整數（可數不可切）')
    c = mq.group(1).lower()
    return _ok(v, [f"短句：比較（{a} {頭}, {b} {頭}, 數量, 差 {D}）｜加總 {a}＋{b}＝{Tv}（同一容器{('：' + next(iter(容們)) if 容們 else '')}）", f"{a}＝{b}{('−' if 少 else '＋')}{D}；所求 {c} {頭}＝{v}"])

def 和差(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    ms = list(re.finditer('\\b(\\d+) (fewer|more|less) ([a-z]+) than ([a-z]+)\\b', 全))
    if len(ms) != 1:
        if os.environ.get('比較作用域', '1') not in ('0', 'false', 'False'):
            return _和差同袋(全, 問)
        return None
    m = ms[0]
    a, b = (_幹(m.group(3)), _幹(m.group(4)))
    if a == b or a in ('time', 'year', 'dollar', 'point') or b in ('the', 'a', 'an', 'his', 'her', 'their'):
        return None
    if re.search('(?i)\\b(?:times|twice|half|double|triple)\\b|%|\\d/\\d', 全) or _數位(問):
        return _拒('和差：有倍數／分數詞')
    ns = _數位(全)
    if len(ns) != 2:
        return _拒('和差：數不是恰 2 個')
    T = [x for x in ns if x.start() != m.start(1)]
    if len(T) != 1:
        return None
    T = T[0]
    後 = 全[T.end():T.end() + 20]
    前 = 全[max(0, T.start() - 12):T.start()]
    if not (re.match(f'\\s{_群57}\\b', 後) or re.search('(?i)total (?:of |is |was )?$', 前)):
        return _拒('和差：另一個數不是總數')
    群 = re.match('\\s([a-z]+)', 後)
    if 群 and _幹(群.group(1)) in (a, b):
        return _拒('和差：總數的名詞是其中一方')
    mq = re.search('(?i)\\bhow many ([a-z]+)\\b', 問)
    if not mq:
        return None
    c = _幹(mq.group(1))
    D, Tv = (_F(m.group(1)), _F(T.group(0)))
    少 = m.group(2) in ('fewer', 'less')
    if c == a:
        v = (Tv - D) / 2 if 少 else (Tv + D) / 2
    elif c == b:
        v = (Tv + D) / 2 if 少 else (Tv - D) / 2
    else:
        return _拒('和差：問的不是兩方之一')
    if not _整正(v):
        return _拒('和差：答不是正整數')
    return _ok(v, [f"短句：{a}＝{b}{('−' if 少 else '＋')}{D}｜{a}＋{b}＝{Tv}", f'所求 {c}＝{v}'])
_E57 = "(?:(?:[A-Z][a-z]+'s|his|her|their|the|a|an) )?[A-Za-z]+"
_比詞57 = {'older': 1, 'younger': -1, 'taller': 1, 'shorter': -1, 'longer': 1, 'heavier': 1, 'lighter': -1, 'bigger': 1, 'smaller': -1, 'higher': 1, 'lower': -1, 'wider': 1, 'narrower': -1}

def _鍵57(e):
    w = e.split()[-1].lower()
    return _幹(w)

def 線性關係網57(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    全 = re.sub('(?i)\\bthe (?:sum|total) of (?:the |their )?ages of ([^.?]+?) is (\\d+)(?: years)?', lambda m: f'AGESUM[{m.group(1)}] {m.group(2)}', 全)
    全 = re.sub('(?i)\\bthe (?:sum|total) of their ages is (\\d+)(?: years)?|their (?:combined|total) ages? (?:is|are) (\\d+)(?: years)?', lambda m: f'AGESUM[*] {m.group(1) or m.group(2)}', 全)
    rel = []
    已知 = {}
    總 = None
    用 = set()
    for m in re.finditer(f'({_E57}) is (twice|thrice|{_N} times|{_N}) (?:the age of|as old as|as (?:tall|long|heavy|big|high|wide) as) ({_E57})\\b', 全):
        k = {'twice': Fraction(2), 'thrice': Fraction(3)}.get(m.group(2)) or _F(m.group(2).replace(' times', ''))
        rel.append((_鍵57(m.group(1)), k, _鍵57(m.group(3)), Fraction(0)))
        用.add(m.start(2))
    for m in re.finditer(f"({_E57}) is ({_N}) (?:years?|[a-z]+) ({'|'.join(_比詞57)}) than ({_E57})\\b", 全):
        rel.append((_鍵57(m.group(1)), Fraction(1), _鍵57(m.group(4)), _比詞57[m.group(3)] * _F(m.group(2))))
        用.add(m.start(2))
    前主 = None
    for m in re.finditer(f"(?:({_E57}) is|, and(?: is)?) ({'|'.join(_比詞57)}) than ({_E57}) by ({_N})\\b", 全):
        X = _鍵57(m.group(1)) if m.group(1) else 前主
        if X is None:
            return None
        前主 = X
        rel.append((X, Fraction(1), _鍵57(m.group(3)), _比詞57[m.group(2)] * _F(m.group(4))))
        用.add(m.start(4))
    if not rel:
        return None
    for m in re.finditer(f"({_E57}) (?:is|will be|was) ({_N}) (?:years old|years(?! (?:{'|'.join(_比詞57)}))|(?:centimeters|meters|inches|feet|cm|m) (?:long|tall))\\b", 全):
        已知[_鍵57(m.group(1))] = _F(m.group(2))
        用.add(m.start(2))
    for m in re.finditer('AGESUM\\[([^\\]]*)\\] (\\d+)', 全):
        名們 = None if m.group(1) == '*' else [_鍵57(x) for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m.group(1)) if x.strip()]
        總 = (名們, _F(m.group(2)))
        用.add(m.start(2))
    for x in _數位(全):
        if x.start() not in 用:
            return _拒('線性關係網57：有數字沒被關係句用掉')
    if _數位(問):
        return None
    實 = set()
    for X, k, Y, d in rel:
        實 |= {X, Y}
    起 = next(iter(已知)) if 已知 else rel[0][2]
    if 起 not in 實:
        return _拒('線性關係網57：已知值的人不在關係裡')
    式 = {起: (Fraction(1), Fraction(0))}
    變 = True
    while 變:
        變 = False
        for X, k, Y, d in rel:
            if Y in 式 and X not in 式:
                a, b = 式[Y]
                式[X] = (k * a, k * b + d)
                變 = True
            elif X in 式 and Y not in 式:
                a, b = 式[X]
                式[Y] = (a / k, (b - d) / k)
                變 = True
            elif X in 式 and Y in 式:
                a, b = 式[Y]
                a2, b2 = 式[X]
                if (k * a, k * b + d) != (a2, b2):
                    return _拒('線性關係網57：關係有環')
    if set(式) != 實:
        return _拒('線性關係網57：實體不連通')
    if 已知 and 總:
        return _拒('線性關係網57：已知值和總和同時給')
    if 已知:
        if len(已知) != 1:
            return _拒('線性關係網57：已知值不只一個')
        n, v0 = next(iter(已知.items()))
        a, b = 式[n]
        x = (v0 - b) / a
    elif 總:
        名們 = 總[0] or sorted(實)
        if any((n not in 式 for n in 名們)) or len(set(名們)) != len(名們):
            return _拒('線性關係網57：總和裡的人對不上')
        A_ = sum((式[n][0] for n in 名們))
        B_ = sum((式[n][1] for n in 名們))
        if A_ == 0:
            return None
        x = (總[1] - B_) / A_
    else:
        return _拒('線性關係網57：沒有已知值也沒有總和')
    值 = {n: a * x + b for n, (a, b) in 式.items()}
    mq = re.search(f"(?i)how (?:many years )?old (?:is|was|will) ({_E57})\\b|how many years old is ({_E57})\\b|what is ({_E57})'s age", 問)
    mt = re.search('(?i)\\b(?:what is|find|calculate) the (?:total|combined) (?:length|height|age|weight)s? of (.+?)(?: altogether| in total| combined)?\\?$', 問)
    if mq:
        n = _鍵57(mq.group(1) or mq.group(2) or mq.group(3))
        if n not in 值:
            return _拒('線性關係網57：問的人不在關係裡')
        v = 值[n]
        if not _整正(v):
            return _拒('線性關係網57：年齡不是正整數')
        return _ok(v, [f'關係：{rel}', f'已知 {已知 or 總}', f'所求 {n}＝{v}'])
    if mt:
        名們 = [_鍵57(x) for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', mt.group(1)) if x.strip()]
        if set(名們) != set(值) or len(名們) != len(值):
            return _拒('線性關係網57：總和問句的實體對不上')
        v = sum(值.values())
        if v <= 0 or any((x <= 0 for x in 值.values())):
            return _拒('線性關係網57：有非正值')
        return _ok(v, [f'關係：{rel}', f'已知 {已知}', f'各值 {值}', f'所求 總和＝{v}'])
    return None

def 連續剩餘(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if re.search('(?i)\\b(?:more than|times|twice|increase\\w*|grew|added|bought)\\b', 全) or _數位(問):
        return None
    toks = [x for x in _數位(全) if not re.match('\\s(?:of )?the (?:year|day|month|week|season|semester|term)\\b', 全[x.end():x.end() + 20])]
    分 = [x for x in toks if '/' in x.group(0) or x.group(0).endswith('%')]
    整 = [x for x in toks if x not in 分]
    if len(分) < 2 or not 整 or 整[0].start() > 分[0].start():
        return None
    for x in 整[1:]:
        if not re.match('\\s(?:months?|days?|weeks?|years?|hours?|minutes?)\\b', 全[x.end():x.end() + 9]):
            return _拒('連續剩餘：多了不是時段的數')
    N = _F(整[0].group(0))
    mx = re.match('\\s((?:[a-z]+ ){0,2}?[a-z]+)(?=\\s(?:on|in|at|to|that|which|who|from|for|with|of)\\b|[.,])', 全[整[0].end():])
    X = _幹(mx.group(1).split()[-1]) if mx else None
    for i, x in enumerate(分):
        後 = 全[x.end():x.end() + 60].strip()
        指剩 = bool(re.match('(?:of )?' + __import__('英文讀解_分數基準').片語(('現',)), 後))
        if i == 0 and 指剩:
            return None
        if i > 0 and (not 指剩):
            return _拒('連續剩餘：後面的分數不是指剩下的')
        if i > 0 and X:
            mn = re.match('(?:of )?(?:the |those |these )?(?:remaining|rest|remainder|leftover|left) ([a-z]+)\\b', 後) or re.match('(?:of )?(?:the |those )?([a-z]+) (?:that|which|who)\\b', 後)
            if mn:
                w = mn.group(1)
                if _幹(w) != X and (not re.fullmatch('(?:ones|of|money|amount|[a-z]+ed|decide[sd]?|were|are|was|is|also|will|did|went|flew|ran|got)', w)):
                    return _拒('連續剩餘：剩下的物不是起點的物')
    mh = re.search('(?i)\\bhow many ([a-z]+)', 問)
    if mh and X and (_幹(mh.group(1)) != X) and (_幹(mh.group(1)) not in {_幹(w) for w in re.findall('[a-z]+', _句(全)[0].lower())}):
        return _拒('連續剩餘：問的物不是起點的物')
    v = N
    for x in 分:
        v = v * (1 - _分(x.group(0)))
    if v < 0:
        return None
    剩問 = re.search('(?i)\\b(?:still|left|remain\\w*|intact|not|unsold|untouched|survive\\w*)\\b', 問)
    if not 剩問:
        mq = re.search('(?i)\\bdoes ([A-Z][a-z]+) (?:get|receive|have)\\b', 問)
        if not mq:
            return _拒('連續剩餘：問句不是問剩下')
        誰 = mq.group(1)
        句們 = _句(全)
        有 = [s for s in 句們 if re.search(f'\\b{誰}\\b', s)]
        if len(有) != 1 or not re.search('(?i)\\b(?:whatever|what) is left\\b|\\bthe (?:rest|remainder)\\b', 有[0]) or (any((x.start() >= 全.find(有[0]) and x.end() <= 全.find(有[0]) + len(有[0]) for x in 分)) and re.search(f'\\b{誰}\\b[^.,]*?{_數RX}', 有[0])):
            return _拒('連續剩餘：問的人不是拿剩下的')
    if not _錢(v):
        return None
    if re.search('(?i)\\bhow many\\b', 問) and v.denominator != 1:
        return _拒('連續剩餘：可數不是整數')
    return _ok(v, [f'起點 {N}', '依序 ×(1−' + ')×(1−'.join((x.group(0) for x in 分)) + ')', f'剩 {v}'])

def 分項補集(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    句們 = _句(全)
    if not 句們:
        return None
    首 = _數位(句們[0])
    if not 首 or '/' in 首[0].group(0) or 首[0].group(0).endswith('%'):
        return None
    T = _F(首[0].group(0))
    其餘 = ' '.join(句們[1:]) if len(句們) > 1 else ''
    片 = [x.strip() for x in re.split(',\\s*(?:and\\s+)?|;\\s*|\\.\\s+|\\s+and\\s+(?=the rest|the remainder|the others)', 其餘) if x.strip()]
    分片, 餘片 = ([], [])
    X = None
    for s in 片:
        m = re.match(f'({_N}%?) of (?:the |all )?(?:the )?([a-z]+)\\b', s)
        if m and ('/' in m.group(1) or m.group(1).endswith('%')):
            if X is None:
                X = _幹(m.group(2))
            elif _幹(m.group(2)) != X:
                return _拒('分項補集：分數不是同一個整體')
            if re.search('(?i)\\b(?:remaining|rest|remainder)\\b', s):
                return None
            分片.append((_分(m.group(1)), s))
        elif re.search('(?i)\\bthe (?:rest|remainder|others)\\b', s):
            if _數位(s):
                return None
            餘片.append(s)
        elif _數位(s):
            return _拒('分項補集：有數字不在分數分句裡')
    if len(分片) < 2 or len(餘片) != 1:
        return None
    if X is None or not re.search(f'\\b{X}', 句們[0].lower()):
        return _拒('分項補集：分數的整體不是第一句的 T')
    Σ = sum((f for f, _ in 分片))
    if Σ >= 1:
        return _拒('分項補集：分數和 ≥ 1')
    否 = "(?i)\\b(?:not|n't|no|nothing|never|neither)\\b|n't\\b"
    if bool(re.search(否, 餘片[0])) != bool(re.search(否, 問)):
        return _拒('分項補集：問句和其餘分句的否定不一致')
    if not re.search('(?i)\\b(?:how many|number of)\\b', 問):
        return None
    v = T * (1 - Σ)
    if not _整正(v):
        return _拒('分項補集：答不是正整數')
    return _ok(v, [f'整體 {T} {X}', '分項 ' + '＋'.join((str(f) for f, _ in 分片)) + f'＝{Σ}', f'其餘 {T}×(1−{Σ})＝{v}'])

def 佣金分配(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mc = list(re.finditer(f'({_N})% commission\\b', 全))
    ms = list(re.finditer(f'\\bsold ({_N}) worth\\b', 全))
    if len(mc) != 1 or len(ms) != 1:
        return None
    ma = list(re.finditer(f'({_N})% of (?:all |the )?(?:her|his|their) (?:total )?(?:monthly |weekly |annual |yearly )?(?:earnings?|income|pay|salary)\\b', 全))
    if len(ma) != 1:
        return _拒('佣金分配：分配比例不是恰一個')
    mr = list(re.finditer(f'({_N}) per hour\\b', 全))
    mh = list(re.finditer(f'\\bworked (?:for )?({_N}) hours\\b', 全))
    if len(mr) != len(mh) or len(mr) > 1:
        return _拒('佣金分配：時薪／工時不成對')
    用 = {mc[0].start(1), ms[0].start(1), ma[0].start(1)} | {x.start(1) for x in mr + mh}
    if any((x.start() not in 用 for x in _數位(全))) or _數位(問):
        return _拒('佣金分配：有別的數')
    E = _F(mc[0].group(1)) / 100 * _F(ms[0].group(1)) + (_F(mr[0].group(1)) * _F(mh[0].group(1)) if mr else 0)
    Q = _F(ma[0].group(1)) / 100
    分配句 = 全[ma[0].start():]
    分配句 = 分配句[:分配句.find('.') if '.' in 分配句 else len(分配句)]
    前句 = 全[:ma[0].start()]
    前句 = 前句[前句.rfind('.') + 1:]
    mr2 = re.search('(?i)\\band the rest (.+)$', 分配句)
    if not mr2:
        return _拒('佣金分配：沒有 the rest')
    餘 = mr2.group(1)
    份句 = 前句 + 分配句[:mr2.start()]
    if re.search('(?i)\\bsav(?:e|ed|es|ing)\\b', 問):
        if re.search('(?i)\\bsav', 餘) and (not re.search('(?i)\\bsav', 份句)):
            v = E * (1 - Q)
        else:
            return _拒('佣金分配：存的那份讀不出')
    else:
        mq = re.search('(?i)\\b(?:allocate|put|spend|set aside)\\w* (?:to|towards?|on|for) ([a-z]+)\\b', 問)
        if not mq:
            return None
        w = mq.group(1).lower()
        if re.search(f'(?i)\\b{w}', 餘) and (not re.search(f'(?i)\\b{w}', 份句)):
            v = E * (1 - Q)
        elif re.search(f'(?i)\\b{w}', 份句) and (not re.search(f'(?i)\\b{w}', 餘)):
            v = E * Q
        else:
            return _拒('佣金分配：問的那份讀不出')
    if not _錢(v):
        return None
    return _ok(v, [f'收入 {E}', f'分配 {Q}／其餘', f'所求 {v}'])
_包57 = '(?:box|boxes|bag|bags|pack|packs|package|packages|carton|cartons|case|cases|can|cans|bottle|bottles|jar|jars|crate|crates|roll|rolls)'

def 取整買包(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)\\bhow much\\b.*\\b(?:cost|spend|pay)\\b', 問):
        return None
    問數 = _數位(問)
    mM = list(re.finditer(f'\\b({_N}) ([a-z]+) (?:per|to an?|in an?|in each|each) ({_包57})\\b', 全)) or list(re.finditer(f'\\b(?:an?|each|every|one) ({_包57})(?: of [a-z ]+?)? (?:only )?(?:has|had|contains|contained|holds|held|comes with|came with) ({_N})\\b', 全))
    if len(mM) != 1:
        return None
    if mM[0].lastindex == 3:
        M, M位, 包 = (_F(mM[0].group(1)), mM[0].start(1), _幹(mM[0].group(3)))
    else:
        M, M位, 包 = (_F(mM[0].group(2)), mM[0].start(2), _幹(mM[0].group(1)))
    mC = list(re.finditer(f'(?i)\\b(?:each|every|a|one|per) {包}e?s? (?:costs?|is|sells for|costs only) ({_N})\\b', 全)) or list(re.finditer(f'(?i)(?:{包}e?s?\\b[^.]*?\\b(?:for|at|costs?) ({_N})\\b)', 全))
    if len(mC) != 1:
        return _拒('取整買包：每包價讀不出')
    C, C位 = (_F(mC[0].group(1)), mC[0].start(1))
    甲 = list(re.finditer(f'\\b[Ee]ach ([a-z]+)(?: of [a-z ]+?)? (?:would |will )?needs? ({_N}) ([a-z]+)', 全))
    乙 = list(re.finditer(f'\\b(?:drinks|uses|eats|needs|consumes|takes) (?:an? )?({_N}) ([a-z]+)(?: of [a-z ]+?)? (?:per|a|each|every) day\\b', 全))
    if len(甲) == 1 and (not 乙):
        件 = _幹(甲[0].group(1))
        mK = [x for x in re.finditer(f'\\b({_N}) {件}(?:e?s)?\\b', 全)]
        mK = [x for x in mK if x.start(1) not in (M位, C位, 甲[0].start(2))]
        if len(set((x.group(1) for x in mK))) != 1:
            return _拒('取整買包：件數讀不出')
        K = _F(mK[0].group(1))
        if any((not (_F(x.group(0)) == K and re.match(f'\\s{件}(?:e?s)?\\b', 問[x.end():])) for x in 問數)):
            return _拒('取整買包：問句的數不是重述件數')
        需 = K * _F(甲[0].group(2))
        用 = {M位, C位, 甲[0].start(2)} | {x.start(1) for x in mK}
        過 = f'需 {K}×{甲[0].group(2)}＝{需}'
    elif len(乙) == 1 and (not 甲) and (not 問數):
        mD = list(re.finditer(f'\\b({_N}) days\\b', 全))
        if len(mD) != 1:
            return _拒('取整買包：天數讀不出')
        需 = _F(乙[0].group(1)) * _F(mD[0].group(1))
        用 = {M位, C位, 乙[0].start(1), mD[0].start(1)}
        過 = f'需 {乙[0].group(1)}×{mD[0].group(1)}＝{需}'
    else:
        return None
    if any((x.start() not in 用 for x in _數位(全))):
        return _拒('取整買包：有別的數')
    n包 = math.ceil(需 / M)
    v = n包 * C
    return _ok(v, [過, f'{包} ⌈{需}/{M}⌉＝{n包}', f'所求 {n包}×{C}＝{v}'])
_換57 = {('ton', 'pound'): 2000, ('pound', 'ounce'): 16, ('kilogram', 'gram'): 1000, ('kg', 'g'): 1000, ('liter', 'milliliter'): 1000, ('gallon', 'quart'): 4, ('quart', 'pint'): 2, ('foot', 'inch'): 12, ('yard', 'foot'): 3, ('meter', 'centimeter'): 100, ('hour', 'minute'): 60}
_單57 = {'tons': 'ton', 'pounds': 'pound', 'ounces': 'ounce', 'kilograms': 'kilogram', 'grams': 'gram', 'liters': 'liter', 'milliliters': 'milliliter', 'gallons': 'gallon', 'quarts': 'quart', 'pints': 'pint', 'feet': 'foot', 'inches': 'inch', 'yards': 'yard', 'meters': 'meter', 'centimeters': 'centimeter'}

def _單(w):
    w = w.lower()
    return _單57.get(w, w)

def _換(大, 小):
    if 大 == 小:
        return Fraction(1)
    if (大, 小) in _換57:
        return Fraction(_換57[大, 小])
    for (a, b), k in _換57.items():
        if a == 大 and (b, 小) in _換57:
            return Fraction(k * _換57[b, 小])
    return None

def 每件用量除總量(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m = list(re.finditer(f'\\b(?:uses|needs|takes|requires) (?:({_N}) (less|more) than )?({_N}) ([a-z]+) of [a-z ]+? (?:to make|for|per) (?:each|every|one|a) ([a-z]+)\\b', 全))
    if len(m) != 1:
        return None
    m = m[0]
    每 = _F(m.group(3))
    if m.group(1):
        每 = 每 - _F(m.group(1)) if m.group(2) == 'less' else 每 + _F(m.group(1))
    單 = _單(m.group(4))
    Y = _幹(m.group(5))
    mh = list(re.finditer(f'\\b(?:has|have|had) ({_N}) ([a-z]+) of\\b', 全))
    if len(mh) != 1:
        return _拒('每件用量除總量：總量讀不出')
    k = _換(_單(mh[0].group(2)), 單)
    if k is None:
        return _拒('每件用量除總量：單位換不過去')
    用 = {m.start(3), mh[0].start(1)} | ({m.start(1)} if m.group(1) else set())
    if any((x.start() not in 用 for x in _數位(全))) or _數位(問):
        return _拒('每件用量除總量：有別的數')
    mq = re.search('(?i)\\bhow many ([a-z]+) can\\b.*\\bmake\\b', 問)
    if not mq or _幹(mq.group(1)) != Y or 每 <= 0:
        return None
    總 = _F(mh[0].group(1)) * k
    v = Fraction(math.floor(總 / 每))
    return _ok(v, [f'每個 {每} {單}', f'總 {總} {單}', f'⌊{總}/{每}⌋＝{v}'])

def 保留後容量(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    u = '((?:square |cubic )?[a-z]+)'
    mA = list(re.finditer(f'\\bhas ({_N}) {u} of (?:space|room|area|storage)\\b', 全))
    mB = list(re.finditer(f'\\b[Ee]ach ([a-z]+) (?:takes up|uses|occupies|needs|requires) ({_N}) {u}', 全))
    mC = list(re.finditer(f'\\b(?:reserves|sets aside|keeps|saves|leaves) ({_N}) {u}', 全))
    if not len(mA) == len(mB) == len(mC) == 1:
        return None
    if not mA[0].group(2) == mB[0].group(3) == mC[0].group(2):
        return _拒('保留後容量：單位不同')
    if len(_數位(全)) != 3 or _數位(問) or (not re.search('(?i)\\bhow many\\b.*\\bcan\\b', 問)):
        return None
    v = Fraction(math.floor((_F(mA[0].group(1)) - _F(mC[0].group(1))) / _F(mB[0].group(2))))
    if v <= 0:
        return None
    return _ok(v, [f'({mA[0].group(1)}−{mC[0].group(1)})÷{mB[0].group(2)}', f'取整 {v}'])

def 一週剩餘時數(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)\\bhow many hours\\b.*\\b(?:left|free|remain)', 問) or _數位(問):
        return None
    週, 天 = ([], [])
    用 = set()
    for m in re.finditer(f'\\b({_N}) hours? (?:a|per|each|every) (week|day)\\b', 全):
        (週 if m.group(2) == 'week' else 天).append(_F(m.group(1)))
        用.add(m.start(1))
    if len(週) + len(天) < 2 or any((x.start() not in 用 for x in _數位(全))):
        return None
    if re.search('(?i)\\b(?:each|a|per|every) day\\b', 問):
        if 週:
            return _拒('一週剩餘時數：問每天卻有每週項')
        v = 24 - sum(天)
    else:
        v = 168 - sum(週) - 7 * sum(天)
    if v < 0:
        return None
    return _ok(v, [f'每週 {週}、每天 {天}', f'所求 {v}'])

def 年分段(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = list(re.finditer(f'\\b({_N}) ([a-z]+) (?:per|a|each) day\\b[^.]*?\\bfirst ({_N}) days of the year\\b', 全))
    m2 = list(re.finditer(f'\\brest of the (?:days of the )?year\\b[^.]*?\\b({_N}) ([a-z]+) (?:per|a|each) day\\b', 全))
    if len(m1) != 1 or len(m2) != 1 or m1[0].group(2) != m2[0].group(2):
        return None
    if len(_數位(全)) != 3 or _數位(問) or (not re.search('(?i)\\b(?:for|in) the year\\b|\\bin a year\\b|\\bthat year\\b', 問)):
        return None
    D = _F(m1[0].group(3))
    if D >= 365:
        return None
    v = _F(m1[0].group(1)) * D + _F(m2[0].group(1)) * (365 - D)
    return _ok(v, [f'{m1[0].group(1)}×{D}＋{m2[0].group(1)}×(365−{D})＝{v}'])

def 加薪累計(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    ms = list(re.finditer(f'\\b({_N}) (?:monthly salary|a month salary)\\b|\\bsalary of ({_N}) (?:a|per) month\\b', 全))
    mp = list(re.finditer(f'\\b[Aa]fter (?:a|1|the first) year\\b[^.]*?\\b(?:increased|raised|went up|rose) by ({_N})%', 全))
    mq = re.search(f'(?i)\\btotal (?:earnings|income|pay)\\b.*\\bafter ({_N}) years\\b', 問)
    if len(ms) != 1 or len(mp) != 1 or (not mq) or (len(_數位(全)) != 2):
        return None
    S = _F(ms[0].group(1) or ms[0].group(2))
    P = _F(mp[0].group(1)) / 100
    N = _F(mq.group(1))
    if N < 1 or N.denominator != 1:
        return None
    v = S * 12 + S * (1 + P) * 12 * (N - 1)
    return _ok(v, [f'第一年 {S}×12', f'之後 {S * (1 + P)}×12×{N - 1}', f'合計 {v}'])

def 買前持有(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m = list(re.finditer(f'\\b[Bb]efore (?:the purchase|buying (?:them|it)|the sale)\\b, (?:he|she|they|[A-Z][a-z]+) had (?:only )?(twice|{_N} times|{_N}) (?:the|as many|the number of) ([a-z]+ )?([a-z]+) (?:as )?(?:he|she|they) bought\\b', 全))
    mb = list(re.finditer(f'\\bbought ({_N}) ([a-z]+)\\b', 全))
    if len(m) != 1 or len(mb) != 1 or len(_數位(全)) != 2:
        return None
    if _幹(m[0].group(3)) != _幹(mb[0].group(2)):
        return _拒('買前持有：物不同')
    if not re.search('(?i)\\b(?:in total|altogether|now|total)\\b.*\\bafter\\b|\\bafter the purchase\\b', 問):
        return None
    k = Fraction(2) if m[0].group(1) == 'twice' else _F(m[0].group(1).replace(' times', ''))
    N = _F(mb[0].group(1))
    v = N + k * N
    if not _整正(v):
        return None
    return _ok(v, [f'買 {N}', f'買前 {k}×{N}＝{k * N}', f'合計 {v}'])
_倍動57 = {'doubles': 2, 'doubled': 2, 'triples': 3, 'tripled': 3, 'quadruples': 4, 'quadrupled': 4, 'halves': Fraction(1, 2), 'halved': Fraction(1, 2)}

def _變57(s):
    m = re.search('\\b(doubles|doubled|triples|tripled|quadruples|quadrupled|halves|halved)\\b', s)
    if m:
        return Fraction(_倍動57[m.group(1)])
    m = re.search(f'\\b(?:is|was) (?:reduced|decreased|cut|dropped) to ({_N})% of\\b', s)
    if m:
        return _F(m.group(1)) / 100
    m = re.search(f'\\b(?:increases|increased|grows|grew|rises|rose) by ({_N})%', s)
    if m:
        return 1 + _F(m.group(1)) / 100
    m = re.search(f'\\b(?:decreases|decreased|drops|dropped|falls|fell|loses|lost) (?:by )?({_N})%', s)
    if m:
        return 1 - _F(m.group(1)) / 100
    return None

def 投資變化比較(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m = re.search(f'\\b([A-Z][a-z]+) and ([A-Z][a-z]+) both (?:invest|invested|put|deposit|deposited|have|had|start with|started with) ({_N})\\b', 全)
    if not m:
        return None
    A_, B_ = (m.group(1), m.group(2))
    後 = 全[m.end():]
    片 = re.split(',\\s*(?:while|and|but)\\s+|\\.\\s+|;\\s*|\\s+while\\s+', 後)
    變 = {}
    for s in 片:
        mm = re.match("\\s*([A-Z][a-z]+)'s\\b", s)
        if mm and mm.group(1) in (A_, B_):
            k = _變57(s)
            if k is None or mm.group(1) in 變:
                return _拒('投資變化比較：變化讀不出')
            變[mm.group(1)] = k
    if set(變) != {A_, B_}:
        return None
    mq = re.search('(?i)how much more (?:money )?(?:does|will|did) ([A-Z][a-z]+) have than ([A-Z][a-z]+)\\b', 問)
    if not mq or {mq.group(1), mq.group(2)} != {A_, B_}:
        return None
    N = _F(m.group(3))
    v = N * 變[mq.group(1)] - N * 變[mq.group(2)]
    if v <= 0:
        return _拒('投資變化比較：差不是正的')
    return _ok(v, [f'本金 {N}', f'{mq.group(1)} ×{變[mq.group(1)]}、{mq.group(2)} ×{變[mq.group(2)]}', f'差 {v}'])

def 門檻折扣(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    md = list(re.finditer(f'\\b({_N})% (?:discount|off) (?:for|on) (?:the amount|everything|the part|any amount|the portion)\\b[^.]*?\\bover ({_N})\\b', 全))
    mb = list(re.finditer(f'\\bbuys? ({_N}) [a-z]+ (?:that|which) (?:each )?costs? ({_N})(?: each)?\\b|\\bbuys? ({_N}) [a-z]+ (?:at|for) ({_N}) each\\b', 全))
    if len(md) != 1 or len(mb) != 1 or len(_數位(全)) != 4 or _數位(問):
        return None
    if not re.search('(?i)\\bcost after\\b|\\bhow much (?:does|will|did) [a-z ]*pay\\b|\\bafter the discount\\b', 問):
        return None
    n = _F(mb[0].group(1) or mb[0].group(3))
    pr = _F(mb[0].group(2) or mb[0].group(4))
    P, T = (_F(md[0].group(1)) / 100, _F(md[0].group(2)))
    總 = n * pr
    v = 總 - P * max(總 - T, 0)
    return _ok(v, [f'總 {n}×{pr}＝{總}', f'超過 {T} 的 {max(總 - T, 0)} 打 {P}', f'實付 {v}'])

def 分段稅(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mi = list(re.finditer(f'\\b(?:earned|earns|makes|made|income (?:is|was|of)) ({_N})\\b', 全))
    md = list(re.finditer(f'\\b({_N}) in deductions\\b', 全))
    m1 = list(re.finditer(f'\\b[Tt]he first ({_N})(?: of (?:taxable )?income)? (?:is|are|gets) taxed at ({_N})%', 全))
    m2 = list(re.finditer(f'\\b[Tt]he (?:rest|remainder|remaining income|remaining amount) (?:is|gets) taxed at ({_N})%', 全))
    if not len(mi) == len(m1) == len(m2) == 1 or len(md) > 1:
        return None
    if len(_數位(全)) != 4 + len(md) or _數位(問) or (not re.search('(?i)\\btax', 問)):
        return None
    I = _F(mi[0].group(1)) - (_F(md[0].group(1)) if md else 0)
    T = _F(m1[0].group(1))
    v = min(I, T) * _F(m1[0].group(2)) / 100 + max(I - T, 0) * _F(m2[0].group(1)) / 100
    return _ok(v, [f'應稅 {I}', f'前 {T} 課 {m1[0].group(2)}%，其餘課 {m2[0].group(1)}%', f'稅 {v}'])

def 比例後平分(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m = re.search(f'\\b([A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?:are to |will |)?(?:share|split|divide) ({_N})\\b', 全)
    mp = list(re.finditer(f'\\b([A-Z][a-z]+) (?:will )?(?:take|get|receive|takes|gets|receives) ({_N})% of\\b', 全))
    ms = list(re.finditer('\\b([A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?:will )?(?:split|share|divide) the (?:remainder|rest|remaining (?:money|amount))(?: equally)?\\b', 全))
    if not m or len(mp) != 1 or len(ms) != 1 or (len(_數位(全)) != 2):
        return None
    名 = re.findall('[A-Z][a-z]+', m.group(1))
    X = mp[0].group(1)
    餘 = re.findall('[A-Z][a-z]+', ms[0].group(1))
    if sorted([X] + 餘) != sorted(名) or len(set(名)) != len(名):
        return _拒('比例後平分：人對不上')
    N = _F(m.group(2))
    份 = {X: N * _F(mp[0].group(2)) / 100}
    for y in 餘:
        份[y] = (N - 份[X]) / len(餘)
    mq = re.search('(?i)how much more than ([A-Z][a-z]+) (?:will|does|did) ([A-Z][a-z]+) (?:get|receive|take)\\b|how much more (?:money )?(?:will|does|did) ([A-Z][a-z]+) (?:get|receive|take) than ([A-Z][a-z]+)\\b', 問)
    if mq:
        a, b = (mq.group(2), mq.group(1)) if mq.group(1) else (mq.group(3), mq.group(4))
        if a not in 份 or b not in 份:
            return None
        v = 份[a] - 份[b]
        if v <= 0:
            return _拒('比例後平分：差不是正的')
        return _ok(v, [f'各份 {份}', f'{a}−{b}＝{v}'])
    mq = re.search('(?i)how much (?:money )?(?:will|does|did) ([A-Z][a-z]+) (?:get|receive|take)\\?', 問)
    if mq and mq.group(1) in 份:
        return _ok(份[mq.group(1)], [f'各份 {份}'])
    return None

def 分數再加尚未(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    s = _句(全)
    m0 = re.match(f'There (?:are|were) ({_N}) ([a-z]+)\\b', s[0]) if s else None
    if not m0:
        return None
    X = _幹(m0.group(2))
    mf = list(re.finditer(f'(?:^|\\. )({_N})(?: of (?:them|the {m0.group(2)}))? (had|did|were|got|have|took) ([a-z]+)', 全))
    ma = list(re.finditer(f'\\b({_N}) (?:additional|more|other) ([a-z]+) (had|did|were|got|have|took) ([a-z]+)', 全))
    if len(mf) != 1 or len(ma) != 1 or ('/' not in mf[0].group(1) and (not mf[0].group(1).endswith('%'))):
        return None
    if _幹(ma[0].group(2)) != X or mf[0].group(2) != ma[0].group(3) or mf[0].group(3) != ma[0].group(4):
        return _拒('分數再加尚未：兩批不是同一件事')
    if len(_數位(全)) != 3 or _數位(問):
        return None
    mq = re.search(f'(?i)how many ([a-z]+) (?:have|has|had|did) not (?:yet )?', 問)
    if not mq or _幹(mq.group(1)) != X:
        return None
    T = _F(m0.group(1))
    v = T - _分(mf[0].group(1)) * T - _F(ma[0].group(1))
    if v < 0 or v.denominator != 1:
        return _拒('分數再加尚未：答不是非負整數')
    return _ok(v, [f'T＝{T}', f'第一批 {_分(mf[0].group(1)) * T}', f'第二批 {ma[0].group(1)}', f'尚未 {v}'])

def 切塊分人(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mc = list(re.finditer(f'\\b(?:divided|divides|cut|cuts|split|splits|sliced|slices) each ([a-z]+) into ({_N}) (?:equal )?(pieces|slices|parts|segments|sections)\\b', 全))
    mg = list(re.finditer(f'\\beach ([a-z]+) (?:to )?(?:gets?|receives?|eats?|takes?) ({_N}) (pieces|slices|parts|segments|sections)\\b', 全))
    if len(mc) != 1 or len(mg) != 1 or mc[0].group(3) != mg[0].group(3):
        return None
    X = _幹(mc[0].group(1))
    mn = [x for x in re.finditer(f'\\b({_N}) ([a-z]+)\\b', 全) if _幹(x.group(2)) == X]
    if len(mn) != 1 or len(_數位(全)) != 3 or _數位(問):
        return None
    mq = re.search('(?i)how many ([a-z]+)', 問)
    if not mq or _幹(mq.group(1)) != _幹(mg[0].group(1)):
        return None
    v = _F(mn[0].group(1)) * _F(mc[0].group(2)) / _F(mg[0].group(2))
    if not _整正(v):
        return _拒('切塊分人：不是整數')
    return _ok(v, [f'{mn[0].group(1)}×{mc[0].group(2)}＝{_F(mn[0].group(1)) * _F(mc[0].group(2))} 塊', f'÷{mg[0].group(2)}＝{v}'])

def 收入反推件數(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mw = list(re.finditer(f'\\b(?:average )?(?:weight|mass) of (?:a|an|each|one) ([a-z]+) is ({_N}) ([a-z]+)\\b', 全))
    mp = list(re.finditer(f'\\bpay (?:him|her|them)? ?({_N}) (?:for|per) (?:every|each|a|one)? ?([a-z]+)\\b', 全))
    me = list(re.finditer(f'\\b(?:makes|made|earns|earned|gets|got|receives|received) ({_N})\\b', 全))
    if not len(mw) == len(mp) == len(me) == 1 or len(_數位(全)) != 3 or _數位(問):
        return None
    if _單(mw[0].group(3)) != _單(mp[0].group(2)):
        return _拒('收入反推件數：單位不同')
    mq = re.search('(?i)how many ([a-z]+)', 問)
    if not mq or _幹(mq.group(1)) != _幹(mw[0].group(1)):
        return None
    v = _F(me[0].group(1)) / _F(mp[0].group(1)) / _F(mw[0].group(2))
    if not _整正(v):
        return _拒('收入反推件數：不是整數')
    return _ok(v, [f'{me[0].group(1)}÷{mp[0].group(1)}＝{_F(me[0].group(1)) / _F(mp[0].group(1))}', f'÷{mw[0].group(2)}＝{v}'])

def 兩方共耗(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mr = list(re.finditer(f'\\b(?:drains|eats|uses|consumes|drinks|needs|burns) ({_N}) ([a-z]+) (?:a|per|each|every) (day|week|month|hour|year)\\b', 全))
    mq = re.search(f'(?i)how many (days|weeks|months|hours|years) will (?:an? |the )?(?:[a-z]+ )?of ({_N}) ([a-z]+) last (?:them both|both of them|them|both)\\b|how many (days|weeks|months|hours|years) will ({_N}) ([a-z]+) last (?:them both|both of them|them|both)\\b', 問)
    if len(mr) != 2 or not mq:
        return None
    週 = (mq.group(1) or mq.group(4))[:-1]
    T = _F(mq.group(2) or mq.group(5))
    X = _幹(mq.group(3) or mq.group(6))
    if any((_幹(x.group(2)) != X or x.group(3) != 週 for x in mr)) or len(_數位(全)) != 2:
        return _拒('兩方共耗：物／週期不同')
    v = T / (_F(mr[0].group(1)) + _F(mr[1].group(1)))
    if not _整正(v):
        return _拒('兩方共耗：不是整數')
    return _ok(v, [f'每{週} {mr[0].group(1)}＋{mr[1].group(1)}', f'{T}÷{_F(mr[0].group(1)) + _F(mr[1].group(1))}＝{v}'])

def 速率經過時間(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    t2 = re.sub('\\b(?:a|an) (pound|cup|liter|gallon|ounce|kilogram|bowl|can|scoop)\\b', '1 \\1', 全)
    mr = list(re.finditer(f'\\b(?:eats|uses|drinks|burns|consumes) ({_N}) ([a-z]+) of ([a-z]+) every ({_N}) (hours|minutes|days)\\b', t2))
    ms = list(re.finditer(f'\\b(?:fills|filled|puts|put|pours|poured|starts with|started with)\\b[^.]*?\\bwith ({_N}) ([a-z]+)\\b|\\b(?:puts|put|pours|poured) ({_N}) ([a-z]+)\\b', t2))
    ml = list(re.finditer(f'\\b(?:still )?({_N}) ([a-z]+) (?:of [a-z]+ )?left\\b', t2))
    if not len(mr) == len(ms) == len(ml) == 1 or len(_數位(t2)) != 4:
        return None
    u = _單(mr[0].group(2)).rstrip('s')
    if _單(ms[0].group(2) or ms[0].group(4)).rstrip('s') != u or _單(ml[0].group(2)).rstrip('s') != u:
        return _拒('速率經過時間：單位不同')
    mq = re.search(f'(?i)how many {mr[0].group(5)}\\b', 問)
    if not mq or _數位(問):
        return None
    S = _F(ms[0].group(1) or ms[0].group(3))
    v = (S - _F(ml[0].group(1))) / _F(mr[0].group(1)) * _F(mr[0].group(4))
    if v <= 0:
        return None
    return _ok(v, [f'吃掉 {S}−{ml[0].group(1)}', f'每 {mr[0].group(4)} {mr[0].group(5)} 吃 {mr[0].group(1)}', f'經過 {v}'])

def 價格倍數改寫(q):
    t = _t(q)
    m = re.search(f'\\b([A-Za-z ]+?) (?:cost|costs) ({_N}) each\\b([^.]*?)\\band the ([a-z]+(?: [a-z]+)?) (?:are|is|cost|costs) (twice|{_N} times|{_N}) (?:that|the) (?:cost|price|amount|much)\\b', t)
    if not m:
        return None
    k = Fraction(2) if m.group(5) == 'twice' else _F(m.group(5).replace(' times', ''))
    P2 = k * _F(m.group(2))
    Y = m.group(4)
    新 = t[:m.start()] + f'{m.group(1)} cost {m.group(2)} dollars each{m.group(3)}. The {Y} cost {P2} dollars each' + t[m.end():]
    r = A._子解56(新)
    if not r:
        p = _拆(t)
        X = re.sub('(?i)^(?:the|a|an|his|her|their)\\s+', '', m.group(1).strip())
        if not p or len(X.split()) > 3:
            return _拒('價格倍數改寫：改寫後重讀拒')
        全, 問 = p
        qx = list(re.finditer(f'\\b({_N}) {re.escape(X)}\\b', 全))
        qy = list(re.finditer(f'\\b({_N}) {re.escape(Y)}\\b', 全))
        if len(qx) != 1 or len(qy) != 1 or _數位(問) or (not re.search('(?i)\\bhow much\\b.*\\b(?:pay|cost|spend)\\b', 問)):
            return _拒('價格倍數改寫：改寫後重讀拒')
        k數 = 0 if m.group(5) == 'twice' else 1
        if len(_數位(全)) != 3 + k數:
            return _拒('價格倍數改寫：有別的數')
        v = _F(qx[0].group(1)) * _F(m.group(2)) + _F(qy[0].group(1)) * P2
        return _ok(v, [f'{X} {qx[0].group(1)}×{m.group(2)}', f'{Y} {qy[0].group(1)}×{P2}（{k}×{m.group(2)}）', f'合計 {v}'])
    v = Fraction(str(r['value']))
    return _ok(v, [f'改寫：the {Y} cost {P2} each', f'重讀 → {v}'])

def 巢狀容量人數(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = list(re.finditer(f'\\b[Ee]ach ([a-z]+)(?: of [a-z ]+?)? (?:will |can )?(?:hold|holds|has|have|contain|contains|is|are)? ?(?:enough [a-z ]+? )?(?:for|serves|feeds) ({_N}) ([a-z]+)', 全))
    m2 = list(re.finditer(f'\\b({_N}) ([a-z]+)(?: of [a-z ]+?)?, each of which (?:holds|contains|has|have|hold|contain) ({_N}) ([a-z]+)\\b', 全))
    if len(m1) != 1 or len(m2) != 1 or len(_數位(全)) != 3 or _數位(問):
        return None
    if _幹(m1[0].group(1)) != _幹(m2[0].group(4)):
        return _拒('巢狀容量人數：內層物不同')
    Y = _幹(m1[0].group(3).replace("'s", ''))
    mq = re.search('(?i)how many ([a-z]+)', 問)
    if not mq or _幹(mq.group(1)) != Y:
        return None
    v = _F(m2[0].group(1)) * _F(m2[0].group(3)) * _F(m1[0].group(2))
    return _ok(v, [f'{m2[0].group(1)}×{m2[0].group(3)}＝{_F(m2[0].group(1)) * _F(m2[0].group(3))} {m1[0].group(1)}', f'×{m1[0].group(2)}＝{v}'])

def 目標補足份數(q):
    t = _t(q)
    t = re.sub('(?i)\\b(?:one|a|an) (piece|serving|slice|cup|scoop|bowl|glass)\\b(?= of)', '1 \\1', t)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mT = list(re.finditer(f'\\b(?:wants|needs|plans) (?:to [a-z ]+?)?(?:he |she )?(?:has |have |get |eat |reach )?({_N}) ([a-z]+)\\b', 全))
    mu = list(re.finditer(f'\\b1 (piece|serving|slice|cup|scoop|bowl|glass) of ([a-z ]+?) (?:has|contains|is) ({_N}) ([a-z]+)\\b', 全))
    mk = list(re.finditer(f'\\b(?:has|eats|had|ate|uses) ({_N}) (piece|serving|slice|cup|scoop|bowl|glass)s? of ([a-z ]+?)\\b(?:,|\\.|$)', 全))
    if len(mT) != 1 or len(mu) != 2 or len(mk) != 1:
        return None
    U = mT[0].group(2)
    if any((x.group(4) != U for x in mu)):
        return _拒('目標補足份數：單位不同')
    mq = re.search('(?i)how many (pieces|servings|slices|cups|scoops|bowls|glasses) of ([a-z ]+?) (?:should|does|will|must|can|would)\\b', 問)
    if not mq:
        return None
    有 = [x for x in mu if x.group(2).strip() == mk[0].group(3).strip()]
    要 = [x for x in mu if x.group(2).strip() == mq.group(2).strip()]
    if len(有) != 1 or len(要) != 1 or 有[0] is 要[0]:
        return _拒('目標補足份數：物對不上')
    v = (_F(mT[0].group(1)) - _F(mk[0].group(1)) * _F(有[0].group(3))) / _F(要[0].group(3))
    if not _整正(v):
        return _拒('目標補足份數：不是正整數')
    return _ok(v, [f'({mT[0].group(1)}−{mk[0].group(1)}×{有[0].group(3)})÷{要[0].group(3)}＝{v}'])

def 每單位附帶合計(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m = list(re.finditer(f'\\b[Ff]or every (?:1 |one |a |an )?(minute|hour|day|mile|page)\\b[^,]*, [^.]*?\\badditional ({_N}) \\1s?\\b[^.]*?\\band ({_N}) \\1s?\\b', 全))
    mn = list(re.finditer(f'\\bis ({_N}) (minute|hour|day|mile|page)s? long\\b|\\blasts ({_N}) (minute|hour|day|mile|page)s?\\b', 全))
    if len(m) != 1 or len(mn) != 1:
        return None
    if len(_數位(全)) != 4 or not re.search('(?i)\\b(?:total|combined|altogether|in all)\\b', 問):
        return None
    if [x for x in _數位(問) if True]:
        return None
    v = _F(mn[0].group(1) or mn[0].group(3)) * (1 + _F(m[0].group(2)) + _F(m[0].group(3)))
    return _ok(v, [f'{mn[0].group(1) or mn[0].group(3)}×(1＋{m[0].group(2)}＋{m[0].group(3)})＝{v}'])

def 顧客均購收入(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mn = list(re.finditer(f'\\b({_N}) customers\\b', 全))
    mb = list(re.finditer(f'\\beach customer (?:purchases|buys|orders) ({_N}) ([a-z ]+?) for ({_N}) (?:each|apiece)(?:,)? and ({_N}) ([a-z ]+?) for ({_N}) (?:each|apiece)\\b', 全))
    if len(mn) != 1 or len(mb) != 1 or len(_數位(全)) != 5:
        return None
    if not re.search('(?i)how much (?:money)?.*\\b(?:receive|make|earn|get|collect)\\b', 問):
        return None
    g = mb[0]
    v = _F(mn[0].group(1)) * (_F(g.group(1)) * _F(g.group(3)) + _F(g.group(4)) * _F(g.group(6)))
    return _ok(v, [f'每人 {g.group(1)}×{g.group(3)}＋{g.group(4)}×{g.group(6)}', f'×{mn[0].group(1)}＝{v}'])

def 成本加利潤定價(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mu = list(re.finditer(f'\\buses ({_N}) ([a-z]+)(?: of [a-z]+)? (?:for|to make|per|in) (?:each|every|a|one) ([a-z]+)\\b', 全))
    mp = list(re.finditer(f'\\bpays ({_N}) (?:for|per) (?:each|every|a|one) ([a-z]+)\\b', 全))
    mm = list(re.finditer(f'\\bmakes an? ({_N}) profit (?:per|on each|for each|on every) ([a-z]+)\\b', 全))
    mq = re.search(f'(?i)how much\\b.*\\b(?:charge|cost|pay|sell)\\b.*?\\b({_N}) ([a-z]+)\\b', 問)
    if not len(mu) == len(mp) == len(mm) == 1 or not mq or len(_數位(全)) != 3:
        return None
    Z = _幹(mu[0].group(3))
    if _幹(mp[0].group(2)) != _幹(mu[0].group(2)) or _幹(mm[0].group(2)) != Z or _幹(mq.group(2)) != Z:
        return _拒('成本加利潤定價：物對不上')
    單 = _F(mu[0].group(1)) * _F(mp[0].group(1)) + _F(mm[0].group(1))
    v = 單 * _F(mq.group(1))
    return _ok(v, [f'每件 {mu[0].group(1)}×{mp[0].group(1)}＋{mm[0].group(1)}＝{單}', f'×{mq.group(1)}＝{v}'])

def 倍價月利潤(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mc = list(re.finditer(f'\\b(?:parts|materials|components|ingredients)\\b[^.]*?\\bcost ({_N})\\b', 全))
    mk = list(re.finditer(f'\\bsells?\\b[^.]*?\\bfor ({_N}) times the (?:value|cost|price) of the (?:components|parts|materials|ingredients)\\b', 全))
    mn = list(re.finditer(f'\\b(?:build|builds|make|makes|sell|sells|produce|produces) ({_N}) [a-z]+ (?:a|per|each) month\\b', 全))
    me = list(re.finditer(f'\\b(?:pay|pays|another|spends?) ({_N})\\b[^.,]*?\\b(?:a|per|each) month\\b', 全))
    if not len(mc) == len(mk) == len(mn) == 1 or not me or (not re.search('(?i)\\bprofit\\b.*\\b(?:a|per|each) month\\b', 問)):
        return None
    if len(_數位(全)) != 3 + len(me) or _數位(問):
        return None
    c, k, n = (_F(mc[0].group(1)), _F(mk[0].group(1)), _F(mn[0].group(1)))
    v = n * (k * c - c) - sum((_F(x.group(1)) for x in me))
    return _ok(v, [f'每件賺 {k}×{c}−{c}＝{k * c - c}', f'×{n}＝{n * (k * c - c)}', f'−固定 {sum((_F(x.group(1)) for x in me))}＝{v}'])

def 清倉剩錢(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mi = list(re.finditer(f'\\b({_N}) (?:different )?(?:items|products|pieces|units)\\b[^.]*?\\b(?:retail|sell|sold|priced|are priced|cost)\\w* (?:for|at) ({_N})\\b', 全))
    md = list(re.finditer(f'\\b({_N})% discount\\b|\\b({_N})% off\\b', 全))
    ms = list(re.finditer(f'\\bsell ({_N})% of the (?:items|products|inventory|units)\\b', 全))
    mo = list(re.finditer(f'\\bowe[ds]? ({_N})\\b', 全))
    if not len(mi) == len(md) == len(ms) == len(mo) == 1 or len(_數位(全)) != 5 or _數位(問):
        return None
    if not re.search('(?i)how much money\\b.*\\bleft\\b', 問):
        return None
    d = _F(md[0].group(1) or md[0].group(2)) / 100
    v = _F(mi[0].group(1)) * _F(ms[0].group(1)) / 100 * _F(mi[0].group(2)) * (1 - d) - _F(mo[0].group(1))
    return _ok(v, [f'收 {mi[0].group(1)}×{ms[0].group(1)}%×{mi[0].group(2)}×(1−{d})', f'−欠 {mo[0].group(1)}＝{v}'])

def 折舊利潤(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mr = list(re.finditer(f'\\b(?:made|earned|makes|earns) ({_N}) (?:doing|from|driving|by)\\b', 全))
    mb = list(re.finditer(f'\\b(?:car|truck|van|bike|motorcycle|scooter|equipment)\\b[^.]*?\\bbought for ({_N})\\b[^.]*?\\b(?:got|received|gets|sold it for) ({_N})(?: back)?\\b', 全))
    if len(mr) != 1 or len(mb) != 1 or len(_數位(全)) != 3 or (not re.search('(?i)\\bprofit\\b', 問)) or _數位(問):
        return None
    v = _F(mr[0].group(1)) - (_F(mb[0].group(1)) - _F(mb[0].group(2)))
    return _ok(v, [f'折舊 {mb[0].group(1)}−{mb[0].group(2)}', f'利潤 {mr[0].group(1)}−折舊＝{v}'])

def 賣物付款剩(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mq_ = list(re.finditer(f'\\bhas ((?:{_N} [a-z]+ [a-z]+,? )+and {_N} [a-z]+ [a-z]+)\\b', 全))
    if len(mq_) != 1:
        return None
    量 = {_幹(m.group(2)): _F(m.group(1)) for m in re.finditer(f'({_N}) ([a-z]+) [a-z]+', mq_[0].group(1))}
    價們 = list(re.finditer(f'\\b({_N}) (?:for|per) (?:(?:each|an|a|every) )?([a-z]+) [a-z]+\\b', 全))
    價 = {_幹(m.group(2)): _F(m.group(1)) for m in 價們}
    mc = list(re.finditer(f'\\bhas ({_N}) in cash\\b', 全))
    mP = list(re.finditer(f'\\b(?:buy|purchase) the ({_N}) [a-z]+', 全))
    if set(量) != set(價) or len(量) < 2 or len(mc) != 1 or (len(mP) != 1):
        return None
    if len(_數位(全)) != 2 * len(量) + 2 or _數位(問) or (not re.search('(?i)how much money\\b.*\\bleft\\b', 問)):
        return None
    收 = sum((量[k] * 價[k] for k in 量))
    v = 收 + _F(mc[0].group(1)) - _F(mP[0].group(1))
    if v < 0:
        return _拒('賣物付款剩：不夠付')
    return _ok(v, [f'賣得 {收}', f'＋現金 {mc[0].group(1)} −{mP[0].group(1)}＝{v}'])
說法們 = (('和差', 和差), ('線性關係網57', 線性關係網57), ('連續剩餘', 連續剩餘), ('分項補集', 分項補集), ('佣金分配', 佣金分配), ('取整買包', 取整買包), ('每件用量除總量', 每件用量除總量), ('保留後容量', 保留後容量), ('一週剩餘時數', 一週剩餘時數), ('年分段', 年分段), ('加薪累計', 加薪累計), ('買前持有', 買前持有), ('投資變化比較', 投資變化比較), ('門檻折扣', 門檻折扣), ('分段稅', 分段稅), ('比例後平分', 比例後平分), ('分數再加尚未', 分數再加尚未), ('切塊分人', 切塊分人), ('收入反推件數', 收入反推件數), ('兩方共耗', 兩方共耗), ('速率經過時間', 速率經過時間), ('價格倍數改寫', 價格倍數改寫), ('巢狀容量人數', 巢狀容量人數), ('目標補足份數', 目標補足份數), ('每單位附帶合計', 每單位附帶合計), ('顧客均購收入', 顧客均購收入), ('成本加利潤定價', 成本加利潤定價), ('倍價月利潤', 倍價月利潤), ('清倉剩錢', 清倉剩錢), ('折舊利潤', 折舊利潤), ('賣物付款剩', 賣物付款剩))
族 = {'和差': '關係網通用', '線性關係網57': '關係網通用', '連續剩餘': '部分比例', '分項補集': '部分比例', '佣金分配': '部分比例', '取整買包': '總量分配', '每件用量除總量': '總量分配', '保留後容量': '總量分配', '一週剩餘時數': '合計句', '年分段': '率乘量', '加薪累計': '率乘量', '買前持有': '單帳鏈', '投資變化比較': '部分比例', '門檻折扣': '合計句', '分段稅': '部分比例', '比例後平分': '總量分配', '分數再加尚未': '部分比例', '切塊分人': '總量分配', '收入反推件數': '率乘量', '兩方共耗': '率乘量', '速率經過時間': '率乘量', '價格倍數改寫': '合計句', '巢狀容量人數': '率乘量', '目標補足份數': '總量分配', '每單位附帶合計': '率乘量', '顧客均購收入': '合計句', '成本加利潤定價': '合計句', '倍價月利潤': '合計句', '清倉剩錢': '合計句', '折舊利潤': '合計句', '賣物付款剩': '合計句'}
觸發 = {'和差': {'fewer', 'more', 'less'}, '線性關係網57': {'age', 'old', 'longer', 'shorter', 'taller', 'older', 'younger', 'heavier', 'lighter'}, '連續剩餘': {'remaining', 'rest', 'left', "hadn't", 'had not', 'remainder'}, '分項補集': {'rest', 'remainder', 'others'}, '佣金分配': {'commission'}, '取整買包': {'box', 'boxes', 'case', 'cases', 'bag', 'bags', 'pack', 'packs', 'carton', 'cartons', 'package', 'can', 'cans', 'jar', 'crate', 'roll'}, '每件用量除總量': {'each', 'every', 'per'}, '保留後容量': {'reserve', 'reserves', 'sets aside', 'keeps', 'saves', 'leaves'}, '一週剩餘時數': {'hours'}, '年分段': {'of the year'}, '加薪累計': {'salary'}, '買前持有': {'before'}, '投資變化比較': {'both'}, '門檻折扣': {'over'}, '分段稅': {'taxed'}, '比例後平分': {'remainder', 'rest', 'remaining'}, '分數再加尚未': {'not yet', 'have not', "haven't"}, '切塊分人': {'pieces', 'slices', 'parts', 'segments', 'sections'}, '收入反推件數': {'weight', 'mass'}, '兩方共耗': {'last'}, '速率經過時間': {'every'}, '價格倍數改寫': {'that cost', 'that price', 'that amount', 'that much', 'the cost', 'the price'}, '巢狀容量人數': {'each of which'}, '目標補足份數': {'serving', 'servings', 'piece', 'pieces', 'slice', 'slices'}, '每單位附帶合計': {'for every'}, '顧客均購收入': {'customers'}, '成本加利潤定價': {'profit'}, '倍價月利潤': {'profit'}, '清倉剩錢': {'owe', 'owed', 'owes'}, '折舊利潤': {'profit'}, '賣物付款剩': {'cash'}}
