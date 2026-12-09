# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
from fractions import Fraction
import 補丁, 造表2 as Z2
全 = [json.loads(l) for l in open(os.environ['語法模組'] + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
for k in [282, 750, 834, 1061, 1968, 2483, 3975, 4096, 4284, 5638, 6165, 6691, 7233, 7336]:
    d = 全[k]
    q = re.sub('\\s+', ' ', d['question']).strip()
    g = d['answer'].split('####')[-1].strip().replace(',', '')
    v, t = Z2.解(q)
    print(k, '標', g, '答', v, '|', '' if v is None else ' ; '.join((L for L in t.splitlines() if not L.startswith('名')))[:330])
