# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
_教 = ('百分率句', '百分率')

def 建立百分率(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    型 = 結構['型']
    gd = 結構['gd']
    問型 = 結構['問型']
    for k in ('p', 'r', 't', 'intr', 'old', 'new', 'final', 'orig', 'whole', 'part'):
        if gd.get(k) is not None and gd[k] <= 0:
            return '【規則守門】百分率題的金額、比率、年數與基數皆須大於 0'
    簿 = 讀者.簿
    幣 = 簿.物號('dollar')
    比物 = 簿.物號('percent')
    t = 讀者.t + 1
    讀者.t = t
    新增ID = []
    問標 = []
    登量們 = []
    if 型 == 'simple_interest_full':
        p名, r百名, r名 = (簿.新量名('本金'), 簿.新量名('年利率百'), 簿.新量名('年利率'))
        年息, t名, 總息, 總額 = (簿.新量名('年息'), 簿.新量名('年數'), 簿.新量名('總息'), 簿.新量名('本利和'))
        簿.量名[p名], 簿.量名[r百名], 簿.量名[r名] = (gd['p'], gd['r'], None)
        簿.量名[年息], 簿.量名[t名], 簿.量名[總息], 簿.量名[總額] = (None, gd['t'], None, None)
        ids = [f'PC{句號}r', f'PC{句號}y', f'PC{句號}i', f'PC{句號}a']
        簿.事實.append(('比較', ids[0], t, r百名, r名, 比物, '倍', F(100)))
        簿.事實.append(('比較', ids[1], t, 年息, p名, 幣, '倍', r名))
        簿.事實.append(('比較', ids[2], t, 總息, 年息, 幣, '倍', t名))
        簿.事實.append(('加總', ids[3], t, 總額, [p名, 總息]))
        新增ID.extend(ids)
        登量們.extend([p名, r百名, t名])
        問標.extend([{'問型': 問型['問型_利息'], '量': 總息}, {'問型': 問型['問型_本利和'], '量': 總額}])
    elif 型 == 'simple_interest_rev_p':
        p名, r百名, r名 = (簿.新量名('本金'), 簿.新量名('年利率百'), 簿.新量名('年利率'))
        年息, t名, 總息 = (簿.新量名('年息'), 簿.新量名('年數'), 簿.新量名('總息'))
        簿.量名[p名], 簿.量名[r百名], 簿.量名[r名] = (None, gd['r'], None)
        簿.量名[年息], 簿.量名[t名], 簿.量名[總息] = (None, gd['t'], gd['intr'])
        ids = [f'PC{句號}r', f'PC{句號}y', f'PC{句號}i']
        簿.事實.append(('比較', ids[0], t, r百名, r名, 比物, '倍', F(100)))
        簿.事實.append(('比較', ids[1], t, 年息, p名, 幣, '倍', r名))
        簿.事實.append(('比較', ids[2], t, 總息, 年息, 幣, '倍', t名))
        新增ID.extend(ids)
        登量們.extend([r百名, t名, 總息])
        問標.extend([{'問型': 問型['問型_本金'], '量': p名}])
    elif 型 in ('pct_change_inc', 'pct_change_dec'):
        if 型 == 'pct_change_inc' and gd['new'] < gd['old']:
            return '【規則守門】敘述為增加但新值小於舊值，前後矛盾'
        if 型 == 'pct_change_dec' and gd['new'] > gd['old']:
            return '【規則守門】敘述為減少但新值大於舊值，前後矛盾'
        舊名, 新名, 差名 = (簿.新量名('舊值'), 簿.新量名('新值'), 簿.新量名('變動量'))
        比名, 百名 = (簿.新量名('變動比'), 簿.新量名('百分率'))
        簿.量名[舊名], 簿.量名[新名], 簿.量名[差名] = (gd['old'], gd['new'], None)
        簿.量名[比名], 簿.量名[百名] = (None, None)
        ids = [f'PC{句號}d', f'PC{句號}q', f'PC{句號}p']
        if 型 == 'pct_change_inc':
            簿.事實.append(('比較', ids[0], t, 新名, 舊名, 幣, '差', 差名))
        else:
            簿.事實.append(('比較', ids[0], t, 舊名, 新名, 幣, '差', 差名))
        簿.事實.append(('比較', ids[1], t, 差名, 舊名, 幣, '倍', 比名))
        簿.事實.append(('比較', ids[2], t, 百名, 比名, 比物, '倍', F(100)))
        新增ID.extend(ids)
        登量們.extend([舊名, 新名])
        問標.extend([{'問型': 問型['問型_百分率'], '量': 百名}])
    elif 型 == 'after_discount_rev':
        if gd['r'] >= F(100):
            return '【規則守門】折扣率須小於 100%，否則無法反推原價'
        原名, 折名, 終名 = (簿.新量名('原價'), 簿.新量名('折扣額'), 簿.新量名('折後價'))
        r百名, r名 = (簿.新量名('折扣百'), 簿.新量名('折扣率'))
        簿.量名[原名], 簿.量名[折名], 簿.量名[終名] = (None, None, gd['final'])
        簿.量名[r百名], 簿.量名[r名] = (gd['r'], None)
        ids = [f'PC{句號}r', f'PC{句號}d', f'PC{句號}s']
        簿.事實.append(('比較', ids[0], t, r百名, r名, 比物, '倍', F(100)))
        簿.事實.append(('比較', ids[1], t, 折名, 原名, 幣, '倍', r名))
        簿.事實.append(('加總', ids[2], t, 原名, [終名, 折名]))
        新增ID.extend(ids)
        登量們.extend([r百名, 終名])
        問標.extend([{'問型': 問型['問型_原價'], '量': 原名}])
    elif 型 == 'after_tax_rev':
        原名, 稅名, 終名 = (簿.新量名('原價'), 簿.新量名('稅額'), 簿.新量名('含稅價'))
        r百名, r名 = (簿.新量名('稅率百'), 簿.新量名('稅率'))
        簿.量名[原名], 簿.量名[稅名], 簿.量名[終名] = (None, None, gd['final'])
        簿.量名[r百名], 簿.量名[r名] = (gd['r'], None)
        ids = [f'PC{句號}r', f'PC{句號}x', f'PC{句號}s']
        簿.事實.append(('比較', ids[0], t, r百名, r名, 比物, '倍', F(100)))
        簿.事實.append(('比較', ids[1], t, 稅名, 原名, 幣, '倍', r名))
        簿.事實.append(('加總', ids[2], t, 終名, [原名, 稅名]))
        新增ID.extend(ids)
        登量們.extend([r百名, 終名])
        問標.extend([{'問型': 問型['問型_原價'], '量': 原名}])
    elif 型 == 'markup_fwd':
        原名, 加名, 售名 = (簿.新量名('成本'), 簿.新量名('加價額'), 簿.新量名('售價'))
        r百名, r名 = (簿.新量名('加價百'), 簿.新量名('加價率'))
        簿.量名[原名], 簿.量名[加名], 簿.量名[售名] = (gd['orig'], None, None)
        簿.量名[r百名], 簿.量名[r名] = (gd['r'], None)
        ids = [f'PC{句號}r', f'PC{句號}m', f'PC{句號}s']
        簿.事實.append(('比較', ids[0], t, r百名, r名, 比物, '倍', F(100)))
        簿.事實.append(('比較', ids[1], t, 加名, 原名, 幣, '倍', r名))
        簿.事實.append(('加總', ids[2], t, 售名, [原名, 加名]))
        新增ID.extend(ids)
        登量們.extend([原名, r百名])
        問標.extend([{'問型': 問型['問型_售價'], '量': 售名}])
    elif 型 == 'part_of_whole_pct':
        if gd['part'] > gd['whole']:
            return '【規則守門】部分人數大於全體人數，違反部分佔全體定義'
        物 = 簿.物號(gd.get('unit') or 'item')
        全名, 部名, 比名, 百名 = (簿.新量名('全體'), 簿.新量名('部分'), 簿.新量名('佔比'), 簿.新量名('百分率'))
        簿.量名[全名], 簿.量名[部名], 簿.量名[比名], 簿.量名[百名] = (gd['whole'], gd['part'], None, None)
        ids = [f'PC{句號}q', f'PC{句號}p']
        簿.事實.append(('比較', ids[0], t, 部名, 全名, 物, '倍', 比名))
        簿.事實.append(('比較', ids[1], t, 百名, 比名, 比物, '倍', F(100)))
        新增ID.extend(ids)
        登量們.extend([全名, 部名])
        問標.extend([{'問型': 問型['問型_百分率'], '量': 百名}])
    elif 型 == 'pct_of_whole_rev':
        全名, 部名, r百名, r名 = (簿.新量名('全體'), 簿.新量名('部分'), 簿.新量名('佔比百'), 簿.新量名('佔比'))
        簿.量名[全名], 簿.量名[部名], 簿.量名[r百名], 簿.量名[r名] = (None, gd['part'], gd['r'], None)
        ids = [f'PC{句號}r', f'PC{句號}q']
        簿.事實.append(('比較', ids[0], t, r百名, r名, 比物, '倍', F(100)))
        簿.事實.append(('比較', ids[1], t, 部名, 全名, 幣, '倍', r名))
        新增ID.extend(ids)
        登量們.extend([r百名, 部名])
        問標.extend([{'問型': 問型['問型_原價'], '量': 全名}])
    else:
        return '不歸'
    if 登量們:
        for idx, x in enumerate(結構.get('數們') or []):
            target = 登量們[idx] if idx < len(登量們) else 登量們[-1]
            讀者.登記(句號, x, target, '*', 'dollar', '百分率數', f'PC{句號}.{idx}')
    for ID in 新增ID:
        簿.行角色.setdefault(ID, '角色=百分率')
        教材.註(簿, ID, *_教)
    if 問標:
        讀者.教材問標 = getattr(讀者, '教材問標', []) + 問標
    return None
