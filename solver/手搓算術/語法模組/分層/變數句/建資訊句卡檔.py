# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from 量圓回 import 開發
import 資訊句入口 as E
import 假設情境 as _假
for _k, _新 in _假.載入().items():
    if _k in 開發:
        開發[_k] = dict(開發[_k], 卡=list(_新))
出 = HERE / '結果'
句檔, 卡檔 = (出 / '開發_資訊句.jsonl', 出 / '讀回卡_資訊句入口.jsonl')
with open(句檔, 'w', encoding='utf-8') as f:
    for k, x in 開發.items():
        f.write(json.dumps({'題號': k, '資訊句': E.卡轉資訊句(x['卡'])}, ensure_ascii=False) + '\n')
with open(卡檔, 'w', encoding='utf-8') as f:
    for l in 句檔.read_text(encoding='utf-8').splitlines():
        d = json.loads(l)
        f.write(json.dumps({'題號': d['題號'], '卡': E.資訊句轉卡(d['資訊句'])}, ensure_ascii=False) + '\n')
print(dict(E.計), 句檔.name, 卡檔.name)
