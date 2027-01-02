# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 法
import 數詞
from 概念 import 圍一圈
from 詞形 import 單
_數 = '\\d[\\d,]*(?:\\.\\d+)?'
_量 = f'(?P<數>{_數})[- ](?P<單>[a-z]+)'
_維 = {'long': 'long', 'wide': 'wide', 'tall': 'high', 'high': 'high', 'deep': 'deep', 'length': 'long', 'width': 'wide', 'height': 'high'}
_每 = '(?:each|every|one|all|a|any)(?: (?:one )?of (?:its|the|their))?(?: (?:four|4|three|3|six|6))?'
_邊們 = [re.compile(x, re.I) for x in (f'\\b(?:sides?|edges?)(?:[- ]lengths?)?(?: of (?:each|every|the|a|its) [a-z]+(?: [a-z]+)?)?(?: (?:that|which))?(?: (?:of|is|are|was|measures?|measuring|equal to|being|all|each))* {_量}(?: long| each| in length)*\\b', f'(?:\\bmeasur(?:es?|ing) |\\bthat (?:is|are|was) |\\bis |\\bare )?\\b{_量}(?: long)? (?:on|along) {_每} (?:sides?|edges?)\\b', f'\\b(?P<數>{_數})[- ](?P<單>[a-z]+) (?:sides|edges)\\b', f'(?:\\bmeasur(?:es?|ing) )?\\b{_量}[- ]by[- ](?P=數)[- ](?P=單)\\b(?![- ]by\\b)')]
_周長 = re.compile(f'\\bperimeters? (?:of|is|measures|measuring|that is) {_量}\\b', re.I)
_體積 = re.compile(f'\\bvolumes? (?:of|is) (?P<數>{_數}) (?P<單>cubic [a-z]+)\\b', re.I)
_幾維 = re.compile(f'\\b{_數}[- ][a-z]+ (?:long|wide|tall|high|deep|in (?:length|width|height))\\b(?:(?:,? and |, | by ){_數}[- ][a-z]+ (?:long|wide|tall|high|deep|in (?:length|width|height))\\b)*', re.I)
_乘 = re.compile(f'\\b{_數} [a-z]+ by {_數} [a-z]+(?: by {_數} [a-z]+)?\\b', re.I)
_不換 = re.compile('(?i)\\b(?:except|but not|hollow|border|frame|path|walkway|margin|gaps?|spaces?|apart|overlap(?:ping|s)? by|without an? (?:lid|top|bottom)|open[- ](?:top(?:ped)?|box|at)|(?:is|are|left) open|no (?:lid|top|bottom)|only|half|other|another|corners?|cost\\w*|price\\w*|cents?|dollars?|diagonal\\w*|triangle[sd]? (?:cut|removed))\\b|\\$')
_無縫 = re.compile('(?i),? ?(?:(?:so that|with|without|leaving|and|have|has|having) )*(?:any |no |zero )(?:(?:extra|empty|leaving) )?(?:gaps?|spaces?|overlaps?)(?:(?: or|,| and) (?:any |no )?(?:gaps?|overlaps?|overlapping|spaces?))*(?: (?:in )?between (?:them|the [a-z]+)| inside| at all)?')
_切 = re.compile('\\b(?:cut|cuts|cutting|slic\\w+|divid\\w+|split\\w*|separat\\w+)\\b.*?\\binto (?P<幾>\\d+|[a-z]+) (?P<樣>(?:[a-z-]+ )*?)(?:squares\\b|square [a-z]+s\\b)', re.I)
_一樣大 = re.compile('\\b(?:equal(?:-sized|ly sized)?|identical|congruent|same-sized)\\b', re.I)
_排 = re.compile('\\bend[- ]to[- ]end\\b', re.I)
_滿 = re.compile('\\b(?:solid|filled(?:[- ]in)?|full)[ ,-]+(?:[a-z-]+ )*?square\\b', re.I)
_每邊幾個 = [re.compile(x, re.I) for x in ('\\b(?P<幾>\\d+) (?P<物>(?:[a-z]+ )*?[a-z-]+s|people|children)(?: (?:standing|planted|placed|lined up))? (?:on|along|down|at) (?:each|every|all|one)(?: one)?(?: (?:of )?(?:the|its)(?: four| 4)?| four| 4)? (?:sides?|edges?)\\b(?: of (?:the|this|that) [a-z]+)?', '\\b(?:each|every) (?:side|edge)(?: of (?:the|this|that) [a-z]+)? (?:has|had|have|contains|contained|holds|held) (?P<幾>\\d+) (?P<物>[a-z-]+s|people|children)\\b')]
_幾個 = re.compile('\\b(?P<幾>\\d+) (?:of (?:these|those|the|his|her|their) )?(?P<物>(?:(?!and\\b|by\\b|long\\b|wide\\b|of\\b)[a-z-]+ ){0,5}?[a-z]+s)\\b(?= (?:end|along|for|on|in|at|that|coupled|together|flat|across|under|inside|near|by|edge|side|to|out|from|stored|touching|are|were|made)\\b|,|\\.| each\\b)', re.I)
_箱 = re.compile('\\b(?:cube|box|trunk|chest|crate|block|case|prism|carton|container)\\b', re.I)
_貼 = re.compile('\\b(?:cover\\w*|decorat\\w*|wrap\\w*|tile[sd]?)\\b', re.I)
_全面 = re.compile('\\b(?:(?:all|each|every)(?: one)?(?: (?:of )?(?:the|its))?(?: six| 6)?|six|entire|whole|complete\\w* (?:[a-z]+ )?the)(?: of (?:the|its))?(?: six| 6)?(?: (?:outer|outside|exterior))? (?:faces?|surfaces?|outside|exterior)\\b', re.I)
_貼紙 = re.compile('\\b(?:square|cube-shaped)(?: [a-z-]+)*? (?P<物>stickers?|tiles?|labels?|stamps?|cards?|patches|papers?|sheets?)\\b', re.I)
_形 = re.compile('\\b(?P<樣>equilateral )?(?P<形>squares|triangles)\\b', re.I)
_盡量 = re.compile('\\bas many\\b.*?\\b(?:as possible|as (?:he|she|they|[A-Z][a-z]+) (?:can|could))\\b')
_倍 = {'doubl': 'doubled', 'twice': 'doubled', 'two times': 'doubled', '2 times': 'doubled', 'tripl': 'tripled', 'three times': 'tripled', '3 times': 'tripled'}

def _寫(數: str, 單位: str) -> str:
    return f"{數} {(單位 if 數 == '1' or 單位 == 'feet' or 單位.endswith('s') else 'feet' if 單位 == 'foot' else 單位 + 'es' if 單位 == 'inch' else 單位 + 's')}"

def _邊長(文: str) -> tuple:
    們 = {}
    for 式 in _邊們:
        for m in 式.finditer(文):
            if 圍一圈.是長度(單(m['單'])) and (not any((m.start() < 訖 and 起 < m.end() for 起, 訖 in 們))):
                們[m.start(), m.end()] = _寫(m['數'], m['單'])
    return (*[(值, 起, 訖) for (起, 訖), 值 in 們.items()],)

def _塗(文: str, *段) -> str:
    for 起, 訖 in 段:
        文 = 文[:起] + ' ' * (訖 - 起) + 文[訖:]
    return 文

def _還有數(文: str) -> bool:
    return bool(re.search('\\d', 文)) or bool(re.search(f"\\b(?:{'|'.join((w for w in 數詞.一到(20) if w not in ('one', 'four', 'six', 'three')))})\\b", 文, re.I))

def _幾維寫(文: str) -> tuple:
    們 = [m for m in _幾維.finditer(文) if len(re.findall(_數, m[0])) > 1] or [*_乘.finditer(文)]
    if len(們) != 1:
        return ()
    寫 = re.sub('\\bin (length|width|height)\\b', lambda k: _維[k[1].lower()], 們[0][0])
    寫 = re.sub(f'^({_數} [a-z]+) by ({_數} [a-z]+)$', '\\1 long and \\2 wide', 寫)
    return (寫, 們[0].start(), 們[0].end())

def _切開(句: str) -> list:
    m = _切.search(句)
    if not m or not (m['幾'].isdigit() or m['幾'].lower() in 數詞.一到(20)) or (not _一樣大.search(m['樣'])) or ('square' not in 句[:m.start('幾')]):
        return []
    邊, 周 = (_邊長(句), [*_周長.finditer(句)])
    if len(邊) + len(周) != 1 or _還有數(_塗(句, m.span('幾'), *[x[1:] for x in 邊], *[x.span() for x in 周])):
        return []
    return [f'A square has sides of {邊[0][0]}.' if 邊 else f"A square has a perimeter of {_寫(周[0]['數'], 周[0]['單'])}.", f"It is cut into {m['幾']} equal smaller squares."]

def _一排(句: str, 原: str='') -> list:
    接著 = _排.search(句) or (re.search('(?i)\\b(?:row|line)\\b', 句) and (原 != 句 or re.search('(?i)\\btouch(?:ed|ing)?\\b', 句)))
    們 = [*_幾個.finditer(句)]
    if not 接著 or len(們) != 1:
        return []
    長 = [x for x in re.finditer(f'\\b{_量} (?:long|wide|in length)\\b', 句) if 圍一圈.是長度(單(x['單']))]
    if len(長) > 1 or _還有數(_塗(句, 們[0].span(), *[x.span() for x in 長])):
        return []
    物 = 們[0]['物'].split()[-1]
    return [*([f"Each {單(物)} is {_寫(長[0]['數'], 長[0]['單'])} long."] if 長 else []), f"A row has {們[0]['幾']} {物}."]

def _排滿(句: str, 全: str) -> list:
    們 = [m for 式 in _每邊幾個 for m in 式.finditer(句)]
    if not _滿.search(全) or len(們) != 1 or _還有數(_塗(句, 們[0].span())):
        return []
    物 = 們[0]['物'].split()[-1].split('-')[-1].lower()
    return [f"{物[0].upper()}{物[1:]} stand in a solid square formation with {們[0]['幾']} {物} on each side."]

def _彎成(句: str) -> list:
    形們, 條 = ({(m['樣'] or '', m['形'].lower()) for m in _形.finditer(句)}, None)
    物 = '|'.join(法.說尺寸的字('圍物'))
    for m in re.finditer(f'\\b{_量}(?:[- ]long)? (?:[a-z-]+ ){{0,5}}?(?P<料>{物})\\b|\\b(?P<料二>{物}) (?:that (?:is|measures|was)|measuring|which is) (?P<數二>{_數}) (?P<單二>[a-z]+)(?: long)?', 句):
        料, 數, 單位 = (m['料'], m['數'], m['單']) if m['料'] else (m['料二'], m['數二'], m['單二'])
        if 法.是圍物(料) and 圍一圈.是長度(單(單位)):
            條 = (料, _寫(數, 單位), m.span()) if 條 is None else ()
    if re.search('(?i)\\b(?:whose|with)(?: all)?(?: three| 3)? (?:equal )?sides (?:are )?(?:each|all)\\b|\\b(?:every|each) side\\b', 句):
        形們 = {('equilateral ', x[1]) if x[1] == 'triangles' else x for x in 形們}
    if not 條 or len({x[1] for x in 形們}) != 1 or (('', 'triangles') in 形們 and len(形們) == 1) or (not re.search('(?i)\\b(?:b[ae]n[dt]s?|fold\\w*|ma[dk]e?s?|making|form\\w*|shap\\w+|outlin\\w+|cuts?|creat\\w+)\\b', 句)):
        return []
    邊 = _邊長(句)
    塗過 = _塗(句, 條[2], *[x[1:] for x in 邊])
    誰 = re.search('\\b(?:(?:Coach|Mr\\.?|Ms\\.?|Mrs\\.?|Dr\\.?|Uncle|Aunt|Grandma|Grandpa) )?[A-Z][a-z]+(?= (?:[a-z]+ )?(?:has|had|have|takes?|took|bends?|bent|uses?|used|buys|bought|gets|got|cuts?|starts?|started|plans?|wants?|folds?|folded|makes?|made)\\b)', 句)
    if len(邊) != 1 or _還有數(re.sub('\\b\\d+(?= (?:[a-z]+ )*?(?:squares|triangles)\\b)', '', 塗過)) or len((幾個 := re.findall('\\b\\d+(?= (?:[a-z]+ )*?(?:squares|triangles)\\b)', 塗過))) > 1:
        return []
    形 = ('equilateral ' if 形們 & {('equilateral ', 'triangles')} else '') + next(iter(形們))[1]
    一 = 單(形.split()[-1])
    if not 誰:
        return [] if 幾個 or _盡量.search(句) else [f"{('An equilateral' if 一 == 'triangle' else 'A')} {一} has sides of {邊[0][0]}.", f'A {條[0]} is {條[1]} long.', f'It is made into {形.split()[-1]}.']
    return [f"{('An equilateral' if 一 == 'triangle' else 'A')} {一} has sides of {邊[0][0]}.", f'{誰[0]} has {條[1]} of {條[0]}.', f"{誰[0]} uses it to make {('as many ' if _盡量.search(句) else f'{幾個[0]} ' if 幾個 else '')}{形.split()[-1]}{(' as possible' if _盡量.search(句) else '')}."]

def _貼滿(句: str) -> list:
    紙, 箱 = (_貼紙.search(句), _箱.search(句))
    if not 紙 or not 箱 or (not _貼.search(句)) or (not _全面.search(句)):
        return []
    邊, 維, 出 = (_邊長(句), _幾維寫(_塗(句, *[x[1:] for x in _邊長(句)])), [])
    近 = [x for x in 邊 if 0 <= x[1] - 紙.end() < 12 or (紙.start() >= x[2] and 紙.start() - x[2] < 3)] or ([m] if (m := re.search(f'\\b{_量}(?= (?:square)\\b)', 句[:紙.end()])) and 圍一圈.是長度(單(m['單'])) else [])
    if len(近) != 1:
        return []
    近 = 近[0] if isinstance(近[0], tuple) else (_寫(近[0]['數'], 近[0]['單']), *近[0].span())
    別 = [x for x in 邊 if x != 近]
    if len(別) == 1 and (not 維) and (箱[0].lower() == 'cube' or re.search('(?i)\\bcub(?:e-shaped|ical|ic)\\b', 句)):
        頭 = f'A cube has edges of {別[0][0]}.'
    elif not 別 and 維 and (len(re.findall(_數, 維[0])) == 3):
        頭 = f'A box is {維[0]}.'
    else:
        return []
    if _還有數(_塗(句, 近[1:], *[x[1:] for x in 別], *([維[1:]] if 維 else []))):
        return []
    物 = 單(紙['物'].lower())
    return [頭, f'{物[0].upper()}{物[1:]}s cover all six faces.', f'A square {物} has sides of {近[0]}.']

def _放大(句: str, 全: str) -> list:
    幾倍 = '|'.join(_倍)
    體 = [*_體積.finditer(句)]
    邊 = [*re.finditer(f'(?i)\\b(?:every|each|all)(?: one)?(?: of (?:the|its))?(?: of)? ?(?:edges?|sides?|dimensions?)(?: lengths?)?(?: of (?:the|a) [a-z ]*?cube)? (?:is |are |was |were )?(?:all |each )?(?P<倍>{幾倍})\\w*|\\b(?P<倍前>{幾倍})\\w* (?:all )?(?:the |its )?(?:length|(?:length of )?(?:every|each|all)(?: of the)? (?:edges?|sides?|dimensions?))(?:,? (?:the |its )?width,? and (?:the |its )?height)?|\\blength, width,? and height (?:are |is )?(?:all |each )*(?P<倍後>{幾倍})\\w*', 句)]
    if not _體積.search(全) or len(體) > 1 or len(邊) != 1 or (re.search('(?i)\\blength\\b', 邊[0][0]) and (not re.search('(?i)\\bheight\\b|\\b(?:every|each|all)\\b', 邊[0][0]))) or _還有數(_塗(句, 邊[0].span(), *[x.span() for x in 體])):
        return []
    變 = _倍[next((k for k in _倍 if k == (邊[0]['倍'] or 邊[0]['倍前'] or 邊[0]['倍後']).lower()))]
    體名 = 'cube' if re.search('(?i)\\bcube\\b', 句 if 體 else 全) else 'box'
    return [*([f"A {體名} has a volume of {體[0]['數']} {體[0]['單']}."] if 體 else []), f'Every edge is {變}.' if 體名 == 'cube' else f'Its length, width and height are all {變}.']

def _各多大(句: str) -> list:
    if not re.search('(?i)\\beach\\b|\\bidentical\\b|\\bevery\\b', 句):
        return []
    維 = _幾維寫(句)
    if not 維 and re.search('(?i)\\bsquares?\\b', 句) and (len((邊 := _邊長(句))) == 1):
        維 = (f'{邊[0][0]} long and {邊[0][0]} wide', *邊[0][1:])
    們 = [m for m in _幾個.finditer(_塗(句, 維[1:]) if 維 else 句)] or [*re.finditer('(?i)^each of (?:the|his|her|their) (?P<幾>\\d+) (?P<物>(?:[a-z-]+ )*?[a-z]+s)\\b', 句)]
    if not 維 or len(們) != 1 or _還有數(_塗(句, 維[1:], 們[0].span())) or (not all((圍一圈.是長度(單(w)) for w in re.findall(f'{_數}[- ]([a-z]+)', 維[0])))):
        return []
    if 圍一圈.是長度(單(們[0]['物'].split()[-1])):
        return []
    物 = ' '.join([w for w in 們[0]['物'].split() if not _一樣大.fullmatch(w) and w.lower() not in ('rectangular', 'separate', 'small', 'large', 'wooden', 'cardboard', 'plastic')][-2:])
    return [f"Each {' '.join([*物.split()[:-1], 單(物.split()[-1])])} is {維[0]}.", f"There are {們[0]['幾']} {物}."]

def _幾塊方陣(句: str) -> list:
    塊 = re.findall('\\b(?:an?|the) ((?:[a-z]+ ){1,2})with (\\d+) ([a-z]+s) (?:along|on) (?:one|each|every|a) side\\b', 句)
    if len(塊) < 2 or 'square' not in 句 or (not re.search('(?i)\\b(?:solid|filled(?:-in)?|full) (?:square )?grids?\\b', 句)) or (len(re.findall('\\d+', 句)) != len(塊)):
        return []
    return [f'The {名}has {幾} rows of {幾} {物}.' for 名, 幾, 物 in 塊]

def _換一句(句: str, 全: str) -> list:
    淨 = _無縫.sub('', 句)
    if _不換.search(淨) or (not re.search('\\d', 句) and (not re.search('(?i)\\b(?:doubl|tripl|twice)', 句))):
        return [句]
    出們 = [出 for 出 in (_切開(淨), _一排(淨, 句), _排滿(淨, 全), _彎成(淨), _貼滿(淨), _放大(淨, 全), _幾塊方陣(淨)) if 出] or [出 for 出 in [_各多大(淨)] if 出]
    return 出們[0] if len(出們) == 1 else [句]

def _縫多大沒說(身: list) -> None:
    for 句 in 身:
        淨 = _無縫.sub('', 句)
        if re.search('(?i)\\b(?:row|line|end[- ]to[- ]end)\\b', 淨) and re.search('(?i)\\b(?:lay|laid|lays|plac\\w+|put|puts|lin\\w+ up|arrang\\w+|set|sets)\\b', 淨) and re.search('(?i)\\b(?:gaps?|spaces?)\\b', 淨) and (not re.search(f'{_數}[- ][a-z]+ (?:[a-z]+ )?(?:gap|space)|(?:gaps?|spaces?) of {_數}', ' '.join(身))):
            from 事實種類 import 分不清, 題目沒說
            raise 分不清(題目沒說('中間的空隙多大，沒說'))

def _問裡的貼紙(身: list, 問: str) -> tuple:
    紙, 邊 = (_貼紙.search(問), _邊長(問))
    if not 紙 or len(邊) != 1 or (not _貼.search(問)) or (not _全面.search(問)) or _不換.search(_無縫.sub('', 問)) or _還有數(_塗(問, 邊[0][1:])) or (not re.match('(?i)how many\\b', 問)) or (len(身) != 1) or _不換.search(身[0]):
        return (身, 問)
    箱邊, 維 = (_邊長(身[0]), _幾維寫(身[0]))
    if len(箱邊) == 1 and (not 維) and re.search('(?i)\\bcub(?:e|e-shaped|ical)\\b', 身[0]) and (not _還有數(_塗(身[0], 箱邊[0][1:]))):
        頭 = f'A cube has edges of {箱邊[0][0]}.'
    elif 維 and (not 箱邊) and (len(re.findall(_數, 維[0])) == 3) and _箱.search(身[0]) and (not _還有數(_塗(身[0], 維[1:]))):
        頭 = f'A box is {維[0]}.'
    else:
        return (身, 問)
    物 = 單(紙['物'].lower())
    return ([頭, f'{物[0].upper()}{物[1:]}s cover all six faces.', f'A square {物} has sides of {邊[0][0]}.'], f'How many {物}s are needed?')

def _問裡的幾張(身: list, 問: str) -> tuple:
    m = re.fullmatch('How many (square [a-z]+) of [a-z ]+? (?:are|is) (?:needed|used|required) (?:to make|for) (\\d+) ((?:[a-z-]+ )*?[a-z]+s)\\?', 問)
    if not m or not any((re.match(f'(?i)each (?:[a-z]+ )*?{單(m[3].split()[-1])}\\b', x) for x in 身)):
        return (身, 問)
    return ([f'There are {m[2]} {m[3]}.', *身], f'What is the total area of all {m[2]} {m[3].split()[-1]} in {m[1]}?')

def _分兩句的各多大(身: list) -> list:
    for i, 句 in enumerate(身):
        m = re.match('(?:Each|Every|One) (?:[a-z]+ )*?([a-z]+) (?:is|has|measures)\\b', 句)
        if not m or (not (維 := _幾維寫(句)) and len(_邊長(句)) != 1):
            continue
        for j, 別 in enumerate(身):
            們 = [x for x in _幾個.finditer(別) if 單(x['物'].split()[-1].lower()) == m[1]]
            if j != i and len(們) == 1 and re.search('(?i)\\b(?:identical|equal|same-sized|congruent|such|these)\\b', 別) and (not _排.search(別)) and (not _還有數(_塗(別, 們[0].span()))) and (not _不換.search(別)):
                return [*[x for k, x in enumerate(身) if k not in (i, j)], f"There are {們[0]['幾']} {們[0]['物']}, each {句.split(None, 1)[1]}"]
    return 身

def _問法(新: list, 問: str, 原文: str) -> str:
    文 = ' '.join(新)
    繞 = bool(re.search('(?i)\\baround (?:all|the)(?: four| 4)? (?:edges|sides|outside|edge) of (?:every|each)\\b', 原文))
    單位 = next(iter(re.findall('(?i)\\b(?:how many|in) ((?:square |cubic )?(?:inches|feet|centimeters|meters|millimeters|yards))\\b', 問)), '')
    單位 = 單位 or next(iter(re.findall('(?i), in ([a-z]+),', 問)), '')
    尾 = f' in {單位}' if 單位 else ''
    全部 = re.search('(?i)\\b(?:total|combined|sum|altogether|in all|all)\\b', 問)
    if (m := re.search('It is cut into (\\S+) equal smaller squares\\.$', 文)):
        if (k := re.search('(?i)\\b(perimeter|area)s?\\b', 問)) and (not {*re.findall('\\d+', 問)} - {m[1]}):
            return f'What is the total {k[1].lower()} of all {m[1]} smaller squares{尾}?' if 全部 else f'What is the {k[1].lower()} of each smaller square{尾}?' if re.search('(?i)\\b(?:one|each|single|every|an? (?:single )?(?:small|individual))\\b', 問) else 問
    if (m := re.search('A row has (\\d+) [a-z]+\\.$', 文)) and re.search('(?i)\\b(?:how long|length|long (?:is|are)|how many [a-z]+ (?:long|wide)|how far)\\b', 問) and (not re.search('\\d', re.sub(f'\\b{m[1]}\\b', '', 問))):
        return f'How many {單位} long is the row?' if 單位 else 'How long is the row?'
    if (m := re.search('It is made into ([a-z]+)\\.$', 文)):
        return f'How many {m[1]} can be made?' if re.search(f'(?i)\\b(?:how many|number of)\\b.*\\b{m[1]}\\b', 問) and (not re.search('\\d', 問)) else 問
    if (m := re.search('uses it to make (as many |\\d+ )?([a-z]+)', 文)):
        if re.search('(?i)\\b(?:left|remain\\w*|unused|leftover)\\b', 問) and 單位:
            料 = re.search(' of ([a-z]+)\\. ', 文)[1]
            return f'How many {單位} of {料} are left?'
        if (誰 := re.search('([A-Z][a-z]+) uses it to make', 文)):
            return f'How many {m[2]} can {誰[1]} make?' if re.search(f'(?i)\\b(?:how many|number of)\\b.*\\b{m[2]}\\b', 問) else 問
    if (m := re.search('\\b([A-Z][a-z]+)s cover all six faces\\.', 文)):
        return f'How many {m[1].lower()}s are needed?' if re.search(f'(?i)\\b(?:how many|number of)\\b.*\\b{m[1]}s\\b', 問) and (not re.search('(?i)\\b(?:left|more|each face|one face|cost)\\b', 問)) else 問
    if (m := re.search('stand in a solid square formation with \\d+ ([a-z]+) on each side\\.$', 文)):
        哪 = re.findall("\\b(?:in|on|at) (?:the|this|that) ((?:[a-z'-]+ )*?[a-z]+)\\b(?= (?:altogether|in)\\b|\\?)", 問)
        if any((x.split()[-1] not in ('square', 'formation', 'patch', 'grid', 'group', 'picture', 'photo', 'orchard', 'total', 'all') for x in 哪)) or any((前 not in 原文.lower() for x in 哪 if (前 := re.sub("(?:'s|s')?$", '', ' '.join((w for w in x.lower().split()[:-1] if w not in ('square', 'filled-in', 'solid', 'filled', 'entire', 'whole'))))))):
            return 問
        return f"How many {m[1]} are {('standing ' if re.search('(?i)[a-z] (?:are|were) standing (?:in|on)', 問) else '')}in the formation?" if re.search('(?i)\\b(?:how many|number of)\\b', 問) and (not re.search('(?i)\\b(?:left|more|fewer|rows?|outer|outside|around|each|edges?|sides?|inside)\\b', 問)) else 問
    if re.search('(?:Every edge is|height are all) (?:doubled|tripled)\\.$', 文):
        return f'What is its new volume{尾}?' if re.search('(?i)\\bvolume\\b', 問) and (not re.search('(?i)\\b(?:original|first|old|increase\\w*|more|times)\\b', 問)) else 問
    if re.search('has (\\d+) rows of \\1 [a-z]+\\.$', 文):
        return re.sub(' (?:on|in) (?:both|the two|all) [a-z]+(?= altogether| in all| in total| combined)', '', 問)
    if (m := re.search('There are (\\d+) ([a-z ]+)\\.$', 文)):
        if {*re.findall('\\d+', 問)} - {m[1]}:
            return 問
        要 = next((k.lower() for k in re.findall('(?i)\\b(area|volume|perimeter)s?\\b', 問)), 'perimeter' if 繞 else 'area' if 單位.startswith('square') else 'volume' if 單位.startswith('cubic') else '')
        if 要 and 全部 and (not re.search('(?i)\\b(?:left|uncovered|rest|more)\\b', 問)):
            return f'What is the total {要} of the {m[2]}{尾}?'
    return 問

def 拆(身: list, 問: str) -> tuple:
    原 = (身, 問)
    _縫多大沒說(身)
    if (m := (re.fullmatch('(?:If|Given that|Suppose|Since) (.+?(?:\\d|\\bdoubl|\\btripl|\\btwice\\b|\\bthree times\\b).*?), (?:then )?((?:how|what) .+)', 問) or re.fullmatch('(.+?\\d.*?), so ((?:how|what|which) .+)', 問))):
        身, 問 = ([*身, f'{m[1][0].upper()}{m[1][1:]}.'], m[2][0].upper() + m[2][1:])
    if (m := re.fullmatch('(How many .+?|What .+?),? if (each .+?\\d.*)\\?', 問)):
        身, 問 = ([*身, f'{m[2][0].upper()}{m[2][1:]}.'], f'{m[1]}?')
    身, 問 = _問裡的貼紙(*_問裡的幾張(身, 問))
    身 = _分兩句的各多大(身)
    新 = [y for x in 身 for y in _換一句(x, ' '.join(身))]
    if len((排 := [x for x in 新 if x.startswith('A row has ')])) == 1 and 新 != 身:
        物 = 單(排[0][:-1].split()[-1])
        新 = [f"Each {物} is {_寫(m['數'], m['單'])} long." if (m := re.fullmatch(f'(?:Each|Every|One) (?:[a-z]+ )*?{物}(?: [a-z]+)? (?:is|measures|has a length of) {_量}(?: long| wide| in length)?\\.', x)) and 圍一圈.是長度(單(m['單'])) else x for x in 新 if x != 排[0]] + 排
    if any((re.search('(?:Every edge is|height are all) (?:doubled|tripled)\\.$', x) for x in 新)) and len((體 := [x for x in 新 if _體積.search(x) and (not _還有數(_塗(x, _體積.search(x).span())))])) == 1:
        m = _體積.search(體[0])
        新 = [f"A {('cube' if re.search('(?i)cube', 體[0]) else 'box')} has a volume of {m['數']} {m['單']}." if x is 體[0] else x for x in 新]
    有幾個 = next((m for x in 新 if (m := re.fullmatch('There are (\\d+) ([a-z ]+)\\.', x))), None) or next((m for x in 新 if (m := re.search('into (\\d+) equal smaller (squares)\\.$', x))), None)
    if 有幾個 and 新 != 身:
        新 = [x for x in 新 if x not in 身 or not re.search(f'\\ball {有幾個[1]} [a-z ]*?[a-z]+s\\b', x) or _還有數(re.sub(f'\\ball {有幾個[1]}\\b', '', x)) or re.search('(?i)\\b(?:cut|sold|gave|lost|remov\\w+|join\\w*|glue\\w*|overlap(?!ping))\\b', x)]
    if any(('stand in a solid square formation' in x for x in 新)) and 新 != 身:
        新 = [x for x in 新 if x not in 身 or not _滿.search(x) or _還有數(x)]
    if 新 == 身 and (not any((x.endswith('s cover all six faces.') and x not in 原[0] for x in 身))):
        return 原
    問二 = _問法(新, 問, ' '.join(身))
    return (新, 問二) if 問二 != 問 or 問 != 原[1] or re.search('\\b(?:formation|row|smaller square|needed|new volume)\\b', 問) or re.search('has (\\d+) rows of \\1 ', ' '.join(新)) or (新[-1].startswith('There are ') and re.search('(?i)\\b(?:areas?|volumes?|perimeters?)\\b', 問)) else 原
