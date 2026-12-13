# -*- coding: utf-8 -*-
from functools import lru_cache
from fractions import Fraction as F
from .branch_range import branches_ready

def propose_questions(D, result, observations, decision_class, *, threshold=None, goal_key=None):
    out = dict(state='blocked', conditional_only=True, answer_authorized=False, guaranteed_actual_answer=False, observation_sources_are_host_claims=True)
    remaining, reason = branches_ready(result)
    if remaining is None:
        return {**out, 'reason': reason}
    try:
        D.require(isinstance(observations, dict) and len(observations) <= 6 and all((isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip() and (len(v) <= 256) for k, v in observations.items())), 'observation source/budget')
        D.require(goal_key in (None, 'logical_value'), 'unsupported question goal')
        key = goal_key or ('conditional_value' if threshold is None else 'conditional_decision')
        values = [b.get(key) for _, b in remaining]
        if None in values or 'undetermined' in values:
            return {**out, 'reason': 'branch_query_not_resolved'}
        if key == 'conditional_value':
            values = [str(F(v)) for v in values]
        if len(set(values)) == 1:
            return {**out, 'state': 'resolved', 'conditional_reply': values[0], 'minimum_conditional_worst_case_questions': 0}
        if decision_class is None:
            return {**out, 'reason': 'existing_decision_backend_required'}
        truth_ids = set(remaining[0][1]['truth'])
        slots = []
        rejected = {}
        for rule, source in sorted(observations.items()):
            if rule not in truth_ids:
                rejected[rule] = 'not_declared_guard'
                continue
            if len({b['truth'][rule] for _, b in remaining}) < 2:
                rejected[rule] = 'already_fixed'
                continue
            slots.append(dict(id=rule, source=source))
        if not slots:
            return {**out, 'reason': 'no_observable_varying_guard', 'rejected': rejected}

        class GuardDecision(decision_class):

            def __init__(self):
                self.document = dict(coverage='closed', slots=slots)
                self.worlds = [dict(assignment={s['id']: 'true' if b['truth'][s['id']] else 'false' for s in slots}) for _, b in remaining]
                self.records = [dict(status='complete', value=v) for v in values]
                self._lock = D.fingerprint([self.document, self.worlds, self.records])
                self._agreement = lru_cache(None)(self._find_agreement)
                self._depth = lru_cache(None)(self._minimum_depth)

            def check_lock(self):
                D.require(self._lock == D.fingerprint([self.document, self.worlds, self.records]), 'decision input changed')

            def _find_agreement(self, indices):
                v = {self.records[i]['value'] for i in indices}
                return dict(status='complete', value=next(iter(v))) if len(v) == 1 else None
        p = GuardDecision()
        plan = p.inspect()
        out.update(state=plan['state'], reason=plan.get('reason'), rejected=rejected, minimum_conditional_worst_case_questions=plan.get('minimum_worst_case_questions'), conditionally_resolvable=plan.get('guaranteed_resolvable', False), input_sha256=p._lock, selection_method=plan.get('selection_method'))
        if plan.get('slot'):
            slot = plan['slot']
            out['slot'] = slot
            out['options'] = [dict(truth=choice, conditional_values=sorted({values[i] for i in group})) for s, groups in p.partitions(tuple(range(len(values)))) if s == slot for choice, group in sorted(groups.items())]
            out['options'].append(dict(truth='other', conditional_values=None, action='rebind_source_and_rerun'))
        return out
    except (D.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError) as exc:
        return {**out, 'reason': str(exc)}
