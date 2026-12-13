# -*- coding: utf-8 -*-
from fractions import Fraction as F

def _tree(xs):
    if len(xs) == 1:
        return xs[0]
    m = len(xs) // 2
    return ['add', _tree(xs[:m]), _tree(xs[m:])]

def plan(D, B, gm, execute, document, *, ctx=None, max_calls=256, max_prefix_chars=16384):
    out = {'status': 'unproved', 'answer_authorized': False, 'semantics_verified': False, 'scope': 'conditional on host-grounded rows, roles, dependencies and unit context'}
    try:
        D.require(type(max_calls) is int and 1 <= max_calls <= 2048, 'call budget')
        D.require(type(max_prefix_chars) is int and 128 <= max_prefix_chars <= 131072, 'prefix budget')
        D.require(set(document) == {'nodes', 'rows', 'query', 'calls', 'dimensionless_units'}, 'document fields')
        nodes = document['nodes']
        D.require(isinstance(nodes, dict) and 0 < len(nodes) <= 192, 'node budget')

        def label(x):
            return isinstance(x, str) and bool(x.strip()) and (len(x) <= 256)
        ids = []
        for k, n in nodes.items():
            D.require(label(k) and set(n) == set(D.FIELDS) and all((label(v) for v in n.values())), 'quantity identity')
            ids.append(tuple((n[f] for f in D.FIELDS)))
        D.require(len(ids) == len(set(ids)), 'duplicate quantity identities')

        def vector(v):
            D.require(isinstance(v, dict) and set(v) <= set(nodes), 'unbound vector')
            return D.clean({k: D.rat(c) for k, c in v.items()})
        q = vector(document['query'])
        D.require(q and len({nodes[k]['unit'] for k in q}) == 1, 'query unit')
        dims = document['dimensionless_units']
        D.require(isinstance(dims, list) and all((label(v) for v in dims)) and (len(dims) == len(set(dims))), 'dimensionless units')
        rows = {}
        sources = {}
        prefixes = {}
        derived = {}
        expanded = True
        D.require(isinstance(document['rows'], list) and len(document['rows']) <= 256, 'row budget')
        for r in document['rows']:
            D.require(set(r) == {'id', 'source', 'terms', 'rhs'} and label(r['id']) and label(r['source']) and (r['id'] not in rows) and (not r['id'].startswith('@')), 'row fields')
            a = vector(r['terms'])
            D.require(len({nodes[k]['unit'] for k in a}) <= 1, 'affine rows must be normalized to one unit')
            v = D.rat(r['rhs'])
            rows[r['id']] = (a, v)
            sources[r['id']] = r['source']
            prefixes[r['id']] = D._lit(v)
        calls = document['calls']
        D.require(isinstance(calls, list) and len(calls) <= 96, 'relation budget')
        seen = set(rows)
        blocked = {}
        by_id = {}
        ctx = ctx if ctx is not None else gm.units.UnitContext()
        unit_state = ctx.problem.as_state()
        for c in calls:
            kind = c['kind']
            fields = {'id', 'source', 'kind', 'roles'}
            if kind == 'rate':
                fields |= {'card', 'dependency'}
            D.require(set(c) == fields and label(c['id']) and (not c['id'].startswith('@')) and label(c['source']) and (c['id'] not in seen), 'call fields/id')
            seen.add(c['id'])
            by_id[c['id']] = c
            role_names = {'rate': {'rate', 'extent', 'total'}, 'convert': {'source', 'target'}}.get(kind, {'source', 'target', 'quantity'})
            D.require(kind in ('rate', 'convert', 'add', 'mul') and (kind not in ('add', 'mul') or kind in gm.comparison.CARDS), 'unsupported relation')
            roles = c['roles']
            D.require(set(roles) == role_names and all((k in nodes for k in roles.values())) and (len(set(roles.values())) == len(roles)), 'distinct bound roles')
            try:
                u = {k: nodes[n]['unit'] for k, n in roles.items()}
                if kind == 'rate':
                    card = c['card']
                    dep = c['dependency']
                    D.require(u == {'rate': card['numerator_unit'] + ' per ' + card['basis_unit'], 'extent': card['extent_unit'], 'total': card['total_unit']}, 'rate role unit mismatch')
                    D.require(nodes[roles['rate']]['item'] == card['entity'] and nodes[roles['total']]['item'] == card['entity'] and (nodes[roles['extent']]['item'] == dep['extent']['entity']), 'rate role entity mismatch')
                    gm.rates.check_dependency(card, dep, ctx=ctx)
                elif kind == 'convert':
                    a, b = (nodes[roles[k]] for k in ('source', 'target'))
                    D.require(all((a[k] == b[k] for k in D.FIELDS if k != 'unit')), 'conversion must be the same quantity identity')
                    gm.units.convert(F(1), u['source'], u['target'], ctx)
                else:
                    D.require(u['source'] == u['target'] and (u['quantity'] == u['source'] if kind == 'add' else u['quantity'] in dims), 'comparison role unit mismatch')
            except gm.Refusal as e:
                blocked[c['id']] = e.as_dict()
            except (D.Refusal, KeyError, TypeError, ValueError, AttributeError) as e:
                blocked[c['id']] = {'status': 'unsupported', 'reason': str(e)}
        out['document_sha256'] = D.fingerprint(document)
        out['problem_units'] = unit_state
        enc = {k: 'goalvar_' + str(i) for i, k in enumerate(sorted(nodes))}
        dec = {v: k for k, v in enc.items()}
        support = []
        for k, (a, v) in rows.items():
            if a:
                support.append({'left': _tree([enc[n] for n in sorted(a)]), 'right': '0', 'id': k})
        for c in calls:
            support.append({'left': _tree([enc[n] for n in sorted(c['roles'].values())]), 'right': '0', 'id': c['id']})
        connected, needed = B.closure(support, _tree([enc[n] for n in sorted(q)]))
        related = {dec[n] for n in needed}
        related_ids = {r['id'] for r in connected}
        out['goal_closure'] = sorted(related)
        out['requirements'] = {n: [{'call': c['id'], 'solve_role': r, 'needs': sorted((v for s, v in c['roles'].items() if s != r))} for c in calls if c['id'] in related_ids for r, v in c['roles'].items() if v == n] for n in sorted(related)}
        checked = set()
        attempts = 0
        reasons = {}
        steps = []

        def proof_for(basis, target):
            nonlocal expanded
            p, _ = basis.prove(target)
            if p is None:
                return None
            verified = D.check_proof(rows, target, p, execute)
            parts = [prefixes[r] if D.rat(w) == 1 else f'乘 {D._lit(D.rat(w))} {prefixes[r]}' for r, w in p['weights'].items() if rows[r][1] or r in derived]
            if sum(map(len, parts)) + 4 * len(parts) <= max_prefix_chars:
                pre = D._balanced(parts)
            else:
                pre = verified
                expanded = False
            pre = pre.replace('負號 ', '減 0 ')
            if len(pre) > max_prefix_chars:
                pre = D._lit(D.rat(p['value'])).replace('負號 ', '減 0 ')
                expanded = False
            D.require(execute(pre) == D.rat(p['value']), 'proof prefix mismatch')
            return {'value': p['value'], 'proof': p, 'prefix': pre}

        def finish(status, **extra):
            D.require(ctx.problem.as_state() == unit_state, 'unit context changed during planning')
            return {**out, 'status': status, 'steps': steps, 'checked_calls': sorted(checked), 'blocked_calls': blocked, 'unchecked_calls': sorted(set(by_id) - checked - set(blocked)), 'attempts': attempts, 'call_failures': reasons, 'prefix_expanded_within_budget': expanded, **extra}
        while True:
            base = D.Basis(rows)
            if base.conflict:
                w, v = base.conflict
                p = {'value': str(v), 'weights': D.dumpvec(w)}
                D.check_proof(rows, {}, p, execute)
                return finish('conditional_contradiction', proof=p, rows={k: {'terms': D.dumpvec(a), 'rhs': str(b), 'source': sources[k]} for k, (a, b) in rows.items()})
            cache = {}

            def get(k):
                if k not in cache:
                    cache[k] = proof_for(base, {k: F(1)})
                return cache[k]
            progress = False
            for c in calls:
                rid = c['id']
                kind = c['kind']
                roles = c['roles']
                if rid in checked or rid in blocked:
                    continue
                available = {r: p for r, k in roles.items() if (p := get(k)) is not None}
                missing = set(roles) - set(available)
                if len(missing) > 1 or (rid not in related_ids and missing):
                    continue
                if attempts >= max_calls:
                    break
                target = next(iter(missing)) if missing else 'total' if kind == 'rate' else 'target'
                inputs = {r: p for r, p in available.items() if r != target}
                known = {r: D.rat(p['value']) for r, p in inputs.items()}
                pres = {r: p['prefix'] for r, p in inputs.items()}
                attempts += 1
                try:
                    if kind == 'rate':
                        ans = gm.rates.guarded_relate(c['card'], known, target, dependency=c['dependency'], prefixes=pres, ctx=ctx)
                    elif kind == 'convert':
                        r = next(iter(inputs))
                        ans = gm.units.convert(known[r], nodes[roles[r]]['unit'], nodes[roles[target]]['unit'], ctx, inner=pres[r])
                    else:
                        ans = gm.comparison.relate(kind, known, target, prefixes=pres)
                except gm.Refusal as e:
                    reasons[rid] = e.as_dict()
                    if e.status == gm.INCONSISTENT:
                        return finish('conditional_relation_conflict', relation=rid, source=c['source'], inputs=inputs, reason=e.as_dict())
                    continue
                v = F(ans['value'])
                pre = ans['prefix'].replace('負號 ', '減 0 ')
                D.require(execute(pre) == v, 'existing relation executor disagrees')
                receipt = {'call': rid, 'source': c['source'], 'kind': kind, 'solve_role': target, 'node': roles[target], 'inputs': inputs, 'value': str(v), 'prefix': pre, 'checked_existing': not bool(missing)}
                if kind == 'rate':
                    receipt['unit_dependency'] = ans['unit_dependency']
                    receipt['unit_steps'] = ans['steps']
                if kind == 'convert':
                    receipt['unit_steps'] = ans['steps']
                if not missing and D.rat(available[target]['value']) != v:
                    return finish('conditional_relation_conflict', relation=rid, source=c['source'], calculation=receipt, existing=available[target])
                checked.add(rid)
                reasons.pop(rid, None)
                steps.append(receipt)
                if missing:
                    k = '@' + rid
                    receipt['derived_row'] = k
                    rows[k] = ({roles[target]: F(1)}, v)
                    sources[k] = c['source']
                    prefixes[k] = pre
                    derived[k] = receipt
                    progress = True
                    break
            if not progress:
                break
        base = D.Basis(rows)
        p = proof_for(base, q)
        used = set()
        todo = list(p['proof']['weights']) if p else []
        while todo:
            r = todo.pop()
            if r in used:
                continue
            used.add(r)
            if r in derived:
                for x in derived[r]['inputs'].values():
                    todo.extend(x['proof']['weights'])
        missing = {k: nodes[k] for k in sorted(related) if base.prove({k: F(1)})[0] is None}
        partial = bool(set(by_id) - checked)
        status = ('conditional_value_partial' if partial else 'conditional_value') if p else 'budget_exhausted' if attempts >= max_calls else 'unresolved_goal'
        return finish(status, result=p, missing_related=missing, used_rows=sorted(used), used_sources=sorted({sources[k] for k in used}), rows={k: {'terms': D.dumpvec(a), 'rhs': str(b), 'source': sources[k]} for k, (a, b) in rows.items()}, proof_path=[s['call'] for s in steps if s.get('derived_row') in used], limitation='one-unknown call propagation; does not solve general coupled nonlinear systems or establish source truth')
    except (D.Refusal, gm.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as e:
        return {**out, 'status': 'unproved', 'reason': str(e)}
