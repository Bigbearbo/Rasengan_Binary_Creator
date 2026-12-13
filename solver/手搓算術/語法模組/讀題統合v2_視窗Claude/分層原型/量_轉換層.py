# -*- coding: utf-8 -*-
import sys, json, zipfile, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent), sys.argv[1]]
import 解析 as J, 轉換層 as C
z = zipfile.ZipFile(sys.argv[2])
P = [json.loads(l) for l in z.open('problems.jsonl')]
res = {}
for d in P:
    r = C.答(J.parse(d['reads']['A'].get('lines', [])), 守門=sys.argv[4] != '0' if len(sys.argv) > 4 else True)
    r['讀狀態'] = d['reads']['A']['status']
    r['程式腦拒因'] = [x for x in d['程式腦拒因'] if not x.startswith(('LLM 失敗', '無讀取成功'))]
    res[d['id']] = r
gold = json.load(z.open('gold.json'))
cnt = collections.Counter()
why = collections.Counter()
by = collections.defaultdict(collections.Counter)
for k, r in res.items():
    if r['status'] == 'ok':
        try:
            r['判'] = '對' if F(r['value']) == F(str(gold[k]).replace(',', '')) else '錯'
        except Exception:
            r['判'] = '錯'
        r['標答'] = gold[k]
        g = '程式腦原本就答（讀狀態 ok）' if r['讀狀態'] != 'refused' else '程式腦拒、無語意拒因' if not r['程式腦拒因'] else '程式腦拒：' + r['程式腦拒因'][0].split('：')[0]
        cnt[r['判']] += 1
        by[g][r['判']] += 1
    else:
        why[r['reason'].split('：')[0]] += 1
out = {'說明': __doc__, '統計': dict(cnt), '依程式腦狀況': {k: dict(v) for k, v in sorted(by.items(), key=lambda x: -sum(x[1].values()))}, '轉換層拒因': dict(why.most_common()), '有答的題': {k: r for k, r in res.items() if r['status'] == 'ok'}}
Path(sys.argv[3]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out['統計'], ensure_ascii=False))
print(json.dumps(out['依程式腦狀況'], ensure_ascii=False))
print(json.dumps(dict(why.most_common(8)), ensure_ascii=False))
