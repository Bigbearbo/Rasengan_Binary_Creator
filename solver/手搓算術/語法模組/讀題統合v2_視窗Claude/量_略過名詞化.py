# -*- coding: utf-8 -*-
import sys, json, collections, os
sys.dont_write_bytecode = True
G = os.path.expanduser('~/mnt/Agent共用/專案/手搓算術/語法模組')
sys.path[:0] = [G, '/tmp/g1w/nz']
import 略過名詞化 as Z, 場景句 as S
S.價格並列強制 = False
P = json.load(open('/tmp/g1w/probs.json'))
tot = num = fold = 0
before = after = 0
newread = []
kinds = collections.Counter()
變壞 = []
for d in P:
    for s in d['sentences']:
        if s.strip().endswith('?'):
            continue
        tot += 1
        try:
            a = S.讀(s, d['question'])
        except Exception as e:
            a = None
        k, tags = Z.摺(s)
        if tags:
            fold += 1
            for t, _ in tags:
                kinds[t] += 1
        try:
            b = S.讀(k, d['question']) if tags else a
        except Exception:
            b = None
        if a is not None:
            before += 1
        if b is not None:
            after += 1
        if a is None and b:
            newread.append((d['id'], s, k, tags, b))
        if a is not None and b is None:
            變壞.append((d['id'], s, k))
        if a not in (None, []) and b not in (None, []) and (a != b):
            變壞.append((d['id'], s, k, a, b))
print('敘述句', tot, '可摺', fold, dict(kinds))
print('場景句讀出 前', before, '後', after, '新讀出(含事實)', len(newread), '變壞/變', len(變壞))
import random
random.seed(1)
for x in random.sample(newread, min(8, len(newread))):
    print(x)
print('--變')
[print(x) for x in 變壞[:6]]
json.dump({'敘述句': tot, '可摺': fold, '類': dict(kinds), '前': before, '後': after, '新讀出': newread, '變': 變壞}, open('/tmp/g1w/nz/result_略過名詞化_3120.json', 'w'), ensure_ascii=False, indent=1)
