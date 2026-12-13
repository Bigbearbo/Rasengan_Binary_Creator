# -*- coding: utf-8 -*-
import sys, json, zipfile
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 可疑清單 as K
前言 = 'Read the math word problem, then answer one short question about it. Do not solve the problem. Answer in a few words only.\n\nProblem: {q}\n\n{ask}'

def 出題(probs, 上限=3):
    rows = []
    for d in probs:
        if d['reads']['A']['status'] != 'refused':
            continue
        pts = K.收集(d['question'], d['sentences'], 讀法=d['reads']['A'].get('lines'), 程式腦拒因=d['程式腦拒因'])
        if not pts or not all((p['可問'] for p in pts)) or len(pts) > 上限:
            continue
        for i, p in enumerate(pts):
            for j, ask in enumerate(p['問']):
                rows.append({'key': f"{d['id']}|{i}|{j}", 'id': d['id'], '點': i, '問法': j, '類': p['類'], '句號': p['句號'], '片段': p['片段'], 'prompt': 前言.format(q=d['question'], ask=ask), 'max_tokens': 24})
    return rows
if __name__ == '__main__':
    z = zipfile.ZipFile(sys.argv[1])
    probs = [json.loads(l) for l in z.open('problems.jsonl')]
    rows = 出題(probs, int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    Path(sys.argv[2]).write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in rows)), encoding='utf-8')
    print('題數', len({r['id'] for r in rows}), '疑點', len(rows) // 2, '列', len(rows))
