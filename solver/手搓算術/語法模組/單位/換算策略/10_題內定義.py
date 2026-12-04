"""換算策略：題目暫時單位（盒、袋、桶）照題內定義展開；題文優先於固定表。

一條邊＝「1 個 甲 ＝ 倍率 個 乙」。這條策略給兩個方向：
  正向 bucket → liter（Each bucket contains 2 liters → 1 bucket = 2 liters）
  反向 liter → bucket（倍率 1/2；問『裝滿幾桶』時用）
"""
from fractions import Fraction

NAME = "題內定義"
PRIORITY = 10


def edges(node, ctx):
    out = []
    if node.startswith("題:"):
        d = ctx.problem.get(node[2:])
        if d is not None:
            out.append((ctx.node_of(d.unit), d.amount, f"problem definition: {d.evidence or '1 ' + node[2:] + ' = ' + str(d.amount) + ' ' + d.unit}"))
    for name, d in ctx.problem.defs.items():
        if ctx.node_of(d.unit) == node:
            out.append(("題:" + name, Fraction(1) / d.amount, f"problem definition (reverse): {d.evidence or name}"))
    return out


# 自帶正反例：在一個只有「1 bucket = 2 liter」的題裡，從 node 出發看得到哪些邊
EXAMPLES = [
    {"名": "正向展開", "定義": [["bucket", 2, "liters", "Each bucket contains 2 liters."]],
     "節點": "題:bucket", "預期": [["公升", "2"]]},
    {"名": "反向", "定義": [["bucket", 2, "liters", ""]], "節點": "公升", "預期": [["題:bucket", "1/2"]]},
    {"名": "沒定義就沒邊", "定義": [], "節點": "題:box", "預期": []},
]
