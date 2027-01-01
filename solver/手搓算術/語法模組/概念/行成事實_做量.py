# -*- coding: utf-8 -*-
import 移轉部件
import 螺旋語 as 語
from 基本.查 import 數是, 用處的字
from 讀者寫行 import 名字, 數字

def 尾巴(寫, 動號: str) -> None:
    from .時刻和編號 import 字們
    v = 寫.料.動[動號]
    for m in 語.取欄(寫.料.行, '修'):
        if m['號'] == 動號 and m['修'].lower() in 字們('只說做完的小字') and (int(m['位']) > int(v['位'])):
            寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    for x in 寫.料.誰(動號, '從'):
        幾個 = 寫.料.跟的數(x) if x in 寫.料.詞 else None
        if x in 寫.料.詞 and 寫.料.詞[x]['單複'] == '單' and (寫.料.詞[x]['型別'] != '時間') and (幾個 is None or 幾個['原字'].lower() in ('a', 'an')) and any((d['怎麼'] == '新的' for d in 語.取欄(寫.料.行, '提到') if d['號'] == x)):
            寫.筆.用到('從哪做的', *寫.料.起迄(x))
            寫.用字(('from',), '從哪做的')

def 裝滿哪個(料, 算數的) -> tuple:
    們 = [v for v in 料.動.values() if v['原形'] in 用處的字('把容器裝滿') and v['情形'] in 算數的]
    if len(料.動) != 1 or len(們) != 1 or {r['角色'] for r in 料.角 if r['號'] == 們[0]['號']} - {'主', '受', '帶'}:
        return ()
    主, 受, 帶 = (料.誰(們[0]['號'], 色) for 色 in ('主', '受', '帶'))
    if len(主) != 1 or 主[0] == '空' or len(受) != 1 or (料.詞.get(受[0], {}).get('型別') != '容器') or (len(帶) > 1) or any((x not in 料.詞 or 料.跟的數(x) for x in 帶)):
        return ()
    return (們[0], 主[0], 受[0], 帶)

def 裝滿(寫, 誰或什麼, 算數的) -> set:
    料 = 寫.料
    if not (滿 := 裝滿哪個(料, 算數的)):
        return set()
    v, 主, 箱, 帶 = 滿
    for x in 帶:
        寫.筆.用到('裝什麼', *料.起迄(x))
        寫.用字(('with',), '裝什麼')
    數 = 料.跟的數(箱)
    if 數 is not None and 數是(數, '一個'):
        物 = 寫.物(箱)
        寫.筆.寫('做量', 誰或什麼(寫, 主), v['原字'], 物.字.replace(' ', '·'), 寫.就一個(箱, 數), 角色='做', 依=(名字(int(v['位']), v['原字']), 物))
        寫.用過.add(int(數['位']))
    return {*帶}

def 沒說什麼(寫, 號, 數, 算數的, 誰或什麼, 再來) -> bool:
    料 = 寫.料
    事 = [r['號'] for r in 料.角 if r['誰'] == 號 and r['角色'] == '受' and (r['號'] in 料.動)]
    if len(事) != 1 or 料.類.get(事[0]) not in ('做', '移動', '不明', None) or (not 數['值'][:1].isdigit() and 數['值'] != 'x') or (料.動[事[0]]['情形'] not in 算數的) or any((r['號'] == 事[0] and r['角色'] in ('比', '變成', '到', '從') for r in 料.角)):
        return False
    主, v = (料.誰(事[0], '主'), 料.動[事[0]])
    if len(主) != 1 or 主[0] not in {**料.詞, **料.代}:
        return False
    寫.筆.寫('做量', 誰或什麼(寫, 主[0]), v['原字'], 寫.筆.空('東西'), 寫.數(數), 角色='做·再來' if 再來(寫, {'動': 事[0]}) else '做', 依=(名字(int(v['位']), v['原字']),))
    寫.用字(用處的字('又一份') - {'another'}, '又一份')
    寫.用字(('another',), '再一次')
    for m in 移轉部件.弄走(料.行, 事[0]) or []:
        寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    return True

def 問比誰多(寫, 號, 數, 算數的, 誰或什麼, 多少字) -> bool:
    料 = 寫.料
    做 = [v for v in 料.動 if 號 in 料.誰(v, '受')]
    if 數['值'] != 'x' or len(做) != 1 or 料.類.get(做[0]) not in ('做', '移動') or (料.動[做[0]]['情形'] not in 算數的) or (len(料.數) != 1) or (len((主 := 料.誰(做[0], '主'))) != 1) or any((r['角色'] not in ('主', '受', '屬') for r in 料.角)):
        return False
    字 = [(int(m['位']), m['修']) for m in 料.修 if m['號'] == 號 and m['位'] and (m['修'].lower() in (*多少字[0], *多少字[1]))]
    if len(字) != 1:
        return False
    v, (位, 比) = (料.動[做[0]], 字[0])
    物 = 寫.一包(號) if 號 in 料.詞 else None
    寫.筆.寫('比做量', 誰或什麼(寫, 主[0]), v['原字'], 寫.筆.空('人'), 物.字.replace(' ', '·') if 物 else '同', '差', 數字(int(數['位']), 數['原字'], ('-' if 比.lower() in 多少字[1] else '') + 'x'), 角色='做', 依=(名字(int(v['位']), v['原字']), *([物] if 物 else [])))
    寫.筆.用到('比多少', 位, 位 + len(比))
    寫.用過.add(int(數['位']))
    寫.說過的動.add(做[0])
    return True
