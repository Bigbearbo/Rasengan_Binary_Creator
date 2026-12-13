# -*- coding: utf-8 -*-
import sys, json, time
from collections import Counter
sys.path.insert(0, '__internal__/網路讀題')
import 共用 as C
C.env()
import v7守門 as V
KD = C.HERE / 'Kaggle'
ext = json.loads((C.HERE / '外部167.json').read_text(encoding='utf-8'))
gen = {t['id']: t for t in json.loads((C.HERE / '產題.json').read_text(encoding='utf-8'))['題']}
rt = json.loads((C.HERE / '真題配對.json').read_text(encoding='utf-8'))['題']
sub = sys.argv[2] if len(sys.argv) > 2 else None
files = {'v1': '結果_kaggle_v1_05B.json', 'v2': '結果_kaggle_v2_15B.json', 'v3': '結果_kaggle_v3_05B混v1.json'}
out = {}
reads = {}
for tag, fn in files.items():
    per = json.loads((KD / fn).read_text(encoding='utf-8'))['逐題']
    for k, v in per.items():
        st, key = k.split('|', 1)
        sents = ext[key]['句'] if st == '外部167' else gen[key]['句'] if st == '產題test' else rt[key]['句']
        reads[tag, k] = (st, key, sents, [(n, b) for n, g in v['讀'] for b in C.拆行(g)], v['判一讀'])
res = {}
t0 = time.time()
for on in (False, True):
    V.強制 = on
    if sub:
        for s in V.子規則:
            V.子規則[s] = s == sub
    for kk, (st, key, sents, lines, j0) in reads.items():
        res[kk, on] = C.評(sents, lines)
print('評', round(time.time() - t0), '秒', file=sys.stderr)
G = C.gold()

def gold_of(st, key):
    if st == '外部167':
        e = ext[key]
        return e['標答'] if e['批'] == '變形' else G[key]
    return gen[key]['答'] if st == '產題test' else G[key]
summ = {}
rows = []
for kk, (st, key, sents, lines, j0) in reads.items():
    tag, k = kk
    g = gold_of(st, key)
    a, b = (res[kk, False], res[kk, True])
    ja, jb = (C.judge(a[0], a[1], g), C.judge(b[0], b[1], g))
    c = summ.setdefault(tag, {'前': Counter(), '後': Counter(), '重現不符': 0})
    c['前'][ja] += 1
    c['後'][jb] += 1
    if ja != j0:
        c['重現不符'] += 1
    if ja != jb:
        rows.append({'版': tag, '題': k, '前': ja, '後': jb, '前值': a[1], '標答': g, '拒因': b[2], '句': sents, '讀': [f'#{n}: {x}' for n, x in lines]})
for tag, c in summ.items():
    print(tag, '前', dict(c['前']), '後', dict(c['後']), '重現不符', c['重現不符'])
for r in rows:
    print(r['版'], r['題'], r['前'], '→', r['後'], r['前值'], '標', r['標答'], '|', r['拒因'])
json.dump({'摘要': {t: {'前': dict(c['前']), '後': dict(c['後']), '重現不符': c['重現不符']} for t, c in summ.items()}, '變化': rows}, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
