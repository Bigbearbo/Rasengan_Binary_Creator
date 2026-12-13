# -*- coding: utf-8 -*-
import collections, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', HERE):
    sys.path.insert(0, str(p))
import 逐句多路 as M
import 填表讀題 as T
import 填表_G1影子 as F
import 考v2_程式讀題 as X2
judge, 主線 = (X2.judge, X2.主線)

def main():
    t0 = time.time()
    M.說法正規化強制 = True
    exam = json.loads((HERE / '考卷v3_保留C.json').read_text(encoding='utf-8'))
    used = sorted({x['原'] for x in exam['題']}, key=lambda s: int(s.split('-')[1]))
    moth = {m['id']: m for m in exam['母題']}
    rows = [(p, '原', moth[p]['原題'], moth[p]['標答'], p) for p in used] + [(x['id'], '改', x['改寫'], x['標答'], x['原']) for x in exam['題']]
    cands = F.算候選({rid: q for rid, _, q, _, _ in rows}, cache_path=HERE / '考卷v3_G1候選.json')
    print('G1 候選算完', round(time.time() - t0), flush=True)
    per = {}
    for rid, typ, q, g, mo in rows:
        a = 主線(q)
        b = F.套用(T.出表(q), {'status': 'refused', 'value': None, '拒答原因': '無表（只看 G1）'}, cands[rid])
        per[rid] = {'型': typ, '母': mo, '標答': g, '主線': {**a, '判': judge(a['status'], a['value'], g)}, 'G1': {'status': b['status'], 'value': b.get('value'), '判': judge(b['status'], b.get('value'), g), '狀態': b['G1影子'].get('狀態'), '候選': b['G1影子'].get('候選')}}
    M.說法正規化強制 = None
    out = {'作者': 'Claude子代理-考卷v3保留集', '日期': time.strftime('%Y-%m-%d'), '說明': __doc__.strip().split('\n')[1:3], '母題數（有改寫的）': len(used), '改寫數': len(exam['題']), '注意': '母題就是挑主線原題答對的，主線原題全對是構造使然；看點是 原對→改寫仍對。'}
    for ent in ('主線', 'G1'):
        c = {'原': collections.Counter(), '改': collections.Counter()}
        for r in per.values():
            c[r['型']][r[ent]['判']] += 1
        keep = [r for r in per.values() if r['型'] == '改' and per[r['母']][ent]['判'] == '對']
        still = sum((r[ent]['判'] == '對' for r in keep))
        out[ent] = {'原題': dict(c['原']), '改寫': dict(c['改']), '原題對→改寫仍對': f'{still}/{len(keep)}' + (f'（{still / len(keep):.0%}）' if keep else ''), '原→改 交叉': dict(collections.Counter((f"{per[r['母']][ent]['判']}→{r[ent]['判']}" for r in per.values() if r['型'] == '改'))), '錯題': [{'題': k, '值': r[ent]['value'], '標答': r['標答'], **({'路由': r[ent].get('路由')} if ent == '主線' else {'狀態': r[ent]['狀態']})} for k, r in per.items() if r[ent]['判'] == '錯'], '路由／狀態': dict(collections.Counter(((r[ent].get('路由') if ent == '主線' else r[ent]['狀態']) or '?' for r in per.values())))}
    out['逐題'] = per
    (HERE / 'result_考v3_保留C.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: {kk: vv for kk, vv in out[k].items() if kk != '錯題'} for k in ('主線', 'G1')}, ensure_ascii=False, default=str))
if __name__ == '__main__':
    main()
