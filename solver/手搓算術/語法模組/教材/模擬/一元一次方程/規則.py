# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
_教 = ('方程敘述句', '一元一次方程')

def 建立方程(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    a: F = 結構['a']
    b: F = 結構['b']
    c: F = 結構['c']
    op: str = 結構['op']
    除: bool = bool(結構.get('除'))
    有b: bool = bool(結構.get('有b'))
    if a == 0:
        return '【規則守門】一元一次方程的係數或除數為 0，無法唯一求解'
    簿 = 讀者.簿
    物 = 簿.物號('數值')
    x名 = 簿.新量名('未知數')
    簿.量名[x名] = None
    c名 = 簿.新量名('方程右')
    簿.量名[c名] = c
    t = 讀者.t + 1
    讀者.t = t
    新增ID = []
    if 結構.get('型') == 'a_times_x_op_b_eq_c':
        s名 = 簿.新量名('括號內')
        簿.量名[s名] = None
        id1, id2 = (f'EQ{句號}p', f'EQ{句號}m')
        if op == '+':
            b名 = 簿.新量名('常數')
            簿.量名[b名] = b
            簿.事實.append(('加總', id1, t, s名, [x名, b名]))
        else:
            簿.事實.append(('比較', id1, t, x名, s名, 物, '差', b))
        簿.事實.append(('比較', id2, t, c名, s名, 物, '倍', a))
        新增ID.extend([id1, id2])
    elif 除:
        if 有b:
            q名 = 簿.新量名('商')
            簿.量名[q名] = None
            id1 = f'EQ{句號}d'
            簿.事實.append(('比較', id1, t, x名, q名, 物, '倍', a))
            新增ID.append(id1)
            主量 = q名
        else:
            id1 = f'EQ{句號}d'
            簿.事實.append(('比較', id1, t, x名, c名, 物, '倍', a))
            新增ID.append(id1)
            主量 = None
    elif a != 1:
        if 有b:
            p名 = 簿.新量名('倍積')
            簿.量名[p名] = None
            id1 = f'EQ{句號}m'
            簿.事實.append(('比較', id1, t, p名, x名, 物, '倍', a))
            新增ID.append(id1)
            主量 = p名
        else:
            id1 = f'EQ{句號}m'
            簿.事實.append(('比較', id1, t, c名, x名, 物, '倍', a))
            新增ID.append(id1)
            主量 = None
    else:
        主量 = x名
    if 結構.get('型') != 'a_times_x_op_b_eq_c' and 有b and (主量 is not None):
        id2 = f'EQ{句號}s'
        if op == '+':
            b名 = 簿.新量名('常數')
            簿.量名[b名] = b
            簿.事實.append(('加總', id2, t, c名, [主量, b名]))
        else:
            簿.事實.append(('比較', id2, t, 主量, c名, 物, '差', b))
        新增ID.append(id2)
    for idx, x in enumerate(結構.get('數們') or []):
        讀者.登記(句號, x, c名 if idx == len(結構['數們']) - 1 else x名, '*', '數值', '方程數', f'EQ{句號}.{idx}')
    for ID in 新增ID:
        簿.行角色.setdefault(ID, '角色=一元一次方程')
        教材.註(簿, ID, *_教)
    讀者.教材問標 = getattr(讀者, '教材問標', []) + [{'問型': 結構.get('問型') or [], '量': x名}]
    return None
