# -*- coding: utf-8 -*-
import os, re, sys, math
import 句子成分 as _句成
from fractions import Fraction
import 英文樣板_A1四十九 as C
import 數詞 as _數詞表
_我 = 'A1線第五十九任'
_N = C._N
_ok, _拒, _F, _數位, _句, _拆, _幹 = (C._ok, C._拒, C._F, C._數位, C._句, C._拆, C._幹)
_t, _倍, _全用, _整正 = (C._t, C._倍, C._全用, C._整正)

def _同(a, b):

    def f(w):
        w = w.lower()
        return w[:-3] + 'f' if w.endswith('ves') and len(w) > 4 else w
    return C._同(a, b) or C._同(f(a), f(b))
_倍RX = C._倍RX
_名 = '[A-Z][a-z]+'
_詞數 = {**_數詞表.一到(12), 'twenty': 20}
_序 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6}

def _數詞(s):
    s = s.lower()
    return Fraction(_詞數[s]) if s in _詞數 else _F(s)

def _拆2(q):
    p = _拆(_t(q))
    return p if p else (None, None)

def 年份鏈(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    mq = re.search('(?i)\\byear\\b.*?\\bthe (first|second|third|fourth|fifth|sixth) ([a-z]+)', 問)
    if not mq or _數位(問):
        return None
    X = mq.group(2)
    錨 = list(re.finditer(f'(?i)\\bthe (first|second|third|fourth|fifth|sixth) ([a-z]+),? (?:was )?(?:made|built|manufactured|produced|founded) in (\\d{{4}})\\b', 全))
    if len(錨) != 1 or not _同(錨[0].group(2), X):
        return None
    值 = {錨[0].group(1).lower(): Fraction(錨[0].group(3))}
    spans = [錨[0].span(3)]
    關 = []
    for s in _句(全):
        md = re.search('\\b(\\d+) years? (earlier|later|before|after)\\b', s)
        序們 = re.findall('(?i)\\bthe (first|second|third|fourth|fifth|sixth) ([a-z]+)', s)
        if not md:
            continue
        if len(re.findall('\\b\\d+ years?\\b', s)) != 1 or len(序們) != 2 or (not all((_同(x, X) for _, x in 序們))):
            return None
        d = Fraction(md.group(1)) * (-1 if md.group(2) in ('earlier', 'before') else 1)
        關.append((序們[0][0].lower(), 序們[1][0].lower(), d))
        i = 全.index(s)
        spans.append((i + md.start(1), i + md.end(1)))
    if not 關:
        return None
    for _ in range(len(關) + 1):
        for a, b, d in 關:
            if b in 值 and a not in 值:
                值[a] = 值[b] + d
            elif a in 值 and b not in 值:
                值[b] = 值[a] - d
    物們 = {x for a, b, _ in 關 for x in (a, b)}
    mn = next((m for m in [re.match(f'(\\d+) (?:[a-z]+ ){{0,2}}?([a-z]+)\\b(?<={w})', 全) for w in (X, X + 's', X + 'es')] if m), None)
    if mn and _同(mn.group(2), X):
        if Fraction(mn.group(1)) != len(物們):
            return None
        spans.append(mn.span(1))
    if not _全用(全, spans):
        return None
    k = mq.group(1).lower()
    if k not in 值:
        return None
    return _ok(值[k], [f"{a}＝{b}{('+' if d > 0 else '')}{d}" for a, b, d in 關] + [f'{k}＝{值[k]}'])

def 來源合計扣損(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    mq = re.search('(?i)how many ([a-z]+) (?:did|does) (?:[A-Z][a-z]+|he|she) (?:have|end up with)(?: left| in total| altogether)?\\?', 問)
    if not mq or _數位(問):
        return None
    X = mq.group(1)
    mc = re.search('\\b(\\d+) (chickens|hens|cows|goats|trees|ducks|bees|hives|plants|gardens|farms)\\b', 全)
    if not mc:
        return None
    spans = [mc.span()]
    名們, 加 = ([], [])
    for m in re.finditer(f'\\b(\\d+) ([a-z]+) from ({_名})\\b', 全):
        if not _同(m.group(2), X):
            return None
        名們.append(m.group(3))
        加.append(Fraction(m.group(1)))
        spans.append(m.span())
    for m in re.finditer(f'\\b({_名}) (?:laid|gave|produced|made) (\\d+) ([a-z]+)(?:,? as did ({_名}))?', 全):
        if not _同(m.group(3), X):
            return None
        名們.append(m.group(1))
        加.append(Fraction(m.group(2)))
        if m.group(4):
            名們.append(m.group(4))
            加.append(Fraction(m.group(2)))
        spans.append(m.span())
    減 = []
    for m in re.finditer('\\b(?:dropped|broke|lost|cracked|spilled) (\\d+) ([a-z]+)', 全):
        if not _同(m.group(2), X):
            return None
        減.append(Fraction(m.group(1)))
        spans.append(m.span())
    if len(名們) < 3 or len(set(名們)) != len(名們) or Fraction(mc.group(1)) != len(名們) or (not _全用(全, spans)):
        return None
    v = sum(加) - sum(減)
    if v <= 0:
        return None
    return _ok(v, ['來源 ' + '＋'.join(map(str, 加)), f'扣 {sum(減)}', f'＝{v}'])

def 給倍還分(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.match(f'({_名}) has (\\d+) ([a-z]+)\\.', 全)
    if not m0:
        return None
    P, X = (m0.group(1), m0.group(3))
    mq = re.search(f'(?i)how many ([a-z]+) does {P} have now\\?', 問)
    if not mq or not _同(mq.group(1), X):
        return None
    cur = Fraction(m0.group(2))
    spans = [m0.span()]
    步 = [f'起 {cur}']
    事 = []
    for m in re.finditer(f'\\b{_名} gives {P} ({_倍RX}) the (?:number|amount) (?:she|he) has\\b', 全):
        事.append((m.start(), '加', m))
    for m in re.finditer(f'\\b{P} (?:then )?gives {_名} (?:back )?({_倍RX}) of (?:her|his) (?:new )?total(?: (plus|minus) (\\d+))?', 全):
        事.append((m.start(), '減', m))
    if not 事:
        return None
    for _, k, m in sorted(事, key=lambda x: x[0]):
        if k == '加':
            cur += _倍(m.group(1)) * cur
        else:
            d = _倍(m.group(1)) * cur + (Fraction(m.group(3)) if m.group(2) == 'plus' else -Fraction(m.group(3)) if m.group(2) else 0)
            cur -= d
        spans.append(m.span())
        步.append(f'→ {cur}')
    if not _全用(全, spans) or not _整正(cur):
        return None
    return _ok(cur, 步)

def 倍差巢狀(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    V = '(?:got|had|received|collected|scored|won|earned)'
    m = re.search(f'\\b({_名}) {V} ({_倍RX}) as many ([a-z]+) as ({_名}), who {V} ({_倍RX}) as many as (\\d+) (more|fewer|less) than the number of ([a-z]+) ({_名}) {V}\\b', 全)
    if not m or not _同(m.group(3), m.group(8)):
        return None
    A_, B_, Cn = (m.group(1), m.group(4), m.group(9))
    mn = re.search(f'\\b{Cn} {V} (\\d+) ([a-z]+)', 全)
    if not mn or not _同(mn.group(2), m.group(3)):
        return None
    mq = re.search(f'(?i)how many ([a-z]+) did ({_名}) (?:get|have|receive|collect|score|win|earn)\\?', 問)
    if not mq or not _同(mq.group(1), m.group(3)) or _數位(問):
        return None
    c = Fraction(mn.group(1))
    d = Fraction(m.group(6)) * (1 if m.group(7) == 'more' else -1)
    b = _倍(m.group(5)) * (c + d)
    a = _倍(m.group(2)) * b
    if not _全用(全, [m.span(), mn.span()]):
        return None
    v = {A_: a, B_: b, Cn: c}.get(mq.group(2))
    if v is None or not _整正(v):
        return None
    return _ok(v, [f"{B_}＝{_倍(m.group(5))}×({c}{('+' if d > 0 else '')}{d})＝{b}", f'{A_}＝{_倍(m.group(2))}×{b}＝{a}'])

def 年齡倍鏈(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    mq = re.fullmatch(f'How old is ({_名})\\?', 問)
    if not mq:
        return None
    s = _句(全)
    m0 = re.search(f'\\b({_名}) is (\\d+) years old\\.?$', s[0])
    if not m0 or len(s) < 3:
        return None
    前, v = (m0.group(1), Fraction(m0.group(2)))
    步 = [f'{前}＝{v}']
    for x in s[1:]:
        m1 = re.search(f'\\b({_名}) is (?:currently |now )?({_倍RX}) younger than (he|she|him|her|{_名})(?: is)?\\.?$', x)
        m2 = re.search(f'\\b({_名}),? is (?:currently |now )?(?:({_倍RX}) (?:his|her) age|({_倍RX}) as old as (him|her|{_名}))\\.?$', x)
        if m1 and (not m1.group(2).endswith('%')):
            if m1.group(3)[0].isupper() and m1.group(3) != 前:
                return None
            k = _倍(m1.group(2))
            if k <= 1:
                return None
            v, 前 = (v / k, m1.group(1))
        elif m2:
            k = _倍(m2.group(2) or m2.group(3))
            if m2.group(4) and m2.group(4)[0].isupper() and (m2.group(4) != 前):
                return None
            v, 前 = (v * k, m2.group(1))
        else:
            return None
        if len(_數位(x)) != 1:
            return None
        步.append(f'{前}＝{v}')
    if mq.group(1) != 前 or not _整正(v):
        return None
    return _ok(v, 步)

def 週期用完每份(q):
    全, 問 = _拆2(q)
    if not 全 or not re.search('\\b(?:every day|daily)\\b', 全):
        return None
    m1 = re.search('\\buses? up (?:a|one) ([a-z]+)\\b.*?\\bevery (\\d+) (weeks?|days?)\\b', 全)
    if not m1:
        return None
    T = m1.group(1)
    m2 = re.search(f'\\btakes (?:him|her|them) (\\d+) ([a-z]+) to use up (?:a|one) {T}\\b', 全)
    mq = re.search('(?i)how many ([a-z]+) are in each\\b', 問)
    if not m2 or not mq or mq.group(1) != m2.group(2) or _數位(問):
        return None
    天 = Fraction(m1.group(2)) * (7 if m1.group(3).startswith('week') else 1)
    if not _全用(全, [m1.span(2), m2.span(1)]):
        return None
    v = Fraction(m2.group(1)) / 天
    if not _整正(v):
        return None
    return _ok(v, [f'天數 {天}', f'{m2.group(1)}÷{天}＝{v}'])

def 堆疊取整(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\bneeds? to (?:stack|store|place|fit|put) (\\d+) ([a-z]+)', 全)
    m2 = re.search('\\b[Oo]n each ([a-z]+), (?:he|she|they|[A-Z][a-z]+) can (?:stack|fit|place|put) (\\d+) ([a-z]+)(?: vertically| high| tall)? and (\\d+) (?:sets|stacks|rows|columns)\\b[^.]*?\\b(?:side-by-side|side by side|next to each other)', 全)
    if not m1 or not m2 or (not _同(m1.group(2), m2.group(3))):
        return None
    mq = re.search('(?i)how many ([a-z]+) (?:does|do|will) [^?]*\\bneed\\b', 問)
    if not mq or not _同(mq.group(1), m2.group(1)) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    每 = Fraction(m2.group(2)) * Fraction(m2.group(4))
    v = math.ceil(Fraction(m1.group(1)) / 每)
    return _ok(Fraction(v), [f'每{m2.group(1)} {每}', f'⌈{m1.group(1)}÷{每}⌉＝{v}'])
import 規則語言 as _R
import 題文正規
_頻 = _R.值('週期·次數·字', '次')

def 一瓶多次花費(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\bcan ([a-z]+) [^.,]*? with (?:1|one|a) (bottle|tube|box|bag|can|jar|pack|container) of [a-z ]+? (\\d+) times\\b', 全)
    if not m1:
        return None
    m2 = re.search(f'\\b[Ee]ach {m1.group(2)} costs (\\d+(?:\\.\\d+)?)\\b', 全)
    m3 = re.search('\\b(' + _R.編譯('週期·次數·字') + '|\\d+ times) (?:a|per|every) (week|day|month)\\b for (\\d+) (weeks|days|months)\\b', 全)
    if not m2 or not m3 or (not m3.group(4).startswith(m3.group(2))):
        return None
    if not re.search('(?i)how much (?:money )?(?:does|will|did) [^?]* spend\\b', 問) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span(1), m3.span()]):
        return None
    f = _頻.get(m3.group(1)) or Fraction(m3.group(1).split()[0])
    次 = f * Fraction(m3.group(3))
    瓶 = math.ceil(次 / Fraction(m1.group(3)))
    v = 瓶 * _F(m2.group(1))
    return _ok(v, [f'用 {次} 次', f'⌈{次}÷{m1.group(3)}⌉＝{瓶} {m1.group(2)}', f'×{m2.group(1)}＝{v}'])

def 骰面合計(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search(f'\\b({_名}(?:, {_名})*,? and {_名}) (?:both|each|all) (?:brought|have|own|bought|got) (\\d+),? ([a-z]+|\\d+)-sided (?:dice|die)\\b', 全)
    if not m or not re.search('(?i)how many (?:total )?sides\\b', 問) or _數位(問):
        return None
    人 = len(re.findall(_名, m.group(1)))
    try:
        k = _數詞(m.group(3))
    except Exception:
        return None
    if not _全用(全, [m.span()]):
        return None
    v = 人 * Fraction(m.group(2)) * k
    return _ok(v, [f'{人} 人 × {m.group(2)} 顆 × {k} 面＝{v}'])

def 倍油耗行程(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(f"\\b({_名})'s car gets (\\d+(?:\\.\\d+)?) miles(?: per |/)gallon\\b", 全)
    m2 = re.search(f"\\b({_名})'s car gets ({_倍RX}) as many miles per gallon as ({_名})'s car\\b", 全)
    if not m1 or not m2 or m2.group(3) != m1.group(1):
        return None
    mq = re.search(f"(?i)how many gallons (?:does|will) ({_名})'s car (?:require|need|use) [^?]*?\\b(\\d+)-mile trip\\?", 問)
    if not mq or mq.group(1) != m2.group(1):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    mpg = _倍(m2.group(2)) * _F(m1.group(2))
    v = Fraction(mq.group(2)) / mpg
    return _ok(v, [f'{m2.group(1)} mpg＝{mpg}', f'{mq.group(2)}÷{mpg}＝{v}'])

def 工時反推(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\bspent (\\d+(?:\\.\\d+)?)(?: dollars)? to (?:fix|repair) ', 全)
    m2 = re.search('\\b(\\d+) parts? that cost (\\d+(?:\\.\\d+)?)(?: dollars)? each\\b', 全)
    m3 = re.search('\\blabor cost (\\d+(?:\\.\\d+)?)(?: dollars)? (?:a|an|per) (minute|hour)\\b', 全)
    mq = re.search('(?i)how many (hours|minutes) did [^?]* work\\?', 問)
    if not (m1 and m2 and m3 and mq) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    工錢 = _F(m1.group(1)) - Fraction(m2.group(1)) * _F(m2.group(2))
    if 工錢 <= 0:
        return None
    t = 工錢 / _F(m3.group(1))
    if m3.group(2) == 'minute' and mq.group(1) == 'hours':
        t /= 60
    elif m3.group(2) == 'hour' and mq.group(1) == 'minutes':
        t *= 60
    return _ok(t, [f'工錢 {工錢}', f'時間 {t} {mq.group(1)}'])

def 那量合併(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\b[Oo]ne ([a-z]+) needs (\\d+(?:\\.\\d+)?) ([a-z ]+?)(?: of [a-z ]+)?(?: to [a-z]+)?\\.', 全)
    m2 = re.search(f'\\b[Tt]he second ([a-z]+) needs ({_倍RX}) (?:of )?that amount\\b', 全)
    m3 = re.search('\\b[Tt]he third ([a-z]+) needs the same amount as both (?:of the )?other ([a-z]+) (?:put together|combined)\\b', 全)
    if not (m1 and m2 and m3) or not (_同(m1.group(1), m2.group(1)) and _同(m1.group(1), m3.group(1)) and _同(m1.group(1), m3.group(2))):
        return None
    mq = re.search('(?i)\\bfor all (\\d+) ([a-z]+)\\?', 問)
    if not mq or mq.group(1) != '3' or (not _同(mq.group(2), m1.group(1))):
        return None
    sp = [m1.span(), m2.span(), m3.span()]
    mn = re.search(f'\\b(3) [a-z ]*?{m1.group(1)}', 全)
    if mn:
        sp.append(mn.span(1))
    if not _全用(全, sp):
        return None
    a = _F(m1.group(2))
    b = _倍(m2.group(2)) * a
    v = a + b + (a + b)
    return _ok(v, [f'{a}＋{b}＋({a}＋{b})＝{v}'])

def 房牆其餘(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\bhas an? ([a-z]+|\\d+)-(?:bedroom|room) (?:house|apartment|building|home) with (\\d+) walls in each (?:room|bedroom)\\b', 全)
    m2 = re.search('\\bpaints (\\d+/\\d+|\\d+%) of the rooms (?:in the house )?([a-z]+) and paints the rest of the rooms (?:with )?([a-z]+)', 全)
    mq = re.search('(?i)how many walls [^?]*\\bpaint(?:ed)? ([a-z]+)\\?', 問)
    if not (m1 and m2 and mq) or _數位(問):
        return None
    try:
        房 = _數詞(m1.group(1))
    except Exception:
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    f = _倍(m2.group(1))
    if mq.group(1) == m2.group(2):
        房數 = 房 * f
    elif mq.group(1) == m2.group(3):
        房數 = 房 * (1 - f)
    else:
        return None
    v = 房數 * Fraction(m1.group(2))
    if not _整正(v) or 房數.denominator != 1:
        return None
    return _ok(v, [f'房 {房}', f'{房數} 間 × {m1.group(2)}＝{v}'])

def 倍分組計價(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\b(?:have|has|invited|expects?) (\\d+) (guests|people|students|customers|kids|children)\\b', 全)
    m2 = re.search(f'\\b({_倍RX}) as many ([a-z]+) want ([a-z]+) as ([a-z]+)\\b', 全)
    if not m1 or not m2 or (not _同(m1.group(2), m2.group(2))):
        return None
    A_, B_ = (m2.group(3), m2.group(4))
    m3 = re.search(f'\\b[Ee]ach {A_}(?: [a-z]+)? costs (\\d+(?:\\.\\d+)?) and each {B_}(?: [a-z]+)? costs (\\d+(?:\\.\\d+)?)\\b', 全)
    if not m3 or not re.search('(?i)\\btotal [a-z ]*(?:budget|cost)\\b', 問) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    k = _倍(m2.group(1))
    b = Fraction(m1.group(1)) / (k + 1)
    a = k * b
    if a.denominator != 1 or b.denominator != 1:
        return None
    v = a * _F(m3.group(1)) + b * _F(m3.group(2))
    return _ok(v, [f'{B_} {b}、{A_} {a}', f'{a}×{m3.group(1)}＋{b}×{m3.group(2)}＝{v}'])

def 配方乘份數(q):
    全, 問 = _拆2(q)
    if not 全 or 'centerpiece' not in 全:
        return None
    m1 = re.search(f'\\bEach (?:arrangement|centerpiece|bouquet|basket) needs (?:to have )?((?:\\d+ [a-z]+, ?)+(?:\\d+ [a-z]+,? )?and (?:{_倍RX} as many [a-z]+|\\d+ [a-z]+))\\.', 全)
    m2 = re.search('\\b(?:will have|has|have) (\\d+) tables\\b', 全)
    if not m1 or not m2 or (not re.search('(?i)how many flowers\\b[^?]*\\bin total\\b', 問)) or _數位(問):
        return None
    項 = []
    for m in re.finditer(f'(?:({_倍RX}) as many ([a-z]+)|(\\d+) ([a-z]+))', m1.group(1)):
        if m.group(1):
            if not 項:
                return None
            項.append(_倍(m.group(1)) * 項[-1])
        else:
            項.append(Fraction(m.group(3)))
    if len(項) < 3 or not _全用(全, [m1.span(), m2.span()]):
        return None
    每 = sum(項)
    v = 每 * Fraction(m2.group(1))
    return _ok(v, ['每份 ' + '＋'.join(map(str, 項)) + f'＝{每}', f'×{m2.group(1)}＝{v}'])

def 分組離開剩(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\b(?:a total of|total of) (\\d+) ([a-z]+)\\b', 全)
    m2 = re.search('\\b(\\d+/\\d+|\\d+%) of the ([a-z]+) are ([a-z]+), (\\d+) are ([a-z]+),? and the rest are ([a-z]+)\\b', 全)
    if not m1 or not m2 or (not _同(m1.group(2), m2.group(2))):
        return None
    N = Fraction(m1.group(1))
    組 = {m2.group(3): _倍(m2.group(1)) * N, m2.group(5): Fraction(m2.group(4))}
    組[m2.group(6)] = N - sum(組.values())
    if 組[m2.group(6)] <= 0:
        return None
    m3 = re.search('\\b(?:(\\d+/\\d+|\\d+%) of the ([a-z]+)|(\\d+) ([a-z]+)) and (?:(\\d+/\\d+|\\d+%) of the ([a-z]+)|(\\d+) ([a-z]+)) left\\b', 全)
    if not m3 or not re.search('(?i)how many (?:people|guests|of them) stayed\\b', 問) or _數位(問):
        return None
    走 = Fraction(0)
    for f, g, n, g2 in ((m3.group(1), m3.group(2), m3.group(3), m3.group(4)), (m3.group(5), m3.group(6), m3.group(7), m3.group(8))):
        名 = g or g2
        if 名 not in 組:
            return None
        走 += _倍(f) * 組[名] if f else Fraction(n)
    if not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    v = N - 走
    if not _整正(v) or not all((x.denominator == 1 for x in 組.values())):
        return None
    return _ok(v, [f'分組 {組}', f'離開 {走}', f'留 {v}'])

def 產量百分比(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\bhas (\\d+) ([a-z]+) and (\\d+) ([a-z]+)\\b', 全)
    if not m1:
        return None
    A_, B_ = (m1.group(2), m1.group(4))
    m2 = re.search(f'\\b[Tt]he {A_} have (\\d+) ([a-z]+) per (plant|tree|bush|flower) and the {B_} have (\\d+) ([a-z]+) per \\3\\b', 全)
    if not m2 or m2.group(2) != m2.group(5):
        return None
    mq = re.search(f'(?i)what percent(?:age)? of [^?]*\\b{m2.group(2)} comes? from the ([a-z]+)\\?', 問)
    if not mq or mq.group(1) not in (A_, B_) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    a = Fraction(m1.group(1)) * Fraction(m2.group(1))
    b = Fraction(m1.group(3)) * Fraction(m2.group(4))
    v = (a if mq.group(1) == A_ else b) / (a + b) * 100
    return _ok(v, [f'{A_} {a}、{B_} {b}', f'占 {v}%'])

def 性質再分數(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search(f'\\bIn an? [a-z]+ of (\\d+) ([a-z]+), ({_N}%?) (?:have|are) [^.,]*? and ({_N}%?) of these are\\b', 全)
    if not m or not re.search(f'(?i)how many {m.group(2)}\\b[^?]*\\bboth\\b', 問):
        return None
    if not _全用(全, [m.span()]):
        return None
    v = Fraction(m.group(1)) * _倍(m.group(3)) * _倍(m.group(4))
    if not _整正(v):
        return None
    return _ok(v, [f'{m.group(1)}×{m.group(3)}×{m.group(4)}＝{v}'])

def 三類其餘(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.match('(\\d+) ([a-z]+), ([a-z]+),? and ([a-z]+) were (?:picked|bought|collected|found|sold|caught) in total\\b', 全)
    if not m1:
        return None
    類 = [m1.group(2), m1.group(3), m1.group(4)]
    分 = {}
    sp = [m1.span()]
    for m in re.finditer(f'\\b({_N}%?) of (?:all )?the [a-z]+ (?:had been|were) ([a-z]+)\\b', 全):
        if m.group(2) not in 類 or m.group(2) in 分:
            return None
        分[m.group(2)] = _倍(m.group(1))
        sp.append(m.span())
    mq = re.search('(?i)how many (?:of them )?were ([a-z]+)\\?', 問)
    if len(分) != 2 or not mq or mq.group(1) not in 類 or (mq.group(1) in 分) or (not _全用(全, sp)):
        return None
    v = Fraction(m1.group(1)) * (1 - sum(分.values()))
    if not _整正(v):
        return None
    return _ok(v, [f"{m1.group(1)}×(1−{'−'.join(map(str, 分.values()))})＝{v}"])

def 附帶倍量每時(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\bspends (\\d+) hours\\b', 全)
    m2 = re.search('\\bfinds an? [a-z ]+? with (\\d+) ([a-z]+)(?: ([a-z]+))?', 全)
    m3 = re.search(f'\\balso finds (\\d+) [a-z ]*?(?:bags|chests|boxes|pouches) that have ({_倍RX}) as much ([a-z]+) each\\b', 全)
    if not (m1 and m2 and m3):
        return None
    X = m3.group(3)
    if X not in (m2.group(2), m2.group(3)):
        return None
    if not re.search(f'(?i)how much {X} does [^?]* find per hour\\?', 問) or not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    主 = Fraction(m2.group(1))
    v = (主 + Fraction(m3.group(1)) * _倍(m3.group(2)) * 主) / Fraction(m1.group(1))
    return _ok(v, [f'總 {主}＋{m3.group(1)}×{_倍(m3.group(2))}×{主}', f'÷{m1.group(1)}＝{v}'])

def 袋當幾袋(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(f"\\bEach of (?:her|his) ([a-z]+) has as many ([a-z]+) as (\\d+) of ({_名})'s ([a-z]+)\\b", 全)
    if not m1 or not _同(m1.group(1), m1.group(5)):
        return None
    m2 = re.search(f"\\b{m1.group(4)}'s {m1.group(5)} (?:have|hold|contain) (\\d+) ([a-z]+) each\\b", 全)
    m3 = re.search(f'\\b{_名} has (\\d+) ([a-z]+) in total\\b', 全)
    if not m2 or not m3 or (not _同(m2.group(2), m1.group(2))) or (not _同(m3.group(2), m1.group(2))):
        return None
    mq = re.search('(?i)how many ([a-z]+)\\b[^?]*\\bdoes (?:she|he|[A-Z][a-z]+) have\\?', 問)
    if not mq or not _同(mq.group(1), m1.group(1)) or (not _全用(全, [m1.span(), m2.span(), m3.span()])):
        return None
    每 = Fraction(m1.group(3)) * Fraction(m2.group(1))
    v = Fraction(m3.group(1)) / 每
    if not _整正(v):
        return None
    return _ok(v, [f'每袋 {每}', f'{m3.group(1)}÷{每}＝{v}'])

def 分配其餘比較(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    有 = {}
    sp = []
    for m in re.finditer(f'\\b({_名}) (?:took|had|left with|brought|has) (\\d+)(?: [a-z]+)?', 全):
        if m.group(1) in 有:
            return None
        有[m.group(1)] = Fraction(m.group(2))
        sp.append(m.span())
    m1 = re.search('\\b(?:bought|got|buys) an? (?:packet|bag|box|pack) of (\\d+) ([a-z]+)\\b', 全)
    m2 = re.search(f'\\bgave (\\d+) ([a-z]+ )?to ({_名}), (\\d+) to ({_名}),? and the rest to ({_名})\\b', 全)
    if not m1 or not m2 or len(有) < 3:
        return None
    mq = re.search(f'(?i)how many more ([a-z]+) does ({_名}) (?:now )?have than ({_名})(?: now)?\\?', 問)
    if not mq or not _同(mq.group(1), m1.group(2)):
        return None
    a, b, c = (m2.group(3), m2.group(5), m2.group(6))
    if not {a, b, c} <= set(有) or not _全用(全, sp + [m1.span(), m2.span()]):
        return None
    餘 = Fraction(m1.group(1)) - Fraction(m2.group(1)) - Fraction(m2.group(4))
    if 餘 < 0:
        return None
    新 = dict(有)
    新[a] += Fraction(m2.group(1))
    新[b] += Fraction(m2.group(4))
    新[c] += 餘
    if mq.group(2) not in 新 or mq.group(3) not in 新:
        return None
    v = 新[mq.group(2)] - 新[mq.group(3)]
    if v <= 0:
        return None
    return _ok(v, [f'其餘 {餘}', f'現在 {新}', f'差 {v}'])

def 排容都不(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search('\\bOut of (?:her|his|their|the) (\\d+) ([a-z]+), (\\d+) (need|like|have|want|play|speak|own|take) ([a-z]+)\\b[^,]*, (\\d+) \\4 ([a-z]+)\\b[^,]*,? and (\\d+) [a-z ]*?\\b\\4 [a-z ]*?\\bboth ([a-z]+) and ([a-z]+)\\b', 全)
    if not m or {m.group(9), m.group(10)} != {m.group(5), m.group(7)}:
        return None
    mq = re.search('(?i)\\bneither ([a-z]+) nor ([a-z]+)\\?', 問)
    if not mq or {mq.group(1), mq.group(2)} != {m.group(5), m.group(7)} or (not _全用(全, [m.span()])):
        return None
    a, b, c = (Fraction(m.group(3)), Fraction(m.group(6)), Fraction(m.group(8)))
    if c > min(a, b):
        return None
    v = Fraction(m.group(1)) - (a + b - c)
    if v < 0:
        return None
    return _ok(v, [f'聯集 {a}＋{b}−{c}', f'都不 {v}'])

def 兩人合加差(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(f'\\b({_名}) has (\\d+) (?:[a-z]+ )?([a-z]+)\\b', 全)
    m2 = re.search(f'\\b({_名}),? has (\\d+) ([a-z]+)(?: too| as well)?\\.', 全[m1.end():]) if m1 else None
    m3 = re.search(f"\\b(?:{_名}'s [a-z ]+?|{_名}) has (\\d+) (more|fewer|less) ([a-z]+) than ({_名}) and ({_名})(?: combined| together)?\\.", 全)
    if not (m1 and m2 and m3) or m2.group(1) == m1.group(1):
        return None
    if {m3.group(4), m3.group(5)} != {m1.group(1), m2.group(1)} or not (_同(m1.group(3), m2.group(3)) and _同(m2.group(3), m3.group(3))):
        return None
    mq = re.search('(?i)how many ([a-z]+) do the (3|three) of them have(?: altogether| in total| together)?\\?', 問)
    if not mq or not _同(mq.group(1), m3.group(3)):
        return None
    o = m1.end()
    if not _全用(全, [m1.span(), (o + m2.start(), o + m2.end()), m3.span()]):
        return None
    a, b = (Fraction(m1.group(2)), Fraction(m2.group(2)))
    c = a + b + (Fraction(m3.group(1)) if m3.group(2) == 'more' else -Fraction(m3.group(1)))
    if c <= 0:
        return None
    v = a + b + c
    return _ok(v, [f"第三人 {a}＋{b}{('+' if m3.group(2) == 'more' else '−')}{m3.group(1)}＝{c}", f'合計 {v}'])

def 雙數單隻(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search(f'\\bhas (\\d+) pairs of ([a-z]+), (\\d+) (more|fewer|less) pairs of ([a-z]+) than ([a-z]+), and a number of pairs of ([a-z]+) equal to ({_倍RX}) the combined number of ([a-z]+) and ([a-z]+)\\b', 全)
    if not m or m.group(6) != m.group(2) or {m.group(9), m.group(10)} != {m.group(2), m.group(5)}:
        return None
    if not re.search('(?i)how many (?:shoes|socks|gloves)\\b[^?]*\\b(?:individual|single|not pairs)\\b', 問) or not _全用(全, [m.span()]):
        return None
    a = Fraction(m.group(1))
    b = a + (Fraction(m.group(3)) if m.group(4) == 'more' else -Fraction(m.group(3)))
    c = _倍(m.group(8)) * (a + b)
    if b <= 0:
        return None
    v = 2 * (a + b + c)
    return _ok(v, [f'雙 {a}＋{b}＋{c}', f'×2＝{v}'])

def 同時段倍鏈(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(f'\\b({_名}) ([a-z]+) (\\d+) ([a-z]+) in (\\d+) (minutes|hours|seconds)\\b', 全)
    if not m1:
        return None
    X = m1.group(4)
    m2 = re.search(f'\\b(?:Her|His) (younger|older) (sister|brother) can [a-z]+ ({_倍RX}) as many {X} as {m1.group(1)} in the same time(?: frame| period)?\\b', 全)
    m3 = re.search(f"\\b({_名}) can [a-z]+ ({_倍RX}) the number of {X} as the (?:youngest|oldest|younger|older) {(m2.group(2) if m2 else 'x')}\\b", 全)
    if not m2 or not m3:
        return None
    mq = re.search(f'(?i)how many {X} can ({_名}) [a-z]+\\?', 問)
    if not mq or mq.group(1) != m3.group(1) or (not _全用(全, [m1.span(), m2.span(), m3.span()])):
        return None
    b = _倍(m2.group(3)) * Fraction(m1.group(3))
    v = _倍(m3.group(2)) * b
    if not _整正(v):
        return None
    return _ok(v, [f'手足 {b}', f'{m3.group(1)}＝{v}'])

def 總數扣兩人(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.match(f'({_名}), ({_名}),? and ({_名}) (?:are|were) ', 全)
    if not m0:
        return None
    三 = {m0.group(1), m0.group(2), m0.group(3)}
    m1 = re.search(f'\\b({_名}) has (\\d+) (?:([a-z]+) )?(less|fewer) (?:([a-z]+) )?than the total (?:amount|number) of ([a-z]+) which is (\\d+)\\b', 全)
    m2 = re.search(f'\\b({_名}) has (\\d+) (?:([a-z]+) )?(more|less|fewer) (?:([a-z]+) )?than ({_名})\\b', 全)
    if not m1 or not m2 or m2.group(6) != m1.group(1) or (not {m1.group(1), m2.group(1)} < 三) or (m1.group(1) == m2.group(1)):
        return None
    X = m1.group(6)
    mq = re.search(f'(?i)how many ([a-z]+) does ({_名}) have\\?', 問)
    if not mq or not _同(mq.group(1), X) or mq.group(2) not in 三 - {m1.group(1), m2.group(1)} or (not _全用(全, [m1.span(), m2.span()])):
        return None
    T = Fraction(m1.group(7))
    b = T - Fraction(m1.group(2))
    a = b + (Fraction(m2.group(2)) if m2.group(4) == 'more' else -Fraction(m2.group(2)))
    v = T - a - b
    if v <= 0:
        return None
    return _ok(v, [f'{m1.group(1)} {b}', f'{m2.group(1)} {a}', f'{mq.group(2)}＝{T}−{a}−{b}＝{v}'])

def 兩段每日顆數(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\btakes (\\d+) ([a-z]+) and (\\d+) ([a-z]+) ([a-z]+) every day for the first (\\d+) weeks\\b', 全)
    m2 = re.search(f'\\b[Ff]or the last (\\d+) weeks\\b[^.]*?\\b({m1.group(4)}) ({m1.group(5)})\\b[^.]*?\\bonly takes (one|\\d+) per day\\b', 全) if m1 else None
    if not m1 or not m2 or (not re.search('(?i)how many pills\\b[^?]*\\bmonth\\?', 問)):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    a, b = (Fraction(m1.group(1)), Fraction(m1.group(3)))
    c = Fraction(1) if m2.group(4) == 'one' else Fraction(m2.group(4))
    v = 7 * Fraction(m1.group(6)) * (a + b) + 7 * Fraction(m2.group(1)) * (a + c)
    return _ok(v, [f'前段 {7 * Fraction(m1.group(6))}×{a + b}', f'後段 {7 * Fraction(m2.group(1))}×{a + c}', f'＝{v}'])

def 序數鏈剩給末(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.search('\\bserves (\\d+) ([a-z]+)\\b', 全)
    mt = re.search('\\bholds (\\d+) ([a-z]+)\\b', 全)
    m1 = re.search('\\b(?:[Oo]ne|[Tt]he first) ([a-z]+) uses (\\d+) ([a-z]+)\\b', 全)
    if not (m0 and mt and m1) or not _同(m0.group(2), m1.group(1)) or (not _同(mt.group(2), m1.group(3))):
        return None
    G, X = (m1.group(1), mt.group(2))
    值 = {1: Fraction(m1.group(2))}
    sp = [m0.span(), mt.span(), m1.span()]
    for m in re.finditer(f'\\bthe (second|third|fourth|fifth) {G} uses (?:({_倍RX}) as many {X}(?: of [a-z]+)? as the (first|second|third|fourth) {G}|(\\d+) (more|fewer|less) {X}(?: of [a-z]+)? than the (first|second|third|fourth) {G})', 全):
        k = _序[m.group(1)]
        if m.group(2):
            r = _序[m.group(3)]
            if r not in 值:
                return None
            值[k] = _倍(m.group(2)) * 值[r]
        else:
            r = _序[m.group(6)]
            if r not in 值:
                return None
            值[k] = 值[r] + (Fraction(m.group(4)) if m.group(5) == 'more' else -Fraction(m.group(4)))
        sp.append(m.span())
    n = Fraction(m0.group(1))
    mq = re.search(f'(?i)how many {X} are left for the (second|third|fourth|fifth|sixth) {G}\\?', 問)
    if not mq or _序[mq.group(1)] != n or len(值) != n - 1 or (sorted(值) != list(range(1, int(n)))) or (not _全用(全, sp)):
        return None
    v = Fraction(mt.group(1)) - sum(值.values())
    if v < 0:
        return None
    return _ok(v, [f'前 {int(n) - 1} 個 {sum(值.values())}', f'剩 {v}'])

def 兩類件用量(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search('\\b([A-Z]?[a-z]+) ([a-z]+) take (\\d+) ([a-z]+)(?: of [a-z]+)? and ([a-z]+) \\2 take (\\d+) \\4\\b', 全)
    if not m1:
        return None
    A_, X, B_ = (m1.group(1).lower(), m1.group(2), m1.group(5))
    m2 = re.search(f'\\bmade ({_倍RX}) as many ([a-z]+) {X} as ([a-z]+) {X}\\b', 全)
    m3 = re.search(f'\\bused (\\d+) {m1.group(4)}(?: of [a-z]+)? for ([a-z]+) {X}\\b', 全)
    if not m2 or not m3 or {m2.group(2), m2.group(3)} != {A_, B_}:
        return None
    if not re.search(f'(?i)how many {m1.group(4)}\\b[^?]*\\ball the {X}\\?', 問) or not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    每 = {A_: Fraction(m1.group(3)), B_: Fraction(m1.group(6))}
    已 = m3.group(2)
    if 已 not in 每:
        return None
    件 = {已: Fraction(m3.group(1)) / 每[已]}
    k = _倍(m2.group(1))
    多, 少 = (m2.group(2), m2.group(3))
    if 已 == 多:
        件[少] = 件[多] / k
    else:
        件[多] = 件[少] * k
    if any((x.denominator != 1 or x <= 0 for x in 件.values())):
        return None
    v = sum((件[x] * 每[x] for x in 件))
    return _ok(v, [f'件數 {件}', f'用量 {v}'])

def 同額反推單價(q):
    全, 問 = _拆2(q)
    if not 全 or not re.search('\\b[Tt]hey spent the same amount\\b', 全):
        return None
    mA = re.search(f'\\b({_名}) bought ((?:(?:an?|\\d+) [a-z ]+? (?:for|at) \\d+(?:\\.\\d+)?(?: each)?(?:,? and |, )?)+)\\.', 全)
    mB = re.search(f'\\b({_名}) bought ((?:(?:an?|\\d+) [a-z ]+? (?:for|at) \\d+(?:\\.\\d+)?(?: each)?(?:,? and |, )?)+)(?:and )?(\\d+) ([a-z ]+?)\\.', 全)
    if not mA or not mB or mA.group(1) == mB.group(1):
        return None

    def 帳(s):
        tot = Fraction(0)
        for m in re.finditer('(an?|\\d+) [a-z ]+? (?:for|at) (\\d+(?:\\.\\d+)?)( each)?', s):
            n = Fraction(1) if m.group(1) in ('a', 'an') else Fraction(m.group(1))
            tot += (n if m.group(3) else 1) * _F(m.group(2))
        return tot
    a, b = (帳(mA.group(2)), 帳(mB.group(2)))
    mq = re.search('(?i)how much did (?:one|each|a) ([a-z ]+?) cost\\?', 問)
    if not mq or mq.group(1).split()[0] not in mB.group(4) or (not _全用(全, [mA.span(), mB.span()])):
        return None
    v = (a - b) / Fraction(mB.group(3))
    if v <= 0:
        return None
    return _ok(v, [f'{mA.group(1)} {a}', f'({a}−{b})÷{mB.group(3)}＝{v}'])

def 兩期增幅百分比(q):
    全, 問 = _拆2(q)
    if not 全 or not re.search('(?i)\\bpercent(?:age)? increase\\b', 問):
        return None
    m1 = re.search('\\b(?:During|during|In|in) (?:the )?([a-z ]+?), (?:her|his) ([a-z]+) was (\\d+(?:\\.\\d+)?) more than (\\d+(?:\\.\\d+)?)\\b', 全)
    m2 = re.search(f'\\b(?:during|in|During|In) (?:her |his |the )?[a-z ]+?, (?:her|his) ([a-z]+) was (\\d+(?:\\.\\d+)?) more than ({_倍RX}) (?:her|his) ([a-z ]+?) ({m1.group(2)})\\b', 全) if m1 else None
    if not m1 or not m2 or m2.group(1) != m1.group(2) or (m2.group(5) != m1.group(2)) or (m2.group(4).strip() not in m1.group(1)):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    a = _F(m1.group(3)) + _F(m1.group(4))
    b = _F(m2.group(2)) + _倍(m2.group(3)) * a
    v = (b - a) / a * 100
    if v <= 0:
        return None
    return _ok(v, [f'前 {a}', f'後 {b}', f'增 {v}%'])
_倍詞RX = f'(?:twice|thrice|double|triple|{_N} times)'

def 倍數單步59(q):
    全, 問 = _拆2(q)
    if not 全 or _數位(問):
        return None
    數 = _數位(全)
    if not 2 <= len(數) <= 3:
        return None
    型 = [(f'\\bha(?:s|ve) ({_N}) ([a-z]+) of ([a-z]+)\\b', f'\\bhaving ({_倍詞RX}) the (?:length|amount|number|weight|size) of what (?:he|she|they|it) (?:already )?ha(?:s|ve)\\b', '(?i)\\bhow (?:long|much|many)\\b'), (f'\\bha(?:s|ve) ({_N}) (?!times\\b)([a-z]+(?: [a-z]+)?)\\b', f'\\bha(?:s|ve) ({_倍詞RX}) more than that\\b', '(?i)\\bhow many\\b'), (f'\\boriginal price of \\$?({_N})\\b', f'\\bpay ({_倍詞RX}) the original price\\b', '(?i)\\bhow much\\b'), (f'\\busually takes (?:[A-Z][a-z]+|him|her|them) ({_N}) (hours|minutes|days|seconds)\\b', f'\\btook ({_倍詞RX}) longer than (?:the )?usual\\b', '(?i)\\bhow (?:many (?:hours|minutes|days|seconds)|long)\\b')]
    for 基RX, 倍RX, 問RX in 型:
        mb = list(re.finditer(基RX, 全))
        mk = list(re.finditer(倍RX, 全))
        if len(mb) == 1 and len(mk) == 1 and re.search(問RX, 問):
            sp = [mb[0].span(1), mk[0].span(1)]
            if 'usually' in 基RX:
                尾 = re.match('[^.]*', 全[mb[0].end():])
                sp.append((mb[0].end(), mb[0].end() + 尾.end()))
            elif len(數) != 2:
                continue
            if not _全用(全, sp):
                continue
            k = _倍(mk[0].group(1))
            if k <= 1:
                return None
            v = k * _F(mb[0].group(1))
            return _ok(v, [f'基準 {mb[0].group(1)}', f'×{k}＝{v}'])
    return None
_除外RX = '(?i)\\b(?:more|less|fewer|left|remain\\w*|than|each|every|per|times|twice|double|half|out of|difference|gave|give|gives|spent|spend|change|ate|lost|away|took|cost|costs|price|already|needs?|needed|minutes?|hours?|days?|weeks?|percent|equally|share|divide\\w*|missed|first|second|third|new|old|large|mini|small|big|total|uses?|used|long|meters?|miles?|feet|inches|cubes|years?|friends|coops?|boxes)\\b|[%/$]|\\d\\.\\d'

def 背景相加(q):
    全, 問 = _拆2(q)
    if not 全 or _數位(問) or re.search(_除外RX, q):
        return None
    mq = re.search('(?i)^how many ([a-z]+(?: [a-z]+)?) (?:did|were|was|do|are|does|will|would|have|has)\\b(.*)\\?$', 問)
    if not mq:
        return None
    合 = re.search('(?i)\\b(?:they|both|in total|in all|altogether|together|combined)\\b', mq.group(2))
    if not 合 or ' ' in mq.group(1):
        return None
    if os.environ.get('A1六十二') != '0':
        if re.search('(?i)\\b(?:gave|gives|gifted|gifts|donated|donates|sold|sells|lost|loses|spent|spends|ate|eats|used|uses|threw|lent|sent|handed|contributed|traded|shared)\\b', 全):
            return None
        mk = re.search('\\b([A-Z][a-z]+) and (?:his|her|their) (?:brother|sister|friend|mother|father|mom|dad|cousin|son|daughter|wife|husband|family|parents|friends)\\b', q)
        if mk:
            數句名 = {w for s in 題文正規.切句(q, '舊') if re.search('\\d', s) for w in re.findall('\\b[A-Z][a-z]+\\b', s)}
            數句名 -= {'The', 'A', 'An', 'If', 'How', 'After', 'When', 'Then', 'There', 'He', 'She', 'They', 'It', 'On', 'In', 'At', 'During'}
            if 數句名 - {mk.group(1)}:
                return None
    if os.environ.get('A1七五') != '0' and '--不要A1七五狀態不加' not in sys.argv:
        _代 = {'he', 'she', 'they', 'it'}
        主們 = [x for x in re.findall('\\b([A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t) (?:had|has|have|owned|owns)\\b', 全)]
        真名 = {x for x in 主們 if x.lower() not in _代}
        if len(主們) >= 2 and len(真名) <= 1:
            return None
    X = mq.group(1).split()
    數 = _數位(全)
    if len(數) != 2:
        return None
    if _句成.子集描述句(全):
        return None
    同, vs = (0, [])
    for m in 數:
        後 = 全[m.end():m.end() + 40]
        mw = re.match(' (?:(?:different|more|other|kinds of|pieces of|packs of|species of|sets of) )?([a-z]+)(?: ([a-z]+))?', 後)
        if not mw or re.match(' (?:and|while|but|on|in|at|from|to|for|this|that|the|so)\\b', 後) or re.match('[.,;!?]', 後 or '.'):
            vs.append(_F(m.group(0)))
            continue
        詞 = [w for w in (mw.group(1), mw.group(2)) if w]
        if any((_同(w, X[-1]) or _同(w, X[0]) for w in 詞)) or (len(X) == 2 and ' '.join(詞) == ' '.join(X)):
            同 += 1
            vs.append(_F(m.group(0)))
            continue
        return None
    if 同 == 0:
        return None
    v = sum(vs)
    return _ok(v, ['＋'.join(map(str, vs)) + f'＝{v}'])

def 平分每份59(q):
    全, 問 = _拆2(q)
    if not 全 or not re.search('(?i)\\b(?:equal|equally|same number|same amount)\\b', q):
        return None
    if os.environ.get('讀英文十五假設相等', '1') != '0' and (re.search('(?i)\\b(?:if|suppose|supposing|when)\\b[^.?!]*\\b(?:will|would|could|then)\\b[^.?!]*\\b(?:equal|same number|same amount|as many)\\b', q) or re.search('\\b(?:[Tt]hey|[Bb]oth(?: [a-z]+)?|[Tt]he two(?: [a-z]+)?|[A-Z][a-z]+)\\b(?: (?:will|would|now|then))* ha(?:ve|s|d) (?:the same number|the same amount|equal (?:numbers?|amounts?)|as many)\\b', q)):
        return None
    if not re.search('(?i)\\bhow (?:many|much)\\b.*\\beach\\b', 問) and (not re.search('(?i)\\bhow many\\b[^?]*\\b(?:did|does|will) [A-Z][a-z]+ (?:eat|get|have|receive)\\?', 問)):
        return None
    if _數位(問) and (not re.search('(?i)\\beach of the (\\d+)\\b', 問)):
        return None
    數 = _數位(全) + [m for m in _數位(問)]
    if re.search('(?i)\\b(?:more|less|fewer|left|remain\\w*|rest|remainder|than|times|twice|half|percent|kept|keep|lost|gave away|ate|already|(?:milli|centi|kilo)\\w+|L|kg|g|ml)\\b|%', q):
        return None
    vs = [_F(m.group(0)) for m in 數]
    if len(vs) == 1:
        ml = re.search(f'\\b(?:to|among|between) ({_名}), (herself|himself|{_名}),? and (?:her|his) ([a-z]+)\\b', 全)
        if not ml:
            return None
        vs.append(Fraction(3))
    if len(set(vs)) == 1 and len(vs) == 2:
        return None
    if len(vs) != 2:
        return None
    T, M = (max(vs), min(vs))
    自 = re.search('(?i)\\b(?:between|among|amongst|with) (?:herself|himself|themselves|myself|yourself) and (?:her|his|their|my|your) ([a-z]+)\\b|\\b(?:between|among|amongst|to) (?:her|his|their|my|your) ([a-z]+) and (?:herself|himself|themselves|myself|yourself)\\b', q) if 自己算一份開() else None
    if 自:
        群 = 自.group(1) or 自.group(2)
        mN = [m for m in 數 if any((_同(w, 群) for w in re.findall('[a-z]+', q[m.end():m.end() + 30].lower())[:2]))]
        if len(mN) != 1:
            return None
        M = _F(mN[0].group(0)) + 1
        T = next((x for x in vs if x != M - 1)) if len(set(vs)) == 2 else None
        if T is None:
            return None
    v = T / M
    if not _整正(v) or M <= 1:
        return None
    return _ok(v, [f'{T}÷{M}＝{v}'])

def 容器件數59(q):
    全, 問 = _拆2(q)
    if not 全 or (_數位(問) and len(_數位(問)) != 1):
        return None
    mq = re.search('(?i)^how many ([a-z]+(?: [a-z]+)?) (?:does|do|will|can|were|was|did|are|would)\\b', 問)
    if not mq:
        return None
    C = mq.group(1).split()[-1]
    數 = _數位(全) + _數位(問)
    if len(數) != 2 or re.search('(?i)\\b(?:more|less|fewer|left|remain\\w*|than|times|twice|half|percent|each of|already|gave away|lost)\\b|%', q):
        return None
    容 = re.search(f"(?i)\\b(?:{C}|[a-z]+) (?:which |that )?(?:can|could) (?:contain|hold|fit)(?: around| only| up to)? ({_N})\\b|\\b({_N}) (?:pieces of )?[a-z ]*?(?:is|are) in each {C}\\b|\\beach {re.escape(C[:-1] if C.endswith('s') else C)} needs ({_N})\\b|\\bplace ({_N}) [a-z ]+? on an? {re.escape(C[:-1] if C.endswith('s') else C)} at a time\\b|\\bwanted to have ({_N}) of [a-z ]+ in each\\b", q)
    if not 容 or not re.search(f"(?i)\\b{re.escape(C[:-1] if C.endswith('s') else C)}", 全):
        return None
    k = _F(next((g for g in 容.groups() if g)))
    vs = [_F(m.group(0)) for m in 數]
    if vs.count(k) != 1 and (not vs[0] == vs[1] == k):
        return None
    T = vs[0] if vs[1] == k else vs[1]
    v = T / k
    if not _整正(v) or k <= 1:
        return None
    return _ok(v, [f'{T}÷{k}＝{v}'])

def 每單位乘數59(q):
    全, 問 = _拆2(q)
    if not 全 or (_數位(問) and len(_數位(問)) != 1):
        return None
    if re.search('(?i)\\b(?:each|every|per|left|more|less|than|average|remain\\w*|spent|change|half|twice|times|percent)\\b', 問) or not re.search('(?i)^(?:how many|how much|what is the total)\\b', 問):
        return None
    if re.search('(?i)\\b(?:more|less|fewer|left|remain\\w*|than|twice|half|percent|already|equally|divided|shared?|gave|lost|spent)\\b|%', 全):
        return None
    數 = _數位(全) + _數位(問)
    if len(數) != 2:
        return None
    全問 = 全 + ' ' + 問
    率 = re.search(f'\\b({_N})\\b[^.?]*?\\b(?:for every|for each|per|in each|in one|every|each) ([a-z]+)\\b', 全問) or re.search(f'\\b(?:[Ee]very|[Ee]ach) ([a-z]+) (?:has|had|have|contains?|holds?|having)\\b[^.?]*?\\b({_N})\\b', 全問)
    if not 率:
        return None
    if 率.re.pattern.startswith('\\b(?:[Ee]very'):
        Y, n = (率.group(1), 率.group(2))
    else:
        n, Y = (率.group(1), 率.group(2))
    m = [x for x in 數 if x.group(0) != n or x.start() not in (率.start(1), 率.start(2))]
    其 = [x for x in 數 if not 率.start() <= x.start() < 率.end()]
    if len(其) != 1:
        return None
    後 = re.match(' ([a-z]+)(?: ([a-z]+))?', 全問[其[0].end():])
    if not 後 or not any((_同(w, Y) for w in 後.groups() if w)):
        return None
    mq = re.match('(?i)how many ([a-z]+)(?: ([a-z]+))?', 問)
    if mq and any((_同(w, Y) for w in mq.groups() if w)):
        return None
    if mq:
        nm = next((x for x in 數 if x.group(0) == n and 率.start() <= x.start() < 率.end()), None)
        物 = re.match(' (?:(?:kg|kilograms?|pieces?|pounds?|liters?|grams?|different|more) (?:of )?)?([a-z]+)(?: ([a-z]+))?', 全問[nm.end():]) if nm else None
        停 = {'in', 'on', 'at', 'of', 'to', 'for', 'each', 'every', 'per', 'and', 'the', 'a', 'an', 'it', 'them', 'there', 'are', 'is', 'how', 'many', 'much', 'all', 'total'}
        問詞 = [w for w in re.findall('[a-z]+', 問.lower()) if w not in 停]
        if not 物 or not any((x and x not in 停 and _同(w, x) for x in (物.group(1), 物.group(2)) for w in 問詞)):
            return None
    v = _F(n) * _F(其[0].group(0))
    if 買一送一開() and re.search('(?i)\\b(?:buy (?:one|1),? get (?:one|1)(?: for)? free|bogo)\\b', q):
        if not re.search('(?i)\\b(?:pay|paid|pays|cost|costs|spend|spent|spends)\\b', 問):
            return None
        v = v / 2
        方 = _率比較方向(全, 問) if 比較方向傳所求開() else None
        if 方 is not None:
            return None
        return _ok(v, [f'率 {n} / {Y}', f'×{其[0].group(0)}＝{v * 2}', f'買一送一：付一半 ＝ {v}'])
    方 = _率比較方向(全, 問) if 比較方向傳所求開() else None
    if 方 == '拒':
        return None
    return _ok(v, [f'率 {n} / {Y}' + (f'（{方}）' if 方 else ''), f'×{其[0].group(0)}＝{v}'])

def 自己算一份開():
    return os.environ.get('自己算一份', '1') not in ('0', 'false', 'False')

def 買一送一開():
    return os.environ.get('買一送一', '1') not in ('0', 'false', 'False')

def 比較方向傳所求開():
    return os.environ.get('比較方向傳所求', '1') not in ('0', 'false', 'False')
_界說法 = {407: ('at least', 'no less than', 'not less than', 'no fewer than', 'not fewer than', 'or more', 'a minimum of', 'minimum of'), 409: ('at most', 'no more than', 'not more than', 'not exceed', 'does not exceed', 'do not exceed', "doesn't exceed", 'cannot exceed', "can't exceed", 'up to', 'a maximum of', 'maximum of', 'or less', 'or fewer')}

def _界碼(句):
    from 英文樣板_使用者規則一 import 抽碼
    return [d for d in 抽碼(句) if d['碼'] in _界說法 and d['說法'].strip() in _界說法[d['碼']]]

def _率比較方向(全, 問):
    from 英文樣板_使用者規則一 import 抽碼
    題碼 = {d['碼'] for d in _界碼(全)}
    if not 題碼:
        return None
    if len(題碼) > 1:
        return '拒'
    問碼 = {d['碼'] for d in 抽碼(問)}
    問上 = 409 in 問碼 or bool(re.search('(?i)\\b(?:the most|maximum|greatest|largest)\\b', 問))
    問下 = 407 in 問碼 or bool(re.search('(?i)\\b(?:the least|minimum|fewest|smallest)\\b', 問))
    if 409 in 題碼 and 問上 and (not 問下):
        return '上限'
    if 407 in 題碼 and 問下 and (not 問上):
        return '下限'
    return '拒'
_問界照用 = re.compile('(?i)\\b(?:max|maximum|most|least|minimum|fewest|greatest|largest|smallest|can|could|need|needs|needed|left|room|space|capacity|fit|allow|allowed|limit|able|enough|exceed|over)\\b')

def 守界限主答(q, r):
    if not 比較方向傳所求開() or r.get('欄') not in ('主', '通報') or r.get('答') is None:
        return r
    全, 問 = _拆2(q)
    if not 全 or not 問 or _問界照用.search(問):
        return r
    from 英文樣板_使用者規則一 import 抽碼
    字數 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'twelve': 12, 'twenty': 20}
    界位 = []
    for d in _界碼(q):
        if d['碼'] in (407, 409):
            if d['說法'] == 'up to' and re.search('(?i)\\b(?:add|adds|added|adding|sum|sums|summed|come|comes|came|total|totals|totaled|totalled|amount|amounts|amounted|run|runs|ran|go|goes|went|walk|walks|walked|climb|climbs|climbed|move|moves|moved)\\s+$', q[:d['起']]):
                continue
            m = re.match('\\s*\\$?(\\d+(?:\\.\\d+)?|' + '|'.join(字數) + ')\\b', q[d['迄']:], re.I)
            if m:
                s = d['迄'] + m.start(1)
                w = m.group(1).lower()
                界位.append((s, s + len(m.group(1)), Fraction(w) if w[0].isdigit() else Fraction(字數[w])))
    if not 界位:
        return r
    import 引擎 as _引擎
    用 = []
    for s, e, 值 in 界位:
        q2 = q[:s] + str(值 + 7) + q[e:]
        try:
            r2 = _引擎._解G1(q2, [])
        except Exception:
            continue
        if r2.get('欄') in ('主', '通報') and r2.get('答') is not None and (str(r2.get('答')) != str(r.get('答'))):
            用.append(q[s:e])
    if not 用:
        return r
    步 = r.get('步驟') if isinstance(r.get('步驟'), list) else None
    原 = r.get('答')
    r['欄'], r['答'] = ('拒', None)
    r['拒因'] = f"比較方向傳所求：{'／'.join(用)} 是界（at most／at least），問句問實際量 → 不定"
    if isinstance(步, list):
        步.append(f"［比較方向傳所求］原答 {原} 改拒：{r['拒因']}")
    if isinstance(r.get('標記'), list):
        r['標記'].append('【界非值】')
    return r

def 包裝帳59(q):
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.search('\\b(?:makes|made|bakes|baked|buys|bought|has|had|picks|picked|packs|packed) (\\d+) ([a-z]+) of ([a-z]+) with (\\d+) ([a-z]+) (?:on|in|per) (?:each|every) ([a-z]+)\\b', 全)
    if not m0 or not _同(m0.group(3), m0.group(5)) or (not _同(m0.group(2), m0.group(6))):
        return None
    X = m0.group(3)
    mq = re.search('(?i)how many ([a-z]+) (?:does|did|will) (?:he|she|they|[A-Z][a-z]+) have left\\?', 問)
    if not mq or not _同(mq.group(1), X):
        return None
    帳 = Fraction(m0.group(1)) * Fraction(m0.group(4))
    sp = [m0.span()]
    步 = [f'起點 {m0.group(1)}×{m0.group(4)}＝{帳}']
    加詞 = ('buys', 'bought', 'gets', 'got', 'makes', 'made', 'bakes', 'baked')
    for m in re.finditer('\\b(sells|sold|gives|gave|eats|ate|uses|used|loses|lost|donates|donated|drops|dropped|buys|bought|gets|got|makes|made|bakes|baked) (\\d+)( more)?(?: ([a-z]+))?', 全[m0.end():]):
        if m.group(4) and (not _同(m.group(4), X)) and (m.group(4) not in ('to', 'of')):
            return None
        加 = m.group(1) in 加詞
        if 加 and (not m.group(3)):
            return None
        帳 += Fraction(m.group(2)) if 加 else -Fraction(m.group(2))
        sp.append((m0.end() + m.start(), m0.end() + m.end()))
        步.append(f"{('＋' if 加 else '－')}{m.group(2)} → {帳}")
    if len(sp) < 2 or not _全用(全, sp) or 帳 < 0:
        return None
    return _ok(帳, 步)
說法們 = (('年份鏈', 年份鏈), ('來源合計扣損', 來源合計扣損), ('給倍還分', 給倍還分), ('倍差巢狀', 倍差巢狀), ('年齡倍鏈', 年齡倍鏈), ('週期用完每份', 週期用完每份), ('堆疊取整', 堆疊取整), ('一瓶多次花費', 一瓶多次花費), ('骰面合計', 骰面合計), ('倍油耗行程', 倍油耗行程), ('工時反推', 工時反推), ('那量合併', 那量合併), ('房牆其餘', 房牆其餘), ('倍分組計價', 倍分組計價), ('配方乘份數', 配方乘份數), ('分組離開剩', 分組離開剩), ('產量百分比', 產量百分比), ('性質再分數', 性質再分數), ('三類其餘', 三類其餘), ('附帶倍量每時', 附帶倍量每時), ('袋當幾袋', 袋當幾袋), ('分配其餘比較', 分配其餘比較), ('排容都不', 排容都不), ('兩人合加差', 兩人合加差), ('雙數單隻', 雙數單隻), ('同時段倍鏈', 同時段倍鏈), ('總數扣兩人', 總數扣兩人), ('兩段每日顆數', 兩段每日顆數), ('序數鏈剩給末', 序數鏈剩給末), ('兩類件用量', 兩類件用量), ('同額反推單價', 同額反推單價), ('兩期增幅百分比', 兩期增幅百分比), ('倍數單步59', 倍數單步59), ('背景相加', 背景相加), ('平分每份59', 平分每份59), ('容器件數59', 容器件數59), ('每單位乘數59', 每單位乘數59), ('包裝帳59', 包裝帳59))
族 = {'年份鏈': '關係網通用', '來源合計扣損': '單帳鏈', '給倍還分': '單帳鏈', '倍差巢狀': '關係網通用', '年齡倍鏈': '關係網通用', '週期用完每份': '率乘量', '堆疊取整': '總量分配', '一瓶多次花費': '率乘量', '骰面合計': '率乘量', '倍油耗行程': '率乘量', '工時反推': '合計句', '那量合併': '關係網通用', '房牆其餘': '部分比例', '倍分組計價': '合計句', '配方乘份數': '率乘量', '分組離開剩': '部分比例', '產量百分比': '部分比例', '性質再分數': '部分比例', '三類其餘': '部分比例', '附帶倍量每時': '率乘量', '袋當幾袋': '率乘量', '分配其餘比較': '單帳鏈', '排容都不': '部分比例', '兩人合加差': '關係網通用', '雙數單隻': '關係網通用', '同時段倍鏈': '關係網通用', '總數扣兩人': '關係網通用', '兩段每日顆數': '率乘量', '序數鏈剩給末': '關係網通用', '兩類件用量': '率乘量', '同額反推單價': '合計句', '兩期增幅百分比': '部分比例', '倍數單步59': '關係網通用', '背景相加': '合計句', '平分每份59': '總量分配', '容器件數59': '總量分配', '每單位乘數59': '率乘量', '包裝帳59': '單帳鏈'}
觸發 = {'年份鏈': {'years earlier', 'years later', 'years before', 'years after'}, '來源合計扣損': {' from '}, '給倍還分': {'total'}, '倍差巢狀': {', who '}, '年齡倍鏈': {'younger', 'her age', 'his age'}, '週期用完每份': {'use up', 'uses up'}, '堆疊取整': {'side-by-side', 'side by side', 'next to each other'}, '一瓶多次花費': {' times'}, '骰面合計': {'-sided'}, '倍油耗行程': {'gallon', 'gallons'}, '工時反推': {'labor'}, '那量合併': {'put together', 'combined'}, '房牆其餘': {'walls'}, '倍分組計價': {' want '}, '配方乘份數': {'centerpiece', 'centerpieces'}, '分組離開剩': {'left'}, '產量百分比': {'percent', 'percentage'}, '性質再分數': {'of these'}, '三類其餘': {'in total'}, '附帶倍量每時': {'per hour'}, '袋當幾袋': {'bags', 'boxes', 'baskets'}, '分配其餘比較': {'the rest to'}, '排容都不': {'neither'}, '兩人合加差': {'of them'}, '雙數單隻': {'pairs'}, '同時段倍鏈': {'same time'}, '總數扣兩人': {'total'}, '兩段每日顆數': {'pills'}, '序數鏈剩給末': {'left for'}, '兩類件用量': {'take'}, '同額反推單價': {'same amount'}, '兩期增幅百分比': {'increase'}, '倍數單步59': {'times', 'twice', 'thrice', 'double', 'triple'}, '背景相加': {'how many'}, '平分每份59': {'equal', 'equally', 'same number', 'same amount'}, '容器件數59': {'contain', 'hold', 'in each', 'needs', 'at a time'}, '每單位乘數59': {'every', 'each', 'per', 'in one'}, '包裝帳59': {'left'}}
