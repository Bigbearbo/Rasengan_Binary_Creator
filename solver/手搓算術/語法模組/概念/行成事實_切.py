# -*- coding: utf-8 -*-
from .每一個裡面 import 字表

def 切成幾段(寫, d) -> bool:
    料, 底, 物 = (寫.料, d['底號'].split('@')[0], d['物號'].split('@')[0])
    卡, 幾 = (料.詞.get(物, {}), 料.跟的數(底))
    if d['怎麼'] != '分成' or 幾 is None or 卡.get('單複') != '單' or (卡.get('型別') in ('一群人', '容器', '錢', '人', '時間', '不明')) or (料.詞[底]['型別'] in ('容器', '人', '一群人')):
        return False
    if (一 := 料.跟的數(物)) is not None and 一['值'] != '1':
        return False
    做 = [v for v in 料.動 if 物 in 料.誰(v, '受')]
    修 = [m for m in 料.修 if m['號'] == 底 and m['位']]
    if len(做) != 1 or not {m['修'].lower() for m in 修} & 字表['一樣的'] or 料.誰(底, '內') or 料.誰(底, '帶'):
        return False
    寫.筆.寫('切', 寫.物(物), 寫.筆.名(min([料.起迄(底)[0], *(int(m['位']) for m in 修)]), 料.起迄(底)[1]), '等分', 寫.數(幾), 角色='切成幾份')
    if 一 is not None:
        寫.用過.add(int(一['位']))
        寫.筆.用到('一個', int(一['位']), int(一['位']) + len(一['原字']))
    for x in 料.誰(做[0], '主'):
        if x in 料.詞:
            寫.筆.用到('誰切的', *料.起迄(x))
    v = 料.動[做[0]]
    寫.說過的動.add(做[0])
    寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字(('into',), '切成')
    return True
