# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查

def 可能是(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    動 = 語.取欄(接基本行.基本行(句), '動')
    return len(動) == 1 and 動[0]['原形'] in {'finish', 'complete', 'answer', 'solve', *查.用處的字('做完'), *_變成別的().values()}

def _變成別的() -> dict:
    import 字義
    return 字義.變成別的表()

def _自己變了(寫) -> bool:
    料 = 寫.料
    號, v = next(iter(料.動.items()))
    主, n = ([x for x in 料.誰(號, '主') if x in 料.詞], 料.數[0])
    if len(主) != 1 or v['情形'] not in ('發生', '沒說') or _變成別的().get(料.詞[主[0]]['原形']) != v['原形'] or (n['跟'] != 主[0]) or (n['怎麼跟'] != '幾個') or any((r['號'] == 號 and r['角色'] != '主' for r in 料.角)) or 料.修:
        return False
    寫.筆.寫('份', 寫.筆.空('人'), 寫.物(主[0]), 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字'])), 寫.數(n), 角色='佔一份')
    寫.筆.用到('自己變了', 0, len(料.句))
    寫.用過.add(int(n['位']))
    寫.說過的動.add(號)
    return True

def 讀(寫) -> bool:
    from .還有多少工作 import 是工作
    料 = 寫.料
    if len(料.動) != 1 or len(料.數) != 1:
        return False
    if _自己變了(寫):
        return True
    號, v = next(iter(料.動.items()))
    受, n = ([x for x in 料.誰(號, '受') if x in 料.詞], 料.數[0])
    from 讀者寫行 import 字表
    if v['原形'] not in {*字表()['做完就少一件']['動'], *查.用處的字('做完')} or v['情形'] != '發生' or len(受) != 1 or (料.誰(號, '主') not in ([], ['空'])) or (n['跟'] != 受[0]) or (n['怎麼跟'] != '幾個') or (not 是工作(料.詞[受[0]]['原形'])) or any((r['號'] == 號 and r['角色'] not in ('主', '受') for r in 料.角)):
        return False
    動 = 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字']))
    寫.筆.寫('份', 寫.筆.空('人'), 寫.物(受[0]), 動, 寫.數(n), 角色='佔一份')
    寫.筆.用到('做完幾件', 0, len(料.句))
    寫.用過.add(int(n['位']))
    寫.說過的動.add(號)
    return True
