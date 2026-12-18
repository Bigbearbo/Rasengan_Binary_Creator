# -*- coding: utf-8 -*-
import argparse, os, sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, MOD)
os.chdir(MOD)
import 每句出事實 as M, 指揮前置 as 指

def 主():
    ap = argparse.ArgumentParser()
    ap.add_argument('題')
    ap.add_argument('--卡', default='')
    a = ap.parse_args()
    看 = set(filter(None, a.卡.split(',')))
    q = 指.題面正規化(a.題)
    print(q)

    def 包句(n, f):

        def g(r, i, s):
            x = f(r, i, s)
            print(f'  句{i} {n} → {x}  | {s[:70]}')
            return x
        return g

    def 包問(n, f):

        def g(r, s):
            print(f"  問 {n}：見 {getattr(r, '見', None)} 未接 {getattr(r, '未接', None)}")
            for e in r.簿.事實:
                print('     ', e)
            x = f(r, s)
            print(f'  問 {n} → {x}')
            return x
        return g
    M._句讀者快 = [(n, 包句(n, f) if not 看 or n in 看 else f) for n, f in M._句讀者們()]
    M._問讀者快 = [(n, 包問(n, f) if not 看 or n in 看 else f) for n, f in M._問讀者們()]
    簿, 因 = M.讀(q)
    print('因', 因)
    if 簿:
        for e in 簿.事實:
            print(' ', e)
if __name__ == '__main__':
    主()
