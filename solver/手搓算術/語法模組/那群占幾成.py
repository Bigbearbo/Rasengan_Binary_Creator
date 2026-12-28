# -*- coding: utf-8 -*-
import re
import 詞形
import 題文正規
from 常識.兩半 import 另一種
from 基本.換寫 import 如果問
_數 = '\\d[\\d,]*'
_成 = '(?:\\d+(?:\\.\\d+)?%|\\d+ percent|\\d+/\\d+|(?i:half|(?:one|two|three)[- ](?:thirds?|quarters?|fourths?|fifths?|tenths?)))'
_群 = "(?:[Aa]n?|[Tt]he|[A-Z][a-z]+'s) [a-z]+(?: [a-z]+)??"
_在群 = f'(?: (?:in|on|at|of) (?P<處>{_群}))?'
_做 = '(?P<做>[a-z][^,.]*)'
_是占 = '(?:make|makes|made) up|are|is|were|was|represents?|represented|accounts? for|accounted for'
_全 = '(?:(?:all(?: of)?(?: the)?|the(?: total)?|its|their) )(?P<全>[a-z]+)(?: (?:in|at|of|on) (?:the|this) (?P<群>[a-z]+(?: [a-z]+)?))?'
_幾個 = [re.compile(x) for x in (f'^(?P<處>{_群}) (?:has|had|have) (?P<數>{_數}) (?P<物>[a-z]+)(?: (?:who|that) {_做})?\\.$', f'^In (?P<處>{_群}), (?P<數>{_數}) (?P<物>[a-z]+) {_做}\\.$', f'^There (?:are|were) (?P<數>{_數}) (?P<物>[a-z]+){_在群}(?: (?:who|that) {_做})?\\.$', f'^(?P<數>{_數}) of (?:all )?the (?P<物>[a-z]+){_在群} {_做}\\.$', f'^(?P<數>{_數}) (?P<物>[a-z]+) (?!(?:in|on|at|of|who|that|more|fewer)\\b){_做}\\.$')]
_占 = re.compile(f'^(?:They|These|Those|This|That|It|(?:(?:The|These|Those) )?(?P<指>[A-Za-z]+)) (?:{_是占}) (?P<成>{_成}) of {_全}\\.$')
_先說成 = re.compile(f'^(?:In (?P<處二>{_群}), )?(?P<成>{_成}) of (?:all )?the (?P<全>[a-z]+){_在群} {_做}\\.$')
_那是 = re.compile(f'^(?:That|This|It) (?:is|are|was|equals) (?P<數>{_數}) (?P<物>[a-z]+)\\.$')
_做了幾個 = re.compile(f'^(?P<誰>[A-Z][a-z]+|(?:The|His|Her) [a-z]+) (?P<動>(?:(?:has|have|had) )?[a-z]+(?: away| out)?) {_數} (?P<物>[a-z]+)(?: (?:on|in|at|last|this) [^,.]+| yesterday| today)?(?P<尾>, which (?:is|was) .+)?\\.$')
_那是幾成 = re.compile(f'^(?:This|That|, which) (?:is|was) (?P<成>{_成}|an? (?:third|quarter|fourth|fifth|sixth|eighth|tenth)) of (?:all )?(?P<全>(?:his|her|their|its) [a-z]+)\\.$')
_一句說完 = [(re.compile(x), 換) for x, 換 in ((f'^([^,]*\\d[^,]*), which (?:{_是占}) ({_成} of [^,]+)\\.$', '\\1. This is \\2.'), (f'^({_數} [a-z]+), or ({_成} of [^,]+), ([a-z][^,]*)\\.$', '\\1 \\3. This is \\2.'), (f'^(?:The )?({_數} [a-z]+) (?:who|that) ([a-z][^,]*?) (?:{_是占}) ({_成} of [^,]+)\\.$', '\\1 \\2. This is \\3.'))]

def _做的是幾成(前: str, 後: str) -> str:
    甲, 乙 = (_做了幾個.match(前), _那是幾成.match(後))
    return f"{甲['誰']} {甲['動']} {乙['成']} of {乙['全']}." if 甲 and 乙 and (not re.fullmatch('(?:has|have|had|is|are|was|were)', 甲['動'])) else ''

def _一群東西(字: str) -> bool:
    return 字.endswith('s') and (not 字.endswith('ss')) or 字 in ('people', 'children', 'men', 'women')

def _是那一類(物: str, 全: str) -> bool:
    from 常識 import 集合
    import 詞形
    return 集合.屬於(詞形.幹(物) or 物, 全)['值'] == 1

def _說好(甲: dict, 成: str, 全: str, 群: str, 問: str) -> str:
    處, 做, 物 = (甲.get('處') or '', 甲.get('做') or '', 甲['物'])
    if re.search('\\d', 做):
        return ''
    if 處 and 群 and (處.split(' ', 1)[1] != 群):
        return ''
    if not _一群東西(全) and (not _是那一類(物, 全)):
        if 處 and 處.split(' ', 1)[1] != 全:
            return ''
        處, m = (處 or f'A {全}', re.search('\\b[Hh]ow many ([a-z]+)', 問))
        全 = 物 if 做 else m[1] if m else ''
        if m and (not 做) and (另一種(詞形.幹(物) or 物, 'student') == (詞形.幹(m[1]) or m[1])):
            全 = 'students'
    if not 全 or (做 and 全 != 物) or (not 做 and 全 == 物):
        return ''
    if not 處 and (m := re.search('(?:\\b(?:in|on|at) the ([a-z]+)|\\bdo(?:es)? the ([a-z]+) have)\\?$', 問)):
        處 = f'A {群 or m[1] or m[2]}'
    樣 = 做 or f'are {物}'
    return f"{處[0].upper()}{處[1:]} has some {全}. {甲['數']} of the {全} {樣}. {成} of the {全} {樣}." if 處 else f"There are some {全}. {甲['數']} of the {全} {樣}. {成} of the {全} {樣}."

def 做的是幾成(題: str) -> str:
    if ' of ' not in 題:
        return 題
    句們 = [x.strip() for x in 題文正規.切句(題)]
    for i, x in enumerate(句們):
        if (m := _做了幾個.match(x)) and m['尾'] and _那是幾成.match('This' + m['尾'][len(', which'):] + '.'):
            句們[i:i + 1] = [x[:m.start('尾')] + '.', 'This' + m['尾'][len(', which'):] + '.']
            break
    做成 = [_做的是幾成(甲, 乙) for 甲, 乙 in zip(句們, 句們[1:])]
    return ' '.join([句們[0], *(新 or 舊 for 新, 舊 in zip(做成, 句們[1:]))]) if any(做成) else 題

def _另一半的問句(前句, 物, 全, 問, 處=''):
    if not 物 or not 全:
        return 問
    m = re.fullmatch('(?i)(?:a|an|the) ([a-z]+) (?:has|holds|contains) (?:only )?([a-z]+) and ([a-z]+)\\.', 前句)
    q = re.fullmatch('(?i)How many ([a-z]+) (?:are there|are in (?:the|this) ([a-z]+)|does the ([a-z]+) (?:hold|have now))\\?', 問)
    if not m or not q or (q[2] or q[3] or m[1]).lower() != m[1].lower():
        return 問
    if {物, q[1]} != {m[2], m[3]} or 物 == q[1] or (not all((_是那一類(x, 全) for x in (物, q[1])))):
        return 問
    if 處 and 處.lower().split(' ', 1)[-1] != m[1].lower():
        from 事實種類 import 分不清
        raise 分不清(f'{物} 說的是 {處} 的，問的是 {m[1]} 的，是不是同一群沒說')
    return f'How many {全} are not {物}?'

def 照題(題: str) -> str:
    句們 = [x.strip() for x in 題文正規.切句(如果問(題))]
    句們 = [y.strip() for x in 句們 for y in 題文正規.切句(next((式.sub(換, x) for 式, 換 in _一句說完 if 式.match(x)), x))]
    問 = 句們[-1] if 句們 else ''
    for i, (前, 後) in enumerate(zip(句們, 句們[1:])):
        新 = ''
        甲 = next((m.groupdict() for 式 in _幾個 if (m := 式.match(前))), None)
        if 甲 and (乙 := _占.match(後)) and (not 乙['指'] or 乙['指'].lower() == 甲['物']):
            新 = _說好(甲, 乙['成'], 乙['全'], 乙['群'] or '', 問)
        elif 甲 and (not 甲.get('做')) and (乙 := _先說成.match(後)) and (乙['做'] == f"are {甲['物']}"):
            新 = _說好(甲, 乙['成'], 乙['全'], ((乙['處'] or 乙['處二'] or '').split(' ', 1)[1:] or [''])[0], 問)
        elif (乙 := _先說成.match(前)):
            甲 = next((m.groupdict() for 式 in (_那是, *_幾個) if (m := 式.match(後))), None)
            if 甲 and (甲['物'] == 乙['全'] and 甲.get('做') in (None, 乙['做']) and (甲.get('做') or _那是.match(後)) or (乙['做'] == f"are {甲['物']}" and (not 甲.get('做')))):
                新 = _說好({'數': 甲['數'], '物': 乙['全'], '做': 乙['做'], '處': 乙['處'] or 乙['處二'] or 甲.get('處')}, 乙['成'], 乙['全'], '', 問)
        if 新:
            if i == 1 and len(句們) == 4 and 甲 and (not 甲.get('做')) and ('全' in 乙.re.groupindex):
                問 = _另一半的問句(句們[0], 甲['物'], 乙['全'], 問, 甲.get('處') or '')
                if 問 != 句們[-1]:
                    return ' '.join([新, 問])
            return ' '.join([*句們[:i], 新, *句們[i + 2:]])
    return 題
