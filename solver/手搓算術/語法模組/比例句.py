# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction
import 數詞 as _數詞表
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
_分子 = {**_數詞表.冠, **_數詞表.一到(9)}
_FRAC = '(?:\\d+/\\d+|\\d+(?:\\.\\d+)?\\s*%|\\d+(?:\\.\\d+)? percent|half|one half|one-half|(?:a|an|one|two|three|four|five|six|seven|eight|nine)[ -](?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?))'
_BE = '(?:are|were|is|was)'
_DET = '(?:the|his|her|their|its|my|our|your)'
_NP = '([a-z][a-z-]*(?: [a-z][a-z-]*){0,2})'
_FEAT = '([a-z][a-z-]*(?: [a-z][a-z-]*)?)'
_壞特徵 = re.compile('\\b(of|in|on|at|to|from|for|with|by|than|and|or|not|more|less|fewer|left|each|every|there|them|they|it|this|that|then|now|still|also|all|both|same|free|worth|\\d+|dollars?|cents?|percent)\\b')

def 開():
    if os.environ.get('比例句') == '1':
        return True
    try:
        import sys as _s
        _s.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('比例句_開', 0)))
    except Exception:
        return False

def 比例值(t):
    t = t.lower().strip().replace('-', ' ')
    if (m := re.fullmatch('(\\d+)/(\\d+)', t)):
        return Fraction(int(m[1]), int(m[2]))
    if (m := re.fullmatch('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent)', t)):
        return Fraction(m[1]) / 100
    if t in ('half', 'one half'):
        return Fraction(1, 2)
    if (m := re.fullmatch('(\\w+) (\\w+)', t)):
        if m[1] in _分子 and m[2] in _分母:
            return Fraction(_分子[m[1]], _分母[m[2]])
    return None

def _分(f):
    return str(f.numerator) if f.denominator == 1 else f'{f.numerator}/{f.denominator}'

def _單(w):
    import 逐句多路 as M
    return M._sing(w)

def _別形(x):
    import 共用前處理 as P
    ws = x.split()
    h = ws[-1]
    out = [h]
    try:
        out.append(P.原形_語形(h))
    except Exception:
        pass
    if h.endswith('oe'):
        out.append(h[:-1])
    return list(dict.fromkeys((' '.join(ws[:-1] + [w]) for w in out if w)))

def _群(np_):
    ws = np_.lower().split()
    return ' '.join(ws[:-1] + [_單(ws[-1])])

def _特(f):
    ws = f.lower().split()
    return ' '.join(ws[:-1] + [_單(ws[-1])])

def _數個數(s):
    return len(re.findall('\\d+(?:\\.\\d+)?', s))

def 讀(s):
    t = s.strip().rstrip('.').strip()
    tl = t[0].lower() + t[1:] if t else t
    m = re.fullmatch(f'({_FRAC}) of (?:{_DET} {_NP}|(them)) {_BE} {_FEAT}', tl, flags=re.I)
    if m:
        f = 比例值(m[1])
        if f is None or not 0 < f < 1 or _壞特徵.search(m[4]):
            return None
        if _數個數(t) > (1 if re.search('\\d', m[1]) else 0) + (1 if '/' in m[1] else 0):
            return None
        if m[2] is None:
            return [f'subset(them, {_特(m[4])}, {_分(f)})']
        if _壞特徵.search(m[2]):
            return None
        return [f'subset({_群(m[2])}, {_特(m[4])}, {_分(f)})']
    m = re.fullmatch(f'of (?:the|{_DET}) (?:(\\d+) )?{_NP}, ({_FRAC}) {_BE} {_FEAT}(?:,? and (?:(the rest)|({_FRAC})) (?:{_BE} )?{_FEAT})?', tl, flags=re.I)
    if m:
        g = m[2]
        if _壞特徵.search(g) or _壞特徵.search(m[4]):
            return None
        f = 比例值(m[3])
        if f is None or not 0 < f < 1:
            return None
        out = []
        if m[1]:
            out.append(f'count({_群(g)}, {m[1]})')
        out.append(f'subset({_群(g)}, {_特(m[4])}, {_分(f)})')
        if m[7]:
            if _壞特徵.search(m[7]):
                return None
            if m[5]:
                out.append(f'rest({_特(m[7])}, {_群(g)})')
            else:
                f2 = 比例值(m[6])
                if f2 is None or not 0 < f2 < 1 or f + f2 > 1:
                    return None
                out.append(f'subset({_群(g)}, {_特(m[7])}, {_分(f2)})')
        return out
    m = re.fullmatch(f'the (?:rest|remainder|remaining ones|remaining {_NP}|rest of the {_NP}) {_BE} {_FEAT}', tl, flags=re.I)
    if m:
        g = m[1] or m[2]
        if _壞特徵.search(m[3]) or (g and _壞特徵.search(g)) or _數個數(t):
            return None
        return [f"rest({_特(m[3])}, {(_群(g) if g else 'them')})"]
    return None

def 解程式腦行(rb, 比例行):
    last = next((re.match('subset\\((.+?), ', x)[1] for x in reversed(比例行) if x.startswith('subset(')), None)
    out = []
    for x in rb:
        if x.startswith('subset(them,'):
            if last is None:
                return None
            x = x.replace('subset(them,', f'subset({last},', 1)
        比例行.append(x)
        if x.startswith('subset('):
            out.append(x)
            last = re.fullmatch('subset\\((.+?), .*', x)[1]
    return out

def 問子群(q, 比例行):
    feats = set()
    for x in 比例行:
        if (m := re.match('subset\\(.+?, (.+?), [\\d/]+\\)$', x)):
            feats.add(m[1])
        elif (m := re.match('rest\\((.+?), ', x)):
            feats.add(m[1])
    ws = {_單(w) for w in re.findall('[a-z]+', q.lower())} | set(re.findall('[a-z]+', q.lower()))
    return any((all((p in ws for p in f.split())) for f in feats))
_ARGS = re.compile('^\\s*(?:\\d+\\.\\s*)?(\\w+)\\((.*)\\)\\.?\\s*(?:\\"|$)')

def _事實(lines):
    out = []
    for ln in lines:
        m = re.match('\\s*(?:\\d+\\.\\s*)?(.*?)\\.?\\s*"', ln) or re.match('\\s*(.*)$', ln)
        body = m[1].strip().rstrip('.')
        mm = re.fullmatch('(\\w+)\\((.*)\\)', body)
        if not mm:
            continue
        args, d, cur = ([], 0, '')
        for ch in mm[2]:
            if ch == ',' and d == 0:
                args.append(cur.strip())
                cur = ''
                continue
            d += ch == '('
            d -= ch == ')'
            cur += ch
        args.append(cur.strip())
        out.append((mm[1], args, body))
    return out

def _群量(主, X, 事, 群數):
    for x2 in _別形(X):
        r = _群量1(主, x2, 事, {x2: 群數[X]} if X in 群數 else {})
        if r is not None:
            return r
    return None

def _群量1(主, X, 事, 群數):

    def owners(x):
        o = {}
        for p, a, body in 事:
            for mm in re.finditer('have\\(([a-z][a-z ]*?), ' + re.escape(x) + ', [^,]+?, ([a-z-]+)\\)', body):
                o.setdefault(mm[1], mm[2])
        for p, a, body in 事:
            if p == 'times' and len(a) == 4 and (a[2] == x):
                for w in (a[0], a[1]):
                    if re.fullmatch('[a-z][a-z ]*', w):
                        o.setdefault(w, 'start')
        return o
    o = owners(X)
    if 主 and 主 in o:
        return f'have({主}, {X}, ?, {o[主]})'
    if not 主 and len(o) == 1:
        k = next(iter(o))
        return f'have({k}, {X}, ?, {o[k]})'
    for p, a, body in 事:
        if p == 'rate' and len(a) >= 4 and (a[1] == X) and re.fullmatch('\\d+(?:/\\d+)?', a[2]):
            C = a[3]
            oc = owners(C)
            k = 主 if 主 in oc else next(iter(oc)) if not 主 and len(oc) == 1 else None
            if k:
                return f'mul(have({k}, {C}, ?, {oc[k]}), rate(-, {X}, ?, {C}))'
    if not o and X in 群數:
        return str(群數[X])
    if not 主 and (not o):
        rs = [a for p, a, _ in 事 if p == 'rate' and len(a) >= 4 and (a[0] == '-') and (a[1] == X) and re.fullmatch('\\d+(?:/\\d+)?', a[2])]
        if len(rs) == 1 and (not owners(rs[0][3])):
            return f'rate(-, {X}, ?, {rs[0][3]})'
    return None

def _比例鏈(chain, X, subs, rests):
    if not chain:
        return []
    feat, inner = (chain[0], chain[1:])
    grp = ' '.join(inner + [X]) if inner else X
    hit = [f for g, a, f in subs if g == grp and a == feat]
    rest = [g for b, g in rests if b == feat and g == grp]
    sub_in = _比例鏈(inner, X, subs, rests)
    if sub_in is None:
        return None
    if len(hit) == 1 and (not rest):
        return sub_in + [_分(hit[0])]
    if rest and (not hit):
        sib = [f for g, a, f in subs if g == grp]
        if not sib or sum(sib) >= 1:
            return None
        return sub_in + ['sub(1, ' + (_分(sib[0]) if len(sib) == 1 else 'add(' + ', '.join((_分(x) for x in sib)) + ')') + ')']
    return None

def 所求(q, 比例行, 前面行, 題=''):
    subs, rests, 群數, last = ([], [], {}, None)
    for ln in 比例行:
        if (m := re.fullmatch('subset\\((.+?), (.+?), (\\d+(?:/\\d+)?)\\)', ln)):
            g = m[1]
            if g == 'them':
                g = last
                if g is None:
                    return None
            subs.append((g, m[2], Fraction(m[3])))
            last = g
        elif (m := re.fullmatch('rest\\((.+?), (.+?)\\)', ln)):
            g = last if m[2] == 'them' else m[2]
            if g is None:
                return None
            rests.append((m[1], g))
        elif (m := re.fullmatch('count\\((.+?), (\\d+)\\)', ln)):
            群數[m[1]] = int(m[2])
    if not subs:
        return None
    t = q.strip().rstrip('?').strip()
    主 = None
    if (m := re.fullmatch('how many ([a-z][a-z -]*?) (?:does|do|did) ([A-Z][a-z]+) (?:have|own|get|keep)(?: left| now| in total| altogether)?', t, flags=re.I)):
        np_, 主 = (m[1], m[2].lower())
        chain_ws = np_.lower().split()
        extra = []
    elif (m := re.fullmatch('how many ([a-z][a-z -]*?) (?:are|were) (?:there )?([a-z][a-z-]*)', t, flags=re.I)):
        np_ = m[1]
        chain_ws = np_.lower().split()
        extra = [] if m[2].lower() == 'there' else [m[2].lower()]
    elif (m := re.fullmatch('how many ([a-z][a-z -]*?) (?:are|were) there(?: in all| in total)?', t, flags=re.I)):
        chain_ws = m[1].lower().split()
        extra = []
    else:
        return None
    if not chain_ws:
        return None
    head = _單(chain_ws[-1])
    adjs = chain_ws[:-1]
    groups = {g for g, _, _ in subs} | {g for _, g in rests}
    bases = {g.split()[-1] for g in groups}
    if head in bases:
        X = head
        chain = extra + adjs
    else:
        cand = [g for g, a, _ in subs if a == head] + [g for a, g in rests if a == head]
        if len(set(cand)) != 1 or adjs or extra:
            return None
        grp = cand[0].split()
        X, chain = (grp[-1], [head] + grp[:-1])
    if not chain:
        return None
    pieces = _比例鏈(chain, X, subs, rests)
    if not pieces:
        return None
    事 = _事實(前面行)
    if 主 is None:
        nm = {x.lower() for x in re.findall('\\b[A-Z][a-z]+\\b', 題)} if 題 else set()
        owners = {a[0] for p, a, _ in 事 if p == 'have' and a and (a[0] in nm)}
        主 = next(iter(owners)) if len(owners) == 1 else None
    G = _群量(主, X, 事, 群數)
    if G is None:
        return None
    e = G
    for p in pieces:
        e = f'mul({e}, {p})'
    return e
