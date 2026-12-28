# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import 裝多少的說法 as 裝

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

@lru_cache(None)
def _長(w: str) -> str:
    import 單位換算
    u = 單位換算.單位(w)
    return u.english[1] if u and u.dim.startswith('長') else ''

def _寫成數(文: str) -> str:
    import 數詞
    十, 個 = (數詞.十, 數詞.一到(19))
    文 = re.sub(f'(?i)\\b({數詞.串(十)})(?:-({數詞.串(個)}))?\\b', lambda m: str(十[m[1].lower()] + (個[m[2].lower()] if m[2] else 0)), 文)
    return 裝._換成數(re.sub(f'(?i)\\b{數詞.串(個)}\\b(?=(?:,| by\\b| and \\d| x\\b))', lambda m: str(個[m[0].lower()]), 文))
_一串 = re.compile('(?i)(?<![\\w.])(\\d+(?:\\.\\d+)?)(?:[ -](?!by\\b|x\\b|and\\b)([a-z]+))?((?:(?: by | x |, and |, | and )\\d+(?:\\.\\d+)?(?:[ -](?!by\\b|x\\b|and\\b)[a-z]+)?)*)')

def _串們(片: str):
    for m in _一串.finditer(片):
        對 = [(m[1], m[2] or '')] + re.findall('(\\d+(?:\\.\\d+)?)(?:[ -](?!by\\b|x\\b|and\\b)([a-z]+))?', m[3] or '')
        單們 = {_長(u) for _, u in 對 if u}
        if len(單們) == 1 and '' not in 單們:
            yield (m.start(), m.end(), [n for n, _ in 對], 單們.pop())

def _聽(身: str) -> dict | None:
    出 = {'底': [], '三': [], '深': '', '高': '', '水': None, '成': '', '單': set(), '量': set()}
    界 = [0, *[m.end() for m in re.finditer('[.] |,? and (?=[a-z]+s? )|; ', 身)], len(身)]
    用過 = []
    for a, b, 數, 單 in _串們(身):
        頭 = max((x for x in 界 if x <= a))
        片 = 身[頭:min((x for x in 界 if x >= b))]
        if len(數) == 3 and (not 出['三']):
            出['三'] = 數
        elif len(數) == 2 and (not 出['底']) and _有('底', 片):
            出['底'] = 數
        elif len(數) == 1 and _有('水多深', 身[頭:b] if 'water' in 片.lower() else 身[身.rfind('. ', 0, a) + 1:b]) and re.search('(?i)\\bwater\\b', 身[身.rfind('. ', 0, a) + 1:b]) and (not 出['深']):
            出['深'] = 數[0]
        elif len(數) == 1 and _有('箱子多高', 片) and (not 出['高']):
            出['高'] = 數[0]
        else:
            return None
        出['單'].add(單)
        用過.append((a, b))
    for m in re.finditer('(?<![\\w.])\\d+(?:\\.\\d+|/\\d+)?%?', 身):
        if any((a <= m.start() < b for a, b in 用過)):
            continue
        後 = 身[m.end():]
        if re.match('(?i) (?:of the way )?(?:full|filled)\\b', 後) and (not 出['成']):
            出['成'] = m[0]
            continue
        u = re.match(' (?:more )?([a-z]+)', 後)
        單 = 裝._單位(u[1]) if u else ''
        if not 單 or '/' in m[0] or '%' in m[0]:
            return None
        出['量'].add(單)
        片 = 身[max((x for x in 界 if x <= m.start())):min((x for x in 界 if x >= m.end()))]
        多 = Fraction(m[0])
        if 出['水'] is None:
            if not re.search('(?i)\\b(?:contains?|contained|has|had|holds?|held|with|there (?:are|were)) (?:only )?$', 身[:m.start()]):
                return None
            出['水'] = 多
        elif (向 := 裝._往哪(片)):
            出['水'] += 向 * 多
        else:
            return None
    return 出

def 照題(題: str) -> str:
    if not re.search('(?i)\\bwater\\b|\\bliters?\\b', 題) or re.search('[\\u4e00-\\u9fff$]', 題) or re.search('(?i)\\b(?:long|wide)\\b', 題):
        return 題
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    身, 問 = (_寫成數(' '.join(句)), 裝._問寫一種(問))
    if not 句 or not 問.endswith('?') or re.search('\\d', 問) or _有('看不懂', 身) or _有('看不懂', 問) or any((not re.search('\\d', _寫成數(x)) for x in 句)) or (not any((裝._是桶(w) or w in ('aquarium', 'pool') for w in re.findall('[a-z]+', 身)))):
        return 題
    聽 = _聽(身)
    if not 聽 or len(聽['單']) != 1 or len(聽['量']) > 1 or (聽['三'] and (聽['底'] or 聽['高'])) or (not (聽['三'] or 聽['底'])):
        return 題
    單 = 聽['單'].pop()
    長, 寬, 高 = 聽['三'] or [*聽['底'], 聽['高']]
    箱 = f'A tank is {長} {單} long, {寬} {單} wide, and {高} {單} tall.' if 高 else f'A tank is {長} {單} long and {寬} {單} wide.'
    有幾種 = (聽['水'] is not None) + bool(聽['深']) + bool(聽['成'])
    if 有幾種 > 1 or (聽['成'] and (not 高)) or (聽['水'] is not None and (聽['水'] <= 0 or 聽['水'].denominator not in (1, 2, 4, 5, 10, 20, 25, 50, 100))):
        return 題
    水 = f" The tank has {float(聽['水']):g} {next(iter(聽['量']))} of water." if 聽['水'] is not None else f" The water is {聽['深']} {單} deep." if 聽['深'] else f" The tank is {聽['成']} full." if 聽['成'] else ''
    if _有('問多深', 問) and 水:
        return f'{箱}{水} How deep is the water in {單}?'
    公升 = re.search('(?i)\\bliters?\\b', 問)
    if 公升 and _有('問裝得下', 問) and 高 and (not 水):
        return f'{箱} How many liters can the tank hold?'
    return f'{箱}{水} How many liters of water are in the tank?' if 公升 and _有('問水量', 問) and 水 and (not _有('問裝得下', 問)) and (聽['水'] is None) else 題
寫成數 = _寫成數
