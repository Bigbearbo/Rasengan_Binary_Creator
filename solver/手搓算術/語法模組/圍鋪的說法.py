# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 題文正規

@lru_cache(1)
def 字表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}
_價 = re.compile('(?:(?:[Tt]he|[Aa]n?) )?(?P<物>[A-Za-z]+(?: [a-z]+)?) (?:costs?|is|sells for|is priced at) (?P<錢>\\$\\d[\\d,.]*\\d|\\$\\d|\\d[\\d.]* (?:dollars?|cents?)) (?:per|a|an|for (?:each|every)|each) (?P<方>square )?(?P<單>[a-z]+)')
_問錢 = re.compile('(?:How much (?:will|does|would|did) it cost(?: (?:in total|altogether|in all))?|How much money (?:is|will be) needed|What (?:is|will be|would be) the (?:total )?cost) (?:to|of) (?P<事>.+?)(?: (?:in total|altogether|in all))?\\?')
_問差 = re.compile('How much more (?:will|does|would|did) it cost to (?P<事>.+? than (?:to )?.+?)\\?')
_問共 = re.compile('(?:What (?:is|will be|would be) the total cost|How much (?:will|does|would|did) (?:it|everything|this) (?:all )?cost(?: (?:in total|altogether|in all))?)\\?')

def _價錢們(身: list) -> tuple:
    價, 留 = ({'圍': [], '鋪': []}, [])
    for 句 in 身:
        段 = re.split(',? (?:and|while|but) |[;,] ', 句.rstrip('.'))
        們 = [_價.fullmatch(x) for x in 段]
        if not any(們):
            留.append(句)
            continue
        if not all(們):
            return (None, 留)
        for m in 們:
            價['鋪' if m['方'] else '圍'].append((m['物'].lower(), m[0][0].upper() + m[0][1:] + '.'))
    return (價, 留)

def _做的事(文: str) -> list:
    from 基本.查 import 查行
    if (m := re.fullmatch('([a-z]+) and ([a-z]+) ((?:the|her|his|their|a) [a-z]+)', 文.rstrip('.?'))):
        文 = f'{m[1]} {m[3]} and {m[2]} {m[3]}'
    出 = []
    for x in re.split(',? and (?:then )?(?:to )?| than (?:to )?', 文.rstrip('.?')):
        m = re.fullmatch('(?:(?P<動>[a-z]+?)(?:ing)?) (?:(?:the|her|his|their|a|an) (?:(?:entire|whole|rectangular|square) )?(?P<地>[a-z]+)|(?P<它>it))(?: with (?:the )?(?P<料>[a-z]+))?', x)
        放 = re.fullmatch('(?:put|puts|install|installs|build|builds|place|lay|plant|add)(?:ing)? (?:the |a |an )?(?P<料>[a-z]+)(?: (?P<怎>around|along the (?:edges?|sides) of|over|on|in|across) (?:(?:the|her|his|their) (?P<地>[a-z]+)|(?P<它>it)))', x)
        if m and m['動'] in 字表()['圍的動作'] | 字表()['鋪的動作']:
            出.append(('圍' if m['動'] in 字表()['圍的動作'] else '鋪', m['地'] or '', m['料'] or ''))
        elif 放:
            出.append(('圍' if 放['怎'].startswith(('around', 'along')) else '鋪', 放['地'] or '', 放['料']))
        else:
            return []
    地們 = {地 for _, 地, _ in 出 if 地}
    return [(種, 地 or min(地們), 料) for 種, 地, 料 in 出] if len(地們) == 1 and 地們 <= 字表()['地方'] else []

def _各題(題: str, 減=False) -> list:
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    if 'cost' not in 問 or not 身:
        return []
    價, 留 = _價錢們(身)
    if not 價 or (len(價['圍']) + len(價['鋪']) < 2 and (not (價['圍'] and re.search('\\b(?:around|along)\\b', 問)))):
        return []
    地們 = {w for s in 留 for w in re.findall('[a-z]+', s.lower())} & 字表()['地方']
    if (m := (_問錢.fullmatch(問) or (減 and _問差.fullmatch(問)))):
        事 = _做的事(m['事'])
    elif (m := re.fullmatch('(?:How much (?:does|did|will|would) (?:all )?(?:the )?((?!it\\b|this\\b|everything\\b)[a-z]+(?: [a-z]+)?) cost(?: for (?:the|his|her|their) [a-z]+)?(?: (?:in total|altogether|in all))?|What (?:is|was) the (?:total )?cost of (?:all )?the ([a-z]+(?: [a-z]+)?))\\?', 問)) and len(地們) == 1:
        事 = [(種, min(地們), m[1] or m[2]) for 種 in 價 if (m[1] or m[2]) in [x[0] for x in 價[種]]]
    elif len(地們) == 1 and ((m := re.fullmatch('(?:How much (?:do|does|did|will|would) (?:all )?the ([a-z]+(?: [a-z]+)?) and (?:the )?([a-z]+(?: [a-z]+)?) cost(?: (?:in total|altogether|in all|together))?|What (?:is|was) the (?:total )?cost of the ([a-z]+(?: [a-z]+)?) and (?:the )?([a-z]+(?: [a-z]+)?))\\?', 問)) and [len(價[x]) for x in 價] == [1, 1] and ({m[1] or m[3], m[2] or m[4]} == {價['圍'][0][0], 價['鋪'][0][0]}) or ([len(價[x]) for x in 價] == [1, 1] and _問共.fullmatch(問) and all((re.search('\\d', s) for s in 留)))):
        事 = [('圍', min(地們), ''), ('鋪', min(地們), '')]
    elif _問共.fullmatch(問) and len((說的 := [k for k, s in enumerate(留) if not re.search('\\d', s) and re.match('(?:[A-Z][a-z]+|He|She|They) (?:wants?|plans?|needs?|decides?|has|have) to ', s)])) == 1:
        事 = _做的事(re.sub('^\\S+ \\S+ to ', '', 留.pop(說的[0])))
    else:
        return []
    出 = []
    for 種, 地, 料 in 事:
        合 = [x for x in 價[種] if 料 == x[0]] or [x for x in 價[種] if not 料 or 料.rstrip('s') in x[0] or x[0].rstrip('s') in 料.rstrip('s') or (種 == '圍' and {料, x[0].split()[-1]} <= 字表()['圍的東西'])]
        if len(合) != 1:
            return []
        名, 句 = 合[0]
        if 種 == '圍':
            出.append((種, ' '.join([*留, re.sub('^.+? (costs?|is|sells for) ', 'Fencing costs ', 句, count=1), f'How much does it cost to fence the {地}?'])))
        else:
            出.append((種, ' '.join([*留, 句, f'How much does it cost to cover the {地} with {名}?'])))
    return 出 if len({種 for 種, _ in 出}) == len(出) else []

def 只留(題: str) -> str:
    們 = _各題(題)
    return 們[0][1] if len(們) == 1 else 題

def 拆合(題: str) -> tuple:
    們 = _各題(題) if ' than ' not in 題文正規.切句(題)[-1] else []
    return tuple((x for _, x in 們)) if len(們) == 2 else ()

def 拆減(題: str) -> tuple:
    們 = _各題(題, 減=True) if ' than ' in 題 else []
    return tuple((x for _, x in 們)) if len(們) == 2 else ()

def _同單位(甲: str, 乙: str) -> bool:
    import 單位換算
    return 甲 == 乙 or (bool((u := 單位換算.單位(甲))) and u is 單位換算.單位(乙))

def 門算在一圈裡(描述們: list, 問句: str):
    if len(描述們) != 1 or not re.fullmatch('(?:How (?:long|many [a-z]+ long) is|What is the (?:side )?length of) (?:each|one|a|every)? ?side(?: of (?:the|his|her) (?:square )?[a-z]+)?\\?|What is the side length of the (?:square )?[a-z]+\\?', 問句):
        return None
    圍 = '(?P<長>\\d[\\d.]*) (?P<單>[a-z]+) of (?:fencing|fence|wire|wall)'
    門 = 'an? (?P<寬>\\d[\\d.]*)-(?P<門單>[a-z]+) (?:gate|opening|entrance)'
    m = re.fullmatch(f'(?P<頭>(?:A|An|The) square (?P<地>[a-z]+)) (?:is (?:fenced|enclosed|surrounded) (?:with|by)|has|uses) {圍}(?: around it)? (?:and|with) {門}\\.', 描述們[0])
    if not m or not _同單位(m['單'], m['門單']):
        return None
    寬 = F(m['寬'])
    return ([f"A square has a perimeter of {m['長']} {m['單']}."], [], ['How long is each side of the square?'], lambda 答: (答[0] + 寬 / 4, f"籬笆加門 {m['長']}＋{m['寬']} 才是一圈，分成四邊"))
_洞 = '(?:door|window|doorway|opening)'
_長寬 = '\\d[\\d.]*[- ][a-z]+ by \\d[\\d.]*[- ][a-z]+'

def 另外說多大(題: str) -> str:
    import 接基本行
    from 概念 import 架子_大小
    *身, 問 = 題文正規.切句(題) or ['']
    出, 牆, 洞 = ([], '', False)
    for 句 in 身:
        if (m := re.match('(?:A|The) (?:[a-z]+ )?(wall|floor|ceiling|room|garden|yard|lawn) (?:is|measures) \\d', 句)):
            牆 = m[1]
        if re.search(f'\\b{_長寬} [a-z]+', 句) and re.search('\\$\\d|\\d dollars', 句) and (們 := 架子_大小.長乘寬(句, 接基本行.基本行(句))):
            出 += 們
        elif (m := re.fullmatch(f'(.+?(?:is|measures) \\d.+?) (?:with|and has) (an? {_洞}) (?:of area|with an area of|whose area is|that is|measuring) (\\d.+)', 句)):
            出 += [f'{m[1]}.', f"It has {m[2]} {('with an area of' if 'square' in m[3] else 'that is')} {m[3]}"]
        elif 牆 and (m := re.fullmatch(f'(An?|The|One) ({_洞}) (?:that is |measuring )?({_長寬}) (?:is|does) not (?:painted|need paint|need to be painted|covered)\\.', 句)):
            出.append(f'It has a {m[2]} that is {m[3]}.')
        elif 牆 and (m := re.fullmatch(f'(?:An?|The|One) ({_洞})(?: (?:in|on) the [a-z]+)? (?:takes up|covers|occupies|has an area of|measures|is) (\\d[\\d.]* square [a-z]+)(?: of (?:it|the [a-z]+))?\\.', 句)):
            出.append(f'It has a {m[1]} with an area of {m[2]}.')
        elif (m := re.fullmatch('(.+? (?:around|for) )(?:his|her|their|the) ((?:[a-z]+ )?(?:garden|yard|field|lawn|pen|pool)), which is (\\d.+? long and \\d.+? wide)\\.', 句)):
            出 += [f'A {m[2]} is {m[3]}.', f'{m[1]}the {m[2].split()[-1]}.']
        elif (m := re.fullmatch('(.+?(?:is|measures) \\d.+? by \\d.+?),? and is (?:to be )?covered (?:by|with) square tiles (?:with|that have) (\\d[\\d.]*) ?-?([a-z]+) sides\\.', 句)):
            出 += [f'{m[1]}.', f'Each square tile has a side of {m[2]} {m[3]}.']
        elif re.fullmatch('No tiles are (?:cut|broken|overlapped)(?: or (?:cut|broken|overlapped))?\\.', 句) and 'tile' in 問:
            continue
        else:
            出.append(re.sub(f'\\ba (\\d[\\d.]*) (meters|feet|yards|m|ft) wide ((?:gate|{_洞}))\\b', lambda x: f"a {x[1]}-{ {'meters': 'meter', 'feet': 'foot', 'yards': 'yard', 'm': 'meter', 'ft': 'foot'}[x[2]]} {x[3]}", 句))
        洞 = 洞 or bool(re.search(f'\\b{_洞}\\b.*\\d', 出[-1]))
    if 牆 in ('wall', 'ceiling', 'floor') and (m := re.fullmatch('How many square ([a-z]+) (?:are painted|need paint|need to be painted|will be painted|must be painted|need painting|are left to paint|of (?:the )?[a-z]+ (?:are left to paint|need to be painted|need paint|will be painted))\\?', 問)):
        問 = f'How many square {m[1]} of the {牆} are left?' if 洞 else f'What is the area of the {牆} in square {m[1]}?'
    elif 出 != 身 and re.fullmatch('How many (?:square )?tiles (?:are|were|will be) (?:used|needed)\\?', 問) and 牆:
        問 = f'How many tiles are needed to cover the {牆}?'
    if len(出) == 2 and (箱 := re.match('(?:A|An|The) (?:[a-z]+ )?([a-z]+) (?:is|measures) \\d', 出[0])) and (m := re.fullmatch('(?:Then )?[Ww]ater is (?:poured|pumped|added)(?: in| into it| into the [a-z]+)? until (?:it|the water|the water level) is (\\d[\\d.]* [a-z]+) (?:high|deep)\\.', 出[1])):
        出[1] = f'It is filled with water to a depth of {m[1]}.'
        問 = re.sub('^(How many [a-z ]+? of water|How much water) (?:is|are|was|were) (?:poured|pumped|added)(?: in| into it| into the [a-z]+)?\\?$', f'\\1 are in the {箱[1]}?', 問)
    新 = ' '.join([*出, 問])
    return 新 if 出 != 身 or (新 != 題 and 洞) else 題
