# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import 尺寸句 as 法
import 一塊地的兩格
import 拔問
import 補空格
import 數詞

@lru_cache(None)
def _長度詞() -> frozenset[str]:
    from 單位 import 表 as 單位表
    t = 單位表.fixed_table()
    return frozenset([w for w, u in t.by_word.items() if u.dim.startswith('長度') and w.isascii()] + [k for k, v in t.after_number.items() if (u := t.lookup(v)) and u.dim.startswith('長度')] + ['ft'])
_長度 = '(?:' + '|'.join(sorted(_長度詞(), key=len, reverse=True)) + ')\\b'
_數字 = '\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?'

@lru_cache(None)
def _字() -> dict:
    d = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    return {k: (frozenset(v) | _長度詞() if k == '小字' else frozenset(v)) if isinstance(v, list) else v for k, v in d.items() if k != '說明'}

@lru_cache(None)
def _換數() -> tuple:
    表 = {**{k: str(v) for k, v in 數詞.一到(20).items() if k not in ('one', 'two')}, 'half': '1/2', 'triple': '3 times', 'double': '2 times', 'twice': '2 times'}
    return (re.compile(f"(?i)\\b(?:{'|'.join(表)})\\b(?= (?:(?:times|as|its|the|of)\\b|{_長度}))|\\btwo(?= times\\b)"), {**表, 'two': '2'})

def _形(字們: list) -> str:
    們 = {_字()['形'][w] for i, w in enumerate(字們) if w in _字()['形'] and (not (w == 'square' and i + 1 < len(字們) and re.fullmatch(_長度, 字們[i + 1])))}
    return 們.pop() if len(們) == 1 else ''

def _哪格(段: str, 名: str) -> list:
    表, 低 = (_字(), re.findall('[a-z]+', 段.lower()))
    有 = {*低}
    出 = []
    for m in re.finditer(f'(?P<數>{_數字})(?: (?P<倍>times)| (?P<方>square )?(?P<單>{_長度}))?', 段):
        長寬 = ['長' if w in 表['長'] else '寬' for w in 低 if w in 表['長'] | 表['寬']]
        分 = '/' in m['數'] and (not m['倍']) and (not m['單']) and (' of' in 段 or ' as ' in 段)
        比 = 有 & (表['多'] | 表['少'])
        if m['倍'] or 分 or (比 and m['單'] and (not m['方'])):
            if len({*長寬}) != 2 or ((m['倍'] or 分) and 比):
                raise ValueError('比的是哪兩格')
            負 = bool(有 & 表['少'])
            if 負 and 有 & 表['多']:
                raise ValueError('多還是少')
            出.append(('比', 長寬[0], m['數'] if m['倍'] or 分 else '', ('-' if 負 else '') + m['數'] if not (m['倍'] or 分) else '', m['單'] or ''))
            continue
        if not m['單']:
            raise ValueError('這個數是什麼')
        格 = '邊' if 名 == 'triangle' and 有 & 表['邊'] and (not 有 & 表['周長']) and (not m['方']) else '面積' if m['方'] else '周長' if 有 & 表['周長'] else 長寬[0] if len({*長寬}) == 1 else next((k for k in ('邊', '底', '高') if 有 & 表[k]), '')
        if not m['方'] and 長寬 and 有 & 表['周長']:
            raise ValueError('兩格的字都有')
        出.append((格, m['數'], ('square ' if m['方'] else '') + m['單']))
    return 出

def _問哪格(問: str, 形: str, 正三角: bool=False, 等腰: bool=False) -> str:
    表, 有 = (_字(), {*re.findall('[a-z]+', 問.lower())})
    if 形 == 'trapezoid':
        return '' if 有 & {'than', 'times', 'sum', 'average'} else '面積' if 'area' in 有 else '高' if 有 & 表['高'] or {'far', 'apart'} <= 有 else '底' if 有 & 表['底'] else ''
    if 有 & {'than', 'times', 'exceed'}:
        return ''
    if 有 & 表['周長']:
        return '周長'
    if re.search(f'square {_長度}', 問.lower()) or 'area' in 有:
        return '面積'
    if 形 == 'square' and 有 & 表['寬'] and (not 有 & 表['長']):
        return '邊'
    if 有 & 表['寬']:
        return '寬' if not 有 & 表['長'] else ''
    if 有 & 表['底']:
        return '底'
    if 有 & 表['高']:
        return '高'
    if (形 == 'square' or 正三角) and 有 & (表['長'] | 表['邊']):
        return '邊'
    if 形 == 'triangle' and 等腰 and 有 & 表['邊']:
        return '腰'
    if 形 == 'triangle' and 有 & 表['邊'] and 有 & {'third', 'other', 'remaining'}:
        return '第三邊'
    if 形 == 'rectangle' and 有 & 表['邊'] and ('other' in 有):
        return '長'
    return '長' if 有 & 表['長'] and (not 有 & 表['邊']) else ''

def _靠牆(述: str, 問: str) -> str:
    段們 = [x for x in re.split('[.;]\\s*|, | and ', 述) if x.strip()]
    三 = [x for x in 段們 if re.search('(?i)\\b(?:three|3) (?:other |remaining )?sides\\b', x)]
    牆們 = [x for x in 段們 if {*re.findall('[a-z]+', x.lower())} & {*_字()['牆']}]
    量 = lambda x: re.findall(f'(\\d[\\d.]*) ({_長度})', x)
    牆 = [x for x in 牆們 if 量(x) and x not in 三]
    if len(三) != 1 or len(牆) != 1 or 三 == 牆 or (len((甲 := 量(三[0]))) != 1) or (len((乙 := 量(牆[0]))) != 1) or (len(量(述)) != 2) or (法._單數(甲[0][1]) != 法._單數(乙[0][1])):
        return ''
    if not re.search('(?i)\\b(?:along|on one|against|[a-z]+ side)\\b', 牆[0]) or not re.search('(?i)\\b(?:along|against|on)\\b', ' '.join(牆們)):
        return ''
    if {w for x in 段們 for w in re.findall('[a-z]+', x.lower())} - {*_字()['小字'], *_字()['牆'], *_字()['形'], *_字()['周長'], *_字()['長'], *_字()['寬'], *_字()['邊']} - {w.lower() for x in re.findall('(?i)\\brectangular ([a-z]+)(?: ([a-z]+))?', 述) for w in x}:
        return ''
    一圈 = f'{float(甲[0][0]) + float(乙[0][0]):g}'
    return f"The rectangle has a perimeter of {一圈} {甲[0][1]}. The {('width' if _問哪格(問, 'rectangle') == '長' else 'length')} is {乙[0][0]} {乙[0][1]}. "

def 照題(句們: list) -> list:
    from 概念 import 好幾個一樣的
    文 = ' '.join(句們).replace('’', "'")
    if 好幾個一樣的.管得到(文):
        return 句們
    if not re.search('(?i)\\b(?:rectang|square|triang|trapez)', 文) or not re.search(f'\\d (?:square )?{_長度}|times|twice', 文):
        return 句們
    式, 表 = _換數()
    from 比例的說法 import _寫成數字
    文 = re.sub(f"(?i)\\b(?:{'|'.join((w for w, v in 數詞.整數詞(百=False, 打=False).items() if v >= 20))})(?:-[a-z]+)?\\b", lambda m: _寫成數字(m[0]), 文)
    文 = re.sub('(?<=\\d)[- ]foot\\b', ' feet', 文)
    文 = re.sub('(\\d[\\d.]*)(?:%| percent) of (?=(?:its|the) (?:length|width)\\b)', lambda m: f'{Fraction(m[1]) / 100} of ', 文)
    文 = re.sub('(?<=\\d)-(?=[a-z])', ' ', 式.sub(lambda m: 表[m[0].lower()], 文))
    if not (m := re.search(f"(?i)\\b(?:what|how|{拔問._或('命令')})\\b[^?]*[?.]\\s*$", 文)):
        return 句們
    述, 問 = (文[:m.start()], m[0])
    if re.search('\\d', 問):
        if 述.strip() or not (夾 := re.match('(.+?) (?:whose|with|if|when|that has|given(?: that)?) (.+)$', 問.rstrip('?. '))) or re.search('\\d', 夾[1]):
            return 句們
        述, 問 = (夾[2] + '.', 夾[1] + '?')
    if not {*re.findall('[a-z]+', 文.lower())} & _字()['長'] - {'longer'} and re.search('(?i)\\brectang', 文):
        述, 問 = (re.sub('\\bheight\\b', 'length', re.sub('\\b(?:tall|high)\\b', 'long', x)) for x in (述, 問))
    if re.search('(?i)\\btrapez', 文):
        述, 問 = (re.sub('(?i)\\b(?:the )?distance between (?:them|the (?:two )?(?:bases|parallel sides))', 'the height', x) for x in (述, 問))
        述, 問 = (re.sub('(?i)\\bparallel (sides?|bases?)\\b', lambda m: 'bases' if m[1].endswith('s') else 'base', re.sub('(?i)\\bperpendicular ', '', x)) for x in (述, 問))
        述 = re.sub(f'(\\d[\\d.]*) and (\\d[\\d.]*) ({_長度})', '\\1 \\3 and \\2 \\3', 述)
    if re.search('(?i)\\brectang', 文):
        述, 問 = (re.sub('\\b(longer|shorter) sides?\\b', lambda m: 'length' if m[1] == 'longer' else 'width', x) for x in (述, 問))
        述 = re.sub(f'(?i)\\b(?:the sum of )?(?:the )?(?:length and (?:the )?width|width and (?:the )?length) (?:of (?:a|the) [a-z]+ )?(?:add up to|total|have a sum of|is) (\\d+) ({_長度})', lambda m: f'the perimeter is {2 * int(m[1])} {m[2]}', 述)
        問 = re.sub('(?i)^how (?:long|wide|many [a-z]+(?: long)?) is (?=the (?:length|width)\\b)', 'What is ', 問)
        if (靠 := _靠牆(述, 問)):
            述 = 靠
    字們 = re.findall('[a-z]+', (述 + ' ' + 問).lower())
    形 = _形(re.findall('[a-z]+', 文.lower()))
    兩格 = 一塊地的兩格.問的(問) if 形 in ('square', 'rectangle') else None
    要 = '兩格' if 兩格 else 形 and _問哪格(問, 形, 'equilateral' in 字們, 'isosceles' in 字們)
    if not 要 or (要 != '兩格' and 形 == 'square' and re.search('(?i)\\bsides\\b[^.?]*\\b(?:add|adds|sum|total|together|combined|altogether)\\b|\\b(?:sum|total|combined|altogether)\\b[^.?]*\\bsides\\b', 文)):
        return 句們
    if 要 == '周長' and re.search('(?i)\\bsides\\b', 問):
        from 概念 import 只算幾邊
        if (條 := 只算幾邊.要哪幾條(問)) and 條 not in ([('', 4)], [('', 0)]):
            return 句們
    名 = {w for a in re.finditer(f'(?i)\\b(?:rectangular|square|triangular|trapezoidal) (?!{_長度})([a-z]+)(?: ([a-z]+))?', 文) for w in (a[1], a[2] or '')}
    人名 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', 文) if 補空格._性別(w)} | {w.lower() for w in re.findall('(?:^|\\. )([A-Z][a-z]+) (?:walk|use|need|put|take)s?(?:ed|d)?\\b', 文)}
    if {w for w in 字們 if w not in _字()['小字'] | {*拔問._字()['命令']} and w not in _字()['形'] and (w not in 名 | 人名) and (not any((w in _字()[k] for k in ('長', '寬', '周長', '面積', '邊', '底', '高', '多', '少'))))}:
        return 句們
    if 形 == 'rectangle' and '邊' not in 要 and (改名 := {'長': 'width', '寬': 'length'}.get(要)):
        述 = re.sub('(?i)\\bone side (?:of the [a-z]+ )?(is|measures) (\\d[\\d.]* [a-z]+)(?: long)?', f'the {改名} \\1 \\2', 述)
    格: dict = {}
    比, 邊們, 底們, 前 = (None, [], [], '')
    try:
        for 段 in re.split('[.;]\\s*|, (?:and |with )?| and | with | whose | that is ', 述):
            for x in _哪格(段, 形):
                if x[0] == '比':
                    if 比:
                        return 句們
                    比 = x
                    continue
                哪 = '底' if 形 == 'trapezoid' and x[0] in ('', '長') and (前 == '底' or _字()['底'] & {*re.findall('[a-z]+', 段.lower())}) else 前 if 前 == '邊' and 形 == 'triangle' and (x[0] in ('', '長')) else x[0]
                if not 哪 or (哪 in 格 and 哪 != '邊' and (not (哪 == '底' and 形 == 'trapezoid'))):
                    return 句們
                前 = 哪
                if 哪 == '邊':
                    邊們.append(x)
                if 哪 == '底':
                    底們.append(x)
                格[哪] = (x[1], x[2])
    except ValueError:
        return 句們
    單們 = {法._單數(v[1].removeprefix('square ')) for v in 格.values()} | ({法._單數(比[4])} if 比 and 比[4] else set())
    問單 = re.search(f'\\b(?:in|many) (?:square )?({_長度})', 問.lower())
    if len(單們) != 1 or (問單 and 法._單數(問單[1]) not in 單們) or (要 in 格 and 要 not in ('邊', '底')):
        return 句們
    說 = {'周長': 'perimeter', '面積': 'area', '長': 'length', '寬': 'width', '底': 'base', '高': 'height'}
    問的 = {**{k: f'What is the {v} of the {形}?' for k, v in 說.items()}, '邊': f'How long is each side of the {形}?', '第三邊': 'How long is the third side?', '腰': '', '兩格': 兩格 and 一塊地的兩格.標準問句(*兩格[:3], 形, 兩格[4] or next((v[1].removeprefix('square ') for v in 格.values()), ''))}[要]
    if 形 == 'square':
        if len(格) != 1 or 比 or len(邊們) > 1 or ('長' in 格) or ('寬' in 格) or ('底' in 格) or ('高' in 格):
            return 句們
        哪, (值, 單) = next(iter(格.items()))
        return [f'A square has sides of {值} {單}.' if 哪 == '邊' else f"A square has {('an area' if 哪 == '面積' else 'a perimeter')} of {值} {單}.", 問的]
    if 形 == 'trapezoid':
        高, 面 = (格.get('高'), 格.get('面積'))
        if 邊們 or 比 or {*格} - {'底', '高', '面積'} or (要 in 格 and 要 != '底') or (len(底們) != (1 if 要 == '底' else 2)) or (len(格) != (3 if 要 == '底' else 2)):
            return 句們
        說們 = [f"an area of {' '.join(面)}" if 面 else '', f"a height of {' '.join(高)}" if 高 else '', f'bases of {底們[0][1]} {底們[0][2]} and {底們[1][1]} {底們[1][2]}' if len(底們) == 2 else f'one base of {底們[0][1]} {底們[0][2]}']
        說們 = [x for x in 說們 if x]
        return [f"A trapezoid has {', '.join(說們[:-1])}{(',' if len(說們) > 2 else '')} and {說們[-1]}.", 'What is the length of the other base of the trapezoid?' if 要 == '底' else 問的]
    if 形 == 'triangle':
        if 'equilateral' in 字們:
            return [f"An equilateral triangle has a perimeter of {' '.join(格['周長'])}.", 'How long is each side of the triangle?'] if {*格} == {'周長'} and 要 == '邊' else 句們
        if 'isosceles' in 字們:
            if {*格} == {'周長', '邊'} and 要 == '底' and (len(邊們) == 1) and {'equal', 'legs', 'leg'} & {*字們}:
                return [f"A triangle has a perimeter of {' '.join(格['周長'])}.", f'Two sides are {邊們[0][1]} {邊們[0][2]} and {邊們[0][1]} {邊們[0][2]}.', 'How long is the third side?']
            if {*格} == {'周長', '底'} and {*re.findall('[a-z]+', 問.lower())} & {'equal', 'legs', 'leg', 'other'}:
                return [f"An isosceles triangle has a perimeter of {' '.join(格['周長'])} and a base of {' '.join(格['底'])}.", 'How long is each leg of the isosceles triangle?']
            return 句們
        if 要 == '第三邊' and len(邊們) == 2 and ({*格} == {'邊', '周長'}):
            return [f"A triangle has a perimeter of {' '.join(格['周長'])}.", f'Two sides are {邊們[0][1]} {邊們[0][2]} and {邊們[1][1]} {邊們[1][2]}.', 問的]
        return 句們
    if 邊們 or {'底', '高'} & {*格} or len(格) + bool(比) != 2 or (比 and 要 in ('周長', '面積') and (要 in 格)):
        return 句們
    出 = []
    if 比:
        主, 客 = (說[比[1]], 說['寬' if 比[1] == '長' else '長'])
        if 比[2]:
            出.append(f"The {主} of a rectangle is {比[2]} {('of' if '/' in 比[2] else 'times')} its {客}.")
        else:
            出.append(f"The {主} of a rectangle is {比[3].lstrip('-')} {比[4]} {('less' if 比[3][0] == '-' else 'more')} than its {客}.")
    for 哪, (值, 單) in 格.items():
        出.append(f"The {說[哪]} of {('the' if 出 else 'a')} rectangle is {值} {單}.")
    return [*出, 問的]
