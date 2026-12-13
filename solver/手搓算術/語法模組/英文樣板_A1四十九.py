# -*- coding: utf-8 -*-
import os, re, sys, math
from fractions import Fraction
import 英文樣板_A1四十七 as A
import 英文樣板_A1四十八 as B
import 單位換算
_我 = 'A1線第五十八任'
_N = B._N
_ok, _拒, _F, _數位, _句, _拆, _幹 = (B._ok, B._拒, B._F, B._數位, B._句, B._拆, B._幹)
_分詞58 = {'one-half': '1/2', 'one-third': '1/3', 'two-thirds': '2/3', 'one-quarter': '1/4', 'three-quarters': '3/4', 'one-fourth': '1/4', 'three-fourths': '3/4', 'one-fifth': '1/5', 'two-fifths': '2/5', 'three-fifths': '3/5', 'four-fifths': '4/5', 'one-tenth': '1/10', 'nine-tenths': '9/10', 'one-eighth': '1/8', '¾': '3/4', '½': '1/2', '¼': '1/4', '⅓': '1/3', '⅔': '2/3'}

def _t(q):
    t = q
    for k, v in _分詞58.items():
        t = re.sub(f'(?i)(?<![\\w-]){re.escape(k)}(?![\\w-])', v, t)
    t = B._t(t)
    t = re.sub('[ \\t]{2,}', ' ', t)
    t = re.sub('(?<=\\d)\\.00\\b', '', t)
    return t
import 規則語言 as _R
_倍RX = f"(?:{_R.編譯('運算·倍·字', 位置='倍數.A1四十九.倍RX')}|half|{_N} times|\\d+/\\d+|{_N}%)"
_倍表 = {**{w: v for w, v in _R.值('運算·倍', '倍').items() if isinstance(v, int)}, 'half': Fraction(1, 2), 'halved': Fraction(1, 2)}

def _倍(s):
    s = s.strip().lower()
    d = _倍表
    if s in d:
        return Fraction(d[s])
    if s.endswith(' times'):
        return _F(s[:-6])
    if s.endswith('%'):
        return _F(s[:-1]) / 100
    return _F(s)

def _全用(全, spans):
    for x in _數位(全):
        if not any((a <= x.start() < b for a, b in spans)):
            return False
    return True

def _整正(v):
    return v > 0 and v.denominator == 1

def _鍵(w):
    w = w.lower()
    if w.endswith(('xes', 'ches', 'shes', 'sses', 'zes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _同(a, b):
    return _幹(a) == _幹(b) or _鍵(a) == _鍵(b)

def 給出倒推(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mq = re.search('(?i)how many ([a-z]+) did (?:[A-Z][a-z]+|she|he|they) (?:start(?:ed)? (?:out )?with|have (?:before|at first|in the beginning|originally|at the start|to begin with)|originally have)', 問)
    if not mq or _數位(問):
        return None
    X = _幹(mq.group(1))
    mc = [m for m in re.finditer(f'\\b(?:currently has|now has|remains with|remained with|is left with|was left with|ended up with) ({_N}) ([a-z]+)', 全) if _幹(m.group(2)) == X]
    if len(mc) != 1:
        return None
    C = _F(mc[0].group(1))
    spans = [mc[0].span()]
    給 = []
    前 = None
    for m in re.finditer(f'\\b(?:gave|gives|give) ((?:her |his |their )?[a-z]+(?: [A-Z][a-z]+)?) (?:({_N}) (?!times\\b)([a-z]+)|({_倍RX}) that (?:amount|number|many)|({_倍RX}) the (?:amount|number) (?:she|he|they) (?:currently ha(?:s|ve)|now ha(?:s|ve)|ha(?:s|ve) (?:now|left)))', 全):
        if m.group(2):
            if m.group(3) == 'times':
                continue
            if _幹(m.group(3)) != X:
                return _拒('給出倒推：送出的物不是所問的物')
            v = _F(m.group(2))
        elif m.group(4):
            if 前 is None:
                return None
            v = _倍(m.group(4)) * 前
        else:
            v = _倍(m.group(5)) * C
        給.append(v)
        前 = v
        spans.append(m.span())
    mB = re.search(f'\\bgives? ([A-Z][a-z]+) ({_倍RX}) as many ([a-z]+) as (?:she|he|they) gives? ([A-Z][a-z]+)\\b', 全)
    if mB:
        if 給 or _幹(mB.group(3)) != X:
            return None
        mr = re.search(f'\\b{mB.group(4)} (?:received|got|gets|receives|was given) ({_N}) ([a-z]+)', 全)
        if not mr or _幹(mr.group(2)) != X:
            return None
        N = _F(mr.group(1))
        給 = [N, _倍(mB.group(2)) * N]
        spans += [mB.span(), mr.span()]
    if len(給) < 2 or not _全用(全, spans):
        return None
    v = C + sum(給)
    if not _整正(v):
        return None
    return _ok(v, [f'現有 {C}', '送出 ' + '＋'.join((str(x) for x in 給)), f'起點＝{v}'])

def 起點倍差剩(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\bhad (?:(\\d+) (less|fewer|more) than )?({_倍RX}) as many ([a-z]+)(?: of [a-z]+)? as (?:she|he|they) (?:started (?:out )?with|had (?:at first|before|initially|in the beginning|at the beginning)|had(?=[.,;]|$))', 全)
    if not m1:
        return None
    X = _幹(m1.group(4))
    m0 = [m for m in re.finditer(f'\\b(?:had|has|started with|bought|got) ({_N}) ([a-z]+)', 全[:m1.start()]) if _幹(m.group(2)) == X]
    if len(m0) != 1:
        return None
    if not _全用(全, [m0[0].span(), m1.span()]) or _數位(問):
        return None
    if not re.search(f'(?i)how many {m1.group(4)}\\b.*\\b(?:remain(?:ed)?|left|now|ha(?:s|ve) now|in the end)\\b', 問):
        return None
    v = _倍(m1.group(3)) * _F(m0[0].group(1))
    if m1.group(1):
        D = _F(m1.group(1))
        v = v + D if m1.group(2) == 'more' else v - D
    if not _整正(v):
        return None
    return _ok(v, [f'起點 {m0[0].group(1)}', f'{m1.group(0)} → {v}'])

def 倍量取走百分比(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'(?:[Tt]he )?([A-Z][a-z]+)(?: [a-z]+)? (?:has|have|had) ({_倍RX}) as many ([a-z]+) as (?:the )?([A-Z][a-z]+)\\b', 全)
    if not m1:
        return None
    a, X, b = (m1.group(1), m1.group(3), m1.group(4))
    m2 = re.search(f'\\bthere (?:are|were) ({_N}) {X} in (?:the )?{b}\\b', 全)
    m3 = re.search(f'\\b({_N})% of the {X} (?:are|is|were|was|will be|get) (?:taken|removed|cut down|caught|sold|eaten|captured|relocated)\\b', 全)
    if not (m2 and m3) or not _全用(全, [m1.span(), m2.span(), m3.span()]) or _數位(問):
        return None
    if not re.search(f'(?i)how many {X} (?:would|will|are|do) (?:remain|be left|left)\\b.*\\b{a}\\b', 問):
        return None
    v = _倍(m1.group(2)) * _F(m2.group(1)) * (1 - _F(m3.group(1)) / 100)
    if not _整正(v):
        return None
    return _ok(v, [f'{a}＝{m1.group(2)}×{m2.group(1)}', f'剩 {100 - _F(m3.group(1))}% → {v}'])

def 全距倍最低(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b([A-Z][a-z]+) (?:scored|got|earned) ({_倍RX}) as (?:much|many|high) as the (?:least|lowest|minimum) score\\b', 全)
    mh = re.search(f'\\b(?:the )?(?:highest|maximum|top) score (?:is|was) ({_N})\\b', 全)
    mr = re.search(f'\\b(?:the )?range of (?:the )?scores (?:is|was) ({_N})\\b', 全)
    if not (m1 and mh and mr) or not _全用(全, [m1.span(), mh.span(), mr.span()]) or _數位(問):
        return None
    if not re.search(f"(?i)\\b{m1.group(1)}'s score\\b|how many points did {m1.group(1)}", 問):
        return None
    if os.environ.get('概念子檔旁路') != '0':
        try:
            import 事實旁路 as 旁
            旁.吐(q, 'A1四十九:全距倍最低', '\n'.join(('# 來源：A1四十九 全距倍最低（求解前吐表：讀到的量＋關係＋所求，未算）', 旁.名行('物1', 'score', '可分'), f'量 x1 = {旁.字(_F(mh.group(1)))} ; 最高分（{mh.group(0)}）', f'量 x2 = {旁.字(_F(mr.group(1)))} ; 全距（{mr.group(0)}）', '量 x3 = ? ; 最低分', f'量 x4 = ? ; {m1.group(1)} 的分數', 't0 比較(x1, x3, 物1, 差 x2)   # 全距＝最高−最低', f't0 比較(x4, x3, 物1, 倍 {旁.字(_倍(m1.group(2)))})   # {m1.group(0)}', '問 x4')) + '\n')
        except Exception:
            pass
    低 = _F(mh.group(1)) - _F(mr.group(1))
    v = _倍(m1.group(2)) * 低
    if v <= 0:
        return None
    return _ok(v, [f'最低＝最高 {mh.group(1)}−全距 {mr.group(1)}＝{低}', f'{m1.group(1)}＝{m1.group(2)}×{低}＝{v}'])

def 正方形周長比較(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\bperimeter of (?:a|the) square(?:-shaped)?[a-z ]*? is ({_N}) ?([a-z]+) (shorter|longer|less|more|smaller|bigger|larger) than the ([a-z]+) of\\b', 全)
    m2 = re.search(f'\\bside (?:length )?of (?:a|the) square(?:-shaped)?[a-z ]*? is ({_N}) ?([a-z]+)\\b', 全)
    if not (m1 and m2) or not _全用(全, [m1.span(), m2.span()]) or _數位(問):
        return None
    if not re.search(f'(?i)\\b(?:how many {m1.group(2)}|what) is the {m1.group(4)}\\b', 問):
        return None
    周 = 4 * _F(m2.group(1))
    D = _F(m1.group(1))
    v = 周 + D if m1.group(3) in ('shorter', 'less', 'smaller') else 周 - D
    if v <= 0:
        return None
    return _ok(v, [f'周長＝4×{m2.group(1)}＝{周}', f"{m1.group(4)}＝{周}{('＋' if v > 周 else '−')}{D}＝{v}"])

def 加入後成分數(q):
    t = _t(q)
    s = _句(t)
    if len(s) < 2:
        return None
    全, 問 = (' '.join(s[:-1]), s[-1])
    m = re.search(f'\\b({_N}) more ([a-z]+) (?:are|were) (?:added|put|placed) (?:to|in|into) the ({_N})(?: [a-z]+)? (?:in|on|at) the ([a-z]+), the (?:number|total) of \\2 (?:in|on|at) the \\4 (?:will|would) be ({_倍RX}) (?:of )?the (?:number|total) of \\2 ([A-Z][a-z]+) ([a-z]+)', 全)
    if not m or not _全用(全, [m.span()]) or _數位(問):
        return None
    if not re.search(f'(?i)how many {m.group(2)} did {m.group(6)}\\b', 問):
        return None
    f = _倍(m.group(5))
    v = (_F(m.group(1)) + _F(m.group(3))) / f
    if not _整正(v):
        return None
    return _ok(v, [f'加入後 {m.group(1)}＋{m.group(3)}', f'＝{m.group(5)}×Y → Y＝{v}'])

def 百分比補集反推(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b({_N})% of the ([a-z]+) are ([a-z]+) and the rest are ([a-z]+)\\b', 全)
    if not m1:
        return None
    a, b = (m1.group(3), m1.group(4))
    m2 = re.search(f"(?i)\\bof the {b}, ({_N})% [a-z ]+? and ({_N}) do(?:n't| not)\\b", 全)
    if not m2 or not _全用(全, [m1.span(), m2.span()]) or _數位(問):
        return None
    mq = re.search('(?i)how many ([a-z]+)\\b', 問)
    if not mq:
        return None
    P, Q, N = (_F(m1.group(1)) / 100, _F(m2.group(1)) / 100, _F(m2.group(2)))
    if Q >= 1 or P >= 1:
        return None
    Bn = N / (1 - Q)
    總 = Bn / (1 - P)
    if mq.group(1) == a:
        v = 總 * P
    elif mq.group(1) == b:
        v = Bn
    else:
        return None
    if not _整正(v):
        return None
    return _ok(v, [f'{b}＝{N}÷(1−{Q})＝{Bn}', f'全體＝{Bn}÷(1−{P})＝{總}', f'所求＝{v}'])
_事58 = [(f'\\b(?:doubled|doubles|double[sd]?) (?:it|that|the amount|the number|the time|the total)?(?: again)?\\b|\\bdoubled\\b', lambda m: ('×', Fraction(2))), ('\\btripled\\b|\\btriples\\b', lambda m: ('×', Fraction(3))), ('\\bquadrupled\\b', lambda m: ('×', Fraction(4))), (f'\\b(?:increased|increases|raised) (?:it |that |the amount )?by ({_N})%', lambda m: ('×', 1 + _F(m.group(1)) / 100)), (f'\\b({_N})% (?:faster|more|higher|longer|farther|further) than\\b', lambda m: ('×', 1 + _F(m.group(1)) / 100)), (f'\\b({_N})% (?:slower|less|lower|shorter) than\\b', lambda m: ('×', 1 - _F(m.group(1)) / 100)), (f'\\b(?:adds|added|adding|add) ({_倍RX}) the (?:amount|number) (?:she|he|they) already ha(?:d|s|ve)\\b', lambda m: ('×', 1 + _倍(m.group(1)))), (f'\\b(?:adds|added|adding|add|gets|got|buys|bought|receives|received) (?:another|an additional|an extra) ({_N})\\b', lambda m: ('+', _F(m.group(1)))), (f'\\banother ({_N}) [a-z]+(?: of [a-z]+)? (?:fell|were added|was added|came|arrived|grew)\\b', lambda m: ('+', _F(m.group(1)))), (f'\\b(?:left|leave|leaves|dropped) ({_N}) [a-z ]+? (?:behind|on it|on the [a-z]+)\\b', lambda m: ('+', _F(m.group(1)))), (f'\\b({_N}) of the [a-z]+ and (?:removes|removed|deletes|deleted) them\\b', lambda m: ('-', _F(m.group(1)))), (f'\\b(?:removes|removed|deletes|deleted) ({_N})\\b', lambda m: ('-', _F(m.group(1)))), (f'\\b(?:cleared|removed|swept away|cleaned) ({_N}) of the\\b', lambda m: ('×', 1 - _F(m.group(1)))), (f'\\b(1/2|half) of the [a-z]+ (?:melted|evaporated|leaked out|was eaten|was lost)\\b', lambda m: ('×', 1 - _倍(m.group(1)))), (f'\\b(?:gives|gave|give|donates|donated|sells|sold) (\\d+/\\d+|half|{_N}%) of (?:that|the|her|his|their) original (?:amount|number|total)\\b', lambda m: ('-起', _倍(m.group(1)))), (f'\\b(?:loses|lost|loose|drops|dropped|breaks|broke) ({_N}) more\\b', lambda m: ('-', _F(m.group(1))))]
_變詞58 = '\\b(?:doubl\\w*|tripl\\w*|quadrupl\\w*|increas\\w*|decreas\\w*|faster|slower|adds?|added|adding|removes?|removed|deletes?|deleted|melted|cleared|fell|left|dropped|drops|lost|loses|gave|gives|give|sold|sells|spent|spends|ate|eats|used|uses|donates|donated|breaks|broke)\\b'

def 事件鏈58(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    s = _句(全)
    if not s or _數位(問):
        return None
    倒 = bool(re.search('(?i)\\b(?:before|at first|originally|in the beginning|at the end of the first day|to start with|start with)\\b', 問))
    末 = None
    if 倒:
        mf = list(re.finditer(f'\\b(?:was|were|is|had) ({_N}) [a-z ]*?(?:at the end of|after)\\b|\\bthere (?:were|was) ({_N}) after\\b', 全))
        if len(mf) != 1:
            return None
        末 = mf[0]
        起句, 事文, 起span = (None, 全, [])
        spans = [(末.start(), 末.end())]
    else:
        n0 = _數位(全)
        if not n0 or re.search('(?i)\\b(?:in|after|every|within) $', 全[max(0, n0[0].start() - 8):n0[0].start()]):
            return None
        起 = n0[0]
        事文 = 全[起.end():]
        spans = [起.span()]
    off = 0 if 倒 else 起.end()
    事們 = []
    for rx, fn in _事58:
        for m in re.finditer(rx, 事文):
            a, b = (m.start() + off, m.end() + off)
            if any((not (b <= x or a >= y) for x, y, _ in 事們)):
                continue
            事們.append((a, b, fn(m)))
    事們.sort()
    if len(事們) < 2:
        return None
    spans += [(a, b) for a, b, _ in 事們]
    if not _全用(全, spans):
        return _拒('事件鏈58：有數字沒被事件用掉')
    for m in re.finditer(_變詞58, 全):
        if 末 is not None and 末.start() <= m.start() < 末.end():
            continue
        if not any((a <= m.start() < b for a, b, _ in 事們)):
            return _拒(f'事件鏈58：變化詞 {m.group(0)} 沒讀成事件')
    if 倒:
        v = _F(末.group(1) or 末.group(2))
        for a, b, (op, k) in reversed(事們):
            if a > 末.start() or op == '-起':
                return None
            v = v / k if op == '×' else v - k if op == '+' else v + k
    else:
        if not re.search('(?i)\\b(?:now|in the end|at the end|finally|on [A-Z][a-z]+day|after (?:that|all)|remain|remains|left)\\b', 問):
            return None
        v = v0 = _F(起.group(0))
        for a, b, (op, k) in 事們:
            v = v * k if op == '×' else v + k if op == '+' else v - k * v0 if op == '-起' else v - k
    if v <= 0:
        return None
    return _ok(v, ['事件鏈：' + '；'.join((f'{op}{k}' for _, _, (op, k) in 事們)), f"{('倒推起點' if 倒 else '末量')}＝{v}"])
_容58 = '(?:packs?|boxes|box|bags?|bars?|bottles?|cans?|jars?|cartons?|packets?|bunch(?:es)?|loaf|loaves|pairs?)'

def 價格等同找零(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)\\bhow much change\\b', 問) or _數位(問):
        return None
    mb = re.search(f'\\b(?:bought|buys|buy) ({_N}) (?:{_容58} of )?([a-z]+) and ({_N}) (?:{_容58} of )?([a-z]+)\\b', 全)
    if not mb:
        return None
    量 = {_鍵(mb.group(2)): _F(mb.group(1)), _鍵(mb.group(4)): _F(mb.group(3))}
    if len(量) != 2:
        return None
    價, spans = ({}, [mb.span()])
    for m in re.finditer(f'\\b(?:each|a|an|one) (?:{_容58} of )?([a-z]+) (?:costs?|is|sells for) \\$?({_N})\\b', 全):
        價[_鍵(m.group(1))] = _F(m.group(2))
        spans.append(m.span())
    for m in re.finditer(f'\\b(?:each|a|an|one) (?:{_容58} of )?([a-z]+) costs? the same as ({_N}) ([a-z]+)\\b', 全):
        y = _鍵(m.group(3))
        if y not in 價:
            return None
        價[_鍵(m.group(1))] = _F(m.group(2)) * 價[y]
        spans.append(m.span())
    mp = re.search(f'\\bgave (?:the cashier|the clerk|the shopkeeper|him|her) (?:({_N}) \\$?({_N}) bills|\\$?({_N}))', 全)
    if not mp or set(價) != set(量):
        return None
    spans.append(mp.span())
    if not _全用(全, spans):
        return None
    付 = _F(mp.group(1)) * _F(mp.group(2)) if mp.group(1) else _F(mp.group(3))
    花 = sum((量[k] * 價[k] for k in 量))
    v = 付 - 花
    if v < 0:
        return _拒('價格等同找零：付的錢不夠')
    return _ok(v, [f'花 {花}', f'付 {付}', f'找零 {v}'])

def 補足總數(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\bha(?:d|s) ({_N}) ([a-z]+) ([a-z]+) and (?:({_N})|({_倍RX}) (?:more|as many)) ([a-z]+) \\3\\b', 全)
    if not m1:
        return None
    X = m1.group(3)
    a, b = (m1.group(2), m1.group(6))
    量 = {a: _F(m1.group(1))}
    量[b] = _F(m1.group(4)) if m1.group(4) else _倍(m1.group(5)) * 量[a]
    spans = [m1.span()]
    for m in re.finditer(f'\\blost ({_N}) of (?:the|her|his) ([a-z]+) {X}\\b', 全):
        if m.group(2) not in 量:
            return None
        量[m.group(2)] -= _F(m.group(1))
        spans.append(m.span())
    mc = re.search(f'\\b(?:buy|bought|buys|get|got) some ([a-z]+) {X}\\b', 全)
    合 = 全 + ' ' + 問
    mT = re.search(f'\\bha(?:d|s|ve) ({_N}) {X} in total\\b|\\bha(?:d|s|ve) a total of ({_N}) {X}\\b', 合)
    if not (mc and mT) or not _全用(合, spans + [mT.span()]):
        return None
    if not re.search(f'(?i)how many {mc.group(1)} {X}\\b', 問):
        return None
    v = _F(mT.group(1) or mT.group(2)) - sum(量.values())
    if not _整正(v):
        return None
    return _ok(v, [f'已有 {量}', f'補 {v}'])

def 散件裝箱(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)how many more boxes do (?:they|we|she|he) need\\b', 問) or _數位(問):
        return None
    mT = re.search(f'\\bhas (?:a total of )?({_N}) ([a-z]+)(?: in which|\\b(?=[^.]*\\btotal\\b)|$)', 全) or re.search(f'\\bhas a total of ({_N}) ([a-z]+)', 全)
    mB = re.search(f'\\b({_N}) (?:filled|full) boxes\\b', 全)
    mL = re.search(f'\\b({_N}) (?:pieces|[a-z]+) (?:are|is) not in a box\\b|\\b({_N}) loose ([a-z]+)\\b', 全)
    mF = re.search(f'\\b(?:friend|brother|sister|mom|dad|cousin) (?:brought|has|had|gave (?:her|him) )\\s?({_N}) (?:pieces of [a-z]+|loose [a-z]+)\\b', 全)
    if not (mT and mB and mL and mF) or mL.start() > mF.start():
        return None
    if not _全用(全, [mT.span(), mB.span(), mL.span(), mF.span()]):
        return None
    L1 = _F(mL.group(1) or mL.group(2))
    每 = (_F(mT.group(1)) - L1) / _F(mB.group(1))
    if not _整正(每):
        return None
    散 = L1 + _F(mF.group(1))
    v = Fraction(math.ceil(散 / 每))
    return _ok(v, [f'每箱 ({mT.group(1)}−{L1})÷{mB.group(1)}＝{每}', f'散件 {散} → ⌈{散}÷{每}⌉＝{v}'])

def 賣出反推件數(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    價 = {}
    spans = []
    for m in re.finditer(f'\\b(?:her |his |their )?([a-z]+) for \\$?({_N}) each\\b', 全):
        價[_幹(m.group(1))] = _F(m.group(2))
        spans.append(m.span())
    ms = re.search(f'\\bsells? ((?:{_N} (?:pairs of )?[a-z]+, )+)(?:and )?some ([a-z]+)\\b', 全)
    if not ms or len(價) < 2:
        return None
    spans.append(ms.span())
    賣 = {_幹(m.group(2)): _F(m.group(1)) for m in re.finditer(f'({_N}) (?:pairs of )?([a-z]+)', ms.group(1))}
    未 = _幹(ms.group(2))
    if 未 not in 價 or any((k not in 價 for k in 賣)):
        return None
    花 = Fraction(0)
    for m in re.finditer(f'\\b({_N}) [a-z]+ that (?:she|he|they) likes? which costs? \\$?({_N}) each and buys them\\b', 全):
        花 += _F(m.group(1)) * _F(m.group(2))
        spans.append(m.span())
    mL = re.search(f'\\bleaves? (?:the store |the shop )?with \\$?({_N})\\b', 全)
    if not mL or not _全用(全, spans + [mL.span()]) or _數位(問):
        return None
    if not re.search(f'(?i)how many {ms.group(2)} did (?:she|he|they|[A-Z][a-z]+) sell\\b', 問):
        return None
    v = (_F(mL.group(1)) + 花 - sum((賣[k] * 價[k] for k in 賣))) / 價[未]
    if not _整正(v):
        return None
    return _ok(v, [f'已知收入 {sum((賣[k] * 價[k] for k in 賣))}', f'買回 {花}', f'剩 {mL.group(1)} → {未}＝{v}'])

def 多項收入合計(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)\\bearnings? (?:will )?(?:just|exactly) (?:cover|pay for|equals?)\\b', 全):
        return None
    if not re.search('(?i)how much (?:do|does|did|will) .+? cost\\b', 問) or _數位(問):
        return None
    項, spans = ([], [])
    for m in re.finditer(f'\\b(?:for|work(?:ing)?[a-z -]*? for) ({_N}) hours at \\$?({_N}) (?:per|an|a) hour\\b', 全):
        項.append(_F(m.group(1)) * _F(m.group(2)))
        spans.append(m.span())
    for m in re.finditer(f'\\b[a-z]+ ({_N}) [^,.$]*? for \\$?({_N}) (?:a|an|each|per) ?[a-z]*\\b', 全):
        if any((a <= m.start() < b for a, b in spans)):
            continue
        項.append(_F(m.group(1)) * _F(m.group(2)))
        spans.append(m.span())
    if len(項) < 2 or not _全用(全, spans):
        return None
    v = sum(項)
    return _ok(v, ['收入 ' + '＋'.join((str(x) for x in 項)), f'＝價 {v}'])

def 次數票價合計(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)how much (?:money )?did they (?:spend|pay)\\b', 問) or _數位(問):
        return None
    次, spans = ([], [])
    for m in re.finditer(f'\\b([A-Z][a-z]+|they both|both of them) (?:rode|rides|ride|went on|played) the ([A-Za-z ]+?) ({_N}) times\\b', 全):
        k = 2 if 'both' in m.group(1) else 1
        次.append((m.group(2).strip().lower(), k * _F(m.group(3))))
        spans.append(m.span())
    價 = {}
    for m in re.finditer(f'\\ba ticket for (?:a|an|the) ([A-Za-z ]+?) costs? \\$?({_N})\\b', 全):
        價[m.group(1).strip().lower()] = _F(m.group(2))
        spans.append(m.span())
    if len(次) < 2 or any((f not in 價 for f, _ in 次)) or (not _全用(全, spans)):
        return None
    v = sum((n * 價[f] for f, n in 次))
    return _ok(v, [f'{f}：{n}×{價[f]}' for f, n in 次] + [f'合計 {v}'])

def 率次量時間(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m = re.search(f'\\b({_N}) [a-z]+ (?:per|a|an|every) (second|minute|hour|day) by [a-z]+ing ({_N}) ([a-z]+)\\b', 全)
    mq = re.search(f'\\bin ({_N}) (second|minute|hour|day)s?\\b', 問)
    if not (m and mq) or not _全用(全, [m.span()]) or len(_數位(問)) != 1:
        return None
    if not re.search(f'(?i)\\b(?:volume|amount|how much|how many {m.group(4)})\\b', 問):
        return None
    v = _F(m.group(1)) * _F(m.group(3)) * _F(mq.group(1)) * 單位換算.倍(mq.group(2), m.group(2))
    return _ok(v, [f'{m.group(1)}×{m.group(3)} 每{m.group(2)}', f'×{mq.group(1)} {mq.group(2)} → {v}'])

def 包內多出(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b(?:buys|bought|buy|gets|got) ({_N}) (packs?|boxes|bags?|sets?) of\\b', 全)
    m2 = re.search('\\b[Ee]ach (?:pack|box|bag|set) (?:has|contains|includes) (?:a|an|one) ([a-z]+(?:, [a-z]+)*,? and [a-z]+) ([a-z]+)\\b', 全)
    m3 = re.search(f'\\b({_N}) of the (?:packs|boxes|bags|sets) (?:have|has|had|contain) ({_N}) extra ([a-z]+) ([a-z]+)\\b', 全)
    if not (m1 and m2 and m3) or not _全用(全, [m1.span(), m2.span(), m3.span()]) or _數位(問):
        return None
    色 = [x.strip() for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m2.group(1)) if x.strip()]
    c = m3.group(3)
    if c not in 色 or _幹(m3.group(4)) != _幹(m2.group(2)):
        return None
    if not re.search(f'(?i)how many {c}\\b', 問):
        return None
    v = _F(m1.group(1)) + _F(m3.group(1)) * _F(m3.group(2))
    return _ok(v, [f'每包 1 支 {c} × {m1.group(1)}', f'＋{m3.group(1)}×{m3.group(2)} 多出 → {v}'])

def 賣出合計(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m0 = re.search(f'\\b(?:started (?:out )?with|had) ({_N}) ([a-z]+)\\b', 全)
    if not m0:
        return None
    X = m0.group(2)
    m1 = re.search(f'\\b(sold|gave away|used|ate) some,? and (?:only )?had ({_N}) {X} left\\b', 全)
    if not m1:
        return None
    動 = m1.group(1)
    m2 = re.search(f'\\b{動} ({_N}) more {X}(?:,? (?:at|for) ({_N}) dollars?(?: each)?)?\\b', 全)
    if not m2 or not _全用(全, [m0.span(), m1.span(), m2.span()]) or _數位(問):
        return None
    問動 = {'sold': 'sell', 'gave away': 'give away', 'used': 'use', 'ate': 'eat'}[動]
    if not re.search(f'(?i)how many {X} did (?:he|she|they|it|[A-Z][a-z]+) {問動} (?:in all|in total|altogether)\\b', 問):
        return None
    v = _F(m0.group(1)) - _F(m1.group(2)) + _F(m2.group(1))
    if not _整正(v):
        return None
    return _ok(v, [f'先 {動} {m0.group(1)}−{m1.group(2)}', f'＋{m2.group(1)} → {v}'])
_幣58 = {'penny': 1, 'pennies': 1, 'nickel': 5, 'nickels': 5, 'dime': 10, 'dimes': 10, 'quarter': 25, 'quarters': 25}

def 硬幣帳找剩(q):
    t = re.sub('[ \\t]{2,}', ' ', q.replace('’', "'"))
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    幣 = '|'.join(_幣58)
    m0 = re.search(f'\\bhas ({_N}) ({幣})(?:,? and ({_N}) ({幣}))?\\b', 全)
    if not m0:
        return None
    有 = _F(m0.group(1)) * _幣58[m0.group(2)] + (_F(m0.group(3)) * _幣58[m0.group(4)] if m0.group(3) else 0)
    花, spans = (Fraction(0), [m0.span()])
    for m in re.finditer(f'\\b(?:buys |bought |and )?({_N}) [a-z ]+? for ({_N}) ({幣})( each)?\\b', 全[m0.end():]):
        花 += _F(m.group(1)) * _F(m.group(2)) * _幣58[m.group(3)]
        spans.append((m.start() + m0.end(), m.end() + m0.end()))
    if 花 == 0 or not _全用(全, spans) or _數位(問):
        return None
    mq = re.search('(?i)how much money,? in (cents|dollars),? does (?:she|he|they|[A-Z][a-z]+) have left\\b', 問)
    if not mq:
        return None
    v = 有 - 花
    if v < 0:
        return None
    if mq.group(1) == 'dollars':
        v = v / 100
    return _ok(v, [f'有 {有} 分', f'花 {花} 分', f'剩 {v} {mq.group(1)}'])

def 起始錢倒推(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\bbought (?:his |her |their )?({_N}) [a-z]+ each (?:a|an|one) ([a-z]+)\\b|\\bbought ({_N}) ([a-z]+)\\b', 全)
    if not m1:
        return None
    X = _幹(m1.group(2) or m1.group(4))
    n = _F(m1.group(1) or m1.group(3))
    m2 = re.search(f'\\b[Ee]ach ([a-z]+) costs? \\$?({_N})\\b', 全)
    mt = re.search(f'\\bcharged \\$?({_N}) (?:in )?(?:total )?(?:for )?tax\\b', 全)
    mc = re.search(f'\\bleft (?:the store )?with \\$?({_N}) in change\\b', 全)
    if not (m2 and mc) or _幹(m2.group(1)) != X:
        return None
    spans = [m1.span(), m2.span(), mc.span()] + ([mt.span()] if mt else [])
    if not _全用(全, spans) or _數位(問) or (not re.search('(?i)how much (?:money )?did (?:he|she|they|[A-Z][a-z]+) (?:start with|have at first|bring|have before)\\b', 問)):
        return None
    v = n * _F(m2.group(2)) + (_F(mt.group(1)) if mt else 0) + _F(mc.group(1))
    return _ok(v, [f'{n}×{m2.group(2)}', f'＋稅 {(mt.group(1) if mt else 0)}＋找零 {mc.group(1)} → {v}'])

def 等比層合計(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b[Ee]ach (level|layer|row|tier|floor) (?:of the [a-z]+(?: [a-z]+)? )?has ({_倍RX}) as many ([a-z]+) as (?:the number of [a-z]+ in )?the (?:previous|one below|level below|row below)\\b', 全)
    if not m1:
        return None
    L, X = (m1.group(1), m1.group(3))
    m2 = re.search(f'\\b(?:makes|has|builds|made|built|stacks) ({_N}) {L}s\\b', 全)
    m3 = re.search(f'\\bthe top {L} has ({_N}) {X}\\b', 全)
    if not (m2 and m3) or not _全用(全, [m1.span(), m2.span(), m3.span()]) or _數位(問):
        return None
    if not re.search(f'(?i)how many {X}\\b.*\\b(?:in total|total|altogether|in all)\\b', 問):
        return None
    r = _倍(m1.group(2))
    n = int(_F(m2.group(1)))
    if r <= 0 or n < 2 or n > 20:
        return None
    層 = [_F(m3.group(1)) / r ** i for i in range(n)]
    if any((x.denominator != 1 for x in 層)):
        return _拒('等比層合計：某層不是整數')
    v = sum(層)
    return _ok(v, ['各層 ' + '＋'.join((str(x) for x in 層)), f'＝{v}'])
_比58 = {'more': 1, 'farther': 1, 'further': 1, 'longer': 1, 'taller': 1, 'higher': 1, 'older': 1, 'heavier': 1, 'less': -1, 'fewer': -1, 'lesser': -1, 'shorter': -1, 'lower': -1, 'younger': -1, 'lighter': -1}
_比RX58 = '|'.join(_比58)

def _人(s):
    s = s.strip().lower()
    return re.sub('^the ', '', s)

def 兩人兩項比較(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b([A-Z][a-z]+) did ({_N}) ([a-z-]+) and ({_N}) ([a-z-]+)\\b', 全)
    m2 = re.search(f'\\b([A-Z][a-z]+) did ({_N}) (more|less|fewer) ([a-z-]+) but ({_N}) (more|less|fewer|lesser) ([a-z-]+) than ([A-Za-z]+)\\b', 全)
    if not (m1 and m2) or not _全用(全, [m1.span(), m2.span()]) or _數位(問):
        return None
    A, B = (m1.group(1).lower(), m2.group(1).lower())
    if m2.group(8).lower() != A or A == B:
        return None
    X, Y = (m1.group(3), m1.group(5))
    值 = {A: {X: _F(m1.group(2)), Y: _F(m1.group(4))}}
    rel = {m2.group(4): _比58[m2.group(3)] * _F(m2.group(2)), m2.group(7): _比58[m2.group(6)] * _F(m2.group(5))}
    if set(rel) != {X, Y}:
        return None
    值[B] = {k: 值[A][k] + rel[k] for k in (X, Y)}
    m = re.search('(?i)how many more ([a-z-]+) than ([a-z-]+) did ([A-Za-z]+) do\\b', 問)
    if m and m.group(3).lower() in 值 and ({m.group(1), m.group(2)} == {X, Y}):
        v = 值[m.group(3).lower()][m.group(1)] - 值[m.group(3).lower()][m.group(2)]
    else:
        m = re.search('(?i)how many ([a-z-]+) and ([a-z-]+) did ([A-Za-z]+) do\\b', 問)
        if m and m.group(3).lower() in 值 and ({m.group(1), m.group(2)} == {X, Y}):
            v = 值[m.group(3).lower()][X] + 值[m.group(3).lower()][Y]
        else:
            m = re.search('(?i)how many ([a-z-]+) did ([A-Za-z]+) do\\b', 問)
            if not m or m.group(2).lower() not in 值 or m.group(1) not in (X, Y):
                return None
            v = 值[m.group(2).lower()][m.group(1)]
    if v < 0:
        return None
    return _ok(v, [f'{A}：{值[A]}', f'{B}：{值[B]}', f'所求 {v}'])

def 兩人差變化(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b([A-Z][a-z]+) had ({_N}) (more|fewer|less) ([a-z]+) than ([A-Z][a-z]+)\\b', 全)
    if not m1:
        return None
    A, B, X = (m1.group(1), m1.group(5), m1.group(4))
    D = _比58[m1.group(3)] * _F(m1.group(2))
    spans = [m1.span()]
    變 = {A: Fraction(0), B: Fraction(0)}
    for m in re.finditer(f'\\b({A}|{B}) (lost|found|gave away|got|received|threw away) ({_N})(?: more)?(?: of (?:his|her|their))?(?: {X})?\\b', 全):
        k = _F(m.group(3)) * (1 if m.group(2) in ('found', 'got', 'received') else -1)
        變[m.group(1)] += k
        spans.append(m.span())
    if len(spans) < 2:
        return None
    mk = re.search(f'\\b{A} had ({_N}) {X}\\b', 全[m1.end():])
    known = None
    if mk:
        known = _F(mk.group(1))
        spans.append((mk.start() + m1.end(), mk.end() + m1.end()))
    if not _全用(全, spans) or _數位(問):
        return None
    m = re.search(f'(?i)how many more {X} did ({A}|{B}) have than ({A}|{B})(?: then| now)?\\b', 問)
    if m and m.group(1) != m.group(2):
        差 = D + 變[A] - 變[B]
        v = 差 if m.group(1) == A else -差
        步 = [f'起始差 {D}', f'變化 {變}', f'差＝{D}＋({變[A]})−({變[B]})＝{差}', f'差 {v}']
        if known is not None:
            步.insert(0, f'【未用：干擾】{known}（{A} 的量只定起點，問兩人差用不到）')
        return _ok(v, 步) if v > 0 else None
    if known is None:
        return None
    m = re.search(f'(?i)how many {X} (?:did|does) ({A}|{B}) have (initially|at first|in the beginning|now|then)\\b', 問)
    if not m:
        return None
    起 = {A: known, B: known - D}
    v = 起[m.group(1)] + (0 if m.group(2) in ('initially', 'at first', 'in the beginning') else 變[m.group(1)])
    if v < 0:
        return None
    if 變[A] != 0:
        return _拒('兩人差變化：已知值寫在事件之後，時點不明')
    步 = [f'{A} 起 {known}', f'{B} 起＝{known}−({D})＝{known - D}', f'所求 {v}']
    if m.group(2) in ('initially', 'at first', 'in the beginning'):
        步.insert(0, '【未用：干擾】' + '、'.join((str(abs(x)) for x in 變.values() if x)) + '（問起點，事件在後面）')
    return _ok(v, 步)

def 兩人帶買帳(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    帶, 買, spans = ({}, {}, [])
    for m in re.finditer(f'\\b([A-Z][a-z]+) brought ({_N}) ([a-z]+)\\b', 全):
        帶[m.group(1)] = (_F(m.group(2)), m.group(3))
        spans.append(m.span())
    for m in re.finditer(f'\\b([A-Z][a-z]+)?(?: then| and then)? bought ({_N}) more ([a-z]+)\\b', 全):
        P = m.group(1)
        if P is None:
            前 = [x for x in re.finditer('\\b([A-Z][a-z]+) brought\\b', 全[:m.start()])]
            if not 前:
                return None
            P = 前[-1].group(1)
        買[P] = 買.get(P, 0) + _F(m.group(2))
        spans.append(m.span())
    if len(帶) != 2 or not 買 or any((k not in 帶 for k in 買)):
        return None
    物 = {x[1] for x in 帶.values()}
    if len(物) != 1:
        return None
    X = 物.pop()
    if not _全用(全, spans) or _數位(問):
        return None
    有 = {k: 帶[k][0] + 買.get(k, 0) for k in 帶}
    m = re.search(f'(?i)how many more {X} did ([A-Z][a-z]+) have than ([A-Z][a-z]+)\\b', 問)
    if m and m.group(1) in 有 and (m.group(2) in 有) and (m.group(1) != m.group(2)):
        v = 有[m.group(1)] - 有[m.group(2)]
        return _ok(v, [f'{有}', f'差 {v}']) if v > 0 else None
    m = re.search(f'(?i)how many {X} did ([A-Z][a-z]+) and ([A-Z][a-z]+) have\\b', 問)
    if m and {m.group(1), m.group(2)} == set(有):
        v = sum(有.values())
        return _ok(v, [f'{有}', f'和 {v}'])
    return None

def 群合加差(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b([A-Z][a-z]+) has ({_N}) ([a-z]+) more than ([A-Za-z]+) and ([A-Za-z]+) together(?: do)?\\b', 全)
    if not m1:
        return None
    a, b = (m1.group(4).lower(), m1.group(5).lower())
    m2 = re.search(f'(?i)\\b(?:together )?({a}) and ({b}) have ({_N}) {m1.group(3)}(?: between them)?\\b', 全)
    if not m2:
        return None
    spans = [m1.span(), m2.span()]
    m3 = re.search(f'(?i)\\b(?:{a}|{b}) has ({_N}) more {m1.group(3)} than (?:{a}|{b})\\b', 全)
    if m3:
        spans.append(m3.span())
    if not _全用(全, spans) or _數位(問):
        return None
    if not re.search(f'(?i)how many {m1.group(3)} does {m1.group(1)} have\\b', 問):
        return None
    v = _F(m2.group(3)) + _F(m1.group(2))
    步 = [f'{a}＋{b}＝{m2.group(3)}', f'{m1.group(1)}＝{m2.group(3)}＋{m1.group(2)}＝{v}']
    if m3:
        步.insert(0, f'【未用：干擾】{m3.group(1)}（{a}／{b} 之間的差，合計已給）')
    return _ok(v, 步)

def 倍高深度(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    md = re.search(f"\\bdepth of the water is ({_倍RX}) ([A-Z][a-z]+)'s height\\b", 全)
    if not md:
        return None
    P = md.group(2)
    高, spans = ({}, [md.span()])
    for m in re.finditer(f'\\b([A-Z][a-z]+|he|she) (?:stands at|is) ({_N}) (?:feet|ft|inches|meters|cm)(?: tall)?\\b(?! (?:taller|shorter))', 全):
        k = P if m.group(1) in ('he', 'she') else m.group(1)
        高[k] = _F(m.group(2))
        spans.append(m.span())
    rel = list(re.finditer(f'\\b([A-Z][a-z]+) is ({_N}) (?:feet|ft|inches|meters|cm) (taller|shorter) than ([A-Z][a-z]+)\\b', 全))
    if len(rel) > 1 or len(高) != 1:
        return None
    if rel:
        r = rel[0]
        spans.append(r.span())
        x, y, d = (r.group(1), r.group(4), _比58[r.group(3)] * _F(r.group(2)))
        if y in 高 and x not in 高:
            高[x] = 高[y] + d
        elif x in 高 and y not in 高:
            高[y] = 高[x] - d
    if P not in 高 or not _全用(全, spans) or _數位(問):
        return None
    深 = _倍(md.group(1)) * 高[P]
    if re.search(f"(?i)how much deeper is the water than {P}'s height\\b", 問):
        v = 深 - 高[P]
    elif re.search('(?i)how deep (?:was|is) the water\\b', 問):
        v = 深
    else:
        return None
    if v <= 0:
        return None
    步 = [f'{P} 身高 {高[P]}', f'水深＝{md.group(1)}×{高[P]}＝{深}', f'水深 {深}', f'所求 {v}']
    if rel and rel[0].group(1) != P and (rel[0].group(4) in 高) and (rel[0].group(4) == P):
        步.insert(0, f'【未用：干擾】{rel[0].group(2)}（{rel[0].group(1)} 的高矮差，問的是 {P} 的倍數深度）')
    return _ok(v, 步)

def 差關係網58(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    _E = '(?:[Tt]he [a-z]+|[A-Z][a-z]+)'
    _V = '(?:jumped|jumps|has|had|have|scored|ran|swam|threw)'
    rel, 已, spans = ([], {}, [])
    for m in re.finditer(f'(?<!and )({_E}) {_V} ({_N}) (?:[a-z]+ )?({_比RX58}) (?:[a-z]+ )?than ({_E})(?! and\\b)(?: (?:who|which|that) {_V} ({_N}) (?:[a-z]+ )?({_比RX58}) (?:[a-z]+ )?than ({_E})(?! and\\b))?', 全):
        rel.append((_人(m.group(1)), _人(m.group(4)), _比58[m.group(3)] * _F(m.group(2))))
        if m.group(5):
            rel.append((_人(m.group(4)), _人(m.group(7)), _比58[m.group(6)] * _F(m.group(5))))
        spans.append(m.span())
    for m in re.finditer(f'(?<!and )(?<![Tt]ogether )({_E}) {_V} ({_N}) ([a-z]+)(?=[.,]| in all| altogether| in total|$)', 全):
        if any((a <= m.start() < b for a, b in spans)):
            continue
        已[_人(m.group(1))] = _F(m.group(2))
        spans.append(m.span())
    if len(rel) < 2 or len(已) != 1 or (not _全用(全, spans)) or _數位(問):
        return None
    值 = dict(已)
    推 = []
    變 = True
    while 變:
        變 = False
        for x, y, d in rel:
            if y in 值 and x not in 值:
                值[x] = 值[y] + d
                變 = True
                推.append(f'{x}＝{值[y]}＋({d})＝{值[x]}')
            elif x in 值 and y not in 值:
                值[y] = 值[x] - d
                變 = True
                推.append(f'{y}＝{值[x]}−({d})＝{值[y]}')
            elif x in 值 and y in 值 and (值[x] != 值[y] + d):
                return _拒('差關係網58：關係有矛盾')
    m = re.search(f'(?i)how (?:much farther|much further|many more [a-z]+|much more|much longer|much higher) (?:did|does|do) ({_E}) (?:jump |have |score |run |swim |throw )?than ({_E})\\b', 問)
    if m:
        a, b = (_人(m.group(1)), _人(m.group(2)))
        if a not in 值 or b not in 值:
            return None
        v = 值[a] - 值[b]
        return _ok(v, [f'{值}'] + 推 + [f'差＝{值[a]}−({值[b]})＝{v}', f'差 {v}']) if v > 0 else None
    m = re.search(f'(?i)how (?:far|high|long) did ({_E}) (?:jump|throw|run|swim)\\b|how many [a-z]+ (?:does|did) ({_E}) have\\b', 問)
    if not m:
        return None
    a = _人(m.group(1) or m.group(2))
    if a not in 值 or 值[a] <= 0:
        return None
    return _ok(值[a], [f'{值}'] + 推 + [f'所求 {值[a]}'])

def 倍數單步(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    ns = _數位(全)
    if len(ns) + len(re.findall('\\b' + _R.編譯('運算·倍·字', 位置='倍數.A1四十九.數倍字') + '\\b', 全)) != 2 or _數位(問):
        return None
    K = N = None
    m = re.search(f'\\b([A-Z][a-z]+) has ({_倍RX}) (?:more|as many) ([a-z]+ )?([a-z]+) (?:than|as) ([A-Z][a-z]+)\\b', 全)
    if m:
        mk = re.search(f"\\b{m.group(5)} has ({_N}) (?:{m.group(3) or ''})?{m.group(4)}\\b", 全)
        if mk and re.search(f"(?i)how many (?:{m.group(3) or ''})?{m.group(4)} does {m.group(1)} have\\b", 問):
            K, N = (_倍(m.group(2)), _F(mk.group(1)))
    if K is None:
        m = re.search(f'\\b(?:([A-Z][a-z]+(?: [A-Z][a-z]+)*)|It) is (?:said to be )?({_倍RX}) as (tall|long|high|big|heavy|deep|wide) as (?:the )?([a-z]+(?: [a-z]+)*?)(?: in [a-z ]+)?[.,]', 全)
        if m:
            名 = m.group(4).split()[-1]
            mk = re.search(f'\\b(?:the )?{名} is ({_N}) [a-z]+(?: {m.group(3)})?\\b', 全)
            if mk and re.search(f'(?i)how {m.group(3)} is\\b', 問):
                K, N = (_倍(m.group(2)), _F(mk.group(1)))
    if K is None:
        m = re.search(f'\\b([A-Z][A-Za-z-]+(?: [A-Z][A-Za-z-]+)*) has ({_倍RX}) the ([a-z]+(?: [a-z]+)?) of ([A-Z][A-Za-z-]+(?: [A-Z][A-Za-z-]+)*)\\b', 全)
        if m:
            mk = re.search(f'\\b{re.escape(m.group(4))} has an? {m.group(3)} of ({_N})\\b', 全)
            if mk and re.search(f'(?i)\\b{m.group(3)} of {re.escape(m.group(1))}\\b', 問):
                K, N = (_倍(m.group(2)), _F(mk.group(1)))
    if K is None:
        mk = re.search(f'\\busually takes (?:[A-Za-z]+ )?({_N}) (minutes|hours|days|seconds)\\b', 全)
        m = re.search(f'\\btook ({_倍RX}) longer than the usual\\b', 全)
        if mk and m and re.search(f'(?i)how many {mk.group(2)} did it take\\b', 問):
            K, N = (_倍(m.group(1)), _F(mk.group(1)))
    if K is None:
        m = re.search(f'\\b({_倍RX}) as many ([a-z]+) ([a-z]+) on ([A-Z][a-z]+) (?:than|as) on ([A-Z][a-z]+)\\b', 全)
        if m:
            mk = re.search(f'\\bOn {m.group(5)}, ({_N}) {m.group(2)} {m.group(3)}\\b', 全)
            if mk and re.search(f'(?i)how many {m.group(2)} {m.group(3)}\\b.*\\bon {m.group(4)}\\b', 問):
                K, N = (_倍(m.group(1)), _F(mk.group(1)))
    if K is None:
        return None
    v = K * N
    return _ok(v, [f'已知 {N}', f'×{K}＝{v}'])
_序58 = {'first', 'second', 'third', 'last', 'fourth'}

def 總量扣部分(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    份 = [m.span(1) for m in re.finditer('\\b(?:to|went to|among|between) (\\d+) (?:different )?[a-z]+', 全)]
    ns = [x for x in _數位(全) if x.span() not in 份]
    if len(ns) != 3 or _數位(問):
        return None
    T = None
    m = re.search(f'\\b(?:a total of|total of|in total of) ({_N})\\b|\\b({_N}) in total\\b|\\bsums? up to ({_N})\\b|\\b(?:donated|spent|gave|raised) ({_N}) to (?:three|3|four|4) ', 全)
    if m:
        T = m
    清單 = None
    if T is None:
        m = re.search(f'\\b(?:saw|has|have|had|collected|found|counted) ({_N}) ([a-z]+) of ([a-z]+(?:, [a-z]+)*,? and [a-z]+)\\b', 全)
        if m:
            T = m
            清單 = [_鍵(x) for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m.group(3)) if x.strip()]
        else:
            m = re.search(f'\\b(?:collected|has|had|saw|found) ({_N}) ([a-z]+) of different (?:colors|kinds|types)\\b', 全)
            if m:
                T = m
    if T is None:
        return None
    Tv = _F(next((g for g in T.groups() if g and re.fullmatch(_N, g))))
    部 = [x for x in ns if not T.start() <= x.start() < T.end()]
    if len(部) != 2:
        return None
    名們 = []
    for x in 部:
        後 = 全[x.end():x.end() + 60]
        mo = re.match('\\s(?:[a-z]+ )?to the (first|second|third|last|fourth)\\b|\\s(?:[a-z ]+? )?(?:on|for) ([a-z]+)\\b|\\s([a-z]+)\\b', 後)
        if not mo:
            return None
        名們.append(_鍵(mo.group(1) or mo.group(2) or mo.group(3)))
    v = Tv - sum((_F(x.group(0)) for x in 部))
    if v < 0:
        return None
    mq = re.search('(?i)\\bthe (first|second|third|last|fourth)\\b', 問)
    if mq and set(名們) <= _序58:
        if mq.group(1) in 名們:
            return None
        return _ok(v, [f'總 {Tv}', f'扣 {名們}', f'{mq.group(1)}＝{v}'])
    mq = re.search('(?i)how many [a-z]+ are not ([a-z]+) or ([a-z]+)\\b', 問)
    if mq and {mq.group(1), mq.group(2)} == set(名們):
        return _ok(v, [f'總 {Tv}', f'非 {名們} → {v}'])
    if 清單:
        剩 = [x for x in 清單 if x not in 名們]
        if len(剩) == 1 and len(set(名們) & set(清單)) == 2 and re.search(f'(?i)how many {剩[0]}\\b', 問):
            return _ok(v, [f'總 {Tv}', f'{剩[0]}＝{v}'])
    mq = re.search('(?i)how much did (?:she|he|they|[A-Z][a-z]+) (?:spend|pay) on ([a-z]+)\\?', 問)
    if mq:
        清 = re.search('\\bon ([a-z]+(?:, [a-z]+)*,? and [a-z]+)\\b', 全[:T.end()])
        if 清:
            項 = [_鍵(x) for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', 清.group(1)) if x.strip()]
            剩 = [x for x in 項 if x not in 名們]
            if len(項) == 3 and len(剩) == 1 and (剩[0] == _鍵(mq.group(1))):
                return _ok(v, [f'總 {Tv}', f'{剩[0]}＝{v}'])
    return None

def 比分差(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if len(_數位(全)) != 2 or _數位(問):
        return None
    mb = re.search(f'\\b(?:they|we)\\b[^.?]*?\\b(lost|won|led)(?: it| the game)? by ({_N})(?: points?)?\\b', 全)
    if not mb:
        return None
    D = _F(mb.group(2))
    贏 = mb.group(1) in ('won', 'led')
    m對 = re.search(f'\\bthe ([A-Z][a-z]+ Team) scored ({_N})\\b', 全)
    m我 = re.search(f'\\b(?:their|our) final score (?:is|was) ({_N})\\b|\\b(?:they|we) finished the game with ({_N}) points\\b', 全)
    if m對 and (not m我) and re.search("(?i)what is (?:their|our) team's final score\\b", 問):
        v = _F(m對.group(2)) + (D if 贏 else -D)
    elif m我 and (not m對) and re.search("(?i)what is (?:the )?[A-Z][a-z]+ Team's final score\\b", 問):
        v = _F(m我.group(1) or m我.group(2)) - (D if 贏 else -D)
    else:
        return None
    if v < 0:
        return None
    return _ok(v, [f"{('贏' if 贏 else '輸')} {D}", f'另一方 {v}'])
說法們 = (('給出倒推', 給出倒推), ('起點倍差剩', 起點倍差剩), ('倍量取走百分比', 倍量取走百分比), ('全距倍最低', 全距倍最低), ('正方形周長比較', 正方形周長比較), ('加入後成分數', 加入後成分數), ('百分比補集反推', 百分比補集反推), ('事件鏈58', 事件鏈58), ('價格等同找零', 價格等同找零), ('補足總數', 補足總數), ('散件裝箱', 散件裝箱), ('賣出反推件數', 賣出反推件數), ('多項收入合計', 多項收入合計), ('次數票價合計', 次數票價合計), ('率次量時間', 率次量時間), ('包內多出', 包內多出), ('賣出合計', 賣出合計), ('硬幣帳找剩', 硬幣帳找剩), ('起始錢倒推', 起始錢倒推), ('等比層合計', 等比層合計), ('兩人兩項比較', 兩人兩項比較), ('兩人差變化', 兩人差變化), ('兩人帶買帳', 兩人帶買帳), ('群合加差', 群合加差), ('倍高深度', 倍高深度), ('差關係網58', 差關係網58), ('倍數單步', 倍數單步), ('總量扣部分', 總量扣部分), ('比分差', 比分差))
族 = {'給出倒推': '單帳鏈', '起點倍差剩': '單帳鏈', '倍量取走百分比': '部分比例', '全距倍最低': '關係網通用', '正方形周長比較': '關係網通用', '加入後成分數': '關係網通用', '百分比補集反推': '部分比例', '事件鏈58': '單帳鏈', '價格等同找零': '合計句', '補足總數': '單帳鏈', '散件裝箱': '總量分配', '賣出反推件數': '合計句', '多項收入合計': '合計句', '次數票價合計': '合計句', '率次量時間': '率乘量', '包內多出': '合計句', '賣出合計': '單帳鏈', '硬幣帳找剩': '合計句', '起始錢倒推': '合計句', '等比層合計': '率乘量', '兩人兩項比較': '關係網通用', '兩人差變化': '關係網通用', '兩人帶買帳': '單帳鏈', '群合加差': '關係網通用', '倍高深度': '關係網通用', '差關係網58': '關係網通用', '倍數單步': '關係網通用', '總量扣部分': '部分比例', '比分差': '關係網通用'}
觸發 = {'給出倒推': {'gave', 'gives', 'give'}, '起點倍差剩': {'as many', 'as much'}, '倍量取走百分比': {'as many'}, '全距倍最低': {'range'}, '正方形周長比較': {'perimeter'}, '加入後成分數': {'added', 'put', 'placed'}, '百分比補集反推': {'rest'}, '事件鏈58': {'doubled', 'double', 'tripled', 'increased', 'faster', 'slower', 'adds', 'added', 'adding', 'removes', 'removed', 'cleared', 'melted', 'another', 'quadrupled', 'original amount'}, '價格等同找零': {'same as'}, '補足總數': {'total'}, '散件裝箱': {'box', 'boxes'}, '賣出反推件數': {'some'}, '多項收入合計': {'earnings', 'earning'}, '次數票價合計': {'ticket'}, '率次量時間': {'per', 'every'}, '包內多出': {'extra'}, '賣出合計': {'some'}, '硬幣帳找剩': {'dimes', 'quarters', 'nickels', 'pennies', 'dime', 'quarter', 'nickel', 'penny'}, '起始錢倒推': {'change'}, '等比層合計': {'previous', 'below'}, '兩人兩項比較': {'but'}, '兩人差變化': {'more', 'fewer', 'less'}, '兩人帶買帳': {'brought'}, '群合加差': {'together'}, '倍高深度': {'depth'}, '差關係網58': {'more', 'fewer', 'less', 'lesser', 'farther', 'further', 'shorter', 'longer', 'taller'}, '倍數單步': {'times', 'twice', 'thrice'}, '總量扣部分': {'total', 'sums', 'three', 'of different', 'and'}, '比分差': {'lost by', 'won by', 'led by', 'won it by', 'lost it by'}}
