# -*- coding: utf-8 -*-
import re
from collections import Counter
import 有限域數位 as B
from 英文讀解_數位選取 import norm, Domain, execute, need, Unread, CARD, L, NUM, ORDINAL, pool
from 英文讀解_數位選取 import _source_parts

def source_parts(q):
    return _source_parts(q)[0]

def clause(raw):
    text = raw[2]
    return text[:-1] if text[-1] in '.?!' else text

def row(raw, role, **bindings):
    start, end, text = raw
    return dict(role=role, source_span=[start, end], source_text=text, bindings=bindings)

def resource(s):
    m = re.fullmatch(f'(?:using|with|from|use) (?:the )?(?P<quant>each of (?:the )?|all (?:of (?:the )?)?)?(?:(?P<n>\\d+) distinct )?{CARD}(?: from)? (?P<ds>{L})(?:,? (?P<once>exactly once(?: each)?|once(?: each)?|each exactly once|each once|only once|at most once(?: each)?|without replacement))?', s)
    if not m:
        return None
    digits = pool(m['ds'])
    selected = int(m['n']) if m['n'] else None
    once = m['once']
    all_used = bool(m['quant']) or (selected is None and once is not None and (once in ('exactly once', 'exactly once each', 'once each', 'each exactly once', 'each once')))
    need(not (m['quant'] and selected is not None), 'conflicting quantifier')
    need(once is not None or selected is not None, 'reuse policy missing')
    if m['quant'] and once and ('at most' in once):
        raise Unread('all/at-most conflict')
    return dict(digits=digits, selected=selected, use_all=all_used)

def ask_fragment(s):
    m = re.fullmatch(f'(?:find|what is|choose|determine) the {ORDINAL}(?P<order>largest|smallest) (?P<width>\\d+)-digit (?:natural )?number', s)
    if m:
        return (int(m['width']), dict(op='rank', rank=int(m['rank'] or 1), order='desc' if m['order'] == 'largest' else 'asc'))
    m = re.fullmatch('how many (?:different |distinct |possible |total )?(\\d+)-digit (?:natural )?numbers', s)
    if m:
        return (int(m[1]), dict(op='count'))
    m = re.fullmatch('(?:find|what is|determine) the (sum|difference) of the largest and smallest (\\d+)-digit (?:natural )?numbers?', s)
    if m:
        return (int(m[2]), dict(op='rank_pair', combine=m[1]))
    return None

def physical_resource_query(s):
    ordinary = ask_fragment(s)
    if ordinary is not None:
        return ordinary
    m = re.fullmatch('(?:find|what is|determine) the largest (minus|plus) the smallest (\\d+)-digit (?:natural )?numbers?', s)
    if m:
        return (int(m[2]), dict(op='rank_pair', combine='difference' if m[1] == 'minus' else 'sum'))
    return None
RESOURCE_OBJECT = '(?:number cards?|digit cards?|cards?|magnets?|tiles?)'
PLACE_NAMES = {'ones': 1, 'units': 1, 'tens': 2, 'hundreds': 3, 'thousands': 4}

def multiplicity_resource(s):
    m = re.fullmatch(f'(?:using|with|from|use) (?:the )?(?:(?:digits?|numbers?|{RESOURCE_OBJECT}) )?(?P<ds>{L}) (?P<times>twice|\\d+ times)(?: each)?', s)
    if not m:
        m = re.fullmatch(f'(?:using|with|from|use) (?P<times>\\d+) (?:copies of |cards for )each (?:of )?(?:the )?(?:(?:digits?|numbers?) )?(?P<ds>{L})', s)
    if not m:
        return None
    raw = m['times']
    n = 2 if raw == 'twice' else int(raw.split()[0])
    ds = pool(m['ds'])
    need(n >= 2 and n * len(ds) <= 18, 'multiplicity resource budget')
    return dict(digits=ds, multiplicity=n, cards=[{'id': f'd{d}_{i}', 'digit': d} for d in ds for i in range(n)])

def placement_resource(s):
    m = re.fullmatch(f'(?:you can |you may |you want to )?(?:place|put|arrange) (?:the |a )?{RESOURCE_OBJECT} (?:with|showing|bearing) (?:the )?(?:natural )?(?:numbers?|digits?) (?P<ds>{L})(?: on (?:it|them))?,? (?P<positions>1 in the (?:ones|units|tens|hundreds|thousands) (?:place|position)(?:(?:, |, and | and )1 in the (?:ones|units|tens|hundreds|thousands) (?:place|position))+)(?P<respectively>,? respectively)?', s)
    if not m:
        return None
    ds = pool(m['ds'])
    ps = [PLACE_NAMES[x] for x in re.findall('1 in the (ones|units|tens|hundreds|thousands) (?:place|position)', m['positions'])]
    need(len(ps) == len(ds) == len(set(ps)) and sorted(ps) == list(range(1, len(ps) + 1)), 'incomplete or repeated positions')
    w = len(ps)
    cards = [{'id': f'd{d}_0', 'digit': d} for d in ds]
    return dict(digits=ds, multiplicity=1, cards=cards, width=w, fixed_cards=[[w - pos, c['id']] for c, pos in zip(cards, ps)] if m['respectively'] else [])

def physical_resource_answer(parts, r, width, ask):
    need(width == len(r['cards']), 'explicit multiplicity/position count must match width')
    d = B.domain(width, sorted(set(r['digits'])), False)
    opts = {'cards': r['cards'], 'required_cards': [c['id'] for c in r['cards']], 'count_kind': 'digit_strings'}
    if r.get('fixed_cards'):
        opts['fixed_cards'] = r['fixed_cards']

    def rank(order, k=1):
        return B.solve_domain(dict(d, query='rank', order=order, rank=k), **opts)
    op = ask['op']
    if op == 'count':
        proof = [B.solve_domain(d, **opts)]
        v = proof[0]['value']
    elif op == 'rank':
        proof = [rank(ask['order'], ask['rank'])]
        v = proof[0]['value']
    elif op == 'rank_pair':
        proof = [rank('desc'), rank('asc')]
        a, b = map(lambda x: int(x['value']), proof)
        v = str(a + b if ask['combine'] == 'sum' else a - b)
    else:
        raise Unread('unsupported resource query')
    return dict(status='ok', value=v, bindings={'domain': d, **opts}, ask=ask, trace=parts, backend=proof)

def read_physical_resource_fragments(parts):
    if len(parts) == 2:
        r = placement_resource(norm(clause(parts[0])))
        if r:
            s = norm(clause(parts[1]))
            a = physical_resource_query(s)
            if a is None:
                if re.fullmatch(f'(?:find|what is|determine) the {ORDINAL}(?:largest|smallest) number(?: you can make| that can be made)?', s):
                    a = physical_resource_query(re.sub(' number(?: you can make| that can be made)?$', f" {r['width']}-digit number", s))
                elif re.fullmatch('how many (?:different |distinct |possible )?numbers can (?:be formed|be made|you make)', s):
                    a = (r['width'], {'op': 'count'})
            need(a is not None, 'unread position query')
            w, ask = a
            return physical_resource_answer([row(parts[0], 'resource and occupied positions', resource=r), row(parts[1], 'query', query=ask)], r, w, ask)
        r = multiplicity_resource(norm(clause(parts[0])))
        a = physical_resource_query(norm(clause(parts[1])))
        if r and a:
            w, ask = a
            return physical_resource_answer([row(parts[0], 'resource multiplicity', resource=r), row(parts[1], 'query', query=ask)], r, w, ask)
    if len(parts) != 1:
        return None
    raw = parts[0]
    s = norm(clause(raw))
    r = a = None
    m = re.fullmatch('(.+?), ((?:find|what is|determine|how many) .+)', s)
    if m:
        r = multiplicity_resource(m[1])
        a = physical_resource_query(m[2].removesuffix(' can be formed').removesuffix(' can be made'))
    if not (r and a):
        m = re.fullmatch('(.+?)(?: that can be (?:formed|made|created|built)| can be (?:formed|made|created|built))?(?: by)? ((?:using|with|from) .+)', s)
        if m:
            r = multiplicity_resource(m[2])
            a = physical_resource_query(m[1])
    if not (r and a):
        return None
    w, ask = a
    return physical_resource_answer([row(raw, 'resource multiplicity and query', resource=r, query=ask)], r, w, ask)

def read_digit_predicate(parts):
    if len(parts) != 1:
        return None
    raw = parts[0]
    s = norm(clause(raw))
    m = re.fullmatch('(?:find|determine|calculate) the number of (\\d+)-digit (?:natural )?numbers? (?:where|in which|such that|with) (.+)', s)
    if not m:
        m = re.fullmatch('how many (\\d+)-digit (?:natural )?numbers? (?:are there (?:where|in which|such that)|(?:have|with)) (.+)', s)
    if not m:
        return None
    w = int(m[1])
    p = m[2]
    distinct = False
    suffix = re.search('(?:,? and (?:all )?(?:the )?digits (?:are|must be) (?:distinct|different)|,? without repeated digits)$', p)
    if suffix:
        distinct = True
        p = p[:suffix.start()]
    a = re.fullmatch('(?:each digit (?:is|must be)|(?:all |the )?digits (?:are|must be)|(?:only )?) (even|odd)(?: digits)?', p)
    if not a:
        a = re.fullmatch('(?:only )?(even|odd) digits', p)
    whole = re.fullmatch('(?:the )?(?:number|numbers) (?:is|are|must be) (even|odd)', p)
    if not (a or whole):
        return None
    need(1 <= w <= 18, 'digit width budget')
    parity = (a or whole)[1]
    r = int(parity == 'odd')
    ds = list(range(r, 10, 2)) if a else list(range(10))
    D = B.domain(w, ds, distinct, mod=1 if a else 2)
    D['remainder'] = 0 if a else r
    proof = B.solve_domain(D)
    ask = {'op': 'count'}
    scope = 'every_digit' if a else 'whole_number'
    return dict(status='ok', value=proof['value'], bindings={'domain': D, 'predicate_scope': scope, 'predicate': parity}, ask=ask, trace=[row(raw, 'domain predicate and query', width=w, scope=scope, parity=parity, distinct=distinct, query=ask)], backend=[proof])

def read_card_fragments(q):
    parts = source_parts(q)
    quantified = read_digit_predicate(parts)
    if quantified is not None:
        return quantified
    physical = read_physical_resource_fragments(parts)
    if physical is not None:
        return physical
    if len(parts) == 2:
        left, right = [norm(clause(m)) for m in parts]
        m = re.fullmatch(f'(?:i want to )?choose (\\d+) of (?:the )?(?:natural )?{CARD} (?P<ds>{L}),? and use all of them to (?:create|make|build|form) a (\\d+)-digit (?:natural )?number', left)
        if m:
            k, w = (int(m[1]), int(m[3]))
            need(k == w, 'selected width mismatch')
            d = Domain(pool(m['ds']), w, policy='shared_once', selected=k)
            a = ask_fragment(re.sub('(?<=largest) possible number$|(?<=smallest) possible number$|(?<=largest) number$|(?<=smallest) number$', f' {w}-digit number', right))
            need(a is not None and a[0] == w, 'unread construction query')
            v, proof = execute(d, a[1])
            return dict(status='ok', value=v, domain=d.__dict__, ask=a[1], trace=[row(parts[0], 'select and construct', domain=d.__dict__), row(parts[1], 'query', query=a[1])], backend=proof)
        m = re.fullmatch(f'there are {CARD} from (\\d) to (\\d)', left)
        if m:
            a = re.fullmatch('if you (?:make|form|build|create) a (\\d+)-digit (?:natural )?number by (?:picking it by allowing duplicates|allowing repeated digits|allowing duplicates|using digits with replacement), (?:find how many possible numbers there are|how many (?:different|possible) numbers can be formed)', right)
            if a:
                lo, hi = (int(m[1]), int(m[2]))
                need(lo <= hi, 'range reversed')
                d = Domain(list(range(lo, hi + 1)), int(a[1]), policy='repeat')
                ask = {'op': 'count'}
                v, proof = execute(d, ask)
                return dict(status='ok', value=v, domain=d.__dict__, ask=ask, trace=[row(parts[0], 'range resource', lo=lo, hi=hi), row(parts[1], 'construct and query', domain=d.__dict__, query=ask)], backend=proof)
    if len(parts) != 1:
        return None
    raw = parts[0]
    s = norm(clause(raw))
    r = a = None
    m = re.fullmatch('(.+?),\\s*((?:find|what is|choose|determine|how many) .+)', s)
    if m:
        r = resource(m[1])
        a = ask_fragment(m[2].removesuffix(' can be formed').removesuffix(' can be made'))
    if not (r and a):
        m = re.fullmatch('(.+?)(?: that can be (?:made|formed|created|built)| can be (?:made|formed|created|built))?(?: by)? ((?:using|with|from) .+)', s)
        if m:
            r = resource(m[2])
            a = ask_fragment(m[1])
    if not (r and a):
        return None
    width, ask = a
    need(1 <= width <= 18, 'width out of range')
    need(r['selected'] is None or r['selected'] == width, 'selected width mismatch')
    need(not r['use_all'] or len(r['digits']) == width, 'all cards width mismatch')
    d = Domain(r['digits'], width, policy='shared_once', use_all=r['use_all'], selected=r['selected'])
    v, proof = execute(d, ask)
    return dict(status='ok', value=v, domain=d.__dict__, ask=ask, trace=[row(raw, 'resource and query', resource=r, query=ask, width=width)], backend=proof)
P = '[0-9A-Z]{1,18}'

def expression(s):
    s = re.sub('\\bplus\\b', '+', s, flags=re.I)
    s = re.sub('\\bminus\\b', '-', s, flags=re.I).strip()
    need(re.fullmatch(f'{P}(?:\\s*[+-]\\s*{P})*', s) is not None, 'unread affine expression')
    s = re.sub('\\s+', '', s)
    atoms = re.findall(P, s)
    z = (0, {})
    for sign, pat in re.findall(f'([+-]?)({P})', s):
        z = B.linear_combine(z, B.linexpr(pat), -1 if sign == '-' else 1)
    return (z, atoms)

def read_symbolic_digits(q):
    parts = source_parts(q)
    patterns = []
    constraints = []
    declared = None
    distinct = False
    policy = 'not specified'
    trace = []
    ask = None
    named_width = {}

    def letters(s):
        need(re.fullmatch('[A-Z](?:\\s*,\\s*(?:and\\s+)?[A-Z]|\\s+and\\s+[A-Z])*', s) is not None, 'invalid letter list')
        a = re.findall('[A-Z]', s)
        need(len(a) == len(set(a)), 'duplicate letter declaration')
        return a

    def width(s):
        return int(s) if s.isdigit() else NUM.get(s.lower())

    def add_pats(ps):
        for p in ps:
            if p not in patterns:
                patterns.append(p)

    def eq(s):
        s = re.sub('\\b(?:equals|is equal to|is)\\b', '=', s, flags=re.I)
        a = s.split('=')
        need(len(a) == 2, 'equation needs two sides')
        x, xp = expression(a[0])
        y, yp = expression(a[1])
        add_pats(xp + yp)
        constraints.append((*B.linear_combine(x, y, -1), 0, 0, 1, 0))

    def declare_width(ps, w):
        need(w is not None and all((len(p) == w for p in ps)), 'declared width mismatch')
        add_pats(ps)
        for p in ps:
            named_width[p] = w

    def question(s):
        nonlocal ask
        m = re.fullmatch('(?:Find|Get|Determine|What is|How much is|what digit is|What digit is|Find the value of|What is the value of) ([A-Z])', s)
        if m:
            need(ask is None, 'multiple queries')
            ask = {'kind': 'unique', 'weights': {m[1]: 1}}
            return True
        m = re.fullmatch('(?:Find|What is|Determine) the sum of (.+)', s)
        if m:
            need(ask is None, 'multiple queries')
            ask = {'kind': 'unique', 'weights': dict(Counter(letters(m[1])))}
            return True
        m = re.fullmatch('How many (?:different|distinct|possible) (?:digits|values) (?:can|could) ([A-Z]) (?:be|take)', s)
        if m:
            need(ask is None, 'multiple queries')
            ask = {'kind': 'count', 'weights': {m[1]: 1}}
            return True
        if s == 'Is there a valid assignment':
            need(ask is None, 'multiple queries')
            ask = {'kind': 'exists', 'weights': {}}
            return True
        return False
    if not re.search('\\b(?=[0-9A-Z]*[A-Z])(?=[0-9A-Z]*\\d)[0-9A-Z]{2,}\\b|\\b[A-Z]{2,}\\b', q) and (not re.search('\\bare (?:distinct )?digits\\b', q)):
        return None
    for raw in parts:
        s = ' '.join(clause(raw).split()).strip().replace('−', '-')
        role = None
        start = len(constraints)
        oldp = set(patterns)
        m = re.fullmatch('(.+) are (distinct digits|digits and may repeat|digits)', s)
        if m:
            need(declared is None, 'repeated declaration')
            declared = letters(m[1])
            distinct = m[2] == 'distinct digits'
            policy = m[2]
            add_pats(declared)
            role = 'symbol declaration'
        elif (m := re.fullmatch('There are different numbers (.+)', s)):
            need(declared is None, 'repeated declaration')
            declared = letters(m[1])
            distinct = True
            policy = 'different numbers'
            add_pats(declared)
            role = 'symbol declaration'
        elif (m := re.fullmatch(f'When (.+), where ({P}) and ({P}) are (\\w+)-digit numbers', s)):
            declare_width([m[2], m[3]], width(m[4]))
            eq(m[1])
            role = 'width and equation'
        elif (m := re.fullmatch(f'If ({P}) and ({P}) are (\\w+)-digit numbers and (.+), (.+)', s)):
            declare_width([m[1], m[2]], width(m[3]))
            eq(m[4])
            need(question(m[5]), 'unread query')
            role = 'width equation and query'
        elif (m := re.fullmatch(f'(Find the sum of .+) in the (\\w+)-digit addition formula (.+)', s)):
            need(question(m[1]), 'unread sum query')
            left = m[3].split('=')[0]
            ps = re.findall(P, left)
            declare_width(ps, width(m[2]))
            eq(m[3])
            role = 'sum query and equation'
        elif (m := re.fullmatch(f'({P}) and ({P}) are (\\w+)-digit numbers', s)):
            declare_width([m[1], m[2]], width(m[3]))
            role = 'width'
        elif (m := re.fullmatch(f'({P}) is a (\\w+)-digit number', s)):
            declare_width([m[1]], width(m[2]))
            role = 'width'
        elif (m := re.fullmatch(f'The (\\w+)-digit number ({P}) (?:is divisible by|is a multiple of) (\\d+)', s)):
            declare_width([m[2]], width(m[1]))
            k = int(m[3])
            need(k > 0, 'divisor must be positive')
            constraints.append((*B.linexpr(m[2]), None, None, k, 0))
            role = 'divisibility'
        elif (m := re.fullmatch(f'The quotient of (\\d+) divided by (\\d+) is the (\\w+)-digit number ({P})', s)):
            declare_width([m[4]], width(m[3]))
            c, w = B.linexpr(m[4])
            k = int(m[2])
            need(k > 0, 'zero divisor')
            constraints.append((c * k - int(m[1]), {a: x * k for a, x in w.items()}, 0, 0, 1, 0))
            role = 'quotient equality'
        elif (m := re.fullmatch(f'The (\\w+)-digit number ({P}) (?:equals|is equal to|is) (.+)', s)):
            declare_width([m[2]], width(m[1]))
            eq(m[2] + '=' + m[3])
            role = 'width and equation'
        elif (m := re.fullmatch(f'({P}) (?:is divisible by|is a multiple of) (\\d+)', s)):
            add_pats([m[1]])
            k = int(m[2])
            need(k > 0, 'divisor must be positive')
            constraints.append((*B.linexpr(m[1]), None, None, k, 0))
            role = 'divisibility'
        elif re.fullmatch(f'{P}(?:\\s*(?:[+-]|plus|minus)\\s*{P})*\\s*(?:=| equals | is equal to )\\s*{P}(?:\\s*(?:[+-]|plus|minus)\\s*{P})*(?: is true)?', s):
            eq(s.removesuffix(' is true'))
            role = 'equation'
        elif question(s):
            role = 'query'
        else:
            raise Unread('unread symbolic clause: ' + s)
        trace.append(row(raw, role, patterns_added=sorted(set(patterns) - oldp), constraint_indices=list(range(start, len(constraints))), query=ask if 'query' in role else None))
    need(ask is not None and constraints, 'missing symbolic query or constraint')
    var = {c for p in patterns for c in p if c.isalpha()}
    need(ask['weights'].keys() <= var, 'query refers to unknown letter')
    need(declared is None or var <= set(declared), 'undeclared letter')
    need(declared is not None or any((len(p) > 1 and any((c.isalpha() for c in p)) for p in patterns)), 'digit domain missing')
    proof = B.feasible_digits(patterns, constraints, None, 'count', distinct_letters=distinct, projection={'constant': 0, 'weights': ask['weights']})
    values = proof['values']
    kind = ask['kind']
    status = 'ok' if kind in ('count', 'exists') or len(values) == 1 else 'infeasible' if not values else 'underdetermined'
    value = str(len(values)) if kind == 'count' else bool(values) if kind == 'exists' else str(values[0]) if len(values) == 1 else None
    return dict(status=status, value=value, value_type='boolean' if kind == 'exists' else 'number', bindings={'patterns': patterns, 'constraints': constraints, 'distinct_letters': distinct, 'policy': policy, 'declared_widths': named_width}, ask=ask, trace=trace, backend=[proof])
