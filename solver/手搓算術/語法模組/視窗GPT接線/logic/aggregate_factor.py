# -*- coding: utf-8 -*-
from fractions import Fraction as F
from copy import deepcopy

def member_forms(D, m, affine_factors):
    scale = D.rat(m['scale'])
    ev = {m['extent']: scale}
    tv = {m['total']: F(1)}
    if affine_factors:
        link = m['factor_relation']
        ev = D.scale(ev, D.rat(link['multiplier']))
        tv = D.add(tv, {m['extent']: scale}, -D.rat(link['offset']))
    return (ev, tv)

def kernel_weights(D, execute, directions):
    kernel = D.Basis(directions)
    D.require(kernel.conflict is None, 'homogeneous residual inconsistency')
    for rid, (v, _) in directions.items():
        span, _ = kernel.prove(v)
        D.require(span is not None, 'residual span unavailable')
        D.check_proof(directions, v, span, execute)
        weights = D.add({rid: F(1)}, {k: D.rat(w) for k, w in span['weights'].items()}, F(-1))
        if weights:
            yield (rid, weights)

def infer(D, gm, execute, nodes, calls, rows, basis, ctx, unresolved, *, affine_factors=False, joint_factors=False, symbolic_totals=False):
    D.require(gm.comparison.CARDS['mul'] == {'left': 'target', 'right': ['mul', 'source', 'quantity']}, 'multiplication card changed; review distributive inference')

    def proof(v):
        p, res = basis.prove(v)
        if p is not None:
            D.check_proof(rows, v, p, execute)
        return (p, res)

    def residual(v):
        _, r = basis.prove(v)
        return {k: D.rat(x) for k, x in (r or {}).items()}

    def plain(v):
        if isinstance(v, F):
            return str(v)
        if isinstance(v, dict):
            return {k: plain(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)):
            return [plain(x) for x in v]
        return v
    buckets = {}
    groups = []
    receipts = []
    derived = []
    attachments = []
    checked = 0
    for c in calls:
        if c['kind'] not in ('rate', 'mul'):
            continue
        if not affine_factors and c['id'] not in unresolved:
            continue
        r = c['roles']
        kind = c['kind']
        f, e, t = tuple((r[k] for k in ('rate', 'extent', 'total'))) if kind == 'rate' else (r['quantity'], r['source'], r['target'])
        if len({nodes[n]['scope'] for n in (f, e, t)}) != 1:
            continue
        p, res = proof({f: F(1)})
        if p is not None:
            continue
        key = (kind, nodes[f]['scope'], nodes[f]['unit'], nodes[t]['unit'])
        if kind == 'rate':
            dep = c['dependency']
            key += (c['card']['entity'], dep['rate_numerator']['kind'], dep['extent']['entity'], dep['requested']['world'])
        pivot = D.rat(res[min(res)]) if affine_factors else F(1)
        direction = tuple(sorted(((k, str(D.rat(v) / pivot)) for k, v in res.items()))) if affine_factors else tuple(sorted(res.items()))
        key += (direction,)
        for g in buckets.get(key, []):
            a = pivot / g['pivot'] if affine_factors else F(1)
            eq = D.add({f: F(1)}, {g['factor']: F(1)}, -a)
            p, _ = proof(eq)
            if p is not None and (affine_factors or D.rat(p['value']) == 0):
                break
        else:
            g = {'factor': f, 'members': [], 'pivot': pivot, 'family': key[:-1]}
            buckets.setdefault(key, []).append(g)
            groups.append(g)
            a = F(1)
            eq = {}
            p = {'value': '0', 'weights': {}}
            D.check_proof(rows, eq, p, execute)
        b = D.rat(p['value'])
        scale = F(1)
        probe = None
        if kind == 'rate':
            gm.rates.check_dependency(c['card'], c['dependency'], ctx=ctx)
            probe = gm.rates.guarded_relate(c['card'], {'rate': F(1), 'extent': F(1)}, 'total', dependency=c['dependency'], ctx=ctx)
            scale = F(probe['value'])
            product = F(1)
            for step in probe['steps']:
                if 'times' in step:
                    product *= D.rat(step['times'])
                else:
                    D.require(step.get('strategy') == 'literal_same_unit', 'unsupported rate scale step')
            D.require(scale == product and scale > 0 and (execute(probe['prefix']) == scale), 'rate scale mismatch')
        link = {'terms': D.dumpvec(eq), 'proof': p}
        if affine_factors:
            link.update(multiplier=str(a), offset=str(b))
        g['members'].append(dict(call=c['id'], kind=kind, source=c['source'], factor=f, extent=e, total=t, scale=str(scale), probe=plain(probe), **{'factor_relation': link} if affine_factors else {'equality': link}))
    for g in groups:
        if affine_factors and (not any((m['call'] in unresolved for m in g['members']))):
            continue
        members = {m['call']: m for m in g['members']}
        forms = {}
        directions = {}
        for rid, m in members.items():
            ev, tv = member_forms(D, m, affine_factors)
            forms[rid] = (ev, tv)
            er, tr = (residual(ev), residual(tv))
            directions[rid] = ({**{'E:' + k: v for k, v in er.items()}, **{'T:' + k: v for k, v in tr.items()}}, F(0))
        group_values = []
        group_start = len(receipts)
        for rid, weights in kernel_weights(D, execute, directions):
            ev, tv = ({}, {})
            for k, w in weights.items():
                ev = D.add(ev, forms[k][0], w)
                tv = D.add(tv, forms[k][1], w)
            ep, _ = proof(ev)
            tp, _ = proof(tv)
            D.require(ep is not None and tp is not None, 'aggregate residual proof mismatch')
            den, num = (D.rat(ep['value']), D.rat(tp['value']))
            checked += 1
            rec = dict(factor=g['factor'], weights=D.dumpvec(weights), members=deepcopy([members[k] for k in sorted(weights)]), extent={'terms': D.dumpvec(ev), 'proof': ep}, total={'terms': D.dumpvec(tv), 'proof': tp}, status='undetermined_zero_extent')
            if den == 0:
                if num != 0:
                    rec['status'] = 'conditional_relation_conflict'
                    receipts.append(rec)
                    return {'status': rec['status'], 'rows': [], 'receipts': receipts, 'checked': checked}
            else:
                ans = gm.comparison.relate('mul', {'source': den, 'target': num}, 'quantity')
                value = F(ans['value'])
                D.require(den * value == num and execute(ans['prefix']) == value, 'aggregate factor calculation mismatch')
                rec.update(status='factor_proven', value=str(value), prefix=ans['prefix'])
                if members[rid]['kind'] == 'rate' and value < 0:
                    rec['status'] = 'rate_domain_conflict'
                    receipts.append(rec)
                    return {'status': rec['status'], 'rows': [], 'receipts': receipts, 'checked': checked}
                group_values.append(value)
            receipts.append(rec)
        if len(set(group_values)) > 1:
            return {'status': 'conditional_relation_conflict', 'rows': [], 'receipts': receipts, 'checked': checked}
        if group_values:
            support = [x for x in receipts[group_start:] if x['status'] == 'factor_proven']
            rid = 'derived:aggregate:' + D.fingerprint(support)[:32]
            derived.append(dict(id=rid, source=('derived:affine_factor:' if affine_factors else 'derived:common_factor:') + rid.rsplit(':', 1)[1], terms={g['factor']: '1'}, rhs=str(group_values[0])))
            attachments.append((rid, support))
    if joint_factors and (not derived):
        from .joint_factor import infer_joint
        j = infer_joint(D, execute, rows, basis, groups, unresolved, proof, residual, member_forms, kernel_weights)
        result = {**j, 'receipts': receipts, 'checked': checked, 'joint_receipts': j['receipts'], 'joint_checks': j['checked']}
        if symbolic_totals and j['status'] == 'no_factor':
            symbolic = infer_joint(D, execute, rows, basis, groups, unresolved, proof, residual, member_forms, kernel_weights, symbolic_totals=True)
            result.update(status=symbolic['status'], rows=symbolic['rows'], symbolic_receipts=symbolic['receipts'], symbolic_checks=symbolic['checked'])
        return result
    for rid, support in attachments:
        for rec in support:
            rec['derived_row'] = rid
    return {'status': 'inferred' if derived else 'no_factor', 'rows': derived, 'receipts': receipts, 'checked': checked}
