# -*- coding: utf-8 -*-
import collections, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
res = json.load(open(HERE / '驗_200.json', encoding='utf-8'))
var = json.load(open(HERE / '驗_變形20.json', encoding='utf-8'))
樣本 = {}
for l in open(HERE / '樣本_200.jsonl', encoding='utf-8'):
    r = json.loads(l)
    樣本[r['id']] = r
停 = {'There', 'Each', 'The', 'A', 'An', 'How', 'He', 'She', 'They', 'It', 'His', 'Her', 'Their', 'I', 'We', 'If', 'When', 'On', 'In'}
序 = ['讀對', '部分', '讀錯', '沒讀', '擋', 'UNKNOWN']

def 結(d):
    return d['結果'].split('：')[0]

def 新名(d):
    r = 樣本.get(d['id'])
    if not r or not d.get('標準句'):
        return []
    原 = set(re.findall('\\b[A-Z][a-z]+\\b', ' '.join(r['前文']) + ' ' + r['原句']))
    原 |= {w.lower() for w in 原}
    return sorted((n for n in set(re.findall('\\b[A-Z][a-z]+\\b', ' '.join(d['標準句']))) - 停 if n not in 原 and n.lower() not in 原))

def 行(c, n):
    return ' | '.join((f'{c.get(k, 0)}' for k in 序)) + f' | {n}'

def 卡(d):
    return '; '.join((x.split('. "')[0] for x in d['卡行']))
out = []
w = out.append
w('# 標準句實驗結果（#355／#348，Claude子代理-標準句實驗，12-02）\n')
w('設定：開發題（GSM8K train，保留集不碰）現行讀題器「沒讀 133／讀錯 67」共 200 句（各句型都有），用免費模型（NIM 輝達官網 nemotron／glm-flash，被限流換 groq、OpenRouter 免費）依 `標準句表_提示.txt` 改寫；改寫句換進原位置（保留前文），逐句多路（卡＋構式＋W109）讀，`正規化卡.判句`（含時點）判。\n')
c = collections.Counter((結(d) for d in res))
w('## 一、總數（200 句）\n')
w('| 讀對（一致）| 部分 | 讀錯 | 沒讀 | 擋（多出原句沒有的數字）| UNKNOWN（模型不改）|\n|---|---|---|---|---|---|')
w('| ' + ' | '.join((str(c.get(k, 0)) for k in 序)) + ' |\n')
nm = sum((1 for d in res if 結(d) in ('讀對', '部分', '讀錯', '沒讀') and 新名(d)))
w(f"- 改寫有回、通過數字檢查並交給程式讀：{sum((c.get(k, 0) for k in ('讀對', '部分', '讀錯', '沒讀')))} 句；其中另有 {nm} 句出現原句／前文沒有的人名（模型編的名字，事後可再擋）。")
w(f"- 多出數字被擋：{c.get('擋', 0)} 句（例：「Martha is 3 years older than Tom」之外還憑空寫 4、5、10、15）。少數字（原句數字沒進改寫）：0 句。")
w('- 原句直接讀（現行，同一把尺）：沒讀 133、讀錯 67、讀對 0（因為樣本就是挑這些）。\n')
w('### 對照：原來狀態 × 標準句結果\n')
w('| 原來 | 讀對 | 部分 | 讀錯 | 沒讀 | 擋 | UNKNOWN | 句數 |\n|---|---|---|---|---|---|---|---|')
ct = collections.defaultdict(collections.Counter)
for d in res:
    ct[d['原判']][結(d)] += 1
for o in ('沒讀', '讀錯'):
    w(f'| {o} | ' + 行(ct[o], sum(ct[o].values())) + ' |')
w('\n- 沒讀 133 句 → 讀對 12、部分 9，但也有 **22 句變成讀錯**（原本是安全的沒讀）。')
w('- 讀錯 67 句 → 讀對 4、部分 2；仍讀錯 23；**33 句變成擋或 UNKNOWN（＝變安全的拒讀）**；5 句變沒讀。')
w('- 淨效果：讀對 +16（8%）；讀錯 67 → 45；但其中 22 句是新增的錯讀。標準句本身沒有「錯誤自檢」，不能直接放進主線。\n')
w('## 二、依句型（群）\n')
w('| 群 | ' + ' | '.join(序) + ' | 句數 |\n|---|' + '---|' * (len(序) + 1))
by = collections.defaultdict(collections.Counter)
for d in res:
    by['其他動詞' if d['群'].startswith('其他動詞') else d['群']][結(d)] += 1
for g, v in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
    w(f'| {g} | ' + 行(v, sum(v.values())) + ' |')
w('\n## 三、依標準句型（模型標的句型號，一句可含多型；型號見 標準句表.md）\n')
w('| 型 | ' + ' | '.join(序) + ' | 次數 |\n|---|' + '---|' * (len(序) + 1))
byp = collections.defaultdict(collections.Counter)
for d in res:
    if d.get('型'):
        for p in set((str(x) for x in d['型'])):
            byp[p][結(d)] += 1
for p, v in sorted(byp.items(), key=lambda kv: -sum(kv[1].values())):
    w(f'| p{p} | ' + ' | '.join((str(v.get(k, 0)) for k in 序[:5])) + ' | - | ' + str(sum(v.values())) + ' |')
w('\n（UNKNOWN 沒有型。）\n')
w('## 四、各群例子（每群最多 3 例；格式：原句 → 標準句 → 讀出卡行 → 標準卡行 → 判）\n')
shown = collections.defaultdict(list)
for d in sorted(res, key=lambda d: 序.index(結(d))):
    g = '其他動詞' if d['群'].startswith('其他動詞') else d['群']
    if len(shown[g]) < 3 and all((結(x) != 結(d) for x in shown[g])) or (len(shown[g]) < 3 and len(shown[g]) >= len({結(x) for x in res if True})):
        shown[g].append(d)
for g in sorted(shown, key=lambda g: -sum(by[g].values())):
    w(f'### {g}（{sum(by[g].values())} 句）')
    for d in shown[g]:
        w(f"- **{結(d)}** {d['id']}（原本{d['原判']}）：「{d['原句'][:110]}」")
        if d.get('標準句'):
            w(f"  - 標準句：{' / '.join(d['標準句'])}（型 {d.get('型')}）")
        else:
            w('  - 模型回 UNKNOWN（不改）' if d['結果'] == 'UNKNOWN' else f"  - {d['結果']}")
        if d.get('標準句讀'):
            w(f"  - 讀出：{'; '.join(d['標準句讀'])}")
        w(f"  - 標準：{卡(d)}\u3000→ **{結(d)}**{('（多出數字 ' + str(d['多出數字']) + '）' if d.get('多出數字') else '')}")
w('\n## 五、換數字＋換人名後再改寫（20 句；其中 16 句原本讀對／部分）\n')
a = {d['id']: d for d in res}
cc = collections.Counter()
rows = []
for d in var:
    o = a[d['id'].replace('~變', '')]
    cc[結(o), 結(d)] += 1
    rows.append((o, d))
同 = sum((v for (x, y), v in cc.items() if x == y))
w(f"- 結果類別相同 {同}/20；原本讀對 {sum((1 for o, _ in rows if 結(o) == '讀對'))} 句，換後仍讀對 {sum((1 for o, d in rows if 結(o) == '讀對' and 結(d) == '讀對'))} 句。")
w('- 轉移：' + '；'.join((f'{x}→{y} {v}' for (x, y), v in sorted(cc.items(), key=lambda kv: -kv[1]))) + '。')
w('- 穩定的（讀對→讀對）：價格並列 `bought 9 plates at $2 each → bought 17 plates. Each plate costs $2.`、`Vincent has 72 inches of rope`、`There are N tiles`。')
w('- 不穩的：同一句換數字就改寫成別的型（`5 hours every day` → 一次寫對 `works 5 hours per day`，另一次多編出 `Yuki earns $17 per hour`）；`downloads 10 songs` → `bought`／`picked`（編動詞）；UNKNOWN 比例 6/20（換了名字數字，模型有時改不動）。')
w('- 數字檢查的漏洞：「1」不查（a／an／each 可當 1），所以 `Each sheep has 1 pig`、`Each pig costs $1` 這種憑空的 1 沒被擋。')
w('- 沒看到背誦 GSM8K 的證據：換名換數字後 UNKNOWN／類別變動是亂的，不是穩定地一樣；但樣本只有 20 句。\n')
w('### 換說法逐句（原 → 換）\n')
for o, d in rows:
    w(f"- {d['id']}：{結(o)} → **{結(d)}**｜原標準句 {o.get('標準句')}｜換後 {d.get('標準句')} → {d.get('標準句讀')}")
w('\n## 六、解讀（給總指揮）\n')
w('1. **讀得回的不多**：200 句裡 16 句讀對（8%）、11 句部分；模型自己說 UNKNOWN 的有 67 句（33%）——多是條件句、方程、「another／before」這種標準句型寫不出來的。')
w('2. **新增錯讀是主要問題**：原本沒讀的 133 句裡 22 句變成讀錯（模型為了塞進表內改了意思：`looking to add 4 trees` → `has 4 trees`、`downloads` → `bought`／`picked`）。數字檢查擋掉 37 句憑空數字，但擋不到憑空的「1」、編的動詞、編的名字（3 句）。沒有第二道自檢，就會比現在多錯讀。')
w("3. **倍數／比較的讀錯大多是量尺口徑**：標準句讀出 `times(jeff, mark, castle, 3)`、`differ(jung, zhang, year, 2)`，卡寫 `have(jeff's beach, …, mul(3, …))`、`have(jung, age, add(…))`；主體（jeff vs jeff's beach）或單位（year vs age）不同，判句判讀錯；原句直接讀同一句也是同樣的讀錯（train-608），所以不是標準句的錯，是這兩型本來的口徑缺口（P線已知：比較 0.6%／倍數 0%）。")
w('4. **真正有用的型**：價格並列拆兩句（`bought N X at $P each` → `bought N X. Each X costs $P.`，換數字也穩）、`each X takes N Y` → `Each X has N Y`、`threw N away` → `gave away N`。這些其實是前處理改寫規則就能做的，不一定要模型。')
w('5. **可能的下一步**：①只收「兩個不同模型改寫後程式讀出一致」的（共識擋）；②改寫後再用原句數字＋名詞逐項核對（含 1、動詞類別、人名）；③把穩定的幾型（價格並列、each…takes、throw away）寫成程式規則，不叫模型。')
w('6. **給模型的標準句型只有 30 型**：程式讀得出的型本來就少（見 標準句表.md 第二節的 12 種讀不出說法）；把表擴大要先擴程式的句卡模板／構式，不是擴提示。')
(HERE / '結果.md').write_text('\n'.join(out), encoding='utf-8')
print('寫好 結果.md', len(out), '行')
