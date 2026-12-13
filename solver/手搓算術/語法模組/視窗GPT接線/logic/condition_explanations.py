# -*- coding: utf-8 -*-
from copy import deepcopy
from itertools import combinations, product
from .branch_range import branches_ready
from .logic_batch import inspect_logic_batch
from .signed_logic import literals

def explain(D, B, gm, execute, document, bounds, rules, links, *, target, premises=None, eligible=None, max_patterns=729, **options):
    out = dict(status='blocked', conditional_only=True, answer_authorized=False, domain_feasibility_proven=False, event_occurrence_verified=False)
    try:
        req = D.require
        req(type(max_patterns) is int and 1 <= max_patterns <= 729, 'pattern budget')
        req(isinstance(rules, list) and len(rules) <= 6, 'rule budget')
        names = {r['id'] for r in rules}
        req(all((isinstance(n, str) and n.strip() for n in names)) and len(names) == len(rules), 'guard IDs')
        ps = [] if premises is None else deepcopy(premises)
        if ps != []:
            literals(D, ps, names)
        avail = sorted(names) if eligible is None else deepcopy(eligible)
        req(isinstance(avail, list) and all((isinstance(n, str) and n in names for n in avail)) and (len(set(avail)) == len(avail)), 'eligible guards')
        req(isinstance(target, dict) and isinstance(target.get('source'), str) and (0 < len(target['source'].strip()) <= 120), 'target/source')
        kind = target.get('kind')
        req(kind in ('logic', 'threshold'), 'target kind')
        req(not {'goal', 'threshold', 'observations'} & set(options), 'target options collision')
        if kind == 'logic':
            req(set(target) == {'kind', 'source', 'clauses'}, 'logic target fields')
            clauses = target['clauses']
            req(isinstance(clauses, list) and 1 <= len(clauses) <= 16, 'logical goal clause budget')
            for c in clauses:
                literals(D, c, names)
            args = dict(goal=dict(source=target['source'], clauses=clauses))
        else:
            req(set(target) == {'kind', 'source', 'op', 'value'} and target['op'] in ('<', '<=', '>', '>='), 'threshold fields')
            req(type(target['value']) in (int, str), 'threshold value type')
            args = dict(threshold=dict(op=target['op'], value=str(D.rat(target['value']))))
        parent = inspect_logic_batch(D, B, gm, execute, document, bounds, rules, links, **args, **options)
        out.update(parent=parent, parent_sha256=D.fingerprint(parent), target=deepcopy(target), premises=ps)
        remaining, reason = branches_ready(parent)
        if remaining is None:
            return {**out, 'reason': reason}
        if kind == 'logic':
            g = parent.get('logic_goal', {})
            req(g.get('status') == 'conditional_logical_goal', 'logical goal not ready')
            vals = {x['branch']: 'entailed' if x['value'] else 'refuted' for x in g['branches']}
        else:
            vals = {i: b.get('conditional_decision', 'undetermined') for i, b in remaining}

        def matches(b, terms):
            return all((b['truth'][n] is v for n, v in terms))

        def ref(i, b):
            return dict(branch=i, truth=deepcopy(b['truth']), branch_sha256=D.fingerprint(b), document_sha256=b['document_sha256'])
        selected = [(i, b) for i, b in remaining if matches(b, ps)]
        out['excluded_matching_premises'] = [ref(i, b) for i, b in enumerate(parent['branches']) if b['status'] == 'excluded' and matches(b, ps)]
        if not selected:
            return {**out, 'status': 'premise_excluded', 'reason': 'no_retained_matching_case'}
        refs = {i: {**ref(i, b), 'decision': vals[i]} for i, b in selected}
        out['cases'] = list(refs.values())
        return summarize_cases(out, refs, vals, ps, avail, max_patterns)
    except (D.Refusal, gm.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as e:
        return {**out, 'reason': str(e)}

def summarize_cases(out, refs, vals, ps, avail, max_patterns):

    def matches(b, terms):
        return all((b['truth'][n] is v for n, v in terms))

    def decision(indices):
        v = {vals[i] for i in indices}
        return next(iter(v)) if len(v) == 1 and 'undetermined' not in v else 'undetermined'
    indices = list(refs)
    fixed = {n: v for n, v in ps}
    free = sorted(set(avail) - set(fixed))
    out['eligible'] = sorted(avail)
    out['decision'] = decision(indices)
    necessity = {}
    minimal = {s: [] for s in ('entailed', 'refuted')}
    for s, opposite in [('entailed', 'refuted'), ('refuted', 'entailed')]:
        good = [i for i in indices if vals[i] == s]
        candidates = [i for i in indices if vals[i] != opposite]
        needed = []
        challenges = []
        for n in free:
            values = {refs[i]['truth'][n] for i in candidates}
            if good and len(values) == 1:
                needed.append([n, next(iter(values))])
            if good:
                for v in (False, True):
                    bad = [i for i in good if refs[i]['truth'][n] is not v]
                    if bad:
                        challenges.append(dict(literal=[n, v], retained_cases=bad))
        necessity[s] = dict(status='conditional_necessary' if good else 'no_proved_matching_case', literals=needed, not_ruled_out_cases=candidates, retained_counterpatterns=challenges)
    examined = 0
    complete = True
    for k in range(len(free) + 1):
        for ns in combinations(free, k):
            for vs in product((False, True), repeat=k):
                if examined >= max_patterns:
                    complete = False
                    break
                examined += 1
                p = list(zip(ns, vs))
                terms = set(p)
                if any((set((tuple(x) for x in m['literals'])) <= terms for a in minimal.values() for m in a)):
                    continue
                covered = [i for i in indices if matches(refs[i], p)]
                s = decision(covered)
                if covered and s in minimal:
                    minimal[s].append(dict(literals=[list(x) for x in p], cases=covered))
            if not complete:
                break
        if not complete:
            break
    out.update(status='conditional_explanation', necessity=necessity, minimal_contexts=minimal, pattern_search_complete=complete, patterns_examined=examined, minimality='inclusion_minimal_relative_to_declared_eligible_guards_and_premises', counterpatterns_are_not_feasibility_witnesses=True)
    return out
