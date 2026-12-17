# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F

def 開():
    return os.environ.get('思考迴圈_時點', '1') not in ('0', 'false', 'False')

def _T():
    import 思考迴圈 as T
    return T
_親 = '(?:mother|father|mom|dad|brother|sister|son|daughter|grandmother|grandfather|grandma|grandpa|uncle|aunt|cousin|wife|husband|friend|niece|nephew|boss|teacher|dog|cat|baby|child|older brother|younger brother|older sister|younger sister|elder brother|elder sister|elder son|younger son|eldest son|oldest son|youngest son|older son|elder daughter|younger daughter|twin)'
_時詞 = {'a decade': 10, 'a year': 1, 'one year': 1, 'a century': 100}

def 年齡題(q):
    if not 開():
        return False
    qs = [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s]
    問 = qs[-1].lower() if qs else ''
    return bool(re.search('\\bhow old\\b|\\bages?\\b(?! of (?:the|a|an)\\b)', 問) or (os.environ.get('思考迴圈_年齡出生線', '1') != '0' and re.search('\\bhow (?:many years|much) (?:older|younger)\\b|\\bas old as\\b|\\byears apart\\b|\\bhow many years old\\b', 問) and re.search('\\byears? old\\b|\\bages?\\b|\\bwas born\\b|\\bbirthday\\b|\\bnewborn\\b', q, re.I))) and 'average' not in 問

def _N(T):
    return T._N

def _時移(s, T, 已用=None):
    N = T._N
    ts, spans = ([], [])
    for m in re.finditer('\\b(?:in|after|within) (?P<n>' + N + "|a decade|a year|one year)(?: more)? years?(?:'s? time)?\\b|\\b(?P<n2>" + N + '|a decade) years? (?:from now|later|in the future|hence)\\b', s, re.I):
        n = m['n'] or m['n2']
        if n.lower() == 'a decade' and 'years' not in m.group(0):
            pass
        ts.append(_數(n, T))
        spans.append((m.start('n') if m['n'] else m.start('n2'), m.end()))
    for m in re.finditer('\\b(?P<n>' + N + '|a decade|a few) years? ago\\b|\\b(?P<d>a decade) ago\\b', s, re.I):
        n = m['n'] or m['d']
        if n.lower() == 'a few':
            return (None, [])
        ts.append(-_數(n, T))
        spans.append((m.start(), m.end()))
    if re.search('\\blast year\\b', s, re.I):
        ts.append(F(-1))
        spans.append((0, 0))
    if re.search('\\bnext year\\b', s, re.I):
        ts.append(F(1))
        spans.append((0, 0))
    if len(set(ts)) > 1:
        return (None, spans)
    return (ts[0] if ts else F(0), spans)

def _數(w, T):
    w = w.lower().strip()
    if w in ('a decade',):
        return F(10)
    if w in _時詞:
        return F(_時詞[w])
    return T._值(w)

def _實體(s, T, 前):
    out = []
    used = set()
    if os.environ.get('思考迴圈_年齡出生線', '1') != '0':
        for m in re.finditer("(?<![A-Za-z]['’]s )(?<!\\bhis )(?<!\\bher )(?<!\\btheir )(?<!\\bmy )\\b(?:[Aa]|[Tt]he)\\s+(?P<r>mother|father|mom|dad|grandmother|grandfather|teacher|coach|uncle|aunt)\\b", s):
            out.append((m.start(), m.end(), f"the {m['r'].lower()}"))
            used.update(range(m.start(), m.end()))
    for m in re.finditer("\\b(?P<n>[A-Z][a-z]+)(?:'s|’s) (?P<r>" + _親 + ')\\b(?:,? (?P<n2>[A-Z][a-z]+))?', s):
        nm = m['n2'] if m['n2'] and m['n2'] not in T._非名 else f"{m['n']}'s {m['r']}"
        out.append((m.start(), m.end(), nm))
        used.update(range(m.start(), m.end()))
    for m in re.finditer('\\b(?P<p>[Hh]is|[Hh]er|[Tt]heir|[Mm]y)\\s+(?:(?:older|younger|little|big|baby|elder) )?(?P<r>' + _親 + ')\\b(?:,? (?P<n2>[A-Z][a-z]+))?', s):
        if m.start() in used:
            continue
        if m['n2'] and m['n2'] not in T._非名:
            nm = m['n2']
        else:
            句前名 = [w for w in re.findall('\\b([A-Z][a-z]+)\\b', s[:m.start()]) if w not in T._非名 and w not in ('A', 'An', 'The')]
            角 = [x[2] for x in out if x[2].startswith('the ') and x[1] <= m.start()]
            主人 = 句前名[0] if 句前名 else 角[-1] if 角 else re.sub("'s .*$", '', 前) if 前 else None
            if not 主人 and m['p'].lower() != 'my':
                continue
            nm = f"{('I' if m['p'].lower() == 'my' else 主人)}'s {m['r'].lower()}"
        out.append((m.start(), m.end(), nm))
        used.update(range(m.start(), m.end()))
    for m in re.finditer('\\b([A-Z][a-z]+)\\b', s):
        if m.start() in used or m.group(1) in T._非名 or m.group(1) in ('Last', 'Next'):
            continue
        out.append((m.start(), m.end(), m.group(1)))
    for m in re.finditer("\\bI\\b|\\bI'm\\b", s):
        out.append((m.start(), m.end(), 'I'))
    out.sort()
    return out

def 讀年齡(q, b):
    T = _T()
    N = T._N
    切 = [s.strip() for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]
    if not 切 or not 切[-1].endswith('?'):
        return False
    if os.environ.get('思考迴圈_年齡出生線', '1') != '0':
        生 = bool(re.search('\\bwas born\\b|\\bnewborn [A-Z]', q, re.I))
        切 = [p for s in 切 for p in re.split('(?<=[.?!])\\s+', _出生改寫(s, T, 生)) if p]
    句們 = []
    for s in 切:
        m = re.match('(?P<c>.+?),\\s*(?P<q>(?:how|what|which|who)\\b.*\\?)\\s*$', s, re.I) if s.endswith('?') else None
        if m and re.fullmatch('\\s*(?:in|after) (?:' + N + "|a decade) years?(?:'s? time)?|\\s*(?:" + N + '|a decade) years? (?:from now|ago|later)', m['c'], re.I):
            m = None
        mb = re.fullmatch('\\s*(?:on the day|when|by the time|the day)\\s+(?:little\\s+)?([A-Z][a-z]+)\\s+turns\\s+(' + N + ')(?:\\s+years?\\s+old)?', m['c'], re.I) if m else None
        if mb and re.search('\\bwhen (?:little |baby )?' + mb.group(1) + ' was born\\b', q, re.I):
            句們.append(m['q'][0].upper() + m['q'][1:-1].rstrip() + f' in {mb.group(2)} years?')
            continue
        if m is not None:
            句們 += [re.sub('^(?:If|When|Since|Given that|Assuming)\\s+', '', m['c']) + '.', m['q'][0].upper() + m['q'][1:]]
        else:
            句們.append(s)
    前 = None
    b.全文 = q
    for i, s in enumerate(句們):
        問 = s.endswith('?')
        t, spans = _時移(s, T)
        if t is None:
            b.未讀.append((i, '兩個時點'))
            return True
        已用 = set()
        for a, z in spans:
            已用.update(range(a, z))
        實 = _實體(s, T, 前)
        if not 實 and re.search('\\b(?:he|she|his|her|him)\\b', s, re.I) and 前:
            實 = [(0, 0, 前)]
        if 問:
            _讀問(b, s, i, 實, 前, t, 已用)
            for m in T._數樣.finditer(s):
                if not any((p in 已用 for p in range(m.start(), m.end()))):
                    b.未讀.append((i, m.group(0)))
            break
        b.句文[i] = s
        主 = 實[0][2] if 實 else 前
        if re.search('\\bthey\\b', s, re.I) and (not 實):
            主 = None
        if 實 and re.match('\\s*(?:he|she|i)\\b', s, re.I) and 前:
            主 = 前
            if 實[0][0] < 3:
                實 = 實[1:]
            實 = [(0, 0, 前)] + 實

        def 他(pos):
            後 = [x for x in 實 if x[0] > pos]
            return 後[0][2] if 後 else None

        def 記數(st, en, 字, 格=None, 關=None):
            已用.update(range(st, en))
            d = {'句': i, '字': 字}
            if 格 is not None:
                d['格'] = 格
            if 關 is not None:
                d['關'] = 關
            b.數.append(d)
        for m in re.finditer('(?P<n>' + N + ") years? (?P<d>older|younger|elder) than (?P<y>[A-Za-z][\\w'’ ]*?)(?=[,.;]| and | but |$)", s, re.I):
            if m.start() in 已用:
                continue
            y = 他(m.start('y') - 1)
            x = _前人(實, m.start(), s) or 主
            if not y and 前 and (前 != x) and re.match('(?:he|she|him|her)(?: is| was)?\\s*$', m['y'], re.I):
                y = 前
            if not x or not y or x == y:
                continue
            c = T._值(m['n']) * (1 if m['d'].lower() in ('older', 'elder') else -1)
            b.關係.append({'種': '差', 'a': x, 'b': y, '單': 'age', '維': None, 'k': F(1), 'c': c, '句': i})
            記數(m.start('n'), m.end('n'), m['n'], 關=len(b.關係) - 1)
        for m in re.finditer('(?P<k>twice|thrice|half|(?P<fr>\\d+/\\d+)|(?P<kn>' + N + ") times)(?: as old as| older than| the age of| his age| her age)? (?P<y>[A-Za-z][\\w'’ ]*?)(?:'s age|’s age)?(?=[,.;]| and | but | who\\b|$)", s, re.I):
            if m.start() in 已用:
                continue
            if not re.search("as old as|older than|the age of|'s age|’s age|his age|her age", m.group(0), re.I):
                continue
            y = 他(m.start('y') - 1)
            if re.search('\\b(?:his|her) age\\b', m.group(0), re.I):
                y = 主 if 主 and 主 != _前人(實, m.start(), s) else 前
            x = _前人(實, m.start(), s) or 主
            if not x or not y or x == y:
                continue
            kw = m['k'].lower()
            k = F(m['fr']) if m['fr'] else T._值(m['kn']) if m['kn'] else {'twice': F(2), 'thrice': F(3), 'half': F(1, 2)}[kw]
            ye = [e for e in 實 if e[0] > m.start('y') - 1]
            ye = ye[0][1] if ye else m.end('y')
            tb = F(0) if re.match("(?:'s age)?\\s*(?:(?:is|are)\\s+(?:now|currently|today|right now|at present)\\b|now\\b|currently\\b|today\\b|right now\\b|at present\\b|this year\\b)", s[ye:], re.I) else t
            b.關係.append({'種': '倍', 'a': x, 'b': y, '單': 'age', '維': None, 'k': k, 'c': k * tb - t, '句': i, '時': t, '時b': tb})
            記數(m.start('k'), m.end('k'), m['k'], 關=len(b.關係) - 1)
            for a, z in spans:
                if z > a:
                    b.數.append({'句': i, '字': s[a:z], '關': len(b.關係) - 1})
        for m in re.finditer("\\b(?:the )?(?:sum|total) of (?P<w>[A-Za-z'’ ,]+?) ages?(?:,?\\s+(?:right now|now|currently|today|combined|together|altogether))*(?: will be| would be| is| was| are| were| equals?| equaled| amounts? to| adds? up to)? (?P<n>" + N + ')\\b', s, re.I):
            if m.start('n') in 已用:
                continue
            w = m['w']
            if re.fullmatch('\\s*their\\s*', w, re.I):
                們 = list(dict.fromkeys((x for x in b.人 if x)))
            else:
                們 = list(dict.fromkeys((nm for st, en, nm in 實 if m.start('w') <= st < m.end('w'))))
            if len(們) < 2:
                continue
            v = T._值(m['n']) - t * len(們)
            k = ('*', 'age', i)
            b.格[k] = {'值': v, '來源': '題', '句': i, '合計': True, '成員': 們, '片': s.lower(), '位': m.start('n'), '後': '', '時說': f"At that time each of {', '.join(們)} is {_年(abs(t))} {('older' if t > 0 else 'younger')}, so now the sum is {T._數字串(T._值(m['n']))} {('−' if t > 0 else '+')} {len(們)} × {T._數字串(abs(t))} = {T._數字串(v)}." if t else None}
            記數(m.start('n'), m.end('n'), m['n'], 格=k)
            for a, z in spans:
                if z > a:
                    b.數.append({'句': i, '字': s[a:z], '格': k})
        for m in re.finditer("(?P<w>(?:[A-Z][\\w'’]*|his|her|their)(?:[\\w'’ ,]*?))\\s+(?:have|had|has)\\s+(?:a\\s+)?(?:combined|total)\\s+age\\s+of\\s+(?P<n>" + N + ")\\b|(?P<w2>(?:[A-Z][\\w'’]*|his|her|their)(?:[\\w'’ ,]*?))\\s+(?:have\\s+ages\\s+that|ages?)\\s+(?:add up to|total|sum to)\\s+(?P<n2>" + N + ')\\b', s):
            ns, ne = (m.start('n'), m.end('n')) if m['n'] else (m.start('n2'), m.end('n2'))
            if ns in 已用:
                continue
            ws, we = (m.start('w'), m.end('w')) if m['w'] else (m.start('w2'), m.end('w2'))
            們 = list(dict.fromkeys((nm for st, en, nm in 實 if ws <= st < we)))
            if re.fullmatch('\\s*their\\s*', s[ws:we], re.I) or not 們:
                們 = list(dict.fromkeys((x for x in b.人 if x)))
            if len(們) != 2:
                continue
            v = T._值(s[ns:ne]) - t * len(們)
            k = ('*', 'age', i)
            b.格[k] = {'值': v, '來源': '題', '句': i, '合計': True, '成員': 們, '片': s.lower(), '位': ns, '後': '', '時說': None}
            記數(ns, ne, s[ns:ne], 格=k)
        不讀 = set()
        for m in re.finditer('(?P<w>(?:[A-Z][a-z]+|(?:his|her|their) [a-z]+)(?:,\\s*(?:[A-Z][a-z]+|(?:his|her|their) [a-z]+))*,?\\s+and\\s+(?:[A-Z][a-z]+|(?:his|her|their) [a-z]+))(?P<t1>,?\\s+(?:together|combined|altogether|in total))?\\s+(?:are|were|will be)\\s+(?P<n>' + N + ')(?:\\s*years?\\s*old)?(?P<t2>\\s+(?:together|combined|altogether|in total))?', s):
            if m.start('n') in 已用:
                continue
            們 = list(dict.fromkeys((nm for st, en, nm in 實 if m.start('w') <= st < m.end('w'))))
            合 = m['t1'] or m['t2'] or re.search('\\b(?:together|combined|altogether|in total)\\b', s[:m.start('w')], re.I)
            不讀.add(m.start('n'))
            if not 合 or len(們) != 2:
                continue
            v = T._值(m['n']) - t * len(們)
            k = ('*', 'age', i)
            b.格[k] = {'值': v, '來源': '題', '句': i, '合計': True, '成員': 們, '片': s.lower(), '位': m.start('n'), '後': '', '時說': None}
            記數(m.start('n'), m.end('n'), m['n'], 格=k)
        for m in re.finditer("(?:\\b(?:is|was|will be|would be|turns|turned|will turn|be|are|were|'s|’s|am|’m|'m)\\s+(?:now\\s+|currently\\s+|already\\s+|only\\s+|just\\s+)?(?:a\\s+)?)(?P<n>" + N + ')(?P<u>(?:\\s*-?\\s*years?\\s*-?\\s*old| years? of age| years?)?)(?![\\w%/])', s, re.I):
            if m.start('n') in 已用 or m.start('n') in 不讀:
                continue
            if re.match('(?i)(?:are|were)\\b', m.group(0)):
                continue
            if not m['u'] and (not re.match('\\s*(?:now|today|right now|currently|this year|years?)?\\s*(?:[,.;!?]|$| and | but | in | when )', s[m.end():], re.I)):
                continue
            if re.match('\\s*(?:years? )?(?:older|younger|times|more|less)', s[m.end():], re.I):
                continue
            if re.search('\\b(?:sum|total)\\b', s[:m.start()], re.I):
                continue
            x = _前人(實, m.start(), s) or 主
            if not x or re.search('\\b(?:they|we)\\s+(?:are|were|will be)\\s*$', s[:m.start('n')], re.I):
                continue
            k = _記值(b, x, T._值(m['n']) - t, i, s, m, t, T)
            記數(m.start('n'), m.end('n'), m['n'], 格=k)
            for a, z in spans:
                if z > a:
                    b.數.append({'句': i, '字': s[a:z], '格': k})
        for st, en, nm in 實:
            b.人.add(nm)
        if 實:
            前 = 實[0][2] if 主 is None else 主
        for m in T._數樣.finditer(s):
            if not any((p in 已用 for p in range(m.start(), m.end()))):
                b.未讀.append((i, m.group(0)))
    return True
_人片 = "(?:(?:little |baby )?[A-Z][a-z]+(?:'s|’s) " + _親 + '|(?:his|her|their|my) (?:(?:older|younger|little|big|baby|elder) )?' + _親 + '(?: [A-Z][a-z]+)?|(?:little |baby )?[A-Z][a-z]+)'

def _出生改寫(s, T, 生=False):
    N = T._N
    try:
        import 思考迴圈_方程 as _方
        s = _方._數正規(s)
    except Exception:
        pass
    _個 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}
    _十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
    _單 = {'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
    s = re.sub('(?i)\\b(' + '|'.join(_十) + ')(?:-(' + '|'.join(_個) + '))?\\b(?!-)', lambda m: str(_十[m.group(1).lower()] + (_個[m.group(2).lower()] if m.group(2) else 0)), s)
    s = re.sub('(?i)\\b(' + '|'.join(_單) + ')\\b(?=\\s*(?:[.,;?!]|years?\\b|and\\b|$))', lambda m: str(_單[m.group(1).lower()]), s)
    _序 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14, 'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17, 'eighteenth': 18, 'nineteenth': 19, 'twentieth': 20, 'thirtieth': 30, 'fortieth': 40, 'fiftieth': 50, 'sixtieth': 60, 'seventieth': 70, 'eightieth': 80, 'ninetieth': 90}

    def 序值(w):
        w = w.lower()
        if re.fullmatch('\\d+(?:st|nd|rd|th)', w):
            return int(re.match('\\d+', w).group(0))
        p = w.split('-')
        if len(p) == 2 and p[0] in _十 and (p[1] in _序) and (_序[p[1]] < 10):
            return _十[p[0]] + _序[p[1]]
        return _序.get(w)
    _序樣 = '(\\d+(?:st|nd|rd|th)|(?:(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-)?[a-z]+(?:st|nd|rd|th))'
    s = re.sub('(?i)\\b(?:just |recently )?(?:blew|blows|has blown) out (\\d+) (?:birthday )?candles(?: on [^,.;]*)?', lambda m: f'is {m.group(1)} years old', s)
    s = re.sub('(?i)\\b(?:celebrated|celebrates|marked) (?:his|her|their) ' + _序樣 + ' birthday(?P<w>(?: [a-z]+){0,5}?(?: today| this (?:morning|week|year)| yesterday)?)(?=[,.;?]|$)', lambda m: f'is {序值(m.group(1))} years old' if 序值(m.group(1)) and re.search('(?i)celebrated|marked', m.group(0)) else f'turns {序值(m.group(1))}' if 序值(m.group(1)) else m.group(0), s)
    s = re.sub('(?i)\\bnow that ([A-Z][a-z]+) has (?:reached|turned) (\\d+)(?: years? of age| years? old)?(?: [a-z ]+?)?(?=[,.])', 'now \\1 is \\2 years old', s)
    s = re.sub('\\b(?:(?:his|her|their) )?(?:Grandpa|Grandma|Granny|Uncle|Aunt|Auntie|Mr\\.?|Mrs\\.?|Ms\\.?|Dr\\.?|Coach|Grandmother|Grandfather|Principal|Ranger|Chef|Captain)\\s+(?=[A-Z][a-z]+)', '', s)
    s = re.sub('^(?:(?:Living|Having [a-z]+|Sitting|Standing|Hiking|Walking|Working)\\b[^,]*,\\s+)(?:[a-z]+\\s+(?=[A-Z]))?(?=[A-Z])', '', s)
    s = s[:1].upper() + s[1:]
    s = re.sub('^(?:Little|Baby|Young|Old|Big|Veterinarian|Meteorologist|Teacher|Doctor|Professor|Officer|Nurse|Farmer|Baker|Carpenter|Apprentice|Trainee|Coach|Ranger|Principal|Pilot|Librarian|Dentist|Scientist|Artist|Musician)\\s+(?=[A-Z][a-z]+\\b)', '', s)
    if not s.endswith('?') and re.search(',\\s+and now (?:that )?[A-Z]', s):
        a, b2 = re.split(',\\s+and now (?:that )?(?=[A-Z])', s, maxsplit=1)
        return _出生改寫(a + '.', T, 生) + ' ' + _出生改寫(b2[0].upper() + b2[1:], T, 生)
    m0 = re.match('(?:(?:Together|Altogether|Combined),\\s*|(?:Right now|Currently|Today|At present),?\\s+)(?=[A-Za-z])', s)
    if m0:
        s = s[m0.end()][0].upper() + s[m0.end() + 1:]
    if not s.endswith('?'):
        s = re.sub('\\b(?:have|has) ages that (?:add up to|total|sum to)\\b|\\bages (?:add up to|sum to)\\b', 'have a combined age of', s)
    s = re.sub('^(?:The|the) (?:combined|total) ages? of (.+?) (?:is|was|are|were) (' + N + ')\\b', '\\1 have a combined age of \\2', s)
    mw = re.fullmatch('(?P<x>[A-Z][a-z]+), whose (?P<r>' + _親 + ') is (?P<rel>[^,]+?) (?:as old as|than) (?:he|she|him|her)(?: is)?, is (?P<n>' + N + ')(?P<u>\\s*years?\\s*old)?\\.', s)
    if mw:
        連 = 'as old as' if re.search('\\btimes\\b|\\btwice\\b|\\bhalf\\b|\\bthrice\\b', mw['rel']) else 'than'
        return f"{mw['x']} is {mw['n']} years old. {mw['x']}'s {mw['r']} is {mw['rel']} {連} {mw['x']}."
    mw = re.fullmatch('(?P<a>.+?), who (?:is|happens to be)(?: currently| now| exactly)* (?P<rel>[^,]+?) (?:as old as|than) (?P<b>[^,]+?), (?P<rest>(?:is|just|now|recently|also|shares?|has|have) .+)\\.', s)
    if mw and re.search('\\d', mw['rest']):
        mw2 = re.fullmatch('(?:just |now |also )?shares? a (?:combined|total) age of (\\d+)(?: years?)? with .+', mw['rest'])
        if mw2:
            ab = mw['a'][0].upper() + mw['a'][1:]
            return f"{ab} and {mw['b']} have a combined age of {mw2.group(1)}. {ab} is {mw['rel']} as old as {mw['b']}."
        mw = re.fullmatch('(?P<a>.+?), who (?:is|happens to be)(?: currently| now| exactly)* (?P<rel>[^,]+?) (?:as old as|than) (?P<b>[^,]+?), (?:just |now |recently |also )?(?P<rest>is .+)\\.', s)
    if mw and re.search('\\d', mw['rest']):
        連 = 'as old as' if re.search('\\btimes\\b|\\btwice\\b|\\bhalf\\b|\\bthrice\\b', mw['rel']) else 'than'
        return f"{mw['a'][0].upper() + mw['a'][1:]} {mw['rest']}. {mw['a'][0].upper() + mw['a'][1:]} is {mw['rel']} {連} {mw['b']}."
    mw = re.fullmatch("(?P<pre>.*?)(?P<a>(?:his|her|their|[A-Z][a-z]+'s) " + _親 + '), who is (?:a third|one third|half|a quarter|one quarter|twice|three times) (?:of )?(?:his|her|their) age, (?P<rest>is \\d+(?:\\s*years?\\s*old)?)\\.', s)
    if mw:
        return f"{mw['pre']}{mw['a']} {mw['rest']}."
    if 生:
        mq = re.fullmatch("(?:How old will (?P<y>.+?) be|What will (?P<y2>.+?)'s age be|What age will (?P<y3>.+?) be|How old is (?P<y4>.+?) going to be) (?:on the day|when|by the time|the day|once) (?P<x>.+?) (?:turns|reaches|becomes|will be|is) (?:the age of |age )?(?P<n>" + N + ')(?: years? old)?\\?', s)
        mq = mq or re.fullmatch('(?:(?:On|In) [A-Za-z ]+? )?(?:when|on the day|by the time|once) (?P<x>[A-Z][a-z]+) (?:finally |eventually )?(?:turns|reaches|becomes|is) (?:the age of |age )?(?P<n>' + N + ")(?: years? old)?, (?:how (?:old|many years old) will (?P<y>.+?) be|what will (?P<y2>.+?)'s age be|what age will (?P<y3>.+?) be)\\?", s, re.I)
        if mq:
            y = next((mq.groupdict().get(k) for k in ('y', 'y2', 'y3', 'y4') if mq.groupdict().get(k)))
            return f"{mq['x'][0].upper() + mq['x'][1:]} is {mq['n']} years old. How old will {y} be?"

    def 名(y, x):
        mn = re.fullmatch('(?i:his|her|their|my) ' + _親 + ' ([A-Z][a-z]+)', y)
        if mn:
            return mn.group(1)
        my = re.match('(?i)(his|her|their)\\s+(' + _親 + ')$', y)
        if my and re.fullmatch('(?:little |baby )?[A-Z][a-z]+', x):
            return f"{re.sub('^(?:little|baby) ', '', x, flags=re.I)}'s {my.group(2).lower()}"
        return re.sub('^(?:little|baby) ', '', y, flags=re.I)
    x0 = lambda x: re.sub('^(?:little|baby) ', '', x, flags=re.I)
    m = re.fullmatch('(?:When|On the day|The day|At the time) (?P<x>' + _人片 + ') was born,\\s*(?P<y>' + _人片 + ') was (?:already |only |just )?(?P<n>' + N + ')(?:\\s*years?\\s*old| years? of age)?\\.', s) or re.fullmatch('(?P<y>' + _人片 + ') was (?:already |only |just )?(?P<n>' + N + ')(?:\\s*years?\\s*old| years? of age)? (?:when|on the day|at the time) (?P<x>' + _人片 + ') was born\\.', s) or re.fullmatch('(?P<y>' + _人片 + ') (?:had|gave birth to) (?P<x>' + _人片 + ') (?:at (?:the )?age (?:of )?|when (?:she|he) was )(?P<n>' + N + ')\\.', s) or re.fullmatch('(?P<x>' + _人片 + ') was born(?: on [a-z ]+?)? (?:when|on the day|the year) (?P<y>' + _人片 + ') (?:was|had (?:just )?turned|turned) (?:already |only |just |exactly )?(?P<n>' + N + ')(?:\\s*years?\\s*old| years? of age)?\\.', s) or re.fullmatch('(?P<y>' + _人片 + ') was (?:already |only |just )?(?P<n>' + N + ')(?:\\s*years?\\s*old| years? of age)? (?:when|on the day) newborn (?P<x>[A-Z][a-z]+) was [a-z ]+\\.', s)
    if m:
        return f"{名(m['y'], m['x'])} is {m['n']} years older than {x0(m['x'])}."
    m = re.fullmatch('How old (?:was|were) (?P<y>' + _人片 + ') (?:when|on the day|at the time) (?P<x>' + _人片 + ') was born\\?', s)
    if m:
        return f"How many years older is {m['y']} than {x0(m['x'])}?"
    return s

def _年(n):
    T = _T()
    return f"{T._數字串(n)} year{('s' if n != 1 else '')}"

def _前人(實, pos, s=None):
    前 = [x for x in 實 if x[1] <= pos + 1]
    if s is not None:
        mw = re.search('\\b([A-Z][a-z]+),? who(?: (?:is|was|will be|would be)\\s+(?:now\\s+|currently\\s+)?)?\\s*$', s[:pos])
        if mw and any((x[2] == mw.group(1) for x in 實)):
            return mw.group(1)
        前2 = [x for x in 前 if not re.search('\\b(?:than|as)\\s+(?:(?:his|her|their|my)\\s+' + _親 + ',?\\s+)?$', s[:x[0]], re.I)]
        前 = 前2 or 前
    return 前[-1][2] if 前 else None

def _記值(b, x, v, i, s, m, t, T):
    k = (x, 'age', i)
    if k in b.格:
        k = (x, 'age', f'{i}.{len(b.格)}')
    說 = None
    if t:
        n0 = T._值(m['n'])
        說 = f"{x} is {T._數字串(n0)} {('in ' + _年(t) if t > 0 else _年(-t) + ' ago')}, so {x} is now {T._數字串(n0)} {('−' if t > 0 else '+')} {T._數字串(abs(t))} = {T._數字串(v)} years old."
    b.格[k] = {'值': F(v), '來源': '題', '句': i, '合計': False, '片': s.lower(), '位': m.start('n'), '後': '', '時說': 說}
    return k

def _讀問(b, s, i, 實, 前, t, 已用):
    low = s.lower()
    b.問文 = s
    b.問合 = False
    if os.environ.get('思考迴圈_年齡出生線', '1') != '0':
        T = _T()
        mt0 = re.search('\\b(?:(?:in|after) how many years|how many years (?:from (?:now|today)|later|ago|earlier)|how many years (?:will|must) (?:it|pass) (?:take )?(?:until|before))\\b', low)
        msum = re.search("\\b(?:the (?:sum|total) of (?:their|both of their|the two)(?: (?:two|2))? ages|the (?:sum|total) of the ages of [A-Za-z' ]{1,40}?(?=\\s+(?:will|would|be|equal|add|reach|is|was|had|did)\\b)|the (?:sum|total) of (?:[A-Z][a-z]+(?:'s)? and [A-Z][a-z]+'s|[A-Z][a-z]+'s age and [A-Z][a-z]+'s) ages?|(?:their|the (?:two|2)(?: [a-z]+'?)?)(?: (?:two|2))? (?:combined |total )?ages?|their combined age)\\s+(?:(?:will|would|had|did|have|has)\\s+)?(?:be\\s+|been\\s+)?(?:equal to|add up to|added up to|total|equal|reach|stood at|stand at|sum to|was|be)?\\s*(?:exactly\\s+|just\\s+|precisely\\s+)?(?P<n>" + T._N + ')\\b', s, re.I)
        if mt0 and msum and (len(b.人) == 2):
            已用.update(range(msum.start(), msum.end()))
            們 = sorted(b.人)
            b.目標 = (們[0], 'age')
            b.衍生 = {'種': '年齡', '們': 們, '移': F(0), '解和': (T._值(msum['n']), -1 if re.search('\\bago|earlier\\b', mt0.group(0)) else 1)}
            return
    m = re.search('\\b(?:sum|total) of (?P<w>.+?) ages?\\b', s, re.I)
    if m or re.search('\\b(?:combined|total) ages?\\b|\\bages? combined\\b', low):
        們 = list(dict.fromkeys((nm for st, en, nm in 實 if m and m.start('w') <= st < m.end('w')))) if m else []
        if not 們 or re.search('\\btheir\\b', m['w'] if m else low, re.I):
            們 = sorted(b.人)
        if m and re.search("\\bparents'?\\b", m['w'], re.I):
            生 = re.search('\\bwhen (?:little |baby )?([A-Z][a-z]+) was born\\b', getattr(b, '全文', '') or '', re.I)
            們 = sorted((p for p in b.人 if not (生 and p == 生.group(1))))
        if len(們) < 2:
            return
        b.目標 = ('*', 'age')
        b.衍生 = {'種': '年齡', '們': 們, '移': t}
        return
    if os.environ.get('思考迴圈_年齡出生線', '1') != '0':
        md = re.search('\\bhow (?:many years|much) (?P<d>older|younger)\\b', low)
        if md and len(實) == 2:
            th = re.search('\\bthan\\b', low)
            a, b2 = (實[0][2], 實[1][2])
            if th and 實[0][0] > th.end():
                a, b2 = (b2, a)
            b.目標 = (a, 'age')
            b.衍生 = {'種': '年齡', '們': [a, b2], '移': F(0), '差': 1 if md['d'] == 'older' else -1}
            return
        T = _T()
        if re.search('\\bdifference (?:between|in)\\b[^?]*\\bages?\\b|\\bhow many years apart\\b', low):
            們 = [x[2] for x in 實] if len(set((x[2] for x in 實))) == 2 else sorted(b.人) if len(b.人) == 2 and re.search('\\btheir\\b|\\bapart\\b', low) else None
            if 們:
                b.目標 = (們[0], 'age')
                b.衍生 = {'種': '年齡', '們': 們, '移': F(0), '差': 0}
                return
        mw = re.search('\\bhow old will (?P<x>.+?) be when (?P<y>.+?) (?:is|will be|turns|becomes) (?P<k>twice|thrice|half|(?P<kn>' + T._N + ') times) (?:as old as|the age of)\\b', s, re.I)
        if mw and len(set((e[2] for e in 實))) == 2:
            kw = mw['k'].lower()
            k = T._值(mw['kn']) if mw['kn'] else {'twice': F(2), 'thrice': F(3), 'half': F(1, 2)}[kw]
            x = next((e[2] for e in 實 if mw.start('x') <= e[0] < mw.end('x')), None)
            y = next((e[2] for e in 實 if mw.start('y') <= e[0] < mw.end('y')), None)
            if x and y and (x != y) and (k != 1):
                已用.update(range(mw.start('k'), mw.end('k')))
                b.目標 = (x, 'age')
                b.衍生 = {'種': '年齡', '們': [y, x], '移': F(0), '解時': (k, 1), '取': 1}
                return
        mt = re.search('\\b(?:(?:in|after) how many years|how many years (?:from (?:now|today)|later|ago)|how many years (?:will|must) (?:it|pass) (?:take |be )?(?:until|before)|how long (?:until|before|ago))\\b', low)
        mk = re.search('(?P<k>twice|thrice|half|(?P<kn>' + T._N + ') times) (?:as old as|the age of)\\b', s, re.I)
        mk2 = re.search('(?P<k>twice|thrice|triple|double|half|(?P<kn>' + T._N + ") times)\\s+(?P<y>[A-Z][a-z]+)'s age(?:\\s+by\\s+(?P<c>" + T._N + ') years?)?', s, re.I)
        mex = re.search('\\bexceed\\b', low)
        if mt and mk2 and (not mk) and (len(b.人) == 2) and (not mk2['c'] or mex):
            kw = mk2['k'].lower()
            k = T._值(mk2['kn']) if mk2['kn'] else {'twice': F(2), 'thrice': F(3), 'triple': F(3), 'double': F(2), 'half': F(1, 2)}[kw]
            y = next((e[2] for e in 實 if mk2.start('y') <= e[0] < mk2.end('y')), None)
            x = next((p for p in b.人 if p != y), None)
            if x and y and (k != 1):
                已用.update(range(mk2.start(), mk2.end()))
                c = T._值(mk2['c']) if mk2['c'] else F(0)
                b.目標 = (x, 'age')
                b.衍生 = {'種': '年齡', '們': [x, y], '移': F(0), '解時': (k, -1 if 'ago' in mt.group(0) else 1), '加': c}
                return
        if mt and mk and (len(實) == 1) and (len(b.人) == 2) and (實[0][0] > mk.start()) and re.search('\\b(?:he|she)\\b', low[:mk.start()]):
            實 = [(0, 0, next((p for p in b.人 if p != 實[0][2])))] + list(實)
        if mt and mk and (len(實) == 2):
            kw = mk['k'].lower()
            k = T._值(mk['kn']) if mk['kn'] else {'twice': F(2), 'thrice': F(3), 'half': F(1, 2)}[kw]
            x = _前人(實, mk.start(), s)
            y = next((e[2] for e in 實 if e[0] > mk.start()), None)
            if x and y and (x != y) and (k != 1):
                已用.update(range(mk.start(), mk.end()))
                b.目標 = (x, 'age')
                b.衍生 = {'種': '年齡', '們': [x, y], '移': F(0), '解時': (k, -1 if 'ago' in mt.group(0) else 1)}
                return
    x = _前人(實, len(s)) if 實 else None
    if 實:
        x = 實[-1][2] if len(實) == 1 else None
        if x is None:
            return
    elif re.search('\\b(?:he|she|him|her|his)\\b', low) and 前:
        x = 前
    elif re.search('\\b(?:i|me|my)\\b', low):
        x = 'I'
    if not x:
        return
    b.目標 = (x, 'age')
    b.衍生 = {'種': '年齡', '們': [x], '移': t}

def 求(想, b):
    T = _T()
    g = b.衍生
    值們 = []
    if '解和' in g:
        合 = next((c['值'] for k, c in b.格.items() if k[0] == '*' and k[1] == 'age' and c.get('合計') and (set(c.get('成員') or []) == set(g['們']))), None)
        if 合 is not None:
            想.用.update((k for k, c in b.格.items() if k[0] == '*' and k[1] == 'age' and c.get('合計')))
            值們 = [合 - 0 * len(g['們'])] + [F(0)] * (len(g['們']) - 1)
    for p in g['們'] if not 值們 else []:
        v = 想.求((p, 'age'))
        if v is None:
            return None
        值們.append(v)
    if '差' in g:
        a, b2 = 值們
        d = a - b2 if g['差'] >= 0 else b2 - a
        if g['差'] == 0:
            d = abs(d)
        if d <= 0:
            return None
        想.步.append(f"{g['們'][0]} is {T._數字串(a)} and {g['們'][1]} is {T._數字串(b2)}; the age gap stays the same every year: {T._數字串(max(a, b2))} − {T._數字串(min(a, b2))} = {T._數字串(d)}.")
        想.工具.append('年齡線（兩人差不變）')
        return d
    if '解和' in g:
        S, 向 = g['解和']
        t = (S - sum(值們)) / len(值們)
        ans = t * 向
        if ans <= 0 or ans.denominator != 1:
            return None
        想.步.append(f"Each year the sum of the {len(值們)} ages grows by {len(值們)}: ({T._數字串(S)} − {' − '.join((T._數字串(v) for v in 值們))}) ÷ {len(值們)} = {T._數字串(t)} years.")
        想.工具.append('年齡線（解時間·和）')
        return ans
    if '解時' in g:
        k, 向 = g['解時']
        x, y = 值們
        c = g.get('加', F(0))
        t = (x - k * y - c) / (k - 1)
        ans = t * 向
        if ans <= 0 or ans.denominator != 1:
            return None
        加說 = f' + {T._數字串(c)}' if c else ''
        想.步.append(f"Each year both get 1 year older: {T._數字串(x)} + t = {T._數字串(k)} × ({T._數字串(y)} + t){加說}, so t = ({T._數字串(x)} − {T._數字串(k)} × {T._數字串(y)}{(' − ' + T._數字串(c) if c else '')}) ÷ ({T._數字串(k)} − 1) = {T._數字串(t)}.")
        想.工具.append('年齡線（解時間）')
        if '取' in g:
            v = 值們[g['取']] + t
            想.步.append(f"Then {g['們'][g['取']]} will be {T._數字串(值們[g['取']])} + {T._數字串(t)} = {T._數字串(v)}.")
            return v
        return ans
    t = g['移']
    tot = sum(值們) + t * len(值們)
    if any((v + t < 0 for v in 值們)):
        return None
    if t:
        想.步.append(' '.join((f"{p} is {T._數字串(v)} now, so {('in ' + _年(t) if t > 0 else _年(-t) + ' ago')} {p} {('will be' if t > 0 else 'was')} {T._數字串(v)} {('+' if t > 0 else '−')} {T._數字串(abs(t))} = {T._數字串(v + t)}." for p, v in zip(g['們'], 值們))))
        想.工具.append('時點取值（年齡 ±t）')
    if len(值們) > 1:
        想.步.append(f"Adding the ages: {' + '.join((T._數字串(v + t) for v in 值們))} = {T._數字串(tot)}.")
        想.工具.append('合計（年齡）')
    return tot
_週日 = '(?:mon|tues|wednes|thurs|fri|satur|sun)day'

def 打換(q):
    if not 開():
        return (q, [])
    T = _T()
    說 = []

    def 換(m):
        n = T._值(m.group(1))
        說.append(f'{m.group(1)} dozen is {T._數字串(n)} × 12 = {T._數字串(n * 12)}.')
        return T._數字串(n * 12)
    q2 = re.sub('(?<![\\w.])(' + T._N + ')\\s+dozens?(?:\\s+of)?\\b', 換, q, flags=re.I)
    return (re.sub('  +', ' ', q2), 說)
_鐘 = re.compile('\\b(?P<h>\\d{1,2})(?::(?P<m>\\d{2}))?\\s*(?P<ap>a\\.\\s?m\\.|p\\.\\s?m\\.|am\\b|pm\\b|a\\.m\\b|p\\.m\\b)|\\b(?P<h2>\\d{1,2}):(?P<m2>\\d{2})\\b|\\b(?P<noon>noon|midnight)\\b', re.I)

def 讀鐘差(q, b):
    if not 十開('思考迴圈_鐘差'):
        return False
    切 = re.split('(?<=[?!])\\s+|(?<=[a-z]\\.)\\s+(?=[A-Z])', q.strip())
    問 = 切[-1] if 切 else ''
    if not 問.rstrip().endswith('?'):
        return False
    lowq = 問.lower()
    mu = re.search('\\bhow many (minutes|hours)\\b|\\bhow long\\b', lowq)
    if not mu:
        return False
    陳 = q[:len(q) - len(問)] if q.endswith(問) else q
    鐘們 = list(_鐘.finditer(陳))
    if len(鐘們) != 2 or _鐘.search(問):
        return False
    T = _T()
    分們 = []
    for m in 鐘們:
        if m['noon']:
            分們.append((F(12 * 60) if m['noon'].lower() == 'noon' else F(0), 'n'))
            continue
        h = int(m['h'] or m['h2'])
        mi = int(m['m'] or m['m2'] or 0)
        if h > 23 or mi > 59:
            return False
        ap = (m['ap'] or '').lower().replace('.', '').replace(' ', '')
        if ap:
            if h > 12:
                return False
            h = h % 12 + (12 if ap == 'pm' else 0)
        分們.append((F(h * 60 + mi), ap or None))
    (a, apa), (z, apz) = 分們
    d = z - a
    if d <= 0:
        if not (apa and apz) or d == 0:
            return False
        d += 24 * 60
    b.全文 = q
    b.句文[0] = 陳
    b.問文 = 問
    已 = set()
    for m in 鐘們:
        已.update(range(m.start(), m.end()))
    for m in T._數樣.finditer(陳):
        if not any((p in 已 for p in range(m.start(), m.end()))):
            b.未讀.append((0, m.group(0)))
    for m in T._數樣.finditer(問):
        b.未讀.append((1, m.group(0)))
    for n, m in enumerate(鐘們):
        k = ('*', 'clock', n)
        b.格[k] = {'值': 分們[n][0], '來源': '題', '句': 0, '合計': False, '片': m.group(0).lower(), '位': m.start(), '後': ''}
        b.數.append({'句': 0, '字': m.group(0), '格': k})
    單 = 'hour' if mu.group(1) == 'hours' else 'minute'
    b.目標 = ('*', 單)
    b.衍生 = {'種': '鐘差', '單': 單, '說': (鐘們[0].group(0).strip(), 鐘們[1].group(0).strip()), '差': d, '跨日': d != z - a}
    return True

def 求鐘差(想, b):
    T = _T()
    g = b.衍生
    d = g['差']
    s0, s1 = g['說']
    v = d / 60 if g['單'] == 'hour' else d
    if g['單'] == 'hour' and v.denominator != 1 and (not re.search('\\bhow many hours\\b', b.問文, re.I)):
        return None
    想.用.update((k for k in b.格 if k[1] == 'clock'))
    h, m = divmod(int(d), 60)
    段 = f"{h} hour{('s' if h != 1 else '')}" + (f" {m} minute{('s' if m != 1 else '')}" if m else '') if h else f'{m} minutes'
    想.步.append(f"From {s0} to {s1}{(' (past midnight)' if g['跨日'] else '')} is {段}" + (f' = {T._數字串(d)} minutes.' if h else '.'))
    if g['單'] == 'hour':
        想.步.append(f'{T._數字串(d)} minutes ÷ 60 = {T._數字串(v)} hours.')
    想.工具.append('鐘差（時間段＝量差）')
    return v
_組 = 'rows|columns|stacks|piles|layers|shelves|trays|crates|cartons|packs|packages|bundles|sets'

def 十開(名):
    return os.environ.get(名, '1') not in ('0', 'false', 'False')

def 組數(q):
    if not 十開('思考迴圈_組數'):
        return (q, [])
    T = _T()
    N = T._N
    說, 大小 = ([], {})

    def 換(m):
        if re.match('(?:\\s+[a-z]+){0,2}?\\s*(?:each|apiece|per|a |an |every|in each)\\b', q[m.end():], re.I):
            return m.group(0)
        n, k = (T._值(m['n']), T._值(m['m']))
        c = m['c'].lower()
        大小[c[:-1] if not c.endswith('ves') else c[:-3] + 'f'] = (k, m['x'])
        說.append(f"{m['n']} {m['c']} of {m['m']} {m['x']} is {T._數字串(n)} × {T._數字串(k)} = {T._數字串(n * k)} {m['x']}.")
        return f"{T._數字串(n * k)} {m['x']}"
    q2 = re.sub('(?<![\\w.$])(?P<n>' + N + ') (?P<c>' + _組 + ') of (?P<m>' + N + ') (?P<x>[a-z]+)\\b', 換, q, flags=re.I)

    def 換一(m):
        c = m['c'].lower()
        if c not in 大小 or not m['x'].lower().startswith(大小[c][1].lower()[:max(3, len(大小[c][1]) - 2)]):
            return m.group(0)
        k, x = 大小[c]
        說.append(f'A {c} holds {T._數字串(k)} {x}.')
        return f'{T._數字串(k)} {x}'
    if 大小:
        q2 = re.sub('\\b(?:a|one)(?: new| more| another| additional| extra)? (?P<c>[a-z]+) of (?P<x>[a-z]+)\\b', 換一, q2, flags=re.I)
    return (q2, 說)

def 年齡區間(q):
    if not 十開('思考迴圈_年齡區間'):
        return (q, [])
    T = _T()
    N = T._N
    ma = re.search('\\b(?:When|Once|After|Starting when|Beginning when|Since)\\s+(?P<p>he|she|I|they|[A-Z][a-z]+)\\s+(?:turns?|turned|was|is|became|becomes)\\s+(?P<a>' + N + ')(?: years? old)?,?\\s*', q)
    if not ma:
        return (q, [])
    後 = q[ma.end():]
    mb = re.search("\\b(?P<w>(?:On|on|By|by|At|at) (?:his|her|their|my|[A-Z][a-z]+'s) (?P<b>\\d+)(?:st|nd|rd|th) birthday|until (?:he|she|I|they|[A-Z][a-z]+) (?:turns?|is|was) (?P<b2>" + N + ')(?: years? old)?)', 後)
    if not mb:
        return (q, [])
    me = re.search('(?P<m>' + N + ') (?P<x>[a-z]+) (?P<e>(?:every|each) (?:year|birthday)(?: on (?:his|her|their|my) birthday)?)\\b', 後[:mb.start()], re.I)
    if not me:
        return (q, [])
    a, bb = (T._值(ma['a']), T._值(mb['b'] or mb['b2']))
    if a.denominator != 1 or bb.denominator != 1:
        return (q, [])
    from 英文讀解_有序區間 import 計次 as _計次
    結 = _計次(int(a), int(bb), 首=False)
    n = F(int(結[0])) if 結 else F(0)
    if n <= 0:
        return (q, [])
    m = T._值(me['m'])
    說 = [f"From age {T._數字串(a)} to age {T._數字串(bb)} there are {T._數字串(bb)} − {T._數字串(a)} = {T._數字串(n)} birthdays (the year of age {T._數字串(a)} is the starting point, not counted), so {T._數字串(m)} {me['x']} × {T._數字串(n)} = {T._數字串(m * n)} {me['x']}."]
    新後 = 後[:me.start()] + f"{T._數字串(m * n)} {me['x']}" + 後[me.end():mb.start()] + ('Then' if mb['w'][0].isupper() else 'then') + 後[mb.end():]
    主 = ma['p']
    頭 = q[:ma.start()]
    新後 = 新後.lstrip()
    if 新後 and re.match('(?:he|she|they|I)\\b', 新後):
        新後 = 新後[0].upper() + 新後[1:]
    elif 新後:
        新後 = 主[0].upper() + 主[1:] + ' ' + 新後
    return (頭 + 新後, 說)

def 週次(b, i, 句0):
    if not 開() or not re.search('\\b(?:in a|a|each|every|per|one|that|the) week\\b', b.全文, re.I):
        return
    T = _T()
    import 思考迴圈_目標 as G
    for k, c in list(b.格.items()):
        if c.get('句') != i or c.get('來源') != '題':
            continue
        if '/' in k[1]:
            a, d = k[1].split('/')
            if not re.fullmatch(_週日, d, re.I):
                continue
            mm = re.search('\\b(?:every|each|on)\\s+(' + _週日 + 's?(?:(?:\\s*,\\s*|,?\\s+and\\s+)' + _週日 + 's?)*)\\b', 句0[c.get('位', 0):], re.I)
            if not mm:
                continue
            n = len(re.findall(_週日, mm.group(1), re.I))
            nk = (k[0], a, k[2])
            if nk in b.格:
                nk = (k[0], a, f'{k[2]}.週{len(b.格)}')
            v0 = c.pop('值')
            b.格.pop(k)
            b.格[nk] = dict(c, 值=v0 * n, 向=G.向(句0, c.get('位', 0), k[0], 錢=a == 'dollar'))
            if n > 1:
                b.格[nk]['時說'] = f'Every {mm.group(1)} is {n} times a week, so {T._量說(v0, a)} × {n} = {T._量說(v0 * n, a)}.'
            for dd in b.數:
                if dd.get('格') == k:
                    dd['格'] = nk
            continue
        後 = 句0[c.get('位', 0):]
        m = re.match('\\S+(?:\\s+[a-z\\-]+){0,3}?\\s+(?:every|each|on)\\s+(' + _週日 + 's?(?:\\s*,\\s*' + _週日 + 's?)*(?:,?\\s+and\\s+' + _週日 + 's?))\\b', 後, re.I)
        if not m:
            continue
        n = len(re.findall(_週日, m.group(1), re.I))
        if n < 2:
            continue
        v0 = c['值']
        c['值'] = v0 * n
        c['時說'] = f'Every {m.group(1)} is {n} times a week, so {T._量說(v0, k[1])} × {n} = {T._量說(v0 * n, k[1])}.'

def 剩動(b, low, 問主):
    if not 開():
        return None
    m = re.search('\\bhow (?:many|much)\\b.*?\\b(?:does|did|do|will|would|can)\\s+(?:\\w+\\s+)?([a-z]+)\\b', low)
    if not m:
        return None
    v = m.group(1)
    幹 = v[:-1] if v.endswith('e') else v
    if not re.search('\\b' + re.escape(幹) + '\\w*\\s+(?:all\\s+)?(?:of\\s+)?the\\s+(?:remaining|rest|leftover|left-over|remainder)\\b', b.全文, re.I):
        return None
    import 思考迴圈_目標 as G
    return {'種': '剩', '主': 問主, '單': G._問單(low), '時': None, '動': v}

def 時說們(b, 用):
    return [b.格[k]['時說'] for k in sorted((k for k in 用 if isinstance(k, tuple) and k in b.格 and b.格[k].get('時說')), key=lambda k: str(k[2]))]
