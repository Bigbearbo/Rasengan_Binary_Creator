# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 共用前處理 as P
import 題文正規
import 規則語言 as _R
_MULT = '(?:' + _R.編譯('運算·倍·字', 位置='倍數.說法正規化.MULT') + '|half|\\d+/\\d+|(?:\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred) times)'
_QTY = '(?:number|amount|quantity|count|total)'
_NAME = '(?:[A-Z][a-z]+)'
_PRON = {'he', 'she', 'they', 'it', 'we', 'i', 'you'}
_AUX = {'has', 'have', 'had', 'is', 'are', 'was', 'were', 'can', 'will', 'does', 'do', 'did', 'gets', 'got'}
_數詞 = set(P.基數) | set(P.大數)
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'fourth': 4, 'fourths': 4, 'quarter': 4, 'quarters': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'eighth': 8, 'eighths': 8, 'tenth': 10, 'tenths': 10}
import sys as _sys
if '--不要A2共用分數詞' not in _sys.argv:
    _分母 = dict(P.分母)
_VT = {}

def _詞(w):
    r = P._還原().還原(w)
    return r[0] if r else None

def _過去(base):
    if 'past' not in _VT:
        m = {}
        for w, recs in P._還原().表()['動詞例外'].items():
            for x in recs:
                if x.get('形') in ('過去', '過去或過去分詞') and x['原形'] not in m:
                    m[x['原形']] = w
        _VT['past'] = m
    if base in _VT['past']:
        return _VT['past'][base]
    if base.endswith('e'):
        return base + 'd'
    if re.search('[^aeiou]y$', base):
        return base[:-1] + 'ied'
    return base + 'ed'

def _三單(base):
    if base == 'have':
        return 'has'
    if re.search('(s|x|z|ch|sh|o)$', base):
        return base + 'es'
    if re.search('[^aeiou]y$', base):
        return base[:-1] + 'ies'
    return base + 's'

def _動詞(w):
    lw = w.lower()
    if lw in ('has', 'have', 'had'):
        return ('have', {'has': '三單', 'have': '現在', 'had': '過去'}[lw])
    r = _詞(lw)
    if r and r['詞性'] != 'v':
        alt = next(({**r, **x} for x in r.get('兩可') or [] if x.get('詞性') == 'v'), None)
        if alt is None and '兩可' in (r.get('依據') or '') and (lw in P._還原().表()['_動原']):
            alt = {**r, '詞性': 'v', '原形': lw, '形': '現在'}
        r = alt
    if not r or r['詞性'] != 'v':
        return None
    f = r.get('形') or ('三單' if lw.endswith('s') else '現在')
    return (r['原形'], '三單' if f == '現在三單' else f)

def _價格並列():
    import 場景句 as _SC
    return _SC.價格並列開()

def _是子句頭(t):
    w = t.split()
    if len(w) < 3:
        return False
    if re.fullmatch(_NAME, w[0]) and w[0].lower() not in ('the', 'each', 'every', 'a', 'an', 'if', 'with', 'then', 'after'):
        k = 1
    elif w[0].lower() in _PRON:
        k = 1
    elif w[0].lower() in ('the', 'each', 'every', 'a', 'an', 'his', 'her', 'their'):
        k = next((i for i in range(2, min(5, len(w))) if w[i].lower() in _AUX or (_動詞(w[i]) and (not re.fullmatch('\\d.*', w[i])))), None)
        if k is None:
            return False
    else:
        return False
    v = w[k].strip(',.').lower() if k < len(w) else ''
    return v in _AUX or bool(_動詞(v) and _動詞(v)[1] in ('過去', '三單', '現在', '現在三單') + (('過去或原形',) if _價格並列() else ()))
_LEX = [('\\bpossess(?:es)?\\b', lambda m: 'has' if m.group(0).endswith('es') else 'have'), ('\\bpossessed\\b', 'had'), ('\\bpossessing\\b', 'having'), ('\\bowns\\b', 'has'), ('\\bowned\\b', 'had'), ('\\bowning\\b', 'having'), ('\\bpurchases\\b', 'buys'), ('\\bpurchased\\b', 'bought'), ('\\bpurchase\\b', 'buy'), ('\\bpurchasing\\b', 'buying'), ('\\bacquires\\b', 'buys'), ('\\bacquired\\b', 'bought'), ('\\bacquire\\b', 'buy'), ('\\bapiece\\b', 'each'), ('\\b(\\d+|[a-z]+) ([a-z]+) (?:containing|holding|with) (\\d+|[a-z]+) ([a-z]+) each\\b', '\\1 \\2 of \\3 \\4 each'), ('\\bhalf of the\\b', 'half the'), ('\\bHalf of the\\b', 'Half the'), ('\\bWhat amount of\\b', 'How much'), ('\\bwhat amount of\\b', 'how much'), ('\\bthe remainder\\b', 'the rest'), ('\\bThe remainder\\b', 'The rest'), ('\\bthan the amount\\b', 'than the number'), ('\\ba (?:flock|herd|group) of (\\d+)\\b', '\\1'), ('\\b(\\d+(?:\\.\\d+)?|' + '|'.join(sorted(_數詞, key=len, reverse=True)) + ') additional ([a-z]+(?: [a-z]+)?) (?:compared to|beyond|than)\\b', '\\1 more \\2 than'), ('\\b(more|fewer|less) ([a-z]+ )?compared to\\b', '\\1 \\2than')]

def _詞彙(s, log):
    for pat, rep in _LEX:
        s2 = re.sub(pat, rep, s)
        if s2 != s:
            log.append(('詞彙', s, s2))
            s = s2
    return s
_十 = {w: n for w, n in P.基數.items() if n >= 20}
_單 = {w: n for w, n in P.基數.items() if 2 <= n < 20}
_數字詞 = '(?:' + '|'.join(sorted(_十, key=len, reverse=True)) + ')(?:-(?:' + '|'.join(sorted(_單, key=len, reverse=True)) + '))?|' + '|'.join(sorted(_單, key=len, reverse=True))
_分母詞 = '|'.join(sorted(_分母, key=len, reverse=True))

def _數字(s, log):

    def f(m):
        w = m.group(1).lower()
        if '-' in w:
            a, b = w.split('-')
            n = P.基數[a] + P.基數[b]
        else:
            n = P.基數[w]
        if m.group(2):
            n *= 100 if m.group(2).strip().lower() == 'hundred' else 1000
        return str(n) + m.group(3)
    s2 = re.sub('\\b(' + _數字詞 + ')( hundred| thousand)?(\\s+)(?!(?:' + _分母詞 + '|of\\b|or\\b|and\\b|to\\b))(?=[a-z$])', f, s, flags=re.I)
    s2 = re.sub('\\b(\\d+(?:\\.\\d+)?) dollars?\\b', '$\\1', s2)
    if s2 != s:
        log.append(('數字', s, s2))
    return s2

def _分數(s, log):

    def f(m):
        a, b = (m.group(1).lower(), m.group(2).lower())
        n, d = (P.基數.get(a), _分母.get(b))
        if n is None or d is None:
            return m.group(0)
        return 'half' if (n, d) == (1, 2) else f'{n}/{d}'
    s2 = re.sub('\\b([A-Za-z]+)-(' + _分母詞 + ')\\b', f, s)
    if s2 != s:
        log.append(('分數', s, s2))
    return s2

def _倍(m):
    x = m.lower()
    if x == '1/2':
        return 'half'
    return f'{x} times' if re.fullmatch('\\d+/\\d+', x) else m

def _比較(s, prev, log):
    s0 = s
    s = re.sub('\\b(' + _MULT + ') the ' + _QTY + ' of ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+?) (?:that |as )?(' + _NAME + '|him|her|them)\\b', lambda m: f'{_倍(m.group(1))} as many {m.group(2)} as {m.group(3)}', s)
    s = re.sub('\\b(' + _MULT + ') the ' + _QTY + ' of ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+?) (?:that )?(he|she|they)\\b', lambda m: f'{_倍(m.group(1))} as many {m.group(2)} as {m.group(3)}', s)
    s = re.sub('\\b(' + _R.編譯('運算·倍·字', 位置='倍數.說法正規化.倍the') + '|\\d+ times|[a-z]+ times) the ((?:[a-z]+ )?[a-z]+s)\\b(?! (?:of|that|as|[A-Z]))', lambda m: f'{m.group(1)} the number of {m.group(2)}' if not re.search(_QTY, m.group(2)) else m.group(0), s)
    s = re.sub('\\b(' + _MULT + ') the ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+s) (?:that )?(' + _NAME + ') (has|have|had)\\b', lambda m: f'{_倍(m.group(1))} as many {m.group(2)} as {m.group(3)} {m.group(4)}', s)
    if prev:
        s = re.sub('\\b(' + _MULT + ') the ' + _QTY + ' (?:that |as )(' + _NAME + ') (has|have|had)\\b', lambda m: f'{_倍(m.group(1))} as many {prev[1]} as {m.group(2)} {m.group(3)}', s)
    s = re.sub('\\b(' + _MULT + ') (' + _NAME + ")'s (?:total|amount|count|number)\\b", lambda m: f'{_倍(m.group(1))} as many as {m.group(2)}', s)
    if prev:
        S, X = prev
        s = re.sub('\\b(' + _MULT + ') (?:that amount|that many|that number|as many)(?=\\s*(?:[.,;?]|$))', lambda m: f'{_倍(m.group(1))} as many {X} as {S}', s)
    if s != s0:
        log.append(('比較', s0, s))
    return s
_非單位 = {'times', 'percent', 'as', 'more', 'fewer', 'less', 'of', 'years', 'days', 'hours', 'minutes', 'weeks', 'months'}

def _事實(s):
    ms = list(re.finditer('\\b(' + _NAME + '|[Hh]e|[Ss]he|[Tt]hey) [a-z]+ (?:an average of |exactly |about )?(\\d+(?:\\.\\d+)?) ([a-z]+)', s))
    if not ms:
        return None
    ms = [m for m in ms if m.group(3) not in _非單位]
    if not ms:
        return None
    m = ms[-1]
    return (m.group(1), m.group(3))

def _被動(s, log):
    m = re.match('^(If |When )?(\\d+|[a-z]+) of (' + _NAME + ")'s ([a-z]+) (?:is|are) (given|sold|lent|sent|passed) to (" + _NAME + ')(\\b.*)$', s)
    if m:
        pre, n, S, X, v, Z, rest = m.groups()
        out = f"{pre or ''}{S} {_三單(_詞(v)['原形'])} {Z} {n} {X}{rest}"
        log.append(('被動', s, out))
        return out
    m = re.match('^(If |When )?(.+?) (is|are|was|were) ([a-z]+(?:ed|en|n|t|ght))( .*?)? by (' + _NAME + ')(\\b.*)$', s)
    if not m:
        return s
    pre, X, be, vpp, Y, A, rest = m.groups()
    r = _詞(vpp)
    if not r or r['詞性'] != 'v' or r['形'] not in ('過去分詞', '過去'):
        return s
    if len(X.split()) > 6 or ' by ' in X:
        return s
    base = r['原形']
    v = _過去(base) if be in ('was', 'were') else _三單(base)
    X2 = X if re.match(_NAME + '\\b', X) and X.split()[0] not in ('Half', 'The', 'A', 'An', 'Each', 'All') else X[0].lower() + X[1:]
    out = f"{pre or ''}{A} {v} {X2}{Y or ''}{rest}"
    log.append(('被動', s, out))
    return out
句型括弧強制 = None

def 句型括弧開():
    if 句型括弧強制 is not None:
        return 句型括弧強制
    try:
        import sys as _s
        _s.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('句型括弧_開', 0)))
    except Exception:
        return False
_括弧切點 = re.compile('(?:[,;] (?:and )?|\\s+and )then\\s+(?=\\S)|[,;] (?:and )?(?:after that|afterwards),? (?=\\S)', re.I)
_括弧頭 = re.compile('^(?:Then|After that|Afterwards),? (?=\\S)')
_條件頭 = ('if ', 'when ', 'whenever ', 'once ', 'unless ', 'so ')

def _主語(s):
    w = s.split()
    if not w:
        return None
    if re.fullmatch(_NAME, w[0]) and w[0] not in ('The', 'A', 'An', 'Each', 'Every', 'If', 'When', 'Then', 'After', 'With', 'Of', 'Out'):
        return w[0]
    if w[0].lower() in _PRON:
        return w[0]
    return None

def _補主語(tail, subj):
    t = tail.strip()
    if not t:
        return None
    if _是子句頭(t[0].upper() + t[1:]):
        return t[0].upper() + t[1:]
    w0 = t.split()[0].strip(',.').lower()
    if subj and _動詞(w0) and (_動詞(w0)[1] in ('過去', '三單', '現在', '現在三單')) and (not re.fullmatch('\\d.*', w0)):
        return f'{subj} {t}'
    return None

def _句型括弧(s, log, 前主語=None):
    out = []
    rest = s
    subj = _主語(s) or 前主語
    m0 = _括弧頭.match(rest)
    if m0:
        t = _補主語(rest[m0.end():], 前主語)
        if t:
            log.append(('句型括弧', s, t))
            rest = t
    while True:
        if rest.lower().startswith(_條件頭):
            break
        hit = None
        for mm in _括弧切點.finditer(rest):
            head = rest[:mm.start()]
            if len(head.split()) < 3:
                continue
            t = _補主語(rest[mm.end():], _主語(head) or subj)
            if t:
                hit = (mm, head, t)
                break
        if not hit:
            break
        mm, head, t = hit
        out.append(head.rstrip(' ,;') + '.')
        rest = t
    if out:
        log.append(('句型括弧', s, ' '.join(out + [rest])))
    return out + [rest]

def _拆句(s, log):
    out = []
    rest = s
    while True:
        m = None
        for mm in re.finditer('(?:,|;) (?:and |while |but |whereas )?(?=\\S)| (?:and|while) (?=\\S)', rest):
            tail = rest[mm.end():]
            if not mm.group(0).startswith((',', ';')):
                import 場景句 as _SC
                if not _SC.價格並列開():
                    continue
                h = rest[:mm.start()]
                if not (len(re.findall('\\d', h)) and len(re.findall('\\$\\d[\\d.,]*', h)) == 1 == len(re.findall('\\d[\\d.,/]*', h)) and (len(re.findall('\\$\\d[\\d.,]*', tail)) == 1 == len(re.findall('\\d[\\d.,/]*', tail)))):
                    continue
            if _是子句頭(tail):
                m = mm
                break
        if not m:
            break
        a, b = (rest[:m.start()], rest[m.end():])
        if not _是子句頭(a):
            break
        out.append(a.rstrip(' ,;') + '.')
        rest = b[0].upper() + b[1:]
    if out:
        log.append(('拆句', s, ' '.join(out + [rest])))
    return out + [rest]

def _每個子句(s, log):
    m = re.match('^(.*?\\b(\\d+) ([a-z]+s)) (?:that|which|who) ([a-z]+) (\\d+(?:\\.\\d+)?) ([a-z]+) each\\b(.*)$', s)
    if not m or not _動詞(m.group(4)):
        return [s]
    head, n, X, v, k, Y, rest = m.groups()
    one = P.原形(X)
    base = _動詞(v)[0]
    vv = _過去(base) if _動詞(v)[1] in ('過去',) else _三單(base)
    out = [head.rstrip(' .;,') + '.', f'Each {one} {vv} {k} {Y}.']
    if rest.strip(' .;,'):
        r2 = rest.lstrip(' ;,')
        out.append(r2[0].upper() + r2[1:])
    log.append(('每個子句', s, ' '.join(out)))
    return out

def _關係子句(s, log):
    m = re.search('\\b(' + _NAME + '), who ([a-z]+) ([^,.]*?\\d[^,.]*?)(,|\\.|$)', s)
    if not m or not _動詞(m.group(2)):
        return [s]
    fact = f'{m.group(1)} {m.group(2)} {m.group(3)}.'
    rest = s[:m.start()] + m.group(1) + (m.group(4) if m.group(4) == ',' else '') + s[m.end():]
    rest = re.sub('\\s+\\.', '.', rest).strip()
    if not rest.endswith(('.', '?', '!')):
        rest += '.'
    log.append(('關係子句', s, fact + ' ' + rest))
    return [fact, rest]
_問頭 = '(?:how many|how much|what|which|who|determine|calculate|find|compute)'

def _祈使問句(s, log):
    s0 = s
    s = re.sub('\\bWhat number of\\b', 'How many', s)
    s = re.sub('\\bwhat number of\\b', 'how many', s)
    m = re.match('^(.*?)(?:(?:Determine|Calculate|Find|Compute|Figure out|determine|calculate|find|compute)|(?:[Ww]hat (?:is|was))) the (?:total |overall )?(?:' + _QTY + ' of )?([a-z][a-z \\-]*?) (?:that )?(' + _NAME + '|he|she|they|it|[a-z]+ [a-z]+s?) ([a-z]+)(.*?)[.?]$', s)
    if m:
        pre, X, S, V, rest = m.groups()
        v = _動詞(V)
        if v and S.split()[0] not in ('the',) and (not (len(S.split()) == 2 and S.split()[0] not in ('the',))):
            base, form = v
            aux = 'did' if form in ('過去', '過去分詞') else 'does' if form == '三單' or (base == 'have' and V == 'has') else 'do'
            q = f'how much {aux} {S} {base}{rest}?' if X in ('amount', 'total', 'cost', 'money', 'price', 'amount of money') else f'how many {X} {aux} {S} {base}{rest}?'
            s = pre + (q[0].upper() + q[1:] if not pre else q)
    m = re.match('^(.*?)(?:Determine|Calculate|Find|Compute|determine|calculate|find|compute|[Ww]hat (?:is|was)) the (?:total )?number of ([a-z][a-z \\-]*?) (?:that|which) (are|were|is|was) (.+?)[.?]$', s)
    if m:
        pre, X, be, rest = m.groups()
        q = f'how many {X} {be} {rest}?'
        s = pre + (q[0].upper() + q[1:] if not pre else q)
    m = re.match('^(.*?)(?:[Ww]hat (?:is|was)) the (?:total )?(?:' + _QTY + ') of ([a-z][a-z \\-]*?) belonging to (' + _NAME + '|him|her|them)\\?$', s)
    if m:
        pre, X, S = m.groups()
        q = f'how many {X} does {S} have?'
        s = pre + (q[0].upper() + q[1:] if not pre else q)
    if s != s0:
        log.append(('祈使問句', s0, s))
    return s

def _前段子句(p):
    p = re.sub('\\b(?:with|and) (' + _NAME + ') having\\b', 'and \\1 has', p)
    u = re.findall('\\b(?:as many|number of) ([a-z]+)\\b|\\b\\d+ ([a-z]+s)\\b', p)
    unit = next((a or b for a, b in reversed(u) if (a or b) not in _非單位), None)
    if unit:
        p = re.sub('\\b(' + _NAME + '), who (has|have|had|owns) (\\d+(?:\\.\\d+)?)(?! [a-z])', lambda m: f'{m.group(1)}, and {m.group(1)} {m.group(2)} {m.group(3)} {unit}', p)
    parts = re.split(',? and (?=(?:' + _NAME + '|he|she|they|it|the|each|exactly)\\b)|, (?=' + _NAME + ' [a-z]+s?\\b)|,? and (?=there\\b)', p)
    out = []
    for x in parts:
        x = x.strip(' ,')
        if not x:
            continue
        x = re.sub('^(?:that |exactly )', lambda m: '' if m.group(0) == 'that ' else m.group(0), x)
        out.append(x[0].upper() + x[1:] + '.')
    return out

def _問句前段(s, is_q, log):
    m = re.match('^(.*?),? given that (.+)\\?$', s)
    if m and is_q and re.match(_問頭, m.group(1), flags=re.I):
        out = _前段子句(m.group(2)) + [m.group(1) + '?']
        log.append(('問句後段', s, ' '.join(out)))
        return out
    m = re.match('^With (' + _NAME + ') having (.+), (' + _問頭 + '\\b.*)$', s)
    if m and is_q:
        s = f'If {m.group(1)} has {m.group(2)}, {m.group(3)}'
    m = re.match('^(If|Given that|Since|Because|Knowing that|Assuming that) (.+), (' + _問頭 + '\\b.*)$', s, flags=0)
    if m and is_q and (not re.search('\\b(would|were to|had been|instead)\\b', m.group(2))):
        facts = _前段子句(m.group(2))
        q = m.group(3)
        out = facts + [q[0].upper() + q[1:]]
        log.append(('問句前段', s, ' '.join(out)))
        return out
    m = re.match('^(?:Starting with|Beginning with|With) (?:a budget of |an allowance of )?(\\$[\\d,.]+|[a-z]+ dollars)(?: [a-z ]+?)?, (' + _NAME + '|[Hh]e|[Ss]he) ([a-z]+)\\b(.*)$', s)
    if m and _動詞(m.group(3)):
        had = 'had' if _動詞(m.group(3))[1] in ('過去', '過去分詞') else 'has'
        out = [f'{m.group(2)} {had} {m.group(1)}.', f'{m.group(2)} {m.group(3)}{m.group(4)}']
        log.append(('With錢', s, ' '.join(out)))
        return out
    m = re.match('^(If|Given that|Since|Because) (.+?), ((?:' + _NAME + '|he|she|they|it)\\b.*\\.)$', s)
    if m and (not is_q) and (not re.search('\\b(would|could|will|were to|had been|instead)\\b', s)):
        out = _前段子句(m.group(2)) + [m.group(3)[0].upper() + m.group(3)[1:]]
        log.append(('前段敘述', s, ' '.join(out)))
        return out
    return [s]

def _總數前段(s, log):
    m = re.match("^(?:Out of|Of) (?:all |the |a total of )?(\\d+) ([a-z]+)((?: [a-z']+)*?), (.+)$", s)
    if not m:
        return [s]
    N, X, tail, rest = m.groups()
    if rest[:1].isdigit():
        rest = re.sub('^(\\d+(?:\\.\\d+)?)(%| percent)?(?= [a-z])', lambda k: f'{k.group(1)}{k.group(2)} of the {X}' if k.group(2) else f'{k.group(1)} {X}', rest)
        rest = re.sub('\\band (\\d+)(?= (?:have|has|are|is|were|was|take|took|chose|study|want)\\b)', lambda k: f'and {k.group(1)} {X}', rest)
    out = [f'There are {N} {X}{tail}.', rest[0].upper() + rest[1:]]
    log.append(('總數前段', s, ' '.join(out)))
    return out

def _是問句(s):
    return s.rstrip().endswith('?') or bool(re.match('^(?:Determine|Calculate|Find|Compute|Figure out)\\b', s)) or bool(re.search(', (?:determine|calculate|find|compute)\\b', s))

def _同名(a, b):
    a, b = (a.lower(), b.lower())
    return a == b or P.原形(a) == P.原形(b) or re.sub('e?s$', '', a) == re.sub('e?s$', '', b)

def _容器(sents, log):
    out, i = ([], 0)
    while i < len(sents):
        s = sents[i]
        m = re.match('^(?:A|The) ([a-z]+(?: [a-z]+)?) (?:has|includes|contains) (\\d+) ([a-z]+), with (\\d+(?:\\.\\d+)?) ([a-z]+) (?:per|in each|for each) ([a-z]+)\\.$', s)
        if m and _同名(m.group(3), m.group(6)):
            n = f'A {m.group(1)} has {m.group(2)} {m.group(3)} with {m.group(4)} {m.group(5)} each.'
            log.append(('容器', s, n))
            out.append(n)
            i += 1
            continue
        m = re.match('^Each ([a-z]+)( of [a-z]+)? (?:has|contains|includes) (\\d+(?:\\.\\d+)?) ([a-z]+)\\.$', s)
        m2 = re.match('^(?:The|A|An|Each) ([a-z]+(?: [a-z]+)?) (?:has|contains|includes) (\\d+) ([a-z]+)\\.$', sents[i + 1]) if m and i + 1 < len(sents) else None
        if m and m2 and _同名(m2.group(3), m.group(1)):
            n = f"A {m2.group(1)}{m.group(2) or ''} has {m2.group(2)} {m2.group(3)} with {m.group(3)} {m.group(4)} each."
            log.append(('容器', s + ' ' + sents[i + 1], n))
            out.append(n)
            i += 2
            continue
        out.append(s)
        i += 1
    return out
import os as _os
倒敘開 = _os.environ.get('說法倒敘', '1') == '1'
_分詞例外 = {'done': 'did', 'gone': 'went', 'seen': 'saw', 'run': 'ran', 'come': 'came', 'become': 'became'}
_倒敘詞 = '(?:Before that|Before this|Before then|Earlier(?: that day| in the day| that morning)?|Previously|Prior to that)'
_HAD = re.compile('\\bhad (?:(already|just|previously|also|earlier) )?([A-Za-z]+)\\b')
_擁有句 = re.compile('^\\S+(?: \\S+){0,2}? (?:had|has|have|owned|owns|kept|keeps|held|holds|started with|starts with|began with|begins with|was|were|is|are)\\b')

def _分詞過去(w):
    lw = w.lower()
    if lw in _分詞例外:
        return _分詞例外[lw]
    if lw == 'had':
        return 'had'
    v = _動詞(lw)
    if not v:
        return None
    base, f = v
    if f == '過去分詞':
        return _過去(base)
    if f in ('過去', '過去或過去分詞') and base != lw:
        return lw
    if f == '過去或原形':
        return lw
    return None

def _改過去(s):
    n = [0]

    def f(m):
        p = _分詞過去(m.group(2))
        if p is None:
            return m.group(0)
        n[0] += 1
        return p
    return (_HAD.sub(f, s), n[0])

def _成句(t):
    t = t.strip().rstrip('.,;').strip()
    return t[0].upper() + t[1:] + '.' if t else ''

def _主詞補(y, x):
    m = re.match('^(he|she|they|He|She|They) ', y)
    mx = re.match('^(' + _NAME + ') ', x)
    if m and mx and (mx.group(1).lower() not in _PRON):
        return mx.group(1) + y[m.end(1):]
    return y

def _參照子句(t):
    w = t.split()
    if _是子句頭(t):
        return True
    return len(w) == 2 and (re.fullmatch(_NAME, w[0]) or w[0].lower() in _PRON) and bool(_動詞(w[1]))

def _倒敘一句(s):
    body = s.rstrip().rstrip('.')
    m = re.match('^' + _倒敘詞 + ',?\\s+(.+)$', body)
    if m:
        y = m.group(1)
        y2, k = _改過去(y)
        if not _是子句頭(y2 if k else y):
            return None
        return ([_成句(y2)], True)
    m = re.match('^(?:Before|By the time|When) (.+?), (.+)$', body)
    if m:
        x, y = m.groups()
        y2, k = _改過去(y)
        if k and _是子句頭(y):
            return ([_成句(y2), _成句(_改過去(x)[0])], False)
    m = re.match('^After (.+?), (.+)$', body)
    if m:
        y, x = m.groups()
        y2, k = _改過去(y)
        if k and _是子句頭(y):
            return ([_成句(y2), _成句(_改過去(x)[0])], False)
    m = re.match('^(.+?),? (after|before|by the time) (.+)$', body)
    if m:
        a, w, b = m.groups()
        y, x = (b, a) if w == 'after' else (a, b)
        y2, k = _改過去(y)
        if k and _是子句頭(y) and (_是子句頭(x) if w == 'after' else _參照子句(x)):
            if w == 'after':
                y2 = _主詞補(y2, x)
            return ([_成句(y2), _成句(_改過去(x)[0])], False)
    s2, k = _改過去(body)
    if k and _是子句頭(body):
        return ([_成句(s2)], False)
    return None

def _倒敘(sents, log):
    out, pos = ([], [])
    for i, s in enumerate(sents):
        r = None if _是問句(s) else _倒敘一句(s)
        if r is None:
            pos.append(len(out))
            out.append(s)
            continue
        new, move = r
        if move:
            j = pos[i - 1] if i > 0 else None
            if j is None or _是問句(out[j]) or _是擁有(out[j]):
                pos.append(len(out))
                out.append(s)
                continue
            out[j:j] = new
            pos = [p + len(new) if p >= j else p for p in pos]
            pos.append(j)
        else:
            pos.append(len(out))
            out += new
        log.append(('倒敘', s, ' '.join(new)))
    return out

def _是擁有(s):
    m = _擁有句.match(s)
    if not m:
        return False
    h = re.search('\\bhad (?:(?:already|just|previously|also|earlier) )?([A-Za-z]+)\\b', s)
    return not (h and _分詞過去(h.group(1)))

def 倒敘還原(q):
    log = []
    sents = 題文正規.切句(q, '縮寫合併')
    out = _倒敘(sents, log)
    return (' '.join(out), log) if log else (q, [])

def 正規化(q):
    sents = 題文正規.切句(q, '縮寫合併')
    log = []
    if 倒敘開:
        sents = _倒敘(sents, log)
    out = []
    prev = None
    前主語 = None
    for s in sents:
        s = _數字(_分數(_詞彙(s, log), log), log)
        is_q = _是問句(s)
        s = _祈使問句(s, log) if is_q else s
        is_q = _是問句(s)
        segs = []
        for x0 in _問句前段(s, is_q, log):
            for x in [x0] if _是問句(x0) else _總數前段(_場景前段(x0, log), log):
                if _是問句(x):
                    segs.append(x)
                    continue
                if 句型括弧開():
                    括 = _句型括弧(x, log, 前主語)
                    前主語 = _主語(括[-1]) or 前主語
                else:
                    括 = [x]
                for x1 in 括:
                    for y in _拆句(x1, log):
                        for y2 in _關係子句(y, log):
                            segs += _每個子句(y2, log)
        for x in segs:
            x = _祈使問句(x, log) if _是問句(x) else x
            x = _被動(x, log)
            x = _比較(x, prev, log)
            f = _事實(x)
            if f:
                prev = f
            out.append(x)
    out = _容器(out, log)
    if _場景開():
        out = _補問句單位(out, log)
    return (' '.join(out), log)

def _場景開():
    import 逐句多路 as M
    return M.場景句開()

def _場景前段(s, log):
    if not _場景開():
        return s
    m = re.match('^With a total of (\\d+) ([a-z]+), (.+)$', s)
    if m:
        n = f'Of {m.group(1)} {m.group(2)}, {m.group(3)}'
        log.append(('場景前段', s, n))
        return n
    m = re.match("^With (?:a [a-z ]+? of )?(\\d+) ([a-z]+) (?:that |who |which )?([a-z]+ing) (\\d+(?:\\.\\d+)?) ([a-z ]+?) each(?: (?:on|at|in) [a-z' ]+?)?, (" + _NAME + '|[Hh]e|[Ss]he) (.+)$', s)
    if m and _動詞(m.group(3)) and (_動詞(m.group(3))[1] == '進行'):
        N1, X, V, M2, Y, S, rest = m.groups()
        xs = re.sub('e?s$', '', X) if X.endswith('s') else X
        n = f'{S} has {N1} {X}. Each {xs} {_三單(_動詞(V)[0])} {M2} {Y}. {S} {rest}'
        log.append(('場景前段', s, n))
        return n
    return s

def _補問句單位(out, log):
    qs = [s for s in out if s.rstrip().endswith('?')]
    xs = {m.group(1) for s in qs for m in re.finditer('\\b[Hh]ow many ((?:[a-z]+ )?[a-z]+?) (?:can|could|do|does|did|are|were|is|was|will|would|should|have|has|had|in)\\b', s)}
    if len(xs) != 1:
        return out
    X = next(iter(xs))
    res = []
    for s in out:
        n = re.sub('\\b(' + _MULT + '|thrice|(?:\\d+(?:\\.\\d+)?) times) as many as (' + _NAME + ')\\b', lambda m: f'{m.group(1)} as many {X} as {m.group(2)}', s) if not s.rstrip().endswith('?') else s
        if n != s:
            log.append(('補問句單位', s, n))
        res.append(n)
    return res
if __name__ == '__main__':
    import sys
    for t in sys.argv[1:]:
        q2, lg = 正規化(t)
        print(q2)
        for r in lg:
            print('  ', r[0], '|', r[2])
