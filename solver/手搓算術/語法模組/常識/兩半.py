# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def _表() -> dict:
    import 詞形
    出 = {}
    表 = json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))
    for a, b in [*表['對'], *((x, y) for 組 in 表['組'] for x in 組['甲'] for y in 組['乙'])]:
        for x, y in ((a, b), (b, a)):
            for 形 in {x, 詞形.幹(x) or x}:
                出.setdefault(形, set()).add(y)
    return 出

@lru_cache(1)
def _好壞() -> dict:
    甲, 乙 = json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['好壞']
    return {**{w: frozenset(乙) for w in 甲}, **{w: frozenset(甲) for w in 乙}}

@lru_cache(1)
def _好和壞() -> tuple:
    表 = json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))
    return tuple((tuple(dict.fromkeys([*甲, *乙])) for 甲, 乙 in zip(表['好壞'], 表['只在分好壞時'])))

def 好的字() -> tuple:
    return _好和壞()[0]

def 壞的字() -> tuple:
    return _好和壞()[1]

@lru_cache(1)
def _說法表() -> dict:
    表 = json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['好壞說法']
    return {話: 字 for 字, 們 in 表.items() for 話 in 們}

def 好壞說法(條: str) -> str:
    import 詞形
    字們 = [w for w in 條.lower().split() if w not in ('the', 'a', 'an')]
    return _說法表().get(' '.join([詞形.動詞原形(字們[0]) or 字們[0], *字們[1:]]), '') if 字們 else ''

def 另一半(字: str) -> frozenset:
    from . import 結果
    return frozenset(_表().get(字.lower(), ())) | 結果.對錯的另一邊(字) | _好壞().get(字.lower(), frozenset())

@lru_cache(1)
def 換得過去的對() -> tuple:
    return tuple(map(tuple, json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['換得過去']))

def 換得過去(甲: str, 乙: str) -> bool:
    return 乙.lower() in 另一半(甲) or any(({甲.lower(), 乙.lower()} == {*對} for 對 in 換得過去的對()))

@lru_cache(1)
def 表態() -> tuple:
    return tuple((frozenset(對) for 對 in json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['表態']))

def 兩個裡另一個(字: str) -> set:
    表 = json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['兩個裡']
    return {'other'} | {y for 對 in 表 for x, y in (對, 對[::-1]) if x == 字.lower()}

@lru_cache(1)
def 平常是樣子的字() -> frozenset:
    占 = {w for 組 in _組們() for w in 組['甲'] + 組['乙']}
    return frozenset(占 | {w for w, 們 in _表().items() if not any((相反(x, w) for x in 們))})

@lru_cache(1)
def 姿勢() -> frozenset:
    return frozenset(json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['姿勢'])

def 問的是弄成的(題身: str, 問: str) -> bool:
    import re
    import 詞形
    from 基本.查 import 用處的字
    問字 = {*re.findall('[a-z]+', 問.lower().replace("n't", ' not'))}
    if 問字 & {'not', *用處的字('沒有')}:
        return False
    原們 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 題身.lower())}
    尾 = re.search('\\b(?:is|are|was|were) (?:now |already )?([a-z]+)\\?$', 問.strip().lower())
    return bool({變成().get(w) for w in 原們} & 問字 or (尾 and 尾[1] not in 用處的字('收場時還在的') and ((詞形.查動詞(尾[1]) or {}).get('形') in ('過', '分', '過分')) and (詞形.動詞原形(尾[1]) in 原們)))

@lru_cache(1)
def 變成() -> dict:
    return json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['變成']

@lru_cache(1)
def 弄壞成() -> dict:
    表 = json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))
    return {**{k: v for k, v in 表['變成'].items() if v in 壞的字()}, **表['弄壞成']}

@lru_cache(1)
def _成敗() -> list:
    return json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['成敗']

def 是成敗(動: str) -> bool:
    return any((動 in 對 for 對 in _成敗()))

def 成敗的另一個(動: str) -> set:
    return {x for 對 in _成敗() if 動 in 對 for x in 對 if x != 動}

def 成敗相反(甲: str, 乙: str) -> bool:
    import 詞形
    (a, *甲物), (b, *乙物) = (甲.lower().split() or [''], 乙.lower().split() or [''])
    物 = [{w for w in x if w not in ('the', 'a', 'an', 'it', 'their', 'his', 'her')} for x in (甲物, 乙物)]
    return any(({詞形.動詞原形(a) or a, 詞形.動詞原形(b) or b} == {*對} for 對 in _成敗())) and (物[0] == 物[1] or not 物[0] or (not 物[1]))

@lru_cache(1)
def _組們() -> list:
    return json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['組']

def 還有別種(字: str) -> bool:
    return any((字.lower() in 組['甲'] + 組['乙'] for 組 in _組們()))

@lru_cache(1)
def _怎麼做的() -> frozenset:
    表 = json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))
    return frozenset((w for 組 in _組們() if 組['名'] in 表['怎麼做的組'] for w in 組['甲'] + 組['乙']))

def 是怎麼做的(字: str) -> bool:
    return 字.lower() in _怎麼做的()

@lru_cache(1)
def 占地方的字() -> frozenset:
    return frozenset((w for 組 in _組們() for w in 組['甲']))

@lru_cache(1)
def _字頭() -> tuple:
    return tuple(json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['否定字頭'])

def 相反(長: str, 短: str) -> bool:
    return any((長.lower() == 頭 + 短.lower() for 頭 in _字頭()))

@lru_cache(None)
def 另一種(字: str, 群: str) -> str:
    for x in json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['另一種']:
        if 群 in x['在'] and 字 in (x['甲'], x['乙']):
            return x['乙'] if 字 == x['甲'] else x['甲']
    return ''

@lru_cache(None)
def 只說了一種人(字: str, 群: str) -> bool:
    import 集合表
    from 詞網帳 import wn
    上 = {p.name() for s in wn.synsets(字, 'n')[:2] for q in s.hypernym_paths() for p in q}
    return bool(集合表._型別(字)[1].get('性') and 上 & {'male.n.02', 'female.n.02'}) and (not 集合表._型別(群)[1].get('性'))

@lru_cache(None)
def 是卸下(動: str) -> bool:
    from 詞網帳 import wn
    底 = next((動[len(頭):] for 頭 in ('un', 'off') if 動.startswith(頭) and len(動) > len(頭) + 2), '')
    return bool(底) and any((h.name() in ('fill.v.01', 'put.v.01', 'lade.v.01') for x in wn.synsets(底, 'v')[:2] for p in x.hypernym_paths() for h in p))
