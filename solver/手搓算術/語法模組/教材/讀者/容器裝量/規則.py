# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '容器裝量'

def _幹(w: str) -> str:
    import 每句出事實 as M
    return M._幹(w.lower())

def _每容器(s: str):
    for pat in _表['句型']['每容器']:
        m = re.match(pat, s.strip(), re.I)
        if m:
            return m
    return None

def _容器句(s: str):
    return re.search(_表['句型']['容器句'], s, re.I)

def _一數(s: str):
    import 每句出事實 as M
    數們 = [x for x in M._數們(s)]
    return 數們[0] if len(數們) == 1 else None

def _對(mA, mB) -> bool:
    return _幹(mA['c']) == _幹(mB['c']) and _幹(mA['x']) == _幹(mB['x']) and (_幹(mA['c']) != _幹(mA['x']))

def _問容器(讀者, c: str) -> bool:
    句們 = getattr(讀者, '句們', None) or []
    if not 句們:
        return True
    return any((_幹(w) == _幹(c) for w in re.findall('[a-z]+', 句們[-1].lower())))

def 讀(讀者, 句號: int, 句: str):
    s = 句.strip()
    句們 = getattr(讀者, '句們', None) or []
    敘句 = range(len(句們) - 1)
    已 = getattr(讀者, '容器已讀', set())
    mB = _每容器(s)
    if mB:
        if 句號 in 已:
            return None
        for j in 敘句:
            if j > 句號:
                mA = _容器句(句們[j])
                if mA and _對(mA, mB) and _一數(句們[j]) and (not _問容器(讀者, mA['c'])):
                    讀者.容器待 = getattr(讀者, '容器待', {}) | {j: 句號}
                    return None
        return '不歸'
    mA = _容器句(s)
    if not mA:
        return '不歸'
    待 = getattr(讀者, '容器待', {}).get(句號)
    xA = _一數(s)
    if xA is None or str(xA[3]) != mA['n']:
        return f'【規則守門】容器句要恰好一個數（{s[:60]}）' if 待 is not None else '不歸：容器句不只一個數'
    j, mB = (待, _每容器(句們[待]) if 待 is not None else None)
    if j is None:
        for k in 敘句:
            if k > 句號:
                m = _每容器(句們[k])
                if m and _對(mA, m):
                    j, mB = (k, m)
                    break
    if j is None:
        return '不歸：沒有每容器句'
    if _問容器(讀者, mA['c']):
        return '【規則守門】問的是容器、容器已改讀成內容物' if 待 is not None else '不歸：問句問容器'
    xB = _一數(句們[j])
    if xB is None:
        return '不歸：每容器句不只一個數'
    import 教材
    import 每句出事實 as M
    簿 = 讀者.簿
    舊鍵 = set(簿.數格)
    n0 = len(簿.事實)
    s2 = s[:mA.start()] + f"{mA['n']} {mA['x']}" + s[mA.end():]
    因 = M._讀一句本(讀者, 句號, s2)
    if 因:
        return f'【規則守門】容器句換成內容物讀不出（{因}）' if 待 is not None else f'不歸：{因}'
    N = Fraction(xA[2])
    候 = [k for k in range(n0, len(簿.事實)) if 簿.事實[k][0] in ('移轉', '量') and 簿.事實[k][-1] == N]
    if len(候) != 1:
        return '【規則守門】容器句讀出的量對不上' if 待 is not None else '不歸：容器句讀出的量對不上'
    k = 候[0]
    f = 簿.事實[k]
    ID, t, 物 = (f[1], f[2], f[-2])
    件, 總 = (簿.新量名('件'), 簿.新量名('總'))
    簿.量名[件], 簿.量名[總] = (xA[2], None)
    簿.事實[k] = f[:-1] + (總,)
    率ID = f'{ID}容'
    簿.事實.append(('率', 率ID, t, 總, 件, 物, Fraction(xB[2])))
    for key in [x for x in 簿.數格 if x not in 舊鍵 and x[0] == 句號]:
        del 簿.數格[key]
    簿.數格[句號, xA[0]] = {'格': 件, '值': xA[2], '文': xA[3], '主': '', '物': _幹(mA['c']), '角色': '容器件數'}
    簿.數格[j, xB[0]] = {'格': 率ID, '值': xB[2], '文': xB[3], '主': '', '物': _幹(mA['x']), '角色': '每容器件數'}
    簿.行角色[率ID] = f'角色=每容器件數 句{j} "{xB[3]}"'
    for i in (ID, 率ID):
        教材.註(簿, i, _名)
    讀者.容器已讀 = 已 | {j}
    return None
