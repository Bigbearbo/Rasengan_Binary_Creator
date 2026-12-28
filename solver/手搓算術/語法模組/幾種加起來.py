# -*- coding: utf-8 -*-
import re
from 事實種類 import 分不清, 性質, 題目沒說

def 整理(事們: list, 要: list, 看) -> tuple:
    import 事實_份
    比 = [f for f in 事們 if f[0] == '比物' and (not 性質(f).get('事'))]
    主們 = {f[3] for f in 比}
    if len(主們) != 1 or (len(比) < 2 and (not any(({'再多', '再少'} & {*性質(f)} for f in 比)))):
        return (事們, 要)
    主 = 主們.pop()
    種 = list(dict.fromkeys((x for f in 比 for x in f[4:6])))
    連 = {種[0]}
    for _ in 比:
        連 |= {x for f in 比 if 連 & {*f[4:6]} for x in f[4:6]}
    有 = [f for f in 事們 if f[0] == '量' and f[3] == 主 and (f[4] in 看.提過)]
    全們 = [f for f in 有 if f[4] not in 種 and re.fullmatch('\\d+(?:\\.\\d+)?', str(f[5])) and all((看.算是(f[4], x) for x in 種))]
    if 連 != {*種} or len(全們) != 1 or any((f[4] in 種 for f in 有)) or (要[0] == '量' and 要[4] == 全們[0][4]):
        return (事們, 要)
    全 = 全們[0]
    種 += [f[4] for f in 有 if f is not 全 and f[4] not in 種 and 看.算是(全[4], f[4])]
    for i, a in enumerate(種):
        for b in 種[:i]:
            if not 事實_份.不會重疊(看.叫(a), 看.叫(b)):
                raise 分不清(題目沒說(f'{看.叫(b)} 和 {看.叫(a)} 會不會是同一個，沒說'))
    新 = ['加總', 全[1], 全[2], 全[5], ['部', *(f'{主}.{x}@{全[2]}' for x in 種)]]
    看.記下('、'.join((看.叫(x) for x in 種)), f'一共 {全[5]} 個 {看.叫(全[4])} 就是這幾種加起來')
    return ([新 if f is 全 else f for f in 事們], 要)

def 樣子就是那種(事們: list, 要: list, 看) -> tuple:
    份們 = [f for f in (*事們, 要) if f[0] == '份']
    種 = {看.提過[o].字.lower(): (p, o) for f in 事們 if f[0] == '加總' for p, o in 看.帳格(f) if o in 看.提過}
    主們 = {p for p, _ in 種.values()}
    if not 份們 or len(主們) != 1 or any((len(f) != 7 or f[4] not in 看.提過 or f'{f[5]} {看.提過[f[4]].字}'.lower() not in 種 or (f[3] not in (*主們, '那裡')) for f in 份們)) or any((f[0] == '量' and f[4] == g[4] for f in 事們 for g in 份們)):
        return (事們, 要)
    換 = lambda f: ['量', *f[1:3], *種[f'{f[5]} {看.提過[f[4]].字}'.lower()], f[6]] if f[0] == '份' else f
    return ([換(f) for f in 事們], 換(要))
