# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import 共用 as C
import 訓練 as T
指令 = "Rewrite the sentence after >> as info sentences (predicates such as have, change, transfer, times, differ, partof, share, rate, price, buy, cost, duration, each, ask). The text before >> is the previous sentence, for context only. Use only numbers written in the sentence after >>; never compute. Join several lines with ' ; '. If the sentence has no fact, write skip.\n\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--組', choices=['真', '產', '混', '混v1'], default='混')
    a = ap.parse_args()
    real, gen, gp = T.資料()
    gp1 = []
    if a.組 == '混v1':
        for t in json.loads((C.HERE / '產題v1.json').read_text(encoding='utf-8'))['題']:
            for n in range(1, len(t['句']) + 1):
                ls = t['行'].get(str(n), [])
                gp1.append({'pid': t['id'], 'n': n, '切': t['切'], 'in': C.輸入(t['句'], n), 'out': ' ; '.join(ls) if ls else 'skip'})
    ps = {'真': real, '產': gp, '混': real + gp, '混v1': real + gp + gp1}[a.組]
    for sp in ('train', 'val'):
        rows = [{'prompt': 指令 + p['in'] + '\nInfo:', 'completion': ' ' + p['out'], 'pid': p['pid'], 'n': p['n']} for p in ps if p['切'] == sp]
        f = HERE / f'資料_{a.組}_{sp}.jsonl'
        f.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in rows)), encoding='utf-8')
        print(f.name, len(rows))
if __name__ == '__main__':
    main()
