"""Choose the sender's before/after equation; dependencies arrive in ctx."""
NAME = "transfer_out"
PRIORITY = 20
EXAMPLES = [
    {
        "名": "送出後量",
        "輸入": {
            "card": {
                "before": {"id": "m0", "owner": "ming", "entity": "apple", "time": 0},
                "after": {"id": "m1", "owner": "ming", "entity": "apple", "time": 1},
                "sender": "ming", "phase": "completed"
            },
            "known": {"before": 13, "quantity": 2}, "query": "after"
        },
        "預期": {"status": "ok", "value": "11", "prefix": "減 13 2"}
    }
]


def build(card, ctx):
    if card["before"]["owner"] != card.get("sender"):
        return None
    return {"direction": "out", "equation": ctx["cards"]["out"]}
