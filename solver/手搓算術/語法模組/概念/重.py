# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import 圖形
import 螺旋語 as 語
from 概念.大小 import _是, 何時, 料, 名稱

@lru_cache(None)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def 字(哪種: str) -> list:
    return _表()[哪種]

def _是重量(查, 度) -> bool:
    u = 圖形._單位(查.小寫(度).rstrip('.'))
    return u.dim.startswith('重量') if u else any((x.endswith(('mass_unit', 'weight_unit')) for x in 查.卡[度].get('屬於', '').split()))

def _逗號each(查, 重) -> str:
    前 = [d for d in 查.全部('字') if d['原形'] == 'each' and 0 < 查.位(重) - int(d['位']) <= len('each with a total ')]
    們 = [k for k in 查.卡 if 前 and 查.位(k) < int(前[0]['位'])]
    近 = max(們, key=查.位, default='')
    return 近 if 近 and '多' in 查.卡[近].get('單複', '') and (int(前[0]['位']) - 查.位(近) - len(查.字(近)) <= 2) else ''

def _誰(查, 度):
    件 = [r for r in 查.全部('角') if r['誰'] == 度 and r['號'] in 查.卡]
    if len(件) != 1:
        return None
    動, 重 = (件[0]['號'], '')
    if 件[0]['角色'] == '內' and 查.小寫(動) in _表()['名']:
        重 = 動
        件 = [r for r in 查.全部('角') if r['誰'] == 重 and 查.是動(r['號'])]
        if not 件 and (誰 := _逗號each(查, 重)):
            return (誰, 重, None, next((d['號'] for d in 查.動們), ''))
        if len(件) != 1:
            return None
        動 = 件[0]['號']
    if 查.是動(動) and 件[0]['角色'] == '量' and (查.小寫(件[0]['依據']) in _表()['樣']):
        件, 重 = ([{**件[0], '角色': '受'}], 件[0]['依據'])
    if not 查.是動(動) or 查.卡[動]['情形'] not in ('發生', '沒說') or 件[0]['角色'] not in ('受', '樣') or any((r['角色'] in ('比', '倍') for r in 查.角.get(動, []))):
        return None
    主 = 查.誰(動, '主')
    if len(主) == 1 and _是(('字',), 主[0]):
        字位 = 查.位(主[0])
        主 = [x['對誰'] for x in 查.全部('連', 號=動, 怎麼連='形容') if x['對誰'] in 查.卡]
        if 主 and any((查.位(主[0]) < 查.位(k) < 字位 and (not _是(('字',), k)) for k in 查.卡)):
            return None
    if len(主) != 1 or 主[0] not in 查.卡:
        return None
    if 查.小寫(主[0]) in _表()['名'] and 查.卡[主[0]].get('單複') != '多' and (not 重) and (查.類.get(動) == '是'):
        重 = 主[0]
        主 = 查.誰(重, '屬') + 查.誰(重, '內')
    elif 查.類.get(動) == '是' and 件[0]['角色'] == '樣' and (not 重) and _就是(查, 主[0], 動):
        pass
    elif 查.卡[動]['原形'] not in _表()['動'] and (not (重 and (查.類.get(動) == '有' or 查.小寫(重) in _表()['樣']))):
        return None
    修 = {m['修'].lower() for m in 查.修.get(重, [])} if 重 else set()
    if len(主) != 1 or 主[0] not in 查.卡 or 修 - set(_表()['合']):
        return None
    return (主[0], 重 or 動, bool(修 or 查.誰(動, '共') or any((r['角色'] == '共' for r in 查.角.get(動, [])))), 動)

def _就是(查, 誰, 動) -> bool:
    return 查.型別(誰) in ('人', '動物', '容器', '食物', '穿戴', '家具', '車', '植物', '讀物') or (_說每個(查, 誰, 動) and (not _是(('字', '代'), 誰)))

def _說每個(查, 誰, 動) -> bool:
    return any((_是(('字',), x) for x in 查.誰(動, '主'))) or any((r['角色'] == '每' for r in 查.角.get(動, []))) or any((查.數是(n, '每一個') for n in 查.數.get(誰, []))) or any((d['哪種'] == '每一個' and 查.位(誰) < int(d['位']) < 查.位(動) for d in 查.全部('用處')))

def _一個還是一起(查, 誰, 合, 動) -> str:
    幾 = [n for n in 查.數.get(誰, []) if n['怎麼跟'] in ('幾個', '其中')]
    每 = _說每個(查, 誰, 動)
    幾個 = [Fraction(n['值']) for n in 幾 if n['值'].replace('/', '').isdigit()]
    多 = '多' in 查.卡[誰].get('單複', 查.卡[誰].get('線索', '')) and 1 not in 幾個 or any((k != 1 for k in 幾個))
    if 合:
        return '合重' if 多 and (not 每) else ''
    if 每 or not 多:
        return '重'
    return '合重' if any((k > 1 for k in 幾個)) else ''

def 讀(行們: list) -> list:
    查, 出 = (料(行們), [])
    位們 = {int(n['位']) for n in 查.照位}
    for n in 查.照位:
        度 = n['跟']
        if not _是(('度量',), 度) or 度 not in 查.卡 or n['怎麼跟'] not in ('幾個', '其中') or (not n['值'].replace('/', '').isdigit()):
            continue
        單位 = 查.卡[度].get('原形') or 查.小寫(度)
        if not _是重量(查, 度) or 查.疑 & {度} or len([m for m in 查.數.get(度, []) if m['值'].replace('/', '').isdigit()]) != 1 or any((r['角色'] == '每' for r in 查.角.get(度, []))):
            continue
        if int(n['位']) + len(n['原字']) + 1 in 位們 and n['怎麼跟'] == '其中' or any((r['誰'] in (度,) and r['角色'] == '或' for r in 查.全部('角'))):
            continue
        if not (得 := _誰(查, 度)):
            continue
        誰, 字, 合, 動 = 得
        if 誰 in 查.疑 or _是(('字', '動', '度量', '錢', '時間'), 誰) or (not (種 := ('重' if 合 is None else _一個還是一起(查, 誰, 合, 動)))):
            continue
        if any((r['誰'] == 度 and r['角色'] == '樣' for r in 查.角.get(動, []))) and 查.型別(誰) == '容器' and (種 == '重') and (圖形._單位(查.小寫(度).rstrip('.')).canon == '盎司') and (字 == 動):
            種 = '沒說'
        出.append(語.行('大小', 誰, 名稱(查, 誰), 種, n['值'], 單位, 1, 動, 何時(查, 動), ('each weight、' if 合 is None else '') + f"{查.字(誰)}@{查.位(誰)}、{n['原字']}@{n['位']}", '重'))
    return 出
