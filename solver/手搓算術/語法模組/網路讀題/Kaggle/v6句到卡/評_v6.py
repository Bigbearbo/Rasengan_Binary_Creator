# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
K = HERE.parent
sys.path.insert(0, str(K / 'v4句到卡'))
sys.path.insert(0, str(K / 'v5句到卡'))
import 評_v4 as E
from 評_v5 import 外來雙, 變形
D4, D5, D = (K / 'v4句到卡' / '資料', K / 'v5句到卡' / '資料', HERE / '資料')
rd = E.rd
時間 = {'start', 'before', 'now', 'end', 'after', 'final', 'already'}

def 參數(s):
    i = s.find('(')
    if i < 0:
        return ('', [])
    d, cur, out = (0, '', [])
    for ch in s[i + 1:]:
        if ch == '(':
            d += 1
        elif ch == ')':
            if d == 0:
                out.append(cur.strip())
                break
            d -= 1
        elif ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
            continue
        cur += ch
    return (s[:i].strip(), out)

def 時標(行們):
    c = collections.Counter()
    for l in 行們:
        p, a = 參數(re.sub('\\s+".*$', '', l))
        if p == 'have' and len(a) == 4 and (a[3] in 時間):
            c[a[3]] += 1
    return c

def 新嚴(x):
    if x['嚴判'] != '一致':
        return x['嚴判']
    return '一致' if 時標(x['讀出']) == 時標(x['卡']) else '讀錯'

def 統(逐):
    c = collections.Counter((x['嚴判'] for x in 逐))
    c2 = collections.Counter((新嚴(x) for x in 逐))
    n = len(逐)
    return {'句數': n, '寬判對%': round(100 * c['一致'] / max(1, n), 1), '寬判錯%': round(100 * c['讀錯'] / max(1, n), 1), '新嚴對%': round(100 * c2['一致'] / max(1, n), 1), '新嚴錯%': round(100 * c2['讀錯'] / max(1, n), 1), '因時標改判': c['一致'] - c2['一致']}

def main(od):
    od = Path(od)
    dev, v2, var, var10, syn = (rd(D4 / 'dev.jsonl'), rd(D4 / 'v2.jsonl'), rd(D4 / 'var.jsonl'), rd(D5 / 'var10.jsonl'), rd(D / 'syn_eval.jsonl'))
    log = json.loads((od / 'log.json').read_text(encoding='utf-8')) if (od / 'log.json').exists() else {}
    舊 = {}
    for 名, f in (('v4', K / 'v4句到卡' / '結果_v4_15B.json'), ('v5', K / 'v5句到卡' / '結果_v5_15B.json')):
        r = json.loads(f.read_text(encoding='utf-8'))
        舊[名] = {'dev': 統(r['逐句_dev']), 'v2': 統(r['逐句_v2'])}
    摘 = {'舊版重算': 舊}
    for pf in sorted(od.glob('pred_*.jsonl')):
        tag = pf.stem[5:]
        P = {}
        for x in rd(pf):
            P[x['set'], x['pid'], x['n'], x['kind']] = [l.strip() for l in x['pred'].splitlines() if l.strip()]

        def sub(s):
            return {(p, n, k): v for (ss, p, n, k), v in P.items() if ss == s}
        res = {'模型': tag, 'kernel': 'linhuijang/reader354-card6-train', 'log': log.get('jobs', {}).get(tag, {}), 'n_train': log.get('n_train')}
        _, 逐dev = E.判組(dev, sub('dev'), lambda r: r['completion'].split('\n'))
        _, 逐v2 = E.判組(v2, sub('v2'), lambda r: r['gold'])
        _, 逐var = E.判組(var, sub('var'), lambda r: r['gold'])
        _, 逐var10 = E.判組(var10, sub('var10'), lambda r: r['gold'])
        _, 逐syn = E.判組(syn, sub('syn'), lambda r: r['completion'].split('\n'))
        乾淨 = {(r['pid'], r['n']) for r in var if r.get('kind') == 'var' and r.get('卡數全在句中')}
        res['只在真題上'] = {'dev': 統(逐dev), 'v2': 統(逐v2)}
        res['syn（合成留出）'] = 統(逐syn)
        res['var卡數全在句中'] = 變形([x for x in 逐var if (x['題'], x['句號']) in 乾淨])
        res['var10'] = 變形(逐var10)
        新var = [{**x, '嚴判': 新嚴(x)} for x in 逐var if (x['題'], x['句號']) in 乾淨]
        res['var卡數全在句中（新嚴）'] = 變形(新var)
        res['外來數（v2 370）'] = 外來雙(逐v2)
        res['外來數（dev）'] = 外來雙(逐dev)
        res['盯的兩句'] = [x for x in 逐var if f"{x['題']}#{x['句號']}" in ('train-3466#4', 'train-2281#1')]
        res['舊版重算'] = 舊
        res['逐句_v2'] = 逐v2
        res['逐句_dev'] = 逐dev
        res['逐句_var'] = 逐var
        res['逐句_var10'] = 逐var10
        res['逐句_syn'] = 逐syn
        (HERE / f'結果_v6_{tag}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        摘[tag] = {k: res[k] for k in ('只在真題上', 'syn（合成留出）', 'var卡數全在句中', 'var卡數全在句中（新嚴）', 'var10', '外來數（v2 370）', '外來數（dev）', 'log')}
    print(json.dumps(摘, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main(sys.argv[1])
