# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 單位換算
from 事實種類 import 分不清, 性質, 題目沒說

def 指前面(f) -> bool:
    from 基本.查 import 用處的字
    return f[0] == '份' and f[6] == 'x' and (str(f[5]).strip('"').lower() in 用處的字('指前面那個')) and (not 性質(f))

def _名(x, 看) -> str:
    return (看.叫(x) if x in 看.提過 else str(x)).lower().replace('·', ' ').replace('_', ' ')

def 換過來(f, 看):
    問的 = _名(f[4], 看)
    if 單位換算.倍(問的, 問的) is None:
        return None
    們 = {}
    for g in (看.換(g, 看.帳.填) for g in 看.帳.事實):
        if g[1] == f[1] or (g[0] == '率' and '上限' not in 性質(g)) or 'x' in map(str, g):
            continue
        數 = [x for x in g[3:] if re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(x))]
        倍 = [k for x in g[3:] if isinstance(x, str) and (k := 單位換算.倍(_名(x, 看).split(' of ')[0], 問的))]
        if len(數) == 1 and 倍:
            們[g[1].split('.')[0]] = str(F(數[0]) * F(倍[0]))
    if len(們) > 1:
        raise 分不清(題目沒說(f'前面說了 {len(們)} 個能換成 {問的} 的，指的是哪一個沒說'))
    return next(iter(們.values()), None)
