# -*- coding: utf-8 -*-
import json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
D, D5, D4 = (HERE / '資料', HERE.parent / 'v5句到卡' / '資料', HERE.parent / 'v4句到卡' / '資料')
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]
for f in ('train.jsonl', 'train_noSyn.jsonl'):
    with open(out / f, 'w', encoding='utf-8') as w:
        for r in rd(D / f):
            w.write(json.dumps({'prompt': r['prompt'], 'completion': r['completion']}, ensure_ascii=False) + '\n')
n = 0
with open(out / 'eval.jsonl', 'w', encoding='utf-8') as f:
    for s, p in (('dev', D4 / 'dev.jsonl'), ('v2', D4 / 'v2.jsonl'), ('var', D4 / 'var.jsonl'), ('var10', D5 / 'var10.jsonl'), ('syn', D / 'syn_eval.jsonl')):
        for r in rd(p):
            f.write(json.dumps({'set': s, 'pid': r['pid'], 'n': r['n'], 'kind': r.get('kind', ''), 'prompt': r['prompt']}, ensure_ascii=False) + '\n')
            n += 1
(out / 'dataset-metadata.json').write_text(json.dumps({'title': 'reader354-card6', 'id': 'linhuijang/reader354-card6', 'licenses': [{'name': 'other'}]}, indent=1), encoding='utf-8')
print('eval', n)
