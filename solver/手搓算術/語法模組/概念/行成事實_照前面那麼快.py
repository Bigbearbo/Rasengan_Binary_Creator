# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查
from 事實_做量 import _單位

def _名(寫, d):
    return 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))

def _數的(料, 種: str) -> list:
    return [(n, 料.詞[n['跟']]) for n in 料.數 if n['跟'] in 料.詞 and n['怎麼跟'] == '幾個' and (not 查.數是(n, '一個')) and (_單位(料.詞[n['跟']]['原字'])[0] == 種)]

def _像數的字(寫, 數, 尾: int) -> tuple:
    return tuple((x for x in 寫.筆.數 if x.位 != int(數['位']) and x.位 < 尾 and (x.值 is None or x.位 > int(寫.料.詞[數['跟']]['位']))))

def _用到修飾(寫, 號們) -> None:
    for m in 寫.料.修:
        if m['號'] in 號們 and m['位']:
            寫.筆.用到('修飾', int(m['位']), int(m['位']) + len(m['修']))

def _哪幾段(料, 快: str, 多久: str) -> str | None:
    import 數詞
    後 = [d for d in 料.詞.values() if int(d['位']) > int(料.詞[快]['位']) and d['號'] != 多久]
    if not 後:
        return ''
    if len(後) != 1 or _單位(後[0]['原字'])[0] in ('時', '長'):
        return None
    修 = {m['修'].lower() for m in 料.修 if m['號'] == 後[0]['號']}
    幾 = [int(n['值']) for n in 料.數 if n['跟'] == 後[0]['號'] and (not 查.數是(n, '一個')) and str(n['值']).isdigit()]
    序 = [k for x in 修 if (k := 數詞.第幾.get(x))]
    if len(幾) > 1 or len(序) > 1 or (幾 and 序 and (序 != [1])):
        return None
    if 序:
        return f'第{序[0]}到{(幾[0] if 幾 else 序[0])}段'
    if 修 & 查.用處的字('最後那幾段'):
        return f'最後{(幾[0] if 幾 else 1)}段'
    return None if 幾 or 修 - 查.用處的字('全部') else ''

def 又是一次(寫, 號) -> None:
    for x in 寫.料.誰(號, '時'):
        if x in 寫.料.字 and '又做一次' in 查.字的用處((字 := 寫.料.字[x])['原字'].lower()):
            寫.筆.用到('再一次', int(字['位']), int(字['位']) + len(字['原字']))

def _照平均(寫, 誰或什麼) -> bool:
    料 = 寫.料
    快 = [x for x, d in 料.詞.items() if d['原形'] in 查.用處的字('快慢的名字')]
    時 = _數的(料, '時')
    if len(快) != 1 or len(料.動) != 1 or len(時) != 1 or (時[0][0]['值'] == 'x') or _數的(料, '長') or 料.跟的數(快[0]):
        return False
    (號, 動), (數, 單) = (next(iter(料.動.items())), 時[0])
    主 = 料.誰(號, '主')
    修 = {m['修'].lower() for m in 料.修 if m['號'] == 快[0]}
    屬 = 料.誰(快[0], '屬')
    照 = 快[0] in 料.誰(號, '處') or (快[0] in 料.誰(號, '受') and 動['原形'] in 查.用處的字('照舊的動作'))
    if len(主) != 1 or 動['情形'] != '發生' or (not 照) or (not 修 & 查.用處的字('跟前面一樣快')) or any((x not in 料.代 for x in 屬)) or (單['號'] not in (*料.誰(號, '久'), *料.誰(號, '受'))):
        return False
    段 = _哪幾段(料, 快[0], 單['號'])
    if 段 is None:
        return False
    寫.筆.寫('做量', 誰或什麼(寫, 主[0]), 動['原字'], 單['原字'], 寫.數(數), 角色='·'.join(filter(None, ('走', '照平均', 段))), 依=(_名(寫, 動), _名(寫, 單), _名(寫, 料.詞[快[0]]), *_像數的字(寫, 數, len(料.句))))
    寫.筆.用到('照前面那麼快', int(料.詞[快[0]]['位']), len(料.句))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    又是一次(寫, 號)
    for x in 料.誰(號, '時'):
        if x in 料.詞:
            寫.筆.用到('什麼時候', *料.起迄(x))
            寫.用字(('in', 'on'), '什麼時候')
    _用到修飾(寫, {快[0], 單['號'], 號})
    for x in 屬:
        寫.筆.用到('自己的', int(料.代[x]['位']), int(料.代[x]['位']) + len(料.代[x]['原字']))
    寫.用字(('a', 'at', 'for', 'another', 'the'), '照前面那麼快')
    return True

def _又一段(寫, 誰或什麼) -> bool:
    料 = 寫.料
    長 = _數的(料, '長')
    if len(長) != 2 or len(料.動) != 1 or len([n for n in 料.數 if not 查.數是(n, '一個')]) != 2 or (長[0][1]['原形'] != 長[1][1]['原形']) or any((n['值'] == 'x' for n, _ in 長)):
        return False
    號, 動 = next(iter(料.動.items()))
    主 = 料.誰(號, '主')
    修 = {m['修'].lower() for m in 料.修 if m['號'] == 長[1][1]['號']}
    後來 = {r['依據'] for r in 料.角 if r['號'] == 號 and r['角色'] == '量' and (r['誰'] == 長[1][1]['號'])} & {*料.誰(號, '時')}
    if len(主) != 1 or 動['情形'] != '發生' or 長[0][1]['號'] not in 料.誰(號, '受') or (not 修 <= 查.用處的字('又一份')) or (not (修 or 後來)) or {r['角色'] for r in 料.角 if r['號'] == 號} - {'主', '受', '量', '時', '久'}:
        return False
    他 = 誰或什麼(寫, 主[0])
    for i, (n, 單) in enumerate(長):
        寫.筆.寫('做量', 他, 動['原字'], 單['原字'], 寫.數(n), 角色='走·接著' if i else '走', 依=(_名(寫, 動), _名(寫, 單), *(_像數的字(寫, n, len(料.句)) if i else ())))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    _用到修飾(寫, {長[1][1]['號'], 號})
    for x in 後來:
        寫.筆.用到('又一段', int(料.字[x]['位']), int(料.字[x]['位']) + len(料.字[x]['原字']))
    for x in 料.誰(號, '時'):
        if x in 料.詞:
            寫.筆.用到('什麼時候', *料.起迄(x))
    寫.用字(('another', 'and', 'then'), '又一段')
    return True

def 讀(寫, 誰或什麼) -> bool:
    return _照平均(寫, 誰或什麼) or _又一段(寫, 誰或什麼)

def 拆(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    from 補省略 import 段
    if not 句.isascii() or not 句.endswith('.') or 句.count(' and ') != 1 or (',' in 句):
        return []
    行, 接 = (基本.讀(句), 句.index(' and '))
    卡 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    照 = [m for m in 語.取欄(行, '修') if m['號'] in 卡 and 卡[m['號']]['原形'] in 查.用處的字('快慢的名字') and (m['修'].lower() in 查.用處的字('跟前面一樣快')) and (int(m['位']) > 接)]
    動 = sorted((d for d in 語.取欄(行, '動') if d['位'] and d['情形'] == '發生'), key=lambda d: int(d['位']))
    if len(照) != 1 or len(動) != 2 or (not int(動[0]['位']) < 接 < int(動[1]['位'])) or (句[接 + 5:int(動[1]['位'])] not in ('', 'then ')):
        return []
    頭, 冠 = (int(動[0]['位']), next((len(w) for w in ('A ', 'An ') if 句.startswith(w)), 0))
    return [(段([(句[:接], 0), ('.', None)]), []), (段([('The ' if 冠 else '', None), (句[冠:頭], 冠), (句[int(動[1]['位']):], int(動[1]['位']))]), [])]
