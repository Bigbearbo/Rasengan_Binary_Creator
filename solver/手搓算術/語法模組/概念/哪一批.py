# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
import 數
import 詞形
import 詞形通用
from 基本.查 import 字式, 字的用處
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
        if not 這批 or (not 幾 and (數.取值(m['幾'].lower()) is None and (not {'沒說幾個', '指前面那個'} & 用處))) or (m['幾'].lower() == 'both' and 這批.幾 != 2):
            return m[0]
        認了 += 1
        if m['全'] and 幾 != 這批.幾:
            return m[0]
        頭 = str(幾) if 幾 else m['幾']
        return f"{頭} {m['盒']} of {這批.物}" if 幾 != 1 else f'1 {盒} of {這批.物}'
    全 = f'(?P<全>\\b[Aa]ll (?:of )?(?:the )?)?\\b(?P<幾>{_幾})(?: of the| more| other| additional| extra)?'
    新 = re.sub(f'{全} (?P<盒>{名}) {_帶} (?:(?P<裝幾>\\d+|[a-z]+) )??(?P<物>(?!of\\b)[a-z]+(?: [a-z]+)??)(?= (?:is|are|was|were|to|for|and|from|away)\\b|[.,])', 換, 句)
    新 = re.sub(f'{全} (?P<物>[a-z]+(?:-[a-z]+)?) (?P<盒>{名})(?! of\\b)\\b', 換, 新)
    新 = re.sub('\\b(is|are|was|were) taken away\\b', '\\1 removed', 新)
    return 新 if 認了 and 認了 == len(re.findall(f'\\b{名}\\b', 句)) else ''

def 換(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 題.isascii() or len(身) < 2:
        return 題
    們, 到 = _批們(身)
    後 = 身[到:]
    if len(們) < 2 or not 後 or len({b.盒 for b in 們}) != 1 or (len({b.物 for b in 們}) != len(們)):
        return 題
    盒 = 們[0].盒
    說盒 = lambda s: any((詞形.單(w) == 盒 for w in re.findall('[a-z]+', s.lower())))
    新後 = [_叫清楚(s, 們) if 說盒(s) else s for s in 後]
    if '' in 新後 or (新後 == 後 and (not any((說盒(s) for s in 後)))):
        return 題
    們 = [b._replace(頭=re.sub('^A (?=[a-z]+ )', 'The ', b.頭)) if i and b.頭 == 們[i - 1].頭 else b for i, b in enumerate(們)]
    頭後 = [x for b in 們 for x in (f"{b.頭} {b.幾} {(詞形通用.生(b.盒, 'n', '複') if b.幾 > 1 else b.盒)} of {b.物}.", f'Each {b.盒} of {b.物} has {b.裝幾} {b.物}.')]
    return ' '.join([*頭後, *新後, 問])
