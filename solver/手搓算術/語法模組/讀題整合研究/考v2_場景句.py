# -*- coding: utf-8 -*-
import collections, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 考v2_程式讀題 as X
M, P = (X.M, X.M.P)

def main():
    half = sys.argv[1]
    show = '顯示' in sys.argv
    if half == 'C':
        exam = json.loads((HERE / '考卷v3_保留C.json').read_text(encoding='utf-8'))
        keep = {x['原'] for x in exam['題']}
    else:
        sp = json.loads((HERE / '考卷v2_AB切分.json').read_text(encoding='utf-8'))
        keep = set(sp[half])
        exam = json.loads((HERE / '考卷v2.json').read_text(encoding='utf-8'))
    moth = {m['id']: m for m in exam['母題']}
    rows = [(p, '原', moth[p]['原題'], moth[p]['標答'], p) for p in sorted(keep, key=lambda s: int(s.split('-')[1]))] + [(x['id'], '改', x['改寫'], x['標答'], x['原']) for x in exam['題'] if x['原'] in keep]
    per = {}
    t0 = time.time()
    for rid, typ, q, g, mo in rows:
        res = {}
        for on in (False, True):
            M.說法正規化強制 = True
            M.場景句強制 = on
            a = X.主線(q)
            res['開' if on else '關'] = {'判': X.judge(a['status'], a['value'], g), 'value': a['value'], '路由': a['路由'], 'lines': a.get('lines')}
        q2, lg = P.說法正規化(q)
        per[rid] = {'型': typ, '母': mo, '標答': g, **res, '改寫': q2 if lg else None, '規則': [x[0] for x in lg]}
        if show and typ == '改':
            print(f"== {rid} 關{res['關']['判']} 開{res['開']['判']}（{res['開']['value']}／{g}）{[x[0] for x in lg]}")
            print('   ', q2)
    out = {'半': half, '題數': len(rows), '秒': round(time.time() - t0)}
    for typ in ('原', '改'):
        for k in ('關', '開'):
            out[f'{typ}_{k}'] = dict(collections.Counter((r[k]['判'] for r in per.values() if r['型'] == typ)))
    out['對變錯'] = [k for k, r in per.items() if r['關']['判'] == '對' and r['開']['判'] != '對']
    out['新錯'] = [k for k, r in per.items() if r['關']['判'] != '錯' and r['開']['判'] == '錯']
    out['新對'] = [k for k, r in per.items() if r['關']['判'] != '對' and r['開']['判'] == '對']
    out['逐題'] = per
    (HERE / f'result_考v2_場景句_{half}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '逐題'}, ensure_ascii=False))
if __name__ == '__main__':
    main()
