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

def _鏈(q, 開):
    import 英文讀解_A1八七 as z87
    import 英文讀解_A1八八 as z88
    import 英文讀解_A1八九 as z89
    import 英文讀解_A1九十 as z90
    import 英文讀解_A1九一 as z91
    舊 = (z87._人守寬, z87._所求補開)
    z87._人守寬 = z87._所求補開 = bool(開)
    try:
        for z in (z87, z88, z89, z90, z91):
            try:
                r = z.解(q)
            except Exception:
                r = None
            if r is not None:
                return (r['value'], r['過程'])
        return (None, [])
    finally:
        z87._人守寬, z87._所求補開 = 舊

def _觸發(模式, q):
    if 模式 == '多指':
        import 英文讀解_A1九一 as z91
        return z91.多指(q)
    a, b = (_鏈(q, False)[0], _鏈(q, True)[0])
    return (a is None) != (b is None) or (a is not None and abs(float(a) - float(b)) > 1e-09)

def 離線():
    import A1倍數表_量 as 倍
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')
    計 = Counter()
    for 名 in 尺們:
        if 名 in 保留:
            continue
        for x in 題們(名):
            if (名, x[0]) in 排除 or not _觸發('DP', x[1]):
                continue
            a, sa = _鏈(x[1], False)
            b, sb = _鏈(x[1], True)
            ja = '拒' if a is None else '對' if 量87._同(a, x[2]) else '錯'
            jb = '拒' if b is None else '對' if 量87._同(b, x[2]) else '錯'
            計[名, f'{ja}→{jb}'] += 1
            print(f'  {名} {x[0]} {ja}→{jb} 關={a} 開={b}｜{(sb or sa)[:1]}｜{x[1][:160]}')
    for k in sorted(計):
        print(k, 計[k])

def 服務(模式):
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
            中 = [x for x in L if (名, x[0]) not in 排除 and _觸發(模式, x[1])]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x in 中:
                號, q, g = (x[0], x[1], x[2])
                階 = x[3] if 名 in 保留 and len(x) > 3 else ''
                try:
                    a = 解(q)
                except Exception as e:
                    print(f'服務失敗（停手）最後一題 {名} {號}：{e}', flush=True)
                    return
                v = a['答'] if a['欄'] == '主' else None
                步 = a['步驟']
                if 模式 == '多指':
                    答a, 步a = (v, 步)
                    答b, 步b = (None, [])
                elif v is None:
                    答a, 步a = _鏈(q, False)
                    答b, 步b = _鏈(q, True)
                else:
                    答a, 步a = 答b, 步b = (v, 步)
                ja, jb = (簡(倍._判(名, 答a, g, 步a)), 簡(倍._判(名, 答b, g, 步b)))
                if 名 in 保留:
                    階計[名, 階, '關', ja] += 1
                    階計[名, 階, '開', jb] += 1
                    continue
                t = f'{ja}→{jb}'
                計[名, t] += 1
                print(f'  {名} {號} {t} 關={答a} 開={答b}｜{q[:150]}', flush=True)
                f.write(json.dumps({'尺': 名, '題號': 號, 't': t, '答關': None if 答a is None else str(答a), '答開': None if 答b is None else str(答b), '題': q}, ensure_ascii=False) + '\n')
                f.flush()
    print('== 非保留尺 觸發題 ==')
    for k in sorted(計):
        print(k, 計[k])
    print('== 保留尺 分階（只總數）==')
    for k in sorted(階計, key=str):
        print(k, 階計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--多指' in sys.argv:
        服務('多指')
    elif '--DP' in sys.argv:
        服務('DP')
    else:
        離線()
