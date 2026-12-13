# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '資訊句' / '自動放積木'))
import 自動放積木 as A
d = json.loads((HERE / '全量差集_B15-速率單位出處.json').read_text(encoding='utf-8'))
want = {r['鍵'] for r in d['改變']}
A.G.load_brain('工作區')
B, P = (A.G.B, A.G.R.P if hasattr(A.G.R, 'P') else None)
import 解析
out = []
for s, p, se, rd in A.all_sources():
    k = f'{s}|{p}'
    if k not in want:
        continue
    hits = []
    for v, reply in rd:
        objs, _ = A.G.R.build(se, reply)
        text = ' '.join(dict.fromkeys((f.get('原文') for f in objs if f.get('原文') and f.get('出處') != '無')))
        for f in objs:
            u = B.rate_unit_unbound(f, text)
            if u:
                hits.append({'讀': v, '單位': u, '速率': f.get('參數'), '原文': f.get('原文')})
    out.append({'鍵': k, '擋': hits})
    print(k, json.dumps(hits, ensure_ascii=False)[:300])
(HERE / 'B15擋題檢視.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
