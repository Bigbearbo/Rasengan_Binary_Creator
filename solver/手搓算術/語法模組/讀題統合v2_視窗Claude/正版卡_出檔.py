# -*- coding: utf-8 -*-
import json
from collections import defaultdict
H = '__internal__/正版卡'
D = '__internal__/讀題統合v2_視窗Claude'
cards = json.load(open(H + '\\正版卡.json', encoding='utf-8'))
res = json.load(open(H + '\\結果.json', encoding='utf-8'))
orig = json.load(open(H + '\\原卡結果.json', encoding='utf-8'))
gem = {json.loads(l)['key']: json.loads(l) for l in open(D + '\\result_判讀包_Gemini.jsonl', encoding='utf-8')}
import zipfile
z = zipfile.ZipFile('__internal__/視窗AI(APP)用\\20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.zip')
P = {json.loads(l)['id']: json.loads(l) for l in z.open('problems.jsonl')}
CLS = {'A 比率要除出來（N X in/every/per M Y，分母≠1）': {'train-5757': '卡1 rate(…, div(7,21), hour)：守門「速率分母不是每 1」把整行當未讀', 'train-5488': '卡2 673 per 1000 people', 'train-5657': '卡1 one mouse every 4 weeks（另缺 decade 週數）', 'train-714': '卡1 30000 visits a month ÷ 30 day', 'train-3088': '卡3 8 liters per 40 miles（另 560 被當無出處）'}, 'B 速率值是式子／方程時指不回': {'train-5908': '卡2 rate(-, minute, mul(1/2,6), tree)：half as long 的速率指代找不到', 'train-5218': '卡4 速率只出現在 equation 裡，rate_ref 對到 0 句', 'train-38': '卡3 ratio 1 oz / 8 oz 換到 party：解題器 underdetermined'}, 'C 隱含常識數（2 天／7 天／52 週／兩人／硬幣面值）': {'train-6589': '卡1 weekend＝2 天 → 16 無出處', 'train-7466': '卡3 a year＝52 週', 'train-6841': '卡1-3 2 weeks＝14 天', 'train-5841': '卡3 Tony and Esther 平分＝÷2', 'train-3344': '卡1-2 nickel 5¢ dime 10¢ quarter 25¢、$3×5 換成分'}, 'D 方程／比例用到的字面數沒算進覆蓋': {'train-4920': '卡1 equation 裡的 6 被報「有字面數沒用到」', 'train-2009': '卡3 mul(4, …) 走方程後 4 沒算用到', 'train-5558': '卡1 ratio 5:8 的 5 沒算用到', 'train-4848': '卡1-3 60%/75% 走方程後報 3/5、3/4 沒用到'}, 'E 干擾數守門（題目給了不用的數）': {'train-5832': '卡4 at 10 dollars 是干擾', 'train-5298': '卡1/3/5 庫存 2000/1500/3000 跟「送出」無關'}, 'F 整句守門擋下卡上已讀的句子（原文寫法特殊）': {'train-6984': '卡4 added twice as many words as they removed', 'train-6929': '卡2-3 3 $2 cards and 1 $9 card', 'train-4099': '卡3 the rest is copper（另：標答 360 與卡算 2160 不合，標答可疑）', 'train-4986': '卡1 $.5 寫法', 'train-925': '卡2 Julia 6 hours 那句被當未讀', 'train-2289': '卡2 Book 3 & 4 were both $10.00', 'train-766': '卡2-4 7 need vegan meals：數字與單位不符（vegan client）'}, 'G 四捨五入指示沒接': {'train-1010': 'rounded to the nearest minute：384/25 拒', 'train-4714': 'rounded to the nearest integer：100/3 拒'}, 'H 所求型不支援／守門過嚴': {'train-774': '卡11 三選一取最大（max）', 'train-1883': '卡4 每小時金幣：所求每單位守門誤擋 總量÷時段', 'train-5548': '卡1-3 rate(cat, hour, 4, pound)＋碗 start/now：解題器判矛盾（程式腦錯，待查）', 'train-1480': 'twice more 多義：守門正確（不算缺口）'}}
NOTE = {'train-228': '錯：卡 120−40＝80，標 40；我重讀認為卡對、標答可疑（不算程式錯）', 'train-1111': '寫卡後看到程式拒、重讀發現 4 1/2 pound steaks＝4 塊半磅牛排（我初讀錯）', 'train-3703': '看標答後改：12 樓要開 12 段（我原寫 11 段，fence-post 多義）', 'train-1255': '看標答後改：原寫反了（fair＝2×baseball+6），應為 baseball＝2×fair+6', 'train-5218': '2/5 times fewer 多義，卡照字面寫'}
where = {k: c for c, d in CLS.items() for k in d}
with open(D + '\\正版卡_100.jsonl', 'w', encoding='utf-8', newline='\n') as f:
    for k, ls in cards.items():
        r = res[k]
        o = orig[k]
        f.write(json.dumps({'key': k, '原卡': (P[k]['reads'].get('A') or {}).get('lines', []), '原卡程式': o['判'], '原卡問題_Gemini': gem.get(k, {}).get('missing'), '正版卡': r['lines'], '差異': NOTE.get(k, '全卡重寫：一句一事、數字標原句號、所求照問句'), '程式結果': {'判': r['判'], '值': r['值']}, '拒因': r['拒因'], '行守門': r['行守門'], '缺口類': where.get(k)}, ensure_ascii=False) + '\n')
from collections import Counter
c = Counter((v['判'] for v in res.values()))
oc = Counter((v['判'] for v in orig.values()))
L = ['# 正版卡 v0：程式腦缺口（100 題，Claude 分身-#355正版讀題卡，2026-11-29）', '', f"- 正版卡交程式腦（卡重判同入口：缺一塊全掃.evaluate，工作區程式腦、今晚開關照團隊參數）：**對 {c['對']}／拒 {c['拒']}／錯 {c['錯']}**", f"- 同 100 題原卡（v7）：對 {oc['對']}／拒 {oc['拒']}／錯 {oc['錯']}\u3000→ 讀對卡就 +{c['對'] - oc['對']}；剩下是程式腦缺口", '- 100 題全過 範圍守門（皆 train）。程式腦沒改，只量。', '- 誠實註記：1111／3703／1255 三張是看到程式結果或標答後才改卡（列在 jsonl 差異欄）；不改的話是 對 64。', '']
L.append('| 類 | 題數 | 例 |')
L.append('|---|---|---|')
for cl, d in sorted(CLS.items(), key=lambda x: -len(x[1])):
    k0, w0 = next(iter(d.items()))
    L.append(f'| {cl} | {len(d)} | {k0}：{w0} |')
L += ['', '## 各類題目', '']
for cl, d in CLS.items():
    L.append(f'### {cl}（{len(d)}）')
    for k, w in d.items():
        L.append(f"- {k}：{w}｜拒因：{(res[k]['拒因'] or '')[:80]}")
    L.append('')
L += ['## 寫卡教訓（給之後引導小模型）', '', '1. 物名要跟原文字一致：bcm → black copper marans chicken 才過物件指代；vegan client 反而被判「數字與單位不符」。', '2. 比率／衍生值寫在 have 的式子裡（mul／sub）最穩；寫成 rate(…, div(a,b), …) 會被「分母不是每 1」擋。', '3. 一句多數字時把運算直接寫進 have（mul(2,5)、add(4,4,mul(4,2),20)），程式腦能接；拆成很多 rate 反而指代找不到。', '4. 問句裡的「比較差」寫成 sub(have…, have…)，別用 differ(…, ?)；「剩下」寫 sub(總, 各部分)。', '5. 方程（equation）能解反推題（2912、4421、5816），但目前會觸發「字面數沒用到」（D 類）。', '']
open(D + '\\正版卡_程式缺口.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print(c, oc, len(where))
