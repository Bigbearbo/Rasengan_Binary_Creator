# -*- coding: utf-8 -*-
import json
import random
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
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收'

def _九五(q):
    import 英文讀解_A1九五 as z95
    try:
        v, 式, 說, 文, 名 = z95.算(q)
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
            v, 說 = _九五(x[1])
            if v is None:
                continue
            a = 比.DP(x[1], 要九四=True)[0]
            j = '對' if 量87._同(v, x[2]) else '錯'
            ja = '拒' if a is None else '對' if 量87._同(a, x[2]) else '錯'
            計[名, ja, j] += 1
            if j == '錯' or '--全' in sys.argv:
                print(f"  [{j}] {名} {x[0]} 鏈{ja} 本={v} 標={(x[2] if not isinstance(x[2], dict) else x[2].get('期望'))}｜{說[:160]}｜{x[1][:220]}", flush=True)
    for k in sorted(計):
        print(k, 計[k])

class _假解:

    def __init__(self):
        self.叫 = 0

    def __call__(self, *a, **k):
        self.叫 += 1
        return {'status': '拒'}

def _觸發八十八二(q):
    import 英文讀解_A1八十 as z80
    import 英文讀解_A1八一 as z81
    import 英文讀解_A1八二 as z82
    try:
        if z81.算(q):
            return True
    except Exception:
        pass
    for f in (lambda d: z80.補述(q, d), lambda d: z80.算(q, d), lambda d: z82.算(q, d)):
        d = _假解()
        try:
            f(d)
        except Exception:
            pass
        if d.叫:
            return True
    return False
_組 = {'八十八二': (_觸發八十八二, {'A1八十': False, 'A1八一': False, 'A1八二': False}), '八十': (_觸發八十八二, {'A1八十': False}), '八一': (_觸發八十八二, {'A1八一': False}), '八二': (_觸發八十八二, {'A1八二': False})}

def 整併():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    組 = _參('--組') or sys.exit('要 --組 八十八二|八十|八一|八二')
    出 = _參('--出') or sys.exit('要 --出')
    觸發, 關 = _組[組]
    if _參('--關'):
        關 = {k: False for k in _參('--關').split(',') if k}
    抽 = int(_參('--抽', '10'))
    尺們 = (_參('--尺') or 全尺).split(',')
    檔 = 服.連線檔()
    A = 服.遠端解(檔, None, {})
    B = 服.遠端解(檔, A.規則版, 關)
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}；組 {組}；臂 B options {關}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    rnd = random.Random(95)
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            if 名 == 'Orca批8':
                import A1九六_量 as 量96
                L = 量96.批八()
            else:
                L = [x for x in 題們(名) if (名, x[0]) not in 排除]
            中 = [x for x in L if 觸發(x[1])]
            非 = [x for x in L if x not in 中]
            對照 = rnd.sample(非, min(抽, len(非))) if 名 not in 保留 else []
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，對照 {len(對照)}（{time.time() - t0:.0f} 秒）', flush=True)
            if 名 == 'Orca批8':
                中, 對照 = (L, [])
            for 類, 群 in (('觸發', 中), ('對照', 對照)):
                for x in 群:
                    號, q, g = (x[0], x[1], x[2])
                    try:
                        ra = A(q)
                        rb = B(q)
                    except Exception as e:
                        print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                        return
                    aa = ra['答'] if ra['欄'] == '主' else None
                    ab = rb['答'] if rb['欄'] == '主' else None
                    if 名 == 'Orca批8':
                        ja, jb = ['拒' if v is None else '對' if 量87._同(v, g) else '錯' for v in (aa, ab)]
                    else:
                        ja, jb = (簡(倍._判(名, aa, g, ra['步驟'])), 簡(倍._判(名, ab, g, rb['步驟'])))
                    v95, 說95 = _九五(q)
                    if v95 is not None:
                        v95 = int(v95) if v95.denominator == 1 else float(v95)
                    j95 = None if v95 is None else ('對' if 量87._同(v95, g) else '錯') if 名 == 'Orca批8' else 簡(倍._判(名, v95, g, [f'（A1九五：{說95}）', f'答：{v95}']))
                    ja2 = ja if aa is not None or j95 is None else j95
                    jb2 = jb if ab is not None or j95 is None else j95
                    計[名, 類, 'A', ja] += 1
                    計[名, 類, 'B', jb] += 1
                    計[名, 類, 'A+95', ja2] += 1
                    計[名, 類, 'B+95', jb2] += 1
                    if 名 in 保留:
                        continue
                    if ja != jb or ja2 != jb2:
                        print(f'  {名} {類} {號} A={aa}({ja}) B={ab}({jb}) 九五={v95} ｜{q[:150]}', flush=True)
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, 'A': None if aa is None else str(aa), 'B': None if ab is None else str(ab), 'jA': ja, 'jB': jb, '九五': None if v95 is None else str(v95), 'jA+95': ja2, 'jB+95': jb2, 'B過程': rb['步驟'][:4], '題': q}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'== 組 {組}（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        for 類 in ('觸發', '對照'):
            列 = []
            for 臂 in ('A', 'B', 'A+95', 'B+95'):
                c = [計[名, 類, 臂, j] for j in ('對', '錯', '拒')]
                if sum(c):
                    列.append(f'{臂} {c[0]}/{c[1]}/{c[2]}')
            if 列:
                print(f'{名} {類}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--整併' in sys.argv:
        整併()
    else:
        離線()
