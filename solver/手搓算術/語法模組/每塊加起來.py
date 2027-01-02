# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 同名
from 事實種類 import 分不清, 題目沒說
_一段段 = {'part', 'section', 'segment', 'piece', 'portion'}
_鋪的 = {'tile', 'square', 'stone', 'brick', 'slab', 'paver', 'panel'}

def _幾排(全: list, 塊: str, 頭):
    for f in 全:
        底 = f[7] if f[0] == '率' and len(f) > 7 else f[4] if f[0] == '率' else None
        if 底 and str(f[6]).isdigit() and (頭(f[5]) == 塊) and (len((排 := [g for g in 全 if g[0] == '量' and g[4] == 底 and str(g[5]).isdigit()])) == 1):
            return [*排[0][:4], f[5], str(int(排[0][5]) * int(f[6]))]
    return None

def 說長度的率(f: list, 看) -> list:
    import 換成問的單位
    底 = f[7] if len(f) > 7 else f[4]
    字 = 看.叫(f[5]).lower() if f[5] in 看.提過 else ''
    if 底 not in 看.提過 or not (換成問的單位.倍(字, 'meter') or 換成問的單位.倍(字, 'inch')) or (not {'each', 'every'} & {w.lower() for 格, _, w in 看.文們(f) if 格 == '依'}):
        return []
    return [['尺寸', *f[1:3], 底, '長', next((w for 格, _, w in 看.文們(f) if 格 == '物')), f[6]]]

def 是重量(字: str) -> bool:
    import 換成問的單位
    return bool(換成問的單位.倍(字, 'pound') or 換成問的單位.倍(字, 'gram'))

def 重量合起來(要: list, 全: list, 看):
    if 要[0] != '率' or '合起來' not in 看.角色(要) or 要[4] not in 看.提過 or (要[5] not in 看.提過) or (not 是重量(看.叫(要[5]))):
        return None
    字 = lambda 號: 看.叫(號).lower().split()[-1]
    重 = {f[3]: str(f[5]) for f in 全 if f[0] == '量' and f[4] == 要[5] and (f[3] in 看.提過) and re.fullmatch('[\\d./]+', str(f[5]))}
    中 = {h: v for h, v in 重.items() if 字(h) == 字(要[4]) or 字(要[4]) == 'thing' or 看.算是(要[4], h)}
    說幾個 = [str(f[5]) for f in [*全, *看.同問] if f[0] == '量' and f[4] in 看.提過 and (字(f[4]) == 字(要[4])) and re.fullmatch('\\d+', str(f[5]))]
    if len(中) < 2 or any((n != str(len(中)) for n in 說幾個)) or any((f[0] not in ('量', '率', '做') for f in 全)):
        return None
    return (' + '.join(中.values()), '')

def 正方形的邊(全: list, 看) -> list:
    頭 = lambda 號: 看.叫(號).lower().split()[-1] if 號 in 看.提過 else ''
    有 = [f for f in 全 if f[0] == '量' and 頭(f[4]) == 'side' and (頭(f[3]) == 'square')]
    邊 = [f for f in 全 if f[0] == '尺寸' and 頭(f[3]) == 'side' and (f[4] == '長')]
    if len(有) != 1 or len(邊) != 1 or str(有[0][5]) != '4':
        return 全
    新 = [*邊[0][:3], 有[0][3], '邊', *邊[0][5:]]
    看.抄來源(邊[0], 新, 看.角色(邊[0]))
    return [新 if f is 邊[0] else f for f in 全 if f is not 有[0]]

def _單數的(單位: str) -> str:
    import 詞形
    *前, 頭 = 單位.split('_')
    return '_'.join([*前, 詞形.幹(頭) or 頭])

def _問句說到(看) -> set:
    import 接基本行
    import 螺旋語 as 語
    return {d['原形'].lower() for 問 in 語.取欄(看.帳.行們, '問法') for d in 語.取欄(接基本行.基本行(問['原問句']), '詞')}

def 寫成整塊(要: list, 全: list, 看) -> tuple:
    哪種 = '長' if 要[4] == '實長' and (not any((f[4] == '圖長' for f in 全 if f[0] == '尺寸'))) else 要[4]
    用 = 哪種 == '用量'
    別的 = [f for f in 全 if f[0] == '率' and 看.提過 and (len(f) > 6) and 用 and (not 說長度的率(f, 看))]
    全 = [f for f in 全 if not any((f is g for g in 別的))]
    if 要[0] != '尺寸' or 哪種 not in ('長', '高', '面積', '周長', '用量') or any((f[0] not in ('尺寸', '量', '做', '率') for f in 全)):
        return (要, 全 + 別的)
    原 = (要, 全 + 別的)
    合, 頭 = ('合計' in 看.帳.問法, lambda 號: 同名.底名(看.叫(號)).split()[-1].lower() if 號 in 看.提過 else '')
    寸 = [f for f in 全 if f[0] == '尺寸'] or [x for f in 全 if f[0] == '率' for x in 說長度的率(f, 看)]
    if not 寸 or any((f[3] not in 看.提過 or not re.fullmatch('[\\d./]+', str(f[6])) for f in 寸)) or len({頭(f[3]) for f in 寸}) != 1 or (len({_單數的(f[5]) for f in 寸}) != 1) or (not 用 and _單數的(要[5]) not in ('沒寫', _單數的(寸[0][5]))):
        return 原
    塊 = 頭(寸[0][3])
    幾 = [f for f in 全 if f[0] == '量' and f[4] in 看.提過 and (頭(f[4]) == 塊) and re.fullmatch('\\d+', str(f[5]))]
    if not 幾 and (排 := _幾排(全, 塊, 頭)):
        幾 = [排]
        全 = [f for f in 全 if f[0] != '率']
    if len(幾) > 1 or any((f[0] == '率' and 頭(f[4]) != 塊 for f in 全 if len(f) > 4 and f[4] in 看.提過)):
        return 原
    整 = 幾[0][3] if 幾 else None
    問的頭 = 頭(要[3].split('+')[0])
    問整 = 整 is not None and (塊 not in _問句說到(看) if 用 else 要[3] == 整 or (塊 == 'side' and 哪種 == '周長' and (問的頭 == 'side')))
    寫了誰 = any((格 == '主' for 格, _, _ in 看.文們(要)))
    主 = 整 if 問整 else 要[3]
    if len(寸) > 1:
        if not 合 and (not (問整 and 塊 in _一段段 and (用 or 哪種 == '長'))) or (寫了誰 and (not 問整) and (問的頭 != 塊)) or len({f[4] for f in 寸}) != 1 or (not 用 and 寸[0][4] != 哪種) or (len({f[3] for f in 寸}) != len(寸)) or (not 幾 and (not all(({*看.叫(f[3]).lower().split()} & {*同名.第幾, 'another', 'other', 'one'} for f in 寸)))):
            return 原
        if 幾 and int(幾[0][5]) != len(寸):
            raise 分不清(題目沒說(f'有 {幾[0][5]} 個 {塊}，只說了 {len(寸)} 個多大'))
        整塊 = [主, 寸[0][4], str(sum((F(str(f[6])) for f in 寸)))]
    else:
        每 = any((字.lower() in ('each', 'every', 'all') for 格, _, 字 in 看.文們(寸[0]) if 格 == '依'))
        成 = '周長' if 塊 == 'side' else 寸[0][4]
        if not 幾 or not 每 or (not 用 and 哪種 != 成) or (塊 == 'side' and 寸[0][4] != '長'):
            return 原
        if not (塊 == 'side' and 問整 or (塊 != 'side' and (合 and 問的頭 == 塊 or (問整 and 塊 in _一段段) or (問整 and 成 == '面積' and (塊 in _鋪的))))):
            return 原
        整塊 = [主, 成, str(int(幾[0][5]) * F(str(寸[0][6])))]
        看.記下(f'{塊} 有 {幾[0][5]} 個', f'算進去 {幾[0][1]}：每一個都一樣大')
    新 = ['尺寸', *寸[0][1:3], *整塊[:2], max((f[5] for f in 寸), key=lambda u: u != _單數的(u)), 整塊[2]]
    看.抄來源(幾[0] if 問整 and 幾[0][1] in 看.源們 else 要, 新, 看.角色(寸[0]))
    return ([*要[:3], 主, *([哪種] if not 用 else [要[4]]), *要[5:]], [新, *別的])
