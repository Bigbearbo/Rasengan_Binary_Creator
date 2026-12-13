# -*- coding: utf-8 -*-
from copy import deepcopy

def with_observations(D, rules, links, observations):
    D.require(isinstance(observations, list) and len(observations) <= 6, 'observed guard budget')
    ids = {r['id'] for r in rules}
    used = {l['id'] for l in links}
    result = deepcopy(links)
    for o in observations:
        D.require(isinstance(o, dict) and set(o) == {'id', 'rule', 'truth', 'source'}, 'observed guard fields')
        D.require(isinstance(o['rule'], str) and o['rule'] in ids, 'observed guard identity')
        D.require(isinstance(o['id'], str) and 0 < len(o['id'].strip()) <= 100 and isinstance(o['source'], str) and (0 < len(o['source'].strip()) <= 120), 'observed guard source/ID')
        D.require(type(o['truth']) is bool, 'other_or_unknown_requires_rebind')
        key = 'L35:observed:' + o['id']
        D.require(key not in used, 'duplicate observation ID')
        used.add(key)
        result.append(dict(id=key, source=o['source'], kind='clause', literals=[[o['rule'], o['truth']]]))
    return result
