# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
from 基本 import 查
import 螺旋語 as 語
from 讀者寫行 import 名字, 數字
from . import 比例
from .行成事實_共用 import 不懂 as _不懂

def 比(寫, d) -> None:
    料, 名們 = (寫.料, [x for x in d['種們'].split('；') if x])
    份 = d['比'].split()
    if d['樣'] not in ('東西', '人分') or len(名們) < 2 or len(名們) != len(份):
        raise _不懂('ratio')
    詞們 = {比例.名(x, 料.行): 號 for 號, x in 料.詞.items()}
    if any((名 not in 詞們 for 名 in 名們)):
        raise _不懂('ratio 說的是哪幾種')
    號們, 數們 = ([詞們[x] for x in 名們], {n['位']: n for n in 料.數})
    位們 = d['位'].split()[:len(份)]
    if any((p not in 數們 for p in 位們)):
        raise _不懂('ratio 的數')
    起, 末 = (int(位們[0]), 數們[位們[-1]])
    整 = 料.句[起:int(末['位']) + len(末['原字'])]
    寫.用過 |= {int(p) for p in 位們}

    def 倍(i):
        return 數字(起, 整, str(F(份[i]) / F(份[i + 1])))
    依 = tuple((數字(int(n['位']), n['原字'], n['值']) for n in (數們[p] for p in 位們[1:])))
    依 += tuple((名字(int(w['位']), w['原字']) for w in 語.取欄(料.行, '用處') if w['哪種'] == '每一個')) or tuple((名字(起 + k, w) for w in ('every', 'each', 'per') if (k := 整.find(w)) >= 0))
    if d['樣'] == '東西':
        if d['總']:
            raise _不懂('ratio 那句還說了一共幾個')
        誰 = _在哪(料, 號們)
        for i, 號 in enumerate(號們[:-1]):
            寫.筆.寫('比物', 寫.人(誰), 寫.物(號), 寫.物(號們[i + 1]), '倍', 倍(i), 角色='持有', 依=依)
    else:
        總 = next((n for n in 料.數 if d['總'] and n['位'] == d['位'].split()[-1] and (n['跟'] in 料.詞)), None)
        if 總 is None:
            raise _不懂('ratio 分的是什麼')
        物 = 寫.物(總['跟'])
        人們 = [寫.筆.名(*料.起迄(x)) for x in 號們]
        for i, 人 in enumerate(人們[:-1]):
            寫.筆.寫('比較', 人, 人們[i + 1], 物, '倍', 倍(i), 角色='倍', 依=依)
        if 總['值'] in 查.用處的字('沒說幾個') or 總['原字'].lower() in 查.用處的字('沒說幾個'):
            寫.用過.add(int(總['位']))
            寫.筆.用到('沒說幾個', int(總['位']), int(總['位']) + len(總['原字']))
        if int(總['位']) not in 寫.用過:
            寫.筆.寫('加總', 寫.數(總), [(人, 物) for 人 in 人們], 角色='持有')
            寫.量的.add(總['位'])
    寫.用字((*比例.字['比'], 'for', 'every', 'per', 'each', 'of', 'to', 'in', 'the', 'is', 'are', 'and', 'share', 'shared', 'divide', 'divided', 'split', 'have', 'has'), '照幾比幾')
    寫.說過的動 |= {*料.動}

def _在哪(料, 號們: list) -> str:
    別的 = [號 for 號, x in 料.詞.items() if 號 not in 號們 and x['原形'] not in 比例.字['比']]
    return 別的[0] if len(別的) == 1 else ''
