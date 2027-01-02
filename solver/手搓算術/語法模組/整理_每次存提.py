# -*- coding: utf-8 -*-
import re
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

def _是次數(單: str) -> bool:
    import 數詞
    return 單.lower() == 'times' or 單.lower() in 數詞.次數詞

def 補(行們: list, 回=None) -> list:
    if not any((x.startswith('(做流 ') for x in 行們)):
        return []
    import 詞形
    import 載入
    表 = 載入.表('概念/行成事實_放著.json')
    帳, 源, 出 = (指揮帳(行們), 源們(行們), [])
    占 = {*源}
    事 = [換空格(f, 帳.填) for f in 帳.事實]
    for 流 in (f for f in 事 if f[0] == '做流'):
        原形 = 詞形.動詞原形(流[4].lower()) or 流[4].lower()
        怎 = '存' if 原形 in 表['一定是存進去'] else '提' if 原形 in 表['一定是拿回來'] else ''
        同 = [f for f in 事 if f[0] in ('做率', '做量') and f[3:5] == 流[3:5] and (f[1].split('.')[0] == 流[1].split('.')[0])]
        率, 量 = ([f for f in 同 if f[0] == '做率'], [f for f in 同 if f[0] == '做量'])
        別筆 = [f for f in 事 if f[0] in ('量', '移轉') and f[5 if f[0] == '移轉' else 4] == 流[5]]
        if len(率) != 1 or len(量) != 1:
            continue
        次 = _是次數(率[0][6]) and 率[0][6] == 量[0][5]
        if not 次 and (not (怎 and 別筆 and ('外' in 流[6:8]) and 是錢(流[5], 帳) and 是錢(率[0][5], 帳))):
            continue
        每, 幾 = (_數(率[0][7]), _數(量[0][6]))
        倍 = _幾倍(量[0][5], 率[0][6])
        if None in (每, 幾, 倍) or 每 < 0 or 幾 < 0 or ((幾 * 倍).denominator != 1):
            continue
        句 = 流[1].split('.')[0]
        號 = next((f'{句}.{i}' for i in range(int(流[1].split('.')[1]) + 1, 10 ** 6) if f'{句}.{i}' not in 占))
        占.add(號)
        從, 角 = (f'{率[0][1]} {量[0][1]} {流[1]}', f'{原形}·{怎}' if 怎 else 原形)
        出 += [f'(移轉 {號} {流[2]} {流[6]} {流[7]} {流[5]} {每 * 幾 * 倍})', f'(源 {號} {我} {源[流[1]][3]} {角} _ (文 依@0 "{從}"))', 語.行('衍生', 號, 從, (規則 := ('做了幾次' if 次 else '每次乘幾次')), 我), 語.行('展開', 流[1], 號, 規則, 我)]
    return 出

def 過了多久(行們: list, 問行們: list) -> tuple:
    import 交接
    源問 = 源們(問行們)
    過 = [f for f in 指揮帳(問行們).事實 if f[0] == '做量' and f[1] in 源問 and (源問[f[1]][4] == '過了') and (_數(f[6]) is not None)]
    if len(過) != 1 or 語.取欄(行們, '展開'):
        return (行們, 問行們)
    多, 占 = ([], {*源們(行們)})
    for 流 in (f for f in 指揮帳(行們).事實 if f[0] == '做流'):
        句 = 流[1].split('.')[0]
        同 = [f for f in 指揮帳(行們).事實 if f[0] in ('做率', '做量') and f[3:5] == 流[3:5] and (f[1].split('.')[0] == 句)]
        if len(同) == 1 and 同[0][0] == '做率':
            號 = next((f'{句}.{i}' for i in range(91, 10 ** 6) if f'{句}.{i}' not in 占))
            占.add(號)
            多 += [f'(做量 {號} {流[2]} {流[3]} {流[4]} {過[0][5]} {過[0][6]})', f'(源 {號} {我} {源們(行們)[流[1]][3]} 做 _ (文 依@0 "{同[0][1]}"))', 語.行('衍生', 號, 同[0][1], '問句說過了多久', 我)]
    if not 多:
        return (行們, 問行們)
    表 = [*行們, *多]
    if not (新 := 補(交接.投影(表, 新版=True))):
        return (行們, 問行們)
    字 = ' '.join((w for x in 問行們 if x.startswith(f'(源 {過[0][1]} ') for _, w in sorted(((int(位), w) for 位, w in re.findall('\\(文 \\S+@(\\d+) "([^"]*)"\\)', x)))))
    留 = [x for x in 問行們 if not (語.種類(x) == '事實' and 過[0][1] in x.split(' ')[1:2])]
    return (交接.合入(行們, [*多, *新], 我), [*留, 語.行('丟', 字, '換成 那件事做了幾次', 我)])
