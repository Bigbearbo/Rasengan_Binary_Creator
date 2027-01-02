# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 詞形
from 大類小類 import 是一種
from 基本.查 import 動作類, 用處的字
_數 = re.compile('\\d+(?:[./]\\d+)?')
_到了 = ('there', 'home')

def _那件(角: str) -> str:
    事們 = [r[1:].split('_')[-1].lower() for r in 角.split('·') if r[:1] == '事' and len(r) > 1]
    return 事們[0] if len(事們) == 1 else ''

def _多大(件: str, 種: str, 看, 單位, 大類=False) -> list:

    def 是它(h):
        if h not in 看.提過:
            return False
        名 = 看.叫(h).lower().split()[-1]
        return 件 == 'it' and 看.提過[h].類 not in ('人', '一群人') or 詞形.幹(名) in (件, 詞形.幹(件)) or (大類 and 是一種(名, 件))
    出 = []
    for g in (看.換(g, 看.帳.填) for g in 看.帳.事實):
        if 'x' in map(str, g):
            continue
        if g[0] in ('量', '裝載') and 是它(g[3]) and (g[4] in 看.提過):
            字, 值 = (看.叫(g[4]).split(' of ')[0], g[5])
        elif g[0] == '尺寸' and 是它(g[3]):
            字, 值 = (g[5], g[6] if g[4] == '長' else '還有寬')
            if g[4] != '長' and 單位(字)[0] == 種:
                return []
        elif g[0] == '離' and (件 in _到了 or 是它(g[3]) or 是它(g[4])):
            字, 值 = (g[5], g[6])
        else:
            continue
        if 單位(字)[0] == 種 and _數.fullmatch(str(值)):
            出.append((g, 字.replace(' ', '·'), F(str(值))))
    return 出 or (_多大(件, 種, 看, 單位, True) if not 大類 else [])

def 速度是(事們: list, 要: list, 看) -> list:
    from .行成事實 import 是快慢的字
    率們 = [g for g in 事們 if g[0] == '做率']
    if len(率們) != 1 or 要[0] not in ('做量', '做率') or 率們[0][3] not in 看.提過 or (not 是快慢的字(看.叫(率們[0][3]).lower().split()[-1])):
        return 事們
    return [[*g[:3], *要[3:5], *g[5:]] if g is 率們[0] else g for g in 事們]

def 補(事們: list, 要: list, 看, 單位) -> tuple:
    for f in [*事們, 要]:
        if f[0] != '做量' or 單位(f[5])[0] != '時':
            continue
        件, 一件 = (_那件(看.角色(f)), [])
        if not 件:
            一件 = [g for g in 事們 if g[0] == '做量' and g[1].split('.')[0] == f[1].split('.')[0] and (g[3:5] == f[3:5]) and (str(g[6]) == '1') and (單位(g[5])[0] not in ('長', '時'))]
            件 = 詞形.幹(一件[0][5].lower()) if len(一件) == 1 else ''
        目標們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '目標' and g[3] == f[3] and (g[4] in 看.提過) and _數.fullmatch(str(g[5]))] if not 件 and f is 要 and (詞形.動詞原形(f[4].split('·')[0].lower()) in 用處的字('做完')) else []
        if not 件 and f is 要 and (詞形.動詞原形(f[4].split('·')[0].lower()) in 用處的字('做完')):
            件 = 'it'
        if not 件:
            continue
        率們 = [g for g in [*事們, 要] if g[0] == '做率' and 單位(g[5])[0] != '時' and (單位(g[6])[0] == '時') and (g[3] == f[3] or '無' in (g[3], f[3]))]
        照的 = 率們 or (f is 要 and [g for g in 事們 if g[0] == '做量' and 單位(g[5])[0] != '時' and (g[3] == f[3])])
        種們 = {單位(g[5])[0] for g in 照的 or ()}
        if len(種們) != 1 or len({g[3] for g in 照的} - {'無'}) > 1 or 種們 == {件}:
            continue
        種, 率 = (種們.pop(), 照的[0])
        做過 = [g for g in 事們 if g[0] == '做量' and 單位(g[5])[0] == 種 and (g[3] in (f[3], 率[3]))]
        大 = [(g, 看.叫(g[4]).split(' of ')[0].replace(' ', '·'), F(str(g[5]))) for g in 目標們 if 單位(看.叫(g[4]).split(' of ')[0])[0] == 種] or _多大(件, 種, 看, 單位)
        if len(大) != 1 or not _說的是同一種做(f[4], 率[4], 件):
            continue
        筆, 字, 值 = 大[0]
        if 率們 and 做過:
            if 詞形.動詞原形(f[4].lower()) not in 用處的字('做完') or not all((_數.fullmatch(str(g[6])) and _單一樣(g[5], 字, 單位) for g in 做過)) or 值 <= (了 := sum((F(str(g[6])) for g in 做過))):
                continue
            事們, 值 = ([g for g in 事們 if g not in 做過], 值 - 了)
        g = ['做量', f'{筆[1]}整件', f[2], 率[3], 率[4], 字, str(值)]
        事 = [r for r in 看.角色(f).split('·') if r[:1] == '事']
        看.抄來源(筆, g, '·'.join(['走' if 種 == '長' else '做', *(事 if 率們 else ())]))
        看.整件用了 = {*getattr(看, '整件用了', ()), 筆[1]}
        if not 率們:
            看.抄來源(要, 要, '·'.join((r for r in 看.角色(要).split('·') if r not in 事)))
            看.同問 = [*(x for x in 看.同問 if x[1] != g[1]), g]
            return (list(事們), [*要[:4], 率[4], *要[5:]])
        事們 = [x for x in 事們 if x not in 一件]
        做 = [*f[:3], 率[3], 率[4], *f[5:]]
        return ([*(做 if x is f else x for x in 事們), g], 做 if f is 要 else 要)
    return (事們, 要)

def 說過多大(要: list, 同問: list, 表上: list, 看, 單位) -> list:
    種們 = {單位(g[5])[0] for g in 表上 if g[0] in ('做量', '做率') and '整件' not in 看.角色(g).split('·')} - {'時'}
    出 = []
    for f in 同問:
        件 = 詞形.幹(str(f[5]).split('·')[-1].lower()) if f[0] == '做量' and '整件' in 看.角色(f).split('·') else ''
        if 件 and any((_多大(件, 種, 看, 單位) for 種 in 種們)):
            看.抄來源(要, 要, f'{看.角色(要)}·事{件}')
        else:
            出.append(f)
    return 出

def 用得上(事們: list, 要: list, 看, 單位) -> bool:
    們 = 速度是(事們, 要, 看)
    return 要[0] == '做量' and 補(們, 要, 看, 單位)[0] is not 們

def _單一樣(甲: str, 乙: str, 單位) -> bool:
    return 單位(甲) == 單位(乙)

def _說的是同一種做(動: str, 率動: str, 件: str) -> bool:
    from 事實_做量 import 同動作
    動 = 動.split('·')[0].lower()
    原 = 詞形.動詞原形(動) or 動
    return 同動作({動}, {率動.split('·')[0].lower()}) or 件 in _到了 or 原 in 用處的字('做完') or any(({動作類(原), 動作類(詞形.動詞原形(率動.lower()) or 率動)} <= 們 for 們 in ({'做出', '放'}, {'移動'})))
