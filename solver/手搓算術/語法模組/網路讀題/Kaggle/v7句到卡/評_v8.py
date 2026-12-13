# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
K = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(K.parents[1] / '分層'))
sys.path.insert(0, str(K / 'v6句到卡'))
sys.path.insert(0, str(K / 'v5句到卡'))
import 逐句量尺 as Q
import 正規化金卡 as N
from 評_v6 import 時標, 時間
from 建資料_v5 import 拆, 外來
時間.add('end')
D = HERE / 'v8資料'
if '--v9' in sys.argv:
    sys.argv.remove('--v9')
    D = HERE / 'v9資料'
後綴 = '_v9金卡' if D.name == 'v9資料' else ''

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]

def 問標(lines):
    import collections
    from 評_v6 import 參數
    c = collections.Counter()
    for l in lines:
        l = l.strip()
        if l.startswith('ask('):
            _, a = 參數(l)
            if a:
                _, b = 參數(a[0])
                c[b[3].strip().lower() if len(b) == 4 else ''] += 1
    return c

def 判(讀, 卡):
    a = Q.判句(讀, 卡)
    if a is None:
        return (None, None)
    錯 = a == '一致' and (時標(讀) != 時標(卡) or (bool(問標(卡)) and 問標(讀) != 問標(卡)))
    return (a, '讀錯' if 錯 else a)

def 組判(rows, P, 金):
    逐 = []
    for r in rows:
        句 = 拆(r['prompt'])[1]
        讀 = N.正規v8(P.get((r['pid'], r['n'], r.get('kind', '')), []), 句)
        a, b = 判(讀, 金(r))
        if a is None:
            continue
        逐.append({'題': r['pid'], '句號': r['n'], 'kind': r.get('kind', ''), '原句': 句, '讀出': 讀, '卡': 金(r), '寬判': a, '新嚴': b})
    n = len(逐)
    統 = {'句數': n, **{f'{k}{t}%': round(100 * sum((x[k] == v for x in 逐)) / max(1, n), 1) for k in ('寬判', '新嚴') for t, v in (('對', '一致'), ('錯', '讀錯'))}, '外來數%（新尺）': round(100 * sum((bool(外來(x['讀出'], x['原句'])) for x in 逐)) / max(1, n), 1)}
    return (統, 逐)

def 變形(逐):
    o = [x for x in 逐 if x['kind'] == 'orig']
    v = [x for x in 逐 if x['kind'] == 'var']
    return {'對數': len(o), '原句對': sum((x['新嚴'] == '一致' for x in o)), '換數字對': sum((x['新嚴'] == '一致' for x in v)), '原對→換後不對': [f"{a['題']}#{a['句號']}" for a, b in zip(o, v) if a['新嚴'] == '一致' and b['新嚴'] != '一致']}

def main(paths):
    dev, v2, var, var10 = (rd(D / 'dev.jsonl'), rd(D / 'v2.jsonl'), rd(D / 'var.jsonl'), rd(D / 'var10.jsonl'))
    files = []
    for p in map(Path, paths):
        files += sorted(p.glob('pred_*.jsonl')) if p.is_dir() else [p]
    摘 = {}
    for pf in files:
        tag = pf.parent.name.replace('reader354_', '') + '_' + pf.stem[5:]
        P = {}
        for x in rd(pf):
            P.setdefault(x['set'], {})[x['pid'], x['n'], x['kind']] = [l.strip() for l in x['pred'].splitlines() if l.strip()]
        res = {'pred': str(pf)}
        res['dev'], 逐dev = 組判(dev, P.get('dev', {}), lambda r: r['completion'].split('\n'))
        res['v2'], 逐v2 = 組判(v2, P.get('v2', {}), lambda r: r['gold'])
        _, 逐var = 組判(var, P.get('var', {}), lambda r: r['gold'])
        乾淨 = {(r['pid'], r['n']) for r in var if r.get('kind') == 'var' and r.get('卡數全在句中')}
        res['var卡數全在句中'] = 變形([x for x in 逐var if (x['題'], x['句號']) in 乾淨])
        if 'var10' in P:
            _, 逐v10 = 組判(var10, P['var10'], lambda r: r['gold'])
            res['var10'] = 變形(逐v10)
        res['逐句_v2'] = 逐v2
        res['逐句_dev'] = 逐dev
        (HERE / f'結果_v8_{tag}{後綴}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        摘[tag] = {k: res[k] for k in ('dev', 'v2', 'var卡數全在句中') if k in res}
    print(json.dumps(摘, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main(sys.argv[1:])
