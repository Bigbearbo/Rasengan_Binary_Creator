# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 圖量對接
from 事實種類 import 性質
from 看表 import 指揮帳, 換空格, 源們
我 = '整理_箱子裝多少'

def 三邊(表: list, 箱: str) -> list:
    邊 = [g for g in 表 if g[0] == '尺寸' and g[3] == 箱 and re.fullmatch('\\d+(?:[./]\\d+)?', str(g[6]))]
    return 邊 if sorted((g[4] for g in 邊)) == sorted(('長', '寬', '高')) else []

def 補(行們: list) -> list:
    帳, 源 = (指揮帳(行們), 源們(行們))
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    出 = []
    for 箱 in dict.fromkeys((x for g in 表 if g[0] == '做流' for x in g[6:8] if x in 帳.提過)):
        單們 = {g[5] for g in 表 if g[0] == '做流' and 箱 in g[6:8] and (g[5] in 帳.提過)}
        邊 = 三邊(表, 箱)
        if not 邊 or len(單們) != 1 or any((g[0] == '率' and g[3] == 箱 and (性質(g).get('上限') is not None) for g in 表)):
            continue
        單 = min(單們)
        倍們 = [圖量對接.幾倍(f'cubic {g[5]}', 帳.提過[單].字.split(' of ')[0]) for g in 邊]
        if None in 倍們 or len(set(倍們)) != 1:
            continue
        多 = 倍們[0]
        for g in 邊:
            多 *= F(str(g[6]))
        號 = 邊[0][1] + '裝'
        出 += [f'(率 {號} {邊[0][2]} {箱} 外 {單} {多} (性質 上限))', f'''(源 {號} {我} {源[邊[0][1]][3]} 裝得下 _ (文 依@0 "{' '.join((g[1] for g in 邊))}"))''']
    return 出
