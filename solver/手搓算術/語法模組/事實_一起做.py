# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import namedtuple
from fractions import Fraction as F
一件 = namedtuple('一件', '句 誰 動 幾個 做什麼 做幾個 多久 倍')

def _數(v):
    try:
        return F(str(v))
    except ValueError:
        return None

def _收(事們, 看) -> list:
    from 事實_做量 import 是哪種單位, 每幾
    每人的 = lambda f: '每人' in f[1]
    出 = []
    for g in 事們:
        if g[0] != '量' or 看.角色(g) not in ('一起做', '持有'):
            continue
        句 = g[1].split('.')[0]
        我 = [f for f in 事們 if f[1].split('.')[0] == 句 and f[0] in ('做量', '做率') and (f[3] == g[4])]
        我 = 原 if len((原 := [f for f in 我 if not 每人的(f)])) else 我
        率 = [f for f in 我 if f[0] == '做率']
        時 = [f for f in 我 if f[0] == '做量' and 是哪種單位(f[5]) == '時']
        物 = [f for f in 我 if f[0] == '做量' and f not in 時]
        if len(率) == 1 and len(我) == 1:
            出.append(一件(句, g[4], 看.原形(str(率[0][4])), '1' if 每人的(率[0]) else g[5], str(率[0][5]), 率[0][7], str(每幾(率[0])), 是哪種單位(率[0][6], True)[1]))
        elif len(時) == len(物) == 1 and len(我) == 2:
            出.append(一件(句, g[4], 看.原形(str(物[0][4])), g[5], str(物[0][5]), 物[0][6], 時[0][6], 是哪種單位(時[0][5], True)[1]))
    號們 = {x.句 for x in 出}
    for f in 事們:
        if f[0] == '做率' and (句 := f[1].split('.')[0]) not in 號們 and any((x.號 == f[3] and x.多 is False for n, 們 in 看.帳.提到們 if f'S{n}' == 句 for x in 們)) and (看.提過[f[3]].類 != '人') and (是哪種單位(f[5]) not in ('時', '長')):
            出.append(一件(句, f[3], 看.原形(str(f[4])), '1', str(f[5]), f[7], str(每幾(f)), 是哪種單位(f[6], True)[1]))
    return 出

def 算(要, 事們, 看) -> tuple | None:
    import 詞形
    問們 = _收([要, *(f for f in 看.同問 if f is not 要)], 看)
    說們 = _收([f for f in 事們 if 'x' not in map(str, f)], 看)
    if len(問們) != 1 or not 說們:
        return None
    問 = 問們[0]
    說們 = [s for s in 說們 if s.誰 == 問.誰]
    if [str(問.幾個), str(問.做幾個), str(問.多久)].count('x') != 1 or not 說們:
        return None
    同字 = lambda 甲, 乙: [詞形.幹(w) or w for w in 甲.lower().split('·')] == [詞形.幹(w) or w for w in 乙.lower().split('·')]
    from 事實_做量 import 是哪種單位
    同 = [s for s in 說們 if s.動 == 問.動 and (同字(s.做什麼, 問.做什麼) or (是哪種單位(s.做什麼) == 是哪種單位(問.做什麼) != '' and 同字(s.做什麼, 問.做什麼)))]
    if not 同:
        return (None, f"說的是 {說們[0].動} {說們[0].做什麼.replace('·', ' ')}，問的是 {問.動} {問.做什麼.replace('·', ' ')}")
    if any((None in (_數(s.幾個), _數(s.做幾個), _數(s.多久)) for s in 同)):
        return None
    快 = {_數(s.做幾個) / (_數(s.幾個) * _數(s.多久) * F(s.倍)) for s in 同 if _數(s.幾個) and _數(s.多久)}
    if len(快) != 1 or not [*快][0]:
        return (None, '一起做多快說了不只一種')
    s = 同[0]
    底 = f'({s.幾個} * {s.多久} * {F(s.倍)})'
    if str(問.做幾個) == 'x':
        return (f'{s.做幾個} * ({問.幾個} * {問.多久} * {F(問.倍)}) / {底}', '')
    if str(問.幾個) == 'x':
        return (f'{問.做幾個} * {底} / ({s.做幾個} * {問.多久} * {F(問.倍)})', '')
    return (f'{問.做幾個} * {底} / ({s.做幾個} * {問.幾個} * {F(問.倍)})', '')
