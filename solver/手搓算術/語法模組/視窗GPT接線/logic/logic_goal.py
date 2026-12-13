# -*- coding: utf-8 -*-
from .branch_range import branches_ready
from .branch_questions import propose_questions
from .signed_logic import literals, evaluate_clause

def inspect_logic_goal(D, result, goal, observations, decision_class):
    out = dict(status='blocked', conditional_only=True, answer_authorized=False, domain_feasibility_proven=False, event_occurrence_verified=False)
    remaining, reason = branches_ready(result)
    if remaining is None:
        return {**out, 'reason': reason}
    try:
        D.require(isinstance(goal, dict) and set(goal) == {'clauses', 'source'} and isinstance(goal['source'], str) and (0 < len(goal['source'].strip()) <= 120), 'logical goal source/fields')
        clauses = goal['clauses']
        D.require(isinstance(clauses, list) and 1 <= len(clauses) <= 16, 'logical goal clause budget')
        ids = set(remaining[0][1]['truth'])
        for c in clauses:
            literals(D, c, ids)
        truth_rows = []
        projected = dict(status=result['status'], case_count=result['case_count'], branches=[])
        for i, b in enumerate(result['branches']):
            copy = dict(status=b['status'], truth=b['truth'])
            if b['status'] == 'retained':
                v = all((evaluate_clause(c, b['truth']) for c in clauses))
                copy['logical_value'] = 'entailed' if v else 'refuted'
                truth_rows.append(dict(branch=i, truth=b['truth'], value=v, document_sha256=b['document_sha256']))
            projected['branches'].append(copy)
        values = {x['value'] for x in truth_rows}
        out.update(status='conditional_logical_goal', decision='entailed' if values == {True} else 'refuted' if values == {False} else 'undetermined', goal=goal, branches=truth_rows, source_result_sha256=D.fingerprint(result))
        if observations is not None:
            out['questions'] = propose_questions(D, projected, observations, decision_class, goal_key='logical_value')
        return out
    except (D.Refusal, KeyError, TypeError, ValueError, AttributeError, IndexError) as exc:
        return {**out, 'reason': str(exc)}
