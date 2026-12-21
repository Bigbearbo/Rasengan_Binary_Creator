# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import time
from fractions import Fraction as F
from pathlib import Path
import sympy
_帳檔 = Path(__file__).resolve().parent / '分層' / '通用求解分歧帳.jsonl'
_非線性上限 = 4
_未知上限 = 80

def _轉(n, 符):
    k = n[0]
    if k == '數':
        return sympy.Rational(F(n[1]).numerator, F(n[1]).denominator)
    if k == '變':
        if n[1] not in 符:
            符[n[1]] = sympy.Symbol(f'v{len(符)}', real=True)
        return 符[n[1]]
    if k == '負':
        return -_轉(n[1], 符)
    a, b = (_轉(n[1], 符), _轉(n[2], 符))
    if k == '+':
        return a + b
    if k == '-':
        return a - b
    if k == '*':
        return a * b
    if k == '/':
        return a / b
    raise ValueError(f'不認得的運算 {k}')

def _有理(x):
    x = sympy.nsimplify(x) if not x.is_Rational else x
    if not x.is_Rational:
        return None
    return F(int(x.p), int(x.q))

def 解(方程樹們, 目標樹) -> dict:
    符: dict = {}
    try:
        式們 = [sympy.together(_轉(t, 符)) for t in 方程樹們]
        目 = _轉(目標樹, 符)
    except (ValueError, ZeroDivisionError) as e:
        return {'狀態': '略過', '值': None, '因': f'轉式失敗 {e}'}
    式們 = [sympy.numer(e) for e in 式們]
    式們 = [e for e in 式們 if e != 0]
    if any((e.is_number for e in 式們)):
        return {'狀態': '矛盾', '值': None, '因': '有方程化成 數＝0 不成立'}
    反 = {s: 名 for 名, s in 符.items()}
    if len(符) > _未知上限:
        return {'狀態': '略過', '值': None, '因': f'未知 {len(符)} 個超過上限'}
    未們 = sorted(符.values(), key=lambda s: s.name)
    try:
        線, 非 = ([], [])
        for e in 式們:
            p = sympy.Poly(e, *[s for s in 未們 if s in e.free_symbols]) if e.free_symbols else None
            (線 if p is None or p.total_degree() <= 1 else 非).append(e)
        組 = 線 + (非 if len(非) <= _非線性上限 else [])
        解們 = sympy.solve(組, 未們, dict=True) if 組 else [{}]
    except (NotImplementedError, sympy.PolynomialError, ValueError, TypeError) as e:
        return {'狀態': '略過', '值': None, '因': f'sympy 解不了 {type(e).__name__}'}
    if not 解們:
        return {'狀態': '矛盾', '值': None, '因': '方程組無解'}
    if len(非) > _非線性上限:
        解們 = [d for d in 解們]
    候 = []
    for d in 解們:
        數們 = {s: v for s, v in d.items() if not v.free_symbols}
        if any((not v.is_real or (v.is_real and v < 0) for v in 數們.values())):
            continue
        候.append(d)
    if not 候:
        候 = [d for d in 解們 if all((v.free_symbols or v.is_real for v in d.values()))]
    if not 候:
        return {'狀態': '矛盾', '值': None, '因': '只有虛數解'}
    值們, 缺 = (set(), set())
    for d in 候:
        x = sympy.simplify(目.subs(d))
        if x.free_symbols:
            缺 |= {反[s] for s in x.free_symbols}
            continue
        值們.add(x)
    if 缺 and (not 值們):
        return {'狀態': '未定', '值': None, '缺': sorted(缺)}
    if len(值們) != 1 or 缺:
        return {'狀態': '多解', '值': None, '候選': sorted((str(v) for v in 值們))}
    x = _有理(next(iter(值們)))
    if x is None:
        return {'狀態': '多解', '值': None, '因': f'不是有理數 {next(iter(值們))}'}
    d = 候[0] if len(候) == 1 else {}
    知 = {}
    for s, v in d.items():
        if not v.free_symbols:
            q = _有理(v)
            if q is not None:
                知[反[s]] = q
    return {'狀態': '唯一', '值': x, '知': 知}

def 記帳(事):
    if os.environ.get('通用求解_記帳', '0') in ('0', '', 'false', 'False'):
        return
    try:
        事 = dict(事, 時=time.strftime('%m%d_%H%M'), 題=os.environ.get('通用求解_題', ''))
        from 鎖追加_入口 import 追加
        追加(_帳檔, json.dumps(事, ensure_ascii=False, default=str))
    except OSError:
        pass

def 核對(方程樹們, 目標樹, 舊值, 舊因=None) -> dict:
    if os.environ.get('通用求解', '1') in ('0', 'false', 'False'):
        return {'判': '同'}
    r = 解(方程樹們, 目標樹)
    s = r['狀態']
    if 舊值 is not None:
        if s == '唯一' and r['值'] != F(舊值):
            記帳({'種': '不一致', '舊': str(舊值), '新': str(r['值'])})
            return {'判': '拒', '因': f"通用求解不一致（舊路 {舊值}、通用求解 {r['值']}）"}
        if s == '矛盾':
            記帳({'種': '舊答新矛盾', '舊': str(舊值), '因': r.get('因')})
            return {'判': '拒', '因': f"通用求解判方程矛盾（{r.get('因')}），舊路略過的方程不成立"}
        if s in ('多解', '略過'):
            記帳({'種': f'舊答新{s}', '舊': str(舊值), '因': r.get('因') or r.get('候選')})
        return {'判': '同'}
    if s == '唯一':
        記帳({'種': '新可答', '新': str(r['值']), '舊因': 舊因})
        if os.environ.get('通用求解_接答', '1') not in ('0', '', 'false', 'False'):
            return {'判': '新答', '值': r['值'], '知': r.get('知', {})}
    return {'判': '記'}
