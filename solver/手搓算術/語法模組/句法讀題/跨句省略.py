# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 題文正規
NAME = "[A-Z][A-Za-z'-]*"
WORD = '[A-Za-z]+'
NUM = '(?:\\d+(?:,\\d{3})*|[A-Za-z]+)'
ANCHOR = re.compile(f'(?P<owner>{NAME}) (?P<verb>has|owns|bought|sold|gave) (?:(?P<receiver>{NAME}) )?(?P<qty>{NUM}) (?P<item>{WORD})\\.', re.I)
PATTERNS = [('同量', f'(?P<owner>{NAME}) (?P<verb>has|owns) (?:exactly )?(?:as many|the same number(?: of (?P<item>{WORD}))?)(?: as (?P<ref>{NAME})(?: does)?)?\\.'), ('動詞省略', f'(?P<owner>{NAME}) (?P<aux>did|does) (?:too|as well)\\.'), ('物省略', f'(?P<owner>{NAME}) (?P<verb>has|owns|bought|sold|gave) (?:(?P<receiver>{NAME}) )?(?P<qty>{NUM})(?: too| as well)\\.'), ('物代詞', f'(?P<owner>{NAME}) (?P<verb>has|owns|bought|sold|gave) (?:(?P<receiver>{NAME}) )?(?P<qty>{NUM}) (?:of them|of those)\\.')]
PATTERNS = [(n, re.compile(p, re.I)) for n, p in PATTERNS]

def _slot(m, k, i):
    return {'句號': i, 'span': list(m.span(k)), 'text': m[k]}

def _name(s, names):
    return s.lower() if s[:1].isupper() and s.lower() in names else None

def _count(raw, P):
    if re.fullmatch('\\d+(?:,\\d{3})*', raw):
        return int(raw.replace(',', ''))
    return P.基數.get(raw.lower())

def _noun(s, P, n):
    if not s.islower():
        return None
    R = P._還原()
    if s in R.表()['_功能'] or s in {'more', 'fewer', 'less', 'same', 'other', 'ones', 'many', 'much', 'percent', 'times', 'another', 'rest'}:
        return None
    c = [x for x in R._候選(s) if x[0] == 'n' and (x[2] == '單複同形' or x[2] == ('單' if n == 1 else '複'))]
    ls = {x[1] for x in c}
    return next(iter(ls)) if len(ls) == 1 else None

def _verb(raw, P):
    w = raw.lower()
    if w in ('has', 'owns'):
        return ('have', 'present') if w == 'has' else ('own', 'present')
    allowed = {'buy', 'sell', 'give'}
    vs = {x[1] for x in P._還原()._候選(w) if x[0] == 'v' and x[1] in allowed and (x[2] in ('過去', '過去或過去分詞', '過去或原形'))}
    return (next(iter(vs)), 'past') if len(vs) == 1 else None

def _numeric(s, P, numeric, expected):
    try:
        ns = numeric(s)
        return len(ns) == len(expected) and all((n['kind'] == 'n' and F(n['val']) == v for n, v in zip(ns, expected)))
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return False

def _line(d):
    a, u, n, v, b = (d['owner'], d['item'], d['qty'], d['verb'], d.get('receiver'))
    if v in ('have', 'own'):
        return f'have({a}, {u}, {n}, -)'
    if v == 'give':
        return f'transfer({a}, {b}, {u}, {n}, -)'
    if v in ('buy', 'sell'):
        return f"change({a}, {u}, {(n if v == 'buy' else -n)}, -)"
    raise ValueError(v)

def _anchor(s, i, names, P, numeric):
    m = ANCHOR.fullmatch(s)
    if not m:
        return None
    owner = _name(m['owner'], names)
    n = _count(m['qty'], P)
    vt = _verb(m['verb'], P)
    if not owner or n is None or n < 1 or (not vt):
        return None
    v, t = vt
    item = _noun(m['item'], P, n)
    b = _name(m['receiver'], names) if m['receiver'] else None
    if not item or bool(m['receiver']) != (v == 'give') or (v == 'give' and (not b or b == owner)):
        return None
    if not _numeric(s, P, numeric, [n]):
        return None
    ev = {k: _slot(m, k, i) for k in ('owner', 'verb', 'qty', 'item', 'receiver') if m[k] is not None}
    d = {'owner': owner, 'verb': v, 'tense': t, 'qty': n, 'item': item, 'receiver': b, 'evidence': ev}
    d['line'] = _line(d)
    return d

def _norm(s):
    return re.sub('\\s+', '', str(s)).lower().rstrip('.').replace(',—)', ',-)')

def _confirmed(row, anchor, s, i):
    from 英文補讀接口 import rows_match
    return row.get('句號') == i and rows_match(row, [anchor['line']], s, static=anchor['tense'] == 'present')

def _read(句, 句號, records, names, P, numeric):
    if not records:
        return None
    for rule, pat in PATTERNS:
        m = pat.fullmatch(句)
        if not m:
            continue
        own = _name(m['owner'], names)
        if not own:
            return None
        a = records[-1]
        if rule == '同量' and m['ref']:
            ref = _name(m['ref'], names)
            if not ref:
                return None
            c = [r for r in records if r['owner'] == ref and r['tense'] == 'present' and (not m['item'] or _noun(m['item'], P, 2) == r['item'])]
            if len(c) != 1:
                return None
            a = c[0]
        d = {**a, 'owner': own, 'evidence': {**a['evidence'], 'owner': _slot(m, 'owner', 句號)}, '句號': 句號}
        d['evidence']['trigger'] = {'句號': 句號, 'span': [m.end('owner'), len(句)], 'text': 句[m.end('owner'):]}
        duplicate = any((r['owner'] == own and r['item'] == a['item'] for r in records))
        if rule == '同量':
            if a['tense'] != 'present' or duplicate:
                return None
            if m['item'] and _noun(m['item'], P, 2) != a['item']:
                return None
            if not _numeric(句, P, numeric, []):
                return None
            line = f"times({own}, {a['owner']}, {a['item']}, 1)"
            d['verb'] = 'have'
            d['evidence']['factor'] = {**d['evidence']['trigger'], '解釋': 'as many／same number＝1 倍（語義常數）'}
            if m['item']:
                d['evidence']['item'] = _slot(m, 'item', 句號)
            d['evidence']['basis'] = _slot(m, 'ref', 句號) if m['ref'] else a['evidence']['owner']
            eligible = True
        elif rule == '動詞省略':
            if m['aux'].lower() != ('did' if a['tense'] == 'past' else 'does') or own == a['owner']:
                return None
            if not _numeric(句, P, numeric, []) or a.get('receiver') == own:
                return None
            line = _line(d)
            eligible = False
        else:
            n = _count(m['qty'], P)
            vt = _verb(m['verb'], P)
            if n is None or n < 1 or (not vt) or (not _numeric(句, P, numeric, [n])):
                return None
            v, t = vt
            b = _name(m['receiver'], names) if m['receiver'] else None
            if bool(m['receiver']) != (v == 'give') or (v == 'give' and (not b or b == own)):
                return None
            if v in ('have', 'own') and duplicate:
                return None
            if rule == '物代詞':
                return None
            if (v, t) != (a['verb'], a['tense']) and (not {v, a['verb']} <= {'have', 'own'}):
                return None
            d.update(verb=v, tense=t, qty=n, receiver=b)
            d['evidence'].update(verb=_slot(m, 'verb', 句號), qty=_slot(m, 'qty', 句號))
            for k in ('receiver', 'factor', 'basis'):
                d['evidence'].pop(k, None)
            if b:
                d['evidence']['receiver'] = _slot(m, 'receiver', 句號)
            line = _line(d)
            eligible = v in ('have', 'own')
        d['line'] = line
        eligible = eligible and all((r['tense'] == 'present' for r in records))
        return {'規則': rule, 'lines': [line], '角色': d, '依據句': a['句號'], '可補讀': eligible, '需要': [] if eligible else ['省略語義／事件帳與跨句數值證據覆驗']}
    return None

def _prefix(sents, rows, names, P, numeric):
    records = []
    for i, row in enumerate(rows, 1):
        s = sents[i - 1]
        a = _anchor(s, i, names, P, numeric)
        if a:
            a['句號'] = i
        else:
            r = _read(s, i, records, names, P, numeric)
            if not r or not r['可補讀']:
                return None
            a = r['角色']
        if not _confirmed(row, a, s, i):
            return None
        if a['tense'] == 'present' and any((x['owner'] == a['owner'] and x['item'] == a['item'] for x in records)):
            return None
        records.append(a)
    return records
ASK = re.compile(f'How many (?P<item>{WORD}) does (?P<owner>{NAME}) have\\?', re.I)

def _question(s, names, P):
    m = ASK.fullmatch(s)
    if not m:
        return None
    owner = _name(m['owner'], names)
    item = _noun(m['item'], P, 2)
    return (owner, item) if owner and item else None

def 分析(句, 整題, 句號, 全句, 逐句, *, names, common, numeric):
    P = common
    names = {x.lower() for x in names}
    if list(全句) != 題文正規.切句(整題, '縮寫合併') or not 2 <= 句號 < len(全句) or 全句[句號 - 1] != 句:
        return None
    if not 全句[-1].endswith('?') or any((x.endswith('?') for x in 全句[:-1])):
        return None
    if len(逐句) != 句號 - 1 or any((r.get('句號') != i or r.get('原句') != 全句[i - 1] for i, r in enumerate(逐句, 1))):
        return None
    records = _prefix(全句, 逐句, names, P, numeric)
    if not records:
        return None
    r = _read(句, 句號, records, names, P, numeric)
    if r and r['可補讀'] and (not _question(全句[-1], names, P)):
        r['可補讀'] = False
        r['需要'].append('問句不是明確的靜態持有量')
    return r

def 問句候選(整題, 全句, 逐句, *, names, common, numeric):
    P = common
    names = {x.lower() for x in names}
    if list(全句) != 題文正規.切句(整題, '縮寫合併') or len(逐句) != len(全句) - 1:
        return None
    if any((r.get('句號') != i or r.get('原句') != 全句[i - 1] for i, r in enumerate(逐句, 1))):
        return None
    target = _question(全句[-1], names, P)
    if not target:
        return None
    recs = _prefix(全句, 逐句, names, P, numeric)
    if not recs or any((r['tense'] != 'present' for r in recs)):
        return None
    if sum(((r['owner'], r['item']) == target for r in recs)) != 1:
        return None
    return f'have({target[0]}, {target[1]}, ?, -)'
