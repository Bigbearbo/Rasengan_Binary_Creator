# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, '__internal__/資訊句')
import 混合入口_守門 as G
items = {x['id']: x for x in json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))}
for pid in sys.argv[2:]:
    q = items[pid]['q']
    pipeline = G._載入(None)[0]
    with G._換入():
        dec = pipeline.translate(q, domain='gsm')
    st = dec['state_table']
    spans = [G.anchor(q, r) for r in [*st['facts'], st['query']]]
    print(pid, [q[a:b] for a, b in G.unrepresented(q, 0, len(q), spans)])
