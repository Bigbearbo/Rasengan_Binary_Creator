# -*- coding: utf-8 -*-
import json
import os
import random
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
import A1九四_比對 as 比

def _句(q):
    return re.split('(?<=[.?!])\\s+(?=[A-Z])', q.strip())

def 觸發新(q):
    import 所求
    句 = _句(q)
    問, 身 = (句[-1].rstrip(), ' '.join(句[:-1]))
    前 = 所求.前置條件(問, True)
    os.environ['所求新說法'] = '1'
    if 所求.雙所求(問) or 所求.正規問(問, 身) or (前 and 所求.正規問(前[1][0].upper() + 前[1][1:], 身)):
        return True
    a1 = 所求.解析(問, 身)
    b1 = 比.DP(q)
    os.environ['所求新說法'] = '0'
    a0 = 所求.解析(問, 身)
    b0 = 比.DP(q)
    os.environ.pop('所求新說法', None)
    return (a0.單位, a0.條件, a0.時未定) != (a1.單位, a1.條件, a1.時未定) or b0[0] != b1[0]

def _判(名, r, g):
    import A1倍數表_量 as 倍
    答 = r['答'] if r['欄'] == '主' else None
    j = 倍._判(名, 答, g, r['步驟'])
    return (答, '對' if j == '對' else '拒' if j == '拒' else '錯')

def main():
    import 服務量測 as 服
    出 = 量87._參('--出') or sys.exit('要 --出')
    共 = '--共用' in sys.argv
    尺們 = (量87._參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收').split(',')
    抽 = int(量87._參('--抽') or 40)
    鍵 = '所求共用' if 共 else '所求新說法'
    額 = {'所求新說法': False} if 共 else {}
    檔 = 服.連線檔()
    關 = 服.遠端解(檔, None, {鍵: False, **額})
    開 = 服.遠端解(檔, 關.規則版, {鍵: True, **額})
    print(f'走服務：程式 {關.程式版[:12]}／規則 {關.規則版[:12]}；開關 {鍵}', flush=True)
    t0 = time.time()
    計, 階計 = (Counter(), Counter())
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = [x for x in 量87.題們(名) if (名, x[0]) not in 量87.排除]
            if 共:
                if 名 in 量87.保留:
                    continue
                中 = [x for x in L if re.search('(?i)\\b(?:if|when|after|assuming)\\b', _句(x[1])[-1])]
                random.Random(70).shuffle(中)
                中 = 中[:抽]
            else:
                中 = [x for x in L if 觸發新(x[1])]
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
                    階 = x[3] if len(x) > 3 else ''
                    階計[名, 階, '關', ja] += 1
                    階計[名, 階, '開', jb] += 1
                    continue
                t = f'{ja}→{jb}'
                計[名, t] += 1
                同 = a == b and ra.get('拒因') == rb.get('拒因')
                計[名, '答同' if a == b else '答異'] += 1
                if not 同:
                    print(f"  [{t}] {名} {號} {a}→{b}｜{(rb.get('拒因') or '')[:80]}｜{q[-140:]}", flush=True)
                f.write(json.dumps({'尺': 名, '題號': 號, 't': t, '關': a, '開': b, '拒因關': ra.get('拒因'), '拒因開': rb.get('拒因')}, ensure_ascii=False, default=str) + '\n')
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
