# -*- coding: utf-8 -*-
NAME = '固定表同維度'
PRIORITY = 20

def edges(node, ctx):
    if node.startswith('題:'):
        return []
    src = ctx.table.by_canon.get(node)
    if src is None:
        return []
    return [(u.canon, src.factor / u.factor, f'fixed table ({src.dim}): 1 {src.english[0]} = {src.factor / u.factor} {u.english[1]}') for u in ctx.table.dim_units(src.dim) if u.canon != node]
EXAMPLES = [{'名': '美元到美分', '定義': [], '節點': '美元', '含': ['美分', '100']}, {'名': '公升到毫升', '定義': [], '節點': '公升', '含': ['毫升', '1000']}, {'名': '分到時是分數', '定義': [], '節點': '分', '含': ['時', '1/60']}, {'名': '公升不連公斤', '定義': [], '節點': '公升', '不含': '公斤'}]
