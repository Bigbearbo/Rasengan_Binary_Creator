# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '描述展開.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(詞們, key=len, reverse=True)) + ')'
_買, _賣, _各 = (_或(_表['買']), _或(_表['賣']), _或(_表['一個的錢']))
_錢 = '(?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)'
_數 = '\\d+'
_主 = '(?:(?:An?|The|His|Her|Their) (?:[a-z]+ ){0,2}?[a-z]+|[A-Z][a-z]+(?: and [A-Z][a-z]+)?)'
_物 = '(?:[a-z-]+ ){0,2}?[a-z-]+s'
_買賣 = re.compile(f'^(?P<主>{_主}|He|She|They|It) (?P<動>(?:then |later |also )?(?:{_買}|{_賣})) (?P<受>.+?) (?P<介>for|at) (?P<錢>{_錢})(?P<各> {_各})?(?P<尾>.*)$')
_接賣 = re.compile(f',? (?:and|but|then|and then|but then) (?=(?:(?:he|she|it|they) )?(?:then |later )?(?:{_買}|{_賣}) )')
_每容 = re.compile(f'^(?P<n>{_數}) (?P<器>(?:[a-z]+ )??[a-z]+s) each (?P<動>contain|hold|have|carry|seat) (?P<物>\\d+ .+)$')
_平均 = re.compile(f'^(?P<n>{_數}) (?P<物>(?:[a-z]+ )?[a-z]+s) (?:average|averaged|have an average of|have a mean of) (?P<均>\\d+(?:\\.\\d+)?)(?P<單> [a-z]+)?$')
_部分 = re.compile(f'^(?P<k>{_數}) (?P<物>[a-z]+s) are (?P<列>\\d+(?:\\.\\d+)?(?:(?:, | and |, and )\\d+(?:\\.\\d+)?)+)$')
_少幾 = re.compile(f'^(?P<主>{_主}) (?P<有>has|had|owns|owned) (?P<n>{_數}) (?P<比>more|fewer|less)(?: (?!than\\b)(?P<物>[a-z]+s))?(?: than (?P<誰>{_主}))?$')
_有幾 = re.compile(f'^(?P<主>{_主}) (?:has|had|owns|owned) (?P<n>{_數}) (?P<物>(?:[a-z]+ )?[a-z]+s)(?: .*)?$')
_折 = re.compile(f"^(?:Each|Every) (?P<物>(?:[a-z]+ )?[a-z]+) (?:is|was|gets) {_或(_表['折'])} (?P<向>by|to) (?P<錢>{_錢})$|^The (?:price|cost) of (?:each|every) (?P<物二>(?:[a-z]+ )?[a-z]+) (?:is|was) {_或(_表['折'])} (?P<向二>by|to) (?P<錢二>{_錢})$|^(?:There is|Each (?P<物三>(?:[a-z]+ )?[a-z]+) has|Each (?P<物四>(?:[a-z]+ )?[a-z]+) comes with) an? (?P<錢三>{_錢}|\\d+-dollar) discount(?: (?:on|for|off) (?:each|every) (?P<物五>(?:[a-z]+ )?[a-z]+))?$")
_十二 = ['two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
_字數 = re.compile('\\b(?:' + '|'.join(_十二) + ')\\b(?= (?:[a-z]+ )?[a-z]+s\\b| at\\b| for\\b| of\\b| more\\b| fewer\\b)', re.I)

def _單(w: str) -> str:
    import 共用線
    return 共用線._單數(w.split()[-1])

def _平動(動: str) -> str:
    動 = re.sub('\\bre(?=sells?\\b|sold\\b)', '', re.sub('^(?:then|later|also) ', '', 動))
    return {'orders': 'buys', 'ordered': 'bought', 'purchases': 'buys', 'purchased': 'bought', 'order': 'buy', 'purchase': 'buy'}.get(動, 動)

def _定(主: str) -> str:
    return re.sub('^An? ', 'The ', 主)

def _受詞(受: str, 前: list[tuple[int, str]]):
    受 = re.sub('^(?:only|just|exactly) ', '', 受)
    if (m := re.fullmatch(f'(?:all )?(?P<n>{_數})(?: of (?:the|his|her|its|their))? (?P<物>{_物})', 受)):
        return (int(m['n']), m['物'])
    if not 前:
        return None
    n, 物 = 前[-1]
    if 受 in ('them all', 'all of them', 'them', 'all of these', 'these', 'each of them', 'every one of them', 'each', 'each one', 'every one', 'all') or ((m := re.fullmatch('(?:every|each|all(?: of)?(?: the)?|the) (?P<物>(?:[a-z]+ )?[a-z]+)', 受)) and _單(m['物']) == _單(物)):
        return (n, 物)
    if (m := re.fullmatch(f'(?:all )?(?P<n>{_數})(?: of (?:them|these))?', 受)):
        return (int(m['n']), 物) if int(m['n']) <= n else None
    return None

def _拆買賣(s: str, 前: list, 上主: str | None):
    段們 = _接賣.split(s)
    if len(段們) == 1 and (not re.search(f'\\b(?:{_買}|{_賣}) (?:only |just )?(?:them|all|each|every|these|{_數} (?:for|at|of them))\\b', s)) and (not re.search(' to an? [a-z]+ who (?:pays|paid) ', s)):
        if (m := _買賣.match(s)) and (r := _受詞(m['受'], 前)):
            前.append(r)
        return None
    出, 主, 記 = ([], None, list(前))
    for 段 in 段們:
        段 = re.sub('^(?:he|she|it|they) ', '', 段) if 主 else 段
        m = _買賣.match(段 if not 主 else f'{主} {段}')
        if not m or not (r := _受詞(m['受'], 記)):
            return None
        各 = m['各'] or ' each' * bool(re.fullmatch('(?:them )?each(?: one| of them)?|every .+|each .+', m['受']))
        if not 各:
            return None
        尾 = m['尾']
        付 = re.match(f'^ to (?P<客>an? [a-z]+) who (?P<付>pays|paid) (?P<額>{_錢})$', 尾)
        if 尾 and (not 付) and re.search('\\d', 尾):
            return None
        主 = 主 or (_定(m['主']) if len(段們) > 1 else m['主'])
        出.append(f"{主} {_平動(m['動'])} {r[0]} {r[1]} {m['介']} {m['錢']}{各}{('' if 付 else 尾)}")
        if 付:
            出.append(f"{_定(付['客'][0].upper() + 付['客'][1:])} {付['付']} {付['額']}")
        記.append(r)
    前[:] = 記
    return 出

def _併折(帳: list, m) -> str:
    物 = m['物'] or m['物二'] or m['物三'] or m['物四'] or m['物五']
    錢 = F(re.search('\\d+(?:\\.\\d+)?', m['錢'] or m['錢二'] or m['錢三'])[0])
    到 = (m['向'] or m['向二']) == 'to'
    if 物 is None:
        return ''
    中 = [(xs, i, 號, k) for 號, xs, _ in 帳 for i, x in enumerate(xs) if (k := re.search(f'\\b(?P<物>[a-z]+s) (?P<介>for|at) (?:\\$(?P<a>\\d+(?:\\.\\d+)?)|(?P<b>\\d+(?:\\.\\d+)?) dollars?)(?= {_各})', x)) and _單(k['物']) == _單(物)]
    if len(中) != 1:
        return ''
    xs, i, 號, k = 中[0]
    原價 = F(k['a'] or k['b'])
    新 = 錢 if 到 else 原價 - 錢
    if 新 < 0:
        return ''
    寫 = lambda v: str(v) if v.denominator == 1 else f'{float(v):g}'
    xs[i] = xs[i][:k.start()] + f"{k['物']} {k['介']} {寫(新)} dollars" + xs[i][k.end():]
    return f"第 {號} 句的單價 {寫(原價)} → {寫(新)}（每個{('改成' if 到 else '少')} {寫(錢)}）"

def 展開帳(句們: list[str], 併價: bool=True, 補每: bool=True) -> list[tuple[int, list[str], str]]:
    帳, 買賣前, 誰有 = ([], [], {})
    for 號, 原 in enumerate(句們, 1):
        s = _字數.sub(lambda m: str(_十二.index(m[0].lower()) + 2), 原.rstrip('. '))
        出 = [x for _, xs, _ in 帳 for x in xs]
        if (m := _每容.match(s)):
            單 = _單(m['器'])
            形 = m['器'].rsplit(' ', 1)[0] + ' ' if ' ' in m['器'] else ''
            帳.append((號, [f"There are {m['n']} {m['器']}.", f"Each {形}{單} { {'have': 'has', 'carry': 'carries'}.get(m['動'], m['動'] + 's')} {m['物']}."], '一句兩件事拆開'))
            continue
        if (m := _平均.match(s)):
            帳.append((號, [f"The average of {m['n']} {m['物']} is {m['均']}{m['單'] or ''}."], 'average 當動詞用'))
            continue
        if (m := _部分.match(s)) and len(re.findall('\\d+(?:\\.\\d+)?', m['列'])) == int(m['k']) and any(((a := re.match(f"The average of (\\d+) (?:[a-z]+ )*{m['物']} is ", _字數.sub(lambda k: str(_十二.index(k[0].lower()) + 2), x))) and int(a[1]) > int(m['k']) for x in 出)):
            帳.append((號, [f"{m['k']} of the {m['物']} are {m['列']}."], f"{m['k']} 個＝前面說平均的那幾個裡的"))
            continue
        if 併價 and (m := _折.match(s)) and (併 := _併折(帳, m)):
            帳.append((號, [], 併))
            continue
        if (m := _少幾.match(s)):
            候 = [(a, 物們) for a, 物們 in reversed(誰有.items()) if a != m['主'] and m['誰'] in (None, a)]
            if m['物']:
                候 = [(a, {m['物']: 物們[m['物']]}) for a, 物們 in 候 if m['物'] in 物們]
            if 候 and len(候[0][1]) == 1 and (not (m['誰'] and m['物'])):
                誰, 物們 = 候[0]
                物, 哪句 = next(iter(物們.items()))
                帳.append((號, [f"{m['主']} {m['有']} {m['n']} {('fewer' if m['比'] == 'less' else m['比'])} {物} than {誰}."], f'補 {物}、than {誰}，連回第 {哪句} 句'))
                誰有.pop(m['主'], None)
                誰有[m['主']] = {物: 號}
                continue
        if (m := _有幾.match(s)):
            舊 = 誰有.pop(m['主'], {})
            誰有[m['主']] = 舊 | {x: 號 for x in re.findall('\\b\\d+ ((?:[a-z]+ )?[a-z]+s)\\b', s)}
        前 = 買賣前[-1] if 買賣前 else None
        if (每 := re.search(f'\\b(?:{_賣}) (?:each|every) (?!one\\b|of\\b|for\\b|at\\b)(?P<物>[a-z]+)', s)):
            if not 補每 or any((re.search(f"\\b\\d+ [a-z]+ of (?:[a-z]+ )?{_單(每['物'])}", x) for x in 出)):
                帳.append((號, [原], ''))
                continue
        if 前 and re.search(f'\\b(?:{_賣}) (?:all|them|every|each)\\b', s) and any((_單(x) == _單(前[1]) for 物們 in 誰有.values() for x in 物們)):
            帳.append((號, [原], ''))
            continue
        if (新 := _拆買賣(s, 買賣前, None)):
            帳.append((號, [x + '.' for x in 新], '買和賣拆開' + (f'；省掉的東西補成 {買賣前[-1][1]}' if 買賣前 else '') + (f'（前面說過 {前[0]} {前[1]}）' if 前 else '')))
            continue
        帳.append((號, [原], ''))
    return 帳

def 展開(句們: list[str], 併價: bool=True, 補每: bool=True) -> list[str]:
    return [x for _, xs, _ in 展開帳(句們, 併價, 補每) for x in xs]

def 補部位數(題: str) -> str:
    m = re.search("\\b[Ee]ach of (?:(?P<代>his|her)|(?P<人>[A-Z][a-z]+)'s) (?P<部>[a-z]+)\\b", 題)
    if not m or re.search(f"(?i)\\b(?:\\d+|one|two|both|left|right|other|broken) (?:[a-z]+ )?{_單(m['部'])}", 題):
        return 題
    import 句子成分
    from 分層 import 常識工具
    from 常識 import 集合
    幾 = 常識工具.查('person', _單(m['部']))
    人 = [m['人']] if m['人'] else sorted({w for w in re.findall('\\b[A-Z][a-z]+\\b', 題[:m.start()]) if 句子成分.是人名(w, 題)})
    if not 幾 or 幾[0] < 2 or len(人) != 1:
        return 題
    是什麼 = re.findall(f"\\b{人[0]}(?: is| was|,) (?:an?|the|his|her) (?:[a-z]+ )*?([a-z]+)(?=[,.]| (?:who|with|that)\\b)|\\b(?:[Aa]n?|[Tt]he|[Hh]is|[Hh]er|[Mm]y|[Oo]ur|[A-Z][a-z]+'s) (?:[a-z]+ )*?([a-z]+),? (?:named |called )?{人[0]}\\b", 題)
    if any((w and 集合.屬於(w, 'animal').get('值') == 1 for x in 是什麼 for w in x)):
        return 題
    頭 = max((x.end() for x in re.finditer('[.!?]\\s+', 題[:m.start()])), default=0)
    return f"{題[:頭]}{人[0]} has {幾[0]} {m['部']}. {題[頭:]}"

def 照題(題: str) -> str:
    片 = re.split('(?<=[.!?])\\s+', 題.strip())
    k = next((i for i, x in enumerate(片) if x.endswith('?') or re.match('(?:Find|What|How|Calculate|Determine|If)\\b', x)), len(片))
    if not 1 <= k:
        return 題
    問折前 = re.search('\\b(?:sav(?:e|es|ed|ings?)|discount(?:s|ed)?|off|before|original(?:ly)?|regular|usual(?:ly)?|without|less|reduc\\w+)\\b', re.sub('\\bafter (?:the |a )?discounts?\\b', '', ' '.join(片[k:])), re.I)
    新 = 展開(片[:k], 併價=not 問折前, 補每=not re.search('\\b(?:profits?|loss|gain|earnings?)\\b', ' '.join(片[k:]), re.I))
    return ' '.join(新 + 片[k:]) if 新 != 片[:k] else 題
