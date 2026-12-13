# -*- coding: utf-8 -*-
import collections, itertools, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 閱讀測驗v2 as M
import 寫法對齊 as W
Q = M.Q
U = 'nvidia/nemotron-3-ultra-550b-a55b:free'
NIM = sys.argv[2:] or ['nim/minimaxai/minimax-m3.1-flash', 'nim/z-ai/glm-5.3-flash']

def 行們(A, p, 全句, 開):
    L = A[p['題']].get('行') or {}
    pl = L.get(str(p['句號'])) or L.get(p['句號']) or []
    if not 開:
        return pl
    全行 = [l for v in L.values() for l in v]
    原文 = ' '.join(全句[p['題']])
    return [W.對齊一行(l, W.規則們, p['原句'], 原文, 全行)[0] for l in pl]

def main():
    樣 = M._讀(M.樣本檔, None)
    rows = 樣['rows']
    全句 = {p['題']: p['全句'] for p in rows}
    d = M.全讀()
    家們 = [U, M.QWEN] + [n for n in NIM if d.get(f'a|{n}')]
    A = {家: {k: v for k, v in d.get(f'a|{家}', {}).items() if v.get('回')} for 家 in 家們}
    共 = [p for p in rows if all((p['題'] in A[家] for 家 in 家們))]
    out = {'家們': 家們, '共同句數（所有家都有回）': len(共)}
    for 開 in (False, True):
        tag = '對齊開' if 開 else '對齊關'
        判 = {家: {} for 家 in 家們}
        讀 = {家: {} for 家 in 家們}
        單 = {}
        for 家 in 家們:
            c = collections.Counter()
            cw = collections.Counter()
            for p in 共:
                pl = 行們(A[家], p, 全句, 開)
                r = Q.判句(pl, p['卡行'])
                rw = M.判寬(pl, p['卡行'])
                if r is None:
                    continue
                k = f"{p['題']}#{p['句號']}"
                判[家][k] = r
                讀[家][k] = pl
                c[r] += 1
                cw[rw] += 1
            n = sum(c.values())
            單[家] = {'句數': n, '嚴判對%': round(100 * c['一致'] / n, 1), '嚴判錯%': round(100 * c['讀錯'] / n, 1), '寬判對%': round(100 * cw['一致'] / n, 1), '寬判錯%': round(100 * cw['讀錯'] / n, 1)}
        組 = {}
        鍵們 = sorted(set.intersection(*[set(判[家]) for 家 in 家們]))
        for r in range(2, len(家們) + 1):
            for 合 in itertools.combinations(家們, r):
                聯 = sum((any((判[x][k] == '一致' for x in 合)) for k in 鍵們))
                同 = [k for k in 鍵們 if all((讀[x][k] for x in 合)) and all((M.比(讀[合[0]][k], 讀[x][k]) == '一致' for x in 合[1:]))]
                同對 = sum((判[合[0]][k] == '一致' for k in 同))
                同錯 = sum((判[合[0]][k] == '讀錯' for k in 同))
                組['＋'.join((x.split('/')[-1] for x in 合))] = {'聯集對': 聯, '聯集對%': round(100 * 聯 / len(鍵們), 1), '一致句數': len(同), '一致時嚴判對%': round(100 * 同對 / max(1, len(同)), 1), '一致時嚴判錯%': round(100 * 同錯 / max(1, len(同)), 1)}
        out[tag] = {'判分句數': len(鍵們), '各家': 單, '組合': 組}
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'result_多家.json'
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])
if __name__ == '__main__':
    main()
