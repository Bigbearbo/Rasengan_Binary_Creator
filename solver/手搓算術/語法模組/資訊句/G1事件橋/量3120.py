# -*- coding: utf-8 -*-
import sys, json, collections, time, zipfile
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import G1事件橋 as 橋
a86, jdir, zp, ext, outp = sys.argv[1:6]
rt = 橋.載入(a86, jdir)
z = zipfile.ZipFile(zp)
probs = [json.loads(l) for l in z.open('problems.jsonl')]
res = {}
for d in probs:
    A = d['reads']['A']
    b = 橋.答(A.get('lines', []), rt, 外部來源=ext == '1')
    m = 橋.合判(None, d['程式腦拒因'], b)
    res[d['id']] = {'橋': b, '合判': m, '讀狀態': A['status'], '程式腦拒因': d['程式腦拒因']}
gold = json.load(z.open('gold.json'))

def 判(v, k):
    try:
        return '對' if F(v) == F(str(gold[k]).replace(',', '')) else '錯'
    except Exception:
        return '錯'
cnt = collections.Counter()
why = collections.Counter()
for k, r in res.items():
    if r['橋']['status'] == 'ok':
        r['橋']['判'] = 判(r['橋']['value'], k)
        cnt['橋單獨_' + r['橋']['判']] += 1
    else:
        why[r['橋']['reason'].split('：')[0]] += 1
    if r['合判']['status'] == 'ok':
        r['合判']['判'] = 判(r['合判']['value'], k)
        cnt['合判_' + r['合判']['判']] += 1
out = {'說明': __doc__, '外部來源': ext == '1', '統計': dict(cnt), '橋拒因': dict(why.most_common()), '逐題（只列橋有答的）': {k: r for k, r in res.items() if r['橋']['status'] == 'ok'}}
Path(outp).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out['統計'], ensure_ascii=False))
