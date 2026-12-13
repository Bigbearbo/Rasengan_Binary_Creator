# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import 卡重判 as K
B = K.setup()
P, gold = K.載入()
P = {d['id']: d for d in P}
for k in sys.argv[1].split(','):
    d = P[k]
    for v in ('A', 'B'):
        r0 = d['reads'].get(v)
        if not r0:
            continue
        objs = [K.S.R.解析.parse_one(l) for l in r0['lines']]
        qs = [i for i, s in enumerate(objs) if s.get('概念') == '問題']
        if len(qs) < 2:
            continue
        print('==', k, v, '標', gold[k])
        for keep in qs:
            sub = [s for i, s in enumerate(objs) if i not in qs or i == keep]
            r = B._solve_one(sub)
            q = objs[keep]['參數'][0]
            kind = q.get('概念') if isinstance(q, dict) else type(q).__name__
            print('   ', kind, r['status'], r.get('value'), str(r.get('拒答原因'))[:60])
