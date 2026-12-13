# -*- coding: utf-8 -*-
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 自動放積木 as A

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--腦', default='HEAD')
    a = ap.parse_args()
    A.G.load_brain(a.腦)
    res = {}
    for on in (0, 1):
        A.G.B._RULE_FORCE['自動放積木'] = on
        res[on] = {f'{s}|{p}': A.G.run_problem(s, p, se, rd)[0] for s, p, se, rd in A.all_sources()}
    gold = A.G.R.load_gold('未解')
    T, rows = (Counter(), [])
    for k, r0 in res[0].items():
        r1 = res[1][k]
        pid = k.split('|')[1]
        j0 = '拒' if r0['status'] != 'ok' else A.RT.judge(r0['value'], gold.get(pid))
        j1 = '拒' if r1['status'] != 'ok' else A.RT.judge(r1['value'], gold.get(pid))
        T[f'{j0}→{j1}'] += 1
        if (j0, r0.get('value')) != (j1, r1.get('value')):
            rows.append({'鍵': k, '前': j0, '後': j1, '前值': r0.get('value'), '後值': r1.get('value'), '標答': gold.get(pid)})
    bad = [r for r in rows if r['後'] == '錯' or r['前'] == '對']
    out = {'作者': A.WHO, '程式腦': A.G.brain_id(a.腦), '題數': len(res[0]), '轉移': dict(T), '改變': rows, '退步或新錯': bad}
    (HERE / '全量差集_最近.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"{len(res[0])} 讀題鍵；改變 {len(rows)}；退步或新錯 {len(bad)}；{[(r['鍵'], r['前'], r['後']) for r in rows]}")
if __name__ == '__main__':
    main()
