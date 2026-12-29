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

def 每份裡的一種(事們: list, 要: list, 看) -> tuple:
    率們 = [f for f in 事們 if f[0] == '率' and len(f) > 7 and (f[5] in 看.提過) and str(f[4]).isdigit() and str(f[6]).isdigit()]
    有 = {**{f[6]: f for f in 事們 if f[0] == '移轉' and f[3] == '外' and isinstance(f[6], str)}, **{f[5]: f for f in 事們 if f[0] == '量' and isinstance(f[5], str)}}
    格 = lambda f: (f[4], f[5]) if f[0] == '移轉' else (f[3], f[4])
    for 全 in 率們:
        物, 字, 總 = (全[5], 看.提過[全[5]].字.lower(), 有.get(全[3]))
        種 = [f for f in 率們 if f[7] == 全[7] and f[4] == 全[4] and (f[1].split('.')[0] != 全[1].split('.')[0]) and (f[3] in 有) and _同一個(看.提過[f[5]].字.lower(), 字)]
        份的 = any((f[0] == '份' and f[4] == 物 for f in (*事們, 要)))
        if 總 is None or 格(總)[1] != 物 or (not (種 or 份的)) or (sum((f[0] == '率' and f[5] == 物 for f in 事們)) != 1):
            continue
        樣 = {f[5]: 看.提過[f[5]].字.lower().rsplit(' ', 1)[0] for f in 種}
        主, 時 = (格(總)[0], min((f[2] for f in 事們), key=lambda t: int(t[1:])))
        換成 = {id(總): ['量', 總[1], 時, 主, 物, str(int(全[4]) * int(全[6]))], **{id(有[f[3]]): ['份', f[1], 時, 主, 物, 樣[f[5]], str(int(f[4]) * int(f[6]))] for f in 種}}
        if 要[0] == '量' and 要[4] in 樣:
            return (事們, 要)
        if not any((f[0] == '移轉' and f is not 總 and (格(f)[1] == 物) for f in 事們)):
            換成 = {**{id(f): [*f[:2], 時, *f[3:]] for f in 事們 if f[0] == '份' and f[3:5] == [主, 物]}, **換成}
        return ([換成.get(id(f), f) for f in 事們 if f is not 全 and (not any((f is g for g in 種)))], 要)
    return (事們, 要)

def _同一個(種: str, 全: str) -> bool:
    import 詞形
    *前, 尾 = 種.split()
    return bool(前) and 詞形.單(尾) == 詞形.單(全)

def 樣子就是那種(事們: list, 要: list, 看) -> tuple:
    份們 = [f for f in (*事們, 要) if f[0] == '份']
    種 = {看.提過[o].字.lower(): (p, o) for f in 事們 if f[0] == '加總' for p, o in 看.帳格(f) if o in 看.提過}
    主們 = {p for p, _ in 種.values()}
    if not 份們 or len(主們) != 1 or any((len(f) != 7 or f[4] not in 看.提過 or f'{f[5]} {看.提過[f[4]].字}'.lower() not in 種 or (f[3] not in (*主們, '那裡')) for f in 份們)) or any((f[0] == '量' and f[4] == g[4] for f in 事們 for g in 份們)):
        return (事們, 要)
    換 = lambda f: ['量', *f[1:3], *種[f'{f[5]} {看.提過[f[4]].字}'.lower()], f[6]] if f[0] == '份' else f
    return ([換(f) for f in 事們], 換(要))
