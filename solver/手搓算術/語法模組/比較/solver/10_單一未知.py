"""Single-occurrence, single-unknown propagation; dependencies arrive in ctx."""
NAME = "single_unknown"
PRIORITY = 10
EXAMPLES = [
    {"名": "倒推", "輸入": {"equations": [{"left": "t", "right": ["add", "s", 5]}], "known": {"t": 13}, "query": "s"}, "預期": {"status": "ok", "value": "8", "prefix": "減 13 5"}},
    {"名": "零乘矛盾", "輸入": {"equations": [{"left": 5, "right": ["mul", "s", 0]}], "known": {}, "query": "s"}, "預期": {"status": "inconsistent", "reason": "contradictory_equation"}}
]


def solve(equations, known, query, ctx):
    F, Refusal = ctx["Fraction"], ctx["Refusal"]
    free, calc, prefix = ctx["free"], ctx["calc"], ctx["prefix"]
    values, steps = dict(known), []

    def sub(expr):
        if isinstance(expr, str):
            return values.get(expr, expr)
        if isinstance(expr, F):
            return expr
        op, a, b = expr
        a, b = sub(a), sub(b)
        if op == "mul" and ((not free(a) and calc(a) == 0) or
                            (not free(b) and calc(b) == 0)):
            return F(0)
        return (op, a, b)

    def count(expr, variable):
        if isinstance(expr, str):
            return int(expr == variable)
        if isinstance(expr, F):
            return 0
        return count(expr[1], variable) + count(expr[2], variable)

    def isolate(left, right, variable):
        if variable not in free(left):
            left, right = right, left
        if isinstance(left, str):
            return right
        op, a, b = left
        in_a = variable in free(a)
        if op == "add":
            expression = ("sub", right, b if in_a else a)
        elif op == "sub":
            expression = ("add", right, b) if in_a else ("sub", a, right)
        elif op == "mul":
            divisor = b if in_a else a
            if calc(divisor) == 0:
                raise Refusal("underdetermined", status=ctx["insufficient"])
            expression = ("div", right, divisor)
        else:
            # Input equations exclude division; numeric prefix subtrees contain
            # no variables, so isolation never needs to enter such a subtree.
            return None
        return isolate(a if in_a else b, expression, variable)

    while True:
        progress = False
        for index, (left, right) in enumerate(equations):
            a, b = sub(left), sub(right)
            variables = free(a) | free(b)
            if not variables:
                if calc(a) != calc(b):
                    raise Refusal("contradictory_equation", str(index), ctx["inconsistent"])
                continue
            if len(variables) != 1:
                continue
            variable = next(iter(variables))
            if count(a, variable) + count(b, variable) != 1:
                continue
            expression = isolate(a, b, variable)
            if expression is None:
                continue
            calc(expression)
            values[variable] = expression
            steps.append({"variable": variable, "equation": index,
                          "prefix": prefix(expression), "value": calc(expression),
                          "backend": NAME})
            progress = True
        if not progress:
            break

    remaining = [(sub(a), sub(b)) for a, b in equations]
    pending = [(a, b) for a, b in remaining if free(a) or free(b)]
    result = sub(query)
    if pending:
        # A single equation with at least two distinct, once-occurring unknowns
        # cannot fix a queried individual variable in this add/sub/mul grammar.
        # Do not use this shortcut for a known query or for coupled constraints.
        if len(equations) == 1 and isinstance(result, str):
            a, b = pending[0]
            variables = free(a) | free(b)
            if len(variables) >= 2 and all(count(a, v) + count(b, v) == 1 for v in variables):
                raise Refusal("underdetermined", status=ctx["insufficient"])
        return None
    if free(result):
        raise Refusal("underdetermined", status=ctx["insufficient"])
    return {"status": "ok", "value": calc(result), "prefix": prefix(result),
            "steps": steps, "backend": NAME}
