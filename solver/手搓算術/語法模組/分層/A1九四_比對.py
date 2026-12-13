# -*- coding: utf-8 -*-
import json
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import A1八七_量 as 量87
_參 = 量87._參

def 舊(q):
    return (None, None, None)

def DP(q, 要九四=True):
    import 英文讀解_A1八七 as z87
    import 英文讀解_A1八八 as z88
    import 英文讀解_A1八九 as z89
    import 英文讀解_A1九十 as z90
    import 英文讀解_A1九一 as z91
    import 英文讀解_A1九三 as z93
    鏈 = [z87, z88, z89, z90, z91, z93]
    if 要九四:
        import 英文讀解_A1九四 as z94
        鏈.append(z94)
    for z in 鏈:
        try:
            r = z.解(q)
        except Exception:
            r = None
        if r is not None:
            return (r['value'], z.__name__.replace('英文讀解_', ''), r['過程'][0])
    try:
        因 = z87.拒因(q)
    except Exception as e:
        因 = str(e)
    return (None, None, 因)

def main():
    尺們 = (_參('--尺') or '隨機開發,NIM,尺二,外池,開發').split(',')
    出 = _參('--出')
    f = open(出, 'w', encoding='utf-8') if 出 else None
    計 = Counter()
    要 = '--不要九四' not in sys.argv
    for 名 in 尺們:
        if 名 in 量87.保留:
            continue
        for x in 量87.題們(名):
            if (名, x[0]) in 量87.排除:
                continue
            q, g = (x[1], x[2])
            誰, v, 法 = 舊(q)
            if v is None or not 量87._同(v, g):
                continue
            d, 件, 說 = DP(q, 要)
            if d is None:
                j = 'DP拒'
            elif 量87._同(d, v):
                j = '同'
            else:
                j = '衝突'
            計[名, j] += 1
            計['合計', j] += 1
            if j != '同' or '--全' in sys.argv:
                print(f"[{j}] {名} {x[0]} {誰}={v} DP={d}({件})｜{(說 or '')[:120]}｜{q[:200]}", flush=True)
            if f:
                f.write(json.dumps({'尺': 名, '題號': x[0], '判': j, '舊': 誰, '舊法': 法, '舊答': str(v), 'DP': None if d is None else str(d), '件': 件, '說': 說, '題': q}, ensure_ascii=False) + '\n')
    for k in sorted(計):
        print(k, 計[k])
if __name__ == '__main__':
    main()
