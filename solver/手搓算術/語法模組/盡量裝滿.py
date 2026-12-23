# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '盡量裝滿.json').read_text(encoding='utf-8'))
_儘, _剩, _不清 = (re.compile(_表['儘']), re.compile(f"\\b(?:{_表['剩字']})\\b", re.I), re.compile(_表['不清'], re.I))
_數 = '(?P<n>\\d+(?:\\.\\d+)?(?:/\\d+)?)(?![\\d/%]|\\.\\d)'
_問件 = re.compile('^How many (?P<物>[a-z]+(?: (?!are\\b|is\\b|do|does\\b|did\\b|will\\b|were\\b|remain|can)[a-z]+){0,3}) ')
_問錢 = re.compile('^How (?:much money|much|many dollars)\\b.*')
_問長 = re.compile('^How (?:much (?P<物>[a-z]+)|many (?P<單>[a-z]+) of (?P<物2>[a-z]+)) ')
_深 = [0]

def _單(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

@lru_cache(maxsize=1)
def _裝動() -> frozenset:
    import 概念詞
    return frozenset((w for v in _表['裝動'] for w in {v, *概念詞.詞形(v)}))

def _器式(器: str) -> str:
    單 = _單(器)
    return '(?:' + '|'.join(sorted({re.escape(器), re.escape(單), re.escape(單) + 's', re.escape(單) + 'es'}, key=len, reverse=True)) + ')'

def _找份(句們: list[str], 器: str, 類: str):
    出 = []
    for i, s in enumerate(句們):
        for 式 in _表[類]:
            if (m := re.search(式.replace('{器}', _器式(器)).replace('{數}', _數), s)):
                出.append((i, m))
                break
    return 出

def _留前(s: str, 物: str | None):
    if not re.search('\\d', s):
        return ''
    if (m := re.match('^(.*?\\d.*?),? and (?:then )?([a-z]+) ', s)):
        if m[2] in _裝動():
            return m[1].rstrip(',') + '.'
    m = re.match('^(?:Then )?(?P<主>[A-Z][a-z]*(?: [a-z]+){0,2}?) (?P<動>[a-z]+) (?P<n>\\d+) (?P<物>[a-z]+(?: [a-z]+){0,2}?)(?= (?:in|into|among|between|equally|evenly|to)\\b|[.,])', s)
    if (k := re.search(' from (?:an?|the|his|her) [a-z]+ (?:with|of|that has) (\\d+(?:\\.\\d+)? [a-z]+ of [a-z]+)\\b', s)):
        主 = re.match('[A-Z][a-z]+(?= [a-z])', s)
        return f'{主[0]} has {k[1]}.' if 主 and 主[0] not in ('The', 'A', 'An', 'She', 'He', 'They', 'It') else f'There are {k[1]}.'
    if m and m['動'] in _裝動() and (物 is None or _單(m['物'].split()[-1]) == _單(物.split()[-1])):
        return f"{m['主']} has {m['n']} {m['物']}."
    return None

def _認字(題: str, 明說: bool=False):
    字 = _表['認字']
    低 = re.sub("\\b(cannot|can't|could not|couldn't) ([a-z]+) another\\b", '\\1 \\2 a', re.sub('\\s+', ' ', 題.lower()))
    人 = {w for w, 後 in re.findall("\\b([A-Z][a-z]+)(?:'s)?(?= ([a-z]+))", 題) if w not in _表['不是人名'] and _單(w) == w.lower() and (w not in ('With', 'How', 'If', 'Until', 'As', 'Hats')) and re.search(f"(?:[a-z,] {w}\\b|\\b{w}(?:'s)? [a-z]+(?:s|ed|d|t)\\b)", 題)}
    if len(人) > 1:
        return None
    句們 = [x.strip() for x in re.split('(?<=[.?!]) ', 低) if x.strip()]
    低 = re.sub('\\bwhat (?:is|was|will be) the number of ', 'how many ', 低)
    句們 = [x.strip() for x in re.split('(?<=[.?!]) ', 低) if x.strip()]
    if not 句們[-1].endswith('?') or re.search(字['不碰'], 低) or re.search(字['還有別的'], 低):
        return None
    if 明說:
        if not re.search(字['明說裝不滿'], re.split('(?=\\bhow many\\b)', 句們[-1])[-1]):
            return None
    elif not any((re.search(f'\\b{re.escape(w)}\\b', 低) for w in 字['盡量'])) or not any((re.search(f'\\b{re.escape(w)}\\b', 低) for w in 字['盡量收尾'])):
        return None
    問 = re.split('(?=\\bhow (?:many|much)\\b)', 句們[-1])[-1]
    if not 明說 and (not any((re.search(f'\\b{re.escape(w)}\\b', 問) for w in 字['問剩']))) or not (m := re.match('how (many|much) ((?:[a-z]+ ){0,4})', 問)):
        return None
    問詞 = {_單(w) for w in re.sub('\\b(?:left ?-?over|leftover|extra)\\b ?', '', re.split('\\b(?:is|are|will|does|do|did|were|was|can|not|remain|in)\\b', m[2])[0]).split()} - {'of', 'is', 'are', 'will', 'does', 'do', 'be'}
    數 = list(re.finditer('(?P<元>\\$)?(?<![\\d./])(?P<n>\\d+(?:\\.\\d+)?)(?![\\d/%]|\\.\\d)(?:[- ](?P<後>[a-z]+(?: [a-z]+){0,3}))?', 低))
    if len(數) != 2 or re.search('\\d+/\\d+|%', 低):
        return None
    每, 組 = ('|'.join(字['每']), '|'.join(字['成組']))

    def 是一份(k):
        前, 後 = (低[max(0, k.start() - 45):k.start()], 低[k.end('n'):k.end('n') + 40])
        if k['元']:
            return bool(re.match(' (?:each|apiece|per|a piece)\\b', 後) or re.search('\\b(?:costs?|priced at|sells? for)\\s*$', 前) or (re.match(' (?!on\\b|for\\b|to\\b|in\\b|and\\b)[a-z]+s\\b', 後) and re.search('\\bas many $|\\bmost $|number of $', 前)))
        if re.match('[- ][a-z]+ (?:pieces|strips|sections|parts|lengths)\\b', 後):
            return True
        if re.search(f'\\b(?:{組}) of (?:exactly )?$', 前) or re.match('(?: [a-z]+){0,2} (?:in|on|into|to|for|onto|per|inside) (?:each|every|a|one)\\b|(?: [a-z]+){0,2} (?:each|apiece|per)\\b', 後):
            return True
        if re.search(f'(?:^|[.,;] |\\band |\\bif |\\bbut )(?:{每}) (?:[a-z]+ ){{1,2}}(?:holds?|carries|carry|takes?|needs?|uses?|requires?|contains?|fits?|gets?|has|can hold|is) (?:exactly |up to )?$', 前):
            return True
        return bool(re.search('\\b(?:each of|among|between) (?:(?:his|her|their|the) )?$', 前) and re.match('(?: [a-z]+)? (?:' + '|'.join(字['分給']) + ')\\b', 後) and re.search('\\b(?:same|equal|equally|evenly)\\b', 低))
    份們 = [k for k in 數 if 是一份(k)]
    if len(份們) != 1:
        return None
    份 = 份們[0]
    有 = next((k for k in 數 if k is not 份))
    if bool(有['元']) != bool(份['元']):
        return None
    if 有['元']:
        if re.search('\\b(?:earn|earns|earned|gets?|got|receives?|paid|sold|sells?(?! for))\\b', 低):
            return None
        if not re.search('\\bmoney\\b|\\bdollars\\b|\\bchange\\b|^how much (?:does|is|will|did)\\b', 問):
            return None
    else:
        後詞 = {_單(w) for w in (有['後'] or '').split()}
        問的 = 問詞 - {'left'}
        if 問的 and (not 問的 <= 後詞 | ({'ribbon'} if False else set())) or not (有['後'] or ''):
            return None
        if (k := re.match('(?:' + 組 + ')\\b', 有['後'])) and _單(k[0]) not in 問的:
            return None
        份詞 = [w for w in (份['後'] or '').split()]
        頭 = next((w for w in reversed([_單(x) for x in (有['後'] or '').split()]) if w in 問的), None)
        份頭 = [_單(w) for w in 份詞]
        if 頭 and 頭 in 份頭 and 份頭[:份頭.index(頭)] and 問的 - {頭} and (not set(份頭[:份頭.index(頭)]) & 問的):
            return None
        import 單位換算
        if 份詞 and 單位換算.單位(份詞[0]) and (_單(份詞[0]) != _單(有['後'].split()[0])):
            return None
        if 份詞 and re.search('-', 低[份.end('n'):份.end('n') + 1]) and (_單(份詞[0]) != _單(有['後'].split()[0])):
            return None
    return (F(有['n']), F(份['n']))

def 接(題: str, 解):
    if (r := _往回問(題, 解)):
        return r
    if _深[0] or not (得 := _認字(題)):
        return None
    import 共用線
    T, N = 得
    if N <= 0 or T < N:
        return None
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': f'手上 {共用線._寫(T)}，一份 {共用線._寫(N)}'}, T - T // N * N, '盡量裝滿', f'{共用線._寫(T)}，一份 {共用線._寫(N)}，拿得到 {T // N} 份，剩下的')

def 剩幾個(題: str):
    得 = _認字(題, True)
    if not 得 or 得[1] <= 0 or 得[0] < 得[1]:
        return None
    import 共用線
    T, N = 得
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': f'手上 {共用線._寫(T)}，一份 {共用線._寫(N)}'}, T - T // N * N, '餘數', f'{共用線._寫(T)} ÷ {共用線._寫(N)} ＝ {T // N}，剩下的')

def _往回問(題: str, 解):
    if _深[0] or not re.search('\\bas many\\b', 題) or (not re.search('\\bas (?:possible|\\S+ (?:\\S+ )?(?:can|could))\\b', 題)):
        return None
    import 共用線
    import 題文正規
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題.strip())
    句們 = [s.strip() for s in 題文正規.切句(題)]
    問 = 句們[-1]
    if len(句們) < 2 or not 問.endswith('?') or (not _剩.search(問)):
        return None
    儘們 = [(i, m) for i, s in enumerate(句們) for m in _儘.finditer(s)]
    if len(儘們) != 1 or any((_不清.search(s) for s in 句們[:-1])):
        return None
    i, 儘 = 儘們[0]
    樣 = [w for w in 儘['樣'].split() if w not in _表['虛飾']]
    問淨 = 問
    if i == len(句們) - 1:
        問淨 = re.sub(',? (?:after|if|when|once) (?=[^?]*\\bas many\\b)[^?]*\\?$', '?', 問)
        if 'as many' in 問淨:
            return None
    if _不清.search(問淨):
        return None
    錢 = _問錢.match(問淨) if re.search('\\$', 題) else None
    長 = None if 錢 else _問長.match(問淨)
    件 = None if 錢 or 長 else _問件.match(問淨)
    if not (錢 or 長 or 件):
        return None
    物 = 件['物'] if 件 else 長['物'] or 長['物2'] if 長 else None
    身 = 句們[:-1]
    k = next((j for j, w in enumerate(樣) if re.match('\\d', w)), None)
    器 = (樣[k - 1] if k else 樣[-1] if 樣 else None) if k != 0 else 樣[-1]
    if not 器:
        return None
    人分 = 件 and _單(器) == _單(物.split()[-1])
    if 人分:
        候 = [(j, m) for j, s in enumerate(身) if (m := re.search(_表['幾個人分'].replace('{數}', _數), s))]
        if not re.search('\\b(?:equal|equally|evenly|same number|same amount)\\b', 題):
            return None
    else:
        候 = _找份(身 if i < len(身) else 身 + [問], 器, '每器多少錢' if 錢 else '每器多長' if 長 else '每器幾個')
    if not 候 or len({m['n'] for _, m in 候}) != 1:
        return None
    N = F(候[0][1]['n'])
    份物 = next((m.groupdict().get('物') for _, m in 候 if m.groupdict().get('物')), None)
    份物 = re.sub('(?: (?:as|and|in|each|at|to|for|from|with|until))+$', '', 份物) if 份物 else None
    if 件 and (not 人分) and 份物 and (_單(份物.split()[-1]) not in {_單(w) for w in 物.split()}):
        return None
    動句 = sorted({j for j, _ in 候 if j < len(身)} | ({i} if i < len(身) else set()))
    if any((re.search('\\d', s) for s in 身[動句[-1] + 1:])) if 動句 else False:
        return None
    餘 = []
    for j, s in enumerate(身):
        if j not in 動句:
            餘.append(s)
            continue
        淨 = s
        for jj, m in 候:
            if jj == j and (not 人分) and re.match('(?:Each|Every|A|An|One)\\b', m[0]) and (m.start() == 0):
                淨 = ''
        他數 = [x for x in re.findall('(?<![\\d./])\\d+(?:[./]\\d+)?', s)]
        for jj, m in 候:
            if jj == j and m['n'] in 他數:
                他數.remove(m['n'])
        if not 他數:
            continue
        if not 淨 or 錢:
            return None
        if len(他數) > 1 or (留 := _留前(s, 物)) is None:
            return None
        if 留:
            餘.append(留)
    留們 = [_留前(s, 物) if 件 and re.search(f'\\b{_器式(器)}\\b', s) and (not re.search(f'\\d (?:[a-z]+ )?{_器式(器)}\\b', s)) else None for s in 餘]
    餘 = [留 or s for 留, s in zip(留們, 餘)]
    名 = {m[0] for s in 身 if (m := re.match('[A-Z][a-z]+(?= (?!of\\b)[a-z])', s))} - set(_表['不是人名'])
    if len(名) > 1:
        return None
    if not 餘 or not any((re.search('\\d', s) for s in 餘)) or (not 錢 and re.search(f'\\b{_器式(器)}\\b', ' '.join(餘)) and (not 人分)):
        return None
    裝了 = any((set(re.findall('[a-z]+', s)) & {'packs', 'puts', 'them'} for s in 餘)) and (not 錢)
    if 裝了 and any((re.search('\\bthem\\b', s) and (not re.search('\\d|third|half|quarter|fifth', s)) for s in 餘)):
        餘 = [s for s in 餘 if not (re.search('\\bthem\\b', s) and (not re.search('\\d|third|half|quarter|fifth', s)))]
    if 錢:
        子 = 問淨
    elif 長:
        單位 = {_單(m['單']) for _, m in 候 if m.groupdict().get('單')}
        寫 = re.findall('\\d (?:of an? )?([a-z]+)', ' '.join(餘))
        if len(單位) != 1 or not 寫 or any((_單(w) not in 單位 for w in 寫)) or (長['單'] and _單(長['單']) not in 單位):
            return None
        子 = f'How many {寫[0]} of {物} are left?'
        if (m := re.fullmatch('(?:An?|The) (?:[a-z]+ )?' + re.escape(物) + ' is (\\d+(?:\\.\\d+)?) ([a-z]+) long\\.|[A-Z][a-z]+ has an? ' + re.escape(物) + ' that is (\\d+(?:\\.\\d+)?) ([a-z]+) long\\.', ' '.join(餘))):
            餘 = [f'There are {m[1] or m[3]} {m[2] or m[4]} of {物}.']
    else:
        子 = f'How many {物} are left?'
        東西 = {_單(w) for w in 物.split()}
        for s in 餘:
            for m in re.finditer('(?<![\\d$./])\\d+(?:\\.\\d+)?((?: [a-z-]+){1,3})', s):
                if not {_單(w) for w in m[1].split()} & 東西 and (not re.match(' (?:more|of them|of the|to|for|in|and)\\b', m[1])) and (not re.match(f' [a-z]+ (?:of|with|containing) \\d+ {re.escape(物)}\\b', s[m.end() - len(m[1]):])):
                    return None
        裝句 = ' '.join((身[j] for j in 動句))
        if (m := re.search('\\b(?:the|her|his|their) ([a-z]+) (?:in|into)\\b', 裝句)):
            if _單(m[1]) not in 東西 | {'rest'}:
                return None
    子們 = [子]
    if (m := re.match('^(?:The |An? )?([A-Z]?[a-z]+)\\b', 餘[0])):
        主 = m[1] if m[1][0].isupper() and m[1] != 'There' else f'the {m[1]}'
        甚 = 'money' if 錢 else f'{寫[0]} of {物}' if 長 else 物
        子們 += [f"How {('much' if 錢 else 'many')} {甚} does {主} have?"] if m[1] != 'There' else [f'How many {甚} are there?']
    _深[0] += 1
    try:
        for 子 in 子們:
            r = 解(' '.join([*餘, 子])) or {}
            if r.get('判') == '答':
                break
    finally:
        _深[0] -= 1
    if r.get('判') != '答' or not re.fullmatch('\\d+(?:[./]\\d+)?', str(r.get('答'))):
        return None
    T = F(str(r['答']))
    if N <= 0 or (件 and (T.denominator != 1 or N.denominator != 1)):
        return None
    份 = T // N
    return 共用線._成(r, T - 份 * N, '盡量裝滿', f'{子} → {共用線._寫(T)}，一份 {共用線._寫(N)}，拿得到 {份} 份，剩下的')
自測例 = [('Lou has $100. A mug costs $12. Lou buys as many mugs as possible. How much money does Lou have left?', '4'), ('Ana has $26. A notebook costs $4. How much money is left after she buys as many notebooks as she can?', '2'), ('Ronan has 97 photo cards. He packs as many complete sets of 9 cards as possible. How many cards are left unpacked?', '7'), ('A teacher packs 95 pencils into boxes. Each full box contains 8 pencils. She fills as many boxes as possible. How many pencils are left over?', '7'), ('Ola had 90 nails. She lost 14 nails. She puts the rest into jars of 9, filling as many jars as possible. How many nails are left over?', '4'), ('Keira has 74 wooden rings. She gives the same number to each of 6 craft tables, giving out as many rings as she can. How many rings are left after she does this?', '2'), ('Nora has 5 meters of ribbon. Each piece is 3/4 of a meter long. She cuts as many whole pieces as possible. How many meters of ribbon are left?', '1/2'), ('Ann has 25 candies and 7 apples. She packs the candies into boxes of 6. How many apples are left after filling as many full boxes as possible?', None), ('Mia has $20. Tom has $50. A pen costs $3. Tom buys as many pens as possible. How much money does Mia have left?', None), ('Mia has $20. A pen costs $3 and a book costs $7. She buys 1 book and as many pens as possible. How much money is left?', None), ('A florist has 100 roses and 5 vases. Each vase holds 12 roses. She fills as many vases as possible. How many roses are left?', None), ('Hal has 45 coins. Each roll holds 20 coins. He fills as many rolls as possible. Then he wins 12 coins. How many coins are not in rolls?', None)]
if __name__ == '__main__':
    import 指揮
    壞 = 0
    for q, 期 in 自測例:
        r = 接(q, 指揮.讀題)
        if (str(r['答']) if r else None) != 期:
            壞 += 1
            print('✗', 期, r and r['答'], q)
    print(f'盡量裝滿 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(1 if 壞 else 0)
