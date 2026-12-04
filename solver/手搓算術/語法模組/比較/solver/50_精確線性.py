"""Exact linear systems; imports and shared arithmetic arrive through ctx."""
NAME = "exact_linear"
PRIORITY = 50
EXAMPLES = [
    {"名": "二元唯一解", "輸入": {"equations": [
        {"left": ["add", "x", "y"], "right": 10},
        {"left": ["sub", "x", "y"], "right": 2}], "known": {}, "query": "x"},
     "預期": {"status": "ok", "value": "6", "prefix": "加 乘 除 1 2 10 乘 除 1 2 2"}},
    {"名": "重複線性變數", "輸入": {"equations": [
        {"left": ["add", "x", "x"], "right": 6}], "known": {}, "query": "x"},
     "預期": {"status": "ok", "value": "3", "prefix": "乘 除 1 2 6"}}
]


def solve(equations, known, query, ctx):
    F, Refusal = ctx["Fraction"], ctx["Refusal"]
    free, calc, prefix = ctx["free"], ctx["calc"], ctx["prefix"]
    zero, one = F(0), F(1)

    def refuse(reason, detail="", status=None):
        raise Refusal(reason, detail, status or ctx["unsupported"])

    def substitute(expr, values):
        if isinstance(expr, F):
            return expr
        if isinstance(expr, str):
            return values.get(expr, expr)
        return (expr[0], substitute(expr[1], values), substitute(expr[2], values))

    def constant(op, a, b):
        # Preserve source ASTs; only literal zero/one identities are removed.
        if op == "add":
            if a == zero:
                return b
            if b == zero:
                return a
        elif op == "sub":
            if b == zero:
                return a
        elif op == "mul":
            if a == zero or b == zero:
                return zero
            if a == one:
                return b
            if b == one:
                return a
        return (op, a, b)

    def merge(left, right, scale):
        coefficients = dict(left)
        for variable, value in right.items():
            updated = coefficients.get(variable, zero) + scale * value
            if updated:
                coefficients[variable] = updated
            else:
                coefficients.pop(variable, None)
        return coefficients

    def affine(expr):
        if not free(expr):
            return {}, expr
        if isinstance(expr, str):
            return {expr: one}, zero
        op, a, b = expr
        left, right = affine(a), affine(b)
        if left is None or right is None:
            return None
        left_coeff, left_const = left
        right_coeff, right_const = right
        if op in ("add", "sub"):
            scale = one if op == "add" else -one
            return merge(left_coeff, right_coeff, scale), constant(op, left_const, right_const)
        if op == "mul":
            if left_coeff and right_coeff:
                return None
            if left_coeff:
                scale = calc(right_const)
                coefficients = {key: value * scale for key, value in left_coeff.items() if value * scale}
            else:
                scale = calc(left_const)
                coefficients = {key: value * scale for key, value in right_coeff.items() if value * scale}
            return coefficients, constant("mul", left_const, right_const)
        # Variable division cannot occur in parsed input; numeric known-prefix
        # divisions were handled above by the no-free-variables branch.
        return None

    substituted = [(substitute(left, known), substitute(right, known)) for left, right in equations]
    variables = sorted(set().union(*(free(left) | free(right) for left, right in substituted)))
    source_equations, rows, rhs_asts = [], [], []
    for index, (left, right) in enumerate(substituted):
        left_affine, right_affine = affine(left), affine(right)
        if left_affine is None or right_affine is None:
            return None
        a_left, c_left = left_affine
        a_right, c_right = right_affine
        coefficients = merge(a_left, a_right, -one)
        # A*x=b, where b retains RIGHT constant minus LEFT constant.
        rhs = constant("sub", c_right, c_left)
        row = [coefficients.get(variable, zero) for variable in variables]
        rhs_value = calc(rhs)
        rows.append({"equation": index, "coefficients": row,
                     "rhs_value": rhs_value, "rhs_prefix": prefix(rhs)})
        rhs_asts.append(rhs)
        source_equations.append({"index": index, "left": left, "right": right,
                                 "left_prefix": prefix(left), "right_prefix": prefix(right)})

    # Sparse original-row weights avoid an unnecessary dense m*m identity.
    matrix = [row["coefficients"][:] + [row["rhs_value"]] for row in rows]
    weights = [{index: one} for index in range(len(rows))]
    pivots, pivot_row = [], 0
    for column in range(len(variables)):
        selected = next((row for row in range(pivot_row, len(matrix)) if matrix[row][column]), None)
        if selected is None:
            continue
        matrix[pivot_row], matrix[selected] = matrix[selected], matrix[pivot_row]
        weights[pivot_row], weights[selected] = weights[selected], weights[pivot_row]
        divisor = matrix[pivot_row][column]
        matrix[pivot_row] = [value / divisor for value in matrix[pivot_row]]
        weights[pivot_row] = {index: value / divisor for index, value in weights[pivot_row].items()}
        for row in range(len(matrix)):
            if row == pivot_row:
                continue
            factor = matrix[row][column]
            if not factor:
                continue
            matrix[row] = [value - factor * pivot
                           for value, pivot in zip(matrix[row], matrix[pivot_row])]
            for index, value in weights[pivot_row].items():
                updated = weights[row].get(index, zero) - factor * value
                if updated:
                    weights[row][index] = updated
                else:
                    weights[row].pop(index, None)
        pivots.append(column)
        pivot_row += 1
        if pivot_row == len(matrix):
            break

    for index, row in enumerate(matrix):
        if not any(row[:-1]) and row[-1]:
            refuse("contradictory_equation", f"eliminated row {index}", ctx["inconsistent"])
    if len(pivots) < len(variables):
        refuse("underdetermined", "The full linear system has no unique assignment", ctx["insufficient"])

    def balanced_sum(terms):
        if not terms:
            return zero
        def build(start, end):
            if end - start == 1:
                return terms[start]
            middle = (start + end) // 2
            return ("add", build(start, middle), build(middle, end))
        return build(0, len(terms))

    expressions, solution_values, solutions, steps = {}, {}, {}, []
    for row, column in enumerate(pivots):
        variable = variables[column]
        row_weights = [{"equation": index, "weight": weight}
                       for index, weight in sorted(weights[row].items())]
        terms = [constant("mul", item["weight"], rhs_asts[item["equation"]])
                 for item in row_weights]
        expression = balanced_sum([term for term in terms if term != zero])
        value = matrix[row][-1]
        if calc(expression) != value:
            refuse("linear_verification_failed", "Weighted RHS does not match the eliminated solution")
        expressions[variable], solution_values[variable] = expression, value
        certificate = {"value": value, "prefix": prefix(expression), "row_weights": row_weights}
        solutions[variable] = certificate
        steps.append({"variable": variable, **certificate, "backend": NAME})

    # Verify ALL original equations, not just pivot rows or the queried value.
    numeric_values = {**known, **solution_values}
    for index, (left, right) in enumerate(equations):
        a, b = substitute(left, numeric_values), substitute(right, numeric_values)
        if free(a) or free(b) or calc(a) != calc(b):
            refuse("linear_verification_failed", f"Original equation {index} failed substitution")
    answer = substitute(query, {**known, **expressions})
    if free(answer):
        refuse("underdetermined", "Query contains an unbound variable", ctx["insufficient"])
    proof = {"variables": variables, "source_equations": source_equations,
             "known_inputs": {variable: {"value": calc(value), "prefix": prefix(value)}
                              for variable, value in known.items()},
             "linear_rows": rows, "solutions": solutions, "rank": len(pivots),
             "original_equations_verified": True}
    return {"status": "ok", "value": calc(answer), "prefix": prefix(answer),
            "steps": steps, "backend": NAME, "proof": proof}
