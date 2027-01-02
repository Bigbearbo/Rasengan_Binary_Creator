# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 每塊加起來
import 詞形
from 概念.重 import 字 as 重的字
from 看表 import 指揮帳, 換空格
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')

def _幾個(表: list, 物: str, 名: str) -> list:
    有 = [g for g in 表 if g[0] == '量' and g[4] == 物] or [g for g in 表 if g[0] == '裝載' and g[4] == 物 and str(g[5]).isdigit()] or [[*g[:3], g[3], 物, g[6]] for g in 表 if g[0] == '做量' and 詞形.單(str(g[5]).replace('·', ' ').lower()) == 名 and (詞形.動詞原形(str(g[4]).lower()) in 重的字('扛'))]
    if len(有) != 1 or not str(有[0][5]).isdigit() or any((物 in map(str, g[3:]) for g in 表 if g[0] not in ('量', '率', '做', '做量') and g not in 有)):
        return []
    return 有

def 補(行們: list) -> list:
    帳 = 指揮帳(行們)
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    重 = lambda o: o in 帳.提過 and 每塊加起來.是重量(帳.提過[o].字)
    率們 = [g for g in 表 if g[0] == '率' and 重(g[5]) and _數.fullmatch(str(g[6])) and (g[4] in 帳.提過)]
    率們 += [['率', *g[1:3], '', g[3], g[4], g[5]] for g in 表 if g[0] == '量' and 重(g[4]) and _數.fullmatch(str(g[5])) and (g[3] in 帳.提過) and (not 帳.提過[g[3]].多) and any((str(h[5]).isdigit() and int(h[5]) > 1 for h in 表 if h[0] == '量' and h[4] == g[3]))]
    名 = lambda 物: 帳.提過[物].字.lower()
    全名 = {}
    for 物 in {g[4] for g in 率們}:
        們 = [h for h in 帳.提過 if 名(h).startswith(f'{名(物)} of ')]
        if len(們) == 1 and (not _幾個(表, 物, 詞形.單(名(物)))) and (not any((g[4] == 們[0] for g in 率們))):
            全名[物] = 們[0]
    率們 = [[*g[:4], 全名.get(g[4], g[4]), *g[5:]] for g in 率們]
    出 = []
    for g in 率們:
        物, 單 = (g[4], g[5])
        有 = _幾個(表, 物, 名(物) if ' of ' in 名(物) else 詞形.單(名(物)))
        if not 有 or sum((x[4] == 物 and 重(x[5]) for x in 率們)) != 1 or any((x[0] in ('移轉', '取分', '份') and 單 in map(str, x[3:]) for x in 表)):
            continue
        共, 號 = (F(str(g[6])) * int(有[0][5]), f'{g[1]}97')
        if 有[0][0] == '做量':
            出 += [f"(量 {有[0][1]}96 {有[0][2]} {(有[0][3] if 有[0][3] in 帳.提過 else '那裡')} {物} {有[0][5]})", f'(源 {有[0][1]}96 整理_多重 算的 持有 _ (依 {有[0][1]}))']
        頭, _, 裡 = 帳.提過[單].字.partition(' of ')
        源 = f'(源 {號} 整理_多重 算的 算的 _ (依 {g[1]}) (依 {有[0][1]}))'
        if 裡:
            質 = next((h for h, x in 帳.提過.items() if x.字.lower() == 裡.lower()), None)
            if 質:
                出 += [f'(量值 {號} {g[2]} {質} 無 重 "{頭}" {共})', 源]
        else:
            出 += [f'(量 {號} {g[2]} {物} {單} {共})', 源]
    return 出
