# -*- coding: utf-8 -*-
import json, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
INFO = Path('__internal__/資訊句')
sys.path.insert(0, str(INFO))
import 混合入口_守門 as G
items = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
out = {}
t0 = time.time()
for x in items:
    r = G.規則先答(x['q'])
    v = r.get('value')

    def j(val):
        if val is None:
            return '拒'
        try:
            return '對' if Fraction(str(val)) == Fraction(str(x['標答'])) else '錯'
        except Exception:
            return '錯'
    out[x['id']] = {'證書': r.get('證書'), '通過': r['通過'], 'value': v, '判_證書過才答': j(v) if r['通過'] else '拒', '判_不看證書': j(v), '存檔標答判': j(v) if x.get('修正') else None, '理由': r.get('理由'), '語法': r.get('語法')}
    print(x['id'], out[x['id']]['判_證書過才答'], out[x['id']]['判_不看證書'], r.get('證書'), v, flush=True)
Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print('秒', round(time.time() - t0), G.規則版本())
