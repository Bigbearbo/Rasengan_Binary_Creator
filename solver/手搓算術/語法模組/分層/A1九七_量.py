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
import A1九四_比對 as 比
_參 = 量87._參

def _判(v, g):
    if v is None:
        return '拒'
    if isinstance(g, dict) and str(g.get('期望')) == '拒':
        return '錯'
    return '對' if 量87._同(v, g) else '錯'

def _Orca():
    import A1九六_量 as 量96
    return [('Orca批8', i, q, g) for i, q, g in 量96.批八()]

def 離線():
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')
    計 = Counter()
    題組 = []
    for 名 in 尺們:
        if 名 in 量87.保留:
            continue
        for x in 量87.題們(名):
            if (名, x[0]) in 量87.排除:
                continue
            題組.append((名, x[0], x[1], x[2]))
    題組 += _Orca()
    for 名, 號, q, g in 題組:
        os.environ['A1九七'] = '1'
        a = 比.DP(q, 要九四=True)
        os.environ['A1九七'] = '0'
        b = 比.DP(q, 要九四=True)
        ja, jb = (_判(a[0], g), _判(b[0], g))
        計[名, jb, ja] += 1
        if a[0] != b[0]:
            print(f"  {名} {號} 關={b[0]}({jb}) 開={a[0]}({ja})｜{(a[2] or '')[:120]}｜{q[:160]}", flush=True)
    os.environ.pop('A1九七', None)
    for 名 in dict.fromkeys((x[0] for x in 題組)):
        轉 = {k[1:]: v for k, v in 計.items() if k[0] == 名 and k[1] != k[2]}
        關 = [sum((v for k, v in 計.items() if k[0] == 名 and k[1] == j)) for j in ('對', '錯', '拒')]
        開 = [sum((v for k, v in 計.items() if k[0] == 名 and k[2] == j)) for j in ('對', '錯', '拒')]
        print(f'{名}（DP 鏈 對/錯/拒）：關 {關[0]}/{關[1]}/{關[2]}｜開 {開[0]}/{開[1]}/{開[2]}｜轉移 ' + ('、'.join((f'{a}→{b} {v}' for (a, b), v in 轉.items())) or '無'))

def 單項():
    import 英文讀解_A1九七 as z97
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')
    計 = Counter()
    for 名 in 尺們:
        if 名 in 量87.保留:
            continue
        for x in 量87.題們(名):
            if (名, x[0]) in 量87.排除 or not z97.單項改寫(x[1]):
                continue
            a = 比.DP(x[1], 要九四=True)
            if a[0] is not None:
                計[名, 'DP 已答'] += 1
                continue
            r = z97.解單項(x[1], lambda t: 比.DP(t, 要九四=True))
            j = _判(None if r is None else r[0], x[2])
            計[名, j] += 1
            if j != '拒' or '--全' in sys.argv:
                print(f'  [{j}] {名} {x[0]} 答={(None if r is None else r[0])}｜{x[1][:160]}', flush=True)
    for k in sorted(計):
        print(k, 計[k])

def 九八():
    import 英文讀解
    import 英文讀解_A1九七 as z97
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')
    計 = Counter()
    題組 = []
    for 名 in 尺們:
        if 名 in 量87.保留:
            continue
        for x in 量87.題們(名):
            if (名, x[0]) in 量87.排除:
                continue
            題組.append((名, x[0], x[1], x[2]))
    if '--不要Orca' not in sys.argv:
        題組 += _Orca()
    for 名, 號, q, g in 題組:
        try:
            x = z97.算(q)
        except Exception as e:
            print(f'  [例外] {名} {號} {e}', flush=True)
            continue
        if not x:
            continue
        j = _判(x[0], g)
        計[名, x[2], j] += 1
        print(f"  [{j}] {名} {號} {x[2]} 答={x[0]} 標={(g if not isinstance(g, dict) else g.get('期望'))}｜{q[:150]}", flush=True)
    for k in sorted(計):
        print(k, 計[k])
if __name__ == '__main__':
    if '--九八' in sys.argv:
        九八()
    elif '--單項' in sys.argv:
        單項()
    else:
        離線()
