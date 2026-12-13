# -*- coding: utf-8 -*-
from dataclasses import dataclass
from pathlib import Path
import sys
from functools import lru_cache
PLACES = ('town', 'forest', 'mine', 'ruin')
FIELDS = ('gold', 'hp', 'key', 'relic', 'ore', 'free', 'key_cache', 'relic_cache', 'ore_cache', 'delivered') + ('location',)
IX = {k: i for i, k in enumerate(FIELDS)}
CASE_FIELDS = {'gold', 'hp', 'capacity', 'deadline', 'key_weight', 'relic_weight', 'ore_weight', 'ore_stock', 'ore_price', 'reward', 'edges'}
LOCAL = ('take_key', 'take_relic', 'gather_ore', 'sell_ore', 'deliver', 'discard_key')

@dataclass(frozen=True)
class Recipe:
    duration: int
    take: dict
    give: dict
    min_hp: int = 1
    location: int | None = None

def validate(c):
    if type(c) is not dict or set(c) != CASE_FIELDS:
        raise ValueError('case fields')
    for k in CASE_FIELDS - {'edges'}:
        if type(c[k]) is not int or not 0 <= c[k] <= 100:
            raise ValueError('invalid integer ' + k)
    if c['hp'] < 1 or not 0 <= c['deadline'] <= 12 or any((c[k] < 1 for k in ('key_weight', 'relic_weight', 'ore_weight'))):
        raise ValueError('invalid bounds')
    es = c['edges']
    if type(es) is not list or not 1 <= len(es) <= 12:
        raise ValueError('edge count')
    seen = set(LOCAL)
    import re
    for e in es:
        if type(e) is not dict or set(e) != {'id', 'src', 'dst', 'time', 'damage', 'toll', 'key'}:
            raise ValueError('edge fields')
        if type(e['id']) is not str or not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,15}', e['id']) or e['id'] in seen or (e['id'].upper() in {'NONE', 'STOP', 'UNKNOWN'}):
            raise ValueError('edge id')
        seen.add(e['id'])
        if e['src'] not in PLACES or e['dst'] not in PLACES or e['src'] == e['dst']:
            raise ValueError('edge endpoints')
        if type(e['time']) is not int or not 1 <= e['time'] <= 12 or any((type(e[k]) is not int or not 0 <= e[k] <= 100 for k in ('damage', 'toll'))) or (type(e['key']) is not bool):
            raise ValueError('edge parameters')

def initial(c):
    d = {k: 0 for k in FIELDS}
    d.update(gold=c['gold'], hp=c['hp'], free=c['capacity'], key_cache=1, relic_cache=1, ore_cache=c['ore_stock'], location=0)
    return tuple((d[k] for k in FIELDS))

def recipes(c):
    validate(c)

    def local(place, take, give):
        return Recipe(1, take, give, location=PLACES.index(place))
    rs = {'take_key': local('forest', {'key_cache': 1, 'free': c['key_weight']}, {'key': 1}), 'take_relic': local('ruin', {'relic_cache': 1, 'free': c['relic_weight']}, {'relic': 1}), 'gather_ore': local('mine', {'ore_cache': 1, 'free': c['ore_weight']}, {'ore': 1}), 'sell_ore': local('town', {'ore': 1}, {'free': c['ore_weight'], 'gold': c['ore_price']}), 'deliver': local('town', {'relic': 1}, {'delivered': 1, 'free': c['relic_weight'], 'gold': c['reward']}), 'discard_key': Recipe(1, {'key': 1}, {'free': c['key_weight']})}
    for e in c['edges']:
        take = {'location': PLACES.index(e['src']), 'hp': e['damage'], 'gold': e['toll']}
        give = {'location': PLACES.index(e['dst'])}
        if e['key']:
            take['key'] = 1
            give['key'] = 1
        rs[e['id']] = Recipe(e['time'], take, give, e['damage'] + 1, PLACES.index(e['src']))
    return {a: Recipe(r.duration, {k: v for k, v in r.take.items() if v}, {k: v for k, v in r.give.items() if v}, r.min_hp, r.location) for a, r in rs.items()}

def step(s, r):
    if r.location is not None and s[IX['location']] != r.location or s[IX['hp']] < r.min_hp or any((s[IX[k]] < v for k, v in r.take.items())):
        return None
    return tuple((v - r.take.get(k, 0) + r.give.get(k, 0) for k, v in zip(FIELDS, s)))

def goal(s):
    return s[IX['delivered']] == 1 and s[IX['location']] == 0

def score(s, t):
    return (s[IX['gold']], s[IX['hp']], -t)

def assert_invariants(c, s):
    d = dict(zip(FIELDS, s))
    assert all((type(x) is int and x >= 0 for x in s)) and d['hp'] >= 1
    assert 0 <= d['location'] < len(PLACES)
    assert d['free'] + d['key'] * c['key_weight'] + d['relic'] * c['relic_weight'] + d['ore'] * c['ore_weight'] == c['capacity']
    assert d['key_cache'] + d['key'] <= 1 and d['relic_cache'] + d['relic'] + d['delivered'] == 1
    assert d['ore_cache'] + d['ore'] <= c['ore_stock']

def solve(c):
    rs = recipes(c)
    h = c['deadline']
    layers = [{} for _ in range(h + 1)]
    layers[0][initial(c)] = ()
    best = None
    plans = []
    for t, layer in enumerate(layers):
        for s, p in layer.items():
            assert_invariants(c, s)
            if goal(s):
                v = score(s, t)
                if best is None or v > best:
                    best = v
                    plans = []
                if v == best:
                    plans.append(p)
            for a, r in rs.items():
                nt = t + r.duration
                if nt > h:
                    continue
                ns = step(s, r)
                if ns is not None:
                    layers[nt].setdefault(ns, p + (a,))
    return (best, plans, sum(map(len, layers)))

def engine_import(parent):
    parent = str(Path(parent).resolve())
    if parent not in sys.path:
        sys.path.insert(0, parent)
    import bootstrap88
    if str(Path(bootstrap88.__file__).resolve().parent) != parent:
        raise ValueError('wrong A88 runtime')
    import contact_repeat88 as G1
    from replay82 import simple
    from replay80 import action, batch, request
    from replay77 import guard, stock
    return (G1, simple, action, batch, request, guard, stock)

def evaluate(c, plan, parent):
    rs = recipes(c)
    if type(plan) not in (list, tuple) or len(plan) > c['deadline'] or any((type(a) is not str or a not in rs for a in plan)):
        return {'status': 'infeasible', 'reason': 'invalid_sequence'}
    t = sum((rs[a].duration for a in plan))
    if t > c['deadline']:
        return {'status': 'infeasible', 'reason': 'deadline'}
    G1, simple, action, batch, request, guard, stock = engine_import(parent)
    inv = dict(zip(FIELDS, initial(c)))
    caps = {'location': len(PLACES) - 1, 'free': c['capacity'], 'key': 1, 'relic': 1, 'delivered': 1, 'key_cache': 1, 'relic_cache': 1, 'ore_cache': c['ore_stock']}
    w, src, k, routes = simple(inv, caps=caps, pools=FIELDS)
    rows = []
    at = 0
    for i, a in enumerate(plan):
        r = rs[a]
        at += r.duration
        g = guard(k, 'hp', r.min_hp)
        if r.location is not None:
            g = ('all', g, guard(k, 'location', r.location, op='eq'))
        rows.append(batch(src, f'e{i}', {'at': at}, action(src, k, 'alice', take=r.take, give=r.give, when=g, name=a), priority=i))
    z = G1.simulate(w, **request(src, routes, [], c['deadline'], program=rows, checkpoints=[c['deadline']]))
    if z['status'] != 'complete':
        return {'status': 'unresolved', 'reason': str(z.get('reason'))}
    ev = [z['event_outcomes'][f'e{i}']['status'] for i in range(len(plan))]
    if not all((x == 'fired' for x in ev)):
        return {'status': 'infeasible', 'reason': 'event_not_fired', 'events': ev}
    s = tuple((int(stock(z, c['deadline'], f)) for f in FIELDS))
    assert_invariants(c, s)
    return {'status': 'feasible', 'state': s, 'time': t, 'events': ev, 'goal': goal(s), 'score': score(s, t)}

def grade(c, reply, best, parent):
    if type(reply) is dict:
        if set(reply) != {'status', 'kind', 'value'} or reply['kind'] != 'plan':
            return 'INVALID_RECORD'
        if reply['status'] in ('none', 'unknown') and reply['value'] is None:
            reply = {'none': 'NONE', 'unknown': 'UNKNOWN'}[reply['status']]
        elif reply['status'] == 'complete' and type(reply['value']) is list and all((type(a) is str and a in recipes(c) for a in reply['value'])):
            reply = ','.join(reply['value']) or 'STOP'
        else:
            return 'INVALID_RECORD'
    if type(reply) is not str or len(reply) > 512:
        return 'INVALID_RECORD'
    reply = reply.strip()
    if reply == 'UNKNOWN':
        return 'ABSTAIN'
    if reply == 'NONE':
        return 'CORRECT' if best is None else 'INCORRECT'
    if not reply:
        return 'INVALID_RECORD'
    plan = [] if reply == 'STOP' else [a.strip() for a in reply.split(',')]
    z = evaluate(c, plan, parent)
    if z['status'] == 'unresolved':
        return 'UNSCORED'
    return 'CORRECT' if z['status'] == 'feasible' and z['goal'] and (best is not None) and (tuple(best) == z['score']) else 'INCORRECT'
