# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 螺旋語 as 語
import 詞形
from 看表 import 原字們, 指揮帳, 換空格, 源們
我 = '整理每人做的'
_幹 = lambda w: 詞形.幹(w.lower()) or w.lower()

def 同名(甲: str, 乙: str) -> bool:
    return 甲 == 乙 or 甲.endswith(' ' + 乙) or 甲.startswith(乙 + ' of ') or 乙.startswith(甲 + ' of ')
_名幾 = {'量': (4, 5), '移轉': (5, 6), '做量': (5, 6), '份': (4, 6)}

def 說了幾個(表: list, 提過: dict) -> list:
    return [(h[1], 提過[h[名]].字 if h[名] in 提過 else str(h[名]), str(h[幾])) for h in 表 if h[0] in _名幾 for 名, 幾 in [_名幾[h[0]]] if (h[3] == '外' if h[0] == '做量' else h[名] in 提過)]

def 幾位(表: list, 提過: dict, 群: str) -> dict:
    return {號: 幾 for 號, 叫, 幾 in 說了幾個(表, 提過) if 幾.isdigit() and 同名(_幹(叫), _幹(群))}

def 補(行們: list) -> list:
    來 = {d['代號']: d['值'] for d in 語.取欄(行們, '歸') if d['哪種'] == '怎麼來'}
    帳, 源 = (指揮帳(行們), 源們(行們))
    表, 出 = ([換空格(g, 帳.填) for g in 帳.事實], [])
    for 群 in {x[2].strip('"') for g in 表 if g[0] == '移轉' for x in g if isinstance(x, list) and x[:2] == ['性質', '每個']}:
        說 = [g for g in 表 if g[1] in 幾位(表, 帳.提過, 群)]
        if len(說) == 1 and 說[0][0] == '份' and (說[0][1] + '群' not in 源):
            出 += [f'(量 {說[0][1]}群 {說[0][2]} 那裡 {說[0][4]} {說[0][6]})', f'(源 {說[0][1]}群 {我} {源[說[0][1]][3]} 持有 _ (文 依@0 "{說[0][1]}"))']
    for g in 表:
        if g[0] != '率' or g[1] not in 來 or g[1] + '共' in 源 or (g[4] not in 帳.提過) or (not re.fullmatch('\\d+(?:[./]\\d+)?', str(g[6]))):
            continue
        if any((h[0] == '率' and h[1] != g[1] and (h[4:6] == g[4:6]) and (來.get(h[1], 來[g[1]]) == 來[g[1]]) and ('x' not in map(str, h)) for h in 表)):
            continue
        人數, 物 = (幾位(表, 帳.提過, 帳.提過[g[4]].字), next((字 for 格, _, 字 in 原字們(源[g[1]]) if 格 == '物'), ''))
        if len({*人數.values()}) == 1 and 物:
            幾 = next(iter(人數.values()))
            出 += [語.行('選', '當作', f'{帳.提過[g[4]].字} 有 {幾} 個，每個都 {來[g[1]]}', f"算進去 {' '.join(人數)}：每個人幾個乘幾個人", 我), f"(做量 {g[1]}共 {g[2]} {g[4]} {來[g[1]]} {物.replace(' ', '·')} {F(str(g[6])) * int(幾)})", f'(源 {g[1]}共 {我} {源[g[1]][3]} 做 _ (文 依@0 "{g[1]}，{幾} 個"))']
    return 出
