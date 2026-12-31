# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_元 = '(?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars?|cents?))'
_一個 = '(?:an?|each|every|one|1|per) '
_收 = '(?:charges?|charged|gets?|got|earns?|earned|makes?|made|asks?|asked|receives?|received|collects?|collected|(?:is|are|was|were) paid|costs?)'
_賺 = '(?:earn|make|take in|bring in|get|receive|collect|charge)'

def 價目(文: str) -> list:
    if (段們 := [re.fullmatch(f"(?:and )?for (?:[a-z]+ing )?{_一個}(?P<物>[a-z][a-z'-]*(?: [a-z][a-z'-]*){{0,2}}?),?(?: (?:the [a-z]+|he|she|it|they|[A-Z][a-z]+) {_收})? (?P<錢>{_元})", x, re.I) for x in re.split('; ', 文.strip().rstrip('. '))]) and all(段們) and (len(段們) > 1) and re.search(f'\\b{_收}\\b', 文):
        return [(m['物'], m['錢']) for m in 段們]
    頭 = re.match(f'[^$\\d]*?\\b(?P<收>{_收}) (?={_元} )', 文)
    if not 頭:
        return []
    段們 = re.split(f',? and (?={_元} )|, (?={_元} )', 文[頭.end():].rstrip('. '))
    項們 = [re.fullmatch(f"(?P<錢>{_元}) (?:(?:for|from) (?:[a-z]+ing )?|to [a-z]+ ){_一個}(?P<物>[a-z][a-z'-]*(?: [a-z][a-z'-]*){{0,2}})", x) for x in 段們]
    if not all(項們) or (len(項們) == 1 and 頭['收'].startswith('cost')):
        return []
    return [(m['物'], m['錢']) for m in 項們]

def 拆花掉(文: str) -> tuple:
    文 = 文.rstrip('. ')
    m = re.fullmatch(f'(?P<賣>[^$\\d]*?\\b(?:sells?|sold) .*?{_元}.*?),? (?:and|but) (?:also )?(?:pays?|paid|spends?|spent) (?:an? [a-z ]+? of )?(?P<花>{_元})(?: (?:for|on|to) [a-z ]+)?', 文)
    m = m or re.fullmatch(f'(?P<賣>)(?:The|His|Her|Its|Their|Making the) [a-z ,]+? cost (?:the [a-z]+|him|her|it|them) (?P<花>{_元})(?: (?:in all|in total|altogether|to make))?', 文)
    return (m['賣'], m['花']) if m else ()

def 問淨(文: str) -> bool:
    return bool(re.match('(?i)(?:how much|how many dollars|what)\\b.*\\b(?:profit|left|remains?|remaining|after (?:paying|expenses|costs|the fee|fees))\\b|[A-Za-z]+ .*\\b(?:earnings|income|revenue) after (?:subtracting|paying|deducting)\\b|by how (?:much|many dollars)\\b.*\\b(?:revenue|sales|income) exceeds?\\b', 文))

def 做了什麼(文: str) -> list:
    m = re.fullmatch("(?:[A-Za-z']+ ){1,3}(?:also |then )?(?:makes?|made|bakes?|baked|draws?|drew|grows?|grew|sells?|sold|builds?|built|knits?|knitted|sews?|sewed|paints?|painted)(?: a total of)? (?P<樣>(?:\\d+|some|several) [^$]+)", 文.rstrip('. '))
    樣們 = [re.fullmatch("(?:(?P<幾>\\d+)|some|several) (?P<物>[a-z][a-z'-]*(?: (?!and\\b|or\\b|of\\b|for\\b|to\\b|in\\b|at\\b|on\\b|with\\b|each\\b)[a-z][a-z'-]*){0,2}(?: of [a-z]+)?)", x) for x in re.split(',? and |, ', m['樣'])] if m else []
    return [(x['幾'] or '', x['物']) for x in 樣們] if all(樣們) else []

def 各花多少(文: str) -> list:
    頭 = re.match(f'(?:[A-Z][a-z]+|An? [a-z]+|The [a-z]+)(?: and [a-z]+(?: [a-z]+)?| and [A-Z][a-z]+)? (?:paid|pays?|spent|spends?) (?={_元} )', 文)
    段們 = re.split(f',? and (?={_元} )|, (?={_元} )', 文[頭.end():].rstrip('. ')) if 頭 else []
    項們 = [re.fullmatch(f"(?P<錢>{_元}) (?:for|on) (?!an? |each |every )(?P<物>[a-z][a-z'-]*(?: [a-z][a-z'-]*)?)", x) for x in 段們]
    return [(m['物'], m['錢']) for m in 項們] if len(項們) > 1 and all(項們) else []

def 一個的價(文: str) -> str:
    文 = re.sub(f'\\bat (?:a|the) (?:total|combined) (?:price|cost) of (?={_元})', 'for a total of ', 文)
    return re.sub(f'\\bat (?:the|an?|its|their|his|her) (?:[a-z]+ )?(?:price|rate) of (?P<錢>{_元})(?! ?(?:each|apiece|per|an?|every|for)\\b)', 'at \\g<錢> each', 文)

def 每個多少幾個(文: str) -> tuple:
    from 基本.查 import 字式
    from . import 收費
    每 = 字式('每一個')
    for 式 in (f'(?P<頭>[^$\\d]+?) (?P<錢>{_元}) (?:for|on) {收費.那些個裡每一個()}(?P<幾>\\d+) (?P<物們>[a-z]+)', f'(?P<頭>[^$\\d]+?) (?P<錢>{_元}) (?:(?:for )?{每}|an?) (?P<物>[a-z]+) (?:on|for|from|across) (?:all )?(?P<幾>\\d+) (?P<物們>[a-z]+)'):
        if (m := re.fullmatch('(?i)' + 式, 文.strip().rstrip('. '))) and 收費._單物(m['物們']) == 收費._單物(m.groupdict().get('物') or m['物們']):
            return (f"{m['頭']} {m['錢']} per {收費._單物(m['物們'])}.", 收費._單物(m['物們']), m['幾'])
    return ()

def 兩筆都是錢(文: str) -> bool:
    左, _, 右 = 文.partition(' plus ')
    左 = re.sub('^.*? costs? ', '', 左)
    return all((re.match(f'{_元}(?= |$)', x) and len(re.findall('\\d+(?:\\.\\d+)?', x)) == 1 for x in (左, 右)))

def 一個坐幾個(文: str) -> tuple:
    from 基本.查 import 字式
    每 = 字式('每一個')
    中 = '[a-z]+ (?:at most |up to |no more than |a maximum of )?(?P<幾>\\d+) (?P<物>[a-z]+)'
    for 式 in (f'(?P<包>[a-z]+) {中} {每},? and [a-z]+ (?:for )?(?P<錢>{_元}) {每}(?: to [a-z]+)?', f'{每} (?P<包>[a-z]+) {中},? and [a-z]+ (?:for )?(?P<錢>{_元})(?: {每})?(?: to [a-z]+)?'):
        if (m := re.fullmatch('(?i)' + 式, 文.strip().rstrip('. '))):
            return (m['包'].lower(), m['幾'], m['物'], m['錢'])
    return ()

def 半價的(文: str) -> tuple:
    from . import 收費
    半 = 'half(?: (?:the|that|as))?(?: (?:price|much|amount|fare|rate))?'
    for 式 in (f'[^$\\d]+? (?P<錢>{_元}) for (?:an? |each |every )?(?P<甲>[a-z]+),? (?:and|but) {半} for (?:an? |each |every )?(?P<乙>[a-z]+)', f'[^$\\d]+? (?P<甲>[a-z]+) (?P<錢>{_元})(?: each)?,? (?:and|but) (?P<乙>[a-z]+) {半}'):
        if (m := re.fullmatch('(?i)' + 式, 文.strip().rstrip('. '))):
            return (m['錢'], 收費._單物(m['甲']), 收費._單物(m['乙']))
    return ()

def 只說第幾個(文: str) -> tuple:
    import 數詞
    m = re.fullmatch('(?i)(?:an? |the )?(?:promotion|sale|offer|deal|coupon|store|shop) (?:gives?|makes?|sells?|offers?) (?P<每>the|every) (?P<第>[a-z]+)(?: (?:one|item))? (?:at |for )?(?P<價>half(?:[- ]price| off)|free)', 文.strip().rstrip('. '))
    第 = m and 數詞.第幾.get(m['第'].lower())
    return (第, '1/2' if m['價'].lower().startswith('half') else '0', m['每'].lower() == 'every') if 第 and 第 > 1 else ()

def 第幾個的價(文: str) -> tuple:
    import 數詞
    m = re.fullmatch(f'(?i)(?P<前>.+?{_元}.*?),? (?:with|and|but) (?P<每>the|every) (?P<第>[a-z]+|\\d+(?:st|nd|rd|th))(?: [a-z]+)? (?:is |costs? |at |for )?(?:only )?(?P<價>half(?:[- ]price| off| the price)?|free|{_元})', 文.strip().rstrip('. '))
    第 = m and (int(re.match('\\d+', m['第'])[0]) if m['第'][0].isdigit() else 數詞.第幾.get(m['第'].lower()))
    if not 第 or 第 < 2:
        return ()
    前 = re.search(f'(?i)\\b(?P<物>[a-z]+) (?:at|for) (?P<錢>{_元}) (?:each|apiece)$', m['前'])
    return (f"{前['物'].capitalize()} cost {前['錢']} each." if 前 else m['前'] + '.', 第, m['價'].lower(), m['每'].lower() == 'every')

def 花在幾樣(文: str) -> tuple:
    from . import 收費
    筆 = f'{_元} (?:on|for) (?:an? |the |some |his |her |their )?[a-z]+(?: [a-z]+)?'
    m = re.fullmatch(f"(?P<誰>(?:[A-Z][a-z]+|(?:The|An?) [a-z]+)) {收費.字表()['付了']} (?P<們>{筆}(?:, {筆})*,? and {筆})", 文.strip().rstrip('. '))
    from 基本.查 import 字式, 用處的字
    if not m or re.search(f"(?i)\\b(?:{字式('每一個')}|an? (?:{'|'.join(用處的字('一段時間'))}))\\b", m['們']):
        return ()
    return (m['誰'], [(x['錢'], x['名']) for x in re.finditer(f'(?P<錢>{_元}) (?:on|for) (?:an? |the |some |his |her |their )?(?P<名>[a-z]+(?: (?!and\\b)[a-z]+)?)', m['們'])])

def 幾筆沒名字的(文: str) -> list:
    m = re.search(f'(?i)\\b(?:goods|items|things|purchases|products)(?: that)? (?:for|cost|costing|worth|at|are|were) (?P<們>{_元}(?:, {_元})*,? and {_元})(?! (?:each|apiece|per))', 文)
    return [x[0] for x in re.finditer(_元, m['們'])] if m else []

def 賣一種(文: str) -> bool:
    return bool(re.match(f'[^$\\d]*?\\b(?:sells?|sold) [^$\\d]*?(?:for|at) {_元}', 文))

def 拆賺了(文: str) -> tuple:
    m = re.fullmatch(f'(?P<前>.*?)(?:,? and|^[A-Z][a-z]+|^The [a-z]+) (?:then )?(?:earned|made|took in|brought in|collected|received) (?P<錢>{_元})(?: (?:in all|in total|altogether))', 文.strip().rstrip('. '))
    return (m['前'], m['錢']) if m else ()

def 材料是花掉的(行們: list) -> list:
    import 螺旋語 as 語
    料 = {d['物']: d['多少'] for d in 語.取欄(行們, '單價') if d['論'] == '份'}
    if not 料 or {d['物'] for d in 語.取欄(行們, '單上')} != {*料}:
        return 行們
    return [*(x for x in 行們 if 語.種類(x) not in ('單價', '單上') or 語.拆(x)[1]['論'] != '份'), *(語.行('花掉的', 錢) for 錢 in 料.values())]

def 對上價目(行們: list) -> list:
    import 螺旋語 as 語
    價們 = {d['物'] for d in 語.取欄(行們, '單價')}
    論的 = {d['論']: d['物'] for d in 語.取欄(行們, '單價') if d['論']}
    行們 = [語.行('單上', 論的[d['物']], d['幾個'], d['物'], '') if 語.種類(x) == '做出幾個' and (d := 語.拆(x)[1])['物'] in 論的 and (d['物'] not in 價們) else x for x in 行們]
    出 = [語.行('單上', d['物'], d['幾個'], d.get('論', ''), '') if 語.種類(x) in ('送掉', '做出幾個') and (d := 語.拆(x)[1]) and (語.種類(x) == '做出幾個' or d['物'] in 價們) else x for x in 行們]
    for i, x in enumerate(出):
        if 語.種類(x) == '單上' and (字們 := 語.拆(x)[1]['物'].split())[-1:] in (['one'], ['ones']):
            像 = [k for k in 價們 if set(字們[:-1]) and set(字們[:-1]) <= set(k.split()[:-1])]
            出[i] = 語.改(x, 物=像[0]) if len(像) == 1 else x
    買了 = {d['物'] for d in 語.取欄(出, '單上')} | {d['物'] for d in 語.取欄(出, '求單')}
    return [x for x in 出 if 語.種類(x) != '單價' or 語.拆(x)[1]['物'] in 買了] if 語.取(出, '單上') and 買了 & 價們 else 出

def 合起來(行們: list) -> list:
    import 螺旋語 as 語
    問日, 今, 筆, 別的 = ([d['哪天'] for d in 語.取欄(行們, '問哪天')], '', [], [])
    for x in 行們:
        if 語.種類(x) == '哪天':
            今 = 語.拆(x)[1]['哪天']
        elif 語.種類(x) == '單上' and 今 and 語.拆(x)[1]['幾個']:
            筆.append((今, 語.拆(x)[1]))
        elif 語.種類(x) != '問哪天':
            別的.append(x)
    if 問日:
        if not 筆 or 語.取(別的, '單上'):
            raise ValueError('那天做了幾個，沒說清楚')
        筆 = [y for y in 筆 if y[0] == 問日[0]]
        if not 筆:
            raise ValueError(f'題目沒說：{問日[0]} 做了幾個')
    表 = {}
    for 日, d in 筆:
        表.setdefault((d['物'], d['論'], '' if d['誰'] == '接' else d['誰']), []).append((日, d))
    出 = []
    for 們 in 表.values():
        if len({日 for 日, _ in 們}) == len(們):
            出.append(語.行('單上', 們[0][1]['物'], str(sum((__import__('fractions').Fraction(d['幾個']) for _, d in 們))), 們[0][1]['論'], 們[0][1]['誰']))
        else:
            出 += [語.行('單上', *d.values()) for _, d in 們]
    return [*別的, *出]

def 問賺(文: str) -> tuple:
    if (m := re.fullmatch(f"(?i)how (?P<什麼>much(?: money)?|many (?:dollars|cents)) (?:does|did|will|do|would|can) (?:[a-z']+ ){{1,3}}?{_賺}(?: (?:in total|in all|altogether))?(?: (?:from|for)(?: [a-z]+ing)?(?: the)? (?P<物>[a-z]+(?: [a-z]+)?))?(?: (?:in total|in all|altogether))?", 文.rstrip('? '))):
        return (m['物'] or '', '分' if 'cents' in m['什麼'].lower() else '元')
    if re.fullmatch("(?i)what (?:is|are|was|were|will be) (?:his|her|its|their|the [a-z]+'s|[a-z]+'s) (?:total )?(?:earnings|income|revenue|sales)", 文.rstrip('? ')):
        return ('', '元')
    return ()
