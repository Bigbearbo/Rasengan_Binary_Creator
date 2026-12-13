# -*- coding: utf-8 -*-
from .goal_plan import _tree

def prepare(D, closure, workspace, residuals, target, max_size):
    pool = sorted(residuals)
    D.require(bool(target) and all(target.values()), 'nonzero target residual required')
    D.require(all((all(v.values()) for v in residuals.values())), 'unclean residual support')
    st = workspace.stats
    st['sparse_queries'] += 1
    st['input_anchors'] += len(pool)
    coords = sorted(set(target).union(*(set(v) for v in residuals.values())))
    enc = {n: f'goalvar_{i}' for i, n in enumerate(coords)}
    edges = [dict(id=i, left=_tree([enc[n] for n in sorted(residuals[i])]), right='0') for i in pool if residuals[i]]
    relevant, _ = closure(edges, _tree([enc[n] for n in sorted(target)]))
    pool = [e['id'] for e in relevant]
    st['relevant_anchors'] += len(pool)
    st['disconnected_anchors'] += len(residuals) - len(pool)
    bits = {n: 1 << i for i, n in enumerate(coords)}
    tmask = sum((bits[n] for n in target))
    masks = {i: sum((bits[n] for n in residuals[i] if n in target)) for i in pool}
    union = 0
    for mask in masks.values():
        union |= mask
    if union != tmask:
        st['missing_support'] += 1
        return ([], masks, tmask)
    capacity = sum(sorted((v.bit_count() for v in masks.values()), reverse=True)[:max_size])
    if capacity < tmask.bit_count():
        st['size_cover_misses'] += 1
        return ([], masks, tmask)
    if len(pool) >= 8 and len(pool) > max_size:
        st['span_checks'] += 1
        keys = {i: tuple(sorted(residuals[i].items())) for i in pool}
        p, _ = workspace.small_basis(tuple(pool), residuals, keys).prove(target)
        if p is None:
            st['span_misses'] += 1
            return ([], masks, tmask)
    return (pool, masks, tmask)
