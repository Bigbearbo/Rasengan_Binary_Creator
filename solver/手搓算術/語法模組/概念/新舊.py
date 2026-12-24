# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 查行

@lru_cache(1)
def _字() -> dict:
    表 = json.loads(Path(__file__).with_name('新舊.json').read_text(encoding='utf-8'))
    return {w: 哪 for 哪 in ('新', '舊') for w in 表[哪]}

def _提到(料: 查行, k: int) -> list:
    出 = []
    for h, 詞 in 料.卡.items():
        修 = [m for m in 料.修.get(h, []) if m['修'].lower() in _字()]
        if len(修) != 1 or 詞.get('單複') == '多' or any((d['值'].isdigit() and int(d['值']) > 1 for d in 料.數.get(h, []))):
            continue
        省 = h.startswith('字') or 料.是代(h)
        主 = [x for x in 料.誰(h, '屬')] or [x for r in 料.全部('角', 誰=h) if r['角色'] == '受' for x in 料.誰(r['號'], '主') if 料.是人(x) or 料.是代(x)]
        出.append({'號': f'{h}@{k}', '名': '' if 省 else 詞['原形'].lower(), '誰': 主[0] if len(主) == 1 else '', '代': len(主) == 1 and 料.是代(主[0]), '人名': '' if len(主) != 1 or 料.是代(主[0]) else 料.卡.get(主[0], {}).get('原字') or '', '句': k, '哪個': _字()[修[0]['修'].lower()], '位': f"{(詞['位'] if 詞.get('位') else 修[0]['位'])}@{k}"})
    return 出

def 讀全(行們們: list) -> list:
    提 = [x for k, 行們 in enumerate(行們們, 1) for x in _提到(查行(行們), k)]
    for i, x in enumerate(提):
        if not x['名']:
            x['名'] = next((y['名'] for y in reversed(提[:i]) if y['名']), '')
    出 = []
    for 名 in dict.fromkeys((x['名'] for x in 提 if x['名'])):
        們 = [x for x in 提 if x['名'] == 名]
        人 = dict.fromkeys((x['人名'] for x in 們 if x['人名']))
        if len(人) > 1:
            if any((x['代'] for x in 們)):
                出.append(語.行('疑', 們[0]['號'], f'{名} 有新有舊，可是不只一個人有，his 說的是誰看不出', '新舊'))
                continue
            組們 = [[x for x in 們 if x['人名'] == p] for p in 人]
        else:
            組們 = [們]
        for 組 in 組們:
            頭 = {哪: next((x for x in 組 if x['哪個'] == 哪), None) for 哪 in ('新', '舊')}
            if None in 頭.values():
                continue
            主 = next((f"{x['誰']}@{x['句']}" for x in 組 if x['人名']), next((f"{x['誰']}@{x['句']}" for x in 組 if x['誰']), ''))
            出 += [語.行('新舊', x['號'], 名, 主, x['哪個'], 頭['舊' if x['哪個'] == '新' else '新']['號'], 頭[x['哪個']]['號'], x['位']) for x in 組]
    return 出
