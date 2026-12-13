# -*- coding: utf-8 -*-
from copy import deepcopy
from fractions import Fraction as F
from .goal_plan import plan
from .relation_search import affine_row, inspect

def project_mixed(D, B, gm, execute, document, *, ctx=None, max_rounds=16, infer_aggregate=False, affine_factors=False, joint_factors=False, symbolic_totals=False):
    out = dict(status='unproved', answer_authorized=False, semantics_verified=False, consensus_proven=False, scope_closed=False, domain_feasibility_proven=False, receipts=[], rounds=[], rate_domain_pending=[])
    ctx = ctx if ctx is not None else gm.units.UnitContext()
    try:
        D.require(type(max_rounds) is int and 1 <= max_rounds <= 96, 'round budget')
        D.require(type(infer_aggregate) is bool, 'aggregate switch')
        D.require(type(affine_factors) is bool and (not affine_factors or infer_aggregate), 'affine factor switch')
        D.require(type(joint_factors) is bool and (not joint_factors or affine_factors), 'joint factor switch')
        D.require(type(symbolic_totals) is bool and (not symbolic_totals or joint_factors), 'symbolic total switch')
        if symbolic_totals:
            out['symbolic_receipts'] = []
            out['symbolic_checks'] = 0
        if joint_factors:
            out['joint_receipts'] = []
            out['joint_checks'] = 0
        if infer_aggregate:
            from .aggregate_factor import infer
            out['aggregate_receipts'] = []
            out['aggregate_checks'] = 0
        state = deepcopy(ctx.problem.as_state())
        base = plan(D, B, gm, execute, document, ctx=ctx)
        out['original_plan'] = base
        if base['status'] not in ('unresolved_goal', 'conditional_value', 'conditional_value_partial'):
            return {**out, 'status': 'original_planner_not_ready'}
        if base['blocked_calls'] or base['call_failures']:
            return {**out, 'status': 'original_guard_or_call_failure'}
        nodes = document['nodes']
        calls = document['calls']
        rels = [dict(id=c['id'], source=c['source'], kind=c['kind'], roles={r: {'node': n} for r, n in c['roles'].items()}) for c in calls if c['kind'] in ('add', 'mul')]
        pending = {c['id']: c for c in calls if c['kind'] in ('rate', 'convert')}
        for c in pending.values():
            if c['kind'] == 'rate':
                D.require(len({nodes[n]['scope'] for n in c['roles'].values()}) == 1, 'rate role scope mismatch')
        model = dict(nodes=deepcopy(nodes), rows=deepcopy(document['rows']), query=deepcopy(document['query']), slots={}, closed=False, dimensionless_units=deepcopy(document['dimensionless_units']), relations=rels)

        def scaled_row(src, dst, coefficient, c):
            args = {'source': {'node': src}, 'target': {'node': dst}, 'quantity': str(coefficient)}

            def fill(x):
                return [x[0], fill(x[1]), fill(x[2])] if isinstance(x, list) else args[x]
            template = gm.comparison.CARDS['mul']
            r = affine_row(D, B._linear, nodes, fill(template['left']), fill(template['right']))
            return dict(id=c['id'], source=c['source'], **r)

        def plain(v):
            if isinstance(v, F):
                return str(v)
            if isinstance(v, dict):
                return {k: plain(x) for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [plain(x) for x in v]
            return v
        for round_no in range(1, max_rounds + 1):
            D.require(ctx.problem.as_state() == state, 'unit context changed')
            symbolic = inspect(D, gm.comparison, B._linear, execute, model, max_worlds=1)
            out['rounds'].append(deepcopy(symbolic))
            worlds = symbolic.get('worlds', [])
            if len(worlds) != 1:
                if infer_aggregate and symbolic['status'] == 'base_contradictory':
                    return {**out, 'status': 'conditional_contradiction', 'proof': symbolic['proof'], 'sources': symbolic['sources']}
                return {**out, 'status': 'projection_unavailable', 'reason': symbolic['status']}
            world = worlds[0]
            if world['status'] == 'contradictory':
                return {**out, 'status': 'conditional_contradiction', 'proof': world['proof']}
            rows = {k: ({n: D.rat(v) for n, v in r['terms'].items()}, D.rat(r['rhs'])) for k, r in world['rows'].items()}
            basis = D.Basis(rows)

            def known(n):
                p, _ = basis.prove({n: F(1)})
                if p is not None:
                    D.check_proof(rows, {n: F(1)}, p, execute)
                return p
            nonnegative = {n for c in calls if c['kind'] == 'rate' for n in c['roles'].values()}
            for rid, (a, v) in rows.items():
                if a and set(a) <= nonnegative and (all((k > 0 for k in a.values())) and v < 0 or (all((k < 0 for k in a.values())) and v > 0)):
                    return {**out, 'status': 'rate_domain_conflict', 'row': rid, 'reason': 'nonnegative_sum_sign_conflict'}
            obligations = []
            for c in calls:
                if c['kind'] != 'rate':
                    continue
                for role, n in c['roles'].items():
                    p = known(n)
                    if p is None:
                        obligations.append(dict(call=c['id'], role=role, node=n, need='nonnegative'))
                    elif D.rat(p['value']) < 0:
                        return {**out, 'status': 'rate_domain_conflict', 'call': c['id'], 'role': role, 'proof': p}
            out['rate_domain_pending'] = obligations

            def try_aggregate():
                unresolved = set(pending) | {x['id'] for x in world['unresolved'] if x['reason'] == 'unresolved_factor'}
                if not infer_aggregate or not unresolved:
                    return None
                if round_no == max_rounds:
                    return {**out, 'status': 'round_budget', 'pending': sorted(unresolved)}
                a = infer(D, gm, execute, nodes, calls, rows, basis, ctx, unresolved, affine_factors=affine_factors, joint_factors=joint_factors, symbolic_totals=symbolic_totals)
                D.require(ctx.problem.as_state() == state, 'unit context changed')
                ids = set(rows) | {c['id'] for c in calls}
                for r in a['rows']:
                    D.require(r['id'] not in ids, 'derived row ID collision')
                    ids.add(r['id'])
                D.require(len(model['rows']) + len(a['rows']) <= 256, 'aggregate row budget')
                out['aggregate_checks'] += a['checked']
                out['aggregate_receipts'].extend([{'round': round_no, **rec} for rec in a['receipts']])
                if joint_factors:
                    out['joint_receipts'].extend([{'round': round_no, **rec} for rec in a.get('joint_receipts', [])])
                    out['joint_checks'] += a.get('joint_checks', 0)
                if symbolic_totals:
                    out['symbolic_receipts'].extend([{'round': round_no, **rec} for rec in a.get('symbolic_receipts', [])])
                    out['symbolic_checks'] += a.get('symbolic_checks', 0)
                if a['status'] not in ('inferred', 'no_factor'):
                    return {**out, 'status': a['status']}
                model['rows'].extend(a['rows'])
                return True if a['rows'] else None

            def retain_partial_query():
                if symbolic_totals and world['proof'] is not None and (pending or world['status'] != 'query_proven'):
                    out['partial_query_proof'] = deepcopy(world['proof'])
            if not pending:
                if infer_aggregate:
                    agg = try_aggregate()
                    if agg is True:
                        continue
                    if agg is not None:
                        return agg
                retain_partial_query()
                out['status'] = world['status']
                out['unresolved'] = deepcopy(world['unresolved'])
                if world['status'] == 'query_proven':
                    out['status'] = 'conditional_affine_value'
                    out['conditional_value'] = world['proof']['value']
                    out['proof'] = world['proof']
                return out
            if round_no == max_rounds:
                return {**out, 'status': 'round_budget', 'pending': sorted(pending)}
            added = []
            for rid, c in pending.items():
                roles = c['roles']
                factor_proof = None
                if c['kind'] == 'convert':
                    src, dst = (roles['source'], roles['target'])
                    ans = gm.units.convert(F(1), nodes[src]['unit'], nodes[dst]['unit'], ctx, inner='1')
                    scale = F(1)
                    for step in ans['steps']:
                        scale *= D.rat(step['times'])
                    D.require(scale == F(ans['value']), 'non-multiplicative conversion not supported')
                else:
                    gm.rates.check_dependency(c['card'], c['dependency'], ctx=ctx)
                    for fixed, free in (('rate', 'extent'), ('extent', 'rate')):
                        p = known(roles[fixed])
                        if p is not None:
                            factor_proof = dict(role=fixed, node=roles[fixed], proof=p)
                            break
                    if factor_proof is None:
                        continue
                    src, dst = (roles[free], roles['total'])
                    ans = gm.rates.guarded_relate(c['card'], {fixed: D.rat(p['value']), free: F(1)}, 'total', dependency=c['dependency'], ctx=ctx)
                coefficient = F(ans['value'])
                D.require(execute(ans['prefix'].replace('負號 ', '減 0 ')) == coefficient, 'coefficient prefix mismatch')
                D.require(coefficient >= 0 and (c['kind'] != 'convert' or coefficient > 0), 'invalid scale')
                r = scaled_row(src, dst, coefficient, c)
                model['rows'].append(r)
                added.append(rid)
                out['receipts'].append(dict(call=rid, kind=c['kind'], round=round_no, source=c['source'], row=deepcopy(r), coefficient=str(coefficient), factor_proof=factor_proof, unit_probe=plain(ans), input_node=src, output_node=dst, note='unit-size coefficient evaluation; never a measured value'))
            D.require(ctx.problem.as_state() == state, 'unit context changed')
            for rid in added:
                del pending[rid]
            if not added:
                agg = try_aggregate()
                if agg is True:
                    continue
                if agg is not None:
                    return agg
                retain_partial_query()
                return {**out, 'status': 'unresolved_factor', 'pending': sorted(pending), 'unresolved': deepcopy(world['unresolved'])}
        raise AssertionError('unreachable')
    except (D.Refusal, gm.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as e:
        return {**out, 'status': 'unproved', 'reason': str(e)}
