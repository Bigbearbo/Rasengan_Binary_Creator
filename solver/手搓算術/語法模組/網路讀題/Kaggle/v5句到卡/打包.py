# -*- coding: utf-8 -*-
import json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
D, D4 = (HERE / '資料', HERE.parent / 'v4句到卡' / '資料')
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]
shutil.copy(D / 'train.jsonl', out / 'train.jsonl')
shutil.copy(D / 'neg.jsonl', out / 'neg.jsonl')
n = 0
with open(out / 'eval.jsonl', 'w', encoding='utf-8') as f:
    for s, p in (('dev', D4 / 'dev.jsonl'), ('v2', D4 / 'v2.jsonl'), ('var', D4 / 'var.jsonl'), ('var10', D / 'var10.jsonl')):
        for r in rd(p):
            f.write(json.dumps({'set': s, 'pid': r['pid'], 'n': r['n'], 'kind': r.get('kind', ''), 'prompt': r['prompt']}, ensure_ascii=False) + '\n')
            n += 1
(out / 'dataset-metadata.json').write_text(json.dumps({'title': 'reader354-card5', 'id': 'linhuijang/reader354-card5', 'licenses': [{'name': 'other'}]}, indent=1), encoding='utf-8')
print('eval', n)
