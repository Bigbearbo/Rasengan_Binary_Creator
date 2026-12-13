# -*- coding: utf-8 -*-
from functools import lru_cache
try:
    from 語形 import 還原 as _Y
    來源 = '語形\\還原.py'
except Exception:
    _Y = None
    來源 = '分層自己的小規則（語形 載不進來）'

def _舊(w):
    return w[:-3] + 'y' if w.endswith('ies') and len(w) > 4 else w[:-2] if w.endswith(('ches', 'shes', 'xes')) else w[:-1] if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3) else w

@lru_cache(maxsize=None)
def 單數(w):
    w = str(w).strip().lower()
    if not w.isalpha() or _Y is None:
        return _舊(w)
    try:
        名 = [x for x in _Y._候選(w) if x[0] == 'n']
    except Exception:
        return _舊(w)
    if not 名:
        return _舊(w) if w.endswith('s') else w
    短 = [x[1] for x in 名 if x[1] != w]
    return 短[0] if 短 else 名[0][1]

def 詞組單數(t):
    ws = str(t).strip().lower().split()
    if 'of' in ws[1:-1]:
        i = ws.index('of', 1)
        ws[i - 1] = 單數(ws[i - 1])
    return ' '.join(ws[:-1] + [單數(ws[-1])]) if ws else ''
