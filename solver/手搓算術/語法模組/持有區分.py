# -*- coding: utf-8 -*-
import re
import 題文正規

def _網():
    import 關係網
    return 關係網

def 訂購中(q):
    if not re.search('\\bon (?:back)?order\\b', q, re.I):
        return None
    m = re.search('(?P<head>\\b[A-Z][a-z]+ (?:has|have|had) [^.?]*?) and (?P<item>\\d[\\d,]* [a-z]+(?: [a-z]+)? on (?:back)?order(?: [^.?]*?)?)(?P<end>[.])', q)
    if not m:
        return None
    if not re.search('\\b(?:now|with (?:him|her|them)|in (?:his|her|their) hands?|currently|right now|at the moment)\\b', q.split('.')[-1], re.I):
        return None
    N = _網()
    N.未實現加(m.group('item'), '未發生（訂購中，還沒到手）')
    新 = q[:m.start()] + m.group('head') + m.group('end') + ' ' + N.未實現標記 + 'block order.' + q[m.end():]
    N._塊['order'] = m.group('item')
    新 = re.sub("\\s*The [a-z]+ (?:won't|will not|do not|don't|did not|didn't) arrive[^.]*\\.", '', 新)
    return 新

def 借出(q):
    問 = q.strip().split('.')[-1]
    if not re.search('\\bown\\b|\\bborrowing\\b', 問, re.I):
        return None
    句們 = 題文正規.切句(q.strip(), '舊只句點')
    N = _網()
    拿 = [s for s in 句們 if re.search('\\b(?:lent|lends|lend|loaned|loans|loan)\\b \\d', s) and (not s.endswith('?'))]
    if not 拿:
        return None
    for s in 拿:
        N.未實現加(s, '不動帳（借出：所有權不變）')
    return N.留標記(q, set(拿))
