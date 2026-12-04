"""Choose the recipient's before/after equation; dependencies arrive in ctx."""
NAME = "transfer_in"
PRIORITY = 10
EXAMPLES = [
    {
        "名": "收進後量",
        "輸入": {
            "card": {
                "before": {"id": "h0", "owner": "hua", "entity": "apple", "time": 0},
                "after": {"id": "h1", "owner": "hua", "entity": "apple", "time": 1},
                "recipient": "hua", "phase": "completed"
            },
            "known": {"before": 8, "quantity": 2}, "query": "after"
        },
        "預期": {"status": "ok", "value": "10", "prefix": "加 8 2"}
    }
]


def build(card, ctx):
    if card["before"]["owner"] != card.get("recipient"):
        return None
    return {"direction": "in", "equation": ctx["cards"]["in"]}
