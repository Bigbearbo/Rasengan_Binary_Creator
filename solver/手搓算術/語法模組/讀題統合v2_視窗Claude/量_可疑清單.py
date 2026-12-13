# -*- coding: utf-8 -*-
import sys, json, zipfile, collections
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 可疑清單 as K
z = zipfile.ZipFile(sys.argv[1])
P = [json.loads(l) for l in z.open('problems.jsonl')]
類 = collections.Counter()
題類 = collections.Counter()
分 = collections.Counter()
例 = {}
逐題 = {}
for d in P:
    if d['reads']['A']['status'] != 'refused':
        continue
    pts = K.收集(d['question'], d['sentences'], 讀法=d['reads']['A'].get('lines'), 程式腦拒因=d['程式腦拒因'])
    逐題[d['id']] = pts
    for p in pts:
        g = p['類'].split('：')[0]
        類[g, p['可問']] += 1
        例.setdefault(p['類'], {'題': d['id'], **p})
    for g in {p['類'].split('：')[0] for p in pts}:
        題類[g] += 1
    ask = sum((p['可問'] for p in pts))
    gap = sum((not p['可問'] for p in pts))
    分['沒有疑點' if not pts else '全部可問：1 點' if gap == 0 and ask == 1 else '全部可問：2–3 點' if gap == 0 and ask <= 3 else '全部可問：4 點以上' if gap == 0 else '只有程式缺口等不可問' if ask == 0 else '可問＋不可問都有'] += 1
out = {'說明': __doc__, '拒答題數': len(逐題), '題的分布': dict(分), '疑點數（類, 可問）': {f"{a}｜{('可問' if b else '不可問')}": n for (a, b), n in 類.most_common()}, '有這類疑點的題數': dict(題類.most_common()), '每類一例': 例, '逐題': 逐題}
Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
for k in ('拒答題數', '題的分布', '疑點數（類, 可問）', '有這類疑點的題數'):
    print(k, json.dumps(out[k], ensure_ascii=False))
