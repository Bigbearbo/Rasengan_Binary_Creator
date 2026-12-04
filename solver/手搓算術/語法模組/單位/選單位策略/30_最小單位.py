"""選單位策略：問句沒指定、來源混用同維度單位 → 取題目裡出現的最小單位，數字盡量保持整數。

使用者 11-25 01:38 例：2 小時 30 分 → 150 分。跨維度或含暫時單位不歸這條管（回 None，讓後面的策略或拒答接手）。
"""

NAME = "最小單位"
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


EXAMPLES = [
    {"名": "時與分取分", "來源": ["hours", "minutes"], "問": None, "預期": "分"},
    {"名": "美元與美分取美分", "來源": ["dollars", "cents"], "問": None, "預期": "美分"},
    {"名": "跨維度不管", "來源": ["liters", "kilograms"], "問": None, "預期": None},
]
