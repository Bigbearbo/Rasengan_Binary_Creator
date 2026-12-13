# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
MOD = Path('__internal__/語法模組')
sys.path.insert(0, str(MOD / '資訊句'))
import 混合入口_守門 as G
import 填表讀題 as T
items = {x['id']: x for x in json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))}
out = {}
for pid in sys.argv[3:]:
    q = items[pid]['q']
    mods = G._載入(None)
    pipeline = mods[0]
    with G._換入():
        dec = pipeline.translate(q, domain='gsm')
    st = dec.get('state_table') or {}
    t = T.出表(q)
    out[pid] = {'q': q, 'W109': {'grammar': dec.get('grammar'), 'facts': st.get('facts'), 'query': st.get('query'), 'plan': dec.get('program_plan'), '其他鍵': sorted(dec)[:30], '拒因': {k: dec.get(k) for k in ('status', 'reason', 'refusal', 'abstain', 'error') if k in dec}}, '填表出表': {'子句': t['子句'], 'Q': t['Q'], '數字': t['數字'], '候選': t['候選']}}
Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print('ok')
