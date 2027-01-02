# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F

def _說的那幾段(們: list, 角: list) -> list:
    for x in 角:
        if (m := re.fullmatch('第(\\d+)到(\\d+)段', x)):
            return 們[int(m[1]) - 1:int(m[2])] if int(m[2]) <= len(們) else []
        if (m := re.fullmatch('最後(\\d+)段', x)):
            return 們[-int(m[1]):] if int(m[1]) <= len(們) else []
    return 們

def _前面平均(前: list, 誰: str, 看, 角=()):
    from 事實_做量 import _單位, 配趟
    們 = _說的那幾段([t for t in 配趟(前, 看.角色) if t.主 == 誰 and t.類 in ('走', '做')], [*角])
    長 = [f for f in 前 if f[0] == '做量' and f[3] == 誰 and (_單位(f[5])[0] != '時')]
    if len({_單位(f[5])[0] for f in 長}) != 1:
        return None
    種 = _單位(長[0][5])[0]
    數 = lambda t, 種: t.量.get(種) if isinstance(t.量.get(種), (int, F)) else None
    if len(們) == 1 and 們[0].速 and (們[0].速[0] == 種) and isinstance(們[0].速[1], (int, F)) and 長:
        return (們[0].速[1], 長[-1][5], 長[-1][4])
    if not 們 or not 長 or any((數(t, 種) is None or not 數(t, '時') for t in 們)):
        return None
    return (F(sum((數(t, 種) for t in 們))) / F(sum((數(t, '時') for t in 們))), 長[-1][5], 長[-1][4])

def 補路(事們: list, 看) -> list:
    from 事實_做量 import _單位
    出 = []
    for f in 事們:
        if f[0] == '做量' and '照平均' in 看.角色(f).split('·') and (快 := _前面平均(出, f[3], 看, 看.角色(f).split('·'))):
            f = [*f[:4], 快[2], *f[5:]]
            出 += [f, [*f[:5], 快[1], str(快[0] * F(str(f[6])) * _單位(f[5])[1] / _單位(快[1])[1])]]
        else:
            出.append(f)
    return 出

def 停在中間(趟們: list, 走: list) -> bool:
    序 = [t for t in 趟們 if t.類 not in ('起', '止')]
    return len(走) > 1 and {*(t.類 for t in 序)} == {'走', '停'} and (序[0].類 == 序[-1].類 == '走')

def 這趟的事(誰, 事們, 看):
    是別人 = lambda f: f[3] != 誰 and 誰 not in str(f[3]).split('+') and (f[3] in 看.提過) and (看.提過[f[3]].類 == '人') and (誰 not in map(str, f[4:]))
    for f in 事們:
        if f[0] in ('做量', '做率', '比做量', '鐘差', '去回') and 是別人(f):
            continue
        yield f

def 分開說的(誰: str, 事們: list, 看) -> tuple | None:
    from 事實_做量 import _單位
    from 基本.查 import 字的用處
    路, 段時, 整時 = ([], [], [])
    for f in 這趟的事(誰, 事們, 看):
        if f[0] == '做量' and 'x' not in map(str, f):
            種, 倍 = _單位(f[5])
            角 = 看.角色(f).split('·')
            多 = F(str(f[6])) * 倍
            if f[3] == 誰 and 種 == '長':
                路.append(多)
            elif 種 != '時' or 角[0] in ('停', '其中停', '連停'):
                return None
            elif f[3] == 誰:
                (整時 if {'一共', '合計'} & {*角} else 段時 if '花' in 角 else []).append(多)
                if not {'一共', '合計', '花'} & {*角}:
                    return None
            elif f[3] in 看.提過 and 看.提過[f[3]].類 != '人' and {u for 格, _, 字 in 看.文們(f) if 格 == '主' for w in 字.lower().split() for u in 字的用處(w)} & {'全部', '合起來'}:
                整時.append(多)
            else:
                return None
        elif f[0] in ('做率', '比做量', '鐘差', '去回'):
            return None
    if len(整時) == 1 and 路 and (not 段時):
        return (sum(路), 整時[0])
    return (路[0], sum(段時)) if len(路) == 1 and len(段時) > 1 and (not 整時) else None
