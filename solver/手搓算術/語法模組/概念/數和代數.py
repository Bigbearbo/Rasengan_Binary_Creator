# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
from fractions import Fraction as F
from functools import reduce
from math import gcd, lcm
import re
import 螺旋語 as 語
from 事實種類 import 題目沒說
from . import 哪位, 數之間 as 間
_算 = {'加': '+', '減': '-', '乘': '*', '除': '/'}
_名位 = {'1': 0, '2': 1, '3': 2, '4': 3, '5': 4, '一': 0, '另': 1}

class _不行(Exception):
    pass

def _句們(題: str) -> list:
    import 題文正規
    return [x.strip() for x in 題文正規.切句(題) if x.strip()]

def 答(題: str) -> tuple:
    import 基本
    全 = []
    for x in _句們(題):
        y = 間.讀(基本.讀(x), '結果' if any((d['算'] == '到此' for z in 全 for d in 語.取欄(z, '式'))) else '')
        if not y and any((語.取(z, '幾個數') for z in 全)) and ((換 := re.sub('\\bof them\\b', 'of the numbers', x)) != x):
            y = 間.讀(基本.讀(換))
        if (not y or 語.取(y, '不懂')) and (z := 哪位.讀(基本.讀(x))):
            y = z
        全.append(y)
    if 全 and any((d['數'] == '那數' for d in 語.取欄(全[-1], '哪位'))):
        全 = [哪位.說的數(基本.讀(x)) or y if not y or 語.取(y, '不懂') else y for x, y in zip(_句們(題), 全)]
    行們 = [語.改(x, 位=' '.join((f'{w}@{k}' for w in 語.拆(x)[1]['位'].split()))) if '位' in 語.拆(x)[1] else x for k, y in enumerate(全, 1) for x in y]
    if not 語.取(行們, '求式'):
        return (None, '不歸它', [])
    if not all(全):
        return (None, f'第 {next((k for k, x in enumerate(全, 1) if not x))} 句不是在講數字', 行們)
    if (錯 := 語.取(行們, '不懂')):
        return (None, 錯[0], 行們)
    try:
        return (str(_解(全)), '', 行們)
    except _不行 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), 行們)

def _解(全: list) -> F:
    求 = [(k, d['代號']) for k, y in enumerate(全) for d in 語.取欄(y, '求式')]
    if len(求) != 1 or 求[0][0] != len(全) - 1:
        raise _不行('不是剛好一問、放在最後')
    if (位 := 語.取欄(全[-1], '哪位')):
        知 = [d['右'] for y in 全[:-1] for d in 語.取欄(y, '等') if d['左'] == '那數']
        數 = 位[0]['數'] if 位[0]['數'] != '那數' else 知[0] if len(知) == 1 else ''
        if not re.fullmatch('\\d+(?:/\\d+)?', 數) or (位[0]['數'] != '那數' and len(全) > 1):
            raise _不行('問哪個數的那一位，沒說清楚')
        if (v := 哪位.算(F(數), 位[0]['哪一位'], 位[0]['數字'], 求[0][1])) is None:
            raise _不行('那個數裡找不到剛好一個這樣的數字')
        return v
    限 = {d['哪種'] for y in 全 for d in 語.取欄(y, '幾個數') if d['代號'] == '那數'}
    組們 = [d for y in 全 for d in 語.取欄(y, '幾個數') if d['代號'] != '那數']
    if len({(d['幾個'], d['哪種'], d['隔']) for d in 組們}) > 1:
        raise _不行('講了兩組數，還不會')
    式 = {(k, d['代號']): d for k, y in enumerate(全) for d in 語.取欄(y, '式')}
    等 = [(k, d['左'], d['右']) for k, y in enumerate(全) for d in 語.取欄(y, '等')]
    if len((前 := [(k, d['左']) for (k, _), d in 式.items() if d['算'] == '到此'])) and (接 := [k for k, a, _ in 等 if a == '結果']):
        if len(接) != 1 or 前[-1][0] >= 接[0]:
            raise _不行('結果是哪一步的，分不出')
        果 = 前[-1]
        等 = [(k, a, b) if a != '結果' else (k, 果, b) for k, a, b in 等]
    到 = [(k, d['左']) for (k, _), d in 式.items() if d['算'] == '到此']
    if 求[0][1] == '結果':
        接上 = {k for (k, _), d in 式.items() if '結果' in (d['左'], d['右'])}
        if not 到 or 等 or any((k not in 接上 for k, _ in 到[1:])):
            raise _不行('結果是哪一步的，分不出')
        求 = [到[-1]]
    前到 = lambda k, x: next((y for y in 到[::-1] if y[0] < k), x) if x == '結果' else x
    到 = [(k, 前到(k, x)) for k, x in 到]
    式 = {(k, 名): {**d, '左': 前到(k, d['左']), '右': 前到(k, d['右'])} for (k, 名), d in 式.items() if d['算'] != '到此'}
    用到 = {x for d in 式.values() for x in (d['左'], d['右'])} | {x for _, a, b in 等 for x in (a, b) if isinstance(x, str)} | {求[0][1]}
    哪 = {x[2:] for x in 用到 if isinstance(x, str) and x.startswith('組.')}
    if '那數' in 用到 and (哪 or 組們):
        raise _不行('那個數和那幾個數混著講，還不會')
    n = int(組們[0]['幾個']) if 組們 else 2 if 哪 and 哪 <= {'一', '另', '大', '小'} else len(哪) if 哪 == {str(j + 1) for j in range(len(哪))} else 0
    if 哪 and (not n) or n > 9:
        raise _不行('沒說一共幾個數')
    隔 = F(組們[0]['隔']) if 組們 and 組們[0]['隔'] else None
    果 = set()
    for 排 in [tuple(range(n))] if 隔 or not n else itertools.permutations(range(n)):
        for 負 in (False, True) if '那數' in 用到 and (限 or _自乘過(式)) else (False,):
            if (v := _一種(n, 排, 隔, 組們[0] if 組們 else None, 式, 等, 求[0], 哪, 負, 限)) is not None:
                果.add(v)
    if len(果) != 1:
        raise _不行('式子解不出來，或互相矛盾' if not 果 else 題目沒說('正的、負的都合，題目沒說是哪一個') if not n else '哪個大哪個小沒說，答案不只一個')
    return 果.pop()

def _自乘過(式: dict) -> bool:
    帶 = {'那數'}
    for (k, 名), d in 式.items():
        兩 = [x in 帶 or (k, x) in 帶 for x in (d['左'], d['右'])]
        if d['算'] == '乘' and all(兩):
            return True
        if any(兩):
            帶.add((k, 名))
    return False

def _一種(n, 排, 隔, 組, 式, 等, 求, 哪, 負=False, 限=frozenset()):
    import 通用求解
    變 = [('變', f'數{j}') for j in range(n)]

    def 誰(名):
        if 名 in ('大', '小'):
            return 變[排[-1 if 名 == '大' else 0]]
        if 名 == '中' and n % 2:
            return 變[排[n // 2]]
        if 名 == '末' and 隔:
            return 變[-1]
        if 名 == '又':
            return 變[1]
        if 名 == '另' and n > 2:
            raise _不行('另一個是哪一個，分不出')
        if 名 in _名位 and _名位[名] < n:
            return 變[_名位[名]]
        raise _不行(f'「{名}」是哪一個，分不出')

    def 樹(k, x):
        if isinstance(x, tuple):
            k, x = x
        if x == '結果':
            raise _不行('結果是哪一步的，沒說')
        if (k, x) in 式:
            d = 式[k, x]
            if d['算'] in ('全加', '全乘'):
                return reduce(lambda a, b: ('+' if d['算'] == '全加' else '*', a, b), 變)
            if d['算'] == '平均':
                return ('/', reduce(lambda a, b: ('+', a, b), 變), ('數', F(n)))
            if d['算'] == '相差':
                if n != 2:
                    raise _不行('不是兩個數，差是誰減誰')
                return ('-', 變[排[1]], 變[排[0]])
            if d['算'] in ('公因', '公倍'):
                a, b = (樹(k, y) for y in (d['左'], d['右']))
                return ('數', F((gcd if d['算'] == '公因' else lcm)(int(a[1]), int(b[1]))))
            if d['算'] == '差':
                a, b = (樹(k, y) for y in (d['左'], d['右']))
                if a[0] == b[0] == '數':
                    return ('數', abs(a[1] - b[1]))
                raise _不行('差是誰減誰沒說')
            return (_算[d['算']], 樹(k, d['左']), 樹(k, d['右']))
        if x.startswith('組.'):
            return 誰(x[2:])
        return ('負', ('變', '那數')) if x == '那數' and 負 else ('變', '那數') if x == '那數' else ('數', F(x))
    式們 = [('-', 樹(k, a), 樹(k, b)) for k, a, b in 等]
    if 隔:
        式們 += [('-', ('-', 變[j + 1], 變[j]), ('數', 隔)) for j in range(n - 1)]
    目 = 樹(*求)
    r = 通用求解.解(式們, 目)
    if r['狀態'] == '矛盾':
        return None
    if r['狀態'] != '唯一':
        raise _不行(f"條件不夠或解不出：{r['狀態']}")
    if 限 and '那數' in r['知']:
        那 = -r['知']['那數'] if 負 else r['知']['那數']
        if '正' in 限 and 那 <= 0 or ('負' in 限 and 那 >= 0) or ('整' in 限 and (那 < 0 or 那.denominator != 1)):
            return None
    if n:
        值 = [r['知'].get(f'數{j}') for j in range(n)]
        if None in 值:
            raise _不行('有一個數定不下來')
        if [值[j] for j in 排] != sorted(值):
            return None
        種 = 組['哪種'] if 組 else ''
        if 種 and any((v.denominator != 1 for v in 值)) or (種 in ('偶', '奇') and any((v % 2 != (種 == '奇') for v in 值))) or (組 and 組['倍數'] and any((v % F(組['倍數']) for v in 值))):
            return None
        if {'大', '小'} & 哪 and len(set(值)) < n:
            raise _不行('一樣大，沒有大小之分')
    return r['值']
