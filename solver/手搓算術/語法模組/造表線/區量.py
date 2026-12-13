# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 分區
出 = '區量.jsonl'
R = [json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip()]
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for d in R:
    if d['題號'] in 做過:
        continue
    if time.time() - t0 > 150:
        break
    r = 分區.判(re.sub('\\s+', ' ', d['題目']).strip())
    f.write(json.dumps({'題號': d['題號'], **r}, ensure_ascii=False) + '\n')
f.close()
print(len(open(出).readlines()), '/', len(R))
