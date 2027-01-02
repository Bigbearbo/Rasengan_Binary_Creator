# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
import 載入
import 詞形
from 基本.查 import 用處的字

@lru_cache(1)
def _待著() -> frozenset:
    return frozenset((詞形.動詞原形(x.split()[1] if x.startswith('were ') else x) or x for x in 載入.表('概念/一進一出.json')['本來在'] if x not in ('are', 'were', 'were on display', 'were lined up')))

def _幾個(料, 物: str):
    們 = [n for n in 料.數 if n['跟'] == 物 and n['怎麼跟'] in ('幾個', '省略', '其中')]
    return 們[0] if len(們) == 1 else None

def _又來了(料, 動: str, 原: str, 東西: str, 處: list, 受: list) -> bool:
    又 = any((m['號'] == 東西 and m['修'].lower() in 用處的字('又一份') for m in 料.修))
    進 = any((m['號'] == 動 and m['修'].lower() == 'in' for m in 料.修))
    走 = 料.類.get(動) == '移動'
    return 又 and (走 and 進 and (not 處) or (len(處) == 1 and 原 in {'get', *載入.表('移轉字.json')['到達']})) and (not 受) or (原 == 'join' and len(受) == 1 and (受[0] in 料.詞) and (not 處))

def 讀(寫) -> bool:
    料 = 寫.料
    if len(料.動) != 1 or any((r['角色'] in ('每', '時', '價') for r in 料.角)):
        return False
    動, v = next(iter(料.動.items()))
    主, 受, 原 = (料.誰(動, '主'), 料.誰(動, '受'), v['原形'].lower())
    被動 = 主 == ['空'] and len(受) == 1
    東西 = 受[0] if 被動 else 主[0] if len(主) == 1 else ''
    if v['情形'] not in ('發生', '沒說') or not 東西 or (not (數 := _幾個(料, 東西))):
        return False
    if '/' in 數['值'] and 數['怎麼跟'] == '其中':
        return False
    處 = [x for x in 料.誰(動, '處') if x in 料.詞]
    if 原 == 'be' and len((樣 := 料.誰(動, '樣'))) == 1 and (樣[0] in 料.字):
        原 = 詞形.動詞原形(料.字[樣[0]]['原字'].lower()) or 原
    旁 = {c for c in ('到', '從', '給', '帶') if 料.誰(動, c)}
    沒說幾個 = 數['值'] != 'x' and (not any((c.isdigit() for c in 數['值']))) and (東西 in 料.詞)
    if 沒說幾個 and 原 in _待著() and (len(處) == 1) and (not 旁) and (被動 or not 受):
        筆 = ('量', 寫.物(處[0]), 寫.物(東西), 寫.筆.空('數', int(數['位']), 數['原字']))
        寫.用過.add(int(數['位']))
        寫.筆.寫(*筆, 角色='持有')
    elif not 沒說幾個 and 被動 and (not 處) and (not 旁) and (東西 in 料.詞):
        表 = 載入.表('概念/行成事實_放著.json')
        if 原 in 表['一定是拿回來'] and 原 not in ('retrieve', 'reclaim'):
            寫.筆.寫('移轉', 寫.人('空'), 寫.人('外'), 寫.物(東西), 寫.數(數), 角色=v['原形'])
        elif 原 in 表['一定是存進去']:
            寫.筆.寫('移轉', 寫.人('外'), 寫.人('空'), 寫.物(東西), 寫.數(數), 角色=v['原形'])
        else:
            return False
    elif not 沒說幾個 and (not 被動) and (not 旁) and _又來了(料, 動, 原, 東西, 處, 受):
        寫.筆.寫('移轉', 寫.人('外'), 寫.人(處[0] if 處 else 受[0] if 受 else '空'), 寫.物(東西) if 東西 in 料.詞 else 寫.筆.空('東西'), 寫.數(數), 角色=v['原形'])
        寫.用字(tuple(用處的字('又一份')), '又一份')
    elif not 沒說幾個 and (not 被動) and (旁 == {'從'}) and (not 受) and (東西 in 料.詞) and (len((從 := 料.誰(動, '從'))) == 1) and (從[0] in 料.詞) and (料.詞[從[0]]['型別'] == '車') and (料.類.get(動) == '移動'):
        寫.筆.寫('移轉', 寫.物(從[0]), 寫.人('外'), 寫.物(東西), 寫.數(數), 角色=v['原形'])
    else:
        return False
    寫.筆.用到('那裡有', 0, len(料.句))
    return True
