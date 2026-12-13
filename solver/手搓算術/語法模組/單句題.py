# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_NUMW = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand dozen half twice'.split()
_HASNUM = re.compile('\\d|\\b(?:' + '|'.join(_NUMW) + ')\\b', re.I)
_Q = '(?:how (?:many|much|long|far|old|often|fast|tall|big)|what|which|who|where|when)\\b'
_SUB = '(?:if|when|suppose|given that|assuming that|assuming|after|before|once|since|while)'
_IRR = {'giving': 'gave', 'buying': 'bought', 'selling': 'sold', 'eating': 'ate', 'spending': 'spent', 'losing': 'lost', 'taking': 'took', 'getting': 'got', 'finding': 'found', 'paying': 'paid', 'making': 'made', 'reading': 'read', 'drinking': 'drank', 'winning': 'won', 'throwing': 'threw', 'putting': 'put', 'cutting': 'cut', 'sharing': 'shared', 'breaking': 'broke', 'running': 'ran', 'bringing': 'brought', 'sending': 'sent', 'lending': 'lent', 'keeping': 'kept', 'leaving': 'left', 'having': 'had', 'using': 'used', 'baking': 'baked', 'receiving': 'received', 'adding': 'added', 'picking': 'picked', 'collecting': 'collected', 'removing': 'removed', 'donating': 'donated', 'dividing': 'divided', 'giving away': 'gave away', 'writing': 'wrote', 'building': 'built', 'catching': 'caught', 'drawing': 'drew'}
_PAST = 'gave bought sold ate spent lost took got found paid made read drank won threw put cut shared broke ran brought sent lent kept left had used baked received added picked collected removed donated divided wrote built caught drew'.split()

def _過去(w):
    lw = w.lower()
    if lw in _IRR:
        return _IRR[lw]
    if lw.endswith('ing') and len(lw) > 5:
        stem = lw[:-3]
        if len(stem) > 2 and stem[-1] == stem[-2] and (stem[-1] not in 'lsz'):
            stem = stem[:-1]
        return stem + ('d' if stem.endswith('e') else 'ed')
    return w

def _名(clause):
    for m in re.finditer('\\b([A-Z][a-z]+)\\b', clause):
        w = m.group(1)
        if w.lower() in {'if', 'when', 'after', 'before', 'once', 'since', 'while', 'suppose', 'given', 'assuming', 'how', 'what', 'then', 'the', 'a', 'an', 'he', 'she'}:
            continue
        return w
    if re.search('\\byou\\b', clause, re.I):
        return 'you'
    return None

def _所有格(n):
    return 'your' if n == 'you' else f"{n}'s"

def _子句成句(clause, 主):
    c = clause.strip().strip(',;')
    m = re.match('^(?:then\\s+)?([A-Za-z]+ing)\\b(.*)$', c)
    if m and 主:
        c = f'{主} {_過去(m.group(1))}{m.group(2)}'
    if 主 and 主 != 'you':
        c = re.sub('\\b(?:his|her)\\b', _所有格(主), c)
        c = re.sub('\\b(?:he|she)\\b(?=\\s)', 主, c)
    c = c[:1].upper() + c[1:]
    return c.rstrip(' .?!') + '.'
_N = '(?:\\d+(?:\\.\\d+)?|' + '|'.join(_NUMW[:-2]) + ')'

def _名詞線索(句們, 問句):
    m = re.match('^how (?:many|much)\\s+(?!(?:does|do|did|will|has|have|is|are|was|were)\\b)([a-z]+(?: [a-z]+)?)\\s+(?:does|do|did|will|has|have|is|are|was|were)\\b', 問句.strip(), re.I)
    if m:
        return m.group(1).lower()
    for c in 句們:
        m = re.search(f"\\b{_N}\\s+of\\s+\\w+(?:'s)?\\s+{_N}\\s+([a-z]+)", c, re.I) or re.search(f'\\b{_N}\\s+(?!more\\b|of\\b|to\\b|away\\b)([a-z]+)', c, re.I)
        if m:
            return m.group(1).lower()
    return None

def _展開(c, 主, 名詞):
    out = [c]
    m = re.match(f"^((?:[A-Z]\\w*|you|I|we|they)) (\\w+) ({_N}) of (?:[A-Z]\\w*'s|his|her|their|your|my|our) ({_N}) ([a-z]+)((?: away| to .+| from .+| out)?)\\.$", c, re.I)
    if m:
        s, v, n, tot, noun, rest = m.groups()
        out = [f'{s} had {tot} {noun}.', f'{s} {v} {n} {noun}{rest}.']
    res = []
    for x in out:
        parts = re.split(f'\\s+and\\s+(?=[a-z]+\\s+{_N}\\b)', x.rstrip('.'))
        if len(parts) > 1 and 主:
            res += [parts[0] + '.'] + [f'{主} {p}.' for p in parts[1:]]
        else:
            res.append(x)
    fin = []
    for x in res:
        if 名詞:
            x = re.sub(f'\\b({_N})( more)?(\\s+(?:to|away|from|out|in|on)\\b|\\s*\\.$)', lambda mm: f"{mm.group(1)}{mm.group(2) or ''} {名詞}{mm.group(3)}", x)
        fin.append(x)
    return fin

def _問句成句(q, 主, 子句主):
    q = q.strip().rstrip(' .?!')
    n = 子句主 or 主
    if n and n != 'you':
        q = re.sub('\\b(?:he|she)\\b', n, q, flags=re.I)
        q = re.sub('\\b(?:his|her)\\b', _所有格(n), q, flags=re.I)
    return q[:1].upper() + q[1:] + '?'

def _組(型, fact, q, 主):
    c = _子句成句(fact, 主)
    qs = _問句成句(q, 主, _名(fact))
    名詞 = _名詞線索([c], qs)
    sents = _展開(c, 主, 名詞)
    if 名詞 and re.match('^how (?:many|much)\\s+(?:does|do|did|will|has|have|is|are)\\b', qs, re.I):
        qs = re.sub('^(how (?:many|much))\\b', f'\\1 {名詞}', qs, flags=re.I)
    return {'型': 型, '事實': sents, '問句': qs, '主': 主}

def 拆(句):
    s = re.sub('\\s+', ' ', 句.strip())
    if not s.endswith('?'):
        return None
    body = s[:-1]
    m = re.match(f'^({_Q}[^,]*?)\\s+({_SUB})\\s+(.+)$', body, re.I)
    if m and (not re.search(',', m.group(1))) and _HASNUM.search(m.group(3)):
        q, sub, fact = (m.group(1), m.group(2).lower(), m.group(3))
        主 = _名(fact) or _名(q)
        return _組('問在前', fact, q, 主)
    m = re.match(f'^({_SUB})\\s+(.+?),\\s*(?:and\\s+|then\\s+)?({_Q}.*)$', body, re.I)
    if m and _HASNUM.search(m.group(2)):
        sub, fact, q = (m.group(1).lower(), m.group(2), m.group(3))
        主 = _名(fact) or _名(q)
        型 = '如果型' if sub in ('if', 'when', 'suppose', 'given that', 'assuming', 'assuming that') else '之後型'
        return _組(型, fact, q, 主)
    ms = list(re.finditer(f',\\s+(?:and\\s+|so\\s+|then\\s+)?({_Q}.*)$', body, re.I))
    if ms:
        mm = ms[0]
        fact, q = (body[:mm.start()], mm.group(1))
        if _HASNUM.search(fact) and (not re.match(f'^{_Q}', fact, re.I)):
            主 = _名(fact) or _名(q)
            return _組('逗號型', fact, q, 主)
    return None

def 重組(r):
    return ' '.join(r['事實']) + ' ' + r['問句']
