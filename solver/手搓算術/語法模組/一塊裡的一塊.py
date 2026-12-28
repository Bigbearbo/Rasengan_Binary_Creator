# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 尺寸句 as 法
import 拔問
import 數詞
import 詞形
_長 = '(?:meters?|feet|foot|yards?|inch(?:es)?|cm|m|ft|centimeters?|kilometers?|miles?)\\b'
_量 = f'\\d[\\d.]*[ -]{_長}'
_兩 = f'(?:{_量}(?: long| wide| in length| in width)?(?:,? by |,? and |, ){_量}(?: long| wide| in length| in width)?|a length of {_量},? and a width of {_量}|a width of {_量},? and a length of {_量})'
_塊 = f'\\d[\\d.]*[ -]square[ -]{_長}'
_冠 = "(?:[Aa]n?|[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts|[A-Z][a-z]+'s)"
_名 = '(?!(?:area|length|width|part|size)\\b)(?:(?:square|rectangular|small|large|big|flower|swimming|parking|garden|vegetable) )*(?!(?:that|which|is|with|of|in|on|and|by|it)\\b)[a-z]+'
_們 = [re.compile(x) for x in (f'(?P<冠>{_冠}) (?P<名>{_名})(?P<地>)(?P<連> (?:covers|occupies|takes up|fills|uses)) an? (?P<多>{_量} by {_量}) (?:part|section|area|region|corner)\\b', f'(?P<冠>{_冠}) (?P<多>{_量} by {_量}|{_塊}) (?P<名>{_名})\\b', f'[Tt]he area of (?P<冠>{_冠}) (?P<名>{_名})(?P<地>(?: (?:in|on) (?:it|the [a-z]+))?) is (?P<多>{_塊})', f'(?P<冠>{_冠}) (?P<名>{_名})(?P<地>(?: (?:in|on|inside|within|under) (?:the [a-z]+ of )?(?:it|(?:the|an?|his|her) [a-z]+))?),?(?P<連>(?: (?:that|which))?(?: is| measures| measuring| has| covers| occupies| uses| takes up| of| with)?) (?P<多>(?:an area of )?{_塊}|{_兩})(?:,(?= (?:is|are|was|what|how)\\b))?')]

@lru_cache(None)
def _字() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}

def _頭(名: str) -> str:
    return 法._單數(名.lower().split()[-1])

def _邊(多: str) -> list:
    數 = sorted((float(x) for x in re.findall('\\d[\\d.]*\\d|\\d', 多)))
    return 數

def _拿出多大(文: str) -> tuple:
    多: dict = {}
    壞 = []

    def 收(m):
        頭, 大 = (_頭(m['名']), re.sub('(?<=\\d)-|(?<=square)-', ' ', m['多']).removeprefix('an area of '))
        大 = re.sub('(?<=\\d )(?:m|ft|cm)\\b', lambda x: {'m': 'meters', 'ft': 'feet', 'cm': 'centimeters'}[x[0]], 大)
        if 頭 in 多:
            壞.append(頭)
        多[頭] = (re.sub('^(?:rectangular|square) ', '', m['名'].lower()) if 'square' not in 大 else m['名'].lower(), 大)
        g = m.groupdict()
        有動 = re.search('(?:is|measures|has|covers|occupies|uses|takes up)$', g.get('連') or '')
        return f"{m['冠']} {m['名']}{g.get('地') or ''}" + (' is here' if 有動 and 'that' not in g['連'] and ('which' not in g['連']) else '')
    for 式 in _們:
        文 = 式.sub(收, 文)
    return (文, {}) if 壞 else (文, 多)

def _都認得(句們: list, 兩樣: set) -> tuple:
    import 接基本行
    import 螺旋語 as 語
    字, 鋪, 被鋪, 人們 = (_字(), set(), False, set())
    令 = {w.lower() for w in 拔問._字()['命令']}
    for 句 in 句們:
        行 = 接基本行.基本行(句)
        for d in 語.取欄(行, '動'):
            原 = d['原形'].lower()
            if 原 not in 字['在裡面的動作'] and 原 not in 令 and (法._單數(原) not in 兩樣 | 字['只是在講地的字']):
                return (False, set())
            if d['情形'] in ('沒做', '不能', '還沒'):
                if 句 is not 句們[-1]:
                    return (False, set())
            被鋪 = 被鋪 or 原 in ('cover', 'plant', 'grow', 'fill', 'be')
        人們 |= {d['原形'].removesuffix("'s") for d in 語.取欄(行, '詞') if d['型別'] == '人'}
        for d in 語.取欄(行, '詞'):
            原 = d['原形'].lower()
            if 法._單數(原) in 兩樣 or 原 in 字['在裡面的動作'] or 原 in 令 or (原 in 字['只是在講地的字']) or (d['型別'] in ('人', '度量')) or (原 in 字['剩下的']):
                continue
            鋪.add(原)
        描 = 句 is not 句們[-1]
        for w in re.findall('[A-Za-z]+', 句):
            低 = w.lower()
            if 低 in 字['小字'] or 低 in 令 or 低 in 字['只是在講地的字'] or (法._單數(低) in 兩樣) or (低 in 鋪) or (w[0].isupper() and any((d['原字'] == w and d['型別'] == '人' for d in 語.取欄(行, '詞')))) or any((d['原字'].lower() == 低 and d['型別'] in ('人', '度量') for d in 語.取欄(行, '詞'))) or any((d['原字'].lower() == 低 for d in 語.取欄(行, '動'))) or (詞形.幹(低) in 字['在裡面的動作']):
                continue
            if 低 in 字['剩下的'] and (not 描 or 低 in ('except', 'excluding', 'without', 'rest', 'remaining')):
                continue
            return (False, set())
    return (len(人們) < 2 and len(鋪) <= 1 and (被鋪 or not 鋪), 鋪)

def 照題(句們: list) -> list:
    文 = ' '.join(句們)
    if not re.search(f'\\d[ -](?:square[ -])?{_長}\\b', 文) or not (re.search('(?i)\\b(?:what|how)\\b', 句們[-1]) or 拔問.是問(句們[-1])):
        return 句們
    餘, 多 = _拿出多大(文)
    餘 = re.sub(f'square {_長}', 'square meters', re.sub('\\bbut not\\b', 'except', 餘))
    if len(多) != 2 or re.search('\\d', 餘) or {w for w in re.findall('[a-z]+', 餘.lower())} & {*數詞.一到(12)} - {'one'}:
        return 句們
    面 = {k: _邊(v)[0] * _邊(v)[-1] if 'square' not in v else _邊(v)[0] for k, (_, v) in 多.items()}
    小, 大 = sorted(多, key=面.get)
    if 面[小] >= 面[大] or (all(('square' not in 多[k][1] for k in 多)) and (not (_邊(多[小][1])[0] <= _邊(多[大][1])[0] and _邊(多[小][1])[1] <= _邊(多[大][1])[1]))):
        return 句們
    import 題文正規
    餘們 = 題文正規.切句(餘)
    問 = [w for w in re.findall('[a-z]+|[%$]', 餘們[-1].lower())]
    全 = {*re.findall('[a-z]+|[%$]', 餘.lower())}
    if 全 & _字()['不是問大小']:
        return 句們
    認, 鋪 = _都認得(餘們, {小, 大, *(w for k in 多 for w in 多[k][0].split())})
    比 = {'larger', 'greater', 'bigger', 'difference'} & {*問}
    if not 認 or (比 and ('than' in 問 or 'between' in 問) and (問.index(next((w for w in 問 if 法._單數(w) == 大))) > 問.index(next((w for w in 問 if 法._單數(w) == 小))))):
        return 句們
    問文 = ' '.join(問)
    if not 比 and re.search(f'\\b(?:area|much|part|space|meters|feet|inches|yards|miles) (?:of|in|on) the (?:[a-z]+ )?{小}s?\\b', re.sub('\\bnot (?:a )?part of\\b', 'not', 問文)):
        return 句們
    if any((法._單數(m[1]) != 小 for m in re.finditer('\\b(?:around|outside|surrounds|surrounding|excluding|except|without) (?:the |an? )([a-z]+)', 問文))):
        return 句們
    if 鋪 and (not re.search(f"\\bfor (?:the )?(?:{'|'.join(鋪)})", 問文)) and (not 鋪 & {w.lower() for s in 餘們[:-1] for w in re.findall('[A-Za-z]+', s)}) and (小 not in {法._單數(w) for w in 問}):
        return 句們
    if not ({*問} & _字()['剩下的'] or 鋪 & {*問} or (鋪 and 'planted' in 問)) or (大 not in {法._單數(w) for w in 問} and 小 in {法._單數(w) for w in 問} and (not {'around', 'outside', 'not', 'no', 'without', 'surrounds'} & {*問})):
        return 句們
    說 = lambda k: f"{('An' if 多[k][0][0] in 'aeiou' else 'A')} {多[k][0]}"
    量 = lambda k: ('has an area of ' if 'square' in 多[k][1] else 'has ' if 多[k][1].startswith('a ') else 'is ') + 多[k][1]
    return [f'{說(大)} {量(大)}.', f'{說(小)} in the {大} {量(小)}.', f'How much of the {大} is not covered by the {小}?']
