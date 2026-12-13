# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
NAME = "[A-Za-z][A-Za-z'-]*"
NOUN = '[A-Za-z]+'
NUM = '(?:\\d+(?:,\\d{3})*|[A-Za-z]+)'

def listpat(item):
    return f'{item}(?:\\s*,\\s*{item})*\\s*,?\\s+and\\s+{item}'
NL = listpat(NAME)
VL = listpat(NUM)
OL = listpat(NOUN)
ITEM = f'{NUM}\\s+{NOUN}'
IL = listpat(ITEM)
PATTERNS = [('人數配對', f'(?P<people>{NL})\\s+(?P<verb>have|own)\\s+(?P<values>{VL})\\s+(?P<object>{NOUN}),?\\s+respectively\\.'), ('人量物配對', f'(?P<people>{NL})\\s+(?P<verb>have|own)\\s+(?P<items>{IL}),?\\s+respectively\\.'), ('物數配對', f'(?P<person>{NAME})\\s+(?P<verb>has|owns)\\s+(?P<objects>{OL})(?:\\s+in quantities of\\s+|,\\s*)(?P<values>{VL}),?\\s+respectively\\.'), ('每人前置', f'(?P<people>{NL})\\s+each\\s+(?P<verb>have|own)\\s+(?P<qty>{NUM})\\s+(?P<object>{NOUN})\\.'), ('每人後置', f'(?P<people>{NL})\\s+(?P<verb>have|own)\\s+(?P<qty>{NUM})\\s+(?P<object>{NOUN})\\s+each\\.')]
PATTERNS = [(n, re.compile(p, re.I)) for n, p in PATTERNS]
REF = re.compile(f'The (?P<ref>former|latter)\\s+(?P<verb>has|owns)\\s+(?P<qty>{NUM})\\s+(?P<object>{NOUN})\\.', re.I)
ASK = re.compile(f'How many (?P<object>{NOUN}) does the (?P<ref>former|latter)\\s+have\\?', re.I)

def name(s, names):
    return s.lower() if s[0].isupper() and s.lower() in names else None

def count(s, P):
    if re.fullmatch('\\d+(?:,\\d{3})*', s):
        return int(s.replace(',', ''))
    return P.基數.get(s.lower())

def noun(s, P, plural=None):
    if not s.islower() or not re.fullmatch(NOUN, s):
        return None
    if s in {'each', 'every', 'other', 'others', 'many', 'much', 'few', 'more', 'less', 'fewer', 'same', 'all', 'both', 'none', 'ones', 'times', 'percent', 'respectively'}:
        return None
    R = P._還原()
    c = [x for x in R._候選(s) if x[0] == 'n']
    if s in R.表()['_功能']:
        return None
    if plural is not None:
        c = [x for x in c if x[2] == '單複同形' or (x[2] == '複' if plural else x[2] == '單')]
    ls = {x[1] for x in c}
    return next(iter(ls)) if len(ls) == 1 else None

def slot(m, k):
    return {'text': m[k], 'span': list(m.span(k))}

def members(m, k, pat):
    s = m[k]
    base = m.start(k)
    hits = list(re.finditer(pat, s, re.I))
    out = []
    end = 0
    for i, h in enumerate(hits):
        gap = s[end:h.start()]
        if i == 0:
            if gap.strip():
                return None
        elif i == len(hits) - 1:
            if not re.fullmatch('\\s*,?\\s+and\\s+', gap, re.I):
                return None
        elif not re.fullmatch('\\s*,\\s*', gap):
            return None
        out.append({'text': h.group(0), 'span': [base + h.start(), base + h.end()]})
        end = h.end()
    return out if len(out) >= 2 and (not s[end:].strip()) else None

def words(m, k, pat):
    return members(m, k, f'(?<![A-Za-z0-9])(?!and\\b){pat}')

def amount_evidence(s, numeric, slots, P):
    wanted = [count(x['text'], P) for x in slots]
    if any((x is None or x < 0 for x in wanted)):
        return False
    try:
        nums = numeric(s)
    except Exception:
        return False
    try:
        return len(nums) == len(wanted) and all((n['kind'] == 'n' and F(n['val']) == v for n, v in zip(nums, wanted)))
    except (ValueError, KeyError, TypeError, ZeroDivisionError):
        return False

def result(rule, recs, people=None, shared=False):
    keys = [(x['owner'], x['item']) for x in recs]
    if len(keys) != len(set(keys)):
        return None
    return {'規則': rule, 'lines': [f"have({x['owner']}, {x['item']}, {x['qty']}, -)" for x in recs], '角色': recs, '前文人物': people or [], '共用量詞': shared}

def record(o, i, v, people, P, owner_sentence):
    n = count(v['text'], P)
    own = name(o['text'], people)
    if n is None or n < 0 or (not own):
        return None
    item = noun(i['text'], P, plural=n != 1)
    if not item:
        return None
    return {'owner': own, 'item': item, 'qty': n, '證據': {'主體': {**o, '句號': owner_sentence}, '物': i, '數': v}}

def direct(s, names, P, numeric, idx=1):
    names = {x.lower() for x in names}
    for rule, pat in PATTERNS:
        m = pat.fullmatch(s)
        if not m:
            continue
        people = words(m, 'people', NAME) if 'people' in m.groupdict() else [slot(m, 'person')]
        if not people or any((not name(x['text'], names) for x in people)) or len({x['text'].lower() for x in people}) != len(people):
            return None
        if rule == '人量物配對':
            pairs = members(m, 'items', f'(?<![A-Za-z0-9])(?!and\\b){ITEM}')
            if not pairs or len(pairs) != len(people):
                continue
            values = []
            objects = []
            for p in pairs:
                h = re.fullmatch(f'(?P<qty>{NUM})\\s+(?P<object>{NOUN})', p['text'])
                assert h
                for k, d in [('qty', values), ('object', objects)]:
                    d.append({'text': h[k], 'span': [p['span'][0] + h.start(k), p['span'][0] + h.end(k)]})
        elif rule == '物數配對':
            values = words(m, 'values', NUM)
            objects = words(m, 'objects', NOUN)
            if not values or not objects or len(values) != len(objects):
                return None
            people = people * len(values)
        elif rule.startswith('每人'):
            values = [slot(m, 'qty')] * len(people)
            objects = [slot(m, 'object')] * len(people)
        else:
            values = words(m, 'values', NUM)
            if not values or len(values) != len(people):
                continue
            objects = [slot(m, 'object')] * len(people)
        shared = rule.startswith('每人')
        if not amount_evidence(s, numeric, values[:1] if shared else values, P):
            return None
        recs = []
        for o, i, v in zip(people, objects, values):
            if rule == '人數配對':
                own = name(o['text'], names)
                n = count(v['text'], P)
                item = noun(i['text'], P, plural=True)
                rec = {'owner': own, 'item': item, 'qty': n, '證據': {'主體': {**o, '句號': idx}, '物': i, '數': v}} if own and item and (n is not None) else None
            elif rule == '物數配對':
                own = name(o['text'], names)
                n = count(v['text'], P)
                item = noun(i['text'], P, plural=True)
                rec = {'owner': own, 'item': item, 'qty': n, '證據': {'主體': {**o, '句號': idx}, '物': i, '數': v}} if own and item and (n is not None) else None
            else:
                rec = record(o, i, v, names, P, idx)
            if not rec:
                return None
            rec['證據']['物']['句號'] = idx
            rec['證據']['數']['句號'] = idx
            recs.append(rec)
        ordered = people if rule != '物數配對' else []
        return result(rule, recs, [{**o, '句號': idx} for o in ordered], shared)
    return None

def norm(x):
    return re.sub('\\s+', '', x.lower()).rstrip('.').replace(',—)', ',-)')

def matches(row, wanted, s):
    from 英文補讀接口 import rows_match
    return rows_match(row, wanted, s, static=True)

def analyze_ref(s, idx, anchor, names, P, numeric):
    m = REF.fullmatch(s)
    if not m:
        return None
    o = anchor['前文人物'][m['ref'].lower() == 'latter']
    v = slot(m, 'qty')
    i = slot(m, 'object')
    if not amount_evidence(s, numeric, [v], P):
        return None
    rec = record(o, i, v, names, P, o['句號'])
    if not rec:
        return None
    rec['證據']['物']['句號'] = idx
    rec['證據']['數']['句號'] = idx
    rec['證據']['回指'] = {**slot(m, 'ref'), '句號': idx}
    return result('前後者回指', [rec])

def context(sents, rows, names, P, numeric):
    if not rows:
        return None
    a = direct(sents[0], names, P, numeric)
    if not a or len(a['前文人物']) != 2 or (not matches(rows[0], a['lines'], sents[0])):
        return None
    keys = {(x['owner'], x['item']) for x in a['角色']}
    for idx, row in enumerate(rows[1:], 2):
        r = analyze_ref(sents[idx - 1], idx, a, names, P, numeric)
        if not r or not matches(row, r['lines'], sents[idx - 1]):
            return None
        for x in r['角色']:
            k = (x['owner'], x['item'])
            if k in keys:
                return None
            keys.add(k)
    return (a, keys)

def 分析(句, 整題, 句號, 全句, 逐句, *, names, common, numeric):
    if not 1 <= 句號 < len(全句) or common.sentences(整題) != list(全句) or 全句[句號 - 1] != 句:
        return None
    if not 全句[-1].endswith('?') or any((s.endswith('?') for s in 全句[:-1])):
        return None
    if len(逐句) != 句號 - 1 or any((r.get('句號') != i or r.get('原句') != 全句[i - 1] for i, r in enumerate(逐句, 1))):
        return None
    names = {x.lower() for x in names}
    r = direct(句, names, common, numeric, 句號)
    if r:
        return r
    if not REF.fullmatch(句):
        return None
    c = context(全句, 逐句, names, common, numeric)
    if c is None:
        return None
    a, keys = c
    r = analyze_ref(句, 句號, a, names, common, numeric)
    if not r or any(((x['owner'], x['item']) in keys for x in r['角色'])):
        return None
    return r

def 問句候選(整題, 全句, 逐句, *, names, common, numeric):
    if common.sentences(整題) != list(全句) or len(逐句) != len(全句) - 1:
        return None
    if any((row.get('句號') != i or row.get('原句') != 全句[i - 1] for i, row in enumerate(逐句, 1))):
        return None
    m = ASK.fullmatch(全句[-1])
    if not m:
        return None
    c = context(全句, 逐句, {x.lower() for x in names}, common, numeric)
    if c is None:
        return None
    a, keys = c
    own = a['前文人物'][m['ref'].lower() == 'latter']
    item = noun(m['object'], common, plural=True)
    if (own['text'].lower(), item) not in keys:
        return None
    return {'ask': f"have({own['text'].lower()}, {item}, ?, -)", '證據': {'主體': own, '回指': {**slot(m, 'ref'), '句號': len(全句)}, '物': {**slot(m, 'object'), '句號': len(全句)}}}

def 補候選(整題, 全句, 逐句, *, names, common, numeric):
    if len(逐句) != len(全句) - 1:
        return (list(逐句), [])
    out = []
    added = []
    for i, row in enumerate(逐句, 1):
        row = dict(row)
        if row.get('句號') != i or row.get('原句') != 全句[i - 1]:
            return (list(逐句), [])
        if row.get('判') == '沒讀出' and (not row.get('路')):
            r = 分析(全句[i - 1], 整題, i, 全句, out, names=names, common=common, numeric=numeric)
            if r:
                row.update(路={'P03': r['lines']}, 判='用 P03', P03=r)
                added.append({'句號': i, **r})
        out.append(row)
    return (out, added)
