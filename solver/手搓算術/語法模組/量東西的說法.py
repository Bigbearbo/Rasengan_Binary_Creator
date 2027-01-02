# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數詞
_多字 = '|'.join(sorted((k for k, v in 數詞.整數詞(百=False, 打=False).items() if v > 1), key=len, reverse=True))
_數 = '\\d+(?:\\.\\d+)?(?:/\\d+)?'
_比 = {'heavier': '重', 'lighter': '重', 'longer': '長', 'shorter': '長', 'taller': '高', 'wider': '寬', 'deeper': '深', 'higher': '高'}
_量法 = {'long': '長', 'tall': '高', 'wide': '寬', 'deep': '深', 'high': '高'}
_一量 = re.compile(f"\\b(?P<冠>(?:[Aa]n?|[Tt]he|[Oo]ne|[Aa]nother|His|Her|[A-Z][a-z]+'s) |(?=[A-Z][a-z]+ weighs))(?P<名>[A-Za-z][a-z -]*?) (?:weighs (?P<重>{_數}) [a-z]+|[a-z]+ (?P<長>{_數}) [a-z]+ (?P<哪>long|tall|wide|deep|high))(?= and |\\.|,)")
_接 = '(?:(?:when |if )?(?:they are )?(?:placed|laid|put|lined up|set)? ?end to end|in a (?:line|row))'

def _複(w: str) -> str:
    return w + 'es' if re.search('(?:s|x|ch|sh)$', w) else w[:-1] + 'ies' if re.search('[^aeiou]y$', w) else w + 's'

def _量過的(句們: list) -> list:
    return [{**m.groupdict(), '冠': m['冠'].strip()} for s in 句們 for m in _一量.finditer(s)]

def _逐句(題: str) -> str:
    題 = re.sub(f'\\b(has|have|had|buys|bought|uses|used) an? ({_數})-([a-z]+)(?:-long)? ([a-z]+) and an? ({_數})-\\3(?:-long)? \\4(?=\\.)', lambda m: f'{m[1]} 2 {_複(m[4])}. One {m[4]} is {m[2]} {_長單位(m[3])} long. The other {m[4]} is {m[5]} {_長單位(m[3])} long' if _長單位(m[3]) else m[0], 題)
    題 = re.sub(f'\\b(cuts?) off ({_數} [a-z]+) from (?:one|the|an) end(?: of (it|the [a-z]+))?(?=\\.)', lambda m: f"{m[1]} {m[2]} off {m[3] or 'it'}", 題)
    題 = re.sub(f'\\b(cuts?) an? ({_數})-([a-z]+)(?:-long)? piece (?:from|off|off of) (it|the [a-z]+)(?=\\.)', lambda m: f'{m[1]} {m[2]} {_長單位(m[3])} off {m[4]}' if _長單位(m[3]) else m[0], 題)
    題 = re.sub("\\bHow long is the ([a-z]+) (?:that is |that's )?left\\?", 'How long is the \\1 now?', 題)
    題 = re.sub('\\b(\\d+ [a-z]+s) (?:just )?like (?:it|this|that)(?= )', '\\1', 題)
    題 = re.sub(f'\\bcovered (with|by) ({_數})-([a-z]+) square ([a-z]+s)\\b', lambda m: f'covered {m[1]} square {m[4]} with sides of {m[2]} {m[3]}', 題)
    題 = re.sub('\\b(?:is|was) (?:covered|tiled|paved) (?:by|with) (\\d+ rows of \\d+ )(?:square )?(?=[a-z]+s\\b)', 'has \\1', 題)
    題 = re.sub('\\b(\\d+ rows) of (?:square )?([a-z]+s) with (\\d+) (?:\\2 )?in each row\\b', '\\1 with \\3 \\2 in each row', 題)
    題 = re.sub('\\b(Each [a-z]+) is (\\d+ square [a-z]+)(?=\\.)', '\\1 has an area of \\2', 題)
    題 = re.sub(', with no (?:gaps|overlaps|spaces)(?: (?:or|and) (?:gaps|overlaps|spaces))?(?: between them)?(?=[.?])', '', 題)
    return re.sub(f'\\bHow many ({_數})-([a-z]+) square ([a-z]+s) (?:(?:are|will be) needed(?: to (?:cover|fill) (?:it|the [a-z]+))?|(?:cover|fill) (?:it|the [a-z]+))\\?', 'It is covered with square \\3 with sides of \\1 \\2. How many \\3 are needed?', 題)

def _長單位(w: str) -> str:
    import 換成問的單位
    if not (換成問的單位.倍(w, 'meter') or 換成問的單位.倍(w, 'inch')):
        return ''
    return {'foot': 'feet', 'inch': 'inches'}.get(w, w if w.endswith('s') else w + 's')

def _方格(題: str) -> str:
    if not re.search('\\bunit squares?\\b', 題):
        return 題
    題 = re.sub('\\b(\\d+) rows of unit squares and (\\d+) columns\\b', '\\1 rows with \\2 squares in each row', 題)
    題 = re.sub('\\b(\\d+) rows of unit squares with (\\d+) squares in each row\\b', '\\1 rows with \\2 squares in each row', 題)
    題 = re.sub('\\bis (?:made|made up) of (?=\\d+ rows)', 'has ', 題)
    題 = re.sub('\\bWhat is (?:its|the) area(?: of (?:the|this) [a-z]+)?(?: in (?:square units|unit squares))?\\?|\\bHow many unit squares (?:cover|fill|are in|make up) the [a-z]+\\?', 'How many squares are there?', 題)
    return re.sub('\\bunit squares\\b', 'squares', 題)

def _分得清(題: str, 們: list) -> str:
    import 詞形
    裝 = [m for x in 們 if (m := re.fullmatch('([a-z]+) of ([a-z]+)', x['名']))]
    if len(裝) < 2 or len({m[1] for m in 裝}) != 1 or len({m[2] for m in 裝}) != len(裝):
        return 題
    for m in 裝:
        單 = 詞形.幹(m[2]) or m[2]
        題 = re.sub(f'\\b{m[1]}s of {m[2]}\\b', f'{單} {m[1]}s', 題, flags=re.I)
        題 = re.sub(f'\\b(?:(a)n? )?{m[1]} of {m[2]}\\b', lambda k, m=m, 單=單: (f"{k[1]}{('n' if 單[0] in 'aeiou' else '')} " if k[1] else '') + f'{單} {m[1]}', 題, flags=re.I)
    return 題

def 照題(題: str) -> str:
    新 = _方格(_逐句(題))
    if not re.search('\\b(?:weighs?|weights?|long|tall|wide|deep|high|heavier|longer)\\b', 新):
        return 新
    import 題文正規
    *前, 問 = 題文正規.切句(新)
    們 = _量過的(前)
    if (改 := _分得清(新, 們)) != 新:
        新 = 改
        *前, 問 = 題文正規.切句(新)
        們 = _量過的(前)
    哪種 = lambda x: '重' if x['重'] else _量法[x['哪']]
    叫 = lambda x: ('the ' if x['冠'].lower() in ('a', 'an', 'the', 'one') else 'the other ' if x['冠'].lower() == 'another' else x['冠'] + ' ') + x['名'] if x['冠'] else x['名']
    問 = re.sub('^How much (longer|taller|wider|deeper|higher) did ((?:the|his|her) [a-z][a-z -]*?) (?!than\\b)[a-z]+(?= than |\\?)', 'How much \\1 is \\2', 問)
    if (m := re.fullmatch('(How much (heavier|lighter|longer|shorter|taller|wider|deeper|higher) is (?:the|his|her) ([a-z][a-z -]*?))\\?', 問)) and ' than ' not in 問:
        同 = [x for x in 們 if 哪種(x) == _比[m[2]]]
        別 = [x for x in 同 if x['名'] != m[3]]
        if len(同) == 2 and len(別) == 1:
            問 = f"{m[1].replace('How much higher', 'How much taller')} than {叫(別[0])}?"
    elif re.fullmatch('What is the difference (?:in|between) (?:their|the) (?:weights?|lengths?|heights?)(?: of the [a-z ]+)?\\?', 問) and len(們) == 2 and (哪種(們[0]) == 哪種(們[1])):
        大, 小 = sorted(們, key=lambda x: -float(x['重'] or x['長']))
        問 = f"How much { {'重': 'heavier', '長': 'longer', '高': 'taller', '寬': 'wider', '深': 'deeper'}[哪種(們[0])]} is {叫(大)} than {叫(小)}?"
    elif (m := re.fullmatch(f'How long (?:are (?P<n>\\d+) (?P<物>[a-z]+s)(?: of (?:that|this) length)?|is an? (?:line|row|chain|strip) of (?P<n2>\\d+) (?P<物2>[a-z]+s))(?: {_接})?\\?', 問)):
        n, 物 = (m['n'] or m['n2'], m['物'] or m['物2'])
        單 = [x for x in 們 if 哪種(x) == '長' and _複(x['名']) == 物]
        if len(單) == 1:
            前 = [re.sub(f"^(?:One|A|An) {單[0]['名']} is ", f"Each {單[0]['名']} is ", s) for s in 前]
        if len(單) == 1 or any((re.match(f'Each {物[:-1]} is {_數} ', s) for s in 前)):
            問 = f'There are {n} {物}. How long are the {物} in total?'
    elif re.fullmatch(f'What is (?:their (?:total|combined) length|the (?:total|combined) length of (?:his|her|their|the) (?:(?:{_多字}|\\d+) )?[a-z]+s)\\?|How long are (?:they|both(?: [a-z]+)?|(?:the )?(?:(?:{_多字}|\\d+) )?[a-z]+) (?:together|altogether|combined|{_接})\\?', re.sub('(?: right)? now\\?$', '?', 問)):
        長們 = [x for x in 們 if 哪種(x) == '長']
        頭 = {x['名'].split()[-1] for x in 長們}
        說 = re.search(f'\\b({_多字}|both|\\d+)\\b', 問)
        if len(長們) > 1 and len(頭) == 1 and (not 說 or {'both': 2, **數詞.整數詞(百=False, 打=False)}.get(說[1], 說[1]) in (len(長們), str(len(長們)))):
            問 = f'How long are the {_複(頭.pop())} in total?'
    elif (m := re.fullmatch('How much (?:of the )?([a-z]+) is left\\?', 問)) and any((哪種(x) == '長' and x['名'].split()[-1] == m[1] for x in 們)):
        問 = f'How long is the {m[1]} now?'
    elif (m := re.search('\\b[Hh]ow many (laps|times around)\\b', 問)) and (道 := [i for i, s in enumerate(前) if re.match(f'An? [a-z ]*(?:track|path|loop|circuit) is {_數} [a-z]+ long\\.$', s)]) and (len(道) == 1):
        前[道[0]] = re.sub('^.* is (\\S+ [a-z]+) long\\.$', 'Each lap is \\1 long.', 前[道[0]])
        動 = next((k[1] for s in 前 if (k := re.search(f' ([a-z]+?)(?:e?s|ed)? {_數} [a-z]+(?: by going)?(?: around [a-z ]+)?\\.$', s))), '')
        問 = re.sub('\\b(?:make|complete|do|finish)(?=\\?)', 動, 問) if 動 else 問
        前 = [re.sub(f'(?<=\\d )([a-z]+) (?:by going )?around (?:it|the [a-z]+)(?=\\.)', '\\1', s) for s in 前]
    if len(們) == 1 and ' ' in 們[0]['名'] and (m := re.search(f'\\b(?:both|the (?:{_多字}|\\d+)) ([a-z]+)\\b', 問)) and (m[1] == _複(們[0]['名'].split(' of ')[0].split()[-1])) and (not re.search(f'\\b(?:\\d+|{_多字}) (?:[a-z]+ )?{m[1]}\\b', ' '.join(前))) and (len({k[1] for k in re.finditer(f"\\b([a-z]+) {們[0]['名'].split()[-1]}\\b", ' '.join(前)) if k[1] not in ('a', 'an', 'the')}) < 2):
        from 事實種類 import 分不清, 題目沒說
        raise 分不清(題目沒說(f"只說了 {們[0]['名']} 多{('重' if 們[0]['重'] else '長')}，另外的沒說"))
    重們 = [x for x in 們 if x['重']]
    if len(重們) == 2 and (m := re.fullmatch('How much do both (?:of the )?([a-z]+) weigh(?: (?:together|altogether|in all|in total))?\\?', 問)):
        問 = f'How much do the two {m[1]} weigh together?'
    if len(重們) > 1 and (m := re.fullmatch(f'What is (?:their (?:total|combined) weight|the (?:total|combined) weight of (?P<誰>them|(?:the |both |all )*(?:(?:{_多字}|\\d+) )?[a-z]+))\\?|How much do (?P<他>they) weigh(?: (?:together|altogether|in all|in total|combined))?\\?', 問)):
        頭 = {x['名'].split()[-1] for x in 重們}
        誰 = m['誰'] if m['誰'] and m['誰'] != 'them' else f'the {_複(頭.pop())}' if len(頭) == 1 else ' and '.join([', '.join(map(叫, 重們[:-1])), 叫(重們[-1])])
        問 = f'How much do {誰} weigh together?'
    return ' '.join([*前, 問])
