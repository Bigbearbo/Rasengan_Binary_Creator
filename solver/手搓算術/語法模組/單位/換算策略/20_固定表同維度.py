"""換算策略：固定單位表裡同一維度的單位互換（dollar ↔ cent、liter ↔ milliliter、hour ↔ minute）。

倍率＝來源單位對最小單位的倍率 ÷ 目標單位的倍率，用 Fraction 保持精確。
不同維度之間不給邊（公升換不成公斤：沒有密度就拒答）。
"""

NAME = "固定表同維度"
PRIORITY = 20


def edges(node, ctx):
    if node.startswith("題:"):
        return []
    src = ctx.table.by_canon.get(node)
    if src is None:
        return []
    return [(u.canon, src.factor / u.factor, f"fixed table ({src.dim}): 1 {src.english[0]} = {src.factor / u.factor} {u.english[1]}")
            for u in ctx.table.dim_units(src.dim) if u.canon != node]


EXAMPLES = [
    {"名": "美元到美分", "定義": [], "節點": "美元", "含": ["美分", "100"]},
    {"名": "公升到毫升", "定義": [], "節點": "公升", "含": ["毫升", "1000"]},
    {"名": "分到時是分數", "定義": [], "節點": "分", "含": ["時", "1/60"]},
    {"名": "公升不連公斤", "定義": [], "節點": "公升", "不含": "公斤"},
]
