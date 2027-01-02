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

def _是這種(字: str, 型們, 要: dict) -> bool:
    from 常識 import 集合
    if '類' in 要 and any((集合.屬於(字, 大)['值'] == 1 for 大 in 要['類'].split())) or 字 in 要.get('字', '').split():
        return True
    return bool({*要['型'].split()} & {*型們}) if '型' in 要 else not {'類', '字'} & {*要}

def _對(物: dict, 要: dict) -> bool:
    return _是這種(物['原形'], [物['型別']], 要)

def 看(行們: list, 動: dict) -> dict:
    條們 = _表().get(動['原形'])
    if not 條們:
        return {}
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角 = [d for d in 語.取欄(行們, '角') if d['號'] == 動['號']]
    小 = {m['修'].lower() for m in 語.取欄(行們, '修') if m['號'] == 動['號']}
    中 = [條 for 條 in 條們 if _合(條, 詞, 角, 小)]
    細 = lambda 條: ('主' in 條, bool({'字', '類'} & {*條['受']}), '型' in 條['受'])
    前 = [條 for 條 in 中 if 細(條) == max(map(細, 中))]
    return 前[0] if 前 and len({條['向'] for 條 in 前}) == 1 else {}

def _合(條: dict, 詞: dict, 角: list, 小: set) -> bool:
    物們 = [詞[d['誰']] for d in 角 if d['誰'] in 詞 and d['角色'] == 條.get('角', '受') and (d['依據'] == 條.get('依據', d['依據']))]
    if 條.get('小詞', '') not in {'', *小} or any((x in 條 and (not any((d['角色'] == 條[x] for d in 角))) for x in ('付的', '收的'))):
        return False
    return any((_對(物, 條['受']) for 物 in 物們)) and ('主' not in 條 or any((d['角色'] == '主' and d['誰'] in 詞 and _對(詞[d['誰']], 條['主']) for d in 角)))

def 照字(原形: str, 物: str) -> str:
    import 文法部件
    for 條 in _表().get(原形, []):
        if not {'小詞', '角', '依據', '主'} & {*條} and 條['受'] and _是這種(物, 文法部件.型別(物), 條['受']):
            return 條['向']
    return ''
