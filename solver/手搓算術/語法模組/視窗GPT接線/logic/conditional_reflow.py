# -*- coding: utf-8 -*-
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from math import prod
from .mixed_affine import project_mixed
from .range_reflow import _inspect_projected
from .range_workspace import RoundWorkspace
OPS = {'>': '<=', '>=': '<', '<': '>=', '<=': '>'}
READY = {'conditional_range', 'no_bound_found'}

def inspect_conditions(D, B, gm, execute, document, bounds, rules, *, threshold=None, max_cases=16, **options):
    out = dict(status='unproved', answer_authorized=False, semantics_verified=False, domain_feasibility_proven=False, consensus_proven=False, branches=[])
    try:
        D.require(type(max_cases) is int and 1 <= max_cases <= 64, 'case budget')
        D.require(isinstance(rules, list) and len(rules) <= 6, 'rule budget')
        D.require(isinstance(bounds, list), 'bound list')
        d = deepcopy(document)
        bs = deepcopy(bounds)
        rules = deepcopy(rules)
        nodes = d['nodes']
        q = d['query']
        scope = {nodes[k]['scope'] for k in q}
        D.require(q and len(scope) == 1, 'query scope')

        def label(x):
            return isinstance(x, str) and bool(x.strip()) and (len(x) <= 120)

        def vec(v):
            D.require(isinstance(v, dict) and set(v) <= set(nodes), 'unbound form')
            a = D.clean({k: D.rat(x) for k, x in v.items()})
            D.require(a and {nodes[k]['scope'] for k in a} == scope and (len({nodes[k]['unit'] for k in a}) == 1), 'form scope/unit')
            return D.dumpvec(a)
        vec(q)
        ids = [x['id'] for x in d['rows'] + d['calls'] + bs]
        D.require(all((isinstance(i, str) and (not i.startswith('L27:')) for i in ids)), 'reserved ID')
        used = set(ids)
        seen = set()
        for r in rules:
            D.require(set(r) == {'id', 'source', 'guard', 'then', 'otherwise'} and label(r['id']) and label(r['source']) and (r['id'] not in seen), 'rule ID/source')
            seen.add(r['id'])
            g = r['guard']
            D.require(set(g) == {'terms', 'op', 'value'} and g['op'] in OPS, 'guard format')
            g['terms'] = vec(g['terms'])
            g['value'] = str(D.rat(g['value']))
            for arm in (r['then'], r['otherwise']):
                if arm is None:
                    D.require(r['then'] is not None, 'missing then arm')
                    continue
                D.require(set(arm) == {'rows', 'calls'} and isinstance(arm['rows'], list) and isinstance(arm['calls'], list), 'arm format')
                for x in arm['rows'] + arm['calls']:
                    D.require(label(x['id']) and (not x['id'].startswith('L27:')) and label(x['source']) and (x['id'] not in used), 'arm row/call ID/source')
                    used.add(x['id'])
                for x in arm['rows']:
                    vec(x['terms'])
                    D.rat(x['rhs'])
                for x in arm['calls']:
                    roles = x['roles']
                    D.require(roles and set(roles.values()) <= set(nodes) and ({nodes[k]['scope'] for k in roles.values()} == scope), 'arm call scope')
        out.update(document_sha256=D.fingerprint(document), bounds_sha256=D.fingerprint(bounds), rules=rules)

        def project(doc):
            return project_mixed(D, B, gm, execute, doc, **options)

        def checker(doc, b, p):
            ws = RoundWorkspace(D, execute, 128, support_closure=B.closure)

            def check(terms, t=None):
                result = _inspect_projected(D, gm, execute, doc, b, lambda: p, query=terms, threshold=t, workspace=ws)
                return {k: v for k, v in result.items() if k != 'projection'}
            return check

        def equality_conflict(p):
            a = p.get('original_plan', {})
            if a.get('status') != 'conditional_contradiction':
                return None
            rs = {k: ({n: D.rat(c) for n, c in v['terms'].items()}, D.rat(v['rhs'])) for k, v in a['rows'].items()}
            D.check_proof(rs, {}, a['proof'], execute)
            return dict(kind='equality', proof=a['proof'])
        p = project(d)
        out['base_projection'] = p
        check = checker(d, bs, p)
        conflict = equality_conflict(p)
        if conflict:
            return {**out, 'status': 'conditional_rule_conflict', 'conflict': conflict}
        base = check(q, threshold)
        out['base_query'] = base
        if base['status'] == 'conditional_bound_conflict':
            return {**out, 'status': 'conditional_rule_conflict', 'conflict': base}
        if base['status'] not in READY:
            return {**out, 'status': 'base_not_ready', 'reason': base['status']}
        choices = []
        out['guard_checks'] = []
        for r in rules:
            g = r['guard']
            a = check(g['terms'], {k: g[k] for k in ('op', 'value')})
            out['guard_checks'].append(dict(rule=r['id'], proof=a))
            if a['status'] == 'conditional_bound_conflict':
                return {**out, 'status': 'conditional_rule_conflict', 'conflict': a}
            if a['status'] not in READY:
                return {**out, 'status': 'base_not_ready', 'reason': a['status']}
            decision = a['threshold']['decision']
            choices.append([True] if decision == 'entailed' else [False] if decision == 'refuted' else [False, True])
        out['case_count'] = prod(map(len, choices))
        if out['case_count'] > max_cases:
            return {**out, 'status': 'case_budget'}
        for truth in product(*choices):
            work = deepcopy(d)
            local = deepcopy(bs)
            assumed = []
            for r, t in zip(rules, truth):
                g = r['guard']
                op = g['op'] if t else OPS[g['op']]
                e = dict(value=g['value'], strict=op in ('>', '<'))
                b = dict(id='L27:guard:' + r['id'], source='hypothetical:' + r['id'], terms=g['terms'], lower=e if op in ('>', '>=') else None, upper=e if op in ('<', '<=') else None)
                local.append(b)
                assumed.append(b)
                arm = r['then'] if t else r['otherwise']
                if arm is not None:
                    work['rows'].extend(arm['rows'])
                    work['calls'].extend(arm['calls'])
            p = project(work)
            rec = dict(truth=dict(zip((r['id'] for r in rules), truth)), assumptions=assumed, document_sha256=D.fingerprint(work), projection=p, checks=[])
            out['branches'].append(rec)
            conflict = equality_conflict(p)
            if conflict:
                rec.update(status='excluded', conflict=conflict)
                continue
            check = checker(work, local, p)
            target = check(q, threshold)
            rec['query'] = target
            rec['checks'] = [check(x['terms']) for x in local]
            bad = next((x for x in [target] + rec['checks'] if x['status'] == 'conditional_bound_conflict'), None)
            if bad is not None:
                rec.update(status='excluded', conflict=bad)
                continue
            if any((x['status'] not in READY for x in [target] + rec['checks'])):
                rec['status'] = 'unresolved'
                continue
            rec['status'] = 'retained'
            lo, hi = (target['lower'], target['upper'])
            if lo is not None and hi is not None and (F(lo['value']) == F(hi['value'])) and (not lo['strict']) and (not hi['strict']):
                rec['conditional_value'] = lo['value']
            if threshold is not None:
                rec['conditional_decision'] = target['threshold']['decision']
        retained = [b for b in out['branches'] if b['status'] != 'excluded']
        if not retained:
            return {**out, 'status': 'conditional_rule_conflict'}
        out['possible_truth'] = {r['id']: sorted({b['truth'][r['id']] for b in retained}) for r in rules}
        values = [b.get('conditional_value') for b in retained]
        decisions = [b.get('conditional_decision') for b in retained]
        if None not in values and len(set(values)) == 1:
            out.update(conditional_value=values[0], declared_cases_agree=True)
        if threshold is not None and None not in decisions and ('undetermined' not in decisions) and (len(set(decisions)) == 1):
            out.update(conditional_decision=decisions[0], declared_cases_agree=True)
        return {**out, 'status': 'conditional_rule_value' if 'conditional_value' in out else 'conditional_rule_decision' if 'conditional_decision' in out else 'conditional_rule_candidates'}
    except (D.Refusal, gm.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as exc:
        return {**out, 'status': 'unproved', 'reason': str(exc)}
