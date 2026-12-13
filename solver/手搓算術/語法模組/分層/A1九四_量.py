# -*- coding: utf-8 -*-
import json
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import A1八七_量 as 量87
保留 = 量87.保留
排除 = 量87.排除
_參, 題們 = (量87._參, 量87.題們)

def _本(q):
    import 英文讀解_A1九四 as z94
    try:
        v, 式, 說, 文, 名 = z94.算(q)
        return (v, f'{名}｜{說}｜{式}')
    except Exception:
        return (None, None)

def 離線():
    import A1九四_比對 as 比
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')
    計 = Counter()
    for 名 in 尺們:
        if 名 in 保留:
            continue
        for x in 題們(名):
            if (名, x[0]) in 排除:
                continue
            v, 說 = _本(x[1])
            if v is None:
                continue
            a = 比.DP(x[1], 要九四=False)[0]
            j = '對' if 量87._同(v, x[2]) else '錯'
            ja = '拒' if a is None else '對' if 量87._同(a, x[2]) else '錯'
            計[名, ja, j] += 1
            if j == '錯' or '--全' in sys.argv:
                print(f"  [{j}] {名} {x[0]} 鏈{ja} 本={v} 標={(x[2] if not isinstance(x[2], dict) else x[2].get('期望'))}｜{說[:160]}｜{x[1][:220]}", flush=True)
    for k in sorted(計):
        print(k, 計[k])

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收').split(',')
    解 = 服.遠端解(服.連線檔(), None, {})
    print(f'走服務：程式 {解.程式版[:12]}／規則 {解.規則版[:12]}', flush=True)
    t0 = time.time()
    階計, 計 = (Counter(), Counter())
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = []
            for x in L:
                if (名, x[0]) in 排除:
                    continue
                v, 說 = _本(x[1])
                if v is not None:
                    中.append((x, v, 說))
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x, 值, 說 in 中:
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
                    jb = 倍._判(名, 答b, g, [f'（A1九四：{說}）', f'答：{答b}'])
                t = f'{簡(ja)}→{簡(jb)}'
                if 名 in 保留:
                    階計[名, 階, '關', 簡(ja)] += 1
                    階計[名, 階, '開', 簡(jb)] += 1
                    continue
                計[名, t] += 1
                if t != '對→對':
                    print(f'  {名} {號} {t} 關={答a} 開={答b}｜{說[:100]}｜{q[:150]}', flush=True)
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
