# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
from fractions import Fraction as F
import 詞形
件 = namedtuple('件', '句 誰 動 時 物')

def _幹(字: str) -> str:
    w = str(字).strip('"').lower().split('·')[-1]
    return 詞形.幹(w) or w

def _收(事們, 看) -> list:
    from 事實_做量 import _單位
    出 = {}
    for f in 事們:
        if f[0] == '移轉' and f[3] == '外' and (f[5] in 看.提過):
            出[f[1]] = 件(f[1].split('.')[0], f[4], 看.動詞(f), [], {_幹(看.叫(f[5])): f[6]})
        if f[0] != '做量':
            continue
        鍵 = (f[1].split('.')[0], f[3], 看.原形(str(f[4]).strip('"')))
        x = 出.setdefault(鍵, 件(*鍵, [], {}))
        種, 倍 = _單位(str(f[5]).strip('"'))
        if 種 == '時':
            x.時.append((f[6], 倍))
        else:
            x.物[_幹(f[5])] = f[6]
    return [*出.values()]

def _數(v):
    try:
        return F(str(v))
    except ValueError:
        return None

def _分(x) -> F | None:
    們 = [(_數(v), 倍) for v, 倍 in x.時]
    return sum((v * 倍 for v, 倍 in 們)) if 們 and all((v is not None for v, _ in 們)) else None

def _每個(件們, 動: str, 物: str):
    們 = {_分(x) / _數(x.物[物]) for x in 件們 if x.動 == 動 and [*x.物] == [物] and (_分(x) is not None) and _數(x.物[物])}
    return 們.pop() if len(們) == 1 else None

def _是整趟(號, 看, f=None, 一段=False) -> bool:
    from 事實_做量 import 是一趟
    from 基本.查 import 字的用處
    if 號 not in 看.提過 or 看.提過[號].類 == '人':
        return False
    寫的 = next((字 for 格, _, 字 in 看.文們(f) if 格 == '主'), '') if f else ''
    字們 = f'{寫的} {看.叫(號)}'.lower().split()
    全 = any(({'全部', '合起來'} & {*字的用處(w)} for w in 字們[:-1]))
    return 是一趟(字們[-1]) and 全 != 一段

def 算(要, 事們, 看) -> tuple | None:
    from 事實_做量 import _單位
    from 基本.查 import 用處的字
    if 要[0] != '做量' or 'x' != str(要[6]):
        return None
    if '剩下' in 看.問法 and _單位(str(要[5]))[0] == '時':
        return _還剩多久(要, 事們)
    if (份 := [看.換(f, 看.帳.填) for f in 看.帳.事實 if f[0] == '份' and 'x' not in map(str, f)]):
        return _做其中幾成(要, 事們, 份, 看)
    if any((f[0] not in ('做量', '量', '做', '移轉') or (f[0] == '移轉' and (f[3] != '外' or f[5] not in 看.提過)) for f in 事們)):
        return None
    件們 = [x for x in _收([f for f in 事們 if 'x' not in map(str, f)], 看)]
    問 = _收([要, *看.同問], 看)
    if len(問) != 1 or not any((_分(x) is not None for x in 件們)):
        return None
    if '+' in str(要[3]) and '合計' in 看.角色(要).split('·') and (len({x.誰 for x in 件們}) > 1):
        return None
    問, 種倍 = (問[0], _單位(str(要[5]).strip('"')))
    花字 = 用處的字('花時間的動作') | 用處的字('花掉時間的動作')
    角 = 看.角色(要).split('·')
    if 種倍[0] != '時':
        return _能做幾個(要, 問, 件們)
    倍 = 種倍[1]
    if 問.物:
        本身 = {_幹(看.叫(x.誰)): x for x in 件們 if x.誰 in 看.提過 and (not x.物) and (_分(x) is not None) and (x.動 in 花字)}
        if 問.動 in 花字 and len(問.物) == 1 and (數 := _數((個 := [*問.物.values()][0]))):
            物 = [*問.物][0]
            if len(本身) == len(件們) == 數 > 1 and all((k.split()[-1] == 物 for k in 本身)):
                return ('(' + ' + '.join((f'({_分(x)})' for x in 本身.values())) + f') / ({倍})', '')
            if 物 in 本身 and sum((k.split()[-1] == 物 for k in 本身)) == 1:
                return (f'{個} * ({_分(本身[物])}) / ({倍})', '')
        一個 = {物: _每個(件們, 問.動, 物) for 物 in 問.物}
        if (len(問.物) > 1 or sum((x.動 == 問.動 for x in 件們)) > 1) and all(一個.values()) and all((_數(v) is not None for v in 問.物.values())):
            return ('(' + ' + '.join((f'({v}) * ({一個[物]})' for 物, v in 問.物.items())) + f') / ({倍})', '')
        if 問.誰 == '無' and 問.動 not in 花字 and all((x.誰 == '無' and x.物 and (x.動 != 問.動) for x in 件們)) and 件們:
            from 事實種類 import 題目沒說
            return (None, 題目沒說(f'{看.原形(str(要[4]))} 要多久，沒說'))
        return None
    if 問.動 in 花字 and _是整趟(問.誰, 看, 要) and (len(件們) > 1) and (len({x.誰 for x in 件們}) == len(件們)) and all((x.誰 != 問.誰 and x.動 in 花字 and (not x.物) and (_分(x) is not None) and _是整趟(x.誰, 看, 一段=True) for x in 件們)):
        return ('(' + ' + '.join((f'({_分(x)})' for x in 件們)) + f') / ({倍})', '')
    自己 = [x for x in 件們 if x.誰 == 問.誰 and (not x.物) and (x.動 in 花字) and (_分(x) is not None)]
    if 問.動 == 'be' and len(自己) == 1 and 看.提過.get(問.誰) and (看.提過[問.誰].類 != '人'):
        return (f'({_分(自己[0])}) / ({倍})', '')
    if 問.動 == 'be' and len(件們) > 1 and all((x.誰 == 問.誰 and x.動 != 'be' for x in 件們)):
        return (None, '那段時間在做哪幾件事，還不會看')
    if 問.動 in 花字 and 問.誰 in 看.提過 and (看.提過[問.誰].類 == '人') and ('合計' not in 角):
        他的 = [x for x in 件們 if x.誰 == 問.誰 and (not (x.時 and [*map(_數, x.物.values())] == [1] and any((y.誰 == x.誰 and (not y.時) and (y.動 == x.動) and ([*y.物] == [*x.物]) for y in 件們))))]
        一個 = [(v, _每個(件們, x.動, 物)) for x in 他的 for 物, v in x.物.items()]
        if 他的 and all((not x.時 and x.物 for x in 他的)) and all((a for _, a in 一個)):
            return ('(' + ' + '.join((f'({v}) * ({a})' for v, a in 一個)) + f') / ({倍})', '')
        return None
    那件 = 看.原形(看.叫(問.誰).split()[-1].lower()) if 問.誰 in 看.提過 else ''
    if 問.動 in 花字 and len(件們) > 1 and ({x.動 for x in 件們} == {那件}) and (len({x.誰 for x in 件們}) == 1) and all((_分(x) is not None for x in 件們)):
        return ('(' + ' + '.join((f'({_分(x)})' for x in 件們)) + f') / ({倍})', '')
    if '合計' in 角 and 問.動 in 花字 and (問.誰 == '無' or (問.誰 in 看.提過 and 看.提過[問.誰].類 != '人')) and (len(件們) > 1):
        if 問.誰 != '無' and any((x.誰 == 問.誰 for x in 件們)) and (len({x.誰 for x in 件們}) > 1):
            return None
        if all((_分(x) is not None for x in 件們)) and len({(x.動, x.誰 if x.誰 in 看.提過 and 看.提過[x.誰].類 != '人' else '', *x.物) for x in 件們}) == len(件們) and (len({x.誰 for x in 件們 if x.誰 in 看.提過 and 看.提過[x.誰].類 == '人'}) <= 1):
            return ('(' + ' + '.join((f'({_分(x)})' for x in 件們)) + f') / ({倍})', '')
    return None

def _做其中幾成(要, 事們, 份, 看) -> tuple | None:
    from 事實_做量 import _單位
    整 = [f for f in 事們 if f[0] == '做量' and _單位(f[5])[0] == '時']
    if len(整) != 1 or 整[0][3] != '無' or 要[3] == '無' or (_單位(str(要[5]))[0] != '時') or (len({f[1].split('.')[0] for f in 事們 if f[0] == '做量'}) != 1) or (not 看.提過.get(要[3])) or (看.提過[要[3]].類 != '人'):
        return None
    他的 = [f for f in 份 if f[3] == 要[3]]
    別人 = [_數(f[6]) for f in 份 if f[3] != 要[3]]
    if len(他的) != 1 or len({f[4] for f in 份}) != 1:
        return (None, '只說了整件要多久，他做了多少沒接上')
    成 = _數(他的[0][6]) if str(他的[0][6]) != '其餘' else 1 - sum(別人) if 別人 and all((x is not None for x in 別人)) else None
    if 成 is None or not 0 < 成 < 1:
        return (None, '只說了整件要多久，他做了多少沒接上')
    return (f'({整[0][6]}) * ({_單位(整[0][5])[1]}) * ({成}) / ({_單位(str(要[5]))[1]})', '')

def _還剩多久(要, 事們) -> tuple | None:
    from 事實_做量 import _單位
    全 = [f for f in 事們 if f[0] == '做量' and f[3] != 要[3] and (_單位(f[5])[0] == '時')] or [f for f in 事們 if f[0] == '做量' and _單位(f[5])[0] == '時']
    用 = [f for f in 事們 if f[0] == '鐘差' and f[4] == '止' and (f[5] == '外')]
    if len(全) != 1 or len(用) != 1 or len(事們) != 2 or ((甲 := _數(全[0][6])) is None) or ((乙 := _數(用[0][7])) is None):
        return None
    甲, 乙, 倍 = (甲 * _單位(全[0][5])[1], 乙 * _單位(str(用[0][6]).strip('"'))[1], _單位(str(要[5]))[1])
    return (f'(({甲}) - ({乙})) / ({倍})', '') if 0 < 乙 < 甲 else None

def _能做幾個(要, 問, 件們) -> tuple | None:
    物 = [*問.物][0] if len(問.物) == 1 else ''
    手上 = [x for x in 件們 if x.動 == 'have' and x.誰 == 問.誰 and (not x.物) and (_分(x) is not None)]
    一個 = _每個(件們, 問.動, 物) if 物 else None
    if 問.時 or len(手上) != 1 or (not 一個) or (len(件們) != 2):
        return None
    if (_分(手上[0]) / 一個).denominator != 1:
        return (None, '時間不是剛好用完，最後那個做不做得完沒說')
    return (f'({_分(手上[0])}) / ({一個})', '')
