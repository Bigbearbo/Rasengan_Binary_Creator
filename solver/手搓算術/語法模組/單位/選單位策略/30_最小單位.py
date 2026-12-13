# -*- coding: utf-8 -*-
NAME = '最小單位'
PRIORITY = 30

def choose(sources, asked, ctx):
    units = []
    for s in sources:
        node = ctx.node_of(s)
        u = ctx.table.by_canon.get(node)
        if u is None:
            return None
        units.append(u)
    if len({u.dim for u in units}) != 1:
        return None
    return min(units, key=lambda u: u.factor).canon
EXAMPLES = [{'名': '時與分取分', '來源': ['hours', 'minutes'], '問': None, '預期': '分'}, {'名': '美元與美分取美分', '來源': ['dollars', 'cents'], '問': None, '預期': '美分'}, {'名': '跨維度不管', '來源': ['liters', 'kilograms'], '問': None, '預期': None}]
