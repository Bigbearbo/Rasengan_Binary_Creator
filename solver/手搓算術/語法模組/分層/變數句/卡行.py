# -*- coding: utf-8 -*-
import re
數式 = re.compile('^-?\\$?\\d[\\d,]*(\\.\\d+)?(/\\d+)?%?$|^-?\\d*\\.\\d+$')

def _切(s):
    out, d, cur, q = ([], 0, [], False)
    for ch in s:
        if ch == '"':
            q = not q
        if not q and ch in '([':
            d += 1
        elif not q and ch in ')]':
            d -= 1
        if ch == ',' and d == 0 and (not q):
            out.append(''.join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append(''.join(cur))
    return [x.strip() for x in out]

def 樹(s):
    s = s.strip()
    if s.startswith('[') and s.endswith(']'):
        inner = s[1:-1].strip()
        return {'列': [樹(x) for x in _切(inner)] if inner else []}
    m = re.match('^([^\\W\\d][\\w\\- ]*?)\\((.*)\\)$', s, re.S)
    if m and _平衡(m.group(2)):
        inner = m.group(2).strip()
        return {'謂': m.group(1), '參': [樹(x) for x in _切(inner)] if inner else []}
    return s

def _平衡(s):
    d = 0
    for ch in s:
        if ch in '([':
            d += 1
        elif ch in ')]':
            d -= 1
            if d < 0:
                return False
    return d == 0

def 剖(line):
    s = line.strip()
    標 = None
    m = re.search('\\s*(#常識|#\\s*\\d+|常識)\\s*$', s)
    if m:
        標 = m.group(1).replace(' ', '')
        if 標 == '常識':
            標 = '#常識'
        s = s[:m.start()].rstrip()
    引 = None
    m = re.search('\\.?\\s*"(.*)"\\s*\\.?\\s*$', s, re.S)
    if m and _平衡(s[:m.start()]):
        引 = m.group(1)
        s = s[:m.start()].rstrip()
    m = re.search('\\s*出處（無）\\s*$', s)
    if m:
        s = s[:m.start()]
    s = s.rstrip('. ').strip()
    t = 樹(s)
    if not isinstance(t, dict) or '謂' not in t:
        return None
    return {'謂': t['謂'], '參': t['參'], '引': 引, '標': 標}

def 字(t):
    if isinstance(t, str):
        return t
    if '列' in t:
        return '[' + ', '.join((字(x) for x in t['列'])) + ']'
    return f"{t['謂']}(" + ', '.join((字(x) for x in t['參'])) + ')'

def 正規(t):
    if isinstance(t, str):
        return re.sub('\\s+', ' ', t.strip().lower())
    if '列' in t:
        return {'列': [正規(x) for x in t['列']]}
    參 = [正規(x) for x in t['參']]
    while 參 and 參[-1] in ('-', '—', ''):
        參.pop()
    return {'謂': t['謂'].lower(), '參': 參}

def 行字(d):
    return 字({'謂': d['謂'], '參': d['參']})

def 是值(t):
    if isinstance(t, str):
        return t == '?' or bool(數式.match(t.strip()))
    if '列' in t:
        return all((是值(x) for x in t['列'])) and bool(t['列'])
    return True
