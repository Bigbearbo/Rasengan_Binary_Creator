# -*- coding: utf-8 -*-
from fractions import Fraction as F
from itertools import combinations

def minimal_forms(D, base, rows, q, residuals, target, execute, *, max_size, max_checks, max_sets, anchor_vectors=None, workspace=None):
    pool = sorted(residuals)
    screen = workspace is not None and workspace.support_closure is not None
    if screen:
        pool, masks, tmask = workspace.sparse_pool(residuals, target, max_size)
        if not pool:
            return ([], 0, max_size, None)
    keys = {k: tuple(sorted(v.items())) for k, v in residuals.items()} if workspace is not None else None
    plans = []
    found = []
    checks = 0
    complete = 0
    limited = None
    for size in range(1, max_size + 1):
        for cs in combinations(pool, size):
            if any((f.issubset(cs) for f in found)):
                continue
            if checks >= max_checks:
                limited = 'check_budget'
                break
            if len(plans) >= max_sets:
                limited = 'output_budget'
                break
            checks += 1
            if screen:
                covered = 0
                for k in cs:
                    covered |= masks[k]
                if covered != tmask:
                    workspace.stats['support_skips'] += 1
                    continue
            small = D.Basis({k: (residuals[k], F(0)) for k in cs}) if workspace is None else workspace.small_basis(cs, residuals, keys)
            p, _ = small.prove(target)
            if p is None:
                continue
            weights = {k: D.rat(v) for k, v in p['weights'].items()}
            D.require(set(weights) == set(cs), 'nonminimal residual proof')
            remaining = D.add(q, weights, F(-1)) if anchor_vectors is None else dict(q)
            if anchor_vectors is not None:
                for k, v in weights.items():
                    remaining = D.add(remaining, anchor_vectors[k], -v)
            proof, _ = base.prove(remaining) if workspace is None else workspace.prove(remaining)
            D.require(proof is not None, 'failed reconstruction')
            prefix = D.check_proof(rows, remaining, proof, execute) if workspace is None else workspace.check(remaining, proof)
            plans.append({'coefficients': D.dumpvec(weights), 'constant': proof['value'], 'constant_proof': proof, 'constant_prefix': prefix})
            found.append(frozenset(cs))
        if limited:
            break
        complete = size
    return (plans, checks, complete, limited)
