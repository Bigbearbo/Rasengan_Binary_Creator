# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import 逐句多路 as M
import 共用前處理 as P
items = {x['id']: x for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))}
out = {}
for k in ('train-575', 'train-575#r1', 'train-575#r2'):
    x = items[k]
    r = M.讀(x['q'])
    keep = M._sing
    M._sing = lambda w: ' '.join((P.原形(t) for t in str(w).lower().split()))
    r2 = M.讀(x['q'])
    M._sing = keep
    out[k] = {'q': x['q'], '標答': x['標答'], '多路': r, 'serve對照': {kk: r2[kk] for kk in ('status', 'value', '拒因', 'lines')}}
    print(k, r['status'], r['value'], r['拒因'], '| serve:', r2['status'], r2['value'], r2['拒因'])
(HERE / 'result_575例.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
