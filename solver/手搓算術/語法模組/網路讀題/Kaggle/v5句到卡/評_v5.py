# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
V4D = HERE.parent / 'v4句到卡'
sys.path.insert(0, str(V4D))
import 評_v4 as E
D, D4 = (HERE / '資料', V4D / '資料')
rd = E.rd
sys.path.insert(0, str(HERE))
from 建資料_v5 import 外來 as 外來新

def 外來雙(逐):
    n = len(逐)
    舊 = sum((bool(E.外來(x['讀出'], x['原句'])) for x in 逐))
    新 = sum((bool(外來新(x['讀出'], x['原句'])) for x in 逐))
    淨 = sum((x['嚴判'] == '一致' and (not 外來新(x['讀出'], x['原句'])) for x in 逐))
    return {'句數': n, '外來數%（舊尺）': round(100 * 舊 / max(1, n), 1), '外來數%（新尺）': round(100 * 新 / max(1, n), 1), '一致且無外來數%（新尺）': round(100 * 淨 / max(1, n), 1)}

def 變形(逐):
    o = [x for x in 逐 if x['kind'] == 'orig']
    v = [x for x in 逐 if x['kind'] == 'var']
    return {'對數': len(o), '原句對': sum((x['嚴判'] == '一致' for x in o)), '換數字對': sum((x['嚴判'] == '一致' for x in v)), '換數字錯': sum((x['嚴判'] == '讀錯' for x in v)), '原對→換後不對': [f"{a['題']}#{a['句號']}" for a, b in zip(o, v) if a['嚴判'] == '一致' and b['嚴判'] != '一致']}

def main(od):
    od = Path(od)
    dev, v2, var, var10 = (rd(D4 / 'dev.jsonl'), rd(D4 / 'v2.jsonl'), rd(D4 / 'var.jsonl'), rd(D / 'var10.jsonl'))
    log = json.loads((od / 'log.json').read_text(encoding='utf-8')) if (od / 'log.json').exists() else {}
    v4 = json.loads((V4D / '結果_v4_15B.json').read_text(encoding='utf-8'))
    v4對照 = {'dev': v4['dev']['關'], 'v2': v4['v2']['關'], '外來v2': 外來雙(v4['逐句_v2']), '外來dev': 外來雙(v4['逐句_dev']), 'var卡數全在句中': v4['var']['卡數全在句中']}
    if (od / 'pred_v4_var10.jsonl').exists():
        P4 = {(x['pid'], x['n'], x['kind']): [l.strip() for l in x['pred'].splitlines() if l.strip()] for x in rd(od / 'pred_v4_var10.jsonl')}
        _, 逐 = E.判組(var10, P4, lambda r: r['gold'])
        v4對照['var10'] = 變形(逐)
        v4對照['逐句_var10'] = 逐
    if (od / 'v4_train_flag.jsonl').exists():
        F = rd(od / 'v4_train_flag.jsonl')
        v4對照['train外來數句'] = {'句數': len(F), '有外來數': sum((bool(x['外來']) for x in F)), '完全相同': sum((x['完全相同'] for x in F)), '例': [x for x in F if x['外來']][:5]}
    for pf in sorted(od.glob('pred_*.jsonl')):
        tag = pf.stem[5:]
        if tag.startswith('v4'):
            continue
        P = {}
        for x in rd(pf):
            P[x['set'], x['pid'], x['n'], x['kind']] = [l.strip() for l in x['pred'].splitlines() if l.strip()]

        def sub(s):
            return {(p, n, k): v for (ss, p, n, k), v in P.items() if ss == s}
        res = {'模型': tag, 'kernel': 'linhuijang/reader354-card5-train', 'log': log.get('jobs', {}).get(tag, {}), 'stage0': log.get('stage0', {}), 'train': log.get('train'), '加': log.get('加')}
        res['dev'], 逐dev = E.判組(dev, sub('dev'), lambda r: r['completion'].split('\n'))
        res['v2'], 逐v2 = E.判組(v2, sub('v2'), lambda r: r['gold'])
        _, 逐var = E.判組(var, sub('var'), lambda r: r['gold'])
        乾淨 = {(r['pid'], r['n']) for r in var if r.get('kind') == 'var' and r.get('卡數全在句中')}
        res['var卡數全在句中'] = 變形([x for x in 逐var if (x['題'], x['句號']) in 乾淨])
        _, 逐var10 = E.判組(var10, sub('var10'), lambda r: r['gold'])
        res['var10'] = 變形(逐var10)
        res['外來數（v2 370）'] = 外來雙(逐v2)
        res['外來數（dev）'] = 外來雙(逐dev)
        res['v4對照'] = v4對照
        res['逐句_v2'] = 逐v2
        res['逐句_dev'] = 逐dev
        res['逐句_var'] = 逐var
        res['逐句_var10'] = 逐var10
        out = HERE / f'結果_v5_{tag}.json'
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        print(tag, json.dumps({k: res[k] for k in ('dev', 'v2', 'var卡數全在句中', 'var10', '外來數（v2 370）', '外來數（dev）', 'log', '加')}, ensure_ascii=False, indent=0))
    print('v4', json.dumps({k: v for k, v in v4對照.items() if not k.startswith('逐') and k != 'train外來數句'}, ensure_ascii=False))
if __name__ == '__main__':
    main(sys.argv[1])
