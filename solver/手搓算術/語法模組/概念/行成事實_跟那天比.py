# -*- coding: utf-8 -*-
from __future__ import annotations
import 移轉部件
import 載入
from 讀者寫行 import 名字, 數字
from .比較 import 原級, 字表, 哪一次
from .行成事實_共用 import 哪天的字

def _哪天(料, 號: str) -> bool:
    d = 料.詞.get(號)
    修 = [m['修'].lower() for m in 料.修 if m['號'] == 號 and m['位']]
    return bool(d) and (d['原字'].lower() in 哪天的字() or any((哪一次(f"{m} {d['原字']}") for m in 修)))

def 讀(寫) -> bool:
    料 = 寫.料
    數們 = [n for n in 料.數 if n['值'].lower() not in ('1', 'one') or n['原字'].lower() not in ('a', 'an', 'one')]
    if len(料.動) != 1 or len(數們) != 1:
        return False
    (動, v), 數 = (next(iter(料.動.items())), 數們[0])
    倍, 值 = (數['乘'] == '*', 數['值'])
    主, 受, 時, 比 = (料.誰(動, 色) for 色 in ('主', '受', '時', '比'))
    時 = [x for x in 時 if _哪天(料, x)]
    if v['情形'] not in ('發生', '沒說') or not 值[:1].isdigit() or len(時) != 1 or (比 and (len(比) != 1 or not _哪天(料, 比[0]))) or any((料.誰(動, 色) for 色 in ('每', '到', '從', '給', '價'))):
        return False
    多, 少 = ({*字表()['屬性多'], *字表()['多']}, {*字表()['屬性少'], *字表()['少']})
    修動 = [m for m in 料.修 if m['號'] == 動 and m['位']]
    依 = [名字(int(v['位']), v['原字'])]

    def 入帳(負=False):
        寫.用過.add(int(數['位']))
        return 數字(int(數['位']), 數['原字'], ('-' if 負 else '') + 值)
    在哪 = 受[0] if len(主) == 1 and 主[0] in 料.詞 and (len(受) == 1) and (受[0] in 料.詞) and (not 料.跟的數(受[0])) else ''
    那些 = 受[0] if 主 == ['空'] and len(受) == 1 else 主[0] if len(主) == 1 and (not 受 or 在哪) else ''
    if 那些 in 料.詞 and 數['跟'] == 那些 and 比:
        修 = [m['修'].lower() for m in 料.修 if m['號'] == 那些]
        寫.用字((*{*修} & {*多, *少}, 'than'), '比多少')
        if 在哪 and (not 倍) and {*修} & {*多, *少}:
            起, 迄 = (int(v['位']), 料.起迄(在哪)[1])
            寫.筆.用到('在哪', *料.起迄(在哪))
            寫.用字(('the', 'a', 'an'), '在哪')
            if 移轉部件.句料(料.行).得失(v) or v['原形'] in ('enter', 'board'):
                誰 = 寫.物(在哪)
                寫.筆.寫('比較', 誰, 誰, 寫.物(那些), '差', 入帳(bool({*修} & 少)), 角色='差', 性質={'事': 依[0]}, 依=(寫.物(比[0]),))
            else:
                寫.筆.寫('比做量', '外', __import__('事實_做量').哪件事(料.句[起:迄]), '外', 寫.物(那些).字.replace(' ', '·'), '差', 入帳(bool({*修} & 少)), 角色='做', 依=(名字(起, 料.句[起:迄]), 寫.物(那些), 寫.物(比[0])))
            寫.筆.用到('時候', int(料.詞[時[0]]['位']), int(料.詞[時[0]]['位']) + len(料.詞[時[0]]['原字']))
            寫.筆.用到('跟那天比', 0, len(料.句))
            return True
        if not 倍 and (not {*修} & {*多, *少}) or not (移轉部件.句料(料.行).得失(v) or v['原形'] in {'join', *載入.表('移轉字.json')['到達']}):
            return False
        誰 = 寫.人('空')
        寫.筆.寫('比較', 誰, 誰, 寫.物(那些), '倍' if 倍 else '差', 入帳(bool({*修} & 少)), 角色='倍' if 倍 else '差', 性質={'事': 依[0]}, 依=(寫.物(比[0]),))
    elif len(主) == 1 and 主[0] != '空' and (not 比) and (len(修動) == 1) and (倍 and 數['怎麼跟'] == '省略' and (not 受) or (not 倍 and 數['跟'] in 料.誰(動, '量'))):
        這, 原 = (修動[0]['修'].lower(), 原級(修動[0]['修']))
        if not {這, 原} & {*多, *少} or (倍 and 原 != 這):
            return False
        誰 = 寫.人(主[0])
        物 = None if 倍 else 寫.物(數['跟'])
        寫.筆.寫('比做量', 誰, v['原字'], 誰, '同' if 倍 else 物.字.replace(' ', '·'), '倍' if 倍 else '差', 入帳(bool({這, 原} & 少)), 角色='做', 依=(*依, *(() if 倍 else (物,))))
        寫.筆.用到('比多少', int(修動[0]['位']), int(修動[0]['位']) + len(修動[0]['修']))
    else:
        return False
    寫.筆.用到('時候', int(料.詞[時[0]]['位']), int(料.詞[時[0]]['位']) + len(料.詞[時[0]]['原字']))
    寫.筆.用到('跟那天比', 0, len(料.句))
    return True
