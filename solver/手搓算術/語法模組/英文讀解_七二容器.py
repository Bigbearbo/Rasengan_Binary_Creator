# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_靜 = '(?:contains|contained|contain|holds|held|hold|has|had|have|stores|stored|keeps|kept|carries|carried)'
_事件 = re.compile('\\b(?:gave|give|gives|moved?|moves|put|puts|took|takes|take|added|adds|add|removed?|removes|more|fewer|less|than|then|now|left|after|before|later|each|every|per|times|twice|half|transfer\\w*|shifted|placed|dropped|lost|sold|bought|ate|used|remain\\w*|rest|if|but)\\b|%|\\$', re.I)
_多 = re.compile('\\b(?:both|all|total|combined|altogether|together|and|or|each|every|other|two|three|four|those|these)\\b', re.I)
_冠 = re.compile('^(?:the|a|an)\\s+', re.I)

def 開():
    return os.environ.get('英文讀解_七二容器', '1') != '0' and '--不要讀解_七二容器' not in sys.argv

def _單(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|xes|sses)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 2):
        return w[:-1]
    return w

def _容(s):
    s = _冠.sub('', s.strip()).strip()
    ws = s.split()
    if not ws or len(ws) > 4:
        return None
    if not re.fullmatch('(?:[A-Za-z][a-z\\-]*|[A-Z]|\\d+)(?: (?:[A-Za-z][a-z\\-]*|[A-Z]|\\d+))*', s):
        return None
    out = [w.lower() for w in ws]
    for i in range(len(out) - 1, -1, -1):
        if not re.fullmatch('[a-z]|\\d+', out[i]):
            out[i] = _單(out[i])
            break
    return ' '.join(out)

def _問(問):
    if _多.search(問) or re.search('\\bin all\\b|\\bin total\\b', 問, re.I):
        return None
    m = re.match('(?i)^how many (?P<x>[a-z\\-]+) (?:are|is|were|was) (?:there )?(?:in|on|inside) (?P<c>[A-Za-z0-9 \\-]+?)\\s*\\?$', 問.strip())
    if not m:
        m = re.match('(?i)^how many (?P<x>[a-z\\-]+) (?:does|did|do) (?P<c>[A-Za-z0-9 \\-]+?) (?:contain|hold|have|store|keep|carry)\\s*\\?$', 問.strip())
    if not m:
        return None
    c = _容(m.group('c'))
    if not c:
        return None
    return (c, _單(m.group('x')))

def _綁(本):
    out = []
    for s in _句成.切句(本.strip(), '舊無問號'):
        s = s.strip().rstrip('.!')
        if not s:
            continue
        數們 = re.findall('\\b\\d+\\b', s)
        if not 數們:
            continue
        if len(數們) != 1:
            return None
        m = re.match('^(?P<c>(?:[Tt]he |[Aa] |[Aa]n )?[A-Za-z][A-Za-z0-9 \\-]*?) ' + _靜 + ' (?P<n>\\d+) (?:[a-z\\-]+ )?(?P<x>[a-z\\-]+)$', s)
        if m:
            c = _容(m.group('c'))
        else:
            m = re.match('^(?:There (?:are|is|were|was) )?(?P<n>\\d+) (?:[a-z\\-]+ )?(?P<x>[a-z\\-]+) (?:are |is |were |was )?(?:in|on|inside) (?P<c>[A-Za-z0-9 \\-]+)$', s)
            c = _容(m.group('c')) if m else None
        if not m or not c:
            return None
        out.append((c, _單(m.group('x')), Fraction(m.group('n'))))
    return out

def 期望(q):
    q = q.strip()
    k = q.rfind('?')
    if k < 0:
        return None
    j = max(q.rfind('. ', 0, k), q.rfind('! ', 0, k))
    if j < 0:
        return None
    本, 問 = (q[:j + 1], q[j + 2:k + 1])
    if _事件.search(本) or _事件.search(問):
        return None
    pq = _問(問)
    if not pq:
        return None
    c, x = pq
    綁 = _綁(本)
    if not 綁 or len({b[0] for b in 綁}) < 2 or c not in {b[0] for b in 綁}:
        return None
    值 = sum((b[2] for b in 綁 if b[0] == c and b[1] == x), Fraction(0))
    return (c, x, 值)

def 適用(q):
    return bool(re.search('(?i)\\bhow many [a-z\\-]+ (?:are|is|were|was|does|did|do)\\b', q))

def 守(q, r):
    if not 開() or r.get('status') != 'ok' or (not 適用(q)):
        return r
    try:
        e = 期望(q)
    except Exception:
        return r
    if e is None:
        return r
    c, x, 值 = e
    try:
        ok = Fraction(str(r.get('value'))) == 值
    except (ValueError, ZeroDivisionError):
        ok = False
    if ok:
        return r
    return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': f"容器所求範圍（讀英文七二：問句只問 {c} 的 {x}，題身綁到 {c} 的是 {值}，原答 {r.get('value')} 混入別的容器）", '過程': list(r.get('過程') or []) + [f"（讀英文七二 容器守門：所求＝{c} × {x}；原答 {r.get('value')} ≠ {值} → 拒）"]}
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 英文讀解 as Y
    print(Y.解(sys.argv[1]))
