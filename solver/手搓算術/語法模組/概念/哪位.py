# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 數詞
import 螺旋語 as 語
_位詞 = 數詞.位詞(小數=True)
_小字 = {'what', 'which', 'be', 'in', 'of', 'the', 'a', 'number', 'place', 'digit', 'value', 'do', 'have', ','}

def 讀(行們: list) -> list:
    from . import 數之間 as 間
    片 = 間.片們(行們)
    字們 = [p.字 for p in 片]
    問 = next((k for k, w in enumerate(字們) if w in ('what', 'which')), None)
    if 問 is None or not {'digit', 'value', 'place'} & set(字們):
        return []
    數們, 位們 = ([], [])
    for k, p in enumerate(片):
        幹 = p.字[:-1] if p.字.endswith('s') else p.字
        if 幹 in _位詞 and 字們[k + 1:k + 2] in (['place'], ['digit']):
            位們.append((_位詞[幹], p.位))
        elif p.種 == '數' and p.值 not in (None, 'x'):
            數們.append((p, 字們[k - 1] if k else ''))
        elif p.字 not in _小字 and p.原 not in _小字:
            return []
    if 'value' in 字們:
        的 = [p for p, _ in 數們 if p.值.denominator == 1 and 0 < p.值 < 10 and p.字.isdigit()]
        if 位們 or not 的 or len(數們) > 2:
            return []
        的 = min(的, key=lambda p: len(p.字)) if len(數們) == 1 else next((p for p in 的 if p.位 > 片[字們.index('value')].位), None)
        整 = [p for p, _ in 數們 if p is not 的]
        if 的 is None or (not 整 and 'in' in 字們):
            return []
        誰 = 整[0].值 if 整 else '那數'
        return [語.行('哪位', 誰, '', 的.值, ' '.join((str(p.位) for p, _ in 數們))), 語.行('求式', '位的值', ' '.join((str(p.值) for p, _ in 數們)), ' '.join((str(p.位) for p, _ in 數們)))]
    if len(位們) != 1 or len(數們) > 1:
        return []
    誰 = 數們[0][0].值 if 數們 else '那數'
    位 = ' '.join((str(p.位) for p, _ in 數們))
    return [語.行('哪位', 誰, 位們[0][0], '', 位), 語.行('求式', '位的數字', str(誰) if 數們 else '', 位)]

def 說的數(行們: list) -> list:
    from . import 數之間 as 間
    片 = 間.片們(行們)
    數們 = [(k, p) for k, p in enumerate(片) if p.種 == '數']
    if len(數們) != 1 or not 數們[0][0] or 片[數們[0][0] - 1].字 != 'number' or (數們[0][1].值 in (None, 'x')):
        return []
    return [語.行('等', '那數', 數們[0][1].值, 數們[0][1].值, 數們[0][1].位)]

def 算(數: F, 哪一位: str, 數字: str, 求: str):
    if 數 < 0:
        return None
    if 求 == '位的數字':
        位 = F(哪一位)
        有 = 位 == 1 or 數 >= 位 if 位 >= 1 else 數 % 1 != 0
        return F(數 // 位 % 10) if 有 else None
    有 = [位 for 位 in _位詞.values() if 數 // 位 % 10 == int(數字) and (位 >= 1 or 數 % 1)]
    全 = {F(位) for 位 in 有}
    寫 = str(float(數)) if 數 % 1 else str(數)
    return int(數字) * 全.pop() if len(全) == 1 and 寫.count(數字) == 1 else None
