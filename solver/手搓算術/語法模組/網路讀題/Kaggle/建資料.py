# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import shutil
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'LoRA'))
import 共用 as C
from 匯出資料 import 指令
D = HERE / '資料'
SLUG = 'linhuijang/reader354-mix'

def main():
    D.mkdir(exist_ok=True)
    for sp in ('train', 'val'):
        shutil.copyfile(C.HERE / 'LoRA' / f'資料_混_{sp}.jsonl', D / f'{sp}.jsonl')
    rt = json.loads((C.HERE / '真題配對.json').read_text(encoding='utf-8'))['題']
    ext = json.loads((C.HERE / '外部167.json').read_text(encoding='utf-8'))
    gen = json.loads((C.HERE / '產題.json').read_text(encoding='utf-8'))['題']
    sets = {'真題test切': [(pid, d['句']) for pid, d in rt.items() if d['切'] == 'test'], '外部167': [(k, v['句']) for k, v in ext.items()], '產題test': [(t['id'], t['句']) for t in gen if t['切'] == 'test'][:150]}
    rows = []
    for name, probs in sets.items():
        for key, sents in probs:
            assert key.startswith(('train-', 'gen-')), key
            for n in range(1, len(sents) + 1):
                rows.append({'set': name, 'key': key, 'n': n, 'prompt': 指令 + C.輸入(sents, n) + '\nInfo:'})
    (D / 'eval.jsonl').write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in rows)), encoding='utf-8')
    meta = {'title': 'reader354-mix', 'id': SLUG, 'isPrivate': True, 'licenses': [{'name': 'other'}], 'description': 'Private. GSM8K train-derived sentence -> info-sentence pairs (#354).'}
    (D / 'dataset-metadata.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    print({f.name: f.stat().st_size for f in D.iterdir()}, len(rows))
if __name__ == '__main__':
    main()
