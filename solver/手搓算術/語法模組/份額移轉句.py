# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import 比例句 as RB
import 規則語言 as _R
_GIVE = '(?:gives|gave|give|hands|handed|donates|donated|sends|sent|passes|passed)'
_LOSE = '(?:loses|lost|lose|eats|ate|eat|uses|used|use|sells|sold|sell|drops|dropped|breaks|broke)'
_DET = '(?:the|his|her|their|its|my|our|your)'
_NP = '([a-z][a-z-]*(?: [a-z][a-z-]*){0,2})'
_剩 = '(?: (?:that|which))? (?:he|she|they|it) (?:has|had|have) (?:left|remaining)'
_OBJ = f'(?P<f>{RB._FRAC}) of (?:(?P<them>them|it|the rest|what (?:he|she|they) (?:has|had|have) left|the remaining ones)|{_DET} (?:remaining )?(?P<np>[a-z][a-z-]*(?: [a-z][a-z-]*){{0,2}}?)(?:{_剩})?)'
_RECIP = '(?P<r>[A-Z][a-z]+|(?:his|her|their|a|an|the|my|our) [a-z][a-z-]*(?: [a-z][a-z-]*)?)'
_RECIP2 = _RECIP.replace('?P<r>', '?P<r2>')
_SUBJ = '(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he)'
_前綴 = re.compile('^(?:' + _R.編譯('時序·全', 位置='時序.份額移轉句.前綴') + '|so|and)\\s*,?\\s+', re.I)
_壞名詞 = re.compile('\\b(of|in|on|at|to|from|for|with|by|than|and|or|more|less|each|every|money|dollars?|cents?|time|day|days|week|weeks|year|years|hours?|minutes?|way|distance|mile|miles)\\b')
_非人 = {'how', 'what', 'then', 'after', 'before', 'now', 'later', 'next', 'finally', 'so', 'and', 'each', 'every', 'the', 'half', 'one', 'a', 'an', 'he', 'she', 'they', 'it', 'there', 'this', 'that', 'if', 'when', 'on', 'in', 'at', 'away', 'back', 'out', 'up', 'them', 'him', 'her', 'his', 'their', 'all', 'some'}
_PAT = [('give2', re.compile(f'{_SUBJ} {_GIVE} {_RECIP} {_OBJ}', re.I)), ('give', re.compile(f'{_SUBJ} {_GIVE} {_OBJ}(?: (?P<to>to {_RECIP2}|away))?', re.I)), ('give_away', re.compile(f'{_SUBJ} {_GIVE} away {_OBJ}', re.I)), ('lose', re.compile(f'{_SUBJ} {_LOSE} {_OBJ}', re.I))]
_N = '(?P<n>\\d+)'
_NX = '(?P<nx>[a-z][a-z-]*(?: [a-z][a-z-]*){0,2}?)'
_PAT_N = [('give2', re.compile(f'{_SUBJ} {_GIVE} {_RECIP} {_N} {_NX}', re.I)), ('give', re.compile(f'{_SUBJ} {_GIVE} {_N} {_NX} (?P<to>to {_RECIP2})', re.I))]

def 開():
    if os.environ.get('份額移轉句') == '1':
        return True
    try:
        import sys as _s
        _s.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('份額移轉句_開', 0)))
    except Exception:
        return False

def _名(x):
    ws = x.lower().split()
    if ws and ws[0] in ('his', 'her', 'their', 'a', 'an', 'the', 'my', 'our', 'your'):
        ws = ws[1:]
    if not ws:
        return None
    return ' '.join(ws[:-1] + [RB._單(ws[-1])])

def _主(s, 前事, 主體, 人名們):
    s = s.lower()
    if s in ('he', 'she'):
        if 主體:
            return 主體
        for p, a, _ in reversed(前事):
            if p in ('have', 'change', 'transfer', 'buy', 'sell') and a and (a[0] in 人名們):
                return a[0]
        return None
    return s if s not in _非人 else None

def _最近物(P, 前事):
    for p, a, _ in reversed(前事):
        if p in ('have', 'change', 'buy', 'sell') and len(a) >= 2 and (a[0] == P):
            return a[1]
        if p == 'transfer' and len(a) >= 3 and (P in (a[0], a[1])):
            return a[2]
    return None

def _對物(X, P, 前事):
    alts = RB._別形(X)
    seen = [a[1] for p, a, _ in 前事 if p in ('have', 'change', 'buy', 'sell') and len(a) >= 2 and (a[0] == P)] + [a[2] for p, a, _ in 前事 if p == 'transfer' and len(a) >= 3] + [a[1] for p, a, _ in 前事 if p in ('have', 'change', 'buy', 'sell') and len(a) >= 2]
    for x in seen:
        if x in alts:
            return x
    return X

def _收方起點不明(B, X, 前事):
    mine = [a[1] for p, a, _ in 前事 if p in ('have', 'change', 'buy', 'sell') and len(a) >= 2 and (a[0] == B)]
    mine += [a[2] for p, a, _ in 前事 if p == 'transfer' and len(a) >= 3 and (B in (a[0], a[1]))]
    return bool(mine) and X not in mine

def _問到(B, 問句):
    return 問句 is None or re.search('\\b' + re.escape(B) + '\\b', 問句.lower()) is not None

def 讀(s, 前面行=(), 主體=None, 人名們=(), 問句=None):
    t = s.strip().rstrip('.!').strip()
    t = _前綴.sub('', t)
    if not t:
        return None
    t = t[0].upper() + t[1:]
    人名們 = {x.lower() for x in 人名們}
    前事 = RB._事實(list(前面行))
    for kind, pat in _PAT:
        m = pat.fullmatch(t)
        if not m:
            continue
        if kind == 'give2' and m['r'].lower().split()[0] in _非人 - {'his', 'her', 'their', 'a', 'an', 'the'}:
            continue
        f = RB.比例值(m['f'])
        if f is None or not 0 < f < 1:
            return None
        數 = len(re.findall('\\d+(?:\\.\\d+)?', t))
        if 數 > (1 if re.search('\\d', m['f']) else 0) + (1 if '/' in m['f'] else 0):
            return None
        P = _主(m['s'], 前事, 主體, 人名們)
        if not P:
            return None
        if m['them']:
            X = _最近物(P, 前事)
        else:
            np_ = m['np'].lower()
            if _壞名詞.search(np_):
                return None
            X = _對物(RB._群(np_), P, 前事)
        if not X:
            return None
        r = _分(f)
        amt = f'mul(have({P}, {X}, ?, now), {r})'
        B = None
        if kind == 'give2':
            B = _名(m['r'])
            if B is None:
                return None
        elif kind == 'give':
            to = m['to']
            if to and to.lower() != 'away':
                B = _名(m['r2'])
        if B is not None:
            if B == P or _壞名詞.search(B) or B.split()[0] in _非人 or (_收方起點不明(B, X, 前事) and _問到(B, 問句)):
                return None
            return [f'transfer({P}, {B}, {X}, {amt}, -)']
        return [f'change({P}, {X}, neg({amt}), -)']
    if not 整數版:
        return None
    for kind, pat in _PAT_N:
        m = pat.fullmatch(t)
        if not m:
            continue
        if kind == 'give2' and m['r'].lower().split()[0] in _非人 - {'his', 'her', 'their', 'a', 'an', 'the'}:
            continue
        if len(re.findall('\\d+(?:\\.\\d+)?', t)) != 1:
            return None
        nx = m['nx'].lower()
        if _壞名詞.search(nx) or nx.split()[0] in _非人:
            return None
        P = _主(m['s'], 前事, 主體, 人名們)
        B = _名(m['r'] if kind == 'give2' else m['r2'])
        if not P or not B or B == P or _壞名詞.search(B) or (B.split()[0] in _非人):
            return None
        X = _對物(RB._群(nx), P, 前事)
        if _收方起點不明(B, X, 前事) and _問到(B, 問句):
            return None
        return [f"transfer({P}, {B}, {X}, {m['n']}, -)"]
    return None
整數版 = True

def _分(f):
    return RB._分(f)
