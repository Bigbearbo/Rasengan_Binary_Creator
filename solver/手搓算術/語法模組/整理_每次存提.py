# -*- coding: utf-8 -*-
from fractions import Fraction
import 螺旋語 as 語
from 整理_工錢 import 是錢
from 看表 import 指揮帳, 換空格, 源們
交接版 = 1
我 = '整理_每次存提'

def _數(值):
    try:
        return Fraction(str(值))
    except ValueError:
        return None

def _幾倍(說的: str, 每: str):
    import 單位換算
    if 說的.lower().rstrip('s') == 每.lower().rstrip('s'):
        return Fraction(1)
    a, b = (單位換算.單位(說的.lower()), 單位換算.單位(每.lower()))
    return Fraction(str(a.factor)) / Fraction(str(b.factor)) if a and b and (a.dim == b.dim) else None

def 補(行們: list, 回=None) -> list:
    if not any((x.startswith('(做流 ') for x in 行們)):
        return []
    import 詞形
    import 載入
    表 = 載入.表('概念/行成事實_放著.json')
    帳, 源, 出 = (指揮帳(行們), 源們(行們), [])
    事 = [換空格(f, 帳.填) for f in 帳.事實]
    for 流 in (f for f in 事 if f[0] == '做流' and 是錢(f[5], 帳) and ('外' in f[6:8])):
        原形 = 詞形.動詞原形(流[4].lower()) or 流[4].lower()
        怎 = '存' if 原形 in 表['一定是存進去'] else '提' if 原形 in 表['一定是拿回來'] else ''
        同 = [f for f in 事 if f[0] in ('做率', '做量') and f[3:5] == 流[3:5] and (f[1].split('.')[0] == 流[1].split('.')[0])]
        率, 量 = ([f for f in 同 if f[0] == '做率'], [f for f in 同 if f[0] == '做量'])
        別筆 = [f for f in 事 if f[0] in ('量', '移轉') and f[5 if f[0] == '移轉' else 4] == 流[5]]
        if not 怎 or not 別筆 or len(率) != 1 or (len(量) != 1) or (not 是錢(率[0][5], 帳)):
            continue
        每, 幾 = (_數(率[0][7]), _數(量[0][6]))
        倍 = _幾倍(量[0][5], 率[0][6])
        if None in (每, 幾, 倍) or 每 < 0 or 幾 < 0 or ((幾 * 倍).denominator != 1):
            continue
        句 = 流[1].split('.')[0]
        號 = next((f'{句}.{i}' for i in range(int(流[1].split('.')[1]) + 1, 10 ** 6) if f'{句}.{i}' not in 源))
        從 = f'{率[0][1]} {量[0][1]} {流[1]}'
        出 += [f'(移轉 {號} {流[2]} {流[6]} {流[7]} {流[5]} {每 * 幾 * 倍})', f'(源 {號} {我} {源[流[1]][3]} {原形}·{怎} _ (文 依@0 "{從}"))', 語.行('衍生', 號, 從, '每次乘幾次', 我), 語.行('展開', 流[1], 號, '每次乘幾次', 我)]
    return 出
