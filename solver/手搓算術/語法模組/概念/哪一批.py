# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
import 數
import 詞形
import 詞形通用
import 螺旋語 as 語
from 基本.查 import 字式, 字的用處
from 接基本行 import 基本行
批 = namedtuple('批', '頭 幾 盒 裝幾 物')
_幾 = '\\d+|[A-Za-z]+(?:-[a-z]+)?'
_每 = f"(?i:{字式('每一個')})"
_裝 = '(?:has|have|had|holds?|held|contains?|contained)'
_頭 = 'There (?:are|were)|(?:[A-Z][a-z]*|(?:The|A|His|Her) [a-z]+)(?: also)? (?:has|have|had)(?: also)?'
_物 = '[a-z]+(?: [a-z]+){0,2}?'
_帶 = '(?:of|with|containing|holding|that (?:holds?|contains?|has|have|had))'

def _值(w: str) -> int:
    值 = 數.取值((w or '').lower())
    return int(值) if 值 is not None and 值.denominator == 1 and (值 > 0) else 0

def _批們(身: list) -> tuple:
    出, i = ([], 0)
    while i < len(身):
        句 = 身[i]
        下 = 身[i + 1] if i + 1 < len(身) else ''
        if (m := re.match(f'(?P<頭>{_頭}) (?P<幾>{_幾}) (?:more |other )?(?P<盒>[a-z]+)\\.$', 句)) and _值(m['幾']) and (n := re.match(f'{_每} (?:one )?(?:of (?:these|those) )?(?P<盒>[a-z]+) {_裝} (?P<裝幾>{_幾}) (?P<物>{_物})\\.$', 下)) and (詞形.單(n['盒']) == 詞形.單(m['盒'])) and _值(n['裝幾']):
            出.append(批(m['頭'], _值(m['幾']), 詞形.單(m['盒']), _值(n['裝幾']), n['物']))
            i += 2
            continue
        if (m := re.match(f'(?P<頭>{_頭}) (?P<後>.+)\\.$', 句)):
            段們 = [re.match(f'(?P<幾>{_幾}) (?P<盒>[a-z]+) {_帶} (?P<裝幾>{_幾}) (?P<物>{_物})(?: (?:in|on|inside) {_每}(?: [a-z]+)?| {_每})?$', x) for x in re.split(f',? and (?=(?:{_幾}) [a-z]+ {_帶} )', m['後'])]
            if all(段們) and all((_值(x['幾']) and _值(x['裝幾']) for x in 段們)):
                出 += [批(m['頭'], _值(x['幾']), 詞形.單(x['盒']), _值(x['裝幾']), x['物']) for x in 段們]
                i += 1
                continue
        break
    return (出, i)

def _對到(們: list, 物: str, 裝幾: int) -> 批 | None:
    字們 = {詞形.單(w) for w in re.findall('[a-z]+', 物)}
    中 = [b for b in 們 if 字們 and 字們 <= {詞形.單(w) for w in b.物.split()} and (裝幾 in (0, b.裝幾))]
    return 中[0] if len(中) == 1 else None

def _稱呼(這批: 批, 們: list, 盒字: str) -> str:
    if len({b.物 for b in 們}) == len(們):
        return f'{盒字} of {這批.物}'
    return f"{('big' if 這批.裝幾 == max((b.裝幾 for b in 們)) else 'small')} {盒字}"

def _每盒都一樣(們: list, 後: list, 問: str) -> str:
    if len(們) < 2 or not 後 or len({(b.盒, b.裝幾, re.sub('^(?:A|The) ', '', b.頭)) for b in 們}) != 1 or (len({b.物 for b in 們}) == 1):
        return ''
    末 = {詞形.單(b.物.split()[-1]) for b in 們}
    要 = re.match('How many (?P<物>[a-z]+) (?:are|were|is|do|does|did|remain)\\b', 問)
    樣們 = {w for b in 們 for w in b.物.split()[:-1]}
    if len(末) != 1 or not 要 or 詞形.單(要['物']) not in 末 or any((w in re.findall('[a-z]+', ' '.join(後)) for w in 樣們)):
        return ''
    物, 盒 = (們[0].物.split()[-1], 們[0].盒)
    頭 = 們[0].頭
    return ' '.join([f"{頭} {sum((b.幾 for b in 們))} {詞形通用.生(盒, 'n', '複')}.", f'Each {盒} has {們[0].裝幾} {物}.', *後, 問])

def _叫清楚(句: str, 們: list) -> str:
    盒 = 們[0].盒
    多 = next((w for w in re.findall('[a-z]+', 句) if 詞形.單(w) == 盒 and w != 盒), '')
    名 = f"(?:{盒}{('|' + 多 if 多 else '')})"
    認了 = 0

    def 換(m) -> str:
        nonlocal 認了
        這批 = _對到(們, m['物'], _值(m['裝幾']) if m.groupdict().get('裝幾') else 0)
        幾 = _值(m['幾']) or {'a': 1, 'an': 1, 'another': 1, 'both': 2}.get(m['幾'].lower(), 0)
        用處 = {*字的用處(m['幾'].lower())}
        if not 這批 or (not 幾 and (數.取值(m['幾'].lower(), 相對=True) is None and (not {'沒說幾個', '指前面那個'} & 用處))) or (m['幾'].lower() == 'both' and 這批.幾 != 2):
            return m[0]
        認了 += 1
        if m['全'] and 幾 != 這批.幾:
            return m[0]
        頭 = str(幾) if 幾 else m['幾']
        return f"{頭} {_稱呼(這批, 們, m['盒'])}" if 幾 != 1 else f'1 {_稱呼(這批, 們, 盒)}'
    全 = f'(?P<全>\\b[Aa]ll (?:of )?(?:the )?)?\\b(?P<幾>{_幾})(?: of the| more| other| additional| extra)?'
    新 = re.sub(f'{全} (?P<盒>{名}) {_帶} (?:(?P<裝幾>\\d+|[a-z]+) )??(?P<物>(?!of\\b)[a-z]+(?: [a-z]+)??)(?= (?:is|are|was|were|to|for|and|from|away)\\b|[.,])', 換, 句)
    新 = re.sub(f'{全} (?P<物>[a-z]+(?:-[a-z]+)?) (?P<盒>{名})(?! of\\b)\\b', 換, 新)
    新 = re.sub('\\b(is|are|was|were) taken away\\b', '\\1 removed', 新)
    return 新 if 認了 and 認了 == len(re.findall(f'\\b{名}\\b', 句)) else ''
_一盒另一盒 = re.compile(f'^(?:One|The first|The small|The smaller|The big|The bigger|The larger|A) (?P<盒>[a-z]+) {_裝} (?P<甲>{_幾}) (?P<物>{_物})(?:,? (?:and|while) |\\. )(?:[Tt]he other|[Aa]nother|[Tt]he second|[Tt]he bigger|[Tt]he big|[Tt]he larger|[Tt]he smaller|[Tt]he small)(?: (?P<盒二>[a-z]+))? {_裝} (?P<乙>{_幾})(?: (?P<物二>{_物}))?\\.$')
_有兩盒 = re.compile(f'^(?P<主>{_頭}) (?:two|2) (?P<盒>[a-z]+)(?: of (?P<物>{_物}))?\\.$')

def _說的是幾個(句: str) -> bool:
    行們 = 基本行(句)
    比 = {d['位'] for d in 語.取欄(行們, '字') if d['級'] == '比較'}
    數行 = 語.取欄(行們, '數')
    return not any((d['乘'] or d['怎麼跟'] == '倍' for d in 數行)) and (not any((d['位'] in 比 and d['號'] in {x['跟'] for x in 數行} for d in 語.取欄(行們, '修'))))

def _單獨一盒(身: list, 問: str) -> str:
    for i in range(len(身)):
        for 幾句 in (1, 2):
            m = _一盒另一盒.match(' '.join(身[i:i + 幾句]))
            if m:
                break
        else:
            continue
        break
    else:
        return ''
    盒, 甲, 乙 = (詞形.單(m['盒']), _值(m['甲']), _值(m['乙']))
    前 = _有兩盒.match(身[i - 1]) if i == 1 else None
    後 = 身[i + 幾句:]
    if not 甲 or not 乙 or 甲 == 乙 or (i > 1) or (i == 1 and (not 前)) or (前 and 詞形.單(前['盒']) != 盒) or (m['盒二'] and 詞形.單(m['盒二']) != 盒) or (m['物二'] and 詞形.單(m['物二'].split()[-1]) != 詞形.單(m['物'].split()[-1])):
        return ''
    if not all((_說的是幾個(s) for s in 身[i:i + 幾句])):
        return ''
    第一, 第二 = (身[i].split()[1] if 身[i].startswith('The ') else 'first', 'second')
    if not re.match('(?:One|The first) ', 身[i]):
        第一 = 第二 = '-'
    物 = m['物']
    問盒 = re.match(f'How many (?:[a-z]+ )?{盒}', 問)

    def 那盒(x) -> str:
        形, 裝 = ((x['形'] or '').strip(), _值(x['裝']) if x['裝'] else 0)
        數 = {'smaller': min(甲, 乙), 'small': min(甲, 乙), 'bigger': max(甲, 乙), 'big': max(甲, 乙), 'larger': max(甲, 乙), 'first': 甲 if 第一 != '-' else 0, 'second': 乙 if 第二 != '-' else 0}.get(形, 0)
        if 裝:
            數 = 裝 if 裝 in (甲, 乙) and 數 in (0, 裝) else 0
        if 數 and 問盒:
            return x[0] if x['裡'] else f'1 {盒}'
        return f'{數} {(物 if 數 > 1 else 詞形.單(物))}' if 數 else x[0]
    新後 = [re.sub(f'\\b(?P<裡>(?:[Aa]ll )?(?:of )?[Tt]he [a-z]+ (?:in|from) )?(?P<前>[Tt]he) (?:(?P<形>[a-z]+) )?{盒}(?: {_帶} (?:only )?(?P<裝>{_幾}) [a-z]+(?: [a-z]+)?(?= (?:is|was|to|away|for|and)\\b|[.,]))?', 那盒, s) for s in 後]
    if 問盒:
        return ' '.join([f"{(前['主'] if 前 else 'There are')} 2 {(前['盒'] if 前 else 詞形通用.生(盒, 'n', '複'))}.", *新後, 問]) if 新後 != 後 and (not any((re.search(f'\\b(?<!1 ){盒}', s) for s in 新後))) else ''
    if not 後 and re.search(f'\\b(?:in all|altogether|in total|combined)\\b|\\b(?:in|on) (?:both|the two) {盒}', 問):
        問 = re.sub(f' (?:in|on) (?:both|the two) {盒}[a-z]*(?: (?:in all|altogether|in total|combined))?\\?$', ' there in all?', 問)
        新後 = ['']
    if 新後 == 後 or any((re.search(f"\\b(?:{盒}|{詞形通用.生(盒, 'n', '複')})", s) for s in [*新後, 問])):
        return ''
    新後 = [re.sub('^(\\d+ (?:[a-z]+ )*?[a-z]+s) (is|was)\\b', lambda x: f"{x[1]} {('are' if x[2] == 'is' else 'were')}", s) for s in 新後]
    return ' '.join([f"{(前['主'] if 前 else 'There are')} {甲} {物} and {乙} {物}.", *filter(None, 新後), 問])

def 兩個地方(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.match('^(?P<頭>How many (?:[a-z]+ ){1,3}?)(?:are|were) (?:there )?(?:in|on|at) (?:both|the two|both of the|these two) (?P<處>[a-z]+)(?: (?:in all|altogether|in total|combined|together))?\\?$', 問)
    if not m:
        return 題
    處 = 詞形.單(m['處'])
    說 = [s for s in 身 if re.match(f'(?:(?:One|The other|The first|The second|A|Another|The [a-z]+) {處}|{處.capitalize()} (?:[A-Z]|\\d+))\\b', s)]
    if len(說) != 2 or any((re.search(f'\\b{處}', s, re.I) for s in 身 if s not in 說)):
        return 題
    from . import 換個叫法
    import 接基本行
    if 換個叫法.兩個都參加沒說(接基本行.基本行(問), [接基本行.基本行(s) for s in 身]):
        return 題
    身 = [re.sub(f'^One {處}\\b', f'A {處}', re.sub(f'^The other {處}\\b', f'Another {處}', s)) for s in 身]
    return ' '.join([*身, f"{m['頭']}are there in all?"])

def 載著的(題: str) -> str:
    if re.search(' each and ', 題):
        題 = re.sub(f'(?P<頭>\\b(?:{_幾}) (?P<盒>[a-z]+) {_帶} (?:1|one|a) [a-z]+(?: [a-z]+)?) each(?=[.,]| and\\b)', lambda m: f"{m['頭']} in each {詞形.單(m['盒'])}", 題)
        if 'in each' in 題:
            題 = re.sub(f'(?P<頭>\\b(?:{_幾}) (?P<盒>[a-z]+) {_帶} (?:{_幾}) [a-z]+(?: [a-z]+)?) each(?= and\\b)', lambda m: f"{m['頭']} in each {詞形.單(m['盒'])}", 題)
    return re.sub(f'\\b(?:(carries|holds)|(carried|held)) (?=(?:{_幾}) [a-z]+ {_帶} (?:{_幾}) {_物} (?:each|in each)\\b)', lambda m: 'has ' if m[1] else 'had ', 題)

def 換(題: str) -> str:
    import 題文正規
    if not 題.isascii():
        return 題
    題 = 兩個地方(載著的(題))
    *身, 問 = 題文正規.切句(題) or ['']
    if not 題.isascii() or len(身) < 2:
        return 題
    if (新題 := _單獨一盒(身, 問)):
        return 新題
    們, 到 = _批們(身)
    後 = 身[到:]
    if (新題 := _每盒都一樣(們, 後, 問)):
        return 新題
    if len(們) < 2 or not 後 or len({b.盒 for b in 們}) != 1 or (len({b.物 for b in 們}) != len(們) and (not (len(們) == 2 and 們[0].裝幾 != 們[1].裝幾))):
        return 題
    盒 = 們[0].盒
    說盒 = lambda s: any((詞形.單(w) == 盒 for w in re.findall('[a-z]+', s.lower())))
    新後 = [_叫清楚(s, 們) if 說盒(s) else s for s in 後]
    if '' in 新後 or (新後 == 後 and (not any((說盒(s) for s in 後)))):
        return 題
    們 = [b._replace(頭=re.sub('^A (?=[a-z]+ )', 'The ', b.頭)) if i and b.頭 == 們[i - 1].頭 else b for i, b in enumerate(們)]
    每盒 = 'had' if ' had ' in ' '.join(身[:到]) and ' has ' not in ' '.join(身[:到]) else 'has'
    頭後 = [x for b in 們 for x in (f"{b.頭} {b.幾} {_稱呼(b, 們, 詞形通用.生(b.盒, 'n', '複') if b.幾 > 1 else b.盒)}.", f'Each {_稱呼(b, 們, b.盒)} {每盒} {b.裝幾} {b.物}.')]
    return ' '.join([*頭後, *新後, 問])
