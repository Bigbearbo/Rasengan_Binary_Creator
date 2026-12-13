# -*- coding: utf-8 -*-
from fractions import Fraction as F
from itertools import product
from math import prod

def _label(v):
    return isinstance(v, str) and 0 < len(v) <= 256 and bool(v.strip())

def affine_row(D, linearize, nodes, left, right):
    names = {k: 'l04var_' + str(i) for i, k in enumerate(sorted(nodes))}
    reverse = {v: k for k, v in names.items()}

    def convert(e, depth=0):
        D.require(depth <= 32, 'expression depth')
        if isinstance(e, dict):
            D.require(set(e) == {'node'} and e['node'] in names, 'unbound node')
            return names[e['node']]
        if isinstance(e, list):
            D.require(len(e) == 3 and e[0] in ('add', 'sub', 'mul'), 'unsupported expression')
            return [e[0], convert(e[1], depth + 1), convert(e[2], depth + 1)]
        return D.rat(e)
    L, R = (linearize(convert(left)), linearize(convert(right)))
    D.require(L is not None and R is not None, 'non-affine expression')
    a = D.add(L[0], R[0], F(-1))
    return {'terms': D.dumpvec({reverse[k]: v for k, v in a.items()}), 'rhs': str(R[1] - L[1])}

def inspect(D, comparison, linearize, execute, document, *, max_worlds=256):
    result = {'status': 'unproved', 'answer_authorized': False, 'semantics_verified': False, 'scope': 'conditional on supplied normalized rows and role candidates; not a source/feasibility proof'}
    try:
        D.require(type(max_worlds) is int and 1 <= max_worlds <= 4096, 'world budget')
        D.require(set(document) == {'nodes', 'rows', 'query', 'slots', 'relations', 'closed', 'dimensionless_units'}, 'document fields')
        nodes = document['nodes']
        D.require(isinstance(nodes, dict) and 0 < len(nodes) <= 192, 'node budget')
        identities = []
        for k, n in nodes.items():
            D.require(_label(k) and isinstance(n, dict) and (set(n) == set(D.FIELDS)) and all((_label(v) for v in n.values())), 'identity fields')
            identities.append(tuple((n[f] for f in D.FIELDS)))
        D.require(len(identities) == len(set(identities)), 'duplicate quantity identity')
        D.require(type(document['closed']) is bool, 'scope closure')
        dims = document['dimensionless_units']
        D.require(isinstance(dims, list) and all((_label(v) for v in dims)) and (len(dims) == len(set(dims))), 'dimensionless units')

        def vec(v, nonempty=True):
            D.require(isinstance(v, dict) and set(v) <= set(nodes), 'unbound vector')
            a = D.clean({k: D.rat(x) for k, x in v.items()})
            D.require(a or not nonempty, 'empty vector')
            return a
        q = vec(document['query'])
        D.require(len({nodes[k]['unit'] for k in q}) == 1, 'query unit mismatch')
        base = {}
        sources = {}
        D.require(isinstance(document['rows'], list) and len(document['rows']) <= 256, 'row budget')
        for r in document['rows']:
            D.require(set(r) == {'id', 'source', 'terms', 'rhs'} and _label(r['id']) and _label(r['source']) and (r['id'] not in base), 'row fields/source/id')
            base[r['id']] = (vec(r['terms'], False), D.rat(r['rhs']))
            sources[r['id']] = r['source']
        slots = document['slots']
        D.require(isinstance(slots, dict) and len(slots) <= 8, 'slot budget')
        domains = {}
        for s, d in sorted(slots.items()):
            D.require(_label(s) and set(d) == {'pool', 'match'}, 'slot fields')
            pool, match = (d['pool'], d['match'])
            D.require(isinstance(pool, list) and all((k in nodes for k in pool)) and (len(pool) == len(set(pool))) and (len(pool) <= 32), 'candidate pool')
            D.require(isinstance(match, dict) and {'unit', 'item', 'attribute'} <= set(match) <= set(D.FIELDS) and all((_label(v) for v in match.values())), 'candidate identity filter')
            domains[s] = sorted((k for k in pool if all((nodes[k][f] == v for f, v in match.items()))))
        relations = document['relations']
        D.require(isinstance(relations, list) and len(relations) <= 64, 'relation budget')
        used = set()
        ids = set(base)
        for r in relations:
            D.require(set(r) == {'id', 'source', 'kind', 'roles'} and _label(r['id']) and _label(r['source']) and (r['id'] not in ids), 'relation fields/source/id')
            ids.add(r['id'])
            sources[r['id']] = r['source']
            D.require(r['kind'] in ('add', 'mul') and r['kind'] in comparison.CARDS, 'unsupported comparison')
            D.require(set(r['roles']) == {'source', 'target', 'quantity'}, 'relation roles')
            for ref in r['roles'].values():
                D.require(isinstance(ref, dict) and (set(ref) == {'node'} or set(ref) == {'slot'}), 'reference fields')
                if 'node' in ref:
                    D.require(ref['node'] in nodes, 'unknown node')
                else:
                    D.require(ref['slot'] in slots, 'unknown slot')
                    used.add(ref['slot'])
        D.require(used == set(slots), 'unused role slots')
        result['document_sha256'] = D.fingerprint(document)
        result['domains'] = domains
        initial = D.Basis(base)
        if initial.conflict:
            w, b = initial.conflict
            p = {'value': str(b), 'weights': D.dumpvec(w)}
            D.check_proof(base, {}, p, execute)
            return {**result, 'status': 'base_contradictory', 'proof': p, 'sources': sorted({sources[i] for i in w})}
        if any((not v for v in domains.values())):
            return {**result, 'status': 'missing_binding', 'empty_slots': [s for s, v in domains.items() if not v]}
        total = prod(map(len, domains.values()))
        worlds = []

        def verify(rows, target, p):
            return D.check_proof(rows, target, p, execute)
        for ix, values in enumerate(product(*domains.values())):
            if ix >= max_worlds:
                break
            assignment = dict(zip(domains, values))
            rows = dict(base)
            blocked = []
            factors = {}
            pending = []
            for r in relations:
                bound = {k: ref['node'] if 'node' in ref else assignment[ref['slot']] for k, ref in r['roles'].items()}
                s, t, c = (bound[k] for k in ('source', 'target', 'quantity'))
                u = nodes[s]['unit']
                rid = r['id']
                if nodes[t]['unit'] != u or (r['kind'] == 'add' and nodes[c]['unit'] != u) or (r['kind'] == 'mul' and nodes[c]['unit'] not in dims):
                    blocked.append({'id': rid, 'reason': 'role_unit_mismatch'})
                    continue
                pending.append((r, bound))
            while pending:
                later = []
                progress = False
                basis = D.Basis(rows)
                if basis.conflict:
                    break
                for r, bound in pending:
                    rid = r['id']
                    args = {k: {'node': v} for k, v in bound.items()}
                    if r['kind'] == 'mul':
                        p, _ = basis.prove({bound['quantity']: F(1)})
                        if p is None:
                            later.append((r, bound))
                            continue
                        verify(rows, {bound['quantity']: F(1)}, p)
                        factors[rid] = {'node': bound['quantity'], 'proof': p}
                        args['quantity'] = p['value']

                    def fill(e):
                        if isinstance(e, list):
                            return [e[0], fill(e[1]), fill(e[2])]
                        D.require(e in args, 'unsupported relation template leaf')
                        return args[e]
                    template = comparison.CARDS[r['kind']]
                    row = affine_row(D, linearize, nodes, fill(template['left']), fill(template['right']))
                    rows[rid] = (vec(row['terms'], False), D.rat(row['rhs']))
                    progress = True
                pending = later
                if not progress:
                    break
            blocked.extend(({'id': r['id'], 'reason': 'unresolved_factor'} for r, b in pending))
            b = D.Basis(rows)
            w = {'assignment': assignment, 'rows': {k: {'terms': D.dumpvec(a), 'rhs': str(v), 'source': sources[k]} for k, (a, v) in rows.items()}, 'factor_proofs': factors, 'unresolved': blocked}
            if b.conflict:
                weights, rhs = b.conflict
                p = {'value': str(rhs), 'weights': D.dumpvec(weights)}
                verify(rows, {}, p)
                w.update(status='contradictory', proof=p)
            else:
                p, res = b.prove(q)
                if p is not None:
                    verify(rows, q, p)
                w.update(status='unresolved_relation' if blocked else 'query_proven' if p is not None else 'linear_insufficient', proof=p, residual=res)
            worlds.append(w)
        live = [w for w in worlds if w['status'] != 'contradictory']
        exhaustive = len(worlds) == total and document['closed']
        result.update(worlds=worlds, total_worlds=total, examined=len(worlds), surviving=len(live), enumeration_complete=exhaustive)
        if not exhaustive:
            status = 'open_scope' if len(worlds) == total else 'search_incomplete'
        elif not live:
            status = 'no_consistent_candidate_in_scope'
        elif any((w['status'] != 'query_proven' for w in live)):
            status = 'insufficient_or_unresolved'
        else:
            answers = sorted({w['proof']['value'] for w in live}, key=F)
            result['candidate_values'] = answers
            status = 'conditional_consensus' if len(answers) == 1 else 'ambiguous_value'
            if len(answers) == 1:
                result['conditional_value'] = answers[0]
        result['status'] = status
        result['remaining_choices'] = {s: sorted({w['assignment'][s] for w in live}) for s in domains}
        result['binding_unique_in_scope'] = exhaustive and len(live) == 1 and (not live[0]['unresolved'])
        return result
    except (D.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as e:
        return {**result, 'status': 'unproved', 'reason': str(e)}
