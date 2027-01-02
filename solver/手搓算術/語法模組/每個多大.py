# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數詞
from 概念 import 圍一圈
from 詞形 import 單
_維 = '(?:long|wide|tall|high|deep|thick|in diameter)'
_數 = f"(?:\\d[\\d.]*|{'|'.join(數詞.一到(20))})"
_一量 = f'{_數}[ -][a-z]+(?: {_維})?'
_多大 = f'(?:measuring |that (?:is|measures) )?(?P<大>{_一量}(?:(?: by | and |, and |, ){_一量})*)'
_有 = f'(?:with|having) (?P<有>(?:an? )?(?:base|height|width|length|sides?|edges|radius|diameter)s? (?:of|measuring) {_數}[ -][a-z]+(?: and (?:an? )?(?:base|height|width|length) of {_數}[ -][a-z]+)?)'
_同樣 = '(?:identical|equal|separate|equal-sized|same-sized|congruent|such|different)'
_物 = f'(?P<幾>{_數}) (?P<樣>(?:{_同樣} )*)(?P<物>(?:(?!each\\b|long\\b)[a-z-]+ )*?[a-z]+s)'
_中間 = re.compile(f'(?P<前>(?:.*? )?){_物},? each (?:{_多大}|{_有})(?P<後>(?:,? .+)?)\\.', re.I)
_尾巴 = re.compile(f'(?P<前>(?:.*? )?){_物},? (?:measuring |that are |stand |are )?(?P<大>{_一量}(?:(?: by | and ){_一量})?) (?:each|apiece)\\.', re.I)
_各是 = re.compile(f'(?P<前>.*? ){_物} that (?:are each|each (?:are|is|measure|measures)) (?P<大>{_一量}(?:(?: by | and ){_一量})?)\\.', re.I)
_接起來 = re.compile(f'(?:(?:are|is|stand|stands) )?(?:laid|placed|put|joined|lined up|set|arranged) (?:end[- ]to[- ]end|edge[- ]to[- ]edge)(?: (?:in|along|with|without|on) .+)?', re.I)
_有縫 = re.compile('\\bgaps?\\b(?<!no gap)(?<!no gaps)(?<!zero gaps)(?<!without gaps)|\\bspaces?\\b(?<!zero space)|\\boverlap', re.I)

def _一個(名: str) -> str:
    頭 = 名.split()
    return ' '.join([*頭[:-1], 單(頭[-1])])

def _都是長(文: str) -> bool:
    單們 = [m[1] for m in re.finditer(f'\\b{_數}[ -]([a-z]+)', 文, re.I)]
    return bool(單們) and all((圍一圈.是長度(單(w)) for w in 單們))

def _換一句(句: str) -> list:
    if (m := re.fullmatch(f'(?P<前>.*? )(?P<幾>{_數}) (?P<物>(?:[a-z]+ )*?[a-z]+s) that each (?:measure|cover|are) (?P<大>{_數} square [a-z]+)\\.', 句, re.I)):
        return [f"Each {_一個(m['物'])} has an area of {m['大']}.", f"{m['前']}{m['幾']} {m['物']}."]
    if (m := re.fullmatch(f'(?P<甲>.+?) has one pair of opposite sides (?:measuring|of) (?P<一>{_數} [a-z]+)(?: each)? and (?:another|the other)(?: pair)? (?:measuring|of) (?P<二>{_數} [a-z]+)(?: each)?\\.', 句, re.I)):
        return [f"{m['甲']} is {m['一']} long and {m['二']} wide."]
    m = _中間.fullmatch(句) or _尾巴.fullmatch(句) or _各是.fullmatch(句)
    if not m or ' each ' in m['前'].lower():
        return [句]
    格 = m.groupdict()
    大, 有 = (格.get('大'), 格.get('有'))
    if not _都是長(大 or 有):
        return [句]
    if 大 and re.search(f' and {_數}[ -][a-z]+\\.?$', 大) and (not re.search(_維, 大)):
        return [句]
    頭 = 有.replace('an edge of', 'edges of').replace(' measuring ', ' of ') if 有 else ''
    物 = re.sub('\\b(?:cube-shaped|rectangular|wooden|metal|separate) ', '', m['物'])
    幾, 一 = (m['幾'].lower(), _一個(物))
    if 圍一圈.是長度(一):
        return [句]
    出 = [f"{('An' if 一[0] in 'aeiou' else 'A')} {一} has {頭}." if 有 else f'Each {一} is {大}.']
    後 = (格.get('後') or '').strip()
    if re.match(',? on (?:each|every|all) sides?\\b', ' ' + 後.lstrip(', ')):
        return [句]
    if 後 and (接 := _接起來.fullmatch(後.lstrip(', '))) and (not _有縫.search(re.sub('(?i)\\b(?:no|zero|without(?: any)?) (?:gaps?|spaces?)(?: or overlaps?)?\\b[^.]*', '', 接[0]))):
        if 大 and len(re.findall(_一量, 大, re.I)) == 1:
            return [re.sub('\\b(?:wide|tall|high|deep|thick)\\.$', 'long.', 出[0]), f'A row has {幾} {物}.']
        return [句]
    if m['前'].strip() and 後 and (not re.search('\\d|\\b(?:and|are|were|is|but|then)\\b', 後)):
        後 = ''
    if 後 and (not re.match('(?:and|in|on|for|to|are|were|from|at)\\b', 後.lstrip(', '))):
        return [句]
    前 = m['前']
    if not 前.strip():
        return [*出, f'There are {幾} {物}.' if not 後 else f"{m['幾']} {物} {後.lstrip(', ')}."]
    return [*出, f"{前}{幾} {物}{(' ' + 後.lstrip(', ') if 後 else '')}."]

def _那幾個(句們: list) -> str:
    return next((m[1] for 句 in reversed(句們) if (m := re.search(f'\\b({_數} [a-z ]*?[a-z]+s)\\.$', 句, re.I))), '')

def 拆(身: list, 問: str) -> tuple:
    新 = [x for 句 in 身 for x in _換一句(句)]
    if 新 == 身 and (not any((x.startswith('A row has ') for x in 身))):
        return (身, 問)
    問 = re.sub('(?i)^What is the (?:sum|total) of their (height|length|area|volume|perimeter)s\\?$', lambda k: f'What is the total {k[1].lower()} of the {物}?' if (物 := _那幾個(新)) else k[0], 問)
    if (m := re.search(f'^(?:The|An?) ([a-z]+) (?:consists of|is made (?:up )?of|is made from|has) ({_數} [a-z ]+s)\\.$', 新[-1], re.I)) and ' each ' not in f' {新[-1].lower()}' and (m[1].lower() != 'row'):
        問 = re.sub(f'(?i)\\b(total (?:area|length|perimeter|volume)) of the {m[1]}\\b', f'\\1 of the {m[2]}', 問)
    if (多 := _那幾個(新)) and (m := re.search('(?i)\\b(total|combined) (area|volume|perimeter|surface area) of (?:all )?(?:the )?(?:(?P<幾>\\d+|[a-z]+) )??(?P<物>[a-z ]*?[a-z]+s)(?=\\?| in )', 問)) and (多.split()[-1] == m['物'].split()[-1]) and (not (m['幾'] or '').isdigit() or m['幾'] == 多.split()[0]):
        幾, _, 物 = 多.partition(' ')
        餘 = [x for x in 新 if not (re.fullmatch(f'.*\\b{re.escape(多)}\\.', x) and (not re.search('\\d', x.replace(多, ''))))]
        if len(餘) == len(新) - 1:
            if re.search('\\btriangular\\b', 物) or any((re.match('An? .* has ', x) for x in 餘)):
                餘 = [re.sub('^Each ', 'A ', x) for x in 餘]
                物 = f'such {物.split()[-1]}'
            else:
                餘 = [re.sub('^An? (?=[a-z -]+ has )', 'Each ', x) for x in 餘]
            return (餘, f'{問[:m.start()]}total {m[2]} of {幾} {物}{問[m.end():]}')
    if any((x.startswith('A row has ') for x in 新)):
        問 = re.sub('(?i)^(?:What is the (?:total )?length(?: of the (?:whole )?(?:row|line))?(?: in ([a-z]+))?|How (?:many ([a-z]+) )?(?:long|wide) is the (?:whole )?(?:row|line)(?: of [a-z]+)?(?: in [a-z]+)?)\\?$', lambda k: f'How many {k[1] or k[2]} long is the row?' if k[1] or k[2] else 'How long is the row?', 問)
    return (新, 問)
