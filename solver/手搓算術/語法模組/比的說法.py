# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 詞形
import 題文正規
from 分層.詞形 import 詞組單數
_人 = '(?:(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Mm]y) [a-z]+(?: [a-z]+)??|Team [A-Z]|(?!(?:The|His|Her|Their|My|An?)\\b)[A-Z][a-z]+)'
_數 = '(?:\\d+(?:\\.\\d+)?|half|twice|thrice)'
_多 = {'more': 'more', 'higher': 'more', 'greater': 'more', 'larger': 'more', 'bigger': 'more', 'better': 'more', 'less': 'fewer', 'fewer': 'fewer', 'lower': 'fewer', 'smaller': 'fewer', 'worse': 'fewer'}
_向 = '|'.join(_多)
_差多少 = re.compile(f'^By how (?:many (?P<單>[a-z]+)|much) (?P<是>is|was|are|were) (?P<甲>{_人}) (?P<比>[a-z]+er) than (?P<乙>{_人})\\?$')
_為了 = re.compile('\\b(?:number of [a-z]+ .+ (?P<動>[a-z]+ed|brought|made|bought|got)) to (?P<做>[a-z]+)\\?$')

@lru_cache(256)
def _做什麼(名: str) -> tuple:
    from 詞網帳 import wn
    出 = []
    for s in wn.synsets(名, 'n')[:4]:
        for 字 in (x for x in s.lemmas() if x.name().lower() == 名):
            出 += [r.name() for r in 字.derivationally_related_forms() if r.synset().pos() == 'v' and r.name()[:4] == 名[:4] and r.name().isalpha()]
    return tuple(dict.fromkeys(出))

@lru_cache(1)
def _就是幾個() -> dict:
    return json.loads((Path(__file__).parent / '問什麼.json').read_text(encoding='utf-8'))['就是幾個']

def _度量(單: str) -> bool:
    from 詞網帳 import wn
    s = wn.synsets(單, 'n')[:1]
    return bool(s) and any((h.name() in ('unit_of_measurement.n.01', 'time_period.n.01') for p in s[0].hypernym_paths() for h in p)) and (單 not in ('point', 'points'))

def _換名字(句們: list, 名: str) -> list | None:
    全 = ' '.join(句們)
    原 = next((v for v in _做什麼(名) if re.search(f"\\b(?:{'|'.join(map(re.escape, 詞形.詞形們(v) | {v}))})\\b", re.sub(f'\\b{名}s?\\b', '', 全))), next(iter(_做什麼(名)), ''))
    過 = 詞形.動詞變化(原).get('過') if 原 else ''
    單們 = {m[1] for m in re.finditer(f'\\b{名}s? (?:is|was|were|are|exceed(?:s|ed)?)\\b[^.?]*?\\d+ (?:more |fewer |less )?([a-z]+)', 全)} - {*_多, 'times', 'and', 'but'}
    單 = 單們.pop() if len(單們) == 1 else _就是幾個().get(名, '') if not 單們 else ''
    if not 過 or not 單 or _度量(單):
        return None
    主 = f"(?P<甲>{_人})'s {名}s?"
    他 = f"(?P<乙>{_人})'s(?: {名}s?)?"
    式們 = [(f'{主} (?:exceed(?:s|ed)?|top(?:s|ped)?) {他} by (?P<數>\\d+)(?: {單})?\\.', lambda m: f"{m['甲']} {過} {m['數']} more {單} than {m['乙']}."), (f'{主} (?:is|was|were|are) (?P<數>\\d+)(?: {單})? (?P<向>{_向})(?: {單})? than {他}\\.', lambda m: f"{m['甲']} {過} {m['數']} {_多[m['向']]} {單} than {m['乙']}."), (f'{主} (?:is|was|were|are) (?P<倍>twice|half|\\d+ times)(?: as (?:much|many|high|large|big|great)(?: {單})? as)? {他}\\.', lambda m: f"{m['甲']} {過} {m['倍']} as many {單} as {m['乙']}."), (f'{主} (?:is|was|were|are) (?P<數>\\d+)(?: {單})?(?P<尾>(?: and (?!.*{名}).*)?)\\.', lambda m: f"{m['甲']} {過} {m['數']} {單}{m['尾']}."), (f'What (?:is|was|were|are) {主}\\?', lambda m: f"How many {單} did {_小(m['甲'])} {原}?"), (f'How (?:many|much) (?:{單} )?(?P<向>{_向})(?: {單})? (?:is|was|were|are) {主} than {他}\\?', lambda m: f"How many {_多[m['向']]} {單} did {_小(m['甲'])} {原} than {m['乙']}?"), (f'How (?:many|much) (?:{單} )?(?P<向>{_向})(?: {單})? (?:is|was|were|are) {主}\\?', lambda m: f"How many {_多[m['向']]} {單} did {_小(m['甲'])} {原}?"), (f'By how (?:many {單}|much) (?:does|did|do) {主} exceed {他}\\?', lambda m: f"How many more {單} did {_小(m['甲'])} {原} than {m['乙']}?")]
    出 = []
    for 句 in 句們:
        if re.search(f'\\b{名}s?\\b', 句) and (not re.search(f'\\bdid (?:{_人}|they|both|the two) {名}\\b', 句)):
            句 = next((做(m) for 式, 做 in 式們 if (m := re.fullmatch(式, 句))), None)
            if 句 is None:
                return None
        出.append(句)
    return _說成同一件事(出, 原, 單)

def _說成同一件事(句們: list, 原: str, 單: str) -> list:
    from 詞網帳 import wn
    同 = {x.name() for s in wn.synsets(原, 'v') for x in s.lemmas()} - {原}
    別 = {詞形.動詞原形(m[1]) for 句 in 句們 for m in re.finditer(f'\\b([a-z]+) (?:\\d+ )?(?:more |fewer )?{單}\\b', 句)} & 同
    if len(別) != 1:
        return 句們
    新 = 詞形.動詞變化(next(iter(別)))
    舊 = 詞形.動詞變化(原)
    return [re.sub(f'\\bdid (.+?) {原}\\b', f'did \\1 {next(iter(別))}', re.sub(f"\\b{舊['過']}\\b", 新['過'], 句)) for 句 in 句們]

def _小(誰: str) -> str:
    return re.sub('^(The|His|Her|Their|My)\\b', lambda m: m[0].lower(), 誰)
_倍字 = {'double': 'twice', 'twice': 'twice', 'triple': '3 times', 'quadruple': '4 times'}
_倍他 = re.compile(f'\\b(?P<前>(?P<主>{_人}|[Aa]n? [a-z]+) (?P<動>weighs?|weighed|costs?|has|have|had|holds?|held|earns?|earned|[a-z]+ed)) (?P<倍>double|triple|quadruple|twice) (?P<乙>that|(?:the [a-z]+|[A-Z][a-z]+))(?=[.,;]|$)')
_長字 = re.compile('\\b(?:longer|shorter|as long)\\b')

def _省掉的東西(題: str) -> str:
    物 = {m[1] for m in re.finditer("\\b[A-Z][a-z]+'s ([a-z]+)\\b", 題) if m[1] not in _不是東西}
    if len(物) != 1:
        return 題
    return re.sub(f"\\b([A-Z][a-z]+'s)(?= (?:{'|'.join(_不是東西)})\\b|[.,?])", f'\\1 {物.pop()}', 題)
_不是東西 = ('has', 'have', 'had', 'holds', 'held', 'is', 'was', 'are', 'were', 'contains', 'weighs', 'costs', 'by')

def _倍的(句們: list) -> list:
    出, 前主 = ([], '')
    for 句 in 句們:
        段們 = re.split('(, and |, but |; |, )', 句)
        for i, 段 in enumerate(段們):
            if (m := _倍他.search(段)):
                乙 = 前主 if m['乙'] == 'that' else m['乙']
                if 乙 and 乙.lower() != m['主'].lower():
                    段們[i] = f"{段[:m.end('前')]} {_倍字[m['倍']]} as much as {乙}{段[m.end():]}"
            if (m := re.match(f'({_人}|[Aa]n? [a-z]+) [a-z]+ ', 段)):
                前主 = re.sub('^(?:The|An?|an?) ', 'the ', m[1])
        出.append(''.join(段們))
    return 出

def _問的(句們: list) -> list:
    *前, 問 = 句們
    文 = ' '.join(前)
    if (m := re.fullmatch(f'How heavy (?:is|was) (?P<甲>{_人}|it)\\?', 問)) and len((單 := set(re.findall('\\bweigh(?:s|ed)? \\d+(?:\\.\\d+)? (?!times)([a-z]+)', 文)))) == 1:
        問 = f"How many {單.pop()} does {m['甲']} weigh?"
    elif (m := re.fullmatch('(?:What|How much) (?:do|did) (?P<甲>they|(?:the|all) (?:two|three|four|five|\\d)) weigh (?P<尾>together|altogether|in all|in total)\\?', 問)) and len((單 := set(re.findall('\\bweigh(?:s|ed)? \\d+(?:\\.\\d+)? (?!times)([a-z]+)', 文)))) == 1:
        問 = f"How many {單.pop()} do they weigh {m['尾']}?"
    elif (m := re.fullmatch('(?:How (?:many (?P<單>[a-z]+)|much) do the (?P<物>[a-z]+)s weigh (?P<尾>together|altogether|in all|in total)|What is (?:their|the) (?:total|combined) weight(?: of the [a-z]+)?)\\?', 問)) and len((單 := set(re.findall('\\bweigh(?:s|ed)? \\d+(?:\\.\\d+)? (?!times)([a-z]+)', 文)))) == 1 and (len((主們 := re.findall(f'((?:[Tt]he|[Aa]n?) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z]\\b)?) weighs? ', 文))) > 1) and (not m['物'] or all(((x.split()[0].lower() if re.search(' [A-Z]$', x) else x.split()[-1]) == m['物'] for x in 主們))):
        誰們 = ' and '.join(dict.fromkeys((re.sub('^(?:The|An?|an?) ', 'the ', x) for x in 主們))) if m['物'] and (not re.search(' [A-Z]$', 主們[0])) else 'they'
        問 = f"How many {單.pop()} do {誰們} weigh {m['尾'] or 'together'}?"
    elif (m := re.fullmatch(f'How (?P<多少>many [a-z]+|much) (?P<比>[a-z]+er) (?P<是>is|was|are|were) (?P<甲>{_人})\\?', 問)):
        們 = {_小(x) for x in re.findall(f'\\b(?:than|as) ({_人})', 文)} | {_小(x) for x in re.findall(f'({_人}) (?:is|was) (?:\\d|twice|half|[a-z]+ times)', 文)}
        if len(們) == 2 and _小(m['甲']) in 們:
            問 = f"{問[:-1]} than {(們 - {_小(m['甲'])}).pop()}?"
    elif re.fullmatch('What (?:is|was) the difference in (?:price|cost|their prices)\\?', 問) and len((價 := re.findall(f'\\b([Aa]n? [a-z]+|{_人}) costs? \\$?(\\d+(?:\\.\\d+)?)', 文))) == 2 and (len(re.findall('\\d+(?:\\.\\d+)?', 文)) == 2) and (價[0][1] != 價[1][1]):
        貴, 便宜 = (re.sub('^(?:The|An?|an?) ', 'the ', x[0]) for x in sorted(價, key=lambda x: -float(x[1])))
        問 = f'How much more does {貴} cost than {便宜}?'
    elif (m := re.fullmatch(f'What (?:is|was) the length of (?P<甲>{_人}|the [a-z]+ [a-z]+)\\?', 問)) and _長字.search(文) and (len((單 := set(re.findall('\\b\\d+(?:\\.\\d+)? (miles?|feet|meters?|inches|yards?|kilometers?|centimeters?)\\b', 文)))) == 1):
        問 = f"How many {單.pop()} long is {m['甲']}?"
    return [*前, 問]
_幾倍長 = re.compile(f'^(?P<甲>(?:An?|The) [a-z]+ (?P<東西>[a-z]+)) (?P<是>is|was) (?P<倍>half|twice|\\d+ times|(?:one|two|three)[- ][a-z]+) as (?P<比>long|tall|heavy|wide|old|high|deep)\\.$')

def _跟前一個比(句們: list) -> list:
    出 = []
    for 句 in 句們:
        m = _幾倍長.match(句)
        前 = m and 出 and re.match(f"(?:An?|The) (?P<誰>[a-z]+ {m['東西']}) (?:is|was) .*\\b{m['比']}\\b", 出[-1])
        出.append(f"{句[:-1]} as the {前['誰']}." if 前 and 前['誰'] not in m['甲'] else 句)
    return 出
_算出來 = re.compile('^(?P<倍>[Tt]wice|[Hh]alf|\\d+ times) as many (?P<甲>[a-z]+) as (?P<乙>[a-z]+),? (?P<加>minus|less|plus) (?P<數>\\d+),? (?:gives?|makes?|is|equals?) (?P<得>\\d+)(?: (?P=甲))?\\.$')

def _寫成幾倍少幾(句: str) -> str:
    m = _算出來.match(句)
    return f"There are {m['得']} {m['甲']}. The number of {m['甲']} is {m['數']} {('more' if m['加'] == 'plus' else 'less')} than {m['倍'].lower()} the number of {m['乙']}." if m else 句
_比幾 = '(?:\\w+ (?:more|fewer|less)|(?:\\w+ times|twice|half) (?:as (?:many|much)|more))'
_哪樣 = '(?!(?:than|as)\\b)[a-z]+(?: (?!(?:than|as|and|but)\\b)[a-z]+)?'
_跟他 = f'(?:than|as) {_人}(?: (?:does|did|has|had))?'
_一起跟誰比 = re.compile(f'^(?P<誰>(?:{_人}|He|She|They|An? (?:[a-z]+ )?[a-z]+) [a-z]+) (?P<一>{_比幾}) (?P<甲>{_哪樣})(?P<先> {_跟他})?,? (?:and|but) (?P<二>{_比幾}) (?P<乙>{_哪樣})(?P<後> {_跟他})?\\.$')
_那麼多個 = re.compile(f'\\bthan the number of (?P<物>[a-z]+(?: [a-z]+)??) (?:that )?(?P<誰>{_人}|he|she|they) (?P<做>[a-z]+)(?=[.,?])')
_倍的個數 = re.compile(f'(?<!than )\\b(?P<倍>twice|half|(?:\\d+|[a-z]+) times) the (?:number|amount) of (?P<物>[a-z]+(?: [a-z]+)??) (?:that )?(?P<誰>{_人}|he|she|they) (?P<有>has|had|have)(?=[.,?])')

def _跟誰比說全(句: str) -> str:
    if (m := _一起跟誰比.match(句)) and bool(m['先']) != bool(m['後']) and (m['甲'] != m['乙']) and all((_有數(x.split()[0]) or x.split()[0] in ('twice', 'half') for x in (m['一'], m['二']))):
        物 = m['乙'].split()
        甲 = f"{m['甲']} {物[-1]}" if len(物) == 2 and ' ' not in m['甲'] and (詞組單數(m['甲']) == m['甲']) else m['甲']
        他 = (m['先'] or m['後']).split(' ', 2)[2]
        誰們 = (m['誰'], re.sub('^An? ', 'The ', m['誰']))
        return ' '.join((f"{誰} {比} {樣} {('as' if ' as ' in 比 else 'than')} {他}." for 誰, 比, 樣 in zip(誰們, (m['一'], m['二']), (甲, m['乙']))))
    if (m := _那麼多個.search(句)) and m['誰'] in ('he', 'she', 'they') and (m['做'] in ('has', 'have', 'had')) and (前 := re.search(f"\\b{m['做']} (?:\\w+ )?(?:more|fewer|less) (?P<物>[a-z ]+) $", 句[:m.start()])) and (前['物'] != m['物']):
        return f"{句[:m.start()]}than {m['物']}{句[m.end():]}"
    if (m := _那麼多個.search(句)) and re.search(f"\\b(?:{m['做']}) (?:\\w+ )?(?:more|fewer|less) {m['物']} $", 句[:m.start()]):
        return f"{句[:m.start()]}than {m['誰']}{句[m.end():]}"
    return _倍的個數.sub(lambda m: f"{m['倍']} as many {m['物']} as {m['誰']} {m['有']}", 句)
_他有幾個 = re.compile('(?P<前>\\b(?:more|fewer|less|as many) (?P<物>[a-z]+(?: (?!(?:than|as)\\b)[a-z]+)?) (?:than|as) [^,.?]+, who [a-z]+ (?P<數>\\d+|[a-z-]+))(?=[.,?])')

def _省的名詞(句: str) -> str:
    import 詞形通用

    def 補(m):
        *樣, 物 = m['物'].split()
        幹 = (詞形.查詞形(物) or {}).get('幹') or 物
        return ' '.join([m['前'], *樣, 詞形通用.生(幹, 'n', '單' if m['數'].lower() in ('1', 'one') else '複')]) if _有數(m['數']) else m[0]
    return _他有幾個.sub(補, 句)

def _一種寫法(句: str) -> str:
    句 = re.sub('\\b([a-z]+)-(ups|outs|ins)\\b', '\\1\\2', 句)
    句 = re.sub('^(?:Along|Combined) with (?=(?:[A-Z][a-z]+|(?:[Hh]is|[Hh]er) [a-z]+), they (?:ha|own))', 'Together with ', 句)
    句 = re.sub(f'\\b(twice|double|thrice|triple) what ({_人}) (?:does|did|do|earns|earned|has|had|makes|made)\\b', lambda m: f"{_倍字.get(m[1], '3 times')} as much as {m[2]}", 句)
    句 = re.sub('^(How many (?:more|fewer) [a-z]+(?: [a-z]+)? than [a-z]+(?: [a-z]+)?) (are|were) (?=(?:in|on|at) )', '\\1 \\2 there ', 句)
    return re.sub('^(How many more [a-z]+ (?:does|do|did) .+?) more than ', '\\1 than ', 句)

def _是多長(句們: list) -> list:
    if not _長字.search(' '.join(句們)):
        return 句們
    return [re.sub('^((?:The|An?|His|Her) [a-z ]+? (?:is|was) \\d+(?:\\.\\d+)? (?:miles?|feet|meters?|inches|yards?|kilometers?|centimeters?))\\.$', '\\1 long.', x) if not re.match('\\S+ (?:perimeter|length|width|height|depth|distance|circumference|radius|diameter|side|edge)\\b', x) else x for x in 句們]

def _有數(字: str) -> bool:
    import 數
    return bool(數.吃數(字.lower()))

def _少了幾個(句們: list) -> list:
    出 = []
    for 句 in 句們:
        m = re.fullmatch('The number of (?P<物>[a-z]+) (?:is|was) (?P<數>\\d+) (?P<向>less|fewer|more)\\.', 句)
        前 = m and 出 and _有數(出[-1].split()[0]) and re.fullmatch('[\\w-]+ (?P<物>[a-z]+) (?P<做>(?!are|were|is|was)[a-z]+(?: (?:to|in|at|from) the [a-z]+)?)\\.', 出[-1])
        出.append(f"{m['數']} {_多[m['向']]} {m['物']} than {前['物']} {前['做']}." if 前 and 前['物'] != m['物'] else 句)
    return 出

def 照題(題: str) -> str:
    原來 = 題文正規.切句(題)
    題 = ' '.join((_一種寫法(_跟誰比說全(_寫成幾倍少幾(_省的名詞(x)))) for x in 原來))
    句們 = _問的(_少了幾個(_是多長(_倍的(_跟前一個比(題文正規.切句(_省掉的東西(題)))))))
    新 = [f"How many {m['單'] or ''} {m['比']} {m['是']} {m['甲']} than {m['乙']}?" if (m := _差多少.match(x)) and m['單'] else x for x in 句們]
    if (m := _為了.search(新[-1])) and 詞形.動詞原形(m['動']) and (not re.search(f"\\b(?:{'|'.join(詞形.詞形們(m['做']) | {m['做']})})\\b", ' '.join(新[:-1] + [新[-1][:m.start('做')]]).replace(f" to {m['做']}", ''))):
        新[-1] = 新[-1][:m.end('動')] + '?'
    全 = ' '.join(新)
    for 名 in dict.fromkeys((m[1] for m in re.finditer("'s ([a-z]+?)s? (?:is|was|were|are|exceed(?:s|ed)?|top(?:s|ped)?|than)\\b", 全))):
        主們 = {_小(m[1]) for m in re.finditer(f"({_人})'s {名}", 全)}
        if len(主們) > 1 or (len(主們) == 1 and re.search("'s (?:[a-z]+ )?than |than [^.?]*'s\\b|exceed", 全)):
            新 = _換名字(新, 名) or 新
    return 題 if 新 == 原來 else ' '.join(新)
