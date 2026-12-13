# -*- coding: utf-8 -*-
import json
import os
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
import 英文讀解_七一反推 as 反
鍵 = '英文讀解_七一反推'

def _題們(名):
    if 名 != 'orca':
        return 量87.題們(名)
    import orca池
    池 = {json.loads(l)['題號'] for l in open(MOD / '英文階梯' / 'orca池_逆推題池.jsonl', encoding='utf-8')}
    out = []
    for b in range(1, 100):
        try:
            S = orca池.題集(b)
        except Exception:
            break
        out += [t for t in S if t[0] in 池]
    return out

def _判(名, r, g):
    if 名 == 'orca':
        if r.get('status', 'ok') != 'ok' and r.get('欄', '主') != '主':
            return (None, '拒')
        答 = r.get('value') if 'value' in r else r['答'] if r.get('欄') == '主' else None
        if 答 is None:
            return (None, '拒')
        return (答, '對' if 量87._同(答, g) else '錯')
    if '欄' in r:
        import A1倍數表_量 as 倍
        答 = r['答'] if r['欄'] == '主' else None
        j = 倍._判(名, 答, g, r['步驟'])
        return (答, '對' if j == '對' else '拒' if j == '拒' else '錯')
    答 = r.get('value') if r.get('status') == 'ok' else None
    return (答, '拒' if 答 is None else '對' if 量87._同(答, g) else '錯')

def main():
    出 = 量87._參('--出') or sys.exit('要 --出')
    尺們 = (量87._參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收,orca').split(',')
    if '--離線' in sys.argv:
        import 英文讀解 as Y

        def 跑(v):

            def f(q):
                os.environ[鍵] = v
                try:
                    return Y.解(q) or {}
                finally:
                    os.environ.pop(鍵, None)
            return f
        關, 開 = (跑('0'), 跑('1'))
        print('離線：英文讀解.解', flush=True)
    else:
        import 服務量測 as 服
        檔 = 服.連線檔()
        關 = 服.遠端解(檔, None, {鍵: False})
        開 = 服.遠端解(檔, 關.規則版, {鍵: True})
        print(f'走服務：程式 {關.程式版[:12]}／規則 {關.規則版[:12]}；開關 {鍵}', flush=True)
    t0 = time.time()
    計, 階計 = (Counter(), Counter())
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = [x for x in _題們(名) if (名, x[0]) not in 量87.排除]
            中 = [x for x in L if 反.改寫(x[1])]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x in 中:
                號, q, g = (x[0], x[1], x[2])
                try:
                    ra, rb = (關(q), 開(q))
                except Exception as e:
                    print(f'服務失敗（停手）最後一題 {名} {號}：{e}', flush=True)
                    return
                a, ja = _判(名, ra, g)
                b, jb = _判(名, rb, g)
                if 名 in 量87.保留:
                    階計[名, '關', ja] += 1
                    階計[名, '開', jb] += 1
                    continue
                t = f'{ja}→{jb}'
                計[名, t] += 1
                if a != b:
                    print(f"  [{t}] {名} {號} {a}→{b} 標={(g if not isinstance(g, dict) else g.get('期望'))}｜{q[-150:]}", flush=True)
                f.write(json.dumps({'尺': 名, '題號': 號, 't': t, '關': a, '開': b}, ensure_ascii=False, default=str) + '\n')
                f.flush()
    print('== 非保留尺 ==')
    for k in sorted(計):
        print(k, 計[k])
    print('== 保留尺（只總數）==')
    for k in sorted(階計, key=str):
        print(k, 階計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    main()
