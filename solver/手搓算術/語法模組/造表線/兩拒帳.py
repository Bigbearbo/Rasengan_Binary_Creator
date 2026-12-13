# -*- coding: utf-8 -*-
import json, re, collections
主 = {json.loads(l)['題號']: json.loads(l)['主答'] for l in open('表對照.jsonl')}
樹 = {json.loads(l)['題號']: json.loads(l)['樹答'] for l in open('樹回歸_gpt.jsonl')}
Z = {json.loads(l)['題號']: json.loads(l) for l in open('區量.jsonl')}

def 類(因):
    因 = str(因)
    for k, 名 in [('記號沒被', '有字沒讀進去'), ('方向不知', '動詞不認得'), ('沒有帳', '帳接不起來'), ('問句', '問句不認'), ('問的', '問句不認'), ('模擬不答', '表寫了但算不出'), ('點名', '有數字沒用到'), ('沒用到', '有數字沒用到'), ('時間', '時間／率'), ('率', '時間／率'), ('比較', '比較'), ('分數', '分數'), ('代名詞', '指代'), ('主詞', '主詞'), ('he／she', '指代')]:
        if k in 因:
            return 名
    return '其他'
區 = collections.Counter()
全 = collections.Counter()
因 = collections.defaultdict(collections.Counter)
for i, t in 樹.items():
    z = Z[i]['區']
    全[z] += 1
    if t == 'None' and 主.get(i) in (None, 'None'):
        區[z] += 1
        因[z][類(Z[i].get('拒因'))] += 1
out = [{'區': z, '題數': 全[z], '兩邊都拒': n, '比例': round(n / 全[z], 2), '樹拒因前三': 因[z].most_common(3)} for z, n in 區.most_common()]
json.dump(out, open('兩拒帳.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for o in out:
    print(o['區'], o['題數'], o['兩邊都拒'], o['比例'], o['樹拒因前三'])
print('合計', sum(區.values()))
