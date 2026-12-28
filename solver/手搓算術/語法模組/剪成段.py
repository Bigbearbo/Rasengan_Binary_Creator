# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 題文正規

@lru_cache(1)
def _式() -> dict:
    字 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    或 = lambda k: '(?:' + '|'.join(字[k]) + ')'
    段, 整, 切 = (或('段'), 或('整'), 或('切'))
    數, 單 = ('\\d+(?:\\.\\d+)?', '[a-z]+')
    誰 = '(?:[A-Z][a-z]+|He|She|They|It|The [a-z]+|A [a-z]+)'
    幾長 = f'(?:{整} )?(?P<d>{數})[- ](?P<u>{單}?)s?(?:[- ]long)? {段}s?|{段}s? (?:that are |of |which are )?(?P<d2>{數}) (?P<u2>{單})(?: (?:long|each|in length))?'
    return {'全': [re.compile(x) for x in (f"(?:A|An|The|His|Her|[A-Z][a-z]+'s) (?:[a-z]+ )?(?P<物>[a-z]+) (?:is|was|measures) (?P<n>{數}) (?P<u>{單})(?: long)?\\.", f'(?:There (?:is|are)|{誰} (?:has|had|have|buys|bought)) (?P<n>{數}) (?P<u>{單}) of (?P<物>[a-z]+)\\.', f'{誰} (?:has|had|have|buys|bought) an? (?:[a-z]+ )?(?P<物>[a-z]+) (?:that is )?(?P<n>{數}) (?P<u>{單}) long\\.', f'{誰} (?:has|had|have|buys|bought) an? (?P<n>{數})[- ](?P<u>{單})(?:[- ]long)? (?P<物>[a-z]+)\\.')], '段': [re.compile(x) for x in (f'(?:It|They|The [a-z]+) (?:is|are|was|were) (?:cut|divided|sawed|chopped|split|sold) (?:only )?in(?:to)? (?:{幾長})\\.', f'{誰} {切} (?:it|them|the [a-z]+)?(?: up)? ?(?:only )?in(?:to)? (?:{幾長})\\.', f'{誰} {切} (?:only )?{整} (?P<d>{數})[- ](?P<u>{單}?)s? {段}s\\.', f'{誰} {切} as many (?P<d>{數})[- ](?P<u>{單}?)s? {段}s (?:as (?:possible|he can|she can|they can|it can))(?: from (?:it|the [a-z]+))?\\.', f'(?:Each|Every|One) (?P<件>[a-z]+) (?:uses|needs|takes|requires|is) (?P<d>{數}) (?P<u>{單})(?: of [a-z]+| long)?\\.')], '合': re.compile(f'(?:A|An|The) (?P<n>{數})[- ](?P<u0>{單}?)s?(?:[- ]long)? (?P<物>[a-z]+) (?:is|was) (?:cut|divided|sawed) into (?:{幾長})\\.'), '剩': re.compile(f'How (?:many (?P<u>{單})(?: of [a-z]+)?|much (?:of the )?[a-z]+) (?:is|are|was|were|will be|remains?|remained|does (?:he|she|it) have|do they have)(?: (?:left(?: over)?|remaining|leftover|wasted|unused))?(?: (?:after|when|if) [^?]*(?:as possible|as (?:he|she|it|they) can|maximum number of [a-z]+|is cut|are cut))?\\?'), '段們': re.compile(f'How many (?P<整>{整} )?(?P<件>(?:{段}|[a-z]+?)s) (?:can|could|will|does|did|do|are)(?: (?:he|she|they|it|be|there|[A-Z][a-z]+))?(?: (?:make|made|cut|get|have))?(?: (?:from|out of) [^?]*)?\\?'), '掉': re.compile(f'(?P<誰>{誰}) (?P<動>cut|cuts|snipped|snips|trimmed|trims|sawed|saws) (?:off )?(?:an? (?P<d>{數})[- ](?P<u>{單})(?:[- ]long)? (?:{段})(?: of [a-z]+)?|(?P<d2>{數}) (?P<u2>{單})(?: of [a-z]+)?)(?: off)?(?: (?:from|off|off of) (?P<底>(?:the|his|her|its) (?:[a-z]+ )?[a-z]+|it|an? (?P<n>{數})[- ](?P<u3>{單})(?:[- ]long)? (?P<物>[a-z]+)))?(?P<送>,? and (?:gave|gives|threw|throws|used|uses|sold|sells) (?:it|the piece|that piece)(?: (?:to|away|for) ?[^.]*)?)?\\.'), '變了': re.compile(f'(?:A|An) (?P<n>{數})[- ](?P<u>{單})(?:[- ]long)? (?P<物>[a-z]+) (?P<後>(?:is|was) (?:shortened|lengthened|extended|stretched|trimmed|cut) (?:by|to) .+\\.)'), '段掉': re.compile(f'(?:Then )?(?:[Aa]|[Oo]ne) (?:(?P<d>{數})[- ](?P<u>{單})(?:[- ]long)? {段}|{段} (?:that is |of |measuring )?(?P<d2>{數}) (?P<u2>{單})(?: long)?)(?: of [a-z]+)? (?:is|was) (?:cut|trimmed|snipped|sawed|removed|taken)(?: off)?(?: (?:from|off) (?P<底>(?:the|it|his|her)(?: [a-z]+)?))?\\.'), '被掉': re.compile(f'(?P<d>{數}) (?P<u>{單})(?: of [a-z]+)? (?:was|were|is|are) (?:cut|trimmed|snipped|sawed) (?:off|from|off of) an? (?P<n>{數})[- ](?P<u3>{單})(?:[- ]long)? (?P<物>[a-z]+)\\.')}

def _同(甲: str, 乙: str) -> bool:
    import 單位換算
    return 甲.rstrip('s') == 乙.rstrip('s') or (bool((u := 單位換算.單位(甲))) and u is 單位換算.單位(乙))

def _是長度(單: str) -> bool:
    import 單位換算
    u = 單位換算.單位(單) or 單位換算.單位(單 + 's')
    return bool(u) and '長度' in u.dim

def _複(單: str, 數: str) -> str:
    from 詞形通用 import 生
    return 單 if 數 == '1' or len(單) < 3 else {'foot': 'feet', 'inch': 'inches'}.get(單, 單 if 單 in ('feet', 'inches') or 單.endswith('s') else 生(單, 'n', '複'))

def _分開(句: str) -> list:
    m = re.fullmatch('(.+? has \\d[^,]*? of [a-z]+),? and ((?:sells|cuts) .+)', 句)
    return [f'{m[1]}.', f'It {m[2]}'] if m else [句]

def 照題(題: str) -> str:
    句們 = [x for y in 題文正規.切句(題) for x in _分開(y)]
    式 = _式()
    if len(句們) not in (2, 3) or not 句們[-1].endswith('?'):
        return 題
    if len(句們) == 2:
        if not (m := 式['合'].fullmatch(句們[0])):
            return 題
        物, n, u, d, v = (m['物'], m['n'], m['u0'], m['d'] or m['d2'], m['u'] or m['u2'])
        件 = ''
    else:
        全 = next((m for x in 式['全'] if (m := x.fullmatch(句們[0]))), None)
        段 = next((m for x in 式['段'] if (m := x.fullmatch(句們[1]))), None)
        if not 全 or not 段:
            return 題
        g = 段.groupdict()
        物, n, u, d, v, 件 = (全['物'], 全['n'], 全['u'], g.get('d') or g.get('d2'), g.get('u') or g.get('u2') or '', g.get('件') or '')
    if not _是長度(u) or not _同(u, v):
        return 題
    料們 = {x.rstrip('s') for s in 句們[1:] for x in re.findall('\\b(?:meters?|feet|foot|inch(?:es)?|yards?|centimeters?|cm|m) of (?:the )?([a-z]+)', s)}
    if 料們 - {物.rstrip('s')}:
        return 題
    if 件 and (not re.search('\\bleft ?over\\b|\\b(?:wasted|unused|maximum)\\b|\\bas possible\\b|\\bas (?:he|she|it|they) can\\b', 句們[-1])) and re.search('\\b(?:left|remain\\w*)\\b', 句們[-1]):
        return 題
    頭 = f'A shop has {n} {_複(u, n)} of {物}. It puts {d} {_複(u, d)} of {物} in each box.'
    if (m := 式['剩'].fullmatch(句們[-1])) and re.search('\\b(?:left|remain|remains|remaining|leftover|wasted|unused)\\b', 句們[-1]) and (not m['u'] or _同(m['u'], u)):
        return f"{頭} How many {_複(u, '2')} of {物} are left over?"
    if (m := 式['段們'].fullmatch(句們[-1])) and (m['整'] or (件 and m['件'].rstrip('s') == 件) or re.search('\\bcan\\b', 句們[-1])):
        return f'{頭} How many boxes can it fill?'
    return 題

def 剪下一段(題: str) -> str:
    句們, 換過 = (題文正規.切句(題), False)
    問 = 句們[-1] if 句們 else ''
    for k, 句 in enumerate(句們[:-1]):
        if (m := _式()['被掉'].fullmatch(句)) and _是長度(m['u']) and _同(m['u'], m['u3']):
            句們[k], 換過 = (f"A {m['物']} is {m['n']} {_複(m['u3'], m['n'])} long. {m['d']} {_複(m['u'], m['d'])} were cut off the {m['物']}.", True)
            continue
        if (m := _式()['變了'].fullmatch(句)) and _是長度(m['u']):
            句們[k], 換過 = (f"A {m['物']} is {m['n']} {_複(m['u'], m['n'])} long. The {m['物']} {m['後']}", True)
            continue
        if (m := _式()['段掉'].fullmatch(句)) and _是長度(m['u'] or m['u2']):
            d = m['d'] or m['d2']
            句們[k], 換過 = (f"{d} {_複(m['u'] or m['u2'], d)} were cut off{(' ' + m['底'] if m['底'] else '')}.", True)
            continue
        m = _式()['掉'].fullmatch(句)
        if not m or not (m['d'] or m['送']) or (not _是長度(m['u'] or m['u2'])):
            continue
        d, u = (m['d'] or m['d2'], m['u'] or m['u2'])
        if m['n']:
            句們[k] = f"A {m['物']} is {m['n']} {_複(m['u3'], m['n'])} long. {m['誰']} {m['動']} {d} {_複(u, d)} off the {m['物']}."
        else:
            句們[k] = f"{m['誰']} {m['動']} {d} {_複(u, d)} off {m['底']}." if m['底'] else f"{m['誰']} {m['動']} off {d} {_複(u, d)}."
        換過 = True
    return ' '.join(句們) if 換過 and (not re.search('\\bpieces?\\b', 問)) else 題
