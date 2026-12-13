# -*- coding: utf-8 -*-
import collections, json, re, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
import 逐句多路 as M

def judge(r, g):
    if r['status'] != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(r['value'])) == Fraction(str(g)) else '錯'
    except Exception:
        return '錯'

def main():
    t0 = time.time()
    K, R = M._K()
    sets = {}
    sets['考卷'] = [(x['id'], x['q'], x['標答']) for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))]
    D = K.load()
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    sets['1577驗'] = [(p, D[p]['q'], D[p]['標答']) for p in te]
    sets['1577學'] = [(p, D[p]['q'], D[p]['標答']) for p in tr]
    sv = json.loads((HERE / 'W109關係普查_全量.json').read_text(encoding='utf-8'))['逐題']
    off = {}
    for i, x in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        off[f'train-{i}'] = json.loads(x)
    sets['W109有表未證書'] = [(p, off[p]['question'], off[p]['answer'].split('####')[-1].strip().replace(',', '')) for p, v in sv.items() if v['證書'] != 'closed_source']
    res, ex = ({'作者': 'Claude子代理-程式讀題整合研究', '日期': '2026-11-28'}, {})
    for nm, L in sets.items():
        c, bad, same, rows = (collections.Counter(), [], 0, [])
        for pid, q, g in L:
            r0 = M.讀(q, 路=('構式',))
            r1 = M.讀(q)
            j0, j1 = (judge(r0, g), judge(r1, g))
            c[f'構式單路:{j0}'] += 1
            c[f'多路:{j1}'] += 1
            c[f'{j0}→{j1}'] += 1
            for row in r1['逐句']:
                c['句:' + row['判'].split(' ')[0]] += 1
                for k in row['路']:
                    c['句有路:' + k] += 1
            if nm != 'W109有表未證書':
                sents = K.atomize(q)
                rp = K.read_problem(sents, K.A.problem_names(K.sentences(q)), R)
                jk, _ = K.judge(rp, sents, Fraction(str(g)))
                same += jk == j0
            if j0 != j1:
                rows.append({'題': pid, '前': j0, '後': j1, '值': r1['value'], '標答': g, '拒因': r1['拒因']})
            if pid in ('train-575', 'train-575#r1') or (nm == 'W109有表未證書' and 'W109' in json.dumps(r1['逐句']) and (len(ex) < 6)):
                ex[pid] = {'q': q, '標答': g, '多路': r1, '構式單路': {k: r0[k] for k in ('status', 'value', '拒因')}}
        res[nm] = {'題': len(L), '計數': dict(sorted(c.items())), '變化': rows, **({'只開構式＝構式純程式（逐題同）': f'{same}/{len(L)}'} if nm != 'W109有表未證書' else {})}
        print(nm, json.dumps(res[nm]['計數'], ensure_ascii=False), round(time.time() - t0), flush=True)
    res['例'] = ex
    (HERE / 'result_逐句多路.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
