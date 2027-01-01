# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 移轉讀者 import 切詞
from 讀者寫行 import 一句
from . import 動作
_要做到 = {'must', 'should', 'so', 'that', 'need', 'needs', 'needed', 'to', 'for', 'in', 'order', 'all', 'out', 'away', 'off', 'more'}

@lru_cache(None)
def _佔的字() -> tuple:
    return tuple(json.loads((Path(__file__).resolve().parents[1] / '字義.json').read_text(encoding='utf-8'))['佔']['字'])

def _加或減(動: dict, 被動: bool) -> str:
    看 = 動作.看(動['原形'])
    if 看.自己 or 看.手上 in ('得', '失'):
        return '加' if 看.自己 == '進來' or (看.手上 == '得' and (not 看.自己)) else '減'
    return '加' if 看.東西 == '在放的地方' else '減' if 被動 and 看.哪種 == '拿到' else ''

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 數們, 動們 = (語.取欄(行們, k) for k in ('角', '數', '動'))
    問 = [n for n in 數們 if n['值'] == 'x' and n['跟'] in 詞]
    成 = [n for n in 數們 if n['乘'] == '*' and '/' in n['值'] and (n['怎麼跟'] == '其中') and (n['跟'] in 詞)]
    if len(問) != 1 or len(成) != 1 or any((v['情形'] in ('沒做', '不能') for v in 動們)):
        return None
    if [n for n in 數們 if n not in (*問, *成) and n['原字'].lower() not in ('a', 'an', 'the', 'all')]:
        return None
    誰 = lambda 號, 色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] == 色]
    前 = [v for v in 動們 if int(v['位']) < int(成[0]['位']) and 問[0]['跟'] in 誰(v['號'], '受') + 誰(v['號'], '主')]
    向們 = {向 for v in 前 if (向 := _加或減(v, 問[0]['跟'] in 誰(v['號'], '受') and any((r['寫的'] == '被動' for r in 角 if r['號'] == v['號']))))}
    後 = [v for v in 動們 if v not in 前 and int(v['位']) > int(問[0]['位'])]
    if len(向們) != 1 or not 後:
        return None
    末 = 後[-1]
    整, 主 = (成[0]['跟'], [x for v in 前 for x in 誰(v['號'], '為')] or 誰(末['號'], '主'))
    if 末['原形'] == 'be' and 整 in 主:
        樣 = 誰(末['號'], '樣')
        字 = {d['號']: d for d in 語.取欄(行們, '字')}
        看的 = 詞.get(樣[0]) or 字.get(樣[0]) if len(樣) == 1 else None
    else:
        佔 = f"{末['原形']} " if 末['原形'] != 'be' else ''
        if 佔 and (not any((x == 佔.strip() or x.startswith(佔) for x in _佔的字()))):
            return None
        看的 = 詞[主[0]] if len(主) == 1 and 主[0] in 詞 and (主[0] != 整) else None
    if {*詞} - {問[0]['跟'], 整, *(d for d in 詞 if 詞[d] is 看的), *(r['誰'] for r in 角 if r['角色'] in ('主', '處', '內', '為'))}:
        return None
    return (詞[問[0]['跟']], 向們.pop(), 看的, 成[0], 詞[整]) if 看的 else None

def 讀(句: str) -> list:
    if 'x' not in 句.split():
        return []
    from 基本 import 讀 as 剖
    行們 = 剖(句)
    if not (得 := 看(行們)):
        return []
    動的, 向, 看的, 成, 整 = 得
    筆 = 一句(句, '行成事實')
    修 = 語.取欄(行們, '修')

    def 名(d):
        起 = min([int(d['位']), *(int(m['位']) for m in 修 if m['號'] == d['號'] and int(m['位']) < int(d['位']))])
        return 筆.名(起, int(d['位']) + len(d['原字']))
    數 = {d.位: d for d in 筆.數}
    幾個 = next((d for d in 筆.數 if d.值 == 'x'), None)
    if 幾個 is None or int(成['位']) not in 數:
        return []
    筆.寫('補到', 名(動的), 向, 名(看的), 數[int(成['位'])], 名(整), 幾個, 角色='有', 依=tuple((d for d in 筆.數 if d.值 is None)))
    for 種 in ('動', '字', '詞', '代', '串', '旁'):
        for d in 語.取欄(行們, 種):
            筆.用到('補到幾成', int(d['位']), int(d['位']) + len(d['原字']))
    for w in 切詞(筆):
        if w.低 in _要做到 or any((w.低 in x.split() for x in _佔的字())):
            筆.用到('補到幾成', w.起, w.止)
    return 筆.行們
