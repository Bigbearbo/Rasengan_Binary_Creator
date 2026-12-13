# -*- coding: utf-8 -*-
import sys, json, glob
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, '__internal__/自動放積木')
import 自動放積木 as A
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
A.CHECK = out / '驗收'
A.ISO = out / '隔離區'
A.G.load_brain('工作區')
for kv in sys.argv[2:]:
    k, v = kv.split('=')
    A.G.B._RULE_FORCE[k] = v == '1'
res = {}
for f in sorted(glob.glob('__internal__/*.json')):
    rec, card = A.intake(f)
    st = rec.get('統計') or {}
    res[Path(f).stem] = {'判': rec.get('判'), '放到': rec.get('放到'), '統計': st, '退件原因': rec.get('退件原因')}
    print(Path(f).stem, rec.get('判'), rec.get('放到'), json.dumps(st, ensure_ascii=False)[:200], str(rec.get('退件原因'))[:160], flush=True)
(out / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
