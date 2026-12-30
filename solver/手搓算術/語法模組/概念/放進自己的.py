# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_誰的 = "(?:his|her|their|the|a|an|[A-Z][a-z]+'s)"
_在 = '(?:in|on|inside)'
_有 = re.compile(f'(?P<誰>[A-Z][a-z]+(?: [a-z]+)?) (?P<有>has|had|keeps|kept|stores|stored) (?P<幾>\\d+ [^.,\\d]*?) (?P<介>{_在}) (?P<的>{_誰的}) (?P<處>(?:[a-z]+ )?[a-z]+)\\.')
_帶數 = re.compile(f'(?P<前>.+ )(?P<介>to|in|into|on|onto) (?P<的>his|her|their|the) (?P<處>(?:[a-z]+ )?[a-z]+) (?:of|with|that has|which has|containing) (?P<幾>\\d+ [^.,\\d]+)\\.')

def 照題(題: str) -> str:
    import 接基本行
    if 接基本行.中文題(題) or not re.search(f'(?i)\\bhow many\\b[^.?]*\\b{_在} {_誰的} |\\bhow many\\b[^.?]*\\b(?:does|do|did) {_誰的} [a-z ]+(?:have|hold|contain)\\b', 題):
        return 題
    import 文法部件
    import 題文正規
    *身, 問 = 題文正規.切句(題)
    出, 處們, 主人 = ([], [], '')
    for k, 句 in enumerate(身):
        if (兩 := re.fullmatch(f'(?P<誰>[A-Z][a-z]+) (?P<有>has|had) (?P<一>\\d+ (?P<物>[a-z]+)) (?P<介>{_在}) (?P<的>{_誰的}) (?P<處>[a-z]+) and (?P<二>\\d+)(?: (?P=物))? (?P<介二>{_在}) (?P<的二>{_誰的}) (?P<處二>[a-z]+)\\.', 句)):
            if any((_放過(身[k + 1:], 兩[x]) for x in ('處', '處二'))):
                是 = 'were' if 兩['有'] == 'had' else 'are'
                出 += [f"There {是} {兩['一']} {兩['介']} the {兩['處']}.", f"There {是} {兩['二']} {兩['物']} {兩['介二']} the {兩['處二']}."]
                處們 += [兩['處'], 兩['處二']]
                主人 = 兩['誰']
                continue
        if (m := _有.fullmatch(句)) and (not re.search('\\d', m['處'])) and _放過(身[k + 1:], m['處']):
            出.append(f"There {('were' if m['有'] in ('had', 'kept', 'stored') else 'are')} {m['幾']} {m['介']} the {m['處']}.")
            處們.append(m['處'])
            主人 = m['誰'] if re.fullmatch('[A-Z][a-z]+', m['誰']) and m['誰'] not in ('He', 'She', 'They') else ''
        elif (m := re.fullmatch('(?P<頭>(?:A|An|The|His|Her) (?P<處>(?:[a-z]+ )?[a-z]+)) (?P<有>holds|held) (?P<幾>\\d+ [^.,\\d]+)\\.', 句)) and _是地方(文法部件, m['處']) and _放過(身[k + 1:], m['處']):
            出.append(f"{m['頭']} {('has' if m['有'] == 'holds' else 'had')} {m['幾']}.")
            處們.append(m['處'])
        elif (m := _帶數.fullmatch(句)) and _是地方(文法部件, m['處']) and re.search(f"\\b{m['處']}\\b", 問) and re.search('\\b(?:add|adds|added|put|puts|place|places|placed)\\b', m['前']):
            出 = [f"There are {m['幾']} in the {m['處']}.", *出, f"{m['前']}{m['介']} the {m['處']}."]
            處們.append(m['處'])
        else:
            出.append(_叫名字(句, 主人) if 主人 else 句)
            主人 = '' if 出[-1] != 句 else 主人
    處們 = [x for x in 處們 if len({w.lower() for w in re.findall(f"\\b(his|her|their|[A-Z][a-z]+'s) {x}\\b", 題)}) <= 1]
    if len(處們) != len([*filter(None, 處們)]) or not 處們 or (not any((re.search(f'\\b(?:in|on|inside|to|into|onto) {_誰的} ', s) for s in [問]))):
        return 題
    新 = ' '.join([*出, 問])
    新 = re.sub('\\b(\\d+|all) of the (?:borrowed|new|bought|collected) [a-z]+s(?= (?:in|into|on|onto|to|inside) )', '\\1 of them', 新)
    新 = re.sub('\\b(borrows|borrowed)(?= \\d+ [a-z]+(?: and |\\.))', lambda m: 'gets' if m[1] == 'borrows' else 'got', 新)
    for x in 處們:
        新 = re.sub(f"\\b(?:his|her|their|[A-Z][a-z]+'s) {x}\\b", f'the {x}', 新)
    return 新

def _叫名字(句: str, 名: str) -> str:
    if re.search(f'\\b{名}\\b', 句):
        return 句
    m = re.search('\\b(?:[Hh]e|[Ss]he|[Hh]im|[Hh]is|[Hh]er)\\b', 句)
    if not m:
        return 句
    屬 = m[0].lower() == 'his' or (m[0].lower() == 'her' and re.match(' (?!some\\b|a\\b|an\\b|the\\b|to\\b)[a-z]', 句[m.end():]))
    return f"{句[:m.start()]}{名}{(chr(39) + 's' if 屬 else '')}{句[m.end():]}"

def _是地方(文法部件, 處: str) -> bool:
    尾 = 處.split()[-1]
    return bool({'容器', '地方'} & {*文法部件.型別(尾)}) or 尾 in ('collection', 'album', 'shelf', 'desk', 'table', 'pile', 'stack', 'set', 'display', 'bank')

def _放過(後們: list, 處: str) -> bool:
    from 基本 import 讀
    from . import 動作
    import 螺旋語 as 語
    for 句 in 後們:
        if not re.search(f'\\b(?:in|into|on|onto|to|inside) (?:his|her|their|the) {處}\\b', 句):
            continue
        底 = 讀(句)
        if any((d['哪種'] == '放' for d in 語.取欄(底, '類') if '哪種' in d)) or any((d['原形'] in ('add', 'keep', 'save', 'drop', 'store', 'put', 'place', 'set', 'stick', 'hang', 'tape', 'glue', 'pin') or 動作.看(d['原形']).哪種 == '放' for d in 語.取欄(底, '動'))):
            return True
    return False
