# -*- coding: utf-8 -*-
import json, re, sys, glob
from pathlib import Path
這裡 = Path(__file__).parent
sys.path.insert(0, str(這裡.parent / '資訊句'))
from 範圍守門 import 可用
官方 = (這裡.parent / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl').read_text(encoding='utf-8').splitlines()
已 = set()
for f in [這裡 / '正版卡_共用.jsonl', 這裡 / '卡標記.jsonl', *map(Path, glob.glob(str(這裡 / '批次*_寫手A.jsonl')))]:
    if f.exists():
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                已.add(json.loads(l)['題號'])

def 切句(q):
    q = re.sub('\\s+', ' ', q.strip())
    q = re.sub('\\b(Mr|Mrs|Ms|Dr)\\.', '\\1<DOT>', q)
    q = re.sub('\\b(sq|ft|in|oz|lb|lbs|St|vs|etc)\\.(?=\\s+[a-z0-9])', '\\1<DOT>', q)
    q = re.sub('\\bsq\\. ft\\.', 'sq<DOT> ft<DOT>', q)
    s = re.split('(?<=[.?!])\\s+(?=[A-Z0-9\\"$])', q)
    return [x.replace('<DOT>', '.').strip() for x in s if x.strip()]
出 = []
for n in range(2841, 2991):
    pid = f'train-{n}'
    q = json.loads(官方[n])['question']
    if pid in 已 or not 可用(pid, q):
        continue
    出.append({'題號': pid, 'sentences': 切句(q), 'question': q})
    if len(出) == 60:
        break
with (這裡 / '批次20_題目.jsonl').open('w', encoding='utf-8') as f:
    for r in 出:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(出), 出[0]['題號'], 出[-1]['題號'])
