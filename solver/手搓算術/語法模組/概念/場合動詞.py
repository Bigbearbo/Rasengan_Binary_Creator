# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import json
import pathlib
import 螺旋語 as 語

@functools.lru_cache(maxsize=1)
def _表() -> dict:
    出: dict = {}
    for 條 in json.loads((pathlib.Path(__file__).resolve().parents[1] / '常識' / '場合動詞.json').read_text(encoding='utf-8'))['動詞']:
        for w in 條['動'].split():
            出.setdefault(w, []).append(條)
    return 出

def _對(物: dict, 要: dict) -> bool:
    return 物['原形'] in 要['字'].split() if '字' in 要 else 物['型別'] in 要.get('型', 物['型別']).split()

def 看(行們: list, 動: dict) -> dict:
    條們 = _表().get(動['原形'])
    if not 條們:
        return {}
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角 = [d for d in 語.取欄(行們, '角') if d['號'] == 動['號']]
    小 = {m['修'].lower() for m in 語.取欄(行們, '修') if m['號'] == 動['號']}
    for 條 in 條們:
        物們 = [詞[d['誰']] for d in 角 if d['誰'] in 詞 and d['角色'] == 條.get('角', '受') and (d['依據'] == 條.get('依據', d['依據']))]
        if 條.get('小詞', '') not in {'', *小} or any((x in 條 and (not any((d['角色'] == 條[x] for d in 角))) for x in ('付的', '收的'))):
            continue
        if any((_對(物, 條['受']) for 物 in 物們)) and ('主' not in 條 or any((d['角色'] == '主' and d['誰'] in 詞 and _對(詞[d['誰']], 條['主']) for d in 角))):
            return 條
    return {}

def 照字(原形: str, 物: str) -> str:
    import 文法部件
    for 條 in _表().get(原形, []):
        if not {'小詞', '角', '依據', '主'} & {*條} and (物 in 條['受']['字'].split() if '字' in 條['受'] else {*條['受'].get('型', '').split()} & {*文法部件.型別(物)}):
            return 條['向']
    return ''
