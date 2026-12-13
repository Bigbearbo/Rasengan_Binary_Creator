# -*- coding: utf-8 -*-
from fractions import Fraction as F
from .range_reflow import threshold_decision
COMPLETE = {'conditional_rule_value', 'conditional_rule_decision', 'conditional_rule_candidates'}

def branches_ready(result):
    branches = result.get('branches', [])
    if result.get('status') not in COMPLETE or len(branches) != result.get('case_count'):
        return (None, 'incomplete_or_conflicting_cases')
    remaining = [(i, b) for i, b in enumerate(branches) if b['status'] != 'excluded']
    if not remaining or any((b['status'] != 'retained' for _, b in remaining)):
        return (None, 'unresolved_or_no_remaining_cases')
    return (remaining, None)

def outer_range(result, threshold=None):
    remaining, reason = branches_ready(result)
    out = dict(status='blocked', reason=reason, conditional_only=True, answer_authorized=False)
    if remaining is None:
        return out
    sources = []
    for index, branch in remaining:
        q = branch['query']
        if q['status'] not in ('conditional_range', 'no_bound_found'):
            return {**out, 'reason': 'range_not_ready'}
        sources.append(dict(branch=index, truth=branch['truth'], lower=q['lower'], upper=q['upper'], document_sha256=branch['document_sha256']))

    def outer(side, select):
        endpoints = [(x['branch'], x[side]) for x in sources]
        if any((e is None for _, e in endpoints)):
            return None
        extreme = select((F(e['value']) for _, e in endpoints))
        tied = [(i, e) for i, e in endpoints if F(e['value']) == extreme]
        return dict(value=str(extreme), strict=all((e['strict'] for _, e in tied)), witnesses=[dict(branch=i, receipt=e['receipt']) for i, e in tied])
    lo, hi = (outer('lower', min), outer('upper', max))
    out.update(status='conditional_outer_range', reason=None, lower=lo, upper=hi, branches=sources, endpoints_attainable_proven=False, feasible_values_proven=False)
    if all(('conditional_value' in b for _, b in remaining)):
        out['conditional_points'] = sorted({str(F(b['conditional_value'])) for _, b in remaining}, key=F)
    if threshold is not None:
        out['threshold'] = {**threshold, 'decision': threshold_decision(lo, hi, threshold['op'], F(threshold['value']))}
    return out
