"""UDG-inspired typed rate and same-referent edges; no NLP, no imports."""
NAME = 'explicit_rate_dependency'
PRIORITY = 10
EXAMPLES = [
    {"name": "typed apples per box", "rate_kind": "stock", "reference": "nora-apple-boxes", "edges": 3},
    {"name": "typed capacity per car", "rate_kind": "capacity", "reference": "car-group-1", "edges": 3},
]


def build(binding, ctx):
    if binding['relation'] != 'per':
        return None
    denominator = binding['rate_denominator']
    extent = binding['extent']
    numerator = binding['rate_numerator']
    requested = binding['requested']
    return [
        {'relation': 'SAME_UNIT_REFERENT', 'left': 'rate_denominator', 'right': 'extent',
         'referent': denominator['referent'], 'entity': denominator['entity']},
        {'relation': 'SAME_QUANTITY_KIND', 'left': 'rate_numerator', 'right': 'requested',
         'entity': numerator['entity'], 'kind': numerator['kind']},
        {'relation': 'RATE_CANCEL', 'left': 'rate_denominator', 'right': 'extent',
         'basis_unit': ctx['card']['basis_unit'], 'extent_unit': ctx['card']['extent_unit'],
         'numerator_unit': ctx['card']['numerator_unit'], 'total_unit': ctx['card']['total_unit'],
         'world': requested['world']},
    ]
