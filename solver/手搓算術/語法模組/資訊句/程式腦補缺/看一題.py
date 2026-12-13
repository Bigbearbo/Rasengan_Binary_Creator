# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import 卡重判 as K
B = K.setup()
for p in sys.argv[2:]:
    B.補缺強制[p] = True
P, gold = K.載入()
P = {d['id']: d for d in P}
for k in sys.argv[1].split(','):
    d = P[k]
    for v in ('A', 'B'):
        r0 = d['reads'].get(v)
        if not r0:
            continue
        objs = [K.S.R.解析.parse_one(l) for l in r0['lines']]
        r = B.solve(objs)
        print('==', k, v, '標', gold[k], '→', r['status'], r.get('value'), r.get('拒答原因'))
        for o in objs:
            print('    ', o.get('概念'), json.dumps(o.get('參數'), ensure_ascii=False)[:150])
        print('    方程', (r.get('方程') or [])[:8])
        print('    註記', r.get('註記'))
