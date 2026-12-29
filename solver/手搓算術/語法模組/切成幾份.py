# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 尺寸句 as 法
from 讀者寫行 import 一句

@lru_cache(1)
def 動詞們() -> frozenset:
    return frozenset((x for v in 法._詞['分開'] for x in (v, v + 's', v + 'd', v + 'ed', v + v[-1] + 'ed', v + 'es')))

def _是長度(字: str) -> bool:
    import 單位換算
    u = 單位換算.單位(法._單數(字.lower()))
    return bool(u) and u.dim.startswith('長度')

def 讀(句: str) -> list:
    from 概念.行成事實 import _料
    料 = _料(句)
    動們 = [k for k, v in 料.動.items() if v['原形'] in 法._詞['分開'] and v['情形'] in ('發生', '沒說')]
    if len(動們) != 1 or len(料.動) != 1 or any((料.動[動們[0]]['原形'] in 法._詞['對摺'] and d['值'] != '1/2' for d in 料.數)):
        return []
    受, 到, 處 = (料.誰(動們[0], 色) for 色 in ('受', '到', '處'))
    到 = 到 or [r['誰'] for r in 料.角 if 受 and r['號'] == 受[0] and (r['角色'] == '帶') and (r['依據'] == 'into')]
    數們 = [d for d in 料.數 if d['原字'].lower() not in ('a', 'an', 'the')]
    if len(受) != 1 or len(數們) != 1 or (受[0] in 料.詞 and (料.詞[受[0]]['單複'] == '多' or 料.詞[受[0]]['型別'] in ('人', '錢', '時間'))) or (受[0] not in {**料.詞, **料.代}) or (受[0] in 料.代 and 料.代[受[0]]['原字'].lower() != 'it'):
        return []
    d, 小, 幾 = (數們[0], None, None)
    if d['值'] == '1/2' and (到 or 處):
        幾 = '2'
    elif len(到) == 1 and d['跟'] == 到[0] and d['值'].isdigit() and (int(d['值']) > 1) and {m['修'].lower() for m in 料.修 if m['號'] in (到[0], *料.誰(到[0], '內'), 動們[0])} & {*法._詞['一樣大']}:
        小, 幾 = (料.起迄(到[0]), d['值'])
    每 = [m for m in 料.修 if len(到) == 1 and m['號'] == 到[0] and (d['跟'] == 到[0]) and (d['怎麼跟'] == '修') and _是長度(m['修'])]
    if not 幾 and len(每) == 1:
        小 = (int(料.詞[到[0]]['位']), int(料.詞[到[0]]['位']) + len(料.詞[到[0]]['原字']))
    elif not 幾:
        return []
    筆 = 一句(句, '幾何量')
    數 = next((n for n in 筆.數 if n.位 == int(d['位'])), None)
    整 = 筆.空('東西', int(料.代[受[0]]['位']), 料.代[受[0]]['原字']) if 受[0] in 料.代 else 筆.名(*料.起迄(受[0]))
    if not 幾:
        單 = int(每[0]['位'])
        筆.寫('切', 整, 筆.名(*小), 筆.名(單, 單 + len(每[0]['修'])), 數, 角色='切成每段多長')
        import 幾何寫行
        return 幾何寫行._交代(筆)
    筆.寫('切', 整, 筆.名(*小) if 小 else '沒寫', '等分', 幾 if 幾 == '2' and d['值'] == '1/2' else 數, 角色='切成幾份', 依=(數,) if d['值'] == '1/2' and 數 is not None else ())
    import 幾何寫行
    return 幾何寫行._交代(筆)
_塊 = '(?:piece|part|section|half|halve|slice|portion|triangle)s?'

def 說一塊(字: str, 問句: str) -> bool:
    低 = 字.lower()
    return 低 in ('half', 'halves') and bool(re.search('(?i)\\b(?:each|every|one|one of the|either) hal(?:f|ves)\\b', 問句)) or (低 == 'one' and bool(re.search(f'(?i)\\bone (?:of the )?(?:smaller )?{_塊}\\b', 問句)))

def 問一塊(問句: str) -> tuple:

    def 一塊(m):
        w = 法._單數(m[1].lower())
        return 'each ' + ('piece' if w in ('half', 'halve') else w)
    問 = re.sub(f'(?i)\\b(?:one of the|one|each|every|either) (?:equal |smaller |identical )?({_塊})\\b', 一塊, 問句)
    多 = []
    if (m := re.fullmatch('(?i)how long (?:is|was) (each [a-z]+)(?: in ([a-z]+))?\\s*\\?', 問.strip())):
        多.append(f"the length of {m[1].lower()} is ¿{(' ' + m[2] if m[2] else '')}")
    if (m := re.fullmatch('(?i)how many ([a-z]+) long (?:is|was) (each [a-z]+)\\s*\\?', 問.strip())):
        多.append(f'the length of {m[2].lower()} is ¿ {m[1].lower()}')
    if (m := re.fullmatch('(?i)how many (square [a-z]+) (?:is|was|are in|were in|are there in|were there in) (each [a-z]+)\\s*\\?', 問.strip())):
        多.append(f'the area of {m[2].lower()} is ¿ {m[1].lower()}')
    return (問, 多)
