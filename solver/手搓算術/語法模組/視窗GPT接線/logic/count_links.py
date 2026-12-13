# -*- coding: utf-8 -*-
def compile_count(D, link, flags, add_row, add_bound):
    require = D.require
    fields = {'id', 'source', 'kind', 'members', 'min', 'max'}
    gated = link['kind'] == 'when_count_between'
    require(set(link) == fields | ({'when', 'when_truth'} if gated else set()), 'count link fields')
    members = link['members']
    require(isinstance(members, list) and members and all((isinstance(x, str) and x in flags for x in members)) and (len(set(members)) == len(members)), 'count members')
    n = len(members)
    lo, hi = (link['min'], link['max'])
    require(type(lo) is int and type(hi) is int and (0 <= lo <= hi <= n), 'count range')
    terms = {flags[x]: 1 for x in members}
    if not gated:
        if lo == hi:
            add_row(terms, lo)
        else:
            if lo:
                add_bound(terms, 'lower', lo, ':min')
            if hi < n:
                add_bound(terms, 'upper', hi, ':max')
        return
    trigger = link['when']
    require(isinstance(trigger, str) and trigger in flags and (trigger not in members) and (type(link['when_truth']) is bool), 'count trigger')
    f = flags[trigger]
    positive = link['when_truth']
    if lo:
        add_bound({**terms, f: -lo if positive else lo}, 'lower', 0 if positive else lo, ':min')
    if hi < n:
        gap = n - hi
        add_bound({**terms, f: gap if positive else -gap}, 'upper', n if positive else hi, ':max')
