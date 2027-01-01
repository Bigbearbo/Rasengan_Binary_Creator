# -*- coding: utf-8 -*-
from __future__ import annotations
import 載入

def _表() -> dict:
    return 載入.表('概念/行成事實_放著.json')

def 服務(料, 號: str, 物: str) -> dict:
    from 常識 import 地方的服務
    if 號 not in 料.詞 or 物 not in 料.詞:
        return {}
    叫 = ' '.join([*(m['修'].lower() for m in 料.修 if m['號'] == 號), 料.詞[號]['原形'].lower()])
    return 地方的服務.服務(叫, 料.詞[物]['原形'].lower())

def _是拿(原: str) -> bool:
    import 文法部件
    return 原 in 文法部件.細類的字('保管·拿回來')

def _一件(寫, 動: str, v: dict):
    from 基本.查 import 用處的字
    料, 表, 原 = (寫.料, _表(), v['原形'].lower())
    物們 = [x for x in 料.誰(動, '受') if x in 料.詞]
    價 = [x for x in 料.誰(動, '價') if x in 料.詞]
    用戶頭 = any((料.詞[x]['原形'].lower() in 表['從戶頭付'] for x in [*料.誰(動, '帶'), *(物們 if 價 else [])] if x in 料.詞))
    物們 = 價 if 用戶頭 and 價 else 物們
    數們 = [n for n in 料.數 if n['跟'] in 物們 and n['怎麼跟'] == '幾個' and (n['原字'].lower() not in 用處的字('一個'))]
    主 = 料.誰(動, '主')
    if len(物們) != 1 or len(數們) != 1 or len(主) != 1 or (v['情形'] not in ('發生', '沒說')) or (not (沒寫誰 := (主[0] == '空')) and (not (主[0] in 料.代 or 料.詞.get(主[0], {}).get('型別') == '人'))):
        return None
    物, 數 = (物們[0], 數們[0])
    處, 到, 從 = (料.誰(動, 色) for 色 in ('處', '到', '從'))
    放 = [x for x in [*到, *處] if 服務(料, x, 物) or (料.詞.get(x, {}).get('型別') == '容器' and 料.詞[物]['型別'] == '錢')]
    拿 = [x for x in 從 if 服務(料, x, 物)]
    if len(處) + len(到) > 1 or len(從) > 1:
        return None
    if 沒寫誰:
        return None if 處 or 到 or 從 or (料.詞[物]['型別'] != '錢') else ('空', '外', 物, 數, '存') if 原 in 表['一定是存進去'] else ('外', '空', 物, 數, '提') if 原 in 表['一定是拿回來'] else None
    往外 = any((m['號'] == 動 and m['修'].lower() == 'out' for m in 料.修))
    if 用戶頭 and (not 從):
        return (主[0], '外', 物, 數, '用戶頭')
    if 放 and 拿 and (原 in {*表['放'], *表['搬']} or _是拿(原)):
        return (拿[0], 放[0], 物, 數, '搬')
    if 放 and (not 從) and (原 in 表['搬']):
        return (主[0], 放[0], 物, 數, '搬')
    if 放 and (not 從) and (原 in {*表['放'], *表['放著']}):
        return (主[0], 放[0], 物, 數, '放著' if 原 in 表['放著'] else '存')
    if 拿 and _是拿(原):
        return (拿[0], 主[0], 物, 數, '提')
    if not (處 or 到 or 從) and 原 in 表['一定是存進去']:
        return (主[0], '外', 物, 數, '存')
    if not (處 or 到 or 從) and (原 in 表['一定是拿回來'] or (往外 and _是拿(原))) and (料.詞[物]['型別'] not in ('人', '動物')):
        return ('外', 主[0], 物, 數, '提')
    return None

def 讀(寫, _誰或什麼=None) -> bool:
    料 = 寫.料
    if len(料.動) != 1 or 料.誰(next(iter(料.動)), '每') or any((r['角色'] == '每' for r in 料.角)):
        return False
    動, v = next(iter(料.動.items()))
    if (件 := _一件(寫, 動, v)) is None:
        return False
    來, 去, 物, 數, 角色 = 件
    if any((n['跟'] in (來, 去) and n['原字'].lower() == 'one' and (料.詞[n['跟']]['型別'] == '容器') for n in 料.數)):
        return False
    if 數['值'] != 'x' and (not 數['值'].replace('.', '', 1).replace('/', '', 1).isdigit()):
        return False
    寫.筆.寫('移轉', 寫.人(來), 寫.人(去), 寫.物(物), 寫.數(數), 角色=f"{v['原形']}·{角色}")
    寫.筆.用到('放著', 0, len(料.句))
    return True
