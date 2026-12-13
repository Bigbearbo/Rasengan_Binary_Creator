# -*- coding: utf-8 -*-
import re
from fractions import Fraction

def _norm(s):
    return re.sub('\\s+', '', str(s).lower()).rstrip('.').replace(',—)', ',-)')

def static_key(line):
    s = str(line).strip().lower().rstrip('.')
    m = re.fullmatch("have\\(\\s*([a-z][a-z\\-\\' ]*)\\s*,\\s*([a-z][a-z\\-\\' ]*)\\s*,\\s*(\\?|\\d+(?:\\.\\d+)?(?:/\\d+)?)\\s*(?:,\\s*(-|—|start|now)\\s*)?\\)", s)
    if m:
        try:
            v = '?' if m[3] == '?' else str(Fraction(m[3]))
        except (ValueError, ZeroDivisionError):
            return ('exact', _norm(s))
        return ('static_have', m[1].strip(), m[2].strip(), v)
    return ('exact', _norm(s))

def same_static(a, b):
    return static_key(a) == static_key(b)

def rows_match(row, wanted, source, static=False):
    if row.get('原句') != source or not str(row.get('判', '')).startswith('用 '):
        return False
    routes = row.get('路') or {}
    key = static_key if static else _norm
    if not routes or not wanted:
        return False
    expect = sorted((key(x) for x in wanted))
    return all((isinstance(ls, list) and ls and all((isinstance(x, str) for x in ls)) and (sorted((key(x) for x in ls)) == expect) for ls in routes.values()))

def 補讀人名(names, candidates, namebad, common):
    excluded = set(namebad) | set(common._還原().表()['_功能']) | set(common.基數) | set(common.倍數)
    return frozenset((str(x).lower() for x in set(names) | set(candidates) if str(x).lower() not in excluded))

def 可補空路(cand):
    return not cand or (set(cand) == {'構式'} and cand['構式'] == [])

def 候選(s, q, n, sents, per, names, K, P, root):
    import 群體句法 as G, 配對句法 as C, 跨句省略 as E
    numeric = lambda x: K._num_tokens(K.doc(x))
    kw = dict(names=names, common=P, numeric=numeric)
    out = []
    for tag, pattern, fn in (('P02', '\\b(of|rest|remaining|each|every)\\b', lambda: G.分析(s, q, n, sents, per, project_root=root, **kw)), ('P03', '\\b(respectively|each|former|latter)\\b', lambda: C.分析(s, q, n, sents, per, **kw)), ('P04', '\\b(as many|same number|too|as well)\\b', lambda: E.分析(s, q, n, sents, per, **kw))):
        if re.search(pattern, s, re.I):
            r = fn()
            if r is not None:
                out.append({'模組': tag, **r})
    return out

def _direct_question(q, names, P):
    import 跨句省略 as E
    a = E._question(q, names, P)
    return f'have({a[0]}, {a[1]}, ?, -)' if a else None

def _static_p03_question(q, sents, per, names, P, numeric):
    import 配對句法 as C
    import 跨句省略 as E
    r = C.問句候選(q, sents, per, names=names, common=P, numeric=numeric)
    if r:
        return r['ask']
    a = _direct_question(sents[-1], names, P)
    if not a or len(per) != len(sents) - 1:
        return None
    keys = set()
    for index, (source, row) in enumerate(zip(sents, per), 1):
        if row.get('句號') != index:
            return None
        pair = C.分析(source, q, index, sents, per[:index - 1], names=names, common=P, numeric=numeric)
        if pair:
            if not rows_match(row, pair['lines'], source, static=True):
                return None
            holdings = pair['角色']
        else:
            fact = E._anchor(source, index, names, P, numeric)
            if not fact or fact['tense'] != 'present' or (not E._confirmed(row, fact, source, index)):
                return None
            holdings = (fact,)
        for holding in holdings:
            key = (holding['owner'], holding['item'])
            if key in keys:
                return None
            keys.add(key)
    kind, owner, item, _ = static_key(a)
    if kind == 'static_have' and (owner, item) in keys:
        return a
    return None

def 所求候選(q, sents, per, names, K, P):
    import 跨句省略 as E
    numeric = lambda x: K._num_tokens(K.doc(x))
    tags = {tag for row in per for tag in row.get('路') or {} if tag in ('P03', 'P04')}
    if tags == {'P03'}:
        return _static_p03_question(q, sents, per, names, P, numeric)
    if tags == {'P04'}:
        return E.問句候選(q, sents, per, names=names, common=P, numeric=numeric)
    return None
_SUBSET_COPULA_ASK = re.compile('how many (?:of the )?(?P<group>[a-z]+) are (?:(?P<negation>not) )?(?P<label>(?:a[n]? )?[a-z]+)\\?', re.I)
_SUBSET_NAMED_ASK = re.compile("how many (?P<label>[a-z]+) (?P<group>[a-z]+) does (?P<owner>[a-z][a-z\\'\\-]*) (?:have|own)\\?", re.I)

def 子集計數試接(sents, rows, existing_ask, P, root):
    import 群體句法 as G
    if len(sents) != 3 or len(rows) != 2 or (not 可補空路(rows[1]['路'])):
        return None
    candidates = rows[1].get('P06候選', ())
    if len(candidates) != 1:
        return None
    fact = candidates[0]
    if fact['模組'] != 'P02' or fact['型'] != 'count':
        return None
    named = _SUBSET_NAMED_ASK.fullmatch(sents[2])
    match = named or _SUBSET_COPULA_ASK.fullmatch(sents[2])
    if match is None:
        return None
    context = fact['證據']['先行群']
    owner, group, label = (context['主體'], context['群'], fact['類'])
    _, base, wn = G.tables(str(root.resolve()))
    if G.noun(match['group'].lower(), P, base, wn) != group:
        return None
    if G.attribute(match['label'], base, group, P, wn) != label:
        return None
    if named and named['owner'].lower() != owner:
        return None
    start, end = fact['證據']['本句']['跨度']['qty']
    quantity = int(sents[1][start:end])
    item = f'{label} {group}'
    part = f'have({owner}, {item}, ?, -)'
    whole = f'have({owner}, {group}, ?, -)'
    ask = part
    if not named and match['negation']:
        ask = f'sub({whole}, {part})'
    if existing_ask is not None and (not same_static(existing_ask, ask)):
        if named or not same_static(existing_ask, whole):
            return None
    return (f'have({owner}, {item}, {quantity}, -)', ask)
_POOL_AMOUNT = '(?P<measure>pieces? of )?(?P<item>[a-z]+)'
_POOL_HOLD = re.compile(f"(?P<owner>[A-Z][A-Za-z'-]*) has (?P<count>\\d+|[a-z]+) {_POOL_AMOUNT}\\.")
_POOL_SHARE = re.compile('they (?:decide to )?(?:share|split) the (?P<item>[a-z]+) (?:equally|evenly) (?:between|among) (?:the )?(?P<count>[1-9]\\d*|[a-z]+) of them\\.', re.I)
_POOL_ASK = re.compile(f'how many {_POOL_AMOUNT} (?:will each (?:one|person) (?:get|receive)|does each person get)\\?', re.I)

def 合池均分試接(sents, atoms, rows, P):
    share = _POOL_SHARE.fullmatch(sents[1])
    question = _POOL_ASK.fullmatch(sents[2])
    if not share or not question or atoms[-2:] != sents[-2:] or (not 可補空路(rows[1]['路'])):
        return None
    split = re.split(',\\s+(?:and\\s+)?|\\s+and\\s+', sents[0].removesuffix('.'))
    if [s + '.' for s in split] != atoms[:-2]:
        return None
    raw_count = share['count'].lower()
    recipients = int(raw_count) if raw_count.isdecimal() else P.基數.get(raw_count)
    if recipients is None or recipients < 2 or recipients != len(split):
        return None
    item = P.原形(question['item'].lower())
    measured = bool(question['measure'])
    if P.原形(share['item'].lower()) != item or not item or (not re.fullmatch('[a-z]+', item)):
        return None
    confirmed, positive, owners = (set(), set(), set())
    terms = []
    for source in atoms[:-2]:
        holding = _POOL_HOLD.fullmatch(source)
        if not holding or bool(holding['measure']) != measured or P.原形(holding['item']) != item:
            return None
        owner, raw = (holding['owner'].lower(), holding['count'])
        value = int(raw) if raw.isdecimal() else 0 if raw == 'no' else P.基數.get(raw)
        if owner in owners or value is None or value < 0:
            return None
        owners.add(owner)
        key = ('static_have', owner, item, str(value))
        confirmed.add(key)
        if value:
            positive.add(key)
            terms.append(f'have({owner}, {item}, ?, start)')
    if not terms or not rows[0]['路'] or (not rows[0]['判'].startswith('用 ')):
        return None
    for route in rows[0]['路'].values():
        keys = [static_key(line) for line in route]
        if len(keys) != len(set(keys)) or not positive <= set(keys) <= confirmed:
            return None
    total = terms[0] if len(terms) == 1 else f"add({', '.join(terms)})"
    return (f'quantity({recipients}, person)', f'div({total}, quantity(?, person))')
_STOCK_CONTAINER = re.compile("(?P<owner>[a-z][a-z'-]*)['’]s (?P<category>[a-z]+) (?P<container>[a-z]+) (?:contains|holds) (?P<items>.+)\\.", re.I)
_STOCK_COUNT = re.compile('(?P<count>[0-9]+|[a-z]+) (?P<item>[a-z]+)', re.I)
_STOCK_AFTER = re.compile("after (?P<actor>[a-z][a-z'-]*) (?:eats|ate|removes|removed) (?P<count>[0-9]+|[a-z]+) of the (?P<removed>[a-z]+), how many (?P<asked>[a-z]+) (?:remain|are left) in (?P<owner>[a-z][a-z'-]*)['’]s (?P<category>[a-z]+) (?P<container>[a-z]+)\\?", re.I)
_STOCK_GENERIC_ASK = re.compile('quantity\\(\\?\\s*,\\s*([a-z]+)\\s*,\\s*"[^"]*"\\)', re.I)

def 同類存量扣除試接(sents, row, existing_ask, P, root):
    stock = _STOCK_CONTAINER.fullmatch(sents[0])
    question = _STOCK_AFTER.fullmatch(sents[1])
    legacy = _STOCK_GENERIC_ASK.fullmatch(existing_ask) if existing_ask else None
    if not stock or not question or (existing_ask and (not legacy)):
        return None
    own, category, container = (stock[k].lower() for k in ('owner', 'category', 'container'))
    if own != question['actor'].lower() or own != question['owner'].lower() or container != question['container'].lower() or (category != question['category'].lower()) or any((P.原形(question[k].lower()) != category for k in ('removed', 'asked'))) or (legacy and legacy[1].lower() != category):
        return None
    import 群體句法 as G
    from 分層 import 圈
    _, base, wn = G.tables(str(root.resolve()))
    if not G.container(container, base, wn):
        return None
    members = {}
    parts = re.split(',\\s+(?:and\\s+)?|\\s+and\\s+', stock['items'], flags=re.I)
    if len(parts) < 2 or not re.search('\\band\\b', stock['items'], re.I):
        return None
    for part in parts:
        match = _STOCK_COUNT.fullmatch(part)
        if not match:
            return None
        item = G.noun(match['item'].lower(), P, base, wn)
        count = G.integer(match['count'], P)
        if not item or item in members or count is None or (count <= 0):
            return None
        path = 圈.學過的線(item, category)
        if not path or any((edge != '是一種' for _, edge, _ in path)):
            return None
        members[item] = count
    removed = G.integer(question['count'], P)
    if removed is None or not 0 < removed <= sum(members.values()):
        return None
    expected = [f'have({own}, {item}, {count}, start)' for item, count in members.items()]
    if not rows_match(row, expected, sents[0]):
        return None
    terms = ', '.join((f'have({own}, {item}, ?, start)' for item in members))
    return (f'quantity({removed}, {category})', f'sub(add({terms}), quantity(?, {category}))')
