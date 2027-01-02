# -*- coding: utf-8 -*-
from fractions import Fraction as F

def _說的(全, 號, 性):
    們 = [f for f in 全 if f[0] == '尺寸' and f[3:5] == [號, 性] and ('x' not in f)]
    return 們[0] if len(們) == 1 else None

def _毫米(f, 尺) -> F:
    u = 尺._單位(f[5])[1]
    if u[3] != 1:
        raise 尺.不接('該是長度的地方不是長度')
    return F(str(f[6])) * F(u[1])

def _交(值, 冪, 要, 長的, 尺):
    單 = 要[5] if 要[5] != '沒寫' else {2: 'square_', 3: 'cubic_'}[冪] + 長的[5]
    u = 尺._單位(單)[1]
    if u[3] != 冪:
        raise 尺.不接('問的單位跟問的東西對不上')
    return 值 / F(u[1]) ** 冪

def _箱面(自, 號, 尺, 少幾個底):
    長, 寬, 高 = (_毫米(_說的(自, 號, x), 尺) for x in ('長', '寬', '高'))
    return 2 * (長 * 寬 + 長 * 高 + 寬 * 高) - 少幾個底 * 長 * 寬

def 算(要, 全, 看, 尺):
    if 要[0] != '尺寸' or 要[3] not in 看.提過 or 要[4] not in ('體積', '表面積', '面積', '周長', '塗面積', '沒蓋面積'):
        return None
    號, 性 = 要[3:5]
    if 性 == '周長' and {*尺._全名(看, 號, 要).split()} & {*尺.法._詞['拼出來的']['半圓']}:
        raise 尺.不接('半圓的周長還不會算')
    量過 = {f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過}
    if 號 not in 量過 and len(量過) == 1 and (尺._頭(看, 號, 要) == 尺._頭(看, *量過)):
        號 = next(iter(量過))
    自 = [f for f in 全 if f[0] == '尺寸' and f[3] == 號]
    π = [f for f in 全 if f[0] == '尺寸' and f[3] == '圓周率']
    if len(自) + len(π) != len(全):
        return None
    字們 = {w for f in [*自, 要] for w in 尺._全名(看, 號, f).split()}
    徑 = _說的(自, 號, '半徑') or _說的(自, 號, '直徑')
    表 = 尺.法._詞['拼出來的']
    高 = _說的(自, 號, '高')
    種 = next((k for k in ('圓錐', '圓柱', '半圓', '半球', '球') if 字們 & {*表[k]}), '')
    if 徑 and (性 == '體積' and 種 in ('圓錐', '圓柱') and 高 and (len(自) == 2) or (性 == '體積' and 種 in ('球', '半球') and (len(自) == 1)) or (性 == '面積' and 種 == '半圓' and (len(自) == 1))):
        if len(π) != 1:
            raise 尺.不接('圓周率用多少沒說')
        圓 = F(str(π[0][6])) * (_毫米(徑, 尺) / (2 if 徑[4] == '直徑' else 1)) ** 2
        if 種 == '半圓':
            看.各份 = [*getattr(看, '各份', []), str(_交(圓, 2, 要, 徑, 尺))]
            return _交(圓 / 2, 2, 要, 徑, 尺)
        if 種 in ('球', '半球'):
            return _交(圓 * _毫米(徑, 尺) / (2 if 徑[4] == '直徑' else 1) * F(4, 3) / (2 if 種 == '半球' else 1), 3, 要, 徑, 尺)
        return _交(圓 * _毫米(高, 尺) / (3 if 種 == '圓錐' else 1), 3, 要, 徑, 尺)
    if 性 == '塗面積':
        面 = [f for f in 自 if f[4] == '幾面']
        if len(面) != 1:
            raise 尺.不接('塗了哪幾面沒說')
        不塗 = {w.lower() for 格, _, w in 看.文們(面[0]) if 格 == '依'}
        邊 = _說的(自, 號, '邊')
        if 邊 and '正方體' in {尺.法.圖形是哪種(w) for w in 尺._全名(看, 號, 面[0]).split()} | {f[4].removeprefix('形') for f in 自}:
            return _交(int(面[0][6]) * _毫米(邊, 尺) ** 2, 2, 要, 邊, 尺)
        長 = _說的(自, 號, '長')
        單 = 要[5].removeprefix('square_') if 要[5] != '沒寫' else 長 and 長[5]
        return 幾面多大(號, 單, 全, 看, 尺, int(面[0][6]), 不塗) if 長 else None
    if 性 == '沒蓋面積':
        return _交(_箱面(自, 號, 尺, 1), 2, 要, _說的(自, 號, '長'), 尺) if len(自) == 3 and all((_說的(自, 號, x) for x in ('長', '寬', '高'))) else None
    if 性 == '表面積' and 字們 & {*表['沒蓋子的']} and (len(自) == 3) and all((_說的(自, 號, x) for x in ('長', '寬', '高'))):
        return _交(_箱面(自, 號, 尺, 1), 2, 要, _說的(自, 號, '長'), 尺)
    return None

def 幾面多大(號, 單, 全, 看, 尺, 幾面, 不塗):
    自 = [f for f in 全 if f[0] == '尺寸' and f[3] == 號]
    少 = {'top', 'lid'} & 不塗 and 1 or 0
    少 += 1 if {'bottom', 'base'} & 不塗 else 0
    if 6 - 少 != 幾面 or (幾面 < 6 and (not 少)) or (not all((_說的(自, 號, x) for x in ('長', '寬', '高')))):
        raise 尺.不接('用量：是立體的，不知道貼哪幾面')
    return _箱面(自, 號, 尺, 少) / F(尺._單位(單)[1][1]) ** 2
