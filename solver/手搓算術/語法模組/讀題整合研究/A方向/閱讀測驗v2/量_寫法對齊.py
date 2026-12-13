# -*- coding: utf-8 -*-
import collections, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 閱讀測驗v2 as M
import 寫法對齊 as W
Q = M.Q
家們 = ['nvidia/nemotron-3-ultra-550b-a55b:free', M.QWEN]

def 跑(開, rows, A, 全句, 判):
    c = collections.Counter()
    逐 = {}
    用 = collections.Counter()
    for p in rows:
        L = A[p['題']].get('行') or {}
        pl = L.get(str(p['句號'])) or L.get(p['句號']) or []
        if 開:
            全行 = [l for v in L.values() for l in v]
            原文 = ' '.join(全句[p['題']])
            新 = []
            for l in pl:
                x, r = W.對齊一行(l, 開, p['原句'], 原文, 全行)
                新.append(x)
                用[r] += bool(r)
            pl = 新
        r = 判(pl, p['卡行'])
        if r is None:
            continue
        c[r] += 1
        逐[f"{p['題']}#{p['句號']}"] = r
    n = sum(c.values())
    return ({'句數': n, '一致': c['一致'], '部分': c['部分'], '讀錯': c['讀錯'], '沒讀': c['沒讀'], '對%': round(100 * c['一致'] / n, 1), '錯%': round(100 * c['讀錯'] / n, 1), '用到': dict(用)}, 逐)

def main():
    樣 = M._讀(M.樣本檔, None)
    rows = 樣['rows']
    全句 = {p['題']: p['全句'] for p in rows}
    d = M.全讀()
    out = {}
    for 家 in 家們:
        A = {k: v for k, v in d.get(f'a|{家}', {}).items() if v.get('回')}
        rs = [p for p in rows if p['題'] in A]
        res = {}
        關, 關逐 = 跑(None, rs, A, 全句, Q.判句)
        res['關（嚴判）'] = 關
        res['關（寬判）'] = 跑(None, rs, A, 全句, M.判寬)[0]
        全, 全逐 = 跑(W.規則們, rs, A, 全句, Q.判句)
        res['全開（嚴判）'] = 全
        res['全開（寬判）'] = 跑(W.規則們, rs, A, 全句, M.判寬)[0]
        res['全開 變化'] = dict(collections.Counter((f'{關逐[k]}→{v}' for k, v in 全逐.items() if 關逐.get(k) != v)))
        for r in W.規則們:
            單, 單逐 = 跑([r], rs, A, 全句, Q.判句)
            res[f'只開 {r}'] = {**{k: 單[k] for k in ('一致', '部分', '讀錯')}, '變化': dict(collections.Counter((f'{關逐[k]}→{v}' for k, v in 單逐.items() if 關逐.get(k) != v)))}
        out[家] = res
        print(家, '關', {k: 關[k] for k in ('一致', '部分', '讀錯', '對%', '錯%')}, '全開', {k: 全[k] for k in ('一致', '部分', '讀錯', '對%', '錯%')}, '寬判(關)', res['關（寬判）']['對%'], '寬判(開)', res['全開（寬判）']['對%'])
        print('   變化', res['全開 變化'])
        for r in W.規則們:
            print('   只開', r, res[f'只開 {r}'])
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
