# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
import 數詞 as _數詞表

def 開(型=None):
    if '--不要標準句規則' in sys.argv:
        return False
    if 型 and f'--不要標準句_{型}' in sys.argv:
        return False
    e = os.environ.get('標準句規則')
    if e in ('0', '1'):
        return e == '1'
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('標準句規則_開', 0)))
    except Exception:
        return False
_詞 = {**_數詞表.一到(19), 'twenty': 20}
_NW = '|'.join(_詞)
_N = '(?:\\d+(?:\\.\\d+)?|' + _NW + ')'
_停 = '(?:for|at|that|which|and|with|in|on|from|to|each|per|every|than|but|so|because|if|while)'
_詞X = '(?!' + _停 + '\\b)[a-z][a-z-]*'
_度量 = {'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'meter', 'metre', 'foot', 'feet', 'inch', 'yard', 'mile', 'cup', 'ounce', 'pound', 'gallon', 'liter', 'litre', 'kg', 'kilogram', 'gram', 'ml', 'mile', 'acre', 'tablespoon', 'teaspoon', 'quart', 'pint', 'square', 'cubic', 'kilometer', 'centimeter', 'mm', 'cm', 'lb', 'oz', 'yd', 'ft'}
_幣 = {'dime': '0.10', 'nickel': '0.05', 'quarter': '0.25', 'penny': '0.01', 'pennie': '0.01', 'cent': '0.01'}

def 幣值(n, unit):
    from fractions import Fraction
    u = str(unit).lower()
    u = 'penny' if u in ('pennies', 'penny') else u[:-1] if u.endswith('s') else u
    if u not in _幣:
        return None
    v = Fraction(str(n)) * Fraction(_幣[u])
    s = f'{float(v):.4f}'.rstrip('0').rstrip('.')
    return s

def _數(w):
    w = w.lower()
    if w in _詞:
        return str(_詞[w])
    return w

def _單(w):
    import 逐句多路 as M
    return M._sing(w)

def _主(w, q, 主體):
    import 場景句 as SC
    return SC._主詞(w, q, 主體)
_買 = {'buys': 'buy', 'bought': 'buy', 'buy': 'buy', 'purchases': 'buy', 'purchased': 'buy', 'orders': 'buy', 'ordered': 'buy'}
_PER = '(?:each(?: [a-z]+)?|apiece|an? [a-z]+|per [a-z]+)'
_RA = re.compile('^(?P<who>[A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She)\\s+(?:(?:also|just|then|later|again)\\s+)*(?P<v>buys|bought|purchases|purchased|orders|ordered)\\s+(?P<n>' + _N + '|an?)\\s+(?P<x>' + _詞X + '(?: of ' + _詞X + '(?: ' + _詞X + ')?|(?: ' + _詞X + '){0,2})?)\\s*,?\\s*(?:(?:at|for)\\s+(?:\\$(?P<d1>\\d+(?:\\.\\d+)?)|(?P<c1>\\d+)\\s+(?P<u1>dimes?|quarters?|nickels?|pennies|cents?))(?:\\s+(?P<p1>' + _PER + '))?|(?:that|which)\\s+(?:cost|costs|are|is|were|was)\\s+(?:\\$(?P<d2>\\d+(?:\\.\\d+)?)|(?P<c2>\\d+)\\s+(?P<u2>dimes?|quarters?|nickels?|pennies|cents?))(?:\\s+(?P<p2>' + _PER + '))?)\\s*(?:at (?:a|the|an) [a-z ]+|from [a-z ]+|in [a-z ]+|on [a-z ]+)?\\s*[.!]?$')

def _價格(t, q, 主體):
    m = _RA.match(t.strip())
    if not m:
        return None
    who0, v, n, x = (m.group(k) for k in ('who', 'v', 'n', 'x'))
    if m.group('d1') or m.group('c1'):
        d, per, cn, cu = (m.group('d1'), m.group('p1'), m.group('c1'), m.group('u1'))
    else:
        d, per, cn, cu = (m.group('d2'), m.group('p2'), m.group('c2'), m.group('u2'))
    if cn:
        if not 開('幣值'):
            return None
        d = 幣值(cn, cu)
        if d is None:
            return None
    import 場景句 as SC
    who = _主(who0.split()[0], q, 主體) if ' ' not in who0 else who0.lower()
    if not who:
        return None
    ws = x.split()
    if re.fullmatch(SC._份量, ws[0], re.I) or re.fullmatch(SC._數詞, ws[0], re.I):
        return None
    nn = '1' if n.lower() in ('a', 'an') else _數(n)
    if nn.lower() in ('a', 'an'):
        return None
    xx = SC._品(x)
    if per is None and nn != '1':
        return None
    out = [f'buy({who}, {xx}, {nn}, ?)']
    if per and per.startswith(('a ', 'an ', 'per ')):
        out.append(f"price({xx}, {d}, {_單(per.split(' ', 1)[1])})")
    elif per and per.startswith('each '):
        pu = _單(per.split(' ', 1)[1])
        out.append(f'price({xx}, {d})' if pu == xx.split()[0] else f'price({xx}, {d}, {pu})')
    else:
        out.append(f'price({xx}, {d})')
    return out
_RB = re.compile('^(?:(?:[A-Z][a-z]+|He|She|They|I|We)\\s+(?:knows?|says?|said|thinks?|learned|learns|realizes|notes?|remembers?|found|finds)\\s+(?:that\\s+)?|(?:and|but|then|also|so)\\s+)?(?:[Ee]ach|[Ee]very)\\s+(?P<x>' + _詞X + '(?: (?!(?:will|would)\\b)' + _詞X + ')?)\\s+(?:will\\s+)?(?P<v>takes?|requires?|needs?|uses?)(?: up)?\\s+(?:exactly\\s+)?(?P<items>.+?)(?:\\s+to\\s+[a-z]+(?:\\s+[a-z]+){0,3})?\\s*[.!,]?$')
_ITEM = re.compile('^(?P<n>' + _N + '|an?)\\s+(?P<u>' + _詞X + '(?: ' + _詞X + ')?)(?P<of> of [a-z]+(?: [a-z]+)?)?$')

def _takes(t, q, 主體):
    if re.search('\\b(?:if|unless)\\b', t, re.I):
        return None
    m = _RB.match(t.strip())
    if not m:
        return None
    x, v, items = (m.group('x'), m.group('v'), m.group('items'))
    if re.search('\\b(each|per|every|than|as|if|total|all|together)\\b', items):
        return None
    parts = [p.strip() for p in re.split(',?\\s+and\\s+|,\\s+', items) if p.strip()]
    if not 1 <= len(parts) <= 3:
        return None
    xs = x.split()
    xs[-1] = _單(xs[-1])
    xx = ' '.join(xs)
    out = []
    for p in parts:
        mi = _ITEM.match(p)
        if not mi:
            return None
        n = '1' if mi.group('n').lower() in ('a', 'an') else _數(mi.group('n'))
        us = mi.group('u').split()
        us[-1] = _單(us[-1])
        u = ' '.join(us)
        if v.startswith(('take', 'use')):
            度量 = any((w in _度量 for w in u.split()))
            if not (度量 or mi.group('of')):
                return None
        if re.fullmatch('(?:rest|remaining|more|less|few|many|much)', us[0]):
            return None
        out.append(f'rate(-, {u}, {n}, {xx})')
    return out
_RC = re.compile('^(?:(?:and|but|then|so)\\s+)?(?:(?P<who>[A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She|he|she)\\s+)?(?:(?:also|then|just|later)\\s+)*(?:(?:has|have|had|needs|needed) to |(?:decides?|decided) to |must |will |would |had better )?(?:throws?|threw|tosses|tossed|discards?|discarded)\\s+(?P<aw0>(?:away|out)\\s+)?(?P<n>\\d+|' + _NW + ')(?:\\s+of\\s+(?:the|her|his|their|my)\\s+(?P<x1>' + _詞X + '(?: ' + _詞X + ')?)|\\s+of\\s+them|\\s+(?!away\\b|out\\b|in\\b|into\\b|for\\b|because\\b|at\\b|to\\b)(?P<x2>[a-z][a-z-]*(?: [a-z][a-z-]*)?))?(?P<aw1>\\s+(?:away|out))?(?P<tr>\\s+(?:in|into) the (?:trash|garbage|bin|waste ?basket|dumpster))?(?:\\s+(?:for|because|since)\\s+[a-z ]+)?\\s*[.!]?$')
_行 = re.compile('^\\s*(?:\\d+\\.\\s*)?(have|change|buy|transfer|give)\\(([^,()]+), ([^,()]+), ')

def _前文物(who, 前文行):
    for ln in reversed(前文行 or []):
        m = _行.match(ln)
        if m and m.group(2).strip() == who and (m.group(3).strip() not in ('usd', 'dollar', '-', '?')):
            return m.group(3).strip()
    return None

def _throw(t, q, 主體, 前文行):
    t = t.strip()
    m = _RC.match(t)
    if not m and re.search('\\b(?:throws?|threw|tossed|discard\\w*)\\b', t):
        segs = re.split(',?\\s+and\\s+|,\\s+', t)
        if len(segs) >= 2 and (not re.search('\\d|\\b(?:' + _NW + '|half|twice|dozen)\\b', ' '.join(segs[:-1]), re.I)):
            tail = segs[-1]
            if not re.match('[A-Z][a-z]+ |He |She |he |she ', tail) and 主體 and re.search('\\b(?:he|she)\\b', ' '.join(segs[:-1]), re.I):
                tail = 'He ' + tail
            m = _RC.match(tail)
            t = tail
    if not m:
        return None
    if not (m.group('aw0') or m.group('aw1') or m.group('tr')):
        return None
    who0 = m.group('who')
    if not who0:
        return None
    who = _主(who0, q, 主體) if ' ' not in who0 else who0.lower()
    if not who:
        return None
    n = _數(m.group('n'))
    x = m.group('x1') or m.group('x2')
    if x:
        xs = x.split()
        xs[-1] = _單(xs[-1])
        u = ' '.join(xs)
    else:
        u = _前文物(who, 前文行)
        if not u:
            return None
    return [f'change({who}, {u}, -{n}, -)']

def 讀(t, q, 主體=None, 前文行=None):
    t = str(t).strip()
    if not t or t.endswith('?'):
        return None
    for 型, f in (('價格', lambda: _價格(t, q, 主體)), ('takes', lambda: _takes(t, q, 主體)), ('throw', lambda: _throw(t, q, 主體, 前文行))):
        if not 開(型):
            continue
        try:
            r = f()
        except Exception:
            r = None
        if r:
            return r
    return None
