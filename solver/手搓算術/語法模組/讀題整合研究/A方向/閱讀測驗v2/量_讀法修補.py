# -*- coding: utf-8 -*-
import collections, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 閱讀測驗v2 as M
import 寫法對齊 as W
Q = M.Q
家們 = ['nvidia/nemotron-3-ultra-550b-a55b:free', M.QWEN, 'nim/minimaxai/minimax-m3.1-flash']

def 跑(開, rows, A, 判):
    c = collections.Counter()
    逐 = {}
    用 = collections.Counter()
    例 = []
    for p in rows:
        L = A[p['題']].get('行') or {}
        pl = L.get(str(p['句號'])) or L.get(p['句號']) or []
        全行 = [l for v in L.values() for l in v]
        原文 = ' '.join(p['全句'])
        新 = []
        for l in pl:
            x, r = W.對齊一行(l, 開, p['原句'], 原文, 全行)
            新.append(x)
            for k in (r or '').split('+'):
                if k in W.修補們:
                    用[k] += 1
                    例.append((p['題'], p['句號'], p['原句'], l, x))
        r = 判(新, p['卡行'])
        if r is None:
            continue
        c[r] += 1
        逐[f"{p['題']}#{p['句號']}"] = r
    n = sum(c.values())
    return ({'句數': n, '一致': c['一致'], '部分': c['部分'], '讀錯': c['讀錯'], '沒讀': c['沒讀'], '對%': round(100 * c['一致'] / n, 1), '錯%': round(100 * c['讀錯'] / n, 1), '修補次數': dict(用)}, 逐, 例)

def 變(前, 後):
    return dict(collections.Counter((f'{前[k]}→{v}' for k, v in 後.items() if 前.get(k) != v)))

def main():
    樣 = M._讀(M.樣本檔, None)
    rows = 樣['rows']
    d = M.全讀()
    out = {}
    for 家 in 家們:
        A = {k: v for k, v in d.get(f'a|{家}', {}).items() if v.get('回')}
        rs = [p for p in rows if p['題'] in A]
        if not rs:
            continue
        res = {}
        基, 基逐, _ = 跑(W.規則們, rs, A, Q.判句)
        res['基準 N6（嚴判）'] = 基
        res['基準 N6（寬判）'] = 跑(W.規則們, rs, A, M.判寬)[0]
        for 修 in W.修補們:
            單, 單逐, 例 = 跑(W.規則們 + [修], rs, A, Q.判句)
            res[f'加 {修}'] = {**{k: 單[k] for k in ('一致', '部分', '讀錯', '對%', '錯%', '修補次數')}, '變化': 變(基逐, 單逐), '例': 例[:8]}
        全, 全逐, 全例 = 跑(W.規則們 + W.修補們, rs, A, Q.判句)
        res['加 全部修補'] = {**{k: 全[k] for k in ('一致', '部分', '讀錯', '對%', '錯%', '修補次數')}, '變化': 變(基逐, 全逐)}
        res['加 全部修補（寬判）'] = 跑(W.規則們 + W.修補們, rs, A, M.判寬)[0]
        out[家] = res
        print(家, '句', 基['句數'], '基準', {k: 基[k] for k in ('一致', '部分', '讀錯')})
        for 修 in W.修補們 + ['全部修補']:
            x = res[f'加 {修}']
            print('   加', 修, {k: x[k] for k in ('一致', '部分', '讀錯', '修補次數')}, '變化', x['變化'])
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
