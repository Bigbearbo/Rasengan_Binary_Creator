# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查

def 可能是(句: str) -> bool:
    return any((f' {w} ' in 句 for w in ('fill', 'fills', 'filled')))

def 讀(寫) -> bool:
    料 = 寫.料
    動們 = list(料.動.items())
    if len(動們) != 1 or 動們[0][1]['原形'] != 'fill' or 動們[0][1]['情形'] not in ('發生', '沒說'):
        return False
    號, v = 動們[0]
    主, 受 = (料.誰(號, '主'), 料.誰(號, '受'))
    if len(主) != 1 or 主[0] not in {**料.詞, **料.代} or len(受) != 1 or (受[0] not in 料.詞):
        return False
    袋 = 料.詞[受[0]]
    if 袋['單複'] != '多' or (袋['型別'] != '容器' and (not __import__('概念.每一個裡面', fromlist=['_能裝'])._能裝(袋['原形']))) or 料.跟的數(受[0]) or any((r['號'] == 號 and r['角色'] not in ('主', '受', '時') for r in 料.角)):
        return False
    裡 = [r['誰'] for r in 料.角 if r['號'] == 受[0] and r['角色'] == '帶']
    數們 = [n for n in 料.數 if not 查.數是(n, '一個')]
    每 = None
    if 數們:
        省 = [r['誰'] for r in 料.角 if r['號'] == 受[0] and r['角色'] == '內' and (r['依據'] == 'of')]
        省 = len(數們) == 1 and (not 裡) and (省 == [數們[0]['跟']]) and (數們[0]['怎麼跟'] == '省略')
        每 = 數們[0] if 省 else 料.跟的數(裡[0]) if len(裡) == 1 and 裡[0] in 料.詞 else None
        if len(數們) != 1 or 每 is None or (not 每['值'].isdigit()) or (not 省 and (每['怎麼跟'] != '幾個' or not any((r['號'] == 裡[0] and r['角色'] == '每' and (r['誰'] == 受[0]) for r in 料.角)))):
            return False
    elif 裡:
        return False
    物 = 寫.物(裡[0]) if 每 and 裡 else 寫.筆.空('東西')
    寫.筆.寫('裝載', 寫.人(主[0]), 物, 寫.筆.空('數'), 角色='全裝')
    寫.筆.寫('量', 寫.人(主[0]), 寫.物(受[0]), 寫.筆.空('數'), 角色='持有')
    if 每:
        寫.筆.寫('率', 寫.筆.空('數'), 寫.物(受[0]), 物, 寫.數(每), 角色='每一個', 依=tuple((寫.筆.名(int(d['位']), int(d['位']) + len(d['原字'])) for d in 料.字.values() if '每一個' in 查.字的用處(d['原字']))))
    寫.用過 |= {int(n['位']) for n in 料.數}
    寫.說過的動.add(號)
    寫.筆.用到('裝起來', 0, len(料.句))
    return True
