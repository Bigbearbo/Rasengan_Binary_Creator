# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
_教 = ('幾何周面句', '周長面積')

def 建立周面(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    型 = 結構['型']
    gd = 結構['gd']
    unit = 結構['unit']
    問型 = 結構['問型']
    for k in ('s', 'area', 'perim', 'v', 'b', 'h', 'b1', 'b2'):
        if gd.get(k) is not None and gd[k] <= 0:
            return '【規則守門】幾何邊長、面積與周長皆須大於 0'
    簿 = 讀者.簿
    物 = 簿.物號(unit)
    t = 讀者.t + 1
    讀者.t = t
    新增ID = []
    問標 = []
    登量們 = []
    if 型 in ('square_side', 'square_area', 'square_perim'):
        s名 = 簿.新量名('邊長')
        a名 = 簿.新量名('面積')
        p名 = 簿.新量名('周長')
        簿.量名[s名] = gd.get('s')
        簿.量名[a名] = gd.get('area')
        簿.量名[p名] = gd.get('perim')
        id1, id2 = (f'GE{句號}a', f'GE{句號}p')
        簿.事實.append(('比較', id1, t, a名, s名, 物, '倍', s名))
        簿.事實.append(('比較', id2, t, p名, s名, 物, '倍', F(4)))
        新增ID.extend([id1, id2])
        登量們 = [x for x in (s名, a名, p名) if 簿.量名[x] is not None]
        問標.append({'問型': 問型['問型_邊長'], '量': s名})
        問標.append({'問型': 問型['問型_面積'], '量': a名})
        問標.append({'問型': 問型['問型_周長'], '量': p名})
    elif 型 in ('rect_area_side', 'rect_perim_side'):
        l名 = 簿.新量名('長')
        w名 = 簿.新量名('寬')
        a名 = 簿.新量名('面積')
        hp = 簿.新量名('半周')
        p名 = 簿.新量名('周長')
        kind = (gd.get('kind') or '').lower()
        簿.量名[l名] = gd['v'] if kind == 'length' else None
        簿.量名[w名] = gd['v'] if kind == 'width' else None
        簿.量名[a名] = gd.get('area')
        簿.量名[hp] = None
        簿.量名[p名] = gd.get('perim')
        id1, id2, id3 = (f'GE{句號}a', f'GE{句號}h', f'GE{句號}p')
        簿.事實.append(('比較', id1, t, a名, l名, 物, '倍', w名))
        簿.事實.append(('加總', id2, t, hp, [l名, w名]))
        簿.事實.append(('比較', id3, t, p名, hp, 物, '倍', F(2)))
        新增ID.extend([id1, id2, id3])
        登量們 = [a名 if 型 == 'rect_area_side' else p名, l名 if kind == 'length' else w名]
        問標.append({'問型': 問型['問型_長'], '量': l名})
        問標.append({'問型': 問型['問型_寬'], '量': w名})
        問標.append({'問型': 問型['問型_面積'], '量': a名})
        問標.append({'問型': 問型['問型_周長'], '量': p名})
    elif 型 == 'tri_area_side':
        b名 = 簿.新量名('底')
        h名 = 簿.新量名('高')
        bh = 簿.新量名('底高積')
        a名 = 簿.新量名('面積')
        kind = (gd.get('kind') or '').lower()
        簿.量名[b名] = gd['v'] if kind == 'base' else None
        簿.量名[h名] = gd['v'] if kind == 'height' else None
        簿.量名[bh] = None
        簿.量名[a名] = gd['area']
        id1, id2 = (f'GE{句號}m', f'GE{句號}a')
        簿.事實.append(('比較', id1, t, bh, b名, 物, '倍', h名))
        簿.事實.append(('比較', id2, t, a名, bh, 物, '倍', F(1, 2)))
        新增ID.extend([id1, id2])
        登量們 = [a名, b名 if kind == 'base' else h名]
        問標.append({'問型': 問型['問型_高'], '量': h名})
        問標.append({'問型': 問型['問型_底'], '量': b名})
        問標.append({'問型': 問型['問型_面積'], '量': a名})
    elif 型 == 'para_area_side':
        b名 = 簿.新量名('底')
        h名 = 簿.新量名('高')
        a名 = 簿.新量名('面積')
        kind = (gd.get('kind') or '').lower()
        簿.量名[b名] = gd['v'] if kind == 'base' else None
        簿.量名[h名] = gd['v'] if kind == 'height' else None
        簿.量名[a名] = gd['area']
        id1 = f'GE{句號}a'
        簿.事實.append(('比較', id1, t, a名, b名, 物, '倍', h名))
        新增ID.append(id1)
        登量們 = [a名, b名 if kind == 'base' else h名]
        問標.append({'問型': 問型['問型_高'], '量': h名})
        問標.append({'問型': 問型['問型_底'], '量': b名})
        問標.append({'問型': 問型['問型_面積'], '量': a名})
    elif 型 == 'para_bh':
        b名 = 簿.新量名('底')
        h名 = 簿.新量名('高')
        a名 = 簿.新量名('面積')
        簿.量名[b名] = gd['b']
        簿.量名[h名] = gd['h']
        簿.量名[a名] = None
        id1 = f'GE{句號}a'
        簿.事實.append(('比較', id1, t, a名, b名, 物, '倍', h名))
        新增ID.append(id1)
        登量們 = [b名, h名]
        問標.append({'問型': 問型['問型_面積'], '量': a名})
    elif 型 == 'trap_b1b2h':
        b1 = 簿.新量名('上底')
        b2 = 簿.新量名('下底')
        bs = 簿.新量名('底和')
        h名 = 簿.新量名('高')
        bh = 簿.新量名('底高積')
        a名 = 簿.新量名('面積')
        簿.量名[b1] = gd['b1']
        簿.量名[b2] = gd['b2']
        簿.量名[bs] = None
        簿.量名[h名] = gd['h']
        簿.量名[bh] = None
        簿.量名[a名] = None
        id1, id2, id3 = (f'GE{句號}s', f'GE{句號}m', f'GE{句號}a')
        簿.事實.append(('加總', id1, t, bs, [b1, b2]))
        簿.事實.append(('比較', id2, t, bh, bs, 物, '倍', h名))
        簿.事實.append(('比較', id3, t, a名, bh, 物, '倍', F(1, 2)))
        新增ID.extend([id1, id2, id3])
        登量們 = [b1, b2, h名]
        問標.append({'問型': 問型['問型_面積'], '量': a名})
    else:
        return '不歸'
    for idx, x in enumerate(結構.get('數們') or []):
        target = 登量們[idx] if idx < len(登量們) else 登量們[-1]
        讀者.登記(句號, x, target, '*', unit, '幾何數', f'GE{句號}.{idx}')
    for ID in 新增ID:
        簿.行角色.setdefault(ID, '角色=周長面積')
        教材.註(簿, ID, *_教)
    讀者.教材問標 = getattr(讀者, '教材問標', []) + 問標
    return None
