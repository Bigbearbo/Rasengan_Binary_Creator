# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開():
    return os.environ.get('英文讀解_五九每份', '1') != '0' and '--不要讀解_五九每份' not in sys.argv
_數詞 = 'two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
_數 = '(?:\\d+|' + '|'.join(_數詞) + ')'
_給動 = {'give', 'hand', 'send', 'pay', 'lend', 'serve', 'feed', 'mail', 'offer', 'deliver', 'assign'}
_為動 = {'buy', 'get', 'bring', 'make', 'pack', 'bake', 'cook', 'prepare', 'order', 'pick', 'knit', 'sew', 'draw', 'write', 'save', 'keep', 'set', 'put'}
_原形 = {'bought': 'buy', 'gave': 'give', 'got': 'get', 'brought': 'bring', 'made': 'make', 'sent': 'send', 'paid': 'pay', 'lent': 'lend', 'fed': 'feed', 'kept': 'keep', 'wrote': 'write', 'drew': 'draw', 'sewed': 'sew', 'knitted': 'knit'}
_動 = '(?P<v>[a-z]+)'
_每 = re.compile('\\b' + _動 + ' them (?P<n>' + _數 + "|an?) (?P<x>[a-z][a-z' -]*?) each\\b", re.I)
_群 = re.compile('\\b(?:for|to) (?:his|her|their|the|my|our|its) (?:own )?(?:[a-z]+ )?(?P<m>' + _數 + ') (?P<y>[a-z]+s|[a-z]*children|people|[a-z]*men|geese|mice|feet|teeth)\\b', re.I)
_不規 = {'children': 'child', 'people': 'person', 'men': 'man', 'women': 'woman', 'geese': 'goose', 'mice': 'mouse', 'feet': 'foot', 'teeth': 'tooth'}

def _單(y):
    y = y.lower()
    for 複, 單 in _不規.items():
        if y.endswith(複):
            return y[:len(y) - len(複)] + 單
    if y.endswith('ies') and len(y) > 4:
        return y[:-3] + 'y'
    if re.search('(?:ss|x|ch|sh)es$', y):
        return y[:-2]
    return y[:-1] if y.endswith('s') else y

def _原(v):
    v = v.lower()
    if v in _原形:
        return v
    for 尾, 補 in (('ies', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ed', 'e')):
        if v.endswith(尾):
            b = v[:-len(尾)] + 補
            if b in _給動 | _為動:
                return b
    return v

def 改寫(q):
    m = _每.search(q)
    if not m:
        return (q, [])
    前 = q[:m.start()]
    群 = list(_群.finditer(前))
    if len(群) != 1:
        return (q, [])
    if re.search('\\band (?:' + _數 + ') [a-z]+s\\b', 前[群[0].end():群[0].end() + 40], re.I):
        return (q, [])
    v = m.group('v')
    v0 = _原形.get(v.lower()) or _原(v)
    if v0 in _給動:
        介 = 'to'
    elif v0 in _為動:
        介 = 'for'
    else:
        return (q, [])
    y = _單(群[0].group('y'))
    新 = f"{v} {m.group('n')} {m.group('x')} {介} each {y}"
    q2 = q[:m.start()] + 新 + q[m.end():]
    q2 = re.sub('(?:(?<=^)|(?<=[.!?] ))If (?P<s>[^,?]*?\\beach ' + re.escape(y) + '\\b[^,?]*), (?P<q>(?:how|what)\\b[^?]*\\?)', lambda k: k.group('s')[:1].upper() + k.group('s')[1:] + '. ' + k.group('q')[:1].upper() + k.group('q')[1:], q2)
    return (q2, [f'them … each → {介} each {y}'])

def _乾淨(r):
    return r.get('status') == 'ok' and (not r.get('推測')) and (r.get('value') is not None) and (Fraction(str(r['value'])) > 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r.get('過程', ()))))

def 解(q, 讀):
    q2, 用 = 改寫(q)
    if not 用 or q2 == q:
        return None
    r = 讀(q2)
    if _乾淨(r):
        return dict(r, 過程=list(r['過程']) + [f"（讀英文五九 每份回指：{'、'.join(用)}｜{q2[-200:]}）"])
    return None
if __name__ == '__main__':
    sys.path.insert(0, _HERE)
    import 英文讀解 as ER
    for q in sys.argv[1:]:
        if q.startswith('--'):
            continue
        print('改寫：', 改寫(q))
        r = 解(q, ER.解)
        print('答：', r and r['value'])
