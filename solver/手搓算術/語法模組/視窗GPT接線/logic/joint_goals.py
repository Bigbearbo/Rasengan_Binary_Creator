# -*- coding: utf-8 -*-
from copy import deepcopy
from itertools import combinations
from .condition_explanations import explain, summarize_cases, inspect_logic_batch
from .branch_range import branches_ready

def joint(D, B, gm, execute, document, bounds, rules, links, *, goals, premises=None, eligible=None, max_patterns=729, max_conflict_probes=15, **options):
    out = dict(status='blocked', conditional_only=True, answer_authorized=False, domain_feasibility_proven=False, event_occurrence_verified=False, joint_feasibility_proven=False, goals=[])
    try:
        req = D.require
        req(isinstance(goals, list) and 1 <= len(goals) <= 4, 'joint goal budget')
        req(type(max_conflict_probes) is int and 0 <= max_conflict_probes <= 15, 'conflict probe budget')
        req(type(max_patterns) is int and 1 <= max_patterns <= 729, 'pattern budget')
        req(not {'goal', 'threshold', 'observations', 'target'} & set(options), 'goal option collision')
        ids = [g['id'] for g in goals]
        req(all((isinstance(i, str) and 0 < len(i.strip()) <= 60 for i in ids)) and len(set(ids)) == len(ids), 'goal IDs')
        d, bs, rs, ls, gs = deepcopy((document, bounds, rules, links, goals))
        sourced = d['rows'] + d['calls'] + bs + ls + [x for r in rs for arm in (r['then'], r['otherwise']) if arm is not None for x in arm['rows'] + arm['calls']]
        req(all((not x['id'].startswith('L76:') for x in sourced)), 'reserved hypothetical ID')
        nodes = d['nodes']
        scope = {nodes[n]['scope'] for n in d['query']}
        req(len(scope) == 1, 'world scope')
        partition = None
        refs = {}
        per = {}
        receipts = []
        for g in gs:
            t = g['target']
            numeric = t['kind'] == 'threshold'
            req(set(g) == ({'id', 'target', 'query'} if numeric else {'id', 'target'}), 'joint goal fields')
            qdoc = deepcopy(d)
            if numeric:
                q = D.clean({n: D.rat(v) for n, v in g['query'].items()})
                req(q and set(q) <= set(nodes) and ({nodes[n]['scope'] for n in q} == scope) and (len({nodes[n]['unit'] for n in q}) == 1), 'goal scope/unit')
                g['query'] = D.dumpvec(q)
                qdoc['query'] = g['query']
            e = explain(D, B, gm, execute, qdoc, bs, rs, ls, target=t, premises=premises, eligible=eligible, max_patterns=max_patterns, **options)
            out['goals'].append(dict(id=g['id'], proof=e, sha256=D.fingerprint(e)))
            if e['status'] != 'conditional_explanation':
                return {**out, 'status': e['status'], 'reason': 'individual_goal_not_ready', 'goal': g['id']}
            by = {tuple(sorted(x['truth'].items())): x for x in e['cases']}
            req(len(by) == len(e['cases']), 'duplicate case identity')
            if partition is None:
                partition = sorted(by)
            req(set(by) == set(partition), 'different retained partitions')
            per[g['id']] = by
        ps = out['goals'][0]['proof']['premises']
        avail = out['goals'][0]['proof']['eligible']

        def combined(ds):
            return 'refuted' if 'refuted' in ds else 'entailed' if all((v == 'entailed' for v in ds)) else 'undetermined'
        for i, key in enumerate(partition):
            details = {n: deepcopy(per[n][key]) for n in ids}
            refs[i] = dict(branch=i, truth=dict(key), decision=combined([x['decision'] for x in details.values()]), goal_refs=details)

        def probe(subset):
            tb, tl = deepcopy((bs, ls))
            additions = []
            for i, lit in enumerate(ps):
                x = dict(id='L76:premise:' + str(i), source='hypothetical:premise:' + str(i), kind='clause', literals=[lit])
                tl.append(x)
                additions.append(x)
            for j, g in enumerate(gs):
                if g['id'] not in subset:
                    continue
                t = g['target']
                prefix = 'L76:goal:' + str(j) + ':'
                if t['kind'] == 'logic':
                    for k, c in enumerate(t['clauses']):
                        x = dict(id=prefix + str(k), source=t['source'], kind='clause', literals=c)
                        tl.append(x)
                        additions.append(x)
                else:
                    op = t['op']
                    end = dict(value=str(D.rat(t['value'])), strict=op in ('<', '>'))
                    x = dict(id=prefix + 'bound', source=t['source'], terms=g['query'], lower=end if op in ('>', '>=') else None, upper=end if op in ('<', '<=') else None)
                    tb.append(x)
                    additions.append(x)
            p = inspect_logic_batch(D, B, gm, execute, d, tb, rs, tl, **options)
            conflict = p['status'] == 'conditional_rule_conflict' and (bool(p.get('conflict')) or (p.get('case_count', 0) > 0 and len(p['branches']) == p['case_count'] and all((b['status'] == 'excluded' and b.get('conflict') for b in p['branches']))))
            ready = conflict or branches_ready(p)[0] is not None
            return dict(method='hypothetical_conjunction', status='proved_conflict' if conflict else 'not_proved', probe_complete=ready, goals=list(subset), assumptions=additions, parent=p, parent_sha256=D.fingerprint(p))
        cores = []
        probes = 0
        complete = True
        undecided = 0
        for size in range(1, len(ids) + 1):
            for sub in combinations(ids, size):
                if any((set(c['goals']) <= set(sub) for c in cores)):
                    continue
                rejected = [i for i, key in enumerate(partition) if any((per[n][key]['decision'] == 'refuted' for n in sub))]
                if len(rejected) == len(partition):
                    rec = dict(method='case_coverage', status='proved_conflict', goals=list(sub), cases=rejected)
                elif any((g['target']['kind'] == 'threshold' for g in gs if g['id'] in sub)):
                    if probes >= max_conflict_probes:
                        complete = False
                        continue
                    probes += 1
                    rec = probe(sub)
                    if not rec['probe_complete']:
                        complete = False
                else:
                    rec = dict(method='case_coverage', status='not_proved', goals=list(sub), cases=rejected)
                receipts.append(rec)
                if rec['status'] == 'proved_conflict':
                    cores.append(dict(goals=list(sub), receipt=len(receipts) - 1))
                else:
                    undecided += 1
        out.update(conflict_receipts=receipts, proved_conflict_cores=cores, conflict_probes=probes, conflict_search_complete=complete, not_proved_subsets=undecided, core_minimality='inclusion_minimal_among_proved_conflicts_in_this_search_not_feasibility')
        if cores:
            for r in refs.values():
                r.update(decision='refuted', global_conflict_receipt=cores[0]['receipt'])
        out.update(cases=list(refs.values()), premises=deepcopy(ps), world_sha256=D.fingerprint(dict(document=d, bounds=bs, rules=rs, links=ls, options=options)))
        summarize_cases(out, refs, {i: r['decision'] for i, r in refs.items()}, ps, avail, max_patterns)
        out['status'] = 'conditional_joint_explanation'
        out['joint_conflict_proven'] = bool(cores) or out['decision'] == 'refuted'
        return out
    except (D.Refusal, gm.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as e:
        return {**out, 'reason': str(e)}
