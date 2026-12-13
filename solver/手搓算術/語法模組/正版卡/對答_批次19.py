# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
這裡 = Path(__file__).parent
sys.path.insert(0, str(這裡))
from 寫卡_批次19 import 自算
官方 = (這裡.parent / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl').read_text(encoding='utf-8').splitlines()
檔 = 這裡 / '批次19_寫手A.jsonl'
rs = [json.loads(l) for l in 檔.read_text(encoding='utf-8').splitlines() if l.strip()]
一致, 不同 = (0, [])
for r in rs:
    n = int(r['題號'].split('-')[1])
    標 = float(json.loads(官方[n])['answer'].split('####')[-1].strip().replace(',', ''))
    if abs(標 - 自算[r['題號']]) < 1e-06:
        一致 += 1
    else:
        不同.append((r['題號'], 自算[r['題號']], 標))
        r['備註'] = (r['備註'] + '；' if r['備註'] else '') + '標答不同'
with 檔.open('w', encoding='utf-8') as f:
    for r in rs:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('一致', 一致, '不同', len(不同), 不同)
