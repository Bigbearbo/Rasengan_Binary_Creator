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
SRC = C.資訊句 / '填表讀題' / 'result_G1影子_改寫.json'
D = HERE / '改寫'
UP = D / '上傳'
SLUG = 'linhuijang/reader354-rewrite'

def main():
    UP.mkdir(parents=True, exist_ok=True)
    z = json.loads(SRC.read_text(encoding='utf-8'))['逐題']
    題, rows = ({}, [])
    for pid, v in z.items():
        if not C.可用(pid.split('-v')[0]):
            raise SystemExit(f'範圍守門擋下 {pid}')
        for i, r in enumerate(v.get('改寫') or [], 1):
            key = f'{pid}-r{i}'
            sents = C.sentences(r['題'])
            題[key] = {'原題': pid, 'q': r['題'], '句': sents, '新標答': r['新標答'], '算式': r.get('算式')}
            for n in range(1, len(sents) + 1):
                rows.append({'set': '改寫68', 'key': key, 'n': n, 'prompt': 指令 + C.輸入(sents, n) + '\nInfo:'})
    (D / '改寫題.json').write_text(json.dumps(題, ensure_ascii=False, indent=1), encoding='utf-8')
    (UP / 'eval_rewrite.jsonl').write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in rows)), encoding='utf-8')
    for f in ('adapter_config.json', 'adapter_model.safetensors'):
        shutil.copyfile(HERE / '輸出' / 'adapter' / f, UP / f)
    meta = {'title': 'reader354-rewrite', 'id': SLUG, 'isPrivate': True, 'licenses': [{'name': 'other'}], 'description': 'Private. #354 rewrite exam inputs (no answers) + v1 LoRA adapter (Qwen2.5-0.5B).'}
    (UP / 'dataset-metadata.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(題), '題', len(rows), '句')
if __name__ == '__main__':
    main()
