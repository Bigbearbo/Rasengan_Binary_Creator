# -*- coding: utf-8 -*-
from .conditional_batch import inspect_batch
from .logic_goal import inspect_logic_goal
from .observed_guards import with_observations

def inspect_logic_batch(D, B, gm, execute, document, bounds, rules, links, *, goal=None, observed=None, observations=None, decision_class=None, **options):
    try:
        effective = with_observations(D, rules, links, [] if observed is None else observed)
    except (D.Refusal, KeyError, TypeError, ValueError, AttributeError) as exc:
        return dict(status='unproved', reason=str(exc), answer_authorized=False, branches=[])
    result = inspect_batch(D, B, gm, execute, document, bounds, rules, effective, observations=observations if goal is None else None, decision_class=decision_class, **options)
    result['observed_guards'] = [] if observed is None else observed.copy()
    result['declared_links_sha256'] = D.fingerprint(links)
    if goal is not None:
        result['logic_goal'] = inspect_logic_goal(D, result, goal, observations, decision_class)
    return result
