# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 文法部件
import 單位換算
from 事實種類 import 分不清, 攤, 拿
_物數 = {'量': (4, 5), '移轉': (5, 6), '率': (5, 6)}

def _單位(字: str):
    return next((u for w in (字, 單位換算.數後單位(字), 字.lower(), 單位換算.數後單位(字.upper())) if (u := 單位換算.單位(w))), None)

def 倍(從: str, 到: str):
    a, b = (_單位(從), _單位(到))
    return F(a.factor) / F(b.factor) if a and b and (a.dim == b.dim) else None

def 寫全(文: str) -> str:

    def 全(m):
        u = _單位(m[2])
        return f'{m[1]}{u.english[1]}' if u and u.english[1].isascii() else m[0]
    return re.sub('(\\d ?)(mL|ml|L|kg|g|mg|cm|mm|km|m|oz|lb|lbs)\\b(?!\\.\\d)', 全, 文)

def 單和質(名: str) -> tuple:
    單, _, 質 = 名.lower().partition(' of ')
    u = _單位(單)
    return (u.english[0], 質) if u and u.dim != '個數' and ('貨幣' not in u.dim) and (質 or '容器' not in 文法部件.型別(單)) else ('', '')

def 照問的(事們, 要, 提過) -> list:

    def 物們(f):
        return {h for x in map(str, 攤(f[3:])) for h in [x.split('@')[0].split('.')[-1]] if h in 提過}
    問 = next((h for h in 物們(要) if 單和質(提過[h].字)[0]), None)
    if not 問:
        return 事們
    問單, 問質 = 單和質(提過[問].字)
    同類 = {h: (n, 質) for h in {h for f in 事們 if not 拿(f[0]).不進帳 for h in 物們(f)} - {問} for 單, 質 in [單和質(提過[h].字)] if 單 and (n := 倍(單, 問單))}
    幾種 = len({問質, *(質 for _, 質 in 同類.values())} - {''})
    同 = {h: x for h, x in 同類.items() if x[1] == 問質 or 幾種 == 1}

    def 裝這個(底):
        底 = 提過[底].字.lower() if 底 in 提過 else ''
        種 = {x.字.lower().partition(' of ')[2] for x in 提過.values() if x.字.lower().startswith(底 + ' of ')} if 底 else set()
        return 種 == {問質} or (not 種 and bool(問質) and 底.startswith(問質 + ' '))
    if not 同 or any((f[0] == '率' and 同.get(h, (0, 問質))[1] != 問質 and (not 裝這個(f[4] if f[4] in 提過 or len(f) < 8 else f[7])) for f in 事們 for h in 物們(f))):
        return 事們
    出 = []
    for f in 事們:
        中 = 物們(f) & {*同}
        if not 中 or 拿(f[0]).不進帳:
            出.append(f)
            continue
        物, 數 = _物數.get(f[0], (None, None))
        try:
            if 中 != {f[物]} or any((h in str(攤([*f[3:物], *f[數 + 1:]])) for h in 中)):
                return 事們
            出.append([*f[:物], 問, *f[物 + 1:數], str(F(str(f[數])) * 同[f[物]][0]), *f[數 + 1:]])
        except (TypeError, ValueError):
            return 事們
    return 出

def 先換好(事們, 要, 看) -> list:
    出 = 照問的(事們, 要, 看.提過)
    f = 出[-1]
    物 = _物數[f[0]][0]
    乙單, 乙質 = 單和質(看.叫(f[物]))
    for 人, 問 in 看.帳格(要):
        甲單, 甲質 = 單和質(看.叫(問)) if 問 in 看.提過 else ('', '')
        if 人 not in f[3:物] or 問 == f[物] or (not 甲單) or (not 乙單):
            continue
        if 甲單 != 乙單 and (甲質 == 乙質 or not 甲質 or (not 乙質)) and (_單位(甲單).dim[:2] == _單位(乙單).dim[:2]) and (not 倍(乙單, 甲單)):
            raise 分不清(f'{看.叫(問)} 和 {看.叫(f[物])} 單位不同，還不會換')
        if bool(甲質) != bool(乙質) and 倍(乙單, 甲單):
            raise 分不清(f'{看.叫(f[物])} 是哪一種，沒說')
    return 出

def 換(事們, 要, 看):
    if (出 := 照問的(事們, 要, 看.提過)) is not 事們:
        新 = {f[1]: f for f in 出}
        看.出 = [新.get(f[1], f) for f in 看.出]
    return 出
