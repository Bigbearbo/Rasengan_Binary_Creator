"""選單位策略：問句指定了單位（How many cents ...）就照它。使用者 11-25 01:38：先讀問句要的單位。"""

NAME = "問句指定"
PRIORITY = 10


def choose(sources, asked, ctx):
    if not asked:
        return None
    return ctx.node_of(asked)


EXAMPLES = [
    {"名": "問美分", "來源": ["dollars", "cents"], "問": "cents", "預期": "美分"},
    {"名": "問句沒單位就跳過", "來源": ["dollars"], "問": None, "預期": None},
]
