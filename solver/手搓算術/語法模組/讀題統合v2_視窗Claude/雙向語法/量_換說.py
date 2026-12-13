# -*- coding: utf-8 -*-
import sys, os, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), HERE]
import 解析 as J, 換說 as H
from 分層 import 轉換層 as C
P = {d['id']: d for d in json.load(open(sys.argv[1], encoding='utf-8'))}
R = [json.loads(l) for l in open(os.path.join(GM, '正版卡', '正版卡_共用.jsonl'), encoding='utf-8') if l.strip()]
import collections
全, 算得, 樣, 原對, 因, 拒因 = (0, 0, [], 0, collections.Counter(), collections.Counter())
for x in R:
    ps = J.parse(x['卡'])
    r0 = C.答(ps, 開=C.寬)
    if r0['status'] != 'ok':
        continue
    原對 += 1
    數 = sorted(H.可換的數(ps), key=lambda v: -len(v))
    倍 = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    換 = {v: str(int(v.replace(',', '')) * 倍) for v in 數 if int(v.replace(',', '')) * 倍 not in {int(u.replace(',', '')) for u in 數}} if 倍 > 1 else {v: str(int(v.replace(',', '')) + 1) for v in 數}
    if not 換:
        因['沒有可換的數'] += 1
        continue
    r = H.換說(ps, 換, P.get(x['題號'], {}).get('sentences'))
    if r['沒換成']:
        因[r['沒換成'][0][2].split(' 在')[0][:1] + ('找不到' if '有 0 處' in r['沒換成'][0][2] else '不只一處')] += 1
        continue
    全 += 1
    r1 = C.答(r['卡'], 開=C.寬)
    if r1['status'] != 'ok':
        拒因[str(r1.get('reason'))[:14]] += 1
    if r1['status'] == 'ok':
        算得 += 1
        if len(樣) < 3 and len(r['題目'] or '') < 330:
            樣.append((x['題號'], r['題目'], r0['value'], r1['value']))
print('正版卡算得出來的', 原對, '題｜每個數都放得回原句的', 全, '題｜其中換完還算得出來的', 算得)
print('放不回的原因：', dict(因), '｜換完算不出的原因：', dict(拒因))
for k, 文, a, b in 樣[:1]:
    print(f"\n{k}（原答 {a} → 新答 {b}）\n原：{P[k]['question']}\n新：{文}")
json.dump({'原對': 原對, '放得回': 全, '換完算得': 算得, '例': 樣}, open(os.path.join(HERE, 'result_換說_正版卡.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
