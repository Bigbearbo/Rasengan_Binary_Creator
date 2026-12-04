"""Fallback for constraints unresolved by the available backends."""
NAME = "coupled_reserved"
PRIORITY = 90
EXAMPLES = [
    {"名": "真正非線性平方仍未支援", "輸入": {"equations": [
        {"left": ["mul", "x", "x"], "right": 4}], "known": {}, "query": "x"},
     "預期": {"status": "unsupported", "reason": "unresolved_by_single_unknown_solver"}}
]


def solve(equations, known, query, ctx):
    # Keep the established machine-readable reason for compatibility.
    raise ctx["Refusal"]("unresolved_by_single_unknown_solver",
                         "Remaining constraints need a different backend",
                         ctx["unsupported"])
