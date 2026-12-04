"""Comparison contracts for the shared grammar-module API.

relate(card, known, query, *, prefixes=None) uses add/mul role cards.
solve(equations, known, query, *, prefixes=None) accepts pre-bound equations.
Values are exact rational numbers; unit normalization and event/entity binding
belong to the caller. Exact linear systems have an ordered fallback backend;
this is not an NLP parser, inventory validator, or nonlinear-system solver.
Refusal uses the shared core's three statuses.
"""
from fractions import Fraction
import json
from pathlib import Path

from 核心 import Refusal, INSUFFICIENT, INCONSISTENT, UNSUPPORTED, load_strategies

HERE = Path(__file__).resolve().parent
CARDS = json.loads((HERE / "關係卡.json").read_text(encoding="utf-8"))["cards"]
OPS = {"add": "加", "sub": "減", "mul": "乘", "div": "除"}
ROLES = frozenset(("source", "target", "quantity"))
BACKENDS = load_strategies(HERE / "solver")


def _fail(reason, detail="", status=UNSUPPORTED):
    raise Refusal(reason, detail, status)


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction, str)):
        _fail("invalid_numeric_type", "Use int, Fraction or an exact numeric string")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError, TypeError):
        _fail("invalid_numeric_value", str(value))


def _expr(value):
    if isinstance(value, str) and value.isidentifier():
        return value
    if isinstance(value, (list, tuple)):
        if len(value) != 3 or value[0] not in ("add", "sub", "mul"):
            _fail("unsupported_expression", "Input equations support binary add/sub/mul")
        return (value[0], _expr(value[1]), _expr(value[2]))
    return _number(value)


def _free(expr):
    if isinstance(expr, Fraction):
        return set()
    if isinstance(expr, str):
        return {expr}
    return _free(expr[1]) | _free(expr[2])


def _calc(expr):
    if isinstance(expr, Fraction):
        return expr
    op, left, right = expr
    a, b = _calc(left), _calc(right)
    if op == "add":
        return a + b
    if op == "sub":
        return a - b
    if op == "mul":
        return a * b
    if b == 0:
        _fail("division_by_zero", status=INCONSISTENT)
    return a / b


def _prefix(expr):
    if isinstance(expr, Fraction):
        if expr.denominator == 1:
            return str(expr.numerator)
        return f"除 {expr.numerator} {expr.denominator}"
    if isinstance(expr, str):
        return expr
    return f"{OPS[expr[0]]} {_prefix(expr[1])} {_prefix(expr[2])}"


def _read_prefix(text):
    if not isinstance(text, str) or not text.strip():
        _fail("invalid_prefix", "Expected a nonempty arithmetic prefix string")
    tokens, position = text.split(), 0
    operators = {v: k for k, v in OPS.items()}

    def read():
        nonlocal position
        if position == len(tokens):
            _fail("invalid_prefix", "Incomplete expression")
        token = tokens[position]
        position += 1
        if token in operators:
            return (operators[token], read(), read())
        return _number(token)

    result = read()
    if position != len(tokens):
        _fail("invalid_prefix", "Unconsumed tokens")
    return result


def solve(equations, known, query, *, prefixes=None):
    """Solve pre-bound add/sub/mul constraints through ordered backend files.

    Equations are [{"left": expr, "right": expr}]. Expr is a variable name,
    exact number, or [operator, expr, expr]. The query may be an expression.
    The single-unknown backend preserves known-value conversion prefixes.
    The exact-linear backend returns an equivalent evaluation prefix after
    coefficient normalization; complete normalized input provenance and row
    combination certificates are retained in its proof, not necessarily in
    the final prefix. Its success requires a unique full-system solution.
    Every remaining constraint must be resolved before an 'ok' is returned.
    """
    if not isinstance(equations, (list, tuple)) or not equations:
        _fail("invalid_equations", "A nonempty equation list is required")
    parsed = []
    for row in equations:
        if not isinstance(row, dict) or set(row) != {"left", "right"}:
            _fail("invalid_equation_fields", "Use exactly left and right")
        parsed.append((_expr(row["left"]), _expr(row["right"])))
    requested = _expr(query)
    variables = set().union(*(_free(a) | _free(b) for a, b in parsed))
    if not isinstance(known, dict):
        _fail("invalid_known", "Expected a mapping")
    if any(not isinstance(k, str) or not k.isidentifier() for k in known):
        _fail("invalid_known_variable")
    if set(known) - variables:
        _fail("unknown_known_variable", ",".join(sorted(set(known) - variables)))
    values = {key: _number(value) for key, value in known.items()}
    if prefixes is not None:
        if not isinstance(prefixes, dict) or set(prefixes) - set(values):
            _fail("invalid_prefix_roles", "Prefixes must refer to known quantities")
        for key, text in prefixes.items():
            expression = _read_prefix(text)
            if _calc(expression) != values[key]:
                _fail("prefix_value_mismatch", key, INCONSISTENT)
            values[key] = expression
    ctx = {"Fraction": Fraction, "Refusal": Refusal,
           "insufficient": INSUFFICIENT, "inconsistent": INCONSISTENT,
           "unsupported": UNSUPPORTED, "free": _free, "calc": _calc,
           "prefix": _prefix}
    for backend in BACKENDS:
        result = backend.solve(parsed, values, requested, ctx)
        if result is not None:
            return result
    _fail("unresolved_by_single_unknown_solver")


def relate(card, known, query, *, prefixes=None):
    """Apply one comparison card; source/target labels in a card are metadata.

    known has source/target/quantity numeric roles. query is one of those roles.
    Labels never substitute for known quantities. Units must first be normalized
    through the shared unit module; unsupported extra fields are not discarded.
    """
    if isinstance(card, str):
        kind = card
    elif isinstance(card, dict):
        if "relation" not in card or set(card) - {"relation", "source", "target"}:
            _fail("invalid_relation_card_fields")
        if any(not isinstance(card[k], str) or not card[k].strip()
               for k in ("source", "target") if k in card):
            _fail("invalid_relation_labels")
        kind = card["relation"]
    else:
        _fail("invalid_relation_card")
    if not isinstance(kind, str) or kind not in CARDS:
        _fail("unsupported_relation")
    if not isinstance(known, dict) or set(known) - ROLES:
        _fail("invalid_comparison_roles")
    if not isinstance(query, str) or query not in ROLES:
        _fail("invalid_query_role")
    result = solve([CARDS[kind]], known, query, prefixes=prefixes)
    return {**result, "relation": kind, "query": query}
