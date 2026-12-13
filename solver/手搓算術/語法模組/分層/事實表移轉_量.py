# -*- coding: utf-8 -*-
import json
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句', MOD / '工具'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import A1八七_量 as 量87
import 讀英文七九_量 as 量79
保留 = 量87.保留
_參 = 量87._參
全尺 = '移轉卡,隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'
_開 = ({'事實表移轉_接主答': False}, {'事實表移轉_接主答': True})
_原 = 'Junyoung had 132 pencils. Junyoung gave 48 pencils to Taesoo. Junyoung gave {n} of these pencils to Jongsoo. How many pencils does Junyoung have left?'
_卡 = [('移轉卡-108', _原.format(n=108), '拒'), ('移轉卡-85', _原.format(n=85), '拒'), ('移轉卡-84', _原.format(n=84), '0'), ('移轉卡-9', _原.format(n=9), '75'), ('移轉卡-換說法', _原.format(n=17).replace('had 132', 'started with 143').replace('gave 48', 'handed 59').replace('of these', 'of those'), '67'), ('移轉卡-未明批次', _原.format(n=108).replace('108 of these', '108'), '拒')]

def _題們(名):
    if 名 == '移轉卡':
        return [(h, q, g) for h, q, g in _卡]
    return 量79._題們(名)

def _觸發(q):
    import 事實表移轉 as M
    return M.讀表(q) is not None

def _判卡(答, g):
    if g == '拒':
        return '對' if 答 is None else '錯'
    return '拒' if 答 is None else '對' if str(答) == g else '錯'

def 掃():
    for 名 in (_參('--尺') or 全尺).split(','):
        L = _題們(名)
        中 = [x for x in L if _觸發(x[1])]
        print(f'{名}：{len(L)} 題，觸發 {len(中)}' + ('' if 名 in 保留 else '；' + '、'.join((x[0] for x in 中[:10]))), flush=True)

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or 全尺).split(',')
    檔 = 服.連線檔()
    開A, 開B = _開
    A = 服.遠端解(檔, None, 開A)
    B = 服.遠端解(檔, A.規則版, 開B)
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：事實表移轉_接主答；程式 {A.程式版[:12]}／規則 {A.規則版[:12]}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = _題們(名)
            中 = [x for x in L if _觸發(x[1])]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x in 中:
                號, q, g = (x[0], x[1], x[2])
                try:
                    ra, rb = (A(q), B(q))
                except Exception as e:
                    print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                    return 1
                aa = ra['答'] if ra['欄'] == '主' else None
                ab = rb['答'] if rb['欄'] == '主' else None
                if 名 == '移轉卡':
                    ja, jb = (_判卡(aa, g), _判卡(ab, g))
                elif 名 == 'Orca批8':
                    ja, jb = ['拒' if v is None else '對' if 量87._同(v, g) else '錯' for v in (aa, ab)]
                else:
                    ja, jb = (簡(倍._判(名, aa, g, ra['步驟'])), 簡(倍._判(名, ab, g, rb['步驟'])))
                計[名, 'A', ja] += 1
                計[名, 'B', jb] += 1
                if 名 in 保留:
                    continue
                if ja != jb or aa != ab:
                    print(f"  [{ja}→{jb}] {名} {號} {aa}→{ab} 標={(g if not isinstance(g, dict) else g.get('期望'))}｜{q[-150:]}", flush=True)
                f.write(json.dumps({'尺': 名, '題號': 號, 'A': None if aa is None else str(aa), 'B': None if ab is None else str(ab), 'jA': ja, 'jB': jb, '題': q}, ensure_ascii=False, default=str) + '\n')
                f.flush()
    if 服.遠端解(檔, None, 開A).程式版 != A.程式版:
        print('量完時 code 已變 → 整臂重量', flush=True)
        return 1
    print(f'== 事實表移轉_接主答（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        列 = [f'{a} ' + '/'.join((str(計[名, a, j]) for j in ('對', '錯', '拒'))) for a in ('A', 'B')]
        print(f'{名}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
    return 0
if __name__ == '__main__':
    if '--掃' in sys.argv:
        掃()
    elif '--服務' in sys.argv:
        sys.exit(服務())
    else:
        print(__doc__)
