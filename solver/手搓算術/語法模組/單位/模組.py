# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import deque
from fractions import Fraction
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from 核心 import INSUFFICIENT, UNSUPPORTED, Refusal, load_strategies, need
from 表 import ProblemUnits, fixed_table, singular
CONVERTERS = HERE / '換算策略'
CHOOSERS = HERE / '選單位策略'
MAX_STEPS = 4

class UnitContext:

    def __init__(self, problem: ProblemUnits | None=None, table=None):
        self.table = table or fixed_table()
        self.problem = problem or ProblemUnits()

    def node_of(self, word: str) -> str:
        need(bool(word), 'missing_unit', 'quantity has no unit', INSUFFICIENT)
        if self.problem.get(word) is not None:
            return '題:' + singular(word)
        u = self.table.lookup(word)
        if u is not None:
            return u.canon
        raise Refusal('unknown_unit', word, INSUFFICIENT)

    def english(self, node: str, plural=True) -> str:
        if node.startswith('題:'):
            return node[2:] + ('s' if plural else '')
        eng = self.table.by_canon[node].english
        return eng[1] if plural else eng[0]

def _path(src: str, dst: str, ctx: UnitContext):
    if src == dst:
        return []
    strategies = load_strategies(CONVERTERS)
    seen = {src: None}
    queue = deque([src])
    while queue:
        node = queue.popleft()
        depth = 0
        back = node
        while seen[back] is not None:
            back = seen[back][0]
            depth += 1
        if depth >= MAX_STEPS:
            continue
        for strat in strategies:
            for nxt, factor, why in strat.edges(node, ctx):
                if nxt in seen:
                    continue
                seen[nxt] = (node, Fraction(factor), why, strat.NAME)
                if nxt == dst:
                    steps = []
                    cur = dst
                    while seen[cur] is not None:
                        prev, f, w, name = seen[cur]
                        steps.append({'from': ctx.english(prev), 'to': ctx.english(cur), 'times': str(f), 'strategy': name, 'by': w})
                        cur = prev
                    return steps[::-1]
                queue.append(nxt)
    return None

def _num(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'

def prefix_step(inner: str, factor: Fraction) -> str:
    p, q = (factor.numerator, factor.denominator)
    if p == q:
        return inner
    if q == 1:
        return f'乘 {inner} {p}'
    if p == 1:
        return f'除 {inner} {q}'
    return f'除 乘 {inner} {p} {q}'

def convert(value, unit: str, target: str, ctx: UnitContext, inner: str | None=None):
    value = Fraction(value)
    src, dst = (ctx.node_of(unit), target if target in ctx.table.by_canon or target.startswith('題:') else ctx.node_of(target))
    steps = _path(src, dst, ctx)
    if steps is None:
        a, b = (ctx.table.by_canon.get(src), ctx.table.by_canon.get(dst))
        if a is not None and b is not None and (a.dim != b.dim):
            raise Refusal('dimension_mismatch', f'{unit} ({a.dim}) -> {ctx.english(dst)} ({b.dim})', UNSUPPORTED)
        raise Refusal('no_conversion_path', f'{unit} -> {ctx.english(dst)}', INSUFFICIENT)
    expr = inner if inner is not None else _num(value)
    for s in steps:
        f = Fraction(s['times'])
        value *= f
        expr = prefix_step(expr, f)
    return {'value': value, 'unit': dst, 'unit_en': ctx.english(dst), 'steps': steps, 'prefix': expr}

def convert_ratio(value, unit: str, target: str, ctx: UnitContext, inner: str | None=None):
    from 比率單位 import convert_rate
    return convert_rate(value, unit, target, ctx, load_strategies(CONVERTERS), prefix_step, MAX_STEPS, inner)

def choose_target(sources: list, asked: str | None, ctx: UnitContext):
    for strat in load_strategies(CHOOSERS):
        got = strat.choose(sources, asked, ctx)
        if got is not None:
            return (got, strat.NAME)
    raise Refusal('no_target_unit', f'sources={sources} asked={asked}', INSUFFICIENT)

def to_target(quantities, asked, ctx):
    target, how = choose_target([q[1] for q in quantities], asked, ctx)
    out = [convert(q[0], q[1], target, ctx, q[2] if len(q) > 2 else None) for q in quantities]
    return (target, out, how)
