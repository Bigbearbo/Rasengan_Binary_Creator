# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from itertools import count
import 螺旋語 as 語
from 事實種類 import 題目沒說
from 基本.查 import 字的用處
我 = '一起再來'
_走最多 = 100000

def _秒(名: str) -> F | None:
    import 單位換算
    u, 日 = (單位換算.單位(名), 單位換算.單位('second'))
    return F(u.factor) / F(日.factor) if u and u.dim == 日.dim else None

def _隔多久(行們: list) -> list:
    數 = 語.取欄(行們, '數')
    位們 = {d['位'] for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個'}
    出 = []
    for d in 語.取欄(行們, '詞'):
        跟 = [n for n in 數 if n['跟'] == d['號']]
        每, 幾 = ([n for n in 跟 if n['位'] in 位們], [n for n in 跟 if n['怎麼跟'] == '幾個' and re.fullmatch('\\d+(?:\\.\\d+)?', n['值'])])
        if d['型別'] == '時間' and len(每) == len(幾) == 1 and _秒(d['原形']):
            出.append((F(幾[0]['值']), d['原形'], 每[0]['原字'].lower(), 幾[0]['位']))
    return 出

def _一起(行們: list) -> bool:
    時們 = {d['號'] for d in 語.取欄(行們, '詞') if d['型別'] == '時間'}
    return any((n['值'] == 'both' for n in 語.取欄(行們, '數'))) or any((r['角色'] == '共' for r in 語.取欄(行們, '角'))) or any(('一起做' in 字的用處(d['原字'].lower()) for d in 語.取欄(行們, '字'))) or any((d['哪種'] == '全部' and d['號'].startswith('動') for d in 語.取欄(行們, '用處'))) or any((m['號'] in 時們 and '指前面那個' in 字的用處(m['修'].lower()) for m in 語.取欄(行們, '修')))

def 答(題: str) -> tuple:
    import 基本
    import 描述搬到前面
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    句們[-1:] = 描述搬到前面.如果那半句(句們[-1]) if 句們 else []
    底 = [list(基本.讀(x)) for x in 句們]
    隔 = [(*x, k) for k, 行 in enumerate(底[:-1], 1) for x in _隔多久(行)]
    if len(隔) < 2:
        return (None, '不歸它', [])
    問 = 底[-1]
    數 = 語.取欄(問, '數')
    x = [d for d in 語.取欄(問, '詞') if any((n['值'] == 'x' and n['跟'] == d['號'] for n in 數))]
    if len(x) != 1 or not (單 := _秒(x[0]['原形'])) or (not _一起(問)) or any((n['值'][:1].isdigit() for n in 數)):
        return (None, '問的不是再過多久又一起', [])
    行們 = []
    for 幾, 名, 字, 位, k in 隔:
        誰們 = [d['原字'] for d in 語.取欄(底[k - 1], '詞') if d['型別'] != '時間']
        一們 = [n['位'] for n in 語.取欄(底[k - 1], '數') if n['值'] == '1' and (not n['原字'][:1].isdigit())]
        行們.append(語.行('輪', ' '.join([字, *誰們]), 幾, 名, ' '.join([str(幾), *('1' for _ in 一們)]), ' '.join((f'{p}@{k}' for p in [位, *一們]))))
    有隔的 = {k for *_, k in 隔}
    用過 = {(k, 位) for *_, 位, k in 隔}
    if (漏 := [n['原字'] for k, 行 in enumerate(底[:-1], 1) for n in 語.取欄(行, '數') if n['原字'][:1].isdigit() and (k, n['位']) not in 用過]):
        return (None, f'{漏[0]} 沒用到', 行們)
    if not any((_一起(行) for k, 行 in enumerate(底[:-1], 1) if k not in 有隔的)):
        return (None, 題目沒說('現在是不是一起，沒說'), 行們)
    秒們 = [幾 * _秒(名) for 幾, 名, *_ in 隔]
    步 = min((1 / F(v.denominator) for v in 秒們))
    from math import gcd
    步 *= gcd(*(int(v / 步) for v in 秒們))
    幾步 = next((i for i in count(1) if i > _走最多 or all(((i * 步 / v).denominator == 1 for v in 秒們))), None)
    if 幾步 > _走最多:
        return (None, '走太久還沒一起', 行們)
    return (str(幾步 * 步 / 單), '', 行們)
