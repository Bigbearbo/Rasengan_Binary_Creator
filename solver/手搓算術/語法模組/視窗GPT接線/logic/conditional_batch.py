# -*- coding: utf-8 -*-
from .condition_links import inspect_links
from .branch_range import outer_range
from .branch_questions import propose_questions

def inspect_batch(D, B, gm, execute, document, bounds, rules, links, *, observations=None, decision_class=None, threshold=None, **options):
    result = inspect_links(D, B, gm, execute, document, bounds, rules, links, threshold=threshold, **options)
    result['outer_range'] = outer_range(result, threshold)
    if observations is not None:
        result['questions'] = propose_questions(D, result, observations, decision_class, threshold=threshold)
    return result
