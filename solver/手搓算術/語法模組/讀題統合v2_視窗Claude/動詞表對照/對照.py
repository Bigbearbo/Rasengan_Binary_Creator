# -*- coding: utf-8 -*-
import os, re, json, ast, sys, collections
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
讀 = lambda *p: open(os.path.join(GM, *p), encoding='utf-8').read()
粗 = {'構式': {'持': '持有', '得': '增加', '失': '減少', '價': '價錢', '動': '活動', '要': '需要', '是': '是', '變': '變化'}, '填表': {'has': '持有', 'gets': '增加', 'loses': '減少', 'gives': '減少', 'spends': '減少', 'takes': '活動', 'needs': '需要', 'earns': '增加'}, '規則樹': {'有類動詞': '持有', '裝類動詞': '持有', '得類動詞': '增加', '收類動詞': '增加', '失類動詞': '減少', '給類動詞': '減少', '分類動詞': '分', '移動動詞': '活動'}, '分層': {'去處': '減少', '來源': '增加', '變狀態': '減少', '清空': '減少'}}
表 = collections.defaultdict(dict)
src = 讀('句法讀題', '構式讀題.py')
V = ast.literal_eval(re.search('VCLASS = (\\{.*?\\n\\})', src, re.S).group(1).replace('.split()', '')) if False else None
blk = re.search('VCLASS = \\{(.*?)\\n\\}', src, re.S).group(1)
for c, body in re.findall("'(.)':\\s*(.*?)(?=\\n    '.':|\\Z)", blk, re.S):
    for w in ' '.join(re.findall("'([^']*)'", body)).split():
        表[w.replace('_', ' ')].setdefault('構式', (c, ''))
src = 讀('資訊句', '填表讀題.py')
blk = re.search('for _a, _ws in \\{(.*?)\\}\\.items\\(\\)', src, re.S).group(1)
for a, body in re.findall('"(\\w+)":\\s*((?:"[^"]*"\\s*)+)', blk):
    表[a.rstrip('s') if a not in ('has',) else 'have'].setdefault('填表', (a, '選單詞'))
    for w in ' '.join(re.findall('"([^"]*)"', body)).split():
        表[w.replace('_', ' ')].setdefault('填表', (a, ''))
詞庫 = json.load(open(os.path.join(GM, '..', '規則樹', '詞庫.json'), encoding='utf-8'))['類']
形 = {}
for 類, v in 詞庫.items():
    if 類 in 粗['規則樹']:
        for w, d in v.get('詞', {}).items():
            表[w].setdefault('規則樹', (類, ''))
            for f in d.get('形', []):
                形[f] = w
import importlib
sys.path.insert(0, GM)
K = importlib.import_module('分層.守恆層')
Cn = importlib.import_module('分層.容器層')
不規則 = {'ate': 'eat', 'eaten': 'eat', 'drank': 'drink', 'spent': 'spend', 'paid': 'pay', 'gave': 'give', 'sold': 'sell', 'lost': 'lose', 'threw': 'throw', 'broke': 'break', 'made': 'make', 'grew': 'grow', 'laid': 'lay', 'got': 'get', 'found': 'find', 'bought': 'buy', 'spoiled': 'spoil', 'rotted': 'rot', 'died': 'die', 'drunk': 'drink', 'dropped': 'drop', 'used': 'use', 'burned': 'burn', 'saved': 'save', 'baked': 'bake', 'earned': 'earn', 'picked': 'pick', 'received': 'receive', 'donated': 'donate', 'deposited': 'deposit', 'consumed': 'consume', 'expired': 'expire', 'melted': 'melt', 'wilted': 'wilt', 'cracked': 'crack', 'finished': 'finish', 'emptied': 'empty', 'drained': 'drain', 'poured': 'pour', 'broken': 'break', 'produces': 'produce'}

def 原形(w):
    if w in 不規則:
        return 不規則[w]
    if w in 形:
        return 形[w]
    for 尾 in ('es', 's'):
        if w.endswith(尾) and (w[:-len(尾)] in 表 or w[:-len(尾)] in 不規則.values()):
            return w[:-len(尾)]
    return w
for 名, d in (('去處', K.去處詞), ('來源', K.來源詞), ('變狀態', K.變狀態詞), ('清空', getattr(Cn, '清空詞', {}))):
    for w, 細 in d.items():
        表[原形(w)].setdefault('分層', (名, 細))
來源們 = ['構式', '填表', '規則樹', '分層']
列 = []
for w in sorted(表):
    類 = {s: 粗[s].get(表[w][s][0], 表[w][s][0]) for s in 表[w]}
    列.append({'詞': w, **{s: f'{表[w][s][0]}' + (f'／{表[w][s][1]}' if 表[w][s][1] else '') if s in 表[w] else '' for s in 來源們}, '粗類': sorted(set(類.values())), '幾處': len(類), '矛盾': len(set(類.values())) > 1})
json.dump(列, open(os.path.join(HERE, '對照表.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
n = len(列)
多 = [x for x in 列 if x['幾處'] >= 2]
矛 = [x for x in 列 if x['矛盾']]
各 = {s: sum((1 for x in 列 if x[s])) for s in 來源們}
獨 = {s: [x['詞'] for x in 列 if x[s] and x['幾處'] == 1] for s in 來源們}
L = ['摘要：動詞表對照結果（視窗Claude 11-29，程式產生）：四處的動詞→概念類對一次——重疊、矛盾、只有一邊有的。', '', '# 動詞表對照', '', f"- 動詞一共 {n} 個；出現在兩處以上 {len(多)} 個；四處都有 {sum((1 for x in 列 if x['幾處'] == 4))} 個；**分類互相矛盾 {len(矛)} 個**。", '- 各處的詞數：' + '、'.join((f'{s} {各[s]}' for s in 來源們)) + '。只有那一處有的：' + '、'.join((f'{s} {len(獨[s])}' for s in 來源們)) + '。', '', '## 矛盾的（同一個動詞，各處歸到不同的粗類）', '| 動詞 | 構式 | 填表 | 規則樹 | 分層 |', '|---|---|---|---|---|']
L += [f"| {x['詞']} | {x['構式']} | {x['填表']} | {x['規則樹']} | {x['分層']} |" for x in 矛]
L += ['', '## 只有一處有的', ''] + [f"- {s}（{len(獨[s])}）：{'、'.join(獨[s])}" for s in 來源們]
L += ['', '## 四處都有、分類一致的', '', '、'.join((x['詞'] for x in 列 if x['幾處'] == 4 and (not x['矛盾'])))]
open(os.path.join(HERE, '對照報告.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L[4:6]))
print('矛盾：', [(x['詞'], x['構式'], x['填表'], x['規則樹'], x['分層']) for x in 矛])
