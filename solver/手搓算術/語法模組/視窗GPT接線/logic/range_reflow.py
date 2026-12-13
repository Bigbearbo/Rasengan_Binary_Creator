# -*- coding: utf-8 -*-
from fractions import Fraction as F
from .mixed_affine import project_mixed
from .affine_plans import minimal_forms

def _stronger(a, b, lower):
    return b is None or (F(a['value']) if lower else -F(a['value']), a['strict']) > (F(b['value']) if lower else -F(b['value']), b['strict'])

def _conflict(lo, hi):
    return lo is not None and hi is not None and (F(lo['value']) > F(hi['value']) or (F(lo['value']) == F(hi['value']) and (lo['strict'] or hi['strict'])))

def _endpoint(D, e):
    if e is None:
        return None
    D.require(isinstance(e, dict) and set(e) == {'value', 'strict'} and (type(e['strict']) is bool), 'invalid bound endpoint')
    return {'value': str(D.rat(e['value'])), 'strict': e['strict']}

def threshold_decision(lo, hi, op, t):
    if op in ('<=', '<'):
        neg = lambda x: None if x is None else {**x, 'value': str(-F(x['value']))}
        return threshold_decision(neg(hi), neg(lo), '>=' if op == '<=' else '>', -t)
    if lo is not None and (F(lo['value']) > t or (F(lo['value']) == t and (op == '>=' or lo['strict']))):
        return 'entailed'
    if hi is not None and (F(hi['value']) < t or (F(hi['value']) == t and (op == '>' or hi['strict']))):
        return 'refuted'
    return 'undetermined'

def inspect_ranges(D, B, gm, execute, document, bounds, *, threshold=None, max_size=3, max_checks=4096, max_forms=64, **options):
    return _inspect_projected(D, gm, execute, document, bounds, lambda: project_mixed(D, B, gm, execute, document, **options), threshold=threshold, max_size=max_size, max_checks=max_checks, max_forms=max_forms)

def _inspect_projected(D, gm, execute, document, bounds, project, *, query=None, threshold=None, max_size=3, max_checks=4096, max_forms=64, workspace=None):
    out = dict(status='unproved', answer_authorized=False, semantics_verified=False, domain_feasibility_proven=False, consensus_proven=False, optimality_proven=False)
    try:
        D.require(type(max_size) is int and 1 <= max_size <= 3, 'anchor size')
        D.require(type(max_checks) is int and 1 <= max_checks <= 20000 and (type(max_forms) is int) and (1 <= max_forms <= 128), 'search budget')
        p = project()
        out['projection'] = p
        if p['status'] not in ('conditional_affine_value', 'linear_insufficient', 'unresolved_factor', 'unresolved_relation'):
            return {**out, 'status': 'projection_not_ready', 'reason': p['status']}
        w = p['rounds'][-1]['worlds'][0]
        D.require(w['status'] in ('query_proven', 'linear_insufficient', 'unresolved_relation') and all((x['reason'] == 'unresolved_factor' for x in w['unresolved'])), 'blocked relation')
        nodes = document['nodes']
        q = D.clean({k: D.rat(v) for k, v in (document['query'] if query is None else query).items()})
        D.require(q and set(q) <= set(nodes) and (len({nodes[k]['unit'] for k in q}) == 1), 'query identity/unit')
        D.require(q and len({nodes[k]['scope'] for k in q}) == 1, 'query scope')
        scope = nodes[next(iter(q))]['scope']
        rows = {k: ({n: D.rat(v) for n, v in x['terms'].items()}, D.rat(x['rhs'])) for k, x in w['rows'].items()}
        base = D.Basis(rows) if workspace is None else workspace.bind(rows)
        D.require(base.conflict is None, 'inconsistent equality model')
        prove = base.prove if workspace is None else workspace.prove
        check = (lambda v, p: D.check_proof(rows, v, p, execute)) if workspace is None else workspace.check
        D.require(isinstance(bounds, list) and len(bounds) <= 32, 'bound budget')
        anchors = {}
        residuals = {}
        vectors = {}
        known_checks = []
        for b in bounds:
            D.require(isinstance(b, dict) and set(b) == {'id', 'source', 'terms', 'lower', 'upper'}, 'bound fields')
            i = b['id']
            D.require(isinstance(i, str) and bool(i.strip()) and (len(i) <= 256) and (i not in anchors) and isinstance(b['source'], str) and bool(b['source'].strip()) and (len(b['source']) <= 256), 'bound id/source')
            v = D.clean({k: D.rat(x) for k, x in b['terms'].items()})
            D.require(v and set(v) <= set(nodes) and (len({nodes[k]['unit'] for k in v}) == 1) and ({nodes[k]['scope'] for k in v} == {scope}), 'bound identity/unit/scope')
            lo, hi = (_endpoint(D, b['lower']), _endpoint(D, b['upper']))
            D.require(lo is not None or hi is not None, 'empty bound')
            anchors[i] = dict(id=i, source=b['source'], terms=D.dumpvec(v), lower=lo, upper=hi)
            vectors[i] = v
            if _conflict(lo, hi):
                return {**out, 'status': 'conditional_bound_conflict', 'conflicting_bound': anchors[i]}
            bp, res = prove(v)
            if bp is not None:
                check(v, bp)
                known_checks.append(dict(bound=anchors[i], proof=bp))
                e = dict(value=bp['value'], strict=False)
                if _conflict(lo, e) or _conflict(e, hi):
                    return {**out, 'status': 'conditional_bound_conflict', 'known_bound_conflict': known_checks[-1]}
            else:
                residuals[i] = {k: D.rat(x) for k, x in res.items()}
        qp, res = prove(q)
        if qp is not None:
            forms = [dict(coefficients={}, constant=qp['value'], constant_proof=qp, constant_prefix=check(q, qp))]
            checks, complete, limited = (0, 0, None)
        else:
            forms, checks, complete, limited = minimal_forms(D, base, rows, q, residuals, {k: D.rat(x) for k, x in res.items()}, execute, max_size=max_size, max_checks=max_checks, max_sets=max_forms, anchor_vectors=vectors, workspace=workspace)
        endpoints = {'lower': None, 'upper': None}
        receipts = []
        for f in forms:
            for side in endpoints:
                value = F(f['constant'])
                strict = False
                used = []
                for i, k in f['coefficients'].items():
                    k = F(k)
                    selected = side if k > 0 else 'upper' if side == 'lower' else 'lower'
                    e = anchors[i][selected]
                    if e is None:
                        break
                    value += k * F(e['value'])
                    strict |= e['strict']
                    used.append(dict(bound=i, side=selected, coefficient=str(k)))
                else:
                    e = dict(value=str(value), strict=strict, receipt=len(receipts))
                    receipts.append(dict(side=side, endpoint={k: v for k, v in e.items() if k != 'receipt'}, form=f, used=used))
                    if _stronger(e, endpoints[side], side == 'lower'):
                        endpoints[side] = e
        out.update(bounds=anchors, query=D.dumpvec(q), known_checks=known_checks, receipts=receipts, **endpoints, checks=checks, complete_through_size=complete, limited=limited, document_sha256=D.fingerprint(document))
        if _conflict(endpoints['lower'], endpoints['upper']):
            return {**out, 'status': 'conditional_bound_conflict'}
        out['status'] = 'conditional_range' if any((x is not None for x in endpoints.values())) else 'no_bound_found'
        if threshold is not None:
            D.require(isinstance(threshold, dict) and set(threshold) == {'op', 'value'} and (threshold['op'] in ('>', '>=', '<', '<=')), 'threshold format')
            t = D.rat(threshold['value'])
            out['threshold'] = dict(op=threshold['op'], value=str(t), decision=threshold_decision(endpoints['lower'], endpoints['upper'], threshold['op'], t))
        return out
    except (D.Refusal, gm.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as e:
        return {**out, 'status': 'unproved', 'reason': str(e)}
