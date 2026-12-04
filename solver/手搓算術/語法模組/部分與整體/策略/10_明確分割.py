"""Compile an explicit partition data card; helpers arrive through ctx."""
NAME = "explicit_partition"
PRIORITY = 10
EXAMPLES = [
    {
        "名": "明確分割求整體",
        "輸入": {
            "card": {
                "partition": {"id": "P1", "disjoint": True, "exhaustive": True,
                              "evidence": "caller declaration: two complete disjoint portions"},
                "whole": {"id": "all apples", "owner": "ming", "entity": "apple", "time": 0},
                "parts": [
                    {"id": "first-part", "owner": "ming", "entity": "apple", "time": 0},
                    {"id": "second part", "owner": "ming", "entity": "apple", "time": 0}
                ]
            },
            "known": {"first-part": 3, "second part": 5}, "query": "all apples"
        },
        "預期": {"status": "ok", "value": "8", "prefix": "加 3 5"}
    }
]


def build(bindings, ctx):
    rule = ctx["cards"]["partition"]
    right = rule["right"]
    return {"left": bindings[rule["left"]],
            "right": ctx["sum"](bindings[right["members"]], right["operator"])}
