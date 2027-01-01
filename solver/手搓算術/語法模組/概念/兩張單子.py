# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
_看得懂 = {'單上', '單價', '單共', '求單', '買的價', '用到的', '誰買', '求分'}

def _張們(行們: list) -> tuple:
    import 螺旋語 as 語
    出, 這張 = ([], {})
    for x in 行們:
        種 = 語.種類(x)
        d = 語.拆(x)[1] if 種 in ('單上', '單共') else {}
        if 種 == '單上' and d['誰'] != '問':
            if not d['幾個']:
                return ([], {})
            鍵 = (d['物'], d['論'])
            這張[鍵] = 這張.get(鍵, F(0)) + F(d['幾個'])
        elif 種 == '單共':
            出.append((這張, F(d['多少'])))
            這張 = {}
    物們 = {k for 張, _ in 出 for k in 張}
    出 += [({(d['物'], d['論']): F(d['幾個一份'])}, F(d['多少'])) for d in 語.取欄(行們, '單價') if (d['物'], d['論']) in 物們]
    return (出, 這張)

def 湊(列們: list, 要: list):
    n, 表 = (len(列們), [[*(列[k] for 列 in 列們), 要[k]] for k in range(len(要))])
    定, r = ([], 0)
    for c in range(n):
        if (p := next((i for i in range(r, len(表)) if 表[i][c]), None)) is None:
            continue
        表[r], 表[p] = (表[p], 表[r])
        表[r] = [x / 表[r][c] for x in 表[r]]
        表 = [row if i == r else [a - row[c] * b for a, b in zip(row, 表[r])] for i, row in enumerate(表)]
        定.append(c)
        r += 1
    if any((row[n] for row in 表[r:])):
        return None
    倍 = [F(0)] * n
    for i, c in enumerate(定):
        倍[c] = 表[i][n]
    return 倍

def 解(行們: list) -> tuple:
    import 螺旋語 as 語
    if {語.種類(x) for x in 行們} - _看得懂:
        return ()
    張們, 剩 = _張們(行們)
    問 = [語.拆(x)[1] for x in 行們 if 語.種類(x) == '單上' and 語.拆(x)[1]['誰'] == '問']
    求 = 語.取欄(行們, '求單')[0]
    if len({d['物'] for d in 語.取欄(行們, '單價')} - {k[0] for 張, _ in 張們 for k in 張}) or len(張們) < 2 or 剩 or any((not 張 for 張, _ in 張們)):
        return ()
    物們 = sorted({k for 張, _ in 張們 for k in 張})
    if not 1 < len(物們) <= len(張們) or not set.intersection(*({*張} for 張, _ in 張們)):
        return ()
    if 求['問'] == '價' and (問名 := (求['物'] or 求['論'])):
        中 = [k for k in 物們 if k[0] == 問名]
        要的 = {中[0]: F(1)} if len(中) == 1 else {}
    else:
        要的 = {(d['物'], d['論']): F(d['幾個']) for d in 問 if d['幾個']} if 求['問'] == '共' else {}
    if not 要的 or not {*要的} <= {*物們}:
        return ()
    列們 = [[張.get(k, F(0)) for k in 物們] for 張, _ in 張們]
    if 湊([[列[i] for 列 in 列們] for i in range(len(物們))], [共 for _, 共 in 張們]) is None:
        raise ValueError('幾張單子對不起來')
    價 = {k: 湊(列們, [F(k == x) for x in 物們]) for k in 物們}
    各 = {k: sum((a * 共 for a, (_, 共) in zip(倍, 張們))) for k, 倍 in 價.items() if 倍 is not None}
    if any((v < 0 for v in 各.values())):
        raise ValueError('兩張單子算出來有一樣是負的')
    倍們 = 湊(列們, [要的.get(k, F(0)) for k in 物們])
    if 倍們 is None:
        return ()
    return (sum((a * 共 for a, (_, 共) in zip(倍們, 張們))), ' + '.join((f'{a}×{共}' for a, (_, 共) in zip(倍們, 張們) if a)))
