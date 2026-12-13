# -*- coding: utf-8 -*-
def literals(D, items, names):
    D.require(isinstance(items, list) and 1 <= len(items) <= 6, 'literal count')
    seen = set()
    for item in items:
        D.require(isinstance(item, list) and len(item) == 2 and isinstance(item[0], str) and (item[0] in names) and (type(item[1]) is bool) and (item[0] not in seen), 'literal identity/truth; duplicate literal')
        seen.add(item[0])
    return items

def validate_definitions(D, rules, links):
    names = {r['id'] for r in rules}
    derived = {r['id'] for r in rules if r['guard'] is None}
    defs = {}
    for link in links:
        if link['kind'] not in ('define_all', 'define_any'):
            continue
        D.require(set(link) == {'id', 'source', 'kind', 'out', 'literals'}, 'definition fields')
        out = link['out']
        D.require(isinstance(out, str) and out in derived and (out not in defs), 'derived output/duplicate definition')
        deps = literals(D, link['literals'], names)
        defs[out] = {name for name, _ in deps} & derived
    D.require(set(defs) == derived, 'missing derived definition')
    todo = dict(defs)
    while todo:
        ready = {k for k, v in todo.items() if not v}
        D.require(bool(ready), 'cyclic derived definition')
        todo = {k: v - ready for k, v in todo.items() if k not in ready}

def compile_signed(D, link, flags, add_bound):
    kind = link['kind']
    fields = {'id', 'source', 'kind', 'literals'}
    D.require(set(link) == fields | ({'out'} if kind != 'clause' else set()), 'signed link fields')
    items = literals(D, link['literals'], flags)
    terms = {flags[name]: 1 if sign else -1 for name, sign in items}
    const = sum((not sign for _, sign in items))
    if kind == 'clause':
        add_bound(terms, 'lower', 1 - const, ':clause')
        return
    out = link['out']
    n = len(items)
    D.require(out in flags and flags[out] not in terms, 'definition self reference')
    f = flags[out]
    lower_coeff, upper_coeff, upper_rhs = (1, n, 0) if kind == 'define_any' else (n, 1, n - 1)
    add_bound({**terms, f: -lower_coeff}, 'lower', -const, ':def_lo')
    add_bound({**terms, f: -upper_coeff}, 'upper', upper_rhs - const, ':def_hi')

def evaluate_clause(items, truth):
    return any((truth[name] is sign for name, sign in items))
