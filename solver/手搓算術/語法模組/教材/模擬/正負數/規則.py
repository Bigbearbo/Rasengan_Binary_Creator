# -*- coding: utf-8 -*-
from __future__ import annotations
_教 = ('正負數句', '正負數')

def 建立正負(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    簿 = 讀者.簿
    型 = 結構['型']
    if 型 == 'init':
        v = 結構['v']
        unit = 結構['unit']
        物 = 簿.物號(unit)
        s0 = 簿.新量名('有號態')
        簿.量名[s0] = v
        簿.量註[s0] = '可負'
        for idx, x in enumerate(結構.get('數們') or []):
            讀者.登記(句號, x, s0, '*', unit, '有號初值', f'SG{句號}.{idx}')
        讀者.正負狀態 = {'目前': s0, 'unit': unit, '物': 物}
        讀者.教材問標 = [m for m in getattr(讀者, '教材問標', []) if m.get('來源') != '正負數'] + [{'來源': '正負數', '問型': 結構.get('問型') or [], '量': s0}]
        return None
    if 型 == 'delta':
        態 = getattr(讀者, '正負狀態', None)
        if not 態:
            return '【規則守門】缺少起始有號數值'
        v = 結構['v']
        unit = 結構['unit']
        if unit != 態['unit']:
            return f"【規則守門】變化量單位（{unit}）與起始單位（{態['unit']}）不一致"
        前 = 態['目前']
        物 = 態['物']
        後 = 簿.新量名('有號態')
        簿.量名[後] = None
        簿.量註[後] = '可負'
        t = 讀者.t + 1
        讀者.t = t
        id_d = f'SG{句號}d'
        if 結構['dir'] == '+':
            d名 = 簿.新量名('增量')
            簿.量名[d名] = v
            簿.事實.append(('加總', id_d, t, 後, [前, d名]))
            登標 = d名
        else:
            簿.事實.append(('比較', id_d, t, 前, 後, 物, '差', v))
            登標 = 後
        for idx, x in enumerate(結構.get('數們') or []):
            讀者.登記(句號, x, 登標, '*', unit, '有號變化', f'SG{句號}v.{idx}')
        簿.行角色.setdefault(id_d, '角色=正負數')
        教材.註(簿, id_d, *_教)
        態['目前'] = 後
        讀者.教材問標 = [m for m in getattr(讀者, '教材問標', []) if m.get('來源') != '正負數'] + [{'來源': '正負數', '問型': 結構.get('問型') or [], '量': 後}]
        return None
    return '不歸'
