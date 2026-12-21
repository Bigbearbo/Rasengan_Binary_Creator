# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_教 = ('比例句', '比與比例')

def 建立比例(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    型 = 結構['型']
    簿 = 讀者.簿
    if 型 == 'split':
        total = 結構['total']
        ratios = 結構['ratios']
        names = 結構['names']
        unit = 結構['unit']
        if total <= 0 or any((r <= 0 for r in ratios)):
            return '【規則守門】按比分配的總量與各項比例皆須大於 0'
        物 = 簿.物號(unit)
        u名 = 簿.新量名('每份')
        t名 = 簿.新量名('總量')
        簿.量名[u名] = None
        簿.量名[t名] = total
        t = 讀者.t + 1
        讀者.t = t
        份名們 = []
        新增ID = []
        for idx, (nm, rv) in enumerate(zip(names, ratios)):
            p名 = 簿.新量名(f'份{idx + 1}')
            簿.量名[p名] = None
            id_i = f'RT{句號}p{idx}'
            簿.事實.append(('比較', id_i, t, p名, u名, 物, '倍', rv))
            份名們.append(p名)
            新增ID.append(id_i)
        id_sum = f'RT{句號}s'
        簿.事實.append(('加總', id_sum, t, t名, 份名們))
        新增ID.append(id_sum)
        for idx, x in enumerate(結構.get('數們') or []):
            target = t名 if idx == 0 else 份名們[min(idx - 1, len(份名們) - 1)]
            讀者.登記(句號, x, target, '*', unit, '比例數', f'RT{句號}.{idx}')
        for ID in 新增ID:
            簿.行角色.setdefault(ID, '角色=比與比例')
            教材.註(簿, ID, *_教)
        問標 = []
        for nm, p名 in zip(names, 份名們):
            問標.append({'問型': [f'(?i)\\b{re.escape(nm)}\\b'], '量': p名})
        max_i = max(range(len(ratios)), key=lambda i: ratios[i])
        min_i = min(range(len(ratios)), key=lambda i: ratios[i])
        if ratios[max_i] != ratios[min_i]:
            問標.append({'問型': ['(?i)\\b(?:larger|largest|greater|greatest|bigger|biggest)\\b'], '量': 份名們[max_i]})
            問標.append({'問型': ['(?i)\\b(?:smaller|smallest|lesser|least)\\b'], '量': 份名們[min_i]})
        讀者.教材問標 = getattr(讀者, '教材問標', []) + 問標
        return None
    if 型 == 'prop_eq':
        a, b, c, d = (結構['a'], 結構['b'], 結構['c'], 結構['d'])
        for v in (a, b, c, d):
            if v is not None and v <= 0:
                return '【規則守門】比例式各項皆須大於 0'
        物 = 簿.物號('數值')
        a名, b名 = (簿.新量名('比甲'), 簿.新量名('比乙'))
        c名, d名 = (簿.新量名('比丙'), 簿.新量名('比丁'))
        簿.量名[a名], 簿.量名[b名] = (a, b)
        簿.量名[c名], 簿.量名[d名] = (c, d)
        p = 簿.新量名('交叉積')
        簿.量名[p] = None
        t = 讀者.t + 1
        讀者.t = t
        id1, id2 = (f'PE{句號}a', f'PE{句號}b')
        簿.事實.append(('比較', id1, t, p, a名, 物, '倍', d名))
        簿.事實.append(('比較', id2, t, p, b名, 物, '倍', c名))
        已知量 = [x for x in (a名, b名, c名, d名) if 簿.量名[x] is not None]
        for idx, x in enumerate(結構.get('數們') or []):
            target = 已知量[idx] if idx < len(已知量) else a名
            讀者.登記(句號, x, target, '*', '數值', '比例式數', f'PE{句號}.{idx}')
        for ID in (id1, id2):
            簿.行角色.setdefault(ID, '角色=比與比例')
            教材.註(簿, ID, *_教)
        目標 = d名 if d is None else c名
        讀者.教材問標 = getattr(讀者, '教材問標', []) + [{'問型': ['(?i)^(?:what\\s+is\\s+(?:the\\s+value\\s+of\\s+)?(?:the|that)\\s+number|find\\s+(?:the|that)\\s+number)\\s*[?.]?$'], '量': 目標}]
        return None
    if 型 == 'prop_base':
        a, b = (結構['a'], 結構['b'])
        if a <= 0 or b <= 0:
            return '【規則守門】比例基準兩項皆須大於 0'
        ua, ub = (結構['ua'], 結構['ub'])
        a名 = 簿.新量名('比甲')
        b名 = 簿.新量名('比乙')
        簿.量名[a名] = a
        簿.量名[b名] = b
        for idx, x in enumerate(結構.get('數們') or []):
            讀者.登記(句號, x, a名 if idx == 0 else b名, '*', ua if idx == 0 else ub, '比例基準', f'PR{句號}.{idx}')
        讀者.比例基準 = {'a名': a名, 'b名': b名, 'ua': ua, 'ub': ub}
        return None
    if 型 == 'prop_second':
        基 = getattr(讀者, '比例基準', None)
        if not 基:
            return '【規則守門】缺少比例基準句'
        c, uc = (結構['c'], 結構['uc'])
        if c <= 0:
            return '【規則守門】比例對應量須大於 0'
        ua, ub = (基['ua'], 基['ub'])
        if uc == ua:
            c名 = 簿.新量名('比丙')
            d名 = 簿.新量名('比丁')
            簿.量名[c名] = c
            簿.量名[d名] = None
            左1, 左2, 右1, 右2 = (基['a名'], d名, 基['b名'], c名)
            目標量, 目標單 = (d名, ub)
        elif uc == ub:
            c名 = 簿.新量名('比丙')
            d名 = 簿.新量名('比丁')
            簿.量名[c名] = c
            簿.量名[d名] = None
            左1, 左2, 右1, 右2 = (基['b名'], d名, 基['a名'], c名)
            目標量, 目標單 = (d名, ua)
        else:
            return f'【規則守門】比例單位 {uc} 與基準（{ua}、{ub}）不符'
        物 = 簿.物號(目標單)
        p = 簿.新量名('交叉積')
        簿.量名[p] = None
        t = 讀者.t + 1
        讀者.t = t
        id1, id2 = (f'PR{句號}a', f'PR{句號}b')
        簿.事實.append(('比較', id1, t, p, 左1, 物, '倍', 左2))
        簿.事實.append(('比較', id2, t, p, 右1, 物, '倍', 右2))
        for idx, x in enumerate(結構.get('數們') or []):
            讀者.登記(句號, x, c名, '*', uc, '比例對應', f'PR{句號}s.{idx}')
        for ID in (id1, id2):
            簿.行角色.setdefault(ID, '角色=比與比例')
            教材.註(簿, ID, *_教)
        讀者.教材問標 = getattr(讀者, '教材問標', []) + [{'問型': ['(?i)^(?:how\\s+many|how\\s+much|what\\s+is)\\b'], '量': 目標量}]
        return None
    return '不歸'
