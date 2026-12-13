# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
這裡 = Path(__file__).parent
sys.path.insert(0, str(這裡))
from 寫卡_批次24 import 卡表
官方 = (這裡.parent / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl').read_text(encoding='utf-8').splitlines()
檔 = 這裡 / '批次24_寫手A.jsonl'
rs = [json.loads(l) for l in 檔.read_text(encoding='utf-8').splitlines() if l.strip()]
一致 = 不一致 = 0
for r in rs:
    n = int(r['題號'].split('-')[1])
    標 = float(json.loads(官方[n])['answer'].split('####')[-1].strip().replace(',', ''))
    我 = 卡表[r['題號']][0]
    if abs(標 - 我) < 1e-06:
        一致 += 1
    else:
        不一致 += 1
        r['備註'] = (r['備註'] + '；' if r['備註'] else '') + f'標答不同（標答 {標:g}，卡算 {我:g}）'
        print(r['題號'], 標, 我)
檔.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in rs)), encoding='utf-8')
print('一致', 一致, '不一致', 不一致)
