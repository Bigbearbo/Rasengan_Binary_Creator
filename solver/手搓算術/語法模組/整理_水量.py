# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 看表 import 指揮帳, 換空格
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')

def _公升(字: str) -> str:
    import 事實_尺寸
    頭 = 字.lower().partition(' of ')[0].replace(' ', '_')
    return 頭 if 事實_尺寸.單位倍(頭, 'liters') else ''

def _那些水(表: list, 箱: str, 尺: dict, 提過: dict):
    深們 = [F(str(g[6])) for g in 表 if g[0] == '尺寸' and g[4] == '水深' and _數.fullmatch(str(g[6]))]
    滿們 = [F(str(g[5])) for g in 表 if g[0] == '裝載' and (g[3] == 箱 or g[3] not in 提過) and re.fullmatch('\\d+/\\d+', str(g[5]))]
    if len(深們) + len(滿們) != 1 or (滿們 and '高' not in 尺):
        return None
    return 深們[0] if 深們 else 滿們[0] * 尺['高']

def 寫上(行們: list) -> list:
    import 螺旋語 as 語
    多 = 補(行們)
    if not 多:
        return 行們
    箱, 水 = 多[0].split()[3:5]
    空們 = {x for 行 in 行們 if 行.startswith('(移轉 ') and 水 in 行.split() for x in 行.split()[3:5]}
    行們 = [語.行('填', d['代號'], 箱, '只有這一個水箱', 箱, '整理_水量') if x.startswith('未定｜') and (d := 語.拆(x)[1])['代號'] in 空們 and (箱 in x.split('｜')[2].split()) else x for x in 行們]
    return [*(語.改(x, 填了=箱, 依據='只有這一個水箱') if x.startswith('填｜') and (d := 語.拆(x)[1])['代號'] in 空們 and (d['填了'] == '那裡') else x for x in 行們), *多]

def 補(行們: list) -> list:
    import 事實_尺寸
    if not any((x.startswith('(尺寸 ') for x in 行們)) or not any((x.startswith('(移轉 ') for x in 行們)):
        return []
    帳 = 指揮帳(行們)
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    水們 = {g[5] for g in 表 if g[0] == '移轉' and g[5] in 帳.提過 and _公升(帳.提過[g[5]].字)}
    寸們 = [g for g in 表 if g[0] == '尺寸' and g[4] in ('長', '寬', '高', '邊', '水深')]
    箱們 = {g[3] for g in 寸們 if g[3] in 帳.提過 and g[4] in ('長', '寬', '邊')}
    if len(水們) != 1 or len(箱們) != 1 or len({g[5] for g in 寸們}) != 1 or any(('x' in map(str, g) or not _數.fullmatch(str(g[6])) for g in 寸們)):
        return []
    水, 箱 = (水們.pop(), 箱們.pop())
    尺 = {g[4]: F(str(g[6])) for g in 寸們 if g[3] == 箱}
    if '邊' in 尺:
        尺 = {'長': 尺['邊'], '寬': 尺['邊'], '高': 尺['邊'], **尺}
    if not {'長', '寬'} <= {*尺} or any((g[0] in ('量', '裝載') and g[4] in 帳.提過 and _公升(帳.提過[g[4]].字) for g in 表)) or (深 := _那些水(表, 箱, 尺, 帳.提過)) is None:
        return []
    倍 = 事實_尺寸.單位倍(f'cubic_{寸們[0][5]}', _公升(帳.提過[水].字))
    if not 倍 or 深 > 尺.get('高', 深):
        return []
    據 = next((g for g in 表 if g[0] == '尺寸' and g[4] == '水深' or g[0] == '裝載'))
    號 = f'{據[1]}97'
    return [f"(量 {號} {據[2]} {箱} {水} {尺['長'] * 尺['寬'] * 深 * 倍})", f'(源 {號} 整理_水量 算的 算的 _ ' + ' '.join((f'(依 {g[1]})' for g in (*[x for x in 寸們 if x[3] == 箱], 據))) + ')']
