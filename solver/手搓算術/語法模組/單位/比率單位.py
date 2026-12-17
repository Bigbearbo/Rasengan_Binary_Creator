# -*- coding: utf-8 -*-
from collections import deque
from fractions import Fraction as F
import copy
from 核心 import Refusal, INSUFFICIENT, INCONSISTENT, UNSUPPORTED, need

def parts(s):
    need(isinstance(s, str) and s.count('/') == 1, 'compound_unit_required', str(s))
    a, b = (x.strip() for x in s.split('/'))
    need(bool(a and b) and all((len(x) <= 80 and (not any((c in x for c in '*^()[]'))) for x in (a, b))), 'unsupported_compound_unit', str(s))
    return (a, b)

def scoped_context(ctx, units):
    c = copy.copy(ctx)
    c.problem = copy.copy(ctx.problem)
    c.problem.defs = {}
    for name, d in ctx.problem.defs.items():
        if d.item is None and d.evidence and (d.evidence.strip() not in ('無', 'none', '—', '-')):
            fx, to = (ctx.table.lookup(name), ctx.table.lookup(d.unit))
            if fx is not None and (to is None or to.dim == fx.dim):
                continue
            c.problem.defs[name] = d
    for u in units:
        if ctx.problem.get(u) is not None and c.problem.get(u) is None:
            raise Refusal('unverified_or_scoped_unit', u, INSUFFICIENT)
    return c

def key(u, ctx):
    return u if u in ctx.table.by_canon else ctx.node_of(u)

def axis(src, dst, ctx, strategies, max_steps):
    a, b = (key(src, ctx), key(dst, ctx))
    values = {a: F(1)}
    prev = {a: None}
    depth = {a: 0}
    q = deque([a])
    edges_seen = 0
    while q:
        u = q.popleft()
        for st in strategies:
            for v, f, why in st.edges(u, ctx):
                edges_seen += 1
                need(edges_seen <= 8192, 'unit_graph_budget')
                f = F(f)
                need(f > 0, 'nonpositive_conversion', str(f), INCONSISTENT)
                z = values[u] * f
                if v in values:
                    need(values[v] == z, 'conflicting_conversion_paths', f'{src}: {ctx.english(v)}', INCONSISTENT)
                    continue
                need(len(values) < 256, 'unit_graph_budget')
                values[v] = z
                prev[v] = (u, f, why, st.NAME)
                depth[v] = depth[u] + 1
                q.append(v)
    if b not in values:
        x, y = (ctx.table.by_canon.get(a), ctx.table.by_canon.get(b))
        if x and y and (x.dim != y.dim):
            raise Refusal('dimension_mismatch', f'{src} -> {dst}', UNSUPPORTED)
        raise Refusal('no_conversion_path', f'{src} -> {dst}', INSUFFICIENT)
    need(depth[b] <= max_steps, 'conversion_path_budget', f'{src} -> {dst}', INSUFFICIENT)
    steps = []
    v = b
    while prev[v] is not None:
        u, f, why, name = prev[v]
        steps.append({'from': ctx.english(u), 'to': ctx.english(v), 'times': str(f), 'strategy': name, 'by': why})
        v = u
    return (values[b], steps[::-1], b)

def convert_rate(value, unit, target, ctx, strategies, prefix_step, max_steps, inner=None):
    n, d = parts(unit)
    N, D = parts(target)
    ctx = scoped_context(ctx, (n, d, N, D))
    fn, ns, Nkey = axis(n, N, ctx, strategies, max_steps)
    fd, ds, Dkey = axis(d, D, ctx, strategies, max_steps)
    x = F(value)
    z = x
    if inner is None:
        p, q = (abs(x.numerator), x.denominator)
        inner = str(p) if q == 1 else f'除 {p} {q}'
        if x < 0:
            inner = '負號 ' + inner
    steps = []
    for role, ss in [('numerator', ns), ('denominator', ds)]:
        for s in ss:
            f = F(s['times'])
            applied = f if role == 'numerator' else 1 / f
            steps.append(dict(s, axis=role, applied_times=str(applied)))
            z *= applied
            inner = prefix_step(inner, applied)
    need(z == x * fn / fd, 'conversion_reconstruction_failed', status=INCONSISTENT)
    return {'value': z, 'unit': target, 'unit_en': ctx.english(Nkey) + '/' + ctx.english(Dkey), 'canonical_pair': [Nkey, Dkey], 'steps': steps, 'prefix': inner, 'factor': str(fn / fd), 'numerator_factor': str(fn), 'denominator_factor': str(fd)}
