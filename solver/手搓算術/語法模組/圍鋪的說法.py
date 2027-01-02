# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 尺寸句 as 法
import 每個多大
import 長句拆短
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
_寫全 = {'m': 'meters', 'cm': 'centimeters', 'ft': 'feet', 'in': 'inches', 'yd': 'yards', 'km': 'kilometers'}
_半 = '(?:one|each|either) (?:half|rectangle|piece|part)'
_量句 = '\\d[\\d.]* [a-z]+ (?:long|wide|high|tall|deep)'
_斜 = re.compile('\\bdiagonal(?:ly)?\\b|\\bcorner to (?:opposite )?corner\\b')

def _單數寫全(單: str) -> str:
    寫 = _寫全.get(單, 單)
    return {'feet': 'foot', 'inches': 'inch'}.get(寫, 寫.rstrip('s'))

def _多數寫全(單: str) -> str:
    return _寫全.get(單) or {'foot': 'feet', 'inch': 'inches'}.get(單, 單.rstrip('s') + 's')

def _分號拆開(句: str) -> list:
    m = re.fullmatch('([^;]*\\d[^;]*); ([a-z][^;]*\\d[^;]*)\\.', 句)
    return [f'{m[1]}.', f'{m[2][0].upper()}{m[2][1:]}.'] if m else [句]

def _是箱子(文: str) -> bool:
    return bool(re.search('\\bcube\\b|\\d [a-z]+ (?:long|wide|deep)\\b.*\\d [a-z]+ (?:long|wide|deep)\\b.*\\d [a-z]+ (?:high|tall|deep)\\b', 文))

def _大小沒變(動: str) -> bool:
    import 事實_尺寸
    import 詞形
    return (詞形.動詞原形(動) or 動) in ('make', 'measure', 'weave') or not 事實_尺寸.會改大小(動)

def _問外圈(問: str) -> str:
    return 'What is the outer perimeter of the border?' if re.fullmatch('How long is the (?:outer )?(?:fence|enclosure|wall|hedge|railing)\\?|How many [a-z]+ (?:of [a-z]+ )?(?:long is the (?:fence|wall|hedge)|are needed)\\?|[A-Z][a-z ]+? the (?:length|perimeter)(?: in [a-z]+)? of the (?:outer )?(?:rectangular )?(?:fence|enclosure|wall|hedge)(?: in [a-z]+)?[?.]', 問) else 問

def _尺寸換句話(身: list, 問: str) -> tuple:
    if (m := re.fullmatch('If (.+?), (.+)', 問)) and _斜.search(m[1]) and (not re.search('\\d', m[1])):
        身, 問 = ([*身, 'It is cut along its diagonal.'], m[2][0].upper() + m[2][1:])
    身 = [y for x in 身 for y in _分號拆開(x)]
    身, 問 = 每個多大.拆(*長句拆短.拆(身, 問))
    if (m := re.fullmatch('If (each [a-z ]+ (?:covers|is|has an area of) \\d.+?), (how many .+)', 問)):
        身, 問 = ([*身, m[1][0].upper() + m[1][1:] + '.'], m[2][0].upper() + m[2][1:])
    if (m := re.fullmatch('What is the (?:total )?length of (?:the )?(?:[a-z]+ )?(fence|fencing)(?: needed| used)?(?: in ([a-z]+))?\\?', 問)) and (單 := (m[2] or next(iter(re.findall('\\d ([a-z]+) (?:long|wide)\\b', ' '.join(身))), ''))):
        問 = f'How many {單} of fencing are needed?'
    問 = re.sub('(?i)^(what is the (?:total )?perimeter) around the ', '\\1 of the ', 問)
    if len(身) == 1 and re.search('\\b(?:areas?|perimeters?|square [a-z]+)\\b', 問) and (m := re.fullmatch('(?:[A-Z][a-z]+|He|She|They) (?P<動>[a-z]+) (?:down |out |up )?(an? (?:(?!(?:around|of|from|on|in|at|for|with|into|along|fence|border|by|to|and|that|which|measuring)\\b)[a-z]+ )+)(?:(?:on|at|in|over|near) (?:the|his|her|their|a) (?:[a-z]+ )?[a-z]+ )?(?:(?:that|which) (?:is|measures)|(measuring)|(with sides (?:of|measuring))) (\\d.+?)(?: (?:on|in|at) (?:the|his|her) [a-z]+)?\\.', 身[0])) and (not re.search('(?i)\\b(?:he|she|they)\\b', 問)) and _大小沒變(m['動']):
        身 = [f"{m[2][0].upper()}{m[2][1:]}{('has sides of' if m[4] else 'is')} {m[5]}."]
    有條 = any((法.是圍物(w) for w in re.findall('[a-z]+', ' '.join(身))))
    if 有條 and re.search('\\bIt is (?:bent|shaped|made|formed) into\\b', ' '.join(身)) or (有條 and re.search('\\bcan (?:be made|be formed|be bent)\\?$', 問)):
        問 = re.sub('^How many ([a-z ]+?) can be (?:made|formed|bent)\\?$', 'How many \\1 can he make?', 問)
    if 有條 and (m := re.fullmatch('How many ((?:equilateral |regular )?[a-z]+s) (?:with sides of|with side length|that have sides of) (\\d[\\d.]* [a-z]+)(?: each)? can (he|she|they|[A-Z][a-z]+) (make|form|bend)\\?', 問)):
        身, 問 = ([*身, f"{m[3][0].upper()}{m[3][1:]} {m[4]}{('' if m[3] == 'they' else 's')} {m[1]} with sides of {m[2]}."], f'How many {m[1].split()[-1]} can {m[3]} {m[4]}?')
    切段 = re.search('\\binto (?:[\\w-]+ )?(?:equal )?(?:pieces|parts|strips|sections|lengths)\\b|\\bin half\\b', ' '.join(身))
    出, 整, 補後 = ([], None, [])
    for 句 in 身:
        句 = re.sub('\\b(?:an? )(?:equilateral )?triangle whose (?:three )?sides are (?:each|all) (\\d[\\d.]* [a-z]+)(?: long)?(?=[.,])', 'an equilateral triangle with sides of \\1', 句)
        句 = re.sub('\\bwhose (?:four )?sides are (?:each|all) (\\d[\\d.]* [a-z]+)(?: long)?(?=[.,])', 'with sides of \\1', 句)
        句 = re.sub('\\bwith (?:each|every) side (?:measuring|being|equal to|of) (\\d[\\d.]* [a-z]+)(?: long)?(?=[.,])', 'with sides of \\1', 句)
        if (m := re.fullmatch('([A-Z][a-z]+|He|She|They) (?:takes|has|gets|uses|took|had|used) (an? \\d[\\d.]*[- ][a-z]+(?:-long)? )(?:(?!piece\\b|strip\\b|coil\\b|roll\\b|spool\\b|length\\b)[a-z]+ )?([a-z]+)( and .+)?\\.', 句)) and 法.是圍物(m[3]) and (not 切段):
            m4 = re.sub('^ and cuts? (?:it into )?pieces to (?=make|form|outline)', ' and uses it to ', m[4] or '')
            句 = f"{m[1]} takes {m[2]}piece of {m[3]}{re.sub('^ and (forms|makes|shapes|bends|creates) (?=an? )', lambda k: f' and uses part of it to {k[1].rstrip(chr(115))} ', m4)}."
        if (m := re.fullmatch(f'([A-Z][a-z]+|He|She|They) (?:has|takes|cuts|buys|starts with|gets|took|cut|bought|had) an? (\\d[\\d.]*)[- ]([a-z]+)(?:-long)? (?:strip|piece|coil|roll|length|spool) of ([a-z]+ )?([a-z]+)(?: and ([a-z]+ (?:(?:part|some) of )?it .+))?\\.', 句)):
            if 法.是圍物(m[5]) and (not 切段):
                料 = f'{m[4]}{m[5]}' if m[4] and m[4] + m[5] in 問 else m[5]
                出.append(f'{m[1]} has {m[2]} {_多數寫全(m[3])} of {料}.')
                if not m[6]:
                    continue
                句 = f'{m[1]} {m[6]}.'
        if 有條 and (m := re.fullmatch('(.+ (?:into|make|makes|made|form|forms|formed|outline|outlines|creates?)) ((?:\\d+ |[a-z]+ )??)(?:separate )?((?:equilateral |regular |identical |equal )?)([a-z]+)s(?:,? each)? with sides (?:of|measuring) (\\d[\\d.]* [a-z]+)(?: each)?\\.', 句)) and (m[4] == 'square' or m[4] in 法.說尺寸的字('多邊')):
            樣 = m[3].replace('identical ', '').replace('equal ', '')
            出.append(f"{('An' if 樣.startswith('e') else 'A')} {樣}{m[4]} has sides of {m[5]}.")
            句 = f'{m[1]} {m[2]}{m[4]}s.'
        if (m := re.fullmatch('(.+ (?:into|make|form|outline)) (an? triangle) with sides of (\\d[^.]*,[^.]*(?:\\.\\d[^.]*)*)\\.', 句)):
            出.append(f'{m[1]} {m[2]}.')
            句 = f'The triangle has sides of {m[3]}.'
        if (m := (re.fullmatch('(?:[A-Z][a-z]+|He|She|They) (?:glues|puts|sticks|places|pastes|glued|stuck|placed|pasted) ((?:[a-z]+ )*?[a-z]+s) (?:over|across|on|onto) (?:every|each|all(?: six| 6)?(?: of)?(?: the)?) (?:outside |outer )?(?:faces?|surfaces?) of (an? (?:closed )?(?:[a-z]+ )*?(?:box|cube|trunk|chest|crate|block|case|prism|carton)) (?:that|which) ((?:is|measures|has) .+)\\.', 句) or re.fullmatch('(?:[A-Z][a-z]+|He|She|They) (?:covers|covered) (?:every|each|all(?: six| 6)?(?: of)?(?: the)?) (?:outside |outer )?(?:faces?|surfaces?) of (?P<乙>an? (?:closed )?(?:[a-z]+ )*?(?:box|cube|trunk|chest|crate|block|case|prism|carton)) (?:that|which) (?P<丙>(?:is|measures|has) .+?) with (?P<甲>(?:[a-z]+ )*?[a-z]+s)(?:, (?:leaving|with) no .+)?\\.', 句))):
            格 = m.groupdict()
            料, 箱, 多大 = (格['甲'], 格['乙'], 格['丙']) if 格.get('甲') else (m[1], m[2], m[3])
            出.append(f'{箱[0].upper()}{箱[1:]} {多大}.')
            句 = f'{料[0].upper()}{料[1:]} cover all six faces.'
            問 = re.sub('(?i)\\bhow many ((?:[a-z]+ )*?[a-z]+s) (?:(?:does|do|did|will) (?:he|she|they|[A-Z][a-z]+) (?:need|use)(?: to cover .+)?|will cover .+|are needed to cover .+)\\?$', 'How many \\1 are needed?', 問)
        句 = re.sub('\\bhas (\\d[\\d.]*)-([a-z]+) edges(?=[.,])', lambda m: f'has edges of {m[1]} {_多數寫全(m[2])}', 句)
        句 = re.sub('\\bwith (\\d[\\d.]*)-([a-z]+) sides(?=[.,]| is )', lambda m: f'with sides of {m[1]} {_多數寫全(m[2])}', 句)
        if _是箱子(' '.join([*出, 句])) and (m := re.search('\\b(\\d[\\d.]*)[- ]([a-z]+)(?:[- ]by[- ]\\1[- ]\\2)? square ((?:[a-z]+ )?[a-z]+?)s\\b', 句)) and (_單數寫全(m[2]) in ('meter', 'centimeter', 'foot', 'inch', 'millimeter')):
            身後 = f"A square {m[3]} has sides of {m[1]} {(_多數寫全(m[2]) if m[1] != '1' else _單數寫全(m[2]))}."
            句 = f'{句[:m.start()]}{m[3]}s{句[m.end():]}'
            補後.append(身後)
        if (m := re.fullmatch('(.+\\b(?:cover|covers|covered)\\b.+?),? (?:and|with) (each (?:[a-z]+ )?(?:sticker|tile|label|stamp|square|card|sheet|piece)) (covers|covering|has an area of|having an area of|is|measuring) (\\d.+)\\.', 句)):
            出.append(f'{m[1]}.')
            句 = f"{m[2][0].upper()}{m[2][1:]} {('covers' if m[3].startswith('cover') or 'area' in m[3] else 'is')} {m[4]}."
        if re.search('\\b(?:entire|whole) (?:outside |outer )?surface\\b', 句) and re.search('\\bcube\\b|\\d [a-z]+ (?:wide|deep)\\b.*\\d [a-z]+ (?:high|tall|deep)\\b', ' '.join(出)):
            句 = re.sub('\\bthe (?:entire|whole) (?:outside |outer )?surface\\b(?: of (?:it|the [a-z]+))?', 'all six faces', 句)
        if (m := re.fullmatch('(An?|The) ((?:[a-z]+ )*?)(round|circular) ([a-z]+) (?:is|measures) (\\d[\\d.]* [a-z]+) across\\.', 句)):
            句 = f'{m[1]} {m[2]}{m[3]} {m[4]} has a diameter of {m[5]}.'
        if not re.search('(?i)\\b(?:left|remain\\w*|over|cost|price|pay)\\b', 問) and (m := re.fullmatch('(?:[A-Z][a-z]+|He|She|They) (?:uses?|bends?|used|bent) (\\d[\\d.]* [a-z]+) of ([a-z]+) (?:to (?:make|form)|into) (an? (?:[a-z]+ )?[a-z]+)\\.', 句)) and 法.是圍物(m[2]) and (len(身) == 1):
            出.append(f'A {m[2]} is {m[1]} long.')
            句 = f'It is bent into {m[3]}.'
        if (m := re.fullmatch('(An? )(\\d[\\d.]*)[- ]([a-z]+)[- ](?:long )?((?:piece of )?[a-z]+) ((?:is|was) .+)', 句)) and 法.是圍物(m[4].split()[-1]) and (_單數寫全(m[3]) in ('meter', 'centimeter', 'foot', 'inch', 'yard')):
            出.append(f'A {m[4]} is {m[2]} {_多數寫全(m[3])} long.')
            句 = f'It {m[5]}'
        句 = re.sub('\\bwith (?:a )?side lengths?(?: of)? (?=\\d)', 'with sides of ', 句)
        句 = re.sub('^Among [a-z ]+, (?=[A-Z])', '', 句)
        整 = re.search('(\\d[\\d.]*) ?([a-z]+)(?: long| wide)?,? (?:by|and) (\\d[\\d.]*) ?\\2\\b', 句) or 整
        if (m := re.fullmatch('An? (?:[a-z]+ )?strip (?:that is )?(\\d[\\d.]*) ?([a-z]+) wide (?:is|was) (?:cut|trimmed|removed|torn|taken|sliced) (?:off|from|away)(?: from)?(?: along)? (?:one of )?(?:the|its) (?:(\\d[\\d.]*) ?([a-z]+)|(shorter|short|longer|long)) (?:sides?|edges?|ends?)\\.', 句)):
            邊 = m[3] or (整 and str((min if m[5].startswith('short') else max)(整[1], 整[3], key=float)))
            出.append(f'A {邊} {m[2]} by {m[1]} {m[2]} rectangle is cut out of it.' if 邊 and (not m[4] or m[4] == m[2]) and (m[3] or 整[2] == m[2]) else 句)
        elif (m := re.fullmatch('An? (?:[a-z]+ )?(?:strip|piece) (?:that is )?(\\d[\\d.]* [a-z]+) long and (\\d[\\d.]* [a-z]+) wide (?:is|was) (?:cut|trimmed|removed|torn|taken|sliced) (?:off|from|out|away)(?: of| from)?(?: (?:it|the [a-z]+))?\\.', 句)):
            出.append(f'A {m[1]} by {m[2]} rectangle is cut out of it.')
        elif _斜.search(句) and (m := re.fullmatch('(An? [a-z ]+?) (?:measuring |that is |that measures |measures |is )?(\\d.+? by \\d.+?)(?:,? and)? (?:is |was )?(?:cut|sawed|sawn|sliced|split|divided) [a-z0-9 ]+\\.', 句)):
            出 += [f'{m[1]} is {m[2]}.', 'It is cut in half along its diagonal.']
        elif _斜.search(句) and re.fullmatch('(?:It|The [a-z]+|(?:[A-Z][a-z]+|He|She|They)) (?:is |was )?(?:cuts?|sawed|sawn|slic(?:es|ed)|splits?|divide[sd]) [a-z0-9 ]+\\.', 句):
            出.append('It is cut in half along its diagonal.')
        elif (m := re.fullmatch('(One [a-z]+ (?:holds|contains) \\d[\\d.]* [a-z]+ of [a-z]+),? and (?:a second|the second|another|the other) ([a-z]+ (?:holds|contains) \\d[\\d.]* [a-z]+ of [a-z]+)\\.', 句)):
            出 += [f'{m[1]}.', f'Another {m[2]}.']
        elif (m := re.fullmatch('(?:[A-Z][a-z]+|He|She|They) (?:trims?|cuts?|trimmed|tears|tore|removes?|removed|slices?|sliced) (?:off )?an? (\\d[\\d.]*)[- ]([a-z]+)[- ]wide strip (?:off|from|along)(?: of| along| from)? (?:one of )?(?:the|its) (?:(\\d[\\d.]*)[- ]([a-z]+)|(shorter|short|longer|long)) (?:sides?|edges?|ends?)\\.', 句)):
            邊 = m[3] or (整 and str((min if m[5].startswith('short') else max)(整[1], 整[3], key=float)))
            單 = 整[2] if 整 and _單數寫全(m[2]) == _單數寫全(整[2]) else m[2]
            出.append(f'A {邊} {單} by {m[1]} {單} rectangle is cut out of it.' if 邊 and (not m[4] or _單數寫全(m[4]) == _單數寫全(m[2])) else 句)
        elif (m := re.fullmatch('(?:The|An?) (?:[a-z]+ )?([a-z]+) surrounds (?:it|the [a-z]+) so that the outer edge(?: of the [a-z]+)? is (\\d[\\d.]*) ?([a-z]+) (?:away )?from the [a-z]+ on all(?: four)? sides\\.', 句)):
            出.append(f'It has a {m[2]}-{_單數寫全(m[3])}-wide {m[1]} around it.')
        elif (m := re.fullmatch('(An?|The) ((?:[a-z]+ )*?[a-z]+) (covers|takes up|fills|occupies) (?:exactly )?(half|one[- ][a-z]+|a (?:third|quarter|fourth)) of an? (\\d[\\d.]* ?[a-z]+ (?:by|x) \\d[\\d.]* ?[a-z]+) ([a-z]+)\\.', 句)):
            出 += [f'A {m[6]} is {m[5]}.', f"{m[1]} {re.sub('^(?:triangular|rectangular|square|circular) ', '', m[2])} {m[3]} {m[4]} of the {m[6]}."]
            問 = re.sub('^How many square [a-z]+ (?:does|will) it (?:cover|take up)\\?$', f'What is the area of the {m[2].split()[-1]}?', 問)
        elif (m := re.fullmatch('(?:The|An?) [a-z]+ surrounds an? ([a-z]+) (?:measuring|that is|that measures) (\\d[^,]*? by \\d[^,]*?),? with an? (?:uniform |even |constant )?(\\d[\\d.]*)[- ]([a-z]+) (?:gap|space|distance) (?:on all (?:four )?sides|all (?:the way )?around)\\.', 句)):
            出 += [f'A {m[1]} is {m[2]}.', f'It has a {m[3]}-{_單數寫全(m[4])}-wide border around it.']
            問 = _問外圈(問)
        elif (m := re.fullmatch('(?:The|An?) (?:[a-z]+ )?(?:fence|wall|hedge|railing) (?:is|was) (?:built|placed|put(?: up)?|installed|set(?: up)?) (?:exactly )?(\\d[\\d.]*) ?([a-z]+) (?:away |out )?from (?:the|its) (?:edges? of the |sides? of the )?[a-z]+ (?:on (?:all|every)(?: four)? sides?|all (?:the way )?around)\\.', 句)):
            出.append(f'It has a {m[1]}-{_單數寫全(m[2])}-wide border around it.')
            問 = _問外圈(問)
        elif (m := re.fullmatch('(.+ has \\S+ (?:[a-z]+ )?(row|table|bench|van|bus|car|section)(?:e?s)),? (?:all|each) (?:seating|holding|with seats for) (\\S+) people\\.', 句)):
            出 += [f'{m[1]}.', f'Each {m[2]} seats {m[3]} people.']
        elif re.search('\\bseats?\\b', ' '.join([*身, 問]).replace(句, '')) and (m := re.fullmatch('(.+?) has room for (\\d+) people\\.', 句)):
            出.append(f'{m[1]} has {m[2]} seats.')
        elif (m := re.fullmatch('(?:Two|2) ([a-z]+?)s (hold|contain) (\\d[\\d.]*) and (\\d[\\d.]*) ([a-z]+ of [a-z]+)(?:,? respectively)?\\.', 句)):
            出 += [f'One {m[1]} {m[2]}s {m[3]} {m[5]}.', f'Another {m[1]} {m[2]}s {m[4]} {m[5]}.']
            問 = re.sub('\\bdo (?:they|both(?: bottles)?) (hold|contain)\\b', f'do the {m[1]}s \\1', 問)
        elif (m := re.fullmatch('(An? (?:[a-z]+ )*?(?:cube|square|square [a-z ]+?)) (?:with|that has|has) (?:an? )?(edge|side)s?(?: length)? of (\\d[\\d.]* [a-z]+)(?:,? and)? is cut into (.+)', 句)):
            出 += [f'{m[1]} has {m[2]}s of {m[3]}.', f'It is cut into {m[4]}']
        elif (m := re.fullmatch('(An? square (?:[a-z]+ )*?[a-z]+) (?:is|measures) (\\d[\\d.]* [a-z]+) on each side(?:,? and (?:is|it is) (.+))?\\.', 句)):
            出 += [f'{m[1]} has sides of {m[2]}.', *([f'It is {m[3]}.'] if m[3] else [])]
        elif (m := re.fullmatch(f'(.*?\\b\\d+ (?:[a-z]+ )*?([a-z]+)s),? each (?:measuring |being |of which is )?({_量句}(?:,? (?:and )?{_量句})+|\\d[\\d.]* [a-z]+ by \\d[\\d.]* [a-z]+)\\.', 句)):
            群 = re.search('\\d+ (?:[a-z]+ )*[a-z]+$', m[1])[0]
            出 += [f'There are {群}.' if re.match('What is (?:the|their) (?:combined|total) (?:area|volume)\\b', 問) else f'{m[1]}.', f'Each {m[2]} is {m[3]}.']
        elif (m := re.fullmatch(f'((?:An?|The) .+?{_量句}(?:,? (?:and )?{_量句})*),? (?:and (?:it )?(?:already )?|which |that )?(?:holds|holding|contains|containing|has|with) water (?:to a depth of (\\d[\\d.]* [a-z]+)|(\\d[\\d.]* [a-z]+) deep)\\.', 句)):
            出 += [f'{m[1]}.', f'The water in it is {m[2] or m[3]} deep.']
        else:
            出.append(句)
    出 = [re.sub('\\bhas a base (\\d[\\d.]* [a-z]+ long and \\d[\\d.]* [a-z]+ wide)\\b', 'is \\1', s) for s in 出]
    出 = [re.sub('\\bis cut (?:straight |exactly )?(?:down the middle |in half )(?:into (?:two|2) (?:equal )?(?:rectangles|pieces|parts|halves))?(?=\\.)', 'is cut into 2 equal rectangles', s) if any(('square' in x for x in 出)) and 'diagonal' not in s else s for s in 出]
    出 = [re.sub('\\btotal (?:outside|outer|exterior) surface area\\b', 'surface area', s) for s in 出]
    if (m := re.fullmatch('After (?:another )?(\\d[\\d,.]* (?:cubic )?[a-z]+)(?: more| of)*(?: water)? (?:are|is) (poured|added|pumped|drained|taken|let|scooped) (in|out)(?: of (?:it|the [a-z]+)| to (?:it|the [a-z]+))?, (.+)', 問)):
        出.append(f'{m[1]} of water are {m[2]} {m[3]}.')
        問 = m[4][0].upper() + m[4][1:]
    出 = [re.sub('(?<= of water )(are|is|were|was) (?:then )?(?:pumped|drained|scooped|poured|let|emptied) out\\b(?: of (?:it|the [a-z]+))?', '\\1 taken out', s) for s in 出]
    if (m := re.fullmatch('To (?:cover|wrap|paint) the (?:entire |whole )?(?:exterior|outside|surface) of (an? (?:[a-z]+ )*cube) with (?:an? )?(edge|side)s?(?: length)?(?: of)? (\\d[\\d.]* [a-z]+), [a-z]+(?: is)? the (?:required |needed |total )*(?:paper |paint |wrapping paper )?area( in square [a-z]+)?(?:,? with no overlap(?:ping)?(?: layers)?)?[?.]', 問)):
        出.append(f'{m[1][0].upper()}{m[1][1:]} has {m[2]}s of {m[3]}.')
        問 = f"What is its surface area{m[4] or ''}?"
    if (m := re.fullmatch('After (\\d[\\d,.]* ([a-z]+)(?: of [a-z]+)?) (?:are|is) (used|poured out|drained|taken out|sold|removed)((?: for| to| from)? [a-z ]+)?, (.+)', 問)):
        if re.search(f'\\b{m[2]}\\b', ' '.join(出)):
            出.append(f"{m[1]} are {m[3]}{m[4] or ''}.")
            問 = m[5][0].upper() + m[5][1:]
    問 = re.sub('\\bone (?:of the (?:two )?(?:resulting |equal )?triangles|triangle|triangular (?:piece|half))\\b', 'each triangle', 問) if any(('along its diagonal' in s for s in 出)) else 問
    if (m := re.search('\\bin (?:square )?([a-z]+)([?.])$', 問)) and 'along its diagonal' in ' '.join(出) and re.search(f'\\d ?-?{m[1]}\\b', ' '.join(出)):
        問 = 問[:m.start()].rstrip() + m[2]
    if (m := re.fullmatch('What is the area covered by the ([a-z ]+?)( in square [a-z]+)?\\?', 問)):
        問 = f"What is the area of the {m[1].split()[-1]}{m[2] or ''}?"
    if (m := re.fullmatch('How much (?:water|[a-z]+) (?:is|are) (?:still )?left(?: (?:in|inside) the [a-z]+)?,? in (liters|gallons|quarts|milliliters|cups|pints)\\?', 問)):
        問 = f'How many {m[1]} are left?'
    if (m := re.fullmatch('[A-Z][a-z ]*? the (?:remaining|new|final) (?:volume|amount)(?: of [a-z]+)?(?: in the [a-z]+)? in (liters|gallons|quarts|milliliters|cups|pints)[?.]', 問)):
        問 = f'How many {m[1]} are left?'
    if re.fullmatch("What is (?:its|the|the [a-z]+'s) (?:total )?seating capacity\\?", 問):
        問 = 'How many people can it seat?'
    if (m := re.fullmatch('What is (?:their|the) (?:combined|total) (?:volume|capacity|amount)(?: in ([a-z]+))?\\?', 問)) and len((裝 := {(k[1], k[2], k[3]) for s in 出 if (k := re.match('(?:One|Another|The [a-z]+) ([a-z]+) (?:holds|contains) \\d[\\d.]* ([a-z]+) of ([a-z]+)\\.', s))})) == 1:
        器, 單, 物 = 裝.pop()
        問 = f'How many {單} of {物} do the {器}s hold in total?' if m[1] in (None, 單) else 問
    if (m := re.fullmatch("(?:When|After|If) (?:it is |it's |being )?folded in half(?: to (?:form|make) a rectangle)?, (.+)", 問)):
        出.append('It is folded in half.')
        問 = m[1][0].upper() + m[1][1:]
        問 = re.sub('\\bthe folded [a-z]+', 'each rectangle', 問)
    if any(('cut into 2 equal rectangles' in s for s in 出)):
        問 = re.sub(f'\\b{_半}\\b', 'each rectangle', 問)
    if (m := re.fullmatch('What is the (perimeter|area) in ((?:square )?[a-z]+) of (.+)\\?', 問)):
        問 = f'What is the {m[1]} of {m[3]} in {m[2]}?'
    if (m := re.fullmatch('How many ([a-z]+) long is (?:the|an) (edge|side) of (?:one|each|a) ((?:small|smaller|little|new) )?(cube|square)\\?', 問)):
        問 = f"What is the {m[2]} length of each {('small ' if m[3] else '')}{m[4]}?"
    if 補後:
        出 = [re.sub('^(?:[A-Z][a-z]+|He|She|They) (?:completely |entirely )?(?:covers|covered|wraps|wrapped) (?:completely |entirely )?(?:all (?:six|6) faces|every face|(?:the )?(?:entire |whole )?(?:outside|surface))(?: of [a-z ]+?)?(?: completely| entirely)? with ((?:[a-z]+ )?[a-z]+s)(?:,? (?:without|with no|leaving no|placing) .+)?\\.$', lambda k: f'{k[1][0].upper()}{k[1][1:]} cover all six faces.', 句) for 句 in 出]
        新 = []
        for 句 in 出:
            句 = re.sub(' shaped like (?=a cube\\b)', '|', 句)
            if (m := re.fullmatch('(?:(?:[A-Z][a-z]+|He|She|They) (?:has|makes|buys|builds) )?(?P<箱>[Aa]n? (?:[a-z]+ )*?cube) (?:with|has|that has) (?P<數>\\d[\\d.]*)-(?P<單>[a-z]+) (?:edges|sides)\\.', 句)):
                新.append(f"A{m['箱'][1:]} has edges of {m['數']} {_多數寫全(m['單'])}.")
            elif (m := re.fullmatch('(?:[A-Z][a-z]+|He|She|They) (?:wraps|covers|wrapped|covered) (?:every (?:outside )?face of |all six faces of |the whole )?(?:an? (?:[a-z]+ )*\\|)?(?P<箱>an? (?:[a-z]+ )*?(?:box|crate|chest|block|cube)) (?:(?:measuring|that is|that measures) (?P<大>\\d.+?)|with (?P<數>\\d[\\d.]*)-(?P<單>[a-z]+) edges)(?: completely| entirely)? (?:with|using) (?P<料>(?:[a-z]+ )?[a-z]+s)(?:,? (?:without|with no|leaving no|placing) .+)?\\.', 句)):
                新 += [f"A{m['箱'][1:]} {('is ' + m['大'] if m['大'] else 'has edges of ' + m['數'] + ' ' + _多數寫全(m['單']))}.", f"{m['料'][0].upper()}{m['料'][1:]} cover all six faces."]
            else:
                新.append(句.replace('|', ' shaped like '))
        出 = 新
        問 = re.sub('^How many ((?:[a-z]+ )*?[a-z]+s) (?:does (?:he|she) (?:use|need)|did (?:he|she) use|cover the .+|will cover .+|are needed .+|are used)\\?$', 'How many \\1 are needed?', 問)
    return (出 + 補後, 問)

def 另外說多大(題: str) -> str:
    import 接基本行
    from 概念 import 架子_大小
    *身, 問 = 題文正規.切句(re.sub('(?i)(?:\\bsq\\.? ?|(?<=\\d )square )(m|cm|ft|in|yd|km)\\b', lambda m: f'square {_寫全[m[1].lower()]}', 題)) or ['']
    問 = re.sub(' (?:excluding|not counting|not including) the (?:gate|opening)(?=\\?)| other than (?:the )?(?:gate|opening)(?= of )', '', 問)
    身, 問 = _尺寸換句話(身, __import__('看前文補問句').收短(問))
    出, 牆, 洞 = ([], '', False)
    for 句 in 身:
        句 = re.sub('(?<=\\d) ?(mm|cm|m|ft|in|yd)([²³])', lambda m: f" {('square' if m[2] == '²' else 'cubic')} {_寫全.get(m[1], 'millimeters')}", 句)
        句 = re.sub('^(?:A|An|The|One) (gate|opening|entrance) (?:occupies|takes up|spans|uses) (\\d[\\d.]*) ([a-z]+)(?: (?:along|of|on|in) (?:the|its|one) (?:boundary|perimeter|edge|side|fence|border))?\\.$', 'The \\1 is \\2 \\3 wide.', 句)
        if re.fullmatch("The [a-z]+ (?:do not|don't) overlap\\.", 句):
            continue
        if (m := re.fullmatch("(?:The )?[Ww]ater fills (half|(?:a|one)[- ](?:third|quarter|fourth)|two[- ]thirds|three[- ](?:quarters|fourths)) (?:of )?(?:its|the tank's|the) height\\.", 句)):
            出.append(f'It is {m[1]} full of water.')
            continue
        if re.fullmatch('It is folded in half(?: to (?:make|form) a rectangle)?\\.', 句) and any((re.match('(?:A|The) square\\b', s) for s in 出)):
            出.append('It is cut into 2 equal rectangles.')
            問 = re.sub('\\bof the (?:rectangle|folded [a-z]+|new shape)(?=\\?| in )', 'of each rectangle', 問)
            continue
        if (m := re.match('(?:A|The) (?:[a-z]+ )?(wall|floor|ceiling|room|garden|yard|lawn) (?:is|measures) \\d', 句)):
            牆 = m[1]
        if re.search(f'\\b{_長寬} [a-z]+', 句) and re.search('\\$\\d|\\d dollars', 句) and (們 := 架子_大小.長乘寬(句, 接基本行.基本行(句))):
            出 += 們
        elif (m := re.fullmatch(f'(.+?(?:is|measures) \\d.+?) (?:with|and has) (an? {_洞}) (?:of area|with an area of|whose area is|that is|measuring) (\\d.+)', 句)):
            出 += [f'{m[1]}.', f"It has {m[2]} {('with an area of' if 'square' in m[3] else 'that is')} {m[3]}"]
        elif (m := re.fullmatch(f'(.+?\\bwall\\b.+?),? (?:excluding|except(?: for)?|not counting|leaving out|but not) (?:an?|the) (?:[a-z]+ )?({_洞})(?: (?:that|which) is| measuring|,)? (\\d.+)', 句)):
            出 += [re.sub('^.+?\\b(?:a|an|the|one) ((?:[a-z]+ )?wall) (?:that is |which is |measuring )?(?=\\d)', lambda k: f'The {k[1]} is ', m[1]) + '.', f'It has a {m[2]} that is {m[3]}']
        elif (m := re.fullmatch('(It|(?:An?|The) (?:[a-z]+ )*?(?:container|box|tank|carton|crate|bin|case|chest)) (?:holds|can hold) (\\d[\\d,.]* cubic [a-z]+)(?: when (?:it is )?full)?\\.', 句)):
            出.append(f'{m[1]} has a volume of {m[2]}.')
        elif (m := re.fullmatch(f'((?:An?|The) (?:[a-z]+ )*?)wall ((?:is|measures) \\d.+?),? (?:with|and (?:it )?has) (an? )(?:[a-z]+ )?({_洞}) (?:that is |measuring )?(\\d.+)', 句)):
            牆 = 'wall'
            出 += [f'A wall {m[2]}.', f'It has a {m[4]} that is {m[5]}']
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
    有洞 = {k[1] for s in 出 for k in re.finditer(f'^(?:It|The wall) has an? (?:[a-z]+ )?({_洞})\\b|^(?:An?|The) (?:[a-z]+ )?({_洞})(?= (?:in|on) (?:the|that|this) wall\\b)', s) for k in [('', k[1] or k[2])]}
    if len(有洞) == 1 and any((re.search('\\bwall\\b', s) for s in 出)) and (m := re.fullmatch('How many square ([a-z]+) of (?:the )?wall (?:does|do|did|will) (?:[A-Z][a-z]+|he|she|they|the [a-z]+) (?:need to |have to )?(?:paint|cover)\\?|What area of (?:wallpaper|paint|the wall) is (?:needed|painted|covered|papered)\\?|How much wallpaper is needed\\?|How many square ([a-z]+) of (?:the )?wall (?:are|is) left to (?:paint|cover|paper)\\?|How many square ([a-z]+) of (?:wallpaper|paint|paper) are needed(?: to cover the rest of the wall)?\\?|What area (?:does|do|did|will) (?:[A-Z][a-z]+|he|she|they|the [a-z]+) (?:need to )?paint\\?', 問)) and all((k is None or k in ' '.join(出) for k in m.groups())):
        問 = f'What is the area of the wall not covered by the {有洞.pop()}?'
    if (m := re.fullmatch('(What is the area of|Find the area of) one triangle( in [a-z ]+)?([?.])', 問)):
        問 = f"{m[1]} each triangle{('' if m[2] and m[2].split()[-1] in ' '.join(出).replace(' m ', ' meters ').replace(' m.', ' meters.') else m[2] or '')}{m[3]}" if any(('along its diagonal' in s for s in 出)) else 問
    問 = re.sub('\\bthe rectangular (?:object|solid|figure)\\b', 'it', 問) if len(出) == 2 and 出[1].startswith(('It ', 'The bottom ', 'The base ')) else 問
    if len((整面 := {m[1] for s in 出 for m in re.finditer('^(?:An?|The) (?:[a-z]+ )*?([a-z]+) has (?:a )?(?:total )?surface area (?:of )?\\d', s)})) == 1:
        問 = re.sub('\\bpaint(?: all)? the (?:entire |whole )?outside(?: of (?:it|the [a-z]+))?(?=\\?)', f'paint the {整面.pop()}', 問)
    if any((re.search('\\b(?:gate|opening|entrance)\\b.*\\d|\\d.*\\b(?:gate|opening|entrance)\\b', s) for s in 出)):
        問 = re.sub('\\bneeded (?:around|for|to (?:enclose|cover)) the (?:remaining|rest of the) (?:boundary|perimeter|edge)(?=\\?)', 'needed to go around it', 問)
    問 = re.sub('^How many ([a-z]+) (?:tall|high|deep) is the water(?: now)?\\?', 'How many \\1 deep is the water?', 問)
    新 = ' '.join([*出, 問])
    return 新 if 出 != 身 or 新 != 題 else 題
