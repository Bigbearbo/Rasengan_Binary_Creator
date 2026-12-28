# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
_教 = ('幾何應用句', '幾何應用')

def 建立幾何應用(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    簿 = 讀者.簿
    t = 讀者.t + 1
    讀者.t = t
    型 = 結構['型']
    問型 = 結構['問型']
    物 = 簿.物號(結構['unit'])
    新增ID = []
    問標 = []
    if 型 == '正方縮放':
        pct = 結構['pct']
        if pct <= 0 or (結構['dir'] == 'decreased' and pct >= F(100)):
            return '【規則守門】邊長縮放百分比不合法'
        邊 = 簿.新量名('原邊長')
        變量 = 簿.新量名('邊長變量')
        新邊 = 簿.新量名('新邊長')
        新面 = 簿.新量名('新面積')
        新周 = 簿.新量名('新周長')
        簿.量名[邊] = None
        簿.量名[變量] = None
        簿.量名[新邊] = None
        簿.量名[新面] = None
        簿.量名[新周] = None
        if 結構['perim'] is not None:
            if 結構['perim'] <= 0:
                return '【規則守門】周長須大於 0'
            原周 = 簿.新量名('原周長')
            簿.量名[原周] = 結構['perim']
            id0 = f'GA{句號}p0'
            簿.事實.append(('比較', id0, t, 原周, 邊, 物, '倍', F(4)))
            新增ID.append(id0)
        else:
            if 結構['area'] is None or 結構['area'] <= 0:
                return '【規則守門】面積須大於 0'
            原面 = 簿.新量名('原面積')
            簿.量名[原面] = 結構['area']
            id0 = f'GA{句號}a0'
            簿.事實.append(('比較', id0, t, 原面, 邊, 物, '倍', 邊))
            新增ID.append(id0)
        id1 = f'GA{句號}d'
        id2 = f'GA{句號}s1'
        id3 = f'GA{句號}a1'
        id4 = f'GA{句號}p1'
        簿.事實.append(('比較', id1, t, 變量, 邊, 物, '倍', pct / F(100)))
        if 結構['dir'] == 'increased':
            簿.事實.append(('加總', id2, t, 新邊, [邊, 變量]))
        else:
            簿.事實.append(('加總', id2, t, 邊, [新邊, 變量]))
        簿.事實.append(('比較', id3, t, 新面, 新邊, 物, '倍', 新邊))
        簿.事實.append(('比較', id4, t, 新周, 新邊, 物, '倍', F(4)))
        新增ID.extend([id1, id2, id3, id4])
        問標.append({'問型': 問型['問新面積'], '量': 新面})
        if 結構.get('fence_price') is not None:
            if 結構['fence_price'] <= 0:
                return '【規則守門】圍籬單價須大於 0'
            總價 = 簿.新量名('圍籬總價')
            簿.量名[總價] = None
            id5 = f'GA{句號}fc'
            簿.事實.append(('比較', id5, t, 總價, 新周, 簿.物號('dollar'), '倍', 結構['fence_price']))
            新增ID.append(id5)
            問標.append({'問型': 問型['問圍籬總價'], '量': 總價})
            結構['_登量'] = 總價
        else:
            結構['_登量'] = 新面
    elif 型 == '水箱公升':
        l, w, h = (結構['l'], 結構['w'], 結構['h'])
        if l <= 0 or w <= 0 or h <= 0:
            return '【規則守門】長方體長寬高須大於 0'
        長, 寬, 高 = (簿.新量名('長'), 簿.新量名('寬'), 簿.新量名('高'))
        底面, 立方公分, 容升 = (簿.新量名('底面'), 簿.新量名('立方公分'), 簿.新量名('容量升'))
        簿.量名[長], 簿.量名[寬], 簿.量名[高] = (l, w, h)
        簿.量名[底面], 簿.量名[立方公分], 簿.量名[容升] = (None, None, None)
        id1, id2, id3 = (f'GA{句號}ba', f'GA{句號}cm', f'GA{句號}lt')
        簿.事實.append(('比較', id1, t, 底面, 長, 物, '倍', 寬))
        簿.事實.append(('比較', id2, t, 立方公分, 底面, 物, '倍', 高))
        簿.事實.append(('比較', id3, t, 立方公分, 容升, 物, '倍', F(1000)))
        新增ID.extend([id1, id2, id3])
        if 結構['r_in'] is not None and 結構['r_out'] is not None:
            r_in, r_out = (結構['r_in'], 結構['r_out'])
            if r_in <= 0 or r_out < 0 or r_in <= r_out:
                return '【規則守門】進水率須大於排水率才能注滿水箱'
            if 結構['frac'] is None and (not 結構.get('空', False)) and 結構.get('有初始詞', True):
                return '【規則守門】初始水量沒讀到（未知≠0，不當空箱）'
            frac = 結構['frac'] if 結構['frac'] is not None else F(0)
            if frac < 0 or frac >= 1:
                return '【規則守門】初始水位分數不合法'
            現水 = 簿.新量名('現水升')
            缺水 = 簿.新量名('缺水升')
            進 = 簿.新量名('進水率')
            排 = 簿.新量名('排水率')
            淨 = 簿.新量名('淨流率')
            時 = 簿.新量名('注滿時')
            簿.量名[現水] = None if frac > 0 else F(0)
            簿.量名[缺水], 簿.量名[進], 簿.量名[排], 簿.量名[淨], 簿.量名[時] = (None, r_in, r_out, None, None)
            if frac > 0:
                id4 = f'GA{句號}cur'
                簿.事實.append(('比較', id4, t, 現水, 容升, 物, '倍', frac))
                新增ID.append(id4)
            id5, id6, id7 = (f'GA{句號}rem', f'GA{句號}net', f'GA{句號}tm')
            簿.事實.append(('加總', id5, t, 容升, [現水, 缺水]))
            簿.事實.append(('比較', id6, t, 進, 排, 物, '差', 淨))
            簿.事實.append(('比較', id7, t, 缺水, 淨, 物, '倍', 時))
            新增ID.extend([id5, id6, id7])
            問標.append({'問型': 問型['問注滿時間'], '量': 時})
            結構['_登量'] = 時
        elif 結構['frac'] is not None:
            frac = 結構['frac']
            if frac <= 0 or frac > 1:
                return '【規則守門】滿水分數須介於 0 與 1 之間'
            現水 = 簿.新量名('現水升')
            簿.量名[現水] = None
            id4 = f'GA{句號}cur'
            簿.事實.append(('比較', id4, t, 現水, 容升, 物, '倍', frac))
            新增ID.append(id4)
            問標.append({'問型': 問型['問公升'], '量': 現水})
            結構['_登量'] = 現水
        else:
            問標.append({'問型': 問型['問公升'], '量': 容升})
            結構['_登量'] = 容升
    elif 型 == '矩形圍籬':
        l, w, price, gate = (結構['l'], 結構['w'], 結構['price'], 結構['gate'])
        if l <= 0 or w <= 0 or price <= 0 or (gate < 0):
            return '【規則守門】長寬、單價須大於 0 且門寬不可為負'
        if gate >= 2 * (l + w):
            return '【規則守門】門寬不可大於等於周長'
        長, 寬, 半周, 周長 = (簿.新量名('長'), 簿.新量名('寬'), 簿.新量名('半周'), 簿.新量名('周長'))
        門, 圍長, 總價 = (簿.新量名('門寬'), 簿.新量名('圍籬長'), 簿.新量名('圍籬總價'))
        簿.量名[長], 簿.量名[寬], 簿.量名[門] = (l, w, gate)
        簿.量名[半周], 簿.量名[周長], 簿.量名[圍長], 簿.量名[總價] = (None, None, None, None)
        id1, id2, id3, id4 = (f'GA{句號}hp', f'GA{句號}pr', f'GA{句號}fl', f'GA{句號}fc')
        簿.事實.append(('加總', id1, t, 半周, [長, 寬]))
        簿.事實.append(('比較', id2, t, 周長, 半周, 物, '倍', F(2)))
        簿.事實.append(('加總', id3, t, 周長, [圍長, 門]))
        簿.事實.append(('比較', id4, t, 總價, 圍長, 簿.物號('dollar'), '倍', price))
        新增ID.extend([id1, id2, id3, id4])
        問標.append({'問型': 問型['問圍籬總價'], '量': 總價})
        結構['_登量'] = 總價
    elif 型 == '鋪磚換算':
        area_m2, tile_cm = (結構['area_m2'], 結構['tile_cm'])
        if area_m2 <= 0 or tile_cm <= 0:
            return '【規則守門】房間面積與方磚邊長皆須大於 0'
        房面 = 簿.新量名('房面')
        磚公分 = 簿.新量名('磚邊公分')
        磚公尺 = 簿.新量名('磚邊公尺')
        磚面 = 簿.新量名('單磚面')
        磚數 = 簿.新量名('磚數')
        簿.量名[房面], 簿.量名[磚公分] = (area_m2, tile_cm)
        簿.量名[磚公尺], 簿.量名[磚面], 簿.量名[磚數] = (None, None, None)
        id1, id2, id3 = (f'GA{句號}tm', f'GA{句號}ta', f'GA{句號}tn')
        簿.事實.append(('比較', id1, t, 磚公分, 磚公尺, 物, '倍', F(100)))
        簿.事實.append(('比較', id2, t, 磚面, 磚公尺, 物, '倍', 磚公尺))
        簿.事實.append(('比較', id3, t, 房面, 磚面, 物, '倍', 磚數))
        新增ID.extend([id1, id2, id3])
        問標.append({'問型': 問型['問磚數'], '量': 磚數})
        結構['_登量'] = 磚數
    for fid in 新增ID:
        教材.註(簿, fid, *_教)
    讀者.教材問標 = list(getattr(讀者, '教材問標', None) or []) + 問標
    return None
