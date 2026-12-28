# -*- coding: utf-8 -*-
import os, re, sys, math
from fractions import Fraction
import 英文樣板_A1四十七 as A
import 題文正規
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
    return [x.strip() for x in 題文正規.切句(t, '舊前瞻大寫數') if x.strip()]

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
    句們 = [s for s in 題文正規.切句(全, '舊') if s]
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
_包57 = '(?:box|boxes|bag|bags|pack|packs|package|packages|carton|cartons|case|cases|can|cans|bottle|bottles|jar|jars|crate|crates|roll|rolls)'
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
說法們 = (('連續剩餘', 連續剩餘),)
族 = {'連續剩餘': '部分比例'}
觸發 = {'和差': {'fewer', 'more', 'less'}, '線性關係網57': {'age', 'old', 'longer', 'shorter', 'taller', 'older', 'younger', 'heavier', 'lighter'}, '連續剩餘': {'remaining', 'rest', 'left', "hadn't", 'had not', 'remainder'}, '分項補集': {'rest', 'remainder', 'others'}, '佣金分配': {'commission'}, '取整買包': {'box', 'boxes', 'case', 'cases', 'bag', 'bags', 'pack', 'packs', 'carton', 'cartons', 'package', 'can', 'cans', 'jar', 'crate', 'roll'}, '每件用量除總量': {'each', 'every', 'per'}, '保留後容量': {'reserve', 'reserves', 'sets aside', 'keeps', 'saves', 'leaves'}, '一週剩餘時數': {'hours'}, '年分段': {'of the year'}, '加薪累計': {'salary'}, '買前持有': {'before'}, '投資變化比較': {'both'}, '門檻折扣': {'over'}, '分段稅': {'taxed'}, '比例後平分': {'remainder', 'rest', 'remaining'}, '分數再加尚未': {'not yet', 'have not', "haven't"}, '切塊分人': {'pieces', 'slices', 'parts', 'segments', 'sections'}, '收入反推件數': {'weight', 'mass'}, '兩方共耗': {'last'}, '速率經過時間': {'every'}, '價格倍數改寫': {'that cost', 'that price', 'that amount', 'that much', 'the cost', 'the price'}, '巢狀容量人數': {'each of which'}, '目標補足份數': {'serving', 'servings', 'piece', 'pieces', 'slice', 'slices'}, '每單位附帶合計': {'for every'}, '顧客均購收入': {'customers'}, '成本加利潤定價': {'profit'}, '倍價月利潤': {'profit'}, '清倉剩錢': {'owe', 'owed', 'owes'}, '折舊利潤': {'profit'}, '賣物付款剩': {'cash'}}
