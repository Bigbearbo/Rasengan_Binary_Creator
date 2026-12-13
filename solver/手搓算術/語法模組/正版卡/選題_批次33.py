# -*- coding: utf-8 -*-
import json, re, random, glob
import sys
from pathlib import Path
這裡 = Path(__file__).parent
sys.path.insert(0, str(這裡.parent / '資訊句'))
from 範圍守門 import 可用
官方 = (這裡.parent / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl').read_text(encoding='utf-8').splitlines()
已 = set()
for f in [這裡 / '正版卡_共用.jsonl', 這裡 / '卡標記.jsonl', *map(Path, glob.glob(str(這裡 / '批次*_寫手A.jsonl'))), *map(Path, glob.glob(str(這裡 / '批次*_題目.jsonl')))]:
    if f.exists() and f.name != '批次33_題目.jsonl':
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                已.add(json.loads(l)['題號'])

def 切句(q):
    q = re.sub('\\s+', ' ', q.strip())
    q = re.sub('\\b(Mr|Mrs|Ms|Dr)\\.', '\\1<DOT>', q)
    q = re.sub('\\b(sq|ft|oz|lb|lbs|in|yd|mi|hr|min)\\.(?=\\s)', '\\1<DOT>', q)
    s = re.split('(?<=[.?!])\\s+(?=[A-Z0-9\\"$])', q)
    return [x.replace('<DOT>', '.').strip() for x in s if x.strip()]
候 = []
for n in range(len(官方)):
    pid = f'train-{n}'
    q = json.loads(官方[n])['question']
    if pid in 已 or not 可用(pid, q):
        continue
    候.append(n)
選 = sorted(random.Random(33).sample(候, 100))
with (這裡 / '批次33_題目.jsonl').open('w', encoding='utf-8') as f:
    for n in 選:
        q = json.loads(官方[n])['question']
        f.write(json.dumps({'題號': f'train-{n}', 'sentences': 切句(q), 'question': q}, ensure_ascii=False) + '\n')
print('候選', len(候), '已用', len(已), '選', len(選), 選[:5])
