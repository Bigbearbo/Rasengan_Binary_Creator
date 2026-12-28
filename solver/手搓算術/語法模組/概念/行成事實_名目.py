# -*- coding: utf-8 -*-
from __future__ import annotations
from 數詞 import 倍數詞
from .比較 import 字表 as 比的字
from .比較 import 是名目
from .價錢 import 字表 as 價錢字表

def _主詞(料, 號) -> tuple:
    主 = 料.誰(號, '主')
    if len(主) != 1 or 主[0] not in 料.詞 or {r['角色'] for r in 料.角 if r['號'] == 號} - {'主', '樣', '共'} or {r['角色'] for r in 料.角 if r['號'] == 主[0]} - {'屬'} or any((m['號'] == 號 for m in 料.修)):
        return ()
    字, 原 = (料.詞[主[0]]['原字'].lower(), 料.詞[主[0]]['原形'].lower())
    合 = {m['修'].lower() for m in 料.修 if m['號'] == 主[0]} & {*比的字()['合起來'], *比的字()['量名']}
    if 原 == 'total' and (not 合):
        return (主[0], True)
    return (主[0], bool(合)) if 合 <= {'total', 'combined'} and 是名目(字) else ()

def _交代(寫, 動, 主們) -> bool:
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    for k in (k for 主 in 主們 for k in 寫.料.誰(主, '屬')):
        d = {**寫.料.代, **寫.料.詞}[k]
        寫.筆.用到('誰的', int(d['位']), int(d['位']) + len(d['原字']))
    return True

def _幾倍(寫, 號, 動, 主, 數) -> bool:
    料, 樣 = (寫.料, 寫.料.誰(號, '樣'))
    if len(樣) != 1 or 數['跟'] != 樣[0] or 樣[0] not in 料.詞 or (數['怎麼跟'] != '倍' and 數['原字'].lower() not in 倍數詞) or (not 是名目(料.詞[樣[0]]['原字'])) or (寫.一包(主).字.lower() == 寫.一包(樣[0]).字.lower()):
        return False
    寫.筆.寫('價比', 寫.一包(主), 寫.一包(樣[0]), '倍', 寫.數(數), 角色='價錢比')
    寫.用字(('times',), '幾倍')
    return _交代(寫, 動, (主, 樣[0]))

def 讀(寫) -> bool:
    料 = 寫.料
    數們 = [n for n in 料.數 if n['原字'].lower() not in ('a', 'an')]
    if len(料.動) != 1 or len(數們) != 1 or len(料.詞) > 3:
        return False
    (號, 動), 數 = (next(iter(料.動.items())), 數們[0])
    錢 = 料.詞.get(數['跟'])
    if 動['原形'] != 'be' or 動['情形'] != '發生' or 動['時態'] == '更早' or (not (主 := _主詞(料, 號))):
        return False
    主, 合 = 主
    說時候 = any((m['號'] == 主 and m['修'].lower() in {*價錢字表()['現在'], *價錢字表()['原來'], *價錢字表()['最早'], 'current'} for m in 料.修))
    if 說時候 and 數['值'] != 'x':
        return False
    期付 = 料.詞[主]['原形'].lower() in 價錢字表()['按期付的'] and (not 合)
    if 期付 and (not 錢 or 錢['型別'] == '錢') and (說時候 or {*料.誰(主, '屬')} & {*料.詞} or (數['值'] != 'x' and (not 料.誰(主, '屬')))):
        return False
    if not (錢 and 錢['型別'] == '錢' or (錢 is None and 數['值'] == 'x')):
        return not 合 and _幾倍(寫, 號, 動, 主, 數)
    if 合 and (not 錢):
        return False
    if 合:
        寫.筆.寫('率', 寫.數(數), 寫.一包(主), 寫.物(數['跟']), 寫.筆.空('數'), 角色='名目合計')
        寫.用字(('total', 'combined'), '合起來')
    else:
        寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(主), 寫.物(數['跟']) if 錢 else 寫.筆.空('東西'), 寫.數(數), 角色='每一個')
    return _交代(寫, 動, (主,))
