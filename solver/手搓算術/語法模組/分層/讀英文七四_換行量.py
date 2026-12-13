# -*- coding: utf-8 -*-
import os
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
import 讀英文七一_量 as 量71

def main():
    import 英文讀解 as Y

    def 跑(v, q):
        os.environ['英文讀解_七四換行'] = v
        try:
            return Y.解(q) or {}
        finally:
            os.environ.pop('英文讀解_七四換行', None)
    計 = Counter()
    for 名 in (量87._參('--尺') or '隨機開發,外池,變形卡').split(','):
        if 名 in 量87.保留:
            continue
        import 讀英文七二_量 as 量72
        L = [x for x in 量72._題們(名) if (名, x[0]) not in 量87.排除 and '\n' in x[1]]
        print(f'{名}：觸發 {len(L)}', flush=True)
        for x in L:
            號, q, g = (x[0], x[1], x[2])
            a, ja = 量72._判(名, 跑('0', q), g)
            b, jb = 量72._判(名, 跑('1', q), g)
            計[名, f'{ja}→{jb}'] += 1
            if a != b or ja != jb:
                print(f"  [{ja}→{jb}] {名} {號} {a}→{b} 標={(g if not isinstance(g, dict) else g.get('期望'))}｜{q[-120:]!r}", flush=True)
    for k in sorted(計):
        print(k, 計[k])
if __name__ == '__main__':
    main()
