# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_教 = ('立體容量句', '體積表面積與容量')
_問單位 = re.compile('(?i)\\b(?:in|how many) (?:(?:square|cubic) )?([a-z]+)\\b')

def _換到所問單位(讀者, 問句, 量, 維, unit, 物, t):
    import 單位換算
    import 教材
    全 = 單位換算.數後單位
    問 = next((u for w in _問單位.findall(問句) if (u := 單位換算.單位(全(w.lower())))), None)
    原 = 單位換算.單位(全(unit))
    if 問 is None:
        return 量
    if 原 is None:
        return None
    if 問.dim == 原.dim:
        倍們 = [單位換算.倍(原.english[0], 問.english[0])] * 維
    elif 維 == 3 and (到公分 := 單位換算.倍(原.english[0], 'centimeter')) and (升 := 單位換算.倍('milliliter', 問.english[0])):
        倍們 = [到公分] * 維 + [升]
    else:
        return None
    if None in 倍們:
        return None
    簿 = 讀者.簿
    for 倍 in 倍們:
        if 倍 == F(1):
            continue
        新 = 簿.新量名('換單位')
        簿.量名[新] = None
        ID = f'換{新}'
        簿.事實.append(('比較', ID, t, 新, 量, 物, '倍', 倍))
        簿.行角色.setdefault(ID, '角色=單位換算')
        教材.註(簿, ID, *_教)
        量 = 新
    return 量

def _問標(讀者, 型們, 量, 維, unit, 物, t):

    def 選(問句):
        if not any((re.search(p, 問句) for p in 型們)):
            return None
        綁 = _換到所問單位(讀者, 問句, 量, 維, unit, 物, t)
        return None if 綁 is None else ('量', 綁)
    return {'選': 選}

def _建長方體(讀者, 句號, unit, l, w, h, vol, 問型, 數登記們):
    import 教材
    簿 = 讀者.簿
    物 = 簿.物號(unit)
    簿.物註[物] = '可分'
    t = 讀者.t + 1
    讀者.t = t
    l名 = 簿.新量名('長')
    w名 = 簿.新量名('寬')
    h名 = 簿.新量名('高')
    lw = 簿.新量名('底面')
    lh = 簿.新量名('側甲')
    wh = 簿.新量名('側乙')
    hs = 簿.新量名('半表')
    sa = 簿.新量名('表面積')
    v名 = 簿.新量名('體積')
    簿.量名[l名] = l
    簿.量名[w名] = w
    簿.量名[h名] = h
    簿.量名[v名] = vol
    for x in (lw, lh, wh, hs, sa):
        簿.量名[x] = None
    id1, id2 = (f'VL{句號}b', f'VL{句號}v')
    id3, id4, id5, id6 = (f'VL{句號}s1', f'VL{句號}s2', f'VL{句號}hs', f'VL{句號}sa')
    簿.事實.append(('比較', id1, t, lw, l名, 物, '倍', w名))
    簿.事實.append(('比較', id2, t, v名, lw, 物, '倍', h名))
    簿.事實.append(('比較', id3, t, lh, l名, 物, '倍', h名))
    簿.事實.append(('比較', id4, t, wh, w名, 物, '倍', h名))
    簿.事實.append(('加總', id5, t, hs, [lw, lh, wh]))
    簿.事實.append(('比較', id6, t, sa, hs, 物, '倍', F(2)))
    新增ID = [id1, id2, id3, id4, id5, id6]
    問標 = []
    for sn, x, target_key, tag in 數登記們:
        tgt = {'l': l名, 'w': w名, 'h': h名, 'vol': v名}[target_key]
        讀者.登記(sn, x, tgt, '*', unit, '立體數', tag)
    for ID in 新增ID:
        簿.行角色.setdefault(ID, '角色=體積表面積與容量')
        教材.註(簿, ID, *_教)
    問標.append(_問標(讀者, 問型['問型_表面積'], sa, 2, unit, 物, t))
    問標.append(_問標(讀者, 問型['問型_高'], h名, 1, unit, 物, t))
    問標.append(_問標(讀者, 問型['問型_體積'] + 問型['問型_容量升'], v名, 3, unit, 物, t))
    讀者.教材問標 = getattr(讀者, '教材問標', []) + 問標
    return None

def _建注排水(讀者, 句號, unit, rin, rout, 問型, 數登記們):
    import 教材
    態 = getattr(讀者, '水箱態', None)
    if not 態:
        return '【規則守門】缺少水箱容量條件'
    if rin <= rout:
        return '【規則守門】排水速率大於或等於注水速率，水箱無法注滿'
    簿 = 讀者.簿
    t = 讀者.t + 1
    讀者.t = t
    r_in = 簿.新量名('進水率')
    r_net = 簿.新量名('淨進率')
    tm = 簿.新量名('注滿時間')
    簿.量名[r_in] = rin
    簿.量名[r_net] = None
    簿.量名[tm] = None
    id1, id2 = (f'TK{句號}r', f'TK{句號}t')
    簿.事實.append(('比較', id1, t, r_in, r_net, 態['物'], '差', rout))
    簿.事實.append(('比較', id2, t, 態['cap'], r_net, 態['物'], '倍', tm))
    for sn, x, is_in, tag in 數登記們:
        讀者.登記(sn, x, r_in if is_in else r_net, '*', unit, '水箱速率', tag)
    for ID in (id1, id2):
        簿.行角色.setdefault(ID, '角色=體積表面積與容量')
        教材.註(簿, ID, *_教)
    讀者.教材問標 = getattr(讀者, '教材問標', []) + [{'問型': 問型['問型_注滿時間'], '量': tm}]
    return None

def 建立立體(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    型 = 結構['型']
    gd = 結構['gd']
    unit = 結構['unit']
    問型 = 結構['問型']
    for k in ('l', 'w', 'h', 'vol', 's', 'cap', 'rin', 'rout'):
        if gd.get(k) is not None and gd[k] <= 0:
            return '【規則守門】立體邊長、容量與注排水速率皆須大於 0'
    簿 = 讀者.簿
    數們 = 結構.get('數們') or []
    if 型 in ('prism_lwh', 'tank_lwh'):
        keys = ['l', 'w', 'h']
        regs = [(句號, x, keys[min(i, 2)], f'VL{句號}.{i}') for i, x in enumerate(數們)]
        return _建長方體(讀者, 句號, unit, gd['l'], gd['w'], gd['h'], None, 問型, regs)
    if 型 == 'prism_lw_part':
        讀者.長方半 = {'型': 'lw', 'l': gd['l'], 'w': gd['w'], 'unit': unit, '句號': 句號, '數們': 數們}
        return None
    if 型 == 'prism_h_part':
        半 = getattr(讀者, '長方半', None)
        if not 半 or 半.get('型') != 'lw':
            return '不歸'
        if unit != 半['unit']:
            return '【規則守門】立體幾何各邊單位不一致，未換算前拒答'
        regs = [(半['句號'], x, 'l' if i == 0 else 'w', f"VL{半['句號']}.{i}") for i, x in enumerate(半['數們'])]
        regs += [(句號, x, 'h', f'VL{句號}.h{i}') for i, x in enumerate(數們)]
        讀者.長方半 = None
        return _建長方體(讀者, 句號, unit, 半['l'], 半['w'], gd['h'], None, 問型, regs)
    if 型 == 'prism_vol_lw':
        keys = ['vol', 'l', 'w']
        regs = [(句號, x, keys[min(i, 2)], f'VL{句號}.{i}') for i, x in enumerate(數們)]
        return _建長方體(讀者, 句號, unit, gd['l'], gd['w'], None, gd['vol'], 問型, regs)
    if 型 == 'prism_vol_l_part':
        讀者.長方半 = {'型': 'vl', 'vol': gd['vol'], 'l': gd['l'], 'unit': unit, '句號': 句號, '數們': 數們}
        return None
    if 型 == 'prism_w_part':
        半 = getattr(讀者, '長方半', None)
        if not 半 or 半.get('型') != 'vl':
            return '不歸'
        if unit != 半['unit']:
            return '【規則守門】立體幾何各邊單位不一致，未換算前拒答'
        regs = [(半['句號'], x, 'vol' if i == 0 else 'l', f"VL{半['句號']}.{i}") for i, x in enumerate(半['數們'])]
        regs += [(句號, x, 'w', f'VL{句號}.w{i}') for i, x in enumerate(數們)]
        讀者.長方半 = None
        return _建長方體(讀者, 句號, unit, 半['l'], gd['w'], None, 半['vol'], 問型, regs)
    if 型 == 'cube_s':
        物 = 簿.物號(unit)
        簿.物註[物] = '可分'
        t = 讀者.t + 1
        讀者.t = t
        s名 = 簿.新量名('邊長')
        f2 = 簿.新量名('單面')
        vol = 簿.新量名('體積')
        sa = 簿.新量名('表面積')
        簿.量名[s名] = gd['s']
        簿.量名[f2] = None
        簿.量名[vol] = None
        簿.量名[sa] = None
        id1, id2, id3 = (f'CB{句號}f', f'CB{句號}v', f'CB{句號}s')
        簿.事實.append(('比較', id1, t, f2, s名, 物, '倍', s名))
        簿.事實.append(('比較', id2, t, vol, f2, 物, '倍', s名))
        簿.事實.append(('比較', id3, t, sa, f2, 物, '倍', F(6)))
        for idx, x in enumerate(數們):
            讀者.登記(句號, x, s名, '*', unit, '正方體邊', f'CB{句號}.{idx}')
        for ID in (id1, id2, id3):
            簿.行角色.setdefault(ID, '角色=體積表面積與容量')
            教材.註(簿, ID, *_教)
        讀者.教材問標 = getattr(讀者, '教材問標', []) + [_問標(讀者, 問型['問型_表面積'], sa, 2, unit, 物, t), _問標(讀者, 問型['問型_體積'] + 問型['問型_容量升'], vol, 3, unit, 物, t)]
        return None
    if 型 == 'tank_cap':
        物 = 簿.物號(unit)
        簿.物註[物] = '可分'
        cap = 簿.新量名('水箱容量')
        簿.量名[cap] = gd['cap']
        for idx, x in enumerate(數們):
            讀者.登記(句號, x, cap, '*', unit, '水箱容量', f'TK{句號}.{idx}')
        讀者.水箱態 = {'cap': cap, 'unit': unit, '物': 物}
        return None
    if 型 == 'tank_rates':
        regs = [(句號, x, i == 0, f'TK{句號}r.{i}') for i, x in enumerate(數們)]
        return _建注排水(讀者, 句號, unit, gd['rin'], gd['rout'], 問型, regs)
    if 型 == 'tank_in_rate':
        態 = getattr(讀者, '水箱態', None)
        if not 態:
            return '不歸'
        態['rin'] = gd['rin']
        態['in_sn'] = 句號
        態['in_nums'] = 數們
        return None
    if 型 == 'tank_out_rate':
        態 = getattr(讀者, '水箱態', None)
        if not 態 or 'rin' not in 態:
            return '不歸'
        regs = [(態['in_sn'], x, True, f"TK{態['in_sn']}i.{i}") for i, x in enumerate(態['in_nums'])]
        regs += [(句號, x, False, f'TK{句號}o.{i}') for i, x in enumerate(數們)]
        return _建注排水(讀者, 句號, unit, 態['rin'], gd['rout'], 問型, regs)
    return '不歸'
