# -*- coding: utf-8 -*-
import json
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
保留 = ('驗收半', '隨機驗收')
排除 = {('隨機開發', 'train-373')}

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 題們(名):
    import A1倍數表_量 as 倍
    if 名 in 保留:
        import 引擎
        return [(x[0], x[1], x[2], x[3]) for x in 引擎.題集(名)]
    return 倍.題們(名)

def _同(a, g):
    if isinstance(g, dict):
        return any((_同(a, x) for x in [g.get('期望')] + list(g.get('可接受') or []) if x not in (None, '拒')))
    try:
        return abs(float(Fraction(str(a))) - float(Fraction(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        return False

def 離線():
    import 英文讀解_A1八七 as 零
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')
    出 = _參('--出')
    f = open(出 + '_離線.jsonl', 'w', encoding='utf-8') if 出 else None
    計 = Counter()
    for 名 in 尺們:
        if 名 in 保留:
            continue
        for x in 題們(名):
            if (名, x[0]) in 排除:
                continue
            q, g = (x[1], x[2])
            try:
                值, 說 = 零.算(q)
            except 零._拒:
                continue
            except Exception as e:
                print('例外', 名, x[0], type(e).__name__, e)
                continue
            j = '對' if _同(值, g) else '錯'
            計[名, j] += 1
            if j == '錯' or '--全' in sys.argv:
                print(f'[{j}] {名} {x[0]} 答={值} 標={g}｜{說}｜{q[:160]}')
            if f:
                f.write(json.dumps({'尺': 名, '題號': x[0], '判': j, '答': str(值), '標': str(g), '說': 說, '題': q}, ensure_ascii=False) + '\n')
    for k in sorted(計):
        print(k, 計[k])

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    import 英文讀解_A1八七 as 零
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收').split(',')
    解 = 服.遠端解(服.連線檔(), None, {})
    print(f'走服務：程式 {解.程式版[:12]}／規則 {解.規則版[:12]}', flush=True)
    t0 = time.time()
    階計, 計 = (Counter(), Counter())
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = []
            for x in L:
                if (名, x[0]) in 排除:
                    continue
                try:
                    中.append((x, 零.算(x[1])))
                except Exception:
                    pass
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x, (值, 說) in 中:
                號, q, g = (x[0], x[1], x[2])
                階 = x[3] if 名 in 保留 and len(x) > 3 else ''
                try:
                    a = 解(q)
                except Exception as e:
                    print(f'服務失敗（停手）最後一題 {名} {號}：{e}', flush=True)
                    return
                答a = a['答'] if a['欄'] == '主' else None
                ja = 倍._判(名, 答a, g, a['步驟'])
                if 答a is not None:
                    答b, jb = (答a, ja)
                else:
                    答b = int(值) if 值.denominator == 1 else float(值)
                    jb = 倍._判(名, 答b, g, [f'（A1八七 通用問句：{說}）', f'答：{答b}'])
                簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
                t = f'{簡(ja)}→{簡(jb)}'
                if 名 in 保留:
                    階計[名, 階, '關', 簡(ja)] += 1
                    階計[名, 階, '開', 簡(jb)] += 1
                    continue
                計[名, t] += 1
                f.write(json.dumps({'尺': 名, '題號': 號, 't': t, '答關': None if 答a is None else str(答a), '答開': str(答b), '說': 說, '題': q}, ensure_ascii=False) + '\n')
                f.flush()
    print('== 非保留尺 觸發題 ==')
    for k in sorted(計):
        print(k, 計[k])
    print('== 保留尺 分階（只總數）==')
    for k in sorted(階計, key=str):
        print(k, 階計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--服務' in sys.argv:
        服務()
    else:
        離線()
