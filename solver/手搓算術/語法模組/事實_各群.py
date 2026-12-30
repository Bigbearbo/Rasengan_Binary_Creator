# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F

def _數(x) -> F | None:
    return F(str(x)) if re.fullmatch('\\d+(?:[./]\\d+)?', str(x)) else None

def _空的幾個(看, 群: str, 事: list) -> F:
    import 螺旋語 as 語
    from 接基本行 import 基本行
    import 同名
    是這群 = lambda h: (h := 看.帳.填.get(h, h)) in 看.提過 and 同名.底名(看.叫(h)) == 群
    倒 = sum((_數(f[5]) or F(0) for f in 事 if f[0] == '裝載' and f[3] == '外' and 是這群(f[4])), F(0))
    倒 += sum((_數(f[6]) or F(0) for f in 事 if f[0] == '份' and len(f) > 6 and 是這群(f[4]) and (str(f[5]).strip('"').lower() == 'empty')), F(0))
    if 倒:
        return 倒
    出 = F(0)
    for d in 語.取欄(看.帳.行們, '丟'):
        底 = list(基本行(d['丟的']))
        物們 = {x['原形'] for x in 語.取欄(底, '詞')}
        if (not 物們 or 群.split()[-1] in 物們) and any((x['原形'] == 'empty' for x in 語.取欄(底, '字'))):
            出 += sum((F(n['值']) for n in 語.取欄(底, '數') if n['值'].isdigit()), F(0))
    return 出

def 合(要, 看):
    import 同名
    if 要[0] != '量' or str(要[-1]) != 'x' or len(要) != 6 or (要[4] not in 看.提過):
        return None
    物 = 要[4]
    名 = lambda h: 同名.底名(看.叫(h)) if h in 看.提過 else ''
    句 = lambda f: f[1].split('.')[0]
    是一個 = lambda h: h in 看.提過 and (名(h) == 群 or (名(h).split()[-1:] == [群.split()[-1]] and (not 看.提過[h].多)))
    事 = [f for f in 看.帳.事實 if f[1] != 要[1] and f[0] not in ('源', '早於') and ('x' not in map(str, f[3:]))]
    有物的句 = {句(f) for f in 事 if f[0] == '率' and f[5] == 物}
    物們 = {物, *(f[5] for f in 事 if f[0] == '率' and f[5] in 看.提過 and 看.叫(f[5]).lower().endswith(' ' + 看.叫(物).lower()) and (句(f) not in 有物的句))}
    碰 = [f for f in 事 if 物們 & {str(x) for x in f[3:]}]
    if any((f[0] not in ('量', '率') for f in 碰)):
        return None
    率們 = [f for f in 碰 if f[0] == '率' and f[5] in 物們 and (f[4] in 看.提過)]
    if not 率們 or len({名(f[4]) for f in 率們}) != 1:
        return None
    群 = 名(率們[0][4])
    寫明 = [字 for 格, _, 字 in 看.文們(要) if 格 in ('主', '在')]
    if 寫明 and (要[3] not in 看.提過 or not 看.提過[要[3]].多 or 名(要[3]) != 群):
        return None
    們, 有數的句 = ([], set())
    for f in 率們:
        幾 = [_數(g[5]) for g in 事 if g[0] == '量' and g[4] == f[4] and (句(g) == 句(f))]
        if len(幾) != 1 or 幾[0] is None or _數(f[6]) is None:
            return None
        們.append((幾[0], _數(f[6])))
        有數的句.add(句(f))
    for f in 碰:
        if f[0] == '量':
            if not 是一個(f[3]) or _數(f[5]) is None:
                return None
            們.append((F(1), _數(f[5])))
    全們 = {_數(g[5]) for g in 事 if g[0] == '量' and 名(g[4]) == 群 and (句(g) not in 有數的句)}
    if None in 全們 or len(全們) > 1:
        return None
    if 全們:
        差 = 全們.pop() - sum((n for n, _ in 們))
        別種 = any((f[0] == '份' and 名(看.帳.填.get(f[4], f[4])) == 群 and (str(f[5]).strip('"').lower() != 'empty') for f in 事 if len(f) > 6))
        if 差 < 0 or (差 and 差 != _空的幾個(看, 群, 事) and 別種) or (len(們) < 2 and (not 差)):
            return None
    elif len(們) < 2:
        return None
    return '(' + ' + '.join((f'{n} * {k}' for n, k in 們)) + ')'
