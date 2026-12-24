# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 概念.大小 import _是, _量們, 料

@lru_cache(None)
def _說法(字: str) -> str:
    表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    return next((k for k in ('離', '互相', '名') if 字.lower() in 表[k]), '')

@lru_cache(None)
def _不動(原形: str) -> bool:
    from 詞網帳 import wn
    return 原形 == 'be' or any((x.lexname() == 'verb.stative' for x in wn.synsets(原形, 'v')[:2]))

def _兩頭(查, 動, 度):
    們 = 查.誰(動, '主')
    if len(們) != 1:
        return None
    主 = 們[0]
    if 主 in 查.卡 and _說法(查.字(主)) == '名':
        從, 到, 間 = (查.誰(主, '從'), 查.誰(主, '到'), [r['誰'] for r in 查.角.get(主, []) if r['角色'] == '內' and r['依據'].lower() == 'between'])
        if 間 and (not 從) and (not 到):
            return tuple(間) if len(間) == 2 else (間[0], '互相') if len(間) == 1 and 查.卡.get(間[0], {}).get('單複') == '多' else None
        if len(到) == 1 and (not 從) and (not 間):
            return (到[0], '空')
        return (從[0], 到[0]) if len(從) == len(到) == 1 and (not 間) else None
    從, 到 = (查.誰(動, '從'), 查.誰(動, '到'))
    if 度 in 查.誰(動, '樣') and (從 or 到) and (len(從) < 2) and (len(到) < 2) and (主 in 查.卡):
        if 查.是代(主):
            return (從[0], 到[0]) if 從 and 到 else (到[0], '空') if 到 and 查.字(主).lower() == 'it' else None
        return (主, 從[0]) if 從 and (not 到) else None
    說 = {_說法(查.字(r['依據'])) for r in 查.角.get(動, []) if r['誰'] == 度 and r['角色'] == '量' and (r['依據'] in 查.卡)} - {''}
    if len(說) != 1 or 主 not in 查.卡 or _是(('字', '動', '度量', '錢', '時間'), 主):
        return None
    if 說 == {'互相'}:
        return (主, '互相') if 查.卡[主].get('單複', '多') == '多' and (not 從) else None
    return (主, 從[0] if 從 else '空') if len(從) < 2 else None

def 讀(行們: list) -> list:
    查, 出 = (料(行們), [])
    if any((r['角色'] in ('比', '倍', '或') for r in 查.全部('角'))):
        return []
    量們 = _量們(查)
    for n, 度, 冪 in 量們:
        if sum((x[1] == 度 for x in 量們)) > 1:
            continue
        動們 = [r['號'] for r in 查.全部('角') if r['誰'] == 度 and r['角色'] in ('量', '樣') and 查.是動(r['號'])]
        if 冪 != 1 or len(set(動們)) != 1 or 查.卡[動們[0]]['情形'] != '發生' or (not _不動(查.卡[動們[0]]['原形'])):
            continue
        if any((m['修'].lower() == 'total' for m in 查.修.get(度, []))) or any((r['角色'] == '每' for r in 查.角.get(度, []))):
            continue
        if not (兩 := _兩頭(查, 動們[0], 度)):
            continue
        後 = [x for x in 查.疑 if x in 查.卡 and (not 查.是動(x)) and (查.位(x) > int(n['位']))]
        if 後 or any((x in 查.疑 for x in 兩)):
            continue
        出.append(語.行('相距', *兩, n['值'], 查.卡[度].get('原形', 查.小寫(度)), f"{n['原字']}@{n['位']}", '相距'))
    return 出
