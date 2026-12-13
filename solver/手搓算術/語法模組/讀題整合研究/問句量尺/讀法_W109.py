# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parents[2]
for p in (G, G / '資訊句'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 混合入口_守門 as H

def 原回(問句):
    pl = H._載入(None)[0]
    with H._換入():
        return pl.translate(問句, domain='gsm')

def 讀(問句):
    try:
        d = 原回(問句)
    except Exception:
        return None
    st = d.get('state_table') or {}
    for f in st.get('facts') or []:
        if f.get('type') == 'query':
            ops = f.get('operands') or []
            if ops and isinstance(ops[0], (list, tuple)) and (len(ops[0]) >= 2):
                return (str(ops[0][0]), str(ops[0][1]), '-')
    return None

def 診斷(問句):
    try:
        d = 原回(問句)
    except Exception as e:
        return '例外:' + type(e).__name__
    st = d.get('state_table')
    if st:
        return '有 state_table'
    cl = (d.get('analysis') or {}).get('clauses') or []
    return '｜'.join(sorted({c.get('status', '?') for c in cl})) or '無子句'

def 讀問句規則(問句):
    import re
    try:
        H._載入(None)
        with H._換入():
            import direct_spiral as D
            import sentence_spans as SS
            s = re.sub('\\s+', ' ', 問句.lower()).strip().rstrip('?.! ')
            m = D.QUERY.fullmatch(s)
            if m:
                t = m['time']
                return (m['owner'], m['item'], 'left' if t == 'left' else 'start' if t in ('at first', 'initially', 'originally', 'at the start') else 'now')
            m = D.TOTAL.fullmatch(s)
            if m:
                return ('-', m['item'], 'total')
            try:
                o = D.stock_leaves.match_owned_total(SS.Span(s, 0))
                if o:
                    return (o[0], o[1], 'now')
            except Exception:
                pass
    except Exception:
        return None
    return None
