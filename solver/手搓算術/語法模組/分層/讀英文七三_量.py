# -*- coding: utf-8 -*-
import json
import os
import re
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
import 讀英文七二_量 as 量72
import 讀英文七一_量 as 量71
鍵們 = ('英文讀解_七三折扣對象', '英文讀解_七三含稅', '英文讀解_七三重述')

def _觸發(q):
    import 英文讀解_七一反推 as 反
    if 反._未知重述.search(q):
        return True
    return bool(re.search('(?i)\\d\\s*(?:%|percent)', q) and re.search('(?i)\\b(?:discount|off|tax|tip|gratuity|service charge)\\b', q))

def main():
    出 = 量87._參('--出') or sys.exit('要 --出')
    尺們 = (量87._參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,orca百分,orca,驗收半,隨機驗收').split(',')
    if '--離線' in sys.argv:
        import 英文讀解 as Y

        def 跑(v):

            def f(q):
                for k in 鍵們:
                    os.environ[k] = v
                try:
                    return Y.解(q) or {}
                finally:
                    for k in 鍵們:
                        os.environ.pop(k, None)
            return f
        關, 開 = (跑('0'), 跑('1'))
        print('離線：英文讀解.解', flush=True)
    else:
        import 服務量測 as 服
        檔 = 服.連線檔()
        關 = 服.遠端解(檔, None, {k: False for k in 鍵們})
        開 = 服.遠端解(檔, 關.規則版, {k: True for k in 鍵們})
        if 關.程式版 != 開.程式版:
            sys.exit('兩臂開跑時 code 不同，重來')
        print(f'走服務：程式 {關.程式版[:12]}／規則 {關.規則版[:12]}；開關 {鍵們}', flush=True)
    t0 = time.time()
    計, 階計 = (Counter(), Counter())
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = [x for x in (量71._題們(名) if 名 == 'orca' else 量72._題們(名)) if (名, x[0]) not in 量87.排除]
            中 = [x for x in L if _觸發(x[1])]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x in 中:
                號, q, g = (x[0], x[1], x[2])
                try:
                    ra, rb = (關(q), 開(q))
                except Exception as e:
                    print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                    return
                a, ja = 量72._判(名, ra, g)
                b, jb = 量72._判(名, rb, g)
                if 名 in 量87.保留:
                    階計[名, '關', ja] += 1
                    階計[名, '開', jb] += 1
                    continue
                t = f'{ja}→{jb}'
                計[名, t] += 1
                if a != b or ja != jb:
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
