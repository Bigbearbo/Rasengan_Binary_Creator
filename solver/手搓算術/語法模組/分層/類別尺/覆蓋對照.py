# -*- coding: utf-8 -*-
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
尺 = HERE.parent / '對抗尺_1218.jsonl'
出 = Path('__internal__/類別尺_對抗尺覆蓋清單_1219.md')
樣們 = [json.loads(l) for l in (HERE / '類別尺樣板庫.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]

def 正則(說法):
    部 = re.split('(\\{[^}]+\\})', 說法)
    s = ''
    for p in 部:
        if p.startswith('{'):
            s += '\\d+(?:\\.\\d+)?' if p in ('{n}', '{m}') or re.fullmatch('\\{[nmkpqrst]\\d?\\}', p) else '.{1,60}?'
        else:
            s += re.escape(p)
    return re.compile('^' + s + '$', re.I | re.S)
規 = []
for 樣 in 樣們:
    for sk, 句 in 樣['說法'].items():
        規.append((樣['模板名'], sk, 正則(句)))
覆 = defaultdict(list)
沒 = 0
總 = 0
for l in 尺.read_text(encoding='utf-8').splitlines():
    if not l.strip():
        continue
    d = json.loads(l)
    總 += 1
    q = re.sub('\\s+', ' ', d['題目']).strip()
    命 = None
    for 名, sk, r in 規:
        if r.match(q):
            命 = (名, sk)
            break
    if 命:
        覆[命[0]].append((d['題號'], q))
    else:
        沒 += 1
覆數 = sum((len(v) for v in 覆.values()))
行 = ['# 類別尺 x 對抗尺_1218 覆蓋清單（12-19，只列不刪）', '', '判法：類別尺樣板的說法（S0／S1／S2）槽位換萬用字元，整題 fullmatch 對抗尺題文；中＝同一句型只換名字數字＝被覆蓋。', f'對抗尺共 {總} 題；被類別尺覆蓋 {覆數} 題；沒被覆蓋 {沒} 題。', '', '| 類別 | 覆蓋題數 | 例 1 | 例 2 |', '|---|---|---|---|']
for 樣 in 樣們:
    v = 覆.get(樣['模板名'], [])
    ex = [f'{a}：{b}' for a, b in v[:2]] + ['-', '-']
    行.append(f"| {樣['模板名']} | {len(v)} | {ex[0]} | {ex[1]} |")
行 += ['', '覆蓋題號全表（供之後取代用）：', '']
for k, v in 覆.items():
    行.append(f'- {k}：' + '、'.join((a for a, _ in v)))
出.write_text('\n'.join(行) + '\n', encoding='utf-8')
print(總, 覆數, 沒)
for k, v in 覆.items():
    print(k, len(v))
