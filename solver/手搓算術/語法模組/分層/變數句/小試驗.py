# -*- coding: utf-8 -*-
import json
import random
import sys
import time
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent.parent
sys.path.insert(0, str(G))
sys.path.insert(0, str(HERE))
import 卡行 as K
import 變數句 as V
from 量圓回 import 開發

def _載(name, p):
    s = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
pool = _載('免費AI池', '__internal__/免費AI池.py')
篩 = _載('隱私篩', '__internal__/隱私篩.py')
模 = 'minimaxai/minimax-m3.1-flash'
全 = [json.loads(l) for l in (G / '讀題整合研究' / '讀題器資料' / 'v1' / '句到變數句.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
題句 = {}
for x in 全:
    題句.setdefault(x['題號'], {})[x['句號']] = x['英文句']
rnd = random.Random(1130)
train = [x for x in 全 if x['切'] == 'train' and 1 <= len(x['變數句']) <= 3]
dev = [x for x in 全 if x['切'] == 'dev']
範例 = rnd.sample(train, 10)
測 = rnd.sample(dev, 30)

def 上文(x):
    return ' '.join((題句[x['題號']][n] for n in sorted(題句[x['題號']]) if n < x['句號']))

def 提示(x, 臂):
    if 臂 == '變數句':
        說明 = "Rewrite the target sentence as short internal 'variable sentences', one per line. Grammar: a quantity is named owner's thing [at time] (e.g. tom's apple at start is 12.); other relations start with the relation word: rate of sasha's question per hour is 15. / price of wallet is 100. / give of tom's ann's apple is 3.; a value can refer to other named quantities with plus, minus, times, divided by and parentheses; questions are What is <name>?. Use the exact words from the sentence (singular nouns, lower case). Output only the lines."
        ex = '\n\n'.join((f"Context: {上文(e)}\nTarget: {e['英文句']}\nOutput:\n" + '\n'.join(e['變數句']) for e in 範例))
    else:
        說明 = 'Rewrite the target sentence as fact lines in this card format, one per line: have(owner, thing, value, time), rate(owner, thing, value, per), price(item, value), give(from, to, thing, value), ask(have(owner, thing, ?, time)); a value can be add/sub/mul/div of numbers or references with ?. Use the exact words from the sentence (singular nouns, lower case). Output only the lines.'
        ex = '\n\n'.join((f"Context: {上文(e)}\nTarget: {e['英文句']}\nOutput:\n" + '\n'.join(e['卡行']) for e in 範例))
    return f"{說明}\n\n{ex}\n\nContext: {上文(x)}\nTarget: {x['英文句']}\nOutput:\n"

def 讀回(臂, 文):
    行們, 壞 = ([], 0)
    for l in (文 or '').splitlines():
        l = l.strip().strip('`').strip()
        if not l or l.lower().startswith(('output', 'context', 'target')):
            continue
        try:
            if 臂 == '變數句':
                d = V.補尾(V.讀句(l if l.endswith(('?', '.')) else l + '.'))
            else:
                d = K.剖(l if l.endswith(('.', '"')) else l + '.')
                if d is None:
                    raise ValueError
            行們.append(json.dumps(K.正規({'謂': d['謂'], '參': d['參']}), ensure_ascii=False))
        except Exception:
            壞 += 1
    return (行們, 壞)

def 標準(x):
    return [json.dumps(K.正規({'謂': d['謂'], '參': d['參']}), ensure_ascii=False) for d in (K.剖(c + '.') for c in x['卡行']) if d]
if __name__ == '__main__':
    out = {'模型': 模, '範例': [e['題號'] for e in 範例], '臂': {}}
    for 臂 in ('變數句', '卡行'):
        對, 行中, 行總, 壞總, 擋, 紀錄 = (0, 0, 0, 0, 0, [])
        for x in 測:
            p = 提示(x, 臂)
            ok, p2, why = 篩.check(p, max_len=12000)
            if not ok:
                擋 += 1
                continue
            try:
                r = pool.ask('nvidia', p2, model=模, max_tokens=600, timeout=180, no_think=True)
            except Exception as e:
                r = ''
                紀錄.append({'題號': x['題號'], '錯': str(e)[:80]})
            time.sleep(2.5)
            got, 壞 = 讀回(臂, r)
            gold = 標準(x)
            全對 = sorted(got) == sorted(gold)
            對 += 全對
            行中 += sum((1 for g in gold if g in got))
            行總 += len(gold)
            壞總 += 壞
            紀錄.append({'題號': x['題號'], '句號': x['句號'], '英文句': x['英文句'], '模型': r, '標準': x['變數句'] if 臂 == '變數句' else x['卡行'], '全對': 全對, '讀不回行': 壞})
        out['臂'][臂] = {'句數': len(測) - 擋, '全對': 對, '行召回': f'{行中}/{行總}', '讀不回行': 壞總, '隱私篩擋': 擋, '紀錄': 紀錄}
        print(臂, '全對', 對, '/', len(測) - 擋, '行召回', 行中, '/', 行總, '讀不回行', 壞總, flush=True)
    json.dump(out, open(HERE / '結果' / '小試驗.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
