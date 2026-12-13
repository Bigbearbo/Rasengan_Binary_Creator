# -*- coding: utf-8 -*-
from functools import lru_cache
from fractions import Fraction as F
from math import gcd, lcm, prod, isqrt
from itertools import product
import re

class Refuse(ValueError):
    pass

def require(ok, reason):
    if not ok:
        raise Refuse(reason)

def integer(x):
    require(type(x) is int, 'integer required')
    return x

def normalize_domain(d, *, object_kind='natural'):
    require(object_kind in ('natural', 'code', 'positions'), 'invalid object kind')
    require(set(d) == {'length', 'digits', 'distinct', 'required', 'fixed', 'nonzero', 'modulus', 'remainder', 'query', 'rank', 'order'}, 'domain fields')
    n = integer(d['length'])
    require(1 <= n <= 18, 'digit length budget')
    digits = d['digits']
    need = d['required']
    fixed = d['fixed']
    nz = d['nonzero']
    require(type(d['distinct']) is bool, 'distinct flag')
    for seq in (digits, need, nz):
        require(type(seq) is list and all((type(x) is int for x in seq)) and (len(set(seq)) == len(seq)), 'invalid domain list')
    require(digits and set(digits) <= set(range(10)) and (set(need) <= set(digits)) and (set(nz) <= set(range(n))), 'digit domain conflict')
    require(type(fixed) is list and all((type(x) is list and len(x) == 2 and all((type(y) is int for y in x)) for x in fixed)), 'bad fixed positions')
    f = dict(fixed)
    require(len(f) == len(fixed) and set(f) <= set(range(n)) and (set(f.values()) <= set(digits)), 'fixed position conflict')
    if object_kind == 'natural':
        require(0 in nz, 'natural number leading digit not constrained')
    m = integer(d['modulus'])
    r = integer(d['remainder'])
    require(1 <= m <= 10000 and 0 <= r < m, 'invalid congruence')
    require(d['query'] in ('count', 'rank') and d['order'] in ('asc', 'desc'), 'invalid query')
    k = integer(d['rank'])
    require(k >= 1 and (d['query'] != 'count' or k == 1), 'invalid rank')
    return (n, sorted(digits), need, f, set(nz), m, r, k)

def solve_domain(d, state_budget=200000, *, object_kind='natural', objective=None, cards=None, required_cards=None, unused_weights=None, count_kind=None, card_positions=None, fixed_cards=None):
    n, digits, req, fixed, nz, m, r, k = normalize_domain(d, object_kind=object_kind)
    required = sum((1 << x for x in req))
    calls = 0
    if objective is not None:
        require(type(objective) is dict and set(objective) == {'weights', 'sense'}, 'objective fields')
        weights = objective['weights']
        sense = objective['sense']
        require(type(weights) is list and len(weights) == n and all((type(w) is int and abs(w) <= 10 ** 18 for w in weights)), 'objective weights')
        require(sense in ('max', 'min') and d['query'] == 'count', 'objective query conflict')
    else:
        require(object_kind != 'positions', 'positions require explicit objective')
    physical = cards is not None
    positional = card_positions is not None or fixed_cards is not None
    require(not positional or physical, 'position constraints require physical cards')
    positional_quotient = positional and count_kind == 'digit_strings'
    mask_work = 0
    project = unused_weights is not None
    require(count_kind in (None, 'digit_strings', 'physical_placements'), 'invalid count kind')
    quotient = count_kind == 'digit_strings'
    require(count_kind is None or (physical and objective is None and (not project)), 'count kind conflicts with domain/objective')
    require(count_kind != 'physical_placements' or d['query'] == 'count', 'physical placement rank unspecified')
    if physical:
        require((objective is not None or count_kind is not None) and type(cards) is list and (1 <= len(cards) <= 18), 'physical objective/card budget')
        require(all((type(c) is dict and set(c) == {'id', 'digit'} and (type(c['id']) is str) and (0 < len(c['id']) <= 80) and (type(c['digit']) is int) and (c['digit'] in digits) for c in cards)), 'invalid physical cards')
        ids = [c['id'] for c in cards]
        values = [c['digit'] for c in cards]
        require(len(set(ids)) == len(ids) and set(values) == set(digits), 'card identity/domain conflict')
        required_cards = [] if required_cards is None else required_cards
        require(type(required_cards) is list and all((type(k) is str and k in ids for k in required_cards)) and (len(set(required_cards)) == len(required_cards)), 'invalid required card IDs')
        required_ids = sum((1 << ids.index(k) for k in required_cards))
        by_digit = {x: sum((1 << j for j, v in enumerate(values) if v == x)) for x in digits}
        allowed = {} if card_positions is None else card_positions
        pinned = [] if fixed_cards is None else fixed_cards
        require(type(allowed) is dict and all((key in ids and type(pos) is list and all((type(i) is int and 0 <= i < n for i in pos)) and (len(pos) == len(set(pos))) for key, pos in allowed.items())), 'invalid card position domain')
        require(type(pinned) is list and all((type(pair) is list and len(pair) == 2 and (type(pair[0]) is int) and (0 <= pair[0] < n) and (type(pair[1]) is str) and (pair[1] in ids) for pair in pinned)), 'invalid fixed card positions')
        pin = dict(pinned)
        require(len(pin) == len(pinned), 'duplicate fixed card position')
        eligible = [tuple((j for j, x in enumerate(values) if (i not in fixed or x == fixed[i]) and (i not in nz or x != 0) and (ids[j] not in allowed or i in allowed[ids[j]]) and (i not in pin or ids[j] == pin[i]))) for i in range(n)]
        if project:
            require(type(unused_weights) is dict and set(unused_weights) == set(ids) and all((type(w) is int and abs(w) <= 10 ** 18 for w in unused_weights.values())), 'unused projection weights')
            secondary = [unused_weights[k] for k in ids]

        def terminal(mask, rem):
            return int(rem == r and mask & required_ids == required_ids and all((mask & by_digit[x] for x in req)))
        if positional_quotient:
            groups = {}
            for j, x in enumerate(values):
                key = (x, tuple((i for i in range(n) if j in eligible[i])), bool(required_ids & 1 << j))
                groups.setdefault(key, []).append(j)
            classes = {x: [tuple(js) for (v, ps, must), js in groups.items() if v == x] for x in digits}

            def digit(x):
                return x
            choices = [tuple((x for x in digits if any((values[j] == x for j in eligible[i])))) for i in range(n)]

            def steps(i, mask, x):
                nonlocal mask_work
                if d['distinct'] and mask & by_digit[x]:
                    return
                for js in classes[x]:
                    mask_work += 1
                    require(mask_work <= state_budget, 'finite-domain positional mask budget')
                    j = next((j for j in js if not mask & 1 << j), None)
                    if j is not None and j in eligible[i]:
                        yield (mask | 1 << j, j)
            physical_terminal = terminal

            def terminal(masks, rem):
                return int(any((physical_terminal(mask, rem) for mask in masks)))

            def advance(i, masks, rem, x):
                next_masks = tuple(sorted({v for mask in masks for v, j in steps(i, mask, x)}))
                if not next_masks:
                    return None
                return (i + 1, next_masks, (rem * 10 + x) % m)
        elif quotient:
            priority = {x: sorted((j for j, v in enumerate(values) if v == x), key=lambda j: (ids[j] not in required_cards, j)) for x in digits}
            choices = [tuple((x for x in digits if (i not in fixed or x == fixed[i]) and (i not in nz or x != 0))) for i in range(n)]

            def digit(x):
                return x

            def next_card(mask, x):
                return next((j for j in priority[x] if not mask & 1 << j), None)

            def advance(i, mask, rem, x):
                if d['distinct'] and mask & by_digit[x]:
                    return None
                j = next_card(mask, x)
                if j is None:
                    return None
                return (i + 1, mask | 1 << j, (rem * 10 + x) % m)
        else:
            choices = eligible

            def digit(j):
                return values[j]

            def advance(i, mask, rem, j):
                x = digit(j)
                if mask & 1 << j or (d['distinct'] and mask & by_digit[x]):
                    return None
                return (i + 1, mask | 1 << j, (rem * 10 + x) % m)
    else:
        require(required_cards is None and (not project), 'physical card fields without cards')
        track = 1023 if d['distinct'] else required
        choices = [tuple((x for x in digits if (i not in fixed or x == fixed[i]) and (i not in nz or x != 0))) for i in range(n)]

        def digit(x):
            return x

        def terminal(mask, rem):
            return int(mask & required == required and rem == r)

        def advance(i, mask, rem, x):
            if d['distinct'] and mask & 1 << x:
                return None
            return (i + 1, mask | 1 << x & track, (rem * 10 + x) % m)

    @lru_cache(None)
    def visit(i, mask, rem):
        nonlocal calls
        calls += 1
        require(calls <= state_budget, 'finite-domain state budget')
        if i == n:
            ok = terminal(mask, rem)
            if not ok or objective is None:
                return (ok, None)
            if project:
                v = sum((w for j, w in enumerate(secondary) if not mask & 1 << j))
                return (ok, (0, (), v, v, (), ()))
            return (ok, (0, ()))
        total = 0
        best = None
        for x in choices[i]:
            nxt = advance(i, mask, rem, x)
            if nxt is None:
                continue
            count, tail = visit(*nxt)
            total += count
            if tail is not None:
                candidate = (weights[i] * digit(x) + tail[0], (x,) + tail[1])
                if project:
                    candidate += (tail[2], tail[3], (x,) + tail[4], (x,) + tail[5])
                if best is None or (candidate[0] > best[0] if sense == 'max' else candidate[0] < best[0]):
                    best = candidate
                elif project and candidate[0] == best[0]:
                    lo, lw = (candidate[2], candidate[4]) if candidate[2] < best[2] else (best[2], best[4])
                    hi, hw = (candidate[3], candidate[5]) if candidate[3] > best[3] else (best[3], best[5])
                    best = best[:2] + (lo, hi, lw, hw)
        return (total, best)

    def cnt(*s):
        return visit(*s)[0]
    initial = (0, (0,) if positional_quotient else 0, 0)
    total, best = visit(*initial)
    branches = []
    if objective is not None:
        require(best is not None, 'no feasible objective')
        result = {'status': 'ok', 'value': str(best[0]), 'value_type': 'number', 'method': 'finite_digit_dp', 'certificate': {'feasible_count': str(total), 'states': calls, 'domain': d, 'object_kind': object_kind, 'objective': objective, 'witness': [digit(x) for x in best[1]]}}
        if physical:
            cert = result['certificate']
            cert.update(cards=cards, required_cards=required_cards, witness_ids=[ids[j] for j in best[1]], count_kind='physical placements')
            if positional:
                cert.update(card_positions=allowed, fixed_cards=pinned)
            if project:
                cert.update(unused_weights=unused_weights, objective_value=str(best[0]), projection_min=str(best[2]), projection_max=str(best[3]), projection_min_witness=[ids[j] for j in best[4]], projection_max_witness=[ids[j] for j in best[5]])
                if best[2] == best[3]:
                    result['value'] = str(best[2])
                else:
                    result.update(status='underdetermined', value=None)
        return result
    if d['query'] == 'count':
        value = total
    else:
        require(k <= total, 'rank outside feasible set')
        s = initial
        out = []
        history = [s]
        while s[0] < n:
            i = s[0]
            row = {'position': i, 'remaining_rank': k, 'skipped': []}
            for x in sorted(choices[i], reverse=d['order'] == 'desc'):
                nxt = advance(*s, x)
                v = cnt(*nxt) if nxt is not None else 0
                if k > v:
                    k -= v
                    row['skipped'].append([x, v])
                    continue
                require(nxt is not None and v > 0, 'rank traversal inconsistency')
                out.append(x)
                s = nxt
                history.append(s)
                row['chosen'] = x
                row['branch_count'] = v
                branches.append(row)
                break
            else:
                raise Refuse('rank traversal exhausted')
        require(k == 1 and cnt(*s) == 1, 'invalid ranked witness')
        value = ''.join(map(str, out)) if object_kind == 'code' else int(''.join(map(str, out)))
    result = {'status': 'ok', 'value': str(value), 'value_type': 'code' if object_kind == 'code' and d['query'] == 'rank' else 'number', 'method': 'finite_digit_dp', 'certificate': {'feasible_count': str(total), 'states': calls, 'rank_trace': branches, 'domain': d}}
    if object_kind != 'natural':
        result['certificate']['object_kind'] = object_kind
    if count_kind is not None:
        cert = result['certificate']
        cert.update(cards=cards, required_cards=required_cards, count_kind=count_kind)
        if positional:
            cert.update(card_positions=allowed, fixed_cards=pinned)
        if quotient and d['query'] == 'rank':
            if positional_quotient:
                mask = next((mask for mask in history[-1][1] if physical_terminal(mask, history[-1][2])))
                witness = []
                for i in range(n - 1, -1, -1):
                    prev, j = next(((prev, j) for prev in history[i][1] for v, j in steps(i, prev, out[i]) if v == mask), (None, None))
                    require(prev is not None, 'rank positional witness exhausted')
                    witness.append(ids[j])
                    mask = prev
                witness.reverse()
            else:
                mask = 0
                witness = []
                for x in out:
                    j = next_card(mask, x)
                    require(j is not None, 'rank physical witness exhausted')
                    mask |= 1 << j
                    witness.append(ids[j])
            cert['witness_ids'] = witness
        if positional_quotient:
            cert['positional_mask_work'] = mask_work
    return result

def domain(n, digits=None, distinct=False, fixed=None, mod=1, rank=None):
    return {'length': n, 'digits': list(range(10)) if digits is None else list(digits), 'distinct': distinct, 'required': [], 'fixed': fixed or [], 'nonzero': [0], 'modulus': mod, 'remainder': 0, 'query': 'count' if rank is None else 'rank', 'rank': rank or 1, 'order': 'desc'}

def asint(x):
    require(isinstance(x, F) and x.denominator == 1, 'integer required')
    return int(x)

def linexpr(pat):
    require(re.fullmatch('[0-9A-Z]+', pat) and len(pat) <= 18, 'pattern malformed')
    v = {}
    c = 0
    for i, ch in enumerate(pat[::-1]):
        if ch.isdigit():
            c += int(ch) * 10 ** i
        else:
            v[ch] = v.get(ch, 0) + 10 ** i
    return (c, v)

def linear_combine(a, b, sign=1):
    c, x = a
    d, y = b
    v = {k: x.get(k, 0) + sign * y.get(k, 0) for k in set(x) | set(y)}
    return (c + sign * d, {k: v[k] for k in sorted(v) if v[k]})

def feasible_digits(patterns, constraints, query, mode, budget=200000, distinct_letters=False, *, projection=None):
    require(mode in ('unique', 'count') and (projection is None and isinstance(query, str) and re.fullmatch('[A-Z]', query) or (projection is not None and query is None)), 'unsupported projection')
    require(1 <= len(patterns) <= 16 and all((re.fullmatch('[0-9A-Z]+', p) and len(p) <= 18 for p in patterns)), 'pattern count/syntax')
    require(type(distinct_letters) is bool, 'distinct flag')
    variables = sorted({c for p in patterns for c in p if c.isalpha()})
    require(1 <= len(variables) <= 8 and (projection is not None or query in variables), 'variable budget')
    if projection is not None:
        require(isinstance(projection, dict) and set(projection) == {'constant', 'weights'} and (type(projection['constant']) is int) and (abs(projection['constant']) <= 10 ** 18) and isinstance(projection['weights'], dict) and (set(projection['weights']) <= set(variables)) and all((type(x) is int and abs(x) <= 10 ** 18 for x in projection['weights'].values())), 'malformed affine projection')
    leading = {p[0] for p in patterns if len(p) > 1 and p[0].isalpha()}
    require(all((len(p) == 1 or p[0] != '0' for p in patterns)), 'literal leading zero')
    dom = {k: tuple(range(1 if k in leading else 0, 10)) for k in variables}
    for c, v, lo, hi, m, r in constraints:
        require(set(v) <= set(variables) and type(c) is int and all((type(x) is int for x in v.values())) and (lo is None or type(lo) is int) and (hi is None or type(hi) is int) and (lo is None or hi is None or lo <= hi) and (type(m) is int) and (m >= 1) and (0 <= r < m), 'malformed linear constraint')
    require(constraints, 'no constraint')
    calls = 0
    vals = set()
    witness = {}
    solutions = 0
    order = sorted(variables, key=lambda k: (-sum((abs(v.get(k, 0)) for _, v, *_ in constraints)), k))
    a = {}

    def check():
        for c, v, lo, hi, m, r in constraints:
            cur = c + sum((v[k] * x for k, x in a.items() if k in v))
            left = [(k, w) for k, w in v.items() if k not in a]
            mn = cur + sum((min(w * dom[k][0], w * dom[k][-1]) for k, w in left))
            mx = cur + sum((max(w * dom[k][0], w * dom[k][-1]) for k, w in left))
            if lo is not None and mx < lo or (hi is not None and mn > hi):
                return False
            if (r - cur) % gcd(m, *(abs(w) for k, w in left)) != 0:
                return False
        return True

    def dfs(i):
        nonlocal calls, solutions
        calls += 1
        require(calls <= budget, 'digit CSP state budget')
        if not check():
            return
        if i == len(order):
            solutions += 1
            value = a[query] if projection is None else projection['constant'] + sum((w * a[k] for k, w in projection['weights'].items()))
            vals.add(value)
            witness.setdefault(value, dict(sorted(a.items())))
            return
        k = order[i]
        for x in dom[k]:
            if distinct_letters and x in a.values():
                continue
            a[k] = x
            dfs(i + 1)
            del a[k]
    dfs(0)
    require(mode == 'count' or len(vals) == 1, 'nonunique or empty projection')
    return {'value': str(len(vals) if mode == 'count' else next(iter(vals))), 'values': sorted(vals), 'solutions': solutions, 'states': calls, 'witnesses': witness}

def digit_pattern(spec, f):
    pats = [f[k] for k in spec['patterns']]
    constraints = []
    distinct_letters = spec.get('distinct_letters', False)
    require(type(distinct_letters) is bool and len(pats) == len(set(spec['patterns'])) and all((isinstance(p, str) and re.fullmatch('[0-9A-Z]+', p) and (1 <= len(p) <= 18) and (len(p) == 1 or p[0] != '0') for p in pats)), 'invalid patterns')
    require(spec['mode'] in ('unique', 'count'), 'invalid projection mode')
    for s in spec['constraints']:
        if s['kind'] == 'sum_eq':
            require(s['terms'] and set(s['terms'] + [s['rhs']]) <= set(spec['patterns']), 'undeclared equation pattern')
            z = (0, {})
            for k in s['terms']:
                z = linear_combine(z, linexpr(f[k]))
            z = linear_combine(z, linexpr(f[s['rhs']]), -1)
            constraints.append((*z, 0, 0, 1, 0))
        elif s['kind'] == 'rounded':
            require(s['pattern'] in spec['patterns'], 'undeclared rounding pattern')
            z = linexpr(f[s['pattern']])
            target = asint(f[s['target']])
            step = asint(f[s['step']])
            require(step >= 2 and step % 2 == 0 and (target % step == 0), 'rounding domain')
            constraints.append((*z, target - step // 2, target + step // 2 - 1, 1, 0))
        elif s['kind'] == 'divisible':
            require(s['pattern'] in spec['patterns'], 'undeclared congruence pattern')
            z = linexpr(f[s['pattern']])
            mods = [asint(f[k]) for k in s['moduli']]
            require(mods and all((m > 0 for m in mods)), 'invalid moduli')
            constraints.append((*z, None, None, lcm(*mods), 0))
        else:
            raise Refuse('unknown constraint')
    if not distinct_letters and len(pats) == 1 and (len(constraints) == 1) and (spec['constraints'][0]['kind'] == 'divisible') and (len(set((c for c in pats[0] if c.isalpha()))) == sum((c.isalpha() for c in pats[0]))) and (constraints[0][4] <= 10000):
        pat = pats[0]
        q = spec['query']
        require(q in pat and spec['mode'] in ('unique', 'count'), 'bad query')
        pos = pat.index(q)
        fixed = [[i, int(ch)] for i, ch in enumerate(pat) if ch.isdigit()]
        counts = {}
        for d in range(1 if pos == 0 else 0, 10):
            r = solve_domain(domain(len(pat), fixed=fixed + [[pos, d]], mod=constraints[0][4]))
            counts[d] = int(r['value'])
        vals = [k for k, v in counts.items() if v]
        require(spec['mode'] == 'count' or len(vals) == 1, 'nonunique or empty projection')
        return {'value': str(len(vals) if spec['mode'] == 'count' else vals[0]), 'values': vals, 'solutions': sum(counts.values()), 'per_digit_count': counts, 'backend': 'r3_digit_DP'}
    return {**feasible_digits(pats, constraints, spec['query'], spec['mode'], distinct_letters=distinct_letters), 'backend': 'bounded_affine_digit_CSP'}

def arrangement_count(n, blocks, fixed):
    require(type(n) is int and 1 <= n <= 100 and (type(fixed) is int) and (0 <= fixed <= n) and all((type(x) is int and x >= 2 for x in blocks)) and (sum(blocks) + fixed <= n), 'disjoint block domain')
    reduced = n - fixed - sum((x - 1 for x in blocks))
    factors = list(range(2, reduced + 1)) + [k for b in blocks for k in range(2, b + 1)]
    return {'value': str(prod(factors)), 'reduced_slots': reduced, 'factors': factors}

def pattern_range(pat, mods, distinct_letters=False):
    require(type(pat) is str and len(pat) <= 18 and (len(pat) >= 1) and all((x in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ' for x in pat)), 'invalid pattern')
    letters = [x for x in pat if x.isalpha()]
    require(len(letters) == len(set(letters)) and len(letters) <= 4, 'repeated letters or variable budget')
    require(all((type(m) is int and m > 0 for m in mods)) and mods, 'moduli')
    require(type(distinct_letters) is bool, 'letter policy')
    mod = lcm(*mods)
    base = domain(len(pat), fixed=[[i, int(x)] for i, x in enumerate(pat) if x.isdigit()], mod=mod)
    base['query'] = 'rank'
    base['rank'] = 1
    if not distinct_letters:
        hi = solve_domain({**base, 'order': 'desc'})
        lo = solve_domain({**base, 'order': 'asc'})
        a, b = (int(lo['value']), int(hi['value']))
        return {'value': str(b - a), 'min': a, 'max': b, 'certificates': [lo, hi], 'backend': 'r3_digit_DP'}
    vals = []
    for ds in product(range(10), repeat=len(letters)):
        if len(ds) != len(set(ds)):
            continue
        m = dict(zip(letters, ds))
        s = ''.join((str(m[x]) if x in m else x for x in pat))
        if s[0] != '0' and int(s) % mod == 0:
            vals.append(int(s))
    require(vals, 'empty digit domain')
    return {'value': str(max(vals) - min(vals)), 'min': min(vals), 'max': max(vals), 'feasible_count': len(vals), 'backend': 'bounded distinct-letter enumeration'}

def bounded_sum(n, lo, hi, target):
    require(all((type(x) is int for x in (n, lo, hi, target))) and 1 <= n <= 64 and (lo <= hi) and (hi - lo <= 128) and (n * (hi - lo + 1) * (n * (hi - lo) + 1) <= 2000000), 'bounded ordered sum budget')
    goal = target - n * lo
    counts = {0: 1}
    states = 1
    if goal < 0 or goal > n * (hi - lo):
        return {'value': '0', 'n': n, 'lo': lo, 'hi': hi, 'target': target, 'states': states}
    for i in range(n):
        nxt = {}
        for s, c in counts.items():
            for x in range(hi - lo + 1):
                if s + x <= goal:
                    nxt[s + x] = nxt.get(s + x, 0) + c
        counts = nxt
        states += len(counts)
    return {'value': str(counts.get(goal, 0)), 'n': n, 'lo': lo, 'hi': hi, 'target': target, 'states': states}

def factor_pairs(total, side, rot):
    require(type(total) is int and 1 <= total <= 10 ** 12 and isinstance(side, F) and (side > 0) and (rot is True), 'positive square count / edge-aligned rotation-equivalent rectangle domain')
    pairs = [[d, total // d] for d in range(1, isqrt(total) + 1) if total % d == 0]
    return {'value': str(len(pairs)), 'tile_pairs': pairs, 'side': str(side), 'rotation_equivalent': True}

def decimal_count(places, bound, pool, distinct):
    require(type(places) is int and 1 <= places <= 9 and (type(bound) is int) and (0 <= bound <= 10) and (distinct is True) and (len(pool) == places + 1) and (len(set(pool)) == len(pool)) and all((type(x) is int and 0 <= x <= 9 for x in pool)), 'one integer digit, integer bound, all supplied digits used once')
    first = sorted((x for x in pool if x < bound))
    tail = arrangement_count(places, [], 0)
    return {'value': str(len(first) * int(tail['value'])), 'allowed_first_digits': first, 'tail_permutations': tail, 'strict_upper_bound': bound, 'backend': 'DEV002 arrangement count'}

def payment_amounts(counts, denoms, excluded):
    require(len(counts) == len(denoms) and 1 <= len(counts) <= 64 and all((type(n) is int and 0 <= n <= 10 ** 6 for n in counts)) and all((type(d) is int and 1 <= d <= 10 ** 9 for d in denoms)) and (type(excluded) is int) and (excluded >= 0), 'invalid bounded coin domain')
    g = gcd(*denoms)
    ds = [d // g for d in denoms]
    cap = sum((n * d for n, d in zip(counts, ds)))
    require(cap <= 1000000, 'scaled payment amount budget')
    bits = 1
    trace = []
    for n, d in zip(counts, ds):
        step = 1
        left = n
        chunks = []
        while left:
            k = min(step, left)
            bits |= bits << k * d
            left -= k
            step *= 2
            chunks.append(k)
        trace.append({'denomination_scaled': d, 'chunks': chunks, 'distinct_count': bits.bit_count()})
    removed = excluded % g == 0 and excluded // g <= cap and bool(bits >> excluded // g & 1)
    return {'value': str(bits.bit_count() - int(removed)), 'gcd': g, 'scaled_max': cap, 'excluded': excluded, 'excluded_reachable': removed, 'trace': trace}
