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

def 主():
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收').split(',')
    限 = int(_參('--限', '0'))
    for k in (_參('--關') or '').split(','):
        if k:
            os.environ[f'A1八五_{k}'] = '0'
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    import 英文讀解_A1八五 as 零
    檔 = 服.連線檔()
    解 = 服.遠端解(檔, None, {})
    print(f'走服務：程式 {解.程式版[:12]}／規則 {解.規則版[:12]}', flush=True)
    t0 = time.time()
    階計 = Counter()
    計 = Counter()
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = []
            for x in L:
                if (名, x[0]) in 排除:
                    continue
                try:
                    if 零.改寫(x[1]) != x[1]:
                        中.append(x)
                except Exception:
                    pass
            if 限:
                中 = 中[:限]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x in 中:
                號, q, g = (x[0], x[1], x[2])
                階 = x[3] if 名 in 保留 and len(x) > 3 else ''
                try:
                    a = 解(q)
                    答a = a['答'] if a['欄'] == '主' else None
                    ja = 倍._判(名, 答a, g, a['步驟'])
                    if 答a is not None:
                        b, 答b, jb, q2 = (a, 答a, ja, q)
                    else:
                        q2 = 零.改寫(q)
                        b = 解(q2)
                        答b = b['答'] if b['欄'] == '主' else None
                        jb = 倍._判(名, 答b, g, b['步驟'])
                except Exception as e:
                    print(f'服務失敗（停手）最後一題 {名} {號}：{e}', flush=True)
                    return
                簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
                t = f'{簡(ja)}→{簡(jb)}'
                if 名 in 保留:
                    階計[名, 階, '關', 簡(ja)] += 1
                    階計[名, 階, '開', 簡(jb)] += 1
                    continue
                計[名, t] += 1
                f.write(json.dumps({'尺': 名, '題號': 號, '關': 簡(ja), '開': 簡(jb), 't': t, '題': q, '改': q2, '答關': None if 答a is None else str(答a), '答開': None if 答b is None else str(答b)}, ensure_ascii=False) + '\n')
                f.flush()
    print('== 非保留尺 觸發題 ==')
    for k in sorted(計):
        print(k, 計[k])
    print('== 保留尺 分階（只總數）==')
    for k in sorted(階計, key=str):
        print(k, 階計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    主()
