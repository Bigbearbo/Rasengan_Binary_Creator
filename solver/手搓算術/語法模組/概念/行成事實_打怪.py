# -*- coding: utf-8 -*-
from __future__ import annotations
import 載入

def _表() -> dict:
    return 載入.表('常識/打怪.json')

def _幾點血(料) -> list:
    return [n for n in 料.數 if n['怎麼跟'] == '幾個' and n['跟'] in 料.詞 and (料.句[slice(*料.起迄(n['跟']))].lower() == _表()['傷害算在'])]

def _那個(寫, 號: str):
    return 寫.筆.空('人') if 號 in 寫.料.代 and 寫.料.代[號]['原字'].lower() in ('it', 'its') else 寫.人(號)

def 讀(寫) -> bool:
    料, 表 = (寫.料, _表())
    成 = False
    for v, d in 料.動.items():
        if d['情形'] != '發生':
            continue
        原, 主, 受 = (d['原形'], [x for x in 料.誰(v, '主') if x != '空'], 料.誰(v, '受'))
        for n in _幾點血(料):
            東 = n['跟']
            誰 = 受 if 原 in 表['打到人'] and 東 in 料.誰(v, '為') else 料.誰(v, '到') if 原 in 表['打出'] and 東 in 受 else 主 if 原 in 表['挨'] and 東 in 受 else []
            if len(誰) != 1 or 誰[0] not in {**料.詞, **料.代}:
                continue
            寫.筆.寫('移轉', _那個(寫, 誰[0]), '外', 寫.物(東), 寫.數(n), 角色=d['原字'])
            成 = True
        if 原 in 表['補'] and len(受) == 1 and (數 := [n for n in 料.數 if n['跟'] == 受[0] and n['怎麼跟'] == '幾個']):
            喝 = [r['號'] for r in 料.角 if r['角色'] == '受' and 主 and (r['誰'] == 主[0]) and (r['號'] != v)]
            誰 = [x for x in (料.誰(喝[0], '主') if 喝 else 主) if x != '空']
            if len(數) == 1 and len(誰) == 1:
                是人喝的 = 誰[0] in 料.詞 and 料.詞[誰[0]]['型別'] not in ('人', '動物', '不明', '未定')
                寫.筆.寫('移轉', '外', 寫.筆.空('人') if 是人喝的 else _那個(寫, 誰[0]), 寫.物(受[0]), 寫.數(數[0]), 角色=d['原字'])
                成 = True
    if 成:
        for n in 料.數:
            if n['值'] == '1' and n['原字'].lower() in ('a', 'an'):
                寫.用過.add(int(n['位']))
    return 成
