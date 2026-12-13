# -*- coding: utf-8 -*-
import re
import 所求 as _S

def _切(q):
    句 = [s.strip() for s in re.split('(?<=[.?!])\\s+(?=[A-Z\\"$\\d])', ' '.join(str(q).split())) if s.strip()]
    if len(句) < 1 or not 句[-1].endswith('?'):
        return (None, None)
    return (句[:-1], 句[-1])

def 條件拆(q):
    身, 問 = _切(q)
    if 問 is None:
        return None
    條們, 主 = _S.拆條件(問, 式='八七', 新=True)
    if not 條們 or not 主 or (not re.match('(?i)^(?:how|what)\\b', 主.strip())):
        return None
    新句 = []
    for c in 條們:
        c = c.strip().rstrip('?.,')
        if len(c.split()) < 3:
            return None
        新句.append(c[:1].upper() + c[1:] + '.')
    主 = 主.strip().rstrip('?.,') + '?'
    return ' '.join(身 + 新句 + [主[:1].upper() + 主[1:]])

def 正規問(q):
    身, 問 = _切(q)
    if 問 is None:
        return None
    p = _S.正規問(問, ' '.join(身))
    if not p:
        p2, _範, _提 = _S.正規化(問)
        p = p2 if p2 and p2.strip() != 問.strip() else None
    if not p:
        return None
    p = p.strip()
    if not p.endswith('?'):
        p += '?'
    return ' '.join(身 + [p[:1].upper() + p[1:]])
