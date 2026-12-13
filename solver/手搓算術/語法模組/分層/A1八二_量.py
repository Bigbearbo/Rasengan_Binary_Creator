# -*- coding: utf-8 -*-
import os
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
for p in (HERE.parent, HERE, HERE.parent / '英文階梯'):
    sys.path.insert(0, str(p))
保留 = ('驗收半', '隨機驗收')

def 主():
    a = sys.argv
    尺們 = (a[a.index('--尺') + 1] if '--尺' in a else '隨機開發,尺二,開發,外池,NIM,變形卡,驗收半,隨機驗收').split(',')
    import A1倍數表_量 as 倍
    import 英文讀解
    import 英文讀解_A1八十 as B
    import 英文讀解_A1八二 as C
    for 名 in 尺們:
        if 名 in 保留:
            import 引擎
            L = [(x[0], x[1], x[2]) for x in 引擎.題集(名)]
        else:
            L = [(x[0], x[1], x[2]) for x in 倍.題們(名)]
        中, 變 = (0, {})
        for 號, q, g in L:
            try:
                ss = B._句(B._正規(q))
                hit = any((P.match(t.strip().rstrip('.!')) for t in ss[:-1] for P in C._率式))
            except Exception:
                hit = False
            if not hit:
                continue
            中 += 1
            結 = []
            for v in ('0', '1'):
                os.environ['A1八二'] = v
                r = 英文讀解.解(q)
                結.append(str(r.get('value')) if r.get('status') == 'ok' else '拒')
            os.environ.pop('A1八二', None)
            判 = ['拒' if x == '拒' else '對' if 倍._判(名, x, g, []) == '對' else '錯' for x in 結]
            k = f'{判[0]}→{判[1]}'
            變[k] = 變.get(k, 0) + 1
            if 名 not in 保留 and 判[0] != 判[1]:
                print('  ', 名, 號, 結, '標答', g)
        print(f'{名}：{len(L)} 題，觸發 {中}，變化 {變}', flush=True)
if __name__ == '__main__':
    主()
