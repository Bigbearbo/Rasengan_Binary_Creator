# -*- coding: utf-8 -*-
import re
from dataclasses import dataclass, asdict
import 有限域數位 as B
import 題文正規
NUM = dict(zip('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen'.split(), range(1, 19)))
ORD = dict(zip('first second third fourth fifth sixth seventh eighth ninth tenth'.split(), range(1, 11)))

def norm(s):
    s = s.lower().replace('–', '-').replace('’', "'")
    s = re.sub('\\b(' + '|'.join(NUM) + ')\\b', lambda m: str(NUM[m[0]]), s)
    s = re.sub('\\b(' + '|'.join(ORD) + ')\\b', lambda m: str(ORD[m[0]]) + 'th', s)
    return re.sub('\\s+', ' ', s).strip()
L = '[0-9](?:(?:\\s*,\\s*(?:and\\s+)?|\\s+and\\s+)[0-9])+'
CARD = '(?:digit cards?|number cards?|cards?|digits?|numbers?)'
ONCE = '(?:exactly once(?: each)?|only once|once(?: each)?)'
FORM = '(?:make|build|form|create)'
OBJ = '(?:(?P<count>a|an|\\d+) )?(?P<width>\\d+)-(?:digit (?P<natural>natural )?numbers?|character (?P<code>codes?))'
ORDINAL = '(?:(?P<rank>\\d+)(?:st|nd|rd|th) )?'

@dataclass
class Domain:
    digits: list
    width: int
    count: int = 1
    kind: str = 'natural'
    policy: str = 'unknown'
    use_all: bool = False
    selected: int | None = None
    fixed: list | None = None
    leading_zero_explicit: bool = False
    width_explicit: bool = True

class Unread(ValueError):
    pass

def need(ok, why):
    if not ok:
        raise Unread(why)

def pool(s):
    a = list(map(int, re.findall('\\d', s)))
    need(len(a) == len(set(a)), 'repeated physical card values not supported by existing backend')
    return a

def obj(m):
    g = m.groupdict()
    return (int(g['width']), int(g['count']) if g.get('count', '') not in (None, 'a', 'an') else 1, 'code' if g.get('code') else 'natural')

def _source_parts(q):
    raw_parts = []
    pos = 0
    for text in 題文正規.切句(q, '舊'):
        text = text.strip()
        if not text:
            continue
        start = q.find(text, pos)
        need(start >= pos and (not q[pos:start].strip()), 'sentence source missing')
        pos = start + len(text)
        raw_parts.append((start, pos, text))
    need(not q[pos:].strip(), 'unread source tail')
    parts = [norm(text[:-1] if text[-1] in '.?!' else text) for _, _, text in raw_parts]
    need(bool(parts), 'empty')
    return (raw_parts, parts)

def parse(q):
    raw_parts, parts = _source_parts(q)
    trace = []
    d = None
    ask = None
    pending_rank = None
    pending_swap = None
    for s in parts:
        m = re.fullmatch(f'(?:use|choose) (?:the )?(?:(?P<selected>\\d+) distinct )?{CARD}(?: from)? (?P<pool>{L})(?: (?P<once>{ONCE}))? to {FORM} {OBJ}(?:, using each chosen card once)?', s)
        if m:
            need(d is None, 'second domain not supported')
            w, c, k = obj(m)
            g = m.groupdict()
            selected = int(g['selected']) if g['selected'] else None
            once = bool(g['once'])
            d = Domain(pool(g['pool']), w, c, k, 'shared_once' if selected is not None or once else 'unknown', once and selected is None, selected)
            trace.append({'role': 'domain', 'clause': s, 'bindings': asdict(d)})
            continue
        m = re.fullmatch(f'choose (?P<selected>\\d+) distinct {CARD} from (?P<pool>{L})', s)
        if m:
            need(d is None, 'second domain')
            d = Domain(pool(m['pool']), int(m['selected']), selected=int(m['selected']), policy='shared_once', width_explicit=False)
            trace.append({'role': 'selection', 'clause': s, 'bindings': asdict(d)})
            continue
        if re.fullmatch('use each chosen (?:digit|card) once', s):
            need(d is not None and d.selected is not None, 'no selection')
            d.policy = 'shared_once'
            trace.append({'role': 'reuse', 'clause': s})
            continue
        if s == 'the digits must be distinct within each number but may be reused in the other number':
            need(d is not None and d.count == 2 and (d.policy == 'unknown'), 'conflicting reuse')
            d.policy = 'within_once'
            trace.append({'role': 'reuse', 'clause': s})
            continue
        if s == 'leading zero is allowed':
            need(d is not None and d.kind == 'code', 'zero policy contradicts natural number domain')
            d.leading_zero_explicit = True
            trace.append({'role': 'leading zero', 'clause': s})
            continue
        if s in ('digits may be repeated', 'the digits may be repeated'):
            need(d is not None and d.policy == 'unknown' and (d.count == 1), 'conflicting reuse')
            d.policy = 'repeat'
            trace.append({'role': 'reuse', 'clause': s})
            continue
        m = re.fullmatch('take the (\\d+)(?:st|nd|rd|th) (smallest|largest) number you can make, then swap its (\\d+)(?:st|nd|rd|th) and (\\d+)(?:st|nd|rd|th) digits counted from the left', s)
        if m:
            need(d is not None and d.count == 1 and (pending_rank is None) and (ask is None), 'rank action missing domain')
            pending_rank = {'rank': int(m[1]), 'order': 'asc' if m[2] == 'smallest' else 'desc'}
            pending_swap = [int(m[3]) - 1, int(m[4]) - 1]
            need(len(set(pending_swap)) == 2 and all((0 <= i < d.width for i in pending_swap)), 'swap positions invalid')
            trace.append({'role': 'rank and swap', 'clause': s})
            continue
        m = re.fullmatch(f'use (?:the )?all {CARD} (?P<pool>{L}) once and find the (?P<rank>\\d+)(?:st|nd|rd|th) (?P<order>largest|smallest) {OBJ}', s)
        if m:
            need(d is None and ask is None, 'multiple domains')
            w, c, k = obj(m)
            d = Domain(pool(m['pool']), w, c, k, 'shared_once', True)
            ask = {'op': 'rank', 'rank': int(m['rank']), 'order': 'desc' if m['order'] == 'largest' else 'asc'}
            trace.append({'role': 'domain and ask', 'clause': s})
            continue
        m = re.fullmatch(f'given the {CARD} (?P<pool>{L}), how many (?:total |different )?{OBJ} can be formed by using all of them', s)
        if m:
            need(d is None and ask is None, 'multiple domains')
            w, c, k = obj(m)
            d = Domain(pool(m['pool']), w, c, k, 'shared_once', True)
            ask = {'op': 'count'}
            trace.append({'role': 'domain and ask', 'clause': s})
            continue
        m = re.fullmatch(f'how many different {OBJ} can be formed by using the \\d+ {CARD} (?P<pool>{L}) only once', s)
        if m:
            need(d is None and ask is None, 'multiple domains')
            w, c, k = obj(m)
            a = pool(m['pool'])
            declared = int(re.search('using the (\\d+)', s)[1])
            need(declared == len(a), 'declared pool size mismatch')
            d = Domain(a, w, c, k, 'shared_once', True)
            ask = {'op': 'count'}
            trace.append({'role': 'domain and ask', 'clause': s})
            continue
        m = re.fullmatch(f'find the (?P<op>sum|difference) of the largest and smallest {OBJ} that can be formed by drawing (?P<selected>\\d+) different {CARD} from (?P<pool>{L})', s)
        if m:
            need(d is None and ask is None, 'multiple domains')
            w, c, k = obj(m)
            d = Domain(pool(m['pool']), w, c, k, 'shared_once', False, int(m['selected']))
            ask = {'op': 'rank_pair', 'combine': m['op']}
            trace.append({'role': 'domain and ask', 'clause': s})
            continue
        m = re.fullmatch(f'you are trying to {FORM} {OBJ} using (?P<selected>\\d+) {CARD} of (?P<pool>{L}) only once', s)
        if m:
            need(d is None, 'multiple domains')
            w, c, k = obj(m)
            d = Domain(pool(m['pool']), w, c, k, 'shared_once', True, int(m['selected']))
            trace.append({'role': 'domain', 'clause': s})
            continue
        m = re.fullmatch(f'when (?P<selected>\\d+) of the {CARD} (?P<pool>{L}) are used once to form the (?P<order>largest|smallest) {OBJ}, what is the number on the unused card', s)
        if m:
            need(d is None and ask is None, 'multiple domains')
            w, c, k = obj(m)
            d = Domain(pool(m['pool']), w, c, k, 'shared_once', False, int(m['selected']))
            ask = {'op': 'unused', 'order': 'desc' if m['order'] == 'largest' else 'asc'}
            trace.append({'role': 'domain and ask', 'clause': s})
            continue
        a = None
        if re.fullmatch('how many (?:different |such |possible )?(?:numbers|codes) can (?:be made|you make)', s):
            a = {'op': 'count', 'ask_kind': 'code' if 'codes' in s else 'natural'}
        m = re.fullmatch('how many such numbers have (\\d) in the (ones|tens|hundreds) place', s)
        if m:
            need(d is not None, 'no domain')
            idx = d.width - {'ones': 1, 'tens': 2, 'hundreds': 3}[m[2]]
            need(idx >= 0, 'place outside width')
            d.fixed = [[idx, int(m[1])]]
            a = {'op': 'count', 'ask_kind': 'natural'}
        m = re.fullmatch(f'(?:what is|find|choose) the {ORDINAL}(?P<order>smallest|largest)(?: (?P<width>\\d+)-digit)? (?:possible )?number(?: you can make)?', s)
        if m:
            need(d is not None, 'no domain')
            need(m['width'] is None or int(m['width']) == d.width, 'query width mismatch')
            d.width_explicit = d.width_explicit or m['width'] is not None
            a = {'op': 'rank', 'rank': int(m['rank'] or 1), 'order': 'asc' if m['order'] == 'smallest' else 'desc', 'ask_kind': 'natural'}
        m = re.fullmatch('what is the (\\d+)(?:st|nd|rd|th) code in (ascending|descending) lexicographic order', s)
        if m:
            a = {'op': 'rank', 'rank': int(m[1]), 'order': 'asc' if m[2] == 'ascending' else 'desc', 'ask_kind': 'code'}
        m = re.fullmatch('what is the (largest|smallest) possible (difference|sum)(?: between the (?:2 numbers|larger and the smaller number)| of the 2 numbers)?', s)
        if m:
            a = {'op': 'joint', 'sense': 'max' if m[1] == 'largest' else 'min', 'combine': m[2]}
        m = re.fullmatch('find the (sum|difference) between the largest number and the smallest number that can be made', s)
        if m:
            a = {'op': 'rank_pair', 'combine': m[1]}
        if s == 'what is the sum of the 2 numbers' and pending_rank is not None:
            a = {'op': 'swap_sum', **pending_rank, 'swap': pending_swap}
        if a is not None:
            need(ask is None, 'multiple questions')
            ask = a
            trace.append({'role': 'ask', 'clause': s, 'bindings': a})
            continue
        raise Unread('unread clause: ' + s)
    need(d is not None and ask is not None, 'missing domain or query')
    need(d.policy != 'unknown', 'reuse unspecified')
    need(d.width_explicit, 'object width not stated')
    need(1 <= d.width <= 18 and d.count in (1, 2), 'unsupported width/count')
    need(d.kind != 'code' or 0 not in d.digits or d.leading_zero_explicit, 'leading-zero policy not explicit')
    need(pending_rank is None or ask['op'] == 'swap_sum', 'unconsumed action')
    need(d.selected is None or d.selected == d.width * d.count, 'selection size mismatch')
    need(not d.use_all or len(d.digits) == d.width * d.count, 'all cards must match position count')
    need(ask.get('ask_kind', d.kind) == d.kind, 'query object kind mismatch')
    need(len(trace) == len(raw_parts), 'clause trace incomplete')
    for row, (start, end, text) in zip(trace, raw_parts):
        row.update(source_span=[start, end], source_text=text)
    return (d, ask, trace)

def execute(d, a):
    n = d.width
    op = a['op']
    kind = d.kind

    def base(length=n):
        D = B.domain(length, d.digits, d.policy != 'repeat', d.fixed or [])
        D['nonzero'] = [] if kind == 'code' else [0]
        return D

    def rank(order, k=1):
        return B.solve_domain({**base(), 'query': 'rank', 'order': order, 'rank': k}, object_kind=kind)
    if op == 'count' or op == 'rank':
        need(d.count == 1, 'single domain required')
        r = B.solve_domain(base(), object_kind=kind) if op == 'count' else rank(a['order'], a['rank'])
        return (r['value'], [r])
    if op == 'unused':
        need(d.count == 1 and kind == 'natural' and (d.policy == 'shared_once'), 'unused-card query requires unique cards')
        r = rank(a['order'])
        left = set(d.digits) - set(map(int, r['value']))
        need(len(left) == 1, 'unused card not unique')
        return (str(next(iter(left))), [r])
    if op == 'swap_sum':
        need(d.count == 1 and kind == 'natural', 'swap query requires a single natural number')
        r = rank(a['order'], a['rank'])
        v = list(r['value'])
        i, j = a['swap']
        v[i], v[j] = (v[j], v[i])
        need(v[0] != '0', 'swap would break fixed-width natural number')
        return (str(int(r['value']) + int(''.join(v))), [r, {'swap': a['swap'], 'new_value': ''.join(v)}])
    if op == 'rank_pair':
        need(d.count == 1 and kind == 'natural', 'single natural-number domain required')
        hi, lo = (rank('desc'), rank('asc'))
        x, y = (int(hi['value']), int(lo['value']))
        return (str(x + y if a['combine'] == 'sum' else x - y), [hi, lo])
    need(op == 'joint' and d.count == 2 and (kind == 'natural') and (not d.fixed), 'unsupported joint object')
    need(a['combine'] != 'difference' or a['sense'] == 'max', 'minimum absolute difference needs explicit constraint')
    w = [10 ** i for i in range(n - 1, -1, -1)]
    sign = -1 if a['combine'] == 'difference' else 1
    if d.policy == 'shared_once':
        D = base(2 * n)
        D['nonzero'] = [0, n]
        r = B.solve_domain(D, object_kind='positions', objective={'weights': w + [sign * x for x in w], 'sense': a['sense']})
        return (r['value'], [r])
    need(d.policy == 'within_once' and (not d.use_all), 'unsupported independent policy')
    first = 'desc' if a['sense'] == 'max' else 'asc'
    second = first if sign == 1 else 'asc' if first == 'desc' else 'desc'
    x, y = (rank(first), rank(second))
    return (str(int(x['value']) + sign * int(y['value'])), [x, y])

def 位值適用(question):
    digit_word = re.search('\\b[0-9A-Z]*[A-Z][0-9A-Z]+\\b|\\b[0-9][A-Z][0-9A-Z]*\\b', question)
    declared_digits = re.search('\\bare (?:distinct )?digits\\b', question, re.I)
    return bool((digit_word or declared_digits) and re.search('=|\\b(?:equals|is|quotient)\\b', question, re.I))

def 適用(question):
    return 位值適用(question) or bool(re.search('\\b(?:cards?|digits?)\\b|\\b\\w+-(?:digit|character)\\b', question, re.I) or re.search('\\b(?:magnets?|tiles?)\\b.*\\b(?:ones|units|tens|hundreds|thousands) (?:place|position)\\b', question, re.I | re.S))

def read_physical_cards(question, *, counts=True, positional=False):
    parts, clauses = _source_parts(question)
    if not clauses:
        return None
    legacy = bool(re.fullmatch('there are exactly \\d+ cards', clauses[0]))
    named = positional and counts and re.fullmatch('there are (\\d+) physical cards: (a [a-z]+ [0-9](?:(?:, |, and | and )a [a-z]+ [0-9])*)', clauses[0])
    if not legacy and (not named):
        return None
    cards = [] if legacy else [{'id': m[0], 'digit': int(m[1])} for m in re.findall('a ([a-z]+) ([0-9])', named[2])]
    declared = int(re.search('\\d+', clauses[0])[0])
    width = None
    distinct = None
    required = []
    ask = None
    trace = []
    sense = None
    allowed = {}
    pinned = []
    once = legacy

    def positions(phrase):
        need(width is not None, 'position without width')
        names = {'ones': width - 1, 'tens': width - 2, 'hundreds': width - 3, 'thousands': width - 4}
        words = phrase.split(' or ')
        need(all((x in names and names[x] >= 0 for x in words)), 'unknown or out-of-range digit position')
        return sorted({names[x] for x in words})

    def card_ids(phrase):
        ids = re.split(', (?:and )?| and ', phrase)
        need(len(ids) == len(set(ids)) and set(ids) <= {c['id'] for c in cards}, 'unknown or repeated position card')
        return ids
    for i, (s, raw) in enumerate(zip(clauses, parts)):
        role = None
        if i == 0:
            role = 'card count' if legacy else 'physical pool and count'
        elif re.fullmatch('the [a-z]+ card shows [0-9](?:(?:, |, and | and )the [a-z]+ card shows [0-9])*', s):
            need(not cards and width is None, 'multiple or misplaced card pools')
            cards = [{'id': m[0], 'digit': int(m[1])} for m in re.findall('the ([a-z]+) card shows ([0-9])', s)]
            role = 'physical pool'
        elif (m := re.fullmatch('choose (\\d+) different physical cards and place them side by side to make the (largest|smallest) possible (\\d+)-digit number', s)):
            need(cards and width is None and (ask is None), 'misplaced selection')
            width = int(m[1])
            need(width == int(m[3]), 'selection width mismatch')
            sense = 'max' if m[2] == 'largest' else 'min'
            role = 'selection objective'
        elif counts and (m := re.fullmatch('choose (\\d+) different physical cards and place them side by side to make a (\\d+)-digit number', s)):
            need(cards and width is None and (ask is None), 'misplaced selection')
            width = int(m[1])
            need(width == int(m[2]), 'selection width mismatch')
            role = 'selection'
        elif named and (m := re.fullmatch('choose (\\d+) (?:cards|of them) to form a (\\d+)-digit number(, using each physical card at most once)?', s)):
            need(width is None and ask is None, 'misplaced selection')
            width = int(m[1])
            need(width == int(m[2]), 'selection width mismatch')
            once = bool(m[3])
            role = 'selection'
        elif named and s == 'each physical card can be used at most once':
            need(width is not None and (not once) and (ask is None), 'misplaced or repeated card policy')
            once = True
            role = 'physical use policy'
        elif positional and (m := re.fullmatch('the ([a-z]+(?:(?:, |, and | and )[a-z]+)*) cards? may (?:be placed|go) only in the ([a-z]+(?: or [a-z]+)*) position', s)):
            need(width is not None and ask is None, 'misplaced position restriction')
            ps = positions(m[2])
            for id in card_ids(m[1]):
                allowed[id] = sorted(set(allowed.get(id, range(width))) & set(ps))
            role = 'allowed identity positions'
        elif named and (m := re.fullmatch('the ([a-z]+(?:(?:, |, and | and )[a-z]+)*) cards? may (?:normally )?go in (any|either) position', s)):
            need(width is not None and ask is None and (m[2] != 'either' or width == 2), 'misplaced position permission')
            for id in card_ids(m[1]):
                need(id not in allowed, 'conflicting position permission')
            role = 'unrestricted positions'
        elif positional and (m := re.fullmatch('(?:for this question, )?the ([a-z]+) card must occupy the ([a-z]+) position', s)):
            need(width is not None and ask is None, 'misplaced fixed card')
            id = card_ids(m[1])[0]
            ps = positions(m[2])
            need(len(ps) == 1 and all((pair[0] != ps[0] for pair in pinned)), 'conflicting fixed positions')
            pinned.append([ps[0], id])
            role = 'fixed card position'
        elif (m := re.fullmatch('the (\\d+) cards used (must show different digits|may show the same digit)', s)):
            need(width is not None and int(m[1]) == width and (distinct is None) and (ask is None), 'conflicting digit policy')
            distinct = m[2] == 'must show different digits'
            role = 'digit policy'
        elif (m := re.fullmatch('in addition, you must use the ([a-z]+) card', s)):
            need(width is not None and ask is None and (m[1] in {c['id'] for c in cards}) and (m[1] not in required), 'unknown or repeated required card')
            required.append(m[1])
            role = 'required identity'
        elif counts and (re.fullmatch('how many different numbers can you make', s) or (named and (m := re.fullmatch('how many different (\\d+)-digit numbers can be formed', s)) and (int(m[1]) == width))):
            need(width is not None and ask is None and (sense is None), 'count objective conflict')
            ask = {'op': 'count', 'count_kind': 'digit_strings'}
            role = 'ask'
        elif counts and re.fullmatch('how many different physical placements are possible', s):
            need(width is not None and ask is None and (sense is None), 'count objective conflict')
            ask = {'op': 'count', 'count_kind': 'physical_placements'}
            role = 'ask'
        elif counts and (m := re.fullmatch(f'what is the {ORDINAL}(?P<order>smallest|largest) distinct number you can make', s)):
            need(width is not None and ask is None and (sense is None), 'rank objective conflict')
            ask = {'op': 'rank', 'count_kind': 'digit_strings', 'rank': int(m['rank'] or 1), 'order': 'asc' if m['order'] == 'smallest' else 'desc'}
            role = 'ask'
        elif (m := re.fullmatch('what is the (largest|smallest) number you can make', s)):
            need(width is not None and ask is None and (sense is not None) and ((m[1] == 'largest') == (sense == 'max')), 'objective mismatch')
            ask = {'op': 'optimal value'}
            role = 'ask'
        elif (m := re.fullmatch('in a placement that gives the (largest|smallest) number, what digit is shown on the unused card', s)):
            need(width is not None and ask is None and (sense is not None) and (declared - width == 1) and ((m[1] == 'largest') == (sense == 'max')), 'unused card or objective mismatch')
            ask = {'op': 'unused digit'}
            role = 'ask'
        elif (m := re.fullmatch('in a placement that gives the (largest|smallest) number, how many ([a-z]+) cards are left unused', s)):
            need(width is not None and ask is None and (sense is not None) and ((m[1] == 'largest') == (sense == 'max')) and (m[2] in {c['id'] for c in cards}), 'unknown card or objective mismatch')
            ask = {'op': 'unused identity count', 'id': m[2]}
            role = 'ask'
        else:
            raise Unread('unread physical-card clause: ' + s)
        need(ask is None or i == len(clauses) - 1, 'question not final')
        start, end, text = raw
        trace.append({'role': role, 'clause': s, 'source_span': [start, end], 'source_text': text})
    if named and distinct is None:
        distinct = False
    need(len(cards) == declared and len({c['id'] for c in cards}) == declared and (width is not None) and (1 <= width <= declared <= 18) and (distinct is not None) and once and (ask is not None), 'incomplete physical card domain')
    d = B.domain(width, sorted({c['digit'] for c in cards}), distinct)
    position_options = {}
    if allowed or pinned:
        position_options = {'card_positions': allowed, 'fixed_cards': pinned}
    if ask['op'] in ('count', 'rank'):
        if ask['op'] == 'rank':
            d.update(query='rank', rank=ask['rank'], order=ask['order'])
        bindings = {'domain': d, 'cards': cards, 'required_cards': required, 'count_kind': ask['count_kind'], **position_options}
        try:
            proof = B.solve_domain(d, cards=cards, required_cards=required, count_kind=ask['count_kind'], **position_options)
        except B.Refuse as exc:
            if ask['op'] != 'rank' or str(exc) != 'rank outside feasible set':
                raise
            return {'status': 'rank_outside', 'value': None, 'bindings': bindings, 'ask': ask, 'trace': trace, 'backend': []}
        return {'status': proof['status'], 'value': proof['value'], 'bindings': bindings, 'ask': ask, 'trace': trace, 'backend': [proof]}
    weights = None
    if ask['op'] == 'unused digit':
        weights = {c['id']: c['digit'] for c in cards}
    elif ask['op'] == 'unused identity count':
        weights = {c['id']: int(c['id'] == ask['id']) for c in cards}
    bindings = {'domain': d, 'cards': cards, 'required_cards': required, 'objective': {'weights': [10 ** i for i in range(width - 1, -1, -1)], 'sense': sense}, 'unused_weights': weights, **position_options}
    try:
        proof = B.solve_domain(**{'d': bindings['domain'], **{k: v for k, v in bindings.items() if k != 'domain'}})
    except B.Refuse as e:
        if str(e) != 'no feasible objective':
            raise
        return {'status': 'infeasible', 'reason': str(e), 'bindings': bindings, 'ask': ask, 'trace': trace}
    return {'status': proof['status'], 'value': proof['value'], 'bindings': bindings, 'ask': ask, 'trace': trace, 'backend': [proof]}

def solve(question, *, physical=True, counts=False, positional=False):
    try:
        if physical:
            result = read_physical_cards(question, counts=counts, positional=positional)
            if result is not None:
                return result
        d, a, trace = parse(question)
        val, proof = execute(d, a)
        return {'status': 'ok', 'value': val, 'domain': asdict(d), 'ask': a, 'trace': trace, 'backend': proof}
    except (ValueError, B.Refuse) as e:
        original_refusal = str(e)
    from 英文讀解_數位選取_組合 import read_card_fragments, read_symbolic_digits
    for parser in (read_card_fragments, read_symbolic_digits):
        if parser is read_symbolic_digits and (not 位值適用(question)):
            continue
        try:
            result = parser(question)
        except (Unread, B.Refuse):
            continue
        if result is not None:
            return result
    return {'status': 'unread', 'reason': original_refusal}
