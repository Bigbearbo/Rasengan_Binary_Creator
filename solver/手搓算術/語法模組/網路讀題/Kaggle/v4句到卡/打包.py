# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
D = HERE / '資料'
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

def rd(n):
    return [json.loads(x) for x in (D / f'{n}.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
with open(out / 'train.jsonl', 'w', encoding='utf-8') as f:
    for r in rd('train'):
        f.write(json.dumps({'prompt': r['prompt'], 'completion': r['completion']}, ensure_ascii=False) + '\n')
n = 0
with open(out / 'eval.jsonl', 'w', encoding='utf-8') as f:
    for s in ('dev', 'v2', 'var'):
        for r in rd(s):
            f.write(json.dumps({'set': s, 'pid': r['pid'], 'n': r['n'], 'kind': r.get('kind', ''), 'prompt': r['prompt']}, ensure_ascii=False) + '\n')
            n += 1
(out / 'dataset-metadata.json').write_text(json.dumps({'title': 'reader354-card4', 'id': 'linhuijang/reader354-card4', 'licenses': [{'name': 'other'}]}, indent=1), encoding='utf-8')
print('eval', n)
