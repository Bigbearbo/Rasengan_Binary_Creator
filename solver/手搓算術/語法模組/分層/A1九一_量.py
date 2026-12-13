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
_參, 題們, _同 = (量87._參, 量87.題們, 量87._同)

def _長尾試(零, q):
    if not 零.長尾適用(q):
        raise 零._拒('不適用')
    return 零.算(q)

def 離線():
    import 英文讀解_A1九一 as 零
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')
    計 = Counter()
    for 名 in 尺們:
        if 名 in 保留:
            continue
        for x in 題們(名):
            if (名, x[0]) in 排除:
                continue
            try:
                值, 說 = _長尾試(零, x[1])
            except 零._拒們:
                continue
            except Exception as e:
                print('例外', 名, x[0], type(e).__name__, e)
                continue
            j = '對' if _同(值, x[2]) else '錯'
            計[名, j] += 1
            if j == '錯' or '--全' in sys.argv:
                print(f"[{j}] {名} {x[0]} 答={值} 標={(x[2].get('期望') if isinstance(x[2], dict) else x[2])}｜{說}｜{x[1][:220]}")
    for k in sorted(計):
        print(k, 計[k])

def 服務(模式):
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    import 英文讀解_A1八七 as 零87
    import 英文讀解_A1八八 as 零88
    import 英文讀解_A1八九 as 零89
    import 英文讀解_A1九十 as 零90
    import 英文讀解_A1九一 as 零
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收').split(',')
    解 = 服.遠端解(服.連線檔(), None, {})
    print(f'走服務：程式 {解.程式版[:12]}／規則 {解.規則版[:12]}', flush=True)

    def 答(q):
        a = 解(q)
        v = a['答'] if a['欄'] == '主' else None
        步 = a['步驟']
        if v is None:
            for 前 in (零87, 零88, 零89, 零90):
                r = 前.解(q)
                if r is not None:
                    return (r['value'], r['過程'])
        return (v, 步)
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
                if 模式 == '前寫':
                    q2, 說 = 零.前寫(x[1])
                    if 說:
                        中.append((x, q2, '；'.join(說)))
                else:
                    try:
                        中.append((x, _長尾試(零, x[1]), ''))
                    except Exception:
                        pass
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x, 物, 說 in 中:
                號, q, g = (x[0], x[1], x[2])
                階 = x[3] if 名 in 保留 and len(x) > 3 else ''
                try:
                    答a, 步a = 答(q)
                    if 模式 == '前寫':
                        答b, 步b = 答(物)
                    elif 答a is not None:
                        r同 = 零.解(q, 只同as=True)
                        答b, 步b = (r同['value'], r同['過程']) if r同 else (答a, 步a)
                    else:
                        值, 說 = 物
                        答b = int(值) if 值.denominator == 1 else float(值)
                        步b = [f'（A1九一 {說}）', f'答：{答b}']
                except Exception as e:
                    print(f'服務失敗（停手）最後一題 {名} {號}：{e}', flush=True)
                    return
                ja, jb = (簡(倍._判(名, 答a, g, 步a)), 簡(倍._判(名, 答b, g, 步b)))
                if 名 in 保留:
                    階計[名, 階, '關', ja] += 1
                    階計[名, 階, '開', jb] += 1
                    continue
                t = f'{ja}→{jb}'
                計[名, t] += 1
                print(f'  {名} {號} {t} 關={答a} 開={答b}｜{說}', flush=True)
                f.write(json.dumps({'尺': 名, '題號': 號, 't': t, '答關': None if 答a is None else str(答a), '答開': None if 答b is None else str(答b), '說': 說, '題': q}, ensure_ascii=False) + '\n')
                f.flush()
    print('== 非保留尺 觸發題 ==')
    for k in sorted(計):
        print(k, 計[k])
    print('== 保留尺 分階（只總數）==')
    for k in sorted(階計, key=str):
        print(k, 階計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--前寫' in sys.argv:
        服務('前寫')
    elif '--長尾' in sys.argv:
        服務('長尾')
    else:
        離線()
