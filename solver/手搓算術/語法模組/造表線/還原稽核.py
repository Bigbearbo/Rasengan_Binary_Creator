# -*- coding: utf-8 -*-
import json, os, sys, re, random, collections
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
R = [json.loads(l) for l in open('句級結果.jsonl')]
c = collections.Counter()
樣 = []
題數 = 0
for r in R:
    q = re.sub('\\s+', ' ', 全[int(r['題號'].split('-')[1])]['question']).strip()
    Z.造(q)
    if Z.還原記:
        題數 += 1
    for 原, 新, 記 in Z.還原記:
        c[記[0]] += 1
        樣.append((記[0], (q[:max(0, q.find(記[1][:25]))][-110:] + ' ▶ ' if 記[0] == '主詞代名詞' and q.find(記[1][:25]) > 0 else '') + 原, 記[1], 記[2]))
print('有還原的題', 題數, '/', len(R), dict(c))
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
random.shuffle(樣)
只 = sys.argv[3] if len(sys.argv) > 3 else None
if 只:
    樣 = [x for x in 樣 if x[0].startswith(只)]
for 型, 原, 位, 補 in 樣[:int(sys.argv[2]) if len(sys.argv) > 2 else 50]:
    print(f'[{型}] {原[:120]}\n      {位} → ＋「{補}」')
