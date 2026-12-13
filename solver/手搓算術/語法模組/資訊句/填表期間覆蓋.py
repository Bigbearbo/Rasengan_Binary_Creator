# -*- coding: utf-8 -*-
from dataclasses import dataclass
import re
import 解析
TIME = 'second|minute|hour|day|week|month|year'
PERIOD_ORDER = {unit: i for i, unit in enumerate(TIME.split('|'))}
NUMBER = '\\d+(?:[.,]\\d+)?|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|ninety|half'
MONTH = 'january|february|march|april|may|june|july|august|september|october|november|december'
SPAN = f'(?P<number>{NUMBER})\\s+(?P<unit>{TIME})s?\\b'
HORIZON = re.compile(f'\\b(?:in|over|for|after|during)\\s+{SPAN}', re.I)
BOUND = re.compile(f'\\bfor\\s+{SPAN}', re.I)
PERIOD = re.compile(f'\\b(?:each|every|per|a|an)\\s+(?P<unit>{TIME})s?\\b', re.I)
REGULAR = re.compile(f'\\b(?:each|every)\\s+(?P<unit>{TIME})s?\\b', re.I)
MONTHLY_CHANGE = re.compile('\\b(?:each|every) month\\b.*\\b(?:previous|last|prior) month', re.I)
CALENDAR_MONTH = re.compile(f'\\b(?:in|from|to|until|by)\\s+(?P<month>{MONTH})\\b', re.I)
ANNUAL = re.compile('\\b(?:annual(?:ly)?|per year|a year|each year|every year|in (?:1|one) year)\\b', re.I)
PAY = re.compile('\\b(?:salar(?:y|ies)|wages?|pay|earn\\w*|income|revenue|make)\\b', re.I)
MONTH_RATE = re.compile('\\b(?:per|each|every|a) month\\b|\\bmonthly\\b', re.I)
字面期間乘率 = False
門檻扣除 = True

@dataclass(frozen=True)
class Period:
    kind: str
    sentence: int
    text: str
    phrase: str
    unit: str
    number: str = ''
    cadence: str = ''

def _has_period(text, unit):
    return any((m['unit'].lower() == unit for m in PERIOD.finditer(text)))

def _requirements(table):
    q, qn = (table['Q'], table['qn'])
    sources = [(i, sentence) for i, sentence in enumerate(table['sents'], 1) if i != qn]
    sources.extend(((qn, clause['text']) for clause in table['子句'] if clause['句'] == qn))
    for match in HORIZON.finditer(q):
        unit = match['unit'].lower()
        if any((_has_period(text, unit) for _, text in sources)):
            yield Period('question_span', qn, q, match[0], unit, match['number'].lower(), unit)
    for sn, text in sources:
        for match in BOUND.finditer(text):
            unit = match['unit'].lower()
            regular = REGULAR.search(text)
            if regular is None:
                continue
            cadence = regular['unit'].lower()
            if PERIOD_ORDER[unit] >= PERIOD_ORDER[cadence]:
                yield Period('bounded_repeat', sn, text, match[0], unit, match['number'].lower(), cadence)
    month = CALENDAR_MONTH.search(q)
    repeat = next(((sn, text) for sn, text in sources if MONTHLY_CHANGE.search(text)), None)
    earlier_month = next((m for _, text in sources if (m := CALENDAR_MONTH.search(text))), None)
    if month and repeat and earlier_month and (month['month'].lower() != earlier_month['month'].lower()):
        yield Period('calendar_repeat', repeat[0], repeat[1], f"{earlier_month['month']} to {month['month']}", 'month')
    annual = ANNUAL.search(q)
    if annual and PAY.search(q) and any((MONTH_RATE.search(text) for _, text in sources)):
        yield Period('annual_pay', qn, q, annual[0], 'year')

def _tree(value):
    if isinstance(value, dict):
        return (value['概念'], *map(_tree, value['參數']))
    if isinstance(value, list):
        return tuple(map(_tree, value))
    return value

def _op(name):
    return 解析.ZH.get(name, name)

def _unit(name):
    return 解析.ZH_WORD.get(name, name)

def _nodes(node):
    if isinstance(node, tuple) and node:
        yield node
        for arg in node[1:]:
            yield from _nodes(arg)

def _reachable(root, facts):
    equations = {}
    for _, fact, _ in facts:
        if len(fact) == 3 and fact[0] == _op('equation'):
            equations.setdefault(fact[1], []).append(fact[2])
    pending = [root]
    seen = set()
    while pending:
        for node in _nodes(pending.pop()):
            if node in seen:
                continue
            seen.add(node)
            yield node
            pending.extend(equations.get(node, ()))

def _referenced_rows(rows):
    pending = ['Q']
    seen = set()
    lookup = {key.lower(): key for key in rows}
    while pending:
        rid = pending.pop()
        if rid in seen or rid not in rows:
            continue
        seen.add(rid)
        tokens = re.findall('\\b(?:s\\d+\\w*|q[a-z]\\w*)\\b', rows[rid]['relation'].lower())
        pending.extend((lookup[token] for token in tokens if token in lookup))
    return seen

def _門檻(reference, cadence, reachable):
    c = _unit(cadence)
    for node in reachable:
        if node[0] != _op('mul'):
            continue
        rate = any((isinstance(a, tuple) and a and (a[0] == _op('rate')) and (a[-1] == c) for a in node[1:]))
        if rate and any((isinstance(a, tuple) and a and (a[0] == _op('sub')) and (reference in a[2:]) for a in node[1:])):
            return True
    return False

def _covers(period, table, compiler, facts, operands, reachable, used_rows):
    unit = _unit(period.unit)
    if period.kind == 'calendar_repeat':
        return False
    if period.kind == 'annual_pay':
        if (_op('convert'), '1', unit, _unit('month')) in operands:
            return True
        return any((len(fact) == 5 and fact[0] == _op('rate') and (fact[-1] == unit) and ANNUAL.search(table['sents'][sn - 1]) and ((fact[0], fact[1], fact[2], _unit('?'), unit) in reachable) for sn, fact, _ in facts))
    source_numbers = {n['id']: n['值'] for n in table['數字'] if n['句'] == period.sentence and n['單位'] == period.unit and (n['字'].lower() == period.number)}
    if len(source_numbers) != 1:
        return False
    number_id, value = next(iter(source_numbers.items()))
    cadence = _unit(period.cadence)
    for sn, fact, row_id in facts:
        if sn != period.sentence or len(fact) != 5:
            continue
        if fact[0] != _op('duration') or fact[-2:] != (value, unit):
            continue
        if row_id not in used_rows or compiler.R.get(row_id, {}).get('number') != number_id:
            continue
        reference = (*fact[:-2], _unit('?'), unit)
        witness = reference if unit == cadence else (_op('convert'), reference, unit, cadence)
        if witness in operands:
            return True
        if 門檻扣除 and period.kind == 'bounded_repeat' and _門檻(reference, cadence, reachable):
            return True
    if 字面期間乘率 and period.kind == 'question_span':
        for node in reachable:
            if node[0] == _op('mul') and value in node[1:] and any((isinstance(a, tuple) and a and (a[0] == _op('rate')) and (a[-1] == unit) for a in node[1:])):
                return True
    for row_id, row in compiler.R.items():
        ref = compiler.refs.get(row_id)
        if row_id in used_rows and row['number'] == number_id and (row['relation'].strip().lower() == 'convert') and ref:
            node = (_op('convert'), value, unit, cadence)
            if _tree(解析.parse_one(ref.expr + '.')) == node and node in operands:
                return True
    return False

def _question(period):
    if period.kind == 'bounded_repeat':
        return f'The event repeats each {period.cadence}. How many occurrences are covered by "{period.phrase}"?'
    if period.kind == 'calendar_repeat':
        return f'How many monthly changes apply from {period.phrase}?'
    if period.kind == 'annual_pay':
        return 'The question asks for an annual amount. How does the monthly amount enter that total?'
    return f'How does the requested span "{period.phrase}" enter the calculation for Q?'

def 期間缺口(table, compiler):
    requirements = list(dict.fromkeys(_requirements(table)))
    if not requirements:
        return []
    facts = [(sn, _tree(解析.parse_one(line)), rid) for sn, line, rid in compiler.lines]
    root = next((fact for _, fact, rid in reversed(facts) if rid == 'Q' and fact[0] == _op('ask')), ())
    reachable = set(_reachable(root, facts))
    operands = {arg for node in reachable if node[0] == _op('mul') for arg in node[1:]}
    used_rows = _referenced_rows(compiler.R)
    gaps = []
    for period in requirements:
        if _covers(period, table, compiler, facts, operands, reachable, used_rows):
            continue
        gaps.append({'列': 'Q', '格': 'relation', '類': period.kind, '句號': period.sentence, '原文': period.text, '期間': period.phrase, '問': _question(period)})
    return gaps
