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
import 規則語言 as _R
import 題文正規
_頻 = _R.值('週期·次數·字', '次')
_倍詞RX = f'(?:twice|thrice|double|triple|{_N} times)'
_除外RX = '(?i)\\b(?:more|less|fewer|left|remain\\w*|than|each|every|per|times|twice|double|half|out of|difference|gave|give|gives|spent|spend|change|ate|lost|away|took|cost|costs|price|already|needs?|needed|minutes?|hours?|days?|weeks?|percent|equally|share|divide\\w*|missed|first|second|third|new|old|large|mini|small|big|total|uses?|used|long|meters?|miles?|feet|inches|cubes|years?|friends|coops?|boxes)\\b|[%/$]|\\d\\.\\d'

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
說法們 = (('平分每份59', 平分每份59), ('每單位乘數59', 每單位乘數59))
族 = {'平分每份59': '總量分配', '每單位乘數59': '率乘量'}
觸發 = {'年份鏈': {'years earlier', 'years later', 'years before', 'years after'}, '來源合計扣損': {' from '}, '給倍還分': {'total'}, '倍差巢狀': {', who '}, '年齡倍鏈': {'younger', 'her age', 'his age'}, '週期用完每份': {'use up', 'uses up'}, '堆疊取整': {'side-by-side', 'side by side', 'next to each other'}, '一瓶多次花費': {' times'}, '骰面合計': {'-sided'}, '倍油耗行程': {'gallon', 'gallons'}, '工時反推': {'labor'}, '那量合併': {'put together', 'combined'}, '房牆其餘': {'walls'}, '倍分組計價': {' want '}, '配方乘份數': {'centerpiece', 'centerpieces'}, '分組離開剩': {'left'}, '產量百分比': {'percent', 'percentage'}, '性質再分數': {'of these'}, '三類其餘': {'in total'}, '附帶倍量每時': {'per hour'}, '袋當幾袋': {'bags', 'boxes', 'baskets'}, '分配其餘比較': {'the rest to'}, '排容都不': {'neither'}, '兩人合加差': {'of them'}, '雙數單隻': {'pairs'}, '同時段倍鏈': {'same time'}, '總數扣兩人': {'total'}, '兩段每日顆數': {'pills'}, '序數鏈剩給末': {'left for'}, '兩類件用量': {'take'}, '同額反推單價': {'same amount'}, '兩期增幅百分比': {'increase'}, '倍數單步59': {'times', 'twice', 'thrice', 'double', 'triple'}, '背景相加': {'how many'}, '平分每份59': {'equal', 'equally', 'same number', 'same amount'}, '容器件數59': {'contain', 'hold', 'in each', 'needs', 'at a time'}, '每單位乘數59': {'every', 'each', 'per', 'in one'}, '包裝帳59': {'left'}}
