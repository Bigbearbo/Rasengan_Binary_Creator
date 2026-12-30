# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F

def _數(v):
    return F(str(v)) if re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(v)) else None

def _頭(號: str, 看) -> str:
    import 詞形
    if 號 not in 看.提過:
        return ''
    字 = 看.叫(號).lower().partition(' of ')[0].split()[-1]
    return 詞形.幹(字) or 字

def _量杯() -> list:
    import 問句還原
    return 問句還原.量杯()

def _單和質(號: str, 看) -> tuple:
    from 事實_進出 import 是容量
    from 換成問的單位 import 單和質
    名 = 看.叫(號) if 號 in 看.提過 else ''
    單, 質 = 單和質(名) if 名 else ('', '')
    頭 = _頭(號, 看)
    return (單, 質) if 單 else (頭, 名.lower().partition(' of ')[2]) if 頭 and (是容量(頭) or 頭 in _量杯()) else ('', '')

def _列的單位(f: list, 看) -> tuple:
    單 = _單和質(f[4] if f[0] in ('裝載', '量') else f[5], 看)
    if 單[0] or f[1] not in 看.源們:
        return 單
    字 = next((w.lower() for 格, _, w in 看.文們(f) if 格 == '物'), '')
    頭, _, 質 = 字.partition(' of ')
    import 詞形
    頭 = 詞形.幹(頭.split()[-1]) if 頭 else ''
    return (頭, 質) if 質 and 頭 in _量杯() else ('', '')

def _第幾句(f: list) -> int:
    return int(re.match('\\D*(\\d+)', f[1])[1])

def _有多少(桶: str, 全: list, 看, 分的時候: int) -> tuple | None:
    是 = lambda h: h == 桶 or (h in 看.提過 and _頭(h, 看) == _頭(桶, 看))
    限 = [f for f in 全 if f[0] == '率' and 是(f[3]) and (['性質', '上限'] in f) and (_數(f[6]) is not None)]
    裝 = [f for f in 全 if f[0] == '裝載' and 是(f[3]) and (_數(f[5]) is not None)]
    裝 = [f for f in 裝 if f[4] == '外'] or 裝
    量 = [f for f in 全 if f[0] == '量' and 是(f[3]) and (_數(f[5]) is not None)]
    每 = [f for f in 全 if f[0] == '率' and 是(f[4]) and (_數(f[6]) is not None)]
    if 量:
        有 = [(_數(f[5]), f) for f in 量]
    elif 裝:
        有 = [(_數(f[5]) * (_數(限[0][6]) if f[4] == '外' else 1), 限[0] if f[4] == '外' else f) for f in 裝 if f[4] != '外' or len(限) == 1]
    else:
        有 = [(_數(f[6]), f) for f in 每]
    if len(有) != 1:
        return None
    多, 單 = (有[0][0], _列的單位(有[0][1], 看))
    for g in 全:
        if g[0] in ('做流', '變價', '換') and any((是(x) for x in g[3:8] if isinstance(x, str))):
            return None
        if g[0] not in ('移轉', '取分'):
            continue
        碰 = any((是(x) for x in g[3:5]))
        同單 = _列的單位(g, 看)[0] == 單[0]
        if not 碰 and (not 同單):
            continue
        if _第幾句(g) >= 分的時候 or g[0] != '移轉' or _數(g[6]) is None or (not 同單) or (not 碰 and (g[3] in 看.提過 and g[3] != '那裡' or g[3] == '外' or g[4] != '外')):
            return None
        多 += _數(g[6]) * (1 if 是(g[4]) else -1)
    return (多, 單) if 多 >= 0 else None

def 算(要: list, 看) -> tuple | None:
    import 單位換算
    from 概念.每一個裡面 import 字表
    if 要[0] != '率' or 要[6] != 'x' or 要[4] not in 看.提過 or (not (問 := _單和質(要[5], 看))[0]):
        return None
    全 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if 'x' not in map(str, f)]
    平 = [f for f in 全 if f[0] == '率' and _頭(f[4], 看) == _頭(要[4], 看) and (_數(f[6]) is None) and any((格 == '依' and w.lower() in 字表['均分'] for 格, _, w in 看.文們(f)))]
    if len(平) != 1:
        return None
    裝著的 = {f[3] for f in 全 if f[0] in ('裝載', '量') and f[3] in 看.提過 and (f[3] not in ('外', '那裡')) and (_數(f[5]) is not None) and (f[4] == '外' or _列的單位(f, 看)[0])} | {f[4] for f in 全 if f[0] == '率' and f[4] != '外' and (_數(f[6]) is not None) and _列的單位(f, 看)[0]}
    桶 = 平[0][5]
    if _頭(桶, 看) not in {_頭(x, 看) for x in 裝著的}:
        if len({_頭(x, 看) for x in 裝著的}) != 1:
            return None
        分的 = 看.叫(桶).lower() if 桶 in 看.提過 and 看.提過[桶].類 != '容器' and (not _單和質(桶, 看)[0]) else ''
        桶 = next(iter(裝著的))
    else:
        分的 = ''
    句 = 平[0][1].split('.')[0]
    幾 = [_數(g[5]) for g in 全 if g[0] == '量' and g[4] == 平[0][4] and (g[1].split('.')[0] == 句)]
    if len(幾) != 1 or not 幾[0] or (not (有 := _有多少(桶, 全, 看, _第幾句(平[0])))):
        return None
    多, 單 = 有
    題單, 題質 = 單
    質們 = {x for x in (題質, 問[1], 分的, *(看.叫(x).lower().partition(' of ')[2] for x in 裝著的)) if x}
    if not 題單 or len(質們) > 1:
        return None
    倍 = F(1) if 題單 == 問[0] else 單位換算.倍(題單, 問[0])
    if not 倍 or (not 質們 and 題單 == 'cup' and ((多 * 倍 / 幾[0]).denominator != 1)):
        return None
    return (f'({多 * 倍}) / ({幾[0]})', '')
