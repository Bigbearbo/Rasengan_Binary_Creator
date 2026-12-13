# -*- coding: utf-8 -*-
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F

def infer_joint(D, execute, rows, basis, groups, unresolved, proof, residual, member_forms, kernel_weights, *, symbolic_totals=False):
    families = defaultdict(list)
    for g in groups:
        families[g['family']].append(g)
    receipts = []
    derived = []
    working = dict(rows)
    working_basis = basis
    attachments = []
    checked = 0
    for family in families.values():
        if len(family) < 2 and (not symbolic_totals) or not any((m['call'] in unresolved for g in family for m in g['members'])):
            continue
        forms = {}
        directions = {}
        members = {}
        for g in family:
            f = g['factor']
            for m in g['members']:
                rid = m['call']
                ev, tv = member_forms(D, m, True)
                forms[rid] = (f, ev, tv)
                members[rid] = m
                directions[rid] = ({**{f'E{len(f)}:{f}:{k}': v for k, v in residual(ev).items()}, **({} if symbolic_totals else {'T:' + k: v for k, v in residual(tv).items()})}, F(0))
        for _, weights in kernel_weights(D, execute, directions):
            evs = {}
            tv = {}
            for rid, w in weights.items():
                f, ev, t = forms[rid]
                evs[f] = D.add(evs.get(f, {}), ev, w)
                tv = D.add(tv, t, w)
            coeffs = {}
            certs = {}
            for f, ev in sorted(evs.items()):
                ep, _ = proof(ev)
                D.require(ep is not None, 'joint extent residual mismatch')
                coeffs[f] = D.rat(ep['value'])
                certs[f] = {'terms': D.dumpvec(ev), 'proof': ep}
            tp, tr = proof(tv)
            if symbolic_totals:
                lhs = D.add(D.clean(coeffs), tv, F(-1))
                rhs = F(0)
            else:
                D.require(tp is not None, 'joint total residual mismatch')
                lhs = D.clean(coeffs)
                rhs = D.rat(tp['value'])
            checked += 1
            rec = dict(weights=D.dumpvec(weights), members=[{**deepcopy(members[k]), 'representative': forms[k][0]} for k in sorted(weights)], extents=certs, total={'terms': D.dumpvec(tv), 'proof': tp}, terms=D.dumpvec(lhs), rhs=str(rhs))
            if symbolic_totals:
                rec.update(mode='symbolic_total', total_residual=tr)
            prev, _ = working_basis.prove(lhs)
            if prev is not None:
                D.check_proof(working, lhs, prev, execute)
                rec['existing_proof'] = prev
                rec['status'] = 'redundant' if F(prev['value']) == rhs else 'conditional_relation_conflict'
                receipts.append(rec)
                if rec['status'] == 'conditional_relation_conflict':
                    return dict(status=rec['status'], rows=[], receipts=receipts, checked=checked)
                continue
            rec['status'] = 'relation_proven'
            rid = ('derived:symbolic_total:' if symbolic_totals else 'derived:joint:') + D.fingerprint(rec)[:32]
            D.require(rid not in working, 'joint row ID collision')
            for v in lhs.values():
                D.rat(str(v))
            derived.append(dict(id=rid, source=('derived:symbolic_total:' if symbolic_totals else 'derived:joint_factor:') + rid.rsplit(':', 1)[1], terms=rec['terms'], rhs=rec['rhs']))
            rec['proposed_row'] = rid
            receipts.append(rec)
            attachments.append((rid, rec))
            working[rid] = (lhs, rhs)
            working_basis = D.Basis(working)
            D.require(working_basis.conflict is None, 'unexpected joint basis conflict')
    for rid, rec in attachments:
        rec['derived_row'] = rid
    return dict(status='inferred' if derived else 'no_factor', rows=derived, receipts=receipts, checked=checked)
