# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 基本.中文 import 斷, 詞庫
表 = 斷.表
_含 = lambda 串, 字: 字 in 串.split()

class 組:

    def __init__(我, 塊們):
        我.塊 = 塊們
        我.起, 我.迄 = (塊們[0].k, 塊們[-1].k)
        我.頭 = 我.數 = 我.量 = 我.每 = 我.指 = 我.中 = 我.裝 = 我.第 = 我.餘 = None
        我.修, 我.號 = ([], '')
        我.介 = 我.方位 = None

class 本子:

    def __init__(我, 句):
        我.句, 我.行, 我.用過, 我.幾 = (句, [], set(), {})
        我.塊 = 斷.切(句)
        我.組, 我.動 = ([], [])
        我.斷在 = []
        我.斷在 = 我._並斷在()

    def 寫(我, 種, *值):
        我.行.append(語.行(種, *值))

    def 新號(我, 型):
        我.幾[型] = 我.幾.get(型, 0) + 1
        return f'{型}{我.幾[型]}'

    def 用(我, *塊):
        我.用過.update((t.k for t in 塊 if t is not None))

    def 看(我, k):
        return 我.塊[k] if 0 <= k < len(我.塊) else None

    def 小句(我, k):
        位 = 我.塊[k].位
        return len(re.findall('[，；。？！;?!]|(?<!\\d),|,(?!\\d{3})', 我.句[:位])) + sum((p <= 位 for p in 我.斷在))

    def _並斷在(我) -> list:
        出, 有動, 上 = ([], False, -1)
        for t in 我.塊:
            句 = 我.小句(t.k)
            有動, 上 = (有動 and 句 == 上, 句)
            if _含(表['並且'], t.字) and (not 有動) and t.k and (我.小句(t.k - 1) == 句) and 我.塊[t.k - 1].是('量詞') and any((x.是('動') for x in 我.塊[t.k + 1:t.k + 3])):
                出.append(t.位)
            有動 = 有動 or (t.是('動') and (not t.是('介', '方向', '情形')) and (not (t.是('量詞') and t.k and 我.塊[t.k - 1].是('數', '每', '問', '指'))))
        return 出

class 動作:

    def __init__(我, 塊, 位, 類, 號):
        我.情 = ''
        我.塊, 我.位, 我.類, 我.號 = (塊, 位, 類, 號)
        我.k = 塊.k if 塊 is not None else None
        我.形容 = None
        我.有 = set()

def _類們(字):
    return [k for k, v in 表['動作'].items() if _含(v, 字)] or [表['單獨當動作的字'].get(字, '不明')]

def _自己帶著一件事(本, 動) -> bool:
    頭 = 動[0]
    if len(動) < 2 or any((_含(表['介詞']['受'], x.字) and 本.小句(x.k) == 本.小句(頭.k) for x in 本.塊[:頭.k])):
        return False
    k = 頭.k + 1
    while 本.看(k) is not None and 本.看(k).是('方向', '做完') and (not 本.看(k).是('剩')):
        k += 1
    接 = 本.看(k)
    return 接 is not None and (接.是('剩', '人名', '代', '時間詞') or 詞庫.查(接.字)['型別'][:1] == ['人'])

def _當介詞(本, t):
    if not t.是('介'):
        return False
    if not t.是('動'):
        return not _是方向(本, t)
    前, 句 = (本.看(t.k - 1), 本.小句(t.k))
    if _含(表['介詞']['到'], t.字) and t.是('動') and (not any((x.是('動') and 本.小句(x.k) == 本.小句(t.k) and (not x.是('介', '情形')) for x in 本.塊[:t.k]))):
        return False
    if _含(表['介詞']['到'], t.字) and 本.看(t.k + 1) is not None and 本.看(t.k + 1).是('做完'):
        return False
    if _含(表['介詞']['價'], t.字):
        g = next((g for g in 本.組 if g.起 == t.k + 1), None)
        if g is not None and g.每 is not None and (g.迄 + 1 < len(本.塊)):
            g = next((x for x in 本.組 if x.起 == g.迄 + 1), None)
        return g is not None and g.號.startswith('錢') and any((_類們(x.字)[0] == '用錢換進來' for x in 本.塊[g.迄 + 1:] if x.是('動') and 本.小句(x.k) == 句))
    if _是方向(本, t):
        return False
    if 前 is not None and 前.是('動') and (本.小句(前.k) == 句) and (前.位 + len(前.字) == t.位):
        return True
    if _含(表['介詞']['給'], t.字):
        動 = [x for x in 本.塊[:t.k] if x.是('動') and (not x.是('介', '情形', '方向')) and (本.小句(x.k) == 句)]
        的 = max((x.k for x in 本.塊[:t.k] if x.是('的') and 本.小句(x.k) == 句), default=-1)
        後了 = 本.看(t.k + 1) is not None and 本.看(t.k + 1).是('做完')
        if 後了 and 的 == t.k - 1:
            return False
        if 動 and all((x.k < 的 for x in 動)) and (not _自己帶著一件事(本, 動)) and any(((g.起 == 的 + 1 or (g.起 < 的 <= g.迄 and g.起 and 本.塊[g.起 - 1].是('的')) or (getattr(g, '省', False) and g.起 == 的)) and g.號 and (g.迄 < t.k) for g in 本.組)):
            return False
        if 前 is not None and (前.是('人名', '代') or 詞庫.查(前.字)['型別'][:1] == ['人']) and (本.看(t.k + 1) is not None) and (本.小句(前.k) == 句) and (not (本.看(前.k - 1) is not None and 本.看(前.k - 1).是('介', '並列') and (not 本.看(前.k - 1).是('方向')))):
            return False
        if any((x.字 == t.字 and 本.看(x.k + 1).是('做完') for x in 本.塊[:t.k] if 本.小句(x.k) == 句)):
            return True
        return any((x.是('動') and (not x.是('介')) and (not any((y.是('連詞') for y in 本.塊[x.k:t.k]))) for x in 本.塊[:t.k] if 本.小句(x.k) == 句))
    後 = [x for x in 本.塊[t.k + 1:] if 本.小句(x.k) == 句]
    return any((x.是('動') and (not x.是('介')) and (not x.是('方向') or len(x.字) > 1) for x in 後)) or any((x.是('動') and (not x.是('介', '方向')) and (not any((y.是('連詞') for y in 本.塊[x.k:t.k]))) for x in 本.塊[:t.k] if 本.小句(x.k) == 句))

def _是方向(本, t):
    前 = 本.看(t.k - 1)
    if 前 is not None and _含(表['介詞']['到'], t.字) and t.是('方向'):
        後 = 本.看(t.k + 1)
        裝 = next((g for g in 本.組 if g.起 == t.k + 1), None)
        if _含(表['平分'], 前.字) and 裝 is not None and (裝.頭 is not None) and (裝.方位 is not None or (裝.頭 is not 裝.量 and 詞庫.查(裝.頭.字)['型別'][:1] in (['容器'], ['家具'], ['地方']))):
            return False
        return 前.是('動') and (_類們(前.字)[0] in ('拿到', '做出', '用錢換進來') or 後 is None or 後.是('數', '問', '做完', '的'))
    if 前 is not None and 前.是('做完'):
        前 = 本.看(t.k - 2)
    if any((g.方位 is 前 for g in 本.組)):
        return False
    return t.是('方向') and 前 is not None and 前.是('動', '方向') and (not (前.是('介') and _當介詞(本, 前))) and (本.小句(前.k) == 本.小句(t.k))

class 條件:

    def __init__(我, 前半, 後半, 連, 用):
        我.前半, 我.後半, 我.連, 我.用 = (前半, 後半, 連, 用)

def _還是條件(本, 下: list, 規: dict) -> bool:
    return not any((_含(規['接'] + ' ' + 規['同一小句的接'], 本.塊[k].字) or 本.塊[k].是('問') for k in 下)) and any((t.是('問') for t in 本.塊[下[-1] + 1:]))

def 還沒發生的條件(本) -> list:
    規, 出 = (表['還沒發生的條件'], [])
    小句的 = lambda k: [t.k for t in 本.塊 if 本.小句(t.k) == 本.小句(k)]

    def 後面(k, 接):
        段 = [x for x in 小句的(接.k if 接 is not None else k) if x > (接.k if 接 is not None else k)] if 接 is not None or k < len(本.塊) else []
        return [] if 接 is None and any((本.塊[x].是('問') for x in 段)) else 段
    for t in 本.塊:
        if t.是('連詞') and _含(表['連詞']['若'], t.字):
            這 = 小句的(t.k)
            接 = next((x for x in 本.塊[t.k + 1:] if _含(規['接'], x.字) and 本.小句(x.k) - 本.小句(t.k) in (0, 1) and any((y.是('動') for y in 本.塊[t.k + 1:x.k]))), None)
            if 接 is None:
                接 = next((x for x in 本.塊[t.k + 1:] if x.k in 這 and _含(規['同一小句的接'], x.字) and (本.看(x.k + 1) is not None) and any((y.是('動') and (not y.是('情形')) for y in 本.塊[t.k + 1:x.k]))), None)
            尾 = 接.k if 接 is not None and 接.k in 這 else 這[-1] + 1
            前半 = [k for k in 這 if k < t.k] if _含(規['句尾'], t.字) else [k for k in 這 if t.k < k < 尾]
            if 前半:
                while 接 is None and (not _含(規['句尾'], t.字)) and (下 := (小句的(max(前半) + 1) if max(前半) + 1 < len(本.塊) else [])) and (_含(規['還在說條件'], 本.塊[下[0]].字) or _還是條件(本, 下, 規)) and any((本.塊[k].是('動') for k in 下)) and (下[-1] + 1 < len(本.塊)):
                    前半 += 下
                    尾 = 下[-1] + 1
                出.append(條件(前半, 後面(尾, 接), t, [t]))
    for 接 in 本.塊:
        頭 = next((t for t in 本.塊[:接.k] if _含(規['帶頭'], t.字) and 本.小句(接.k) - 本.小句(t.k) in (0, 1)), None) if _含(規['接'], 接.字) else None
        if 頭 is None or any((頭.k in c.前半 or 接.k - 1 in c.前半 for c in 出)) or any((t.是('做完') for t in 本.塊[頭.k:接.k])) or any((_含(規['不是'], t.字) for t in 本.塊[:接.k])):
            continue
        出.append(條件(range(頭.k + 1, 接.k), 後面(接.k, 接), 接, [] if 頭.是('只數動作') else [頭]))
    return 出

def 並著(本, g) -> bool:
    前 = 本.看(g.左 - 1)
    return 前 is not None and (前.是('並列') or (前.是('代號') and 本.塊[g.左].是('代號') and (前.位 + len(前.字) == 本.塊[g.左].位)) or 本.句[前.位 + len(前.字):本.塊[g.左].位].strip() == '、')
