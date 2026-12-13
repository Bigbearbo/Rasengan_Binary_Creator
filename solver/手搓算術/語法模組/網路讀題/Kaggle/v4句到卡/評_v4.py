# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
V2D = MOD / '讀題整合研究' / 'A方向' / '閱讀測驗v2'
sys.path.insert(0, str(V2D))
import 閱讀測驗v2 as M
import 寫法對齊 as W
Q = M.Q
D = HERE / '資料'

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]

def 拆(prompt):
    題 = prompt.split('Problem: ', 1)[1].split('\nSentence: ')[0]
    句 = prompt.split('\nSentence: ', 1)[1].split('\nCards:')[0]
    return (題, 句)

def 統(c):
    n = sum((c[k] for k in ('一致', '部分', '讀錯', '沒讀')))
    return {'句數': n, **{k: c[k] for k in ('一致', '部分', '讀錯', '沒讀')}, '對%': round(100 * c['一致'] / max(1, n), 1), '錯%': round(100 * c['讀錯'] / max(1, n), 1)}

def 判組(rows, preds, 金):
    題行 = collections.defaultdict(list)
    for r in rows:
        題行[r['pid']] += preds.get((r['pid'], r['n'], r.get('kind', '')), [])
    c關, c開, 逐 = (collections.Counter(), collections.Counter(), [])
    for r in rows:
        k = (r['pid'], r['n'], r.get('kind', ''))
        pl = preds.get(k, [])
        題, 句 = 拆(r['prompt'])
        g = 金(r)
        a = Q.判句(pl, g)
        if a is None:
            continue
        pl2 = [W.對齊一行(l, W.規則們, 句, 題, 題行[r['pid']])[0] for l in pl]
        b = Q.判句(pl2, g)
        c關[a] += 1
        c開[b] += 1
        逐.append({'題': r['pid'], '句號': r['n'], 'kind': r.get('kind', ''), '原句': 句, '讀出': pl, '卡': g, '嚴判': a, '嚴判(對齊開)': b})
    return ({'關': 統(c關), '開': 統(c開)}, 逐)
卡數 = '(?<![\\w./])\\d+(?![\\w.]|/\\d)'
句數 = '(?<![\\d.])\\d+(?:,\\d{3})*(?![\\d.])'

def 外來(讀出, 句):
    有 = {x.replace(',', '') for x in re.findall(句數, 句)}
    return sorted({x for l in 讀出 for x in re.findall(卡數, l) if x not in 有 and int(x) > 2})

def 外來統(逐, 取):
    n = len(逐)
    有 = [x for x in 逐 if 外來(取(x), x['原句'])]
    對淨 = sum((x['嚴判'] == '一致' and (not 外來(取(x), x['原句'])) for x in 逐))
    return {'句數': n, '有外來數%': round(100 * len(有) / max(1, n), 1), '一致且無外來數%': round(100 * 對淨 / max(1, n), 1)}

def 對照家外來():
    import 量_多家 as MD
    樣 = M._讀(M.樣本檔, None)['rows']
    全句 = {p['題']: p['全句'] for p in 樣}
    d = M.全讀()
    out = {}
    for 家 in ('nvidia/nemotron-3-ultra-550b-a55b:free', 'nim/minimaxai/minimax-m3.1-flash'):
        A = {k: v for k, v in d.get(f'a|{家}', {}).items() if v.get('回')}
        逐 = []
        for p in 樣:
            if p['題'] not in A:
                continue
            pl = MD.行們(A, p, 全句, True)
            r = Q.判句(pl, p['卡行'])
            if r is not None:
                逐.append({'原句': p['原句'], '讀出': pl, '嚴判': r})
        out[家.split('/')[-1]] = 外來統(逐, lambda x: x['讀出'])
    return out

def main(od):
    od = Path(od)
    dev, v2, var = (rd(D / 'dev.jsonl'), rd(D / 'v2.jsonl'), rd(D / 'var.jsonl'))
    log = json.loads((od / 'log.json').read_text(encoding='utf-8')) if (od / 'log.json').exists() else {}
    for pf in sorted(od.glob('pred_*.jsonl')):
        tag = pf.stem[5:]
        P = {}
        for x in rd(pf):
            P[x['set'], x['pid'], x['n'], x['kind']] = [l.strip() for l in x['pred'].splitlines() if l.strip()]

        def sub(s):
            return {(p, n, k): v for (ss, p, n, k), v in P.items() if ss == s}
        res = {'模型': tag, 'kernel': 'linhuijang/reader354-card4-train', 'log': log.get('jobs', {}).get(tag, {})}
        res['dev'], 逐dev = 判組(dev, sub('dev'), lambda r: r['completion'].split('\n'))
        res['dev']['完全相同%'] = round(100 * sum((sub('dev').get((r['pid'], r['n'], ''), []) == r['completion'].split('\n') for r in dev)) / len(dev), 1)
        res['v2'], 逐v2 = 判組(v2, sub('v2'), lambda r: r['gold'])
        res['var'], 逐var = 判組(var, sub('var'), lambda r: r['gold'])
        o = [x for x in 逐var if x['kind'] == 'orig']
        v = [x for x in 逐var if x['kind'] == 'var']
        乾淨 = {(r['pid'], r['n']) for r in var if r.get('kind') == 'var' and r.get('卡數全在句中')}

        def 變形(o, v):
            return {'原句對': sum((x['嚴判'] == '一致' for x in o)), '換數字對': sum((x['嚴判'] == '一致' for x in v)), '原句錯': sum((x['嚴判'] == '讀錯' for x in o)), '換數字錯': sum((x['嚴判'] == '讀錯' for x in v)), '對數': len(o), '原對→換後不對': [f"{a['題']}#{a['句號']}" for a, b in zip(o, v) if a['嚴判'] == '一致' and b['嚴判'] != '一致'], '原不對→換後對': [f"{a['題']}#{a['句號']}" for a, b in zip(o, v) if a['嚴判'] != '一致' and b['嚴判'] == '一致']}
        res['var'] = {'全部30對': 變形(o, v), '卡數全在句中': 變形([x for x in o if (x['題'], x['句號']) in 乾淨], [x for x in v if (x['題'], x['句號']) in 乾淨])}
        對照 = json.loads((V2D / 'result_多家_minimax.json').read_text(encoding='utf-8'))['對齊開']['各家']
        res['v2對照（對齊開，370 句）'] = {k.split('/')[-1]: {'對%': x['嚴判對%'], '錯%': x['嚴判錯%']} for k, x in 對照.items()}
        res['外來數（v2 370）'] = {'本模型': 外來統(逐v2, lambda x: x['讀出']), **對照家外來()}
        res['外來數（dev）'] = 外來統(逐dev, lambda x: x['讀出'])
        res['逐句_v2'] = 逐v2
        res['逐句_dev'] = 逐dev
        res['逐句_var'] = 逐var
        out = HERE / f'結果_v4_{tag}.json'
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        print(tag, json.dumps({k: res[k] for k in ('dev', 'v2', 'var', '外來數（v2 370）', '外來數（dev）', 'log')}, ensure_ascii=False, indent=0))
    print('對照', json.dumps(res['v2對照（對齊開，370 句）'], ensure_ascii=False))
if __name__ == '__main__':
    main(sys.argv[1])
