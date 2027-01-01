# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 基本 import 查

def _名(寫, d):
    return 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))

def _每多久(料):
    有 = [(料.詞[n['跟']], n) for n in 料.數 if n['跟'] in 料.詞 and 查.數是(n, '每一個') and (料.詞[n['跟']]['原形'] in {*查.用處的字('一段時間'), 'night'})]
    return 有[0] if len(有) == 1 and 有[0][0]['單複'] != '多' else None

def _拿掉每多久(句: str, 每, 單, 容句中: bool=False) -> str:
    起, 尾 = (int(每['位']), int(單['位']) + len(單['原字']))
    if not 句[:起].strip():
        剩 = 句[尾:].lstrip(' ,')
        return 剩[:1].upper() + 剩[1:]
    if not 句[尾:].strip(' .'):
        return 句[:起].rstrip(' ,') + '.'
    return (句[:起].rstrip(' ,') + ' ' + 句[尾:].lstrip(' ,')).strip() if 容句中 else ''

def 讀(寫, 誰或什麼, 讀一次) -> bool:
    料 = 寫.料
    if not (有 := _每多久(料)):
        return False
    單, 每 = 有
    數們 = [n for n in 料.數 if n is not 每 and (not 查.數是(n, '一個'))]
    if len(數們) != 1 or not any((c.isdigit() for c in str(數們[0]['值']))) or 數們[0]['跟'] not in 料.詞 or (料.詞[數們[0]['跟']]['型別'] == '時間') or any((d['型別'] == '時間' and d is not 單 for d in 料.詞.values())) or (len(料.動) != 1):
        return False
    (號, 動), 數, 物 = (next(iter(料.動.items())), 數們[0], 料.詞[數們[0]['跟']])
    主 = [x for x in 料.誰(號, '主') if x in {**料.詞, **料.代} and x != 物['號']]
    if not (短 := _拿掉每多久(料.句, 每, 單, len(主) == 1)):
        return False
    一次 = 讀一次(短)
    事 = [x[1:-1].split() for x in 一次 if x.startswith('(') and (not x.startswith('(源'))]
    if len(事) == 1 and 事[0][0] == '量' and (動['原形'] in 查.用處的字('生出來')):
        事 = [['移轉', *事[0][1:3], '外', 事[0][3]]]
    if len(事) == 1 and 事[0][0] == '升降' and (len(事[0]) >= 8) and (事[0][5] in ('升', '降')) and (事[0][6] == '差') and (物['型別'] != '度量'):
        事 = [['移轉', *事[0][1:3], *(('外', 事[0][3]) if 事[0][5] == '升' else (事[0][3], '外'))]]
    if 動['情形'] != '發生' or 語.取欄(一次, '不懂') or len(事) != 1 or (事[0][0] != '移轉') or ('外' not in 事[0][3:5]):
        return False
    來, 去 = 事[0][3:5]
    if 來 == 去:
        return False
    誰 = 誰或什麼(寫, 主[0]) if len(主) == 1 else '無'
    寫了 = [d for d in 料.詞.values() if d is not 物 and f'''"{d['原字']}"''' == (來 if 去 == '外' else 去)]
    那裡 = 誰 if len(主) == 1 else _名(寫, 寫了[0]) if 寫了 else 寫.筆.空('人')
    做, 東, 時 = (_名(寫, 動), _名(寫, 物), _名(寫, 單))
    每字 = tuple((x for x in 寫.筆.數 if x.位 == int(每['位'])))
    寫.筆.寫('做率', 誰, 動['原字'], 物['原字'], 料.照原句(單), 寫.數(數), 角色='做', 依=(做, 東, 時, *每字))
    寫.筆.寫('做流', 誰, 動['原字'], 東, *((那裡, '外') if 去 == '外' else ('外', 那裡)), 角色='流出' if 去 == '外' else '流進', 依=(做,))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    for m in 料.修:
        if m['號'] in (號, 物['號']) and m['位']:
            寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    寫.用字(('are', 'is', 'were', 'was', 'by'), '動作')
    尾位 = int(單['位']) + len(單['原字'])
    if 料.句[尾位:].strip(' .'):
        寫.筆.用到('說明', 尾位, len(料.句.rstrip(' .')))
    寫.每過 = True
    return True
