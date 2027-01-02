# -*- coding: utf-8 -*-
from fractions import Fraction
import re
import 螺旋語 as 語
from 看表 import 指揮帳, 換空格, 源們
交接版 = 1
_我 = '整理_做多少工作'
_數 = re.compile('\\d+(?:\\.\\d+)?(?:/\\d+)?')

def 是每人(角色: str) -> bool:
    return '每人' in 角色.split('·')

def 補(行們, 回=None):
    if sum((x.startswith('(做量 ') for x in 行們)) < 2 and (not any(('做·一群' in x for x in 行們))):
        return []
    from 事實_做量 import 是哪種單位
    帳, 源 = (指揮帳(行們), 源們(行們))
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    句 = lambda g: str(g[1]).split('.')[0]
    出 = []
    for 率 in 表:
        if 率[0] != '做率' or '一群' not in 源[率[1]][4].split('·') or (not _數.fullmatch(str(率[7]))):
            continue
        人 = [g for g in 表 if g[0] == '量' and g[4] == 率[3] and (句(g) == 句(率)) and _數.fullmatch(str(g[5])) and (Fraction(str(g[5])) > 0)]
        if len(人) == 1:
            號 = 率[1] + '每人'
            出.append(f'(做率 {號} {率[2]} {率[3]} {率[4]} {率[5]} {率[6]} {Fraction(str(率[7])) / Fraction(str(人[0][5]))})')
            出.append(f'(源 {號} {_我} {源[率[1]][3]} 做·每人 _ (文 依@0 "{人[0][1]} {率[1]}"))')
            出.append(語.行('衍生', 號, f'{人[0][1]} {率[1]}', '一起做的除以幾個', _我))
    for 時 in 表:
        if 時[0] != '做量' or 是哪種單位(時[5]) != '時' or (not _數.fullmatch(str(時[6]))) or (not Fraction(str(時[6]))):
            continue
        人 = [g for g in 表 if g[0] == '量' and g[4] == 時[3] and (句(g) == 句(時)) and _數.fullmatch(str(g[5])) and (Fraction(str(g[5])) > 1)]
        件 = [g for g in 表 if g[0] == '做量' and g is not 時 and (g[3:5] == 時[3:5]) and (句(g) == 句(時)) and _數.fullmatch(str(g[6]))]
        if len(人) != 1 or len(件) != 1 or 是哪種單位(件[0][5]) == '時':
            continue
        每 = Fraction(str(件[0][6])) / Fraction(str(人[0][5])) / Fraction(str(時[6]))
        號 = 件[0][1] + '每人'
        出.append(f'(做率 {號} {件[0][2]} {件[0][3]} {件[0][4]} {件[0][5]} {時[5]} {每})')
        出.append(f'(源 {號} {_我} {源[件[0][1]][3]} 做·每人 _ (文 依@0 "{人[0][1]} {時[1]} {件[0][1]}"))')
        出.append(語.行('衍生', 號, f'{人[0][1]} {時[1]} {件[0][1]}', '做完的除以幾個除以多久', _我))
    return 出
