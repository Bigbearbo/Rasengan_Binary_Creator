# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 常識 import 中文數
from 基本.中文.本子 import 並著

def _一串串(本, 行不行) -> list:
    出, 串 = ([], [])
    for g in 本.組:
        接 = 串 and g.起 - 串[-1].迄 in (1, 2) and 並著(本, g) and (本.小句(g.起) == 本.小句(串[-1].起))
        if not 行不行(g) or not 接:
            出.append(串)
            串 = []
        if 行不行(g):
            串.append(g)
    return [x for x in [*出, 串] if len(x) > 1]

def _寫一串(本, 串):
    和 = [本.看(甲.迄 + 1) for 甲, 乙 in zip(串, 串[1:]) if 乙.起 == 甲.迄 + 2]
    本.寫('並列', '、'.join((g.號 for g in 串)), '東西', 和[-1].字 if 和 else '、', 和[-1].位 if 和 else 本.塊[串[-1].起].位 - 1, '一串')
    本.用(*和)

def 一串(本):
    光數 = lambda g: g.頭 is None and g.數 is not None and (not g.號) and (g.塊 == [g.數]) and (中文數.值(g.數.字) is not None)
    for g in 本.組:
        前們, k = ([], 本.組.index(g))
        if g.數 is None or not g.號 or g.左 != g.數.k or g.數.是('問'):
            continue
        下 = g
        while k and 光數(本.組[k - 1]) and 並著(本, 下) and (下.起 - 本.組[k - 1].迄 in (1, 2)) and (本.小句(本.組[k - 1].起) == 本.小句(g.起)):
            k -= 1
            下 = 本.組[k]
            前們.insert(0, 下)
        行們 = [r for r in 本.行 if 語.種類(r) in ('詞', '代', '修', '角', '數', '提到') and re.search(f'(?<=｜){g.號}(?=｜|$)', r)]
        數行 = [r for r in 行們 if 語.種類(r) == '數']
        if not 前們 or len(數行) != 1:
            continue
        for h in 前們:
            h.號 = 本.新號(re.sub('\\d+$', '', g.號))
            自己的 = {'數': {'值': 中文數.值(h.數.字), '原字': h.數.字, '位': h.數.位}, '提到': {'憑': h.數.字, '位': h.數.位}}
            for r in 行們:
                本.行.append(語.改(re.sub(f'(?<=｜){g.號}(?=｜|$)', h.號, r), **自己的.get(語.種類(r), {})))
            本.用(h.數)
        _寫一串(本, [*前們, g])
    名 = lambda g: g.號 and g.每 is None and (g.頭 is not None) and (g.頭 is not g.量)
    for 串 in _一串串(本, lambda g: 名(g) and (g.數 is None or g.數.是('問'))):
        if len({re.sub('\\d+$', '', g.號) for g in 串}) == 1 and all((g.數 is None for g in 串[1:])):
            _寫一串(本, 串)
            動們 = [r['號'] for r in 語.取欄(本.行, '角') if r['誰'] == 串[0].號 and r['角色'] == '受']
            if 串[0].數 is not None and len(動們) == 1 and (not any((r['號'] == 動們[0] and r['角色'] == '共' for r in 語.取欄(本.行, '角')))):
                和 = 本.看(串[-1].左 - 1)
                本.寫('角', 動們[0], '共', f'字{和.k + 1}', '語序', '一串')
