# -*- coding: utf-8 -*-
import sys, re
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parents[2]
for p in (G, G / '資訊句', G / '句法讀題', G / '吸收讀題'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 構式讀題 as K

def 讀(問句):
    try:
        ask, 種, 前, 骨 = K.read_question([問句], 1, [])
    except Exception:
        return None
    if not ask:
        return None
    m = re.match('(have|quantity|each|differ|shortfall|partof|age)\\((.*)\\)$', ask.strip())
    if not m:
        return None
    名, 內 = (m.group(1), m.group(2))
    if 名 == 'have':
        a = [x.strip() for x in 內.split(',')]
        if len(a) >= 4:
            return (a[0], a[1], a[3])
    if 名 == 'quantity':
        mm = re.match('\\?, ([^,]+),', 內)
        return ('-', mm.group(1).strip(), '-') if mm else None
    if 名 == 'shortfall':
        a = [x.strip() for x in 內.split(',')]
        return (a[0], a[1], 'now')
    if 名 == 'differ':
        a = [x.strip() for x in 內.split(',')]
        return (a[0], a[2], '-') if len(a) >= 3 else None
    if 名 == 'each':
        a = [x.strip() for x in 內.split(',')]
        return ('-', a[1], '-') if len(a) >= 2 else None
    if 名 == 'partof':
        mm = re.match('\\?, \\[.*\\], (.+)$', 內)
        return ('-', mm.group(1).strip(), 'total') if mm else None
    return None
