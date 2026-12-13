# -*- coding: utf-8 -*-
import re
NUMW = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
NUMW.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'dozen': 12})
FRAC = {'half': '1/2', 'a half': '1/2', 'third': '1/3', 'a third': '1/3', 'quarter': '1/4', 'a quarter': '1/4', 'twice': '2', 'double': '2', 'triple': '3', 'thrice': '3'}
ART = re.compile('^(the|a|an|his|her|their|its|my|our|your|each|every)\\s+', re.I)

def 單數(w):
    parts = w.split(' ')
    x = parts[-1]
    if len(x) > 4 and x.endswith('ies'):
        x = x[:-3] + 'y'
    elif len(x) > 4 and re.search('(ches|shes|xes|sses|zes)$', x):
        x = x[:-2]
    elif len(x) > 3 and x.endswith('s') and (not x.endswith(('ss', 'us', 'is'))):
        x = x[:-1]
    if x == 'feet':
        x = 'foot'
    return ' '.join(parts[:-1] + [x])

def 數(w):
    s = w.strip().lower().replace(',', '').replace('$', '')
    if re.fullmatch('\\d+(\\.\\d+)?|\\d+/\\d+', s):
        return s
    if s in FRAC:
        return FRAC[s]
    if s in NUMW:
        return str(NUMW[s])
    m = re.fullmatch('(\\w+)[- ](\\w+)', s)
    if m and m.group(1) in NUMW and (m.group(2) in NUMW):
        return str(NUMW[m.group(1)] + NUMW[m.group(2)])
    return s
CONV = {'小寫': lambda x: x.lower(), '單數': 單數, '數': 數, '去冠詞': lambda x: ART.sub('', x.strip())}
SPLIT_RE = re.compile('(?<=[.?!])\\s+(?=[A-Z0-9$\\"\'(])')

def sentences(q):
    q = re.sub('\\s+', ' ', q.strip())
    out = [s.strip() for s in SPLIT_RE.split(q) if s.strip()]
    merged = []
    for s in out:
        if merged and re.search('\\b(Mr|Mrs|Ms|Dr|St|Jr|Sr|vs|etc)\\.$', merged[-1]):
            merged[-1] += ' ' + s
        else:
            merged.append(s)
    return merged

def fill(tpl, m):

    def rep(mm):
        name, *cv = mm.group(1).split('|')
        v = m.group(name) if name in m.groupdict() else None
        if v is None:
            raise KeyError(name)
        v = re.sub('\\s+', ' ', v.strip())
        for c in cv:
            v = CONV[c](v)
        return v
    return re.sub('\\{([^{}]+)\\}', rep, tpl)

def 產卡(rules, q, sents=None):
    sents = sents or sentences(q)
    qn = max((i for i, s in enumerate(sents, 1) if '?' in s), default=len(sents))
    out = []
    for n, s in enumerate(sents, 1):
        kind = 'question' if n == qn else 'fact'
        for r in rules:
            if r.get('句型', 'fact') != kind:
                continue
            m = re.search(r['樣式'], s, re.I)
            if not m:
                continue
            try:
                for t in r['輸出']:
                    line = fill(t, m).strip()
                    out.append([n, line if line.endswith('.') else line + '.'])
            except KeyError:
                continue
            if not r.get('全部'):
                break
    return out
