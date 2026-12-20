# -*- coding: utf-8 -*-
from __future__ import annotations
_教 = ('直角三角形句', '畢氏定理')

def 建立畢氏(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    a = 結構.get('a')
    b = 結構.get('b')
    c = 結構.get('c')
    單位 = 結構.get('單位') or 'length'
    for v in (a, b, c):
        if v is not None and v <= 0:
            return '【規則守門】直角三角形邊長必須大於 0'
    if c is not None and a is not None and (c <= a):
        return '【規則守門】直角三角形斜邊必須嚴格大於股長'
    if c is not None and b is not None and (c <= b):
        return '【規則守門】直角三角形斜邊必須嚴格大於股長'
    簿 = 讀者.簿
    物 = 簿.物號(單位)
    a名 = 簿.新量名('股甲')
    b名 = 簿.新量名('股乙')
    c名 = 簿.新量名('斜邊')
    a2 = 簿.新量名('股甲平方')
    b2 = 簿.新量名('股乙平方')
    c2 = 簿.新量名('斜邊平方')
    簿.量名[a名] = a
    簿.量名[b名] = b
    簿.量名[c名] = c
    簿.量名[a2] = None
    簿.量名[b2] = None
    簿.量名[c2] = None
    t = 讀者.t + 1
    讀者.t = t
    id_a = f'PY{句號}a'
    id_b = f'PY{句號}b'
    id_c = f'PY{句號}c'
    id_s = f'PY{句號}s'
    簿.事實.append(('比較', id_a, t, a2, a名, 物, '倍', a名))
    簿.事實.append(('比較', id_b, t, b2, b名, 物, '倍', b名))
    簿.事實.append(('比較', id_c, t, c2, c名, 物, '倍', c名))
    簿.事實.append(('加總', id_s, t, c2, [a2, b2]))
    數們 = 結構.get('數們') or []
    量對 = [x for x in (a名, b名, c名) if 簿.量名[x] is not None]
    for idx, x in enumerate(數們):
        target = 量對[idx] if idx < len(量對) else a名
        讀者.登記(句號, x, target, '*', 單位, '畢氏邊長', f'PY{句號}.{idx}')
    for ID in (id_a, id_b, id_c, id_s):
        簿.行角色.setdefault(ID, '角色=畢氏定理')
        教材.註(簿, ID, *_教)
    問標 = []
    if c is None:
        問標.append({'問型': 結構.get('問型_斜邊') or [], '量': c名})
    if b is None:
        問標.append({'問型': 結構.get('問型_另一股') or [], '量': b名})
    讀者.教材問標 = getattr(讀者, '教材問標', []) + 問標
    return None
