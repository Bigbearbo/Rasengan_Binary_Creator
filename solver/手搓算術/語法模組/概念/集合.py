# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 集合表
import 螺旋語 as 語

class 建:

    def __init__(我, 行們: list, 不會同時=lambda 甲, 乙: False):
        我.表, 我.點, 我.份 = (集合表.表(), {}, {})
        整 = 語.取欄(行們, '整')[0]
        我.點[整['號']] = 我.表.新('群', int(整['值']) if 整['值'].isdigit() else None, [], f"第{整['句']}句", 整['名'])
        都是 = []
        for d in 語.取欄(行們, '份'):
            if len(d['從'].split()) > 1:
                都是.append(d)
            else:
                我.份[d['號']] = d
        for d in 我.份.values():
            if d['值'] != '其餘':
                母 = 我.放(d['從'])
                我.點[d['號']] = 我.表.取(母, F(d['值']) if '/' in d['值'] else int(d['值']), f"第{d['句']}句", d['樣']) if d['值'] != '空' else 我.空的(母, d)
        for d in 都是:
            甲, 乙 = (我.放(x) for x in d['從'].split())
            我.表.交(甲, 乙, f"第{d['句']}句", d['樣'], int(d['值']) if d['值'].isdigit() else None)
        對們 = [(a, b) for a in 我.份 for b in 我.份 if a < b and 我.分開的(a, b, 不會同時)]
        扣 = lambda 對: sum((any((我.份[x]['值'] == '其餘' for x in 我.鏈(g)[:-1])) for g in 對))
        for a, b in sorted(對們, key=扣):
            我.表.標互斥(我.放(a), 我.放(b))

    def 鏈(我, 號) -> list:
        出 = [號]
        while 出[-1] in 我.份:
            出.append(我.份[出[-1]]['從'])
        return 出

    def 分開的(我, a, b, 不會同時) -> bool:
        for x in 我.鏈(a)[:-1]:
            for y in 我.鏈(b)[:-1]:
                甲, 乙 = (我.份[x], 我.份[y])
                if x != y and 甲['從'] == 乙['從'] and ('其餘' in (甲['值'], 乙['值']) and 甲['值'] != 乙['值'] or 不會同時(甲, 乙)):
                    return True
        return False

    def 空的(我, 母, d):
        i = 我.表.新('群', None, [], f"第{d['句']}句", d['樣'])
        我.表.關(i, '子集', 母)
        return i

    def 放(我, 號):
        if 號 not in 我.點:
            d = 我.份[號]
            別們 = [g for g, x in 我.份.items() if x['從'] == d['從'] and x['值'] != '其餘']
            我.點[號] = 我.表.差(我.放(d['從']), 我.聯(別們), f"第{d['句']}句", d['樣']) if 別們 else 我.空的(我.放(d['從']), d)
        return 我.點[號]

    def 聯(我, 號們: list):
        合, 有 = (我.放(號們[0]), [我.放(號們[0])])
        for 號 in 號們[1:]:
            新 = 我.放(號)
            if len(有) > 1 and all((我.表.互斥(x, 新) for x in 有)):
                我.表.標互斥(合, 新)
            合 = 我.表.聯(合, 新)
            有.append(新)
        return 合

    def 幾個(我, 號):
        return 我.表.數(我.放(號))

    def 合起來(我, 號們: list):
        return 我.表.數(我.聯(號們))

    def 都不是(我, 號們: list, 母='群1'):
        return 我.表.數(我.表.差(我.放(母), 我.聯(號們)))

    def 只有(我, 號):
        v = 我.幾個(號)
        for g, x in 我.份.items():
            if v is None or g == 號 or x['從'] != 我.份[號]['從'] or (x['值'] == '其餘'):
                continue
            兩 = 我.表.數(我.表.交(我.放(號), 我.放(g)))
            v = 我.表.數(我.表.排除(我.表.新('群', v, [], '', ''), 兩)) if 兩 is not None else None
        return v
