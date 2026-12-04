"""選單位策略：問句沒指定、來源全是同一個單位 → 就用它（不換）。"""

NAME = "全同單位"
PRIORITY = 20


def choose(sources, asked, ctx):
    nodes = {ctx.node_of(s) for s in sources}
    return nodes.pop() if len(nodes) == 1 else None


EXAMPLES = [
    {"名": "都是美元", "來源": ["dollars", "dollar"], "問": None, "預期": "美元"},
    {"名": "混用就跳過", "來源": ["dollars", "cents"], "問": None, "預期": None},
]
