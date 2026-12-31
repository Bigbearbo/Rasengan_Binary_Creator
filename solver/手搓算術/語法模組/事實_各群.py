# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 詞形
from 事實種類 import 分不清, 題目沒說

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

def 只說了一個(那個: str, 帳) -> str:
    import 同名
    名 = lambda h: 同名.底名(帳.提過[h].字) if h in 帳.提過 else ''
    群 = 名(那個)
    if not 群 or 帳.提過[那個].多 or 帳.提過[那個].類 == '人':
        return ''
    一群 = [f for f in 帳.事實 if f[0] == '量' and f[4] in 帳.提過 and (f[4] != 那個) and 帳.提過[f[4]].多 and (名(f[4]) == 群) and ((_數(f[5]) or 0) > 1)]
    裝的 = [帳.填.get(f[3], f[3]) if f[0] == '量' else f[4] for f in 帳.事實 if f[0] in ('量', '率') and 'x' not in map(str, f)]
    return 群 if 一群 and [h for h in 裝的 if 名(h) == 群] == [那個] else ''

def _都一樣多(率們: list, 碰: list, 有群的: list, 是一個):
    if len(率們) != 1 or ['性質', '一樣多'] not in 率們[0] or _數(率們[0][6]) is not None or (len(有群的) != 1):
        return None
    說 = {_數(f[5]) for f in 碰 if f[0] in ('量', '裝載') and 是一個(f[3])}
    幾 = _數(有群的[0][5])
    return str(幾 * 說.pop()) if len(說) == 1 and None not in 說 and 幾 else None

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
    裝著 = {(句(f), f[3], f[4], str(f[5])) for f in 事 if f[0] == '裝載' and f[3] != '外'}
    碰 = [f for f in 事 if 物們 & {str(x) for x in f[3:]} and (not (f[0] == '率' and (句(f), f[3], f[5], str(f[6])) in 裝著))]
    是這些 = lambda f: f[0] in ('量', '率') or (f[0] == '裝載' and (句(f), f[3], f[4], str(f[5])) in 裝著)
    別的, 碰 = ([f for f in 碰 if not 是這些(f)], [f for f in 碰 if 是這些(f)])
    率們 = [f for f in 碰 if f[0] == '率' and f[5] in 物們 and (f[4] in 看.提過)]
    if not 率們 or len({名(f[4]) for f in 率們}) != 1:
        return None
    群 = 名(率們[0][4])
    寫明 = [字 for 格, _, 字 in 看.文們(要) if 格 in ('主', '在')]
    主 = lambda g: 看.帳.填.get(g[3], g[3])
    有群的 = [g for g in 事 if g[0] == '量' and 名(g[4]) == 群]
    他的 = 要[3] in 看.提過 and 看.提過[要[3]].類 == '人' and all((主(g) in (要[3], '那裡') or 主(g).startswith('空') for g in 有群的)) and any((主(g) == 要[3] and 句(g) not in {句(f) for f in 率們} for g in 有群的))
    都裝那裡 = 要[3] == '那裡' and all((詞形.單(字.split()[-1].lower()) == 群.split()[-1] != 字.split()[-1].lower() for 字 in 寫明))
    整座 = 要[3] != '那裡' and 要[3] in 看.提過 and (看.提過[要[3]].類 != '人') and all((主(g) in (要[3], '那裡') or 主(g).startswith('空') for g in 有群的)) and (座的 := [g for g in 事 if 主(g) == 要[3] or 要[3] in g[4:6]]) and all((g[0] == '量' and 名(g[4]) == 群 and (主(g) == 要[3]) for g in 座的))
    if 寫明 and (not 他的) and (not 都裝那裡) and (not 整座) and (要[3] not in 看.提過 or not 看.提過[要[3]].多 or 名(要[3]) != 群):
        return None
    if (同 := _都一樣多(率們, 碰, 有群的, 是一個)) is not None:
        return 同
    們, 有數的句 = ([], set())
    for f in 率們:
        幾 = [_數(g[5]) for g in 事 if g[0] == '量' and g[4] == f[4] and (句(g) == 句(f))]
        if len(幾) != 1 or 幾[0] is None or _數(f[6]) is None:
            return None
        們.append((幾[0], _數(f[6])))
        有數的句.add(句(f))
    for f in 碰:
        if f[0] in ('量', '裝載'):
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
    號 = lambda f: int(句(f)[1:])
    if len({k for _, k in 們}) > 1 and any((f[0] == '移轉' and 名(f[5]) == 群 and (號(f) > max(map(號, 碰))) for f in 事)):
        raise 分不清(題目沒說(f'{群} 裡的不一樣多，後來拿走或多出來的是哪一個，沒說'))
    式 = ' + '.join((f'{n} * {k}' for n, k in 們))
    if not 別的:
        return f'({式})'
    if len(們) < 2:
        return None
    那些 = {'那裡', *(h for h in 看.提過 if 名(h) == 群)}
    填 = lambda h: 看.帳.填.get(h, h)
    對 = {f[1]: 1 if 填(f[4]) in 那些 else -1 if 填(f[3]) in 那些 or f[4] == '外' else 0 for f in 別的 if f[0] == '移轉' and _數(f[6]) is not None}
    if len(對) < len(別的) or 0 in 對.values() or (not {'剩下', '現在'} & {*看.問法} and 看.說的時候(要) not in ('現在', '沒做')):
        raise 分不清(f'每個 {群} 裡的不一樣多，後來又動過，還不會接著算')
    後來 = ' '.join((('+ ' if 對[f[1]] > 0 else '- ') + str(f[6]) for f in 別的))
    return f'({式} {後來})'
