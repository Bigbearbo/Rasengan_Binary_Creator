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
保留 = 量87.保留
_參 = 量87._參
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,Orca千,驗收半,隨機驗收'
_括 = re.compile('(?i)\\b[a-z]+ \\((?:[a-z]{1,4}[23²³]?|[a-z]{1,3}/[a-z]{1,3})\\)')

def 觸發(q):
    import 所求
    return bool(_括.search(q) or 所求._七八錢問.search(q) or re.search('(?i)\\bhow much (?:(?:more|less|extra|total) )?' + 所求._七八錢名 + '\\b', q))

def _題們(名):
    if 名 == 'Orca批8':
        import A1九六_量 as 量96
        return 量96.批八()
    if 名 == 'Orca千':
        return [(d['題號'], d['題'], d['標']) for d in map(json.loads, open('__internal__/讀英文七八_orca.jsonl', encoding='utf-8'))]
    return [x for x in 量87.題們(名) if (名, x[0]) not in 量87.排除]

def main():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or 全尺).split(',')
    檔 = 服.連線檔()
    A = 服.遠端解(檔, None, {'所求七八': False})
    B = 服.遠端解(檔, A.規則版, {'所求七八': True})
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = _題們(名)
            中 = [x for x in L if 觸發(x[1])]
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
                if 名 in ('Orca批8', 'Orca千'):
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
    print(f'== 所求七八（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        列 = [f'{臂} ' + '/'.join((str(計[名, 臂, j]) for j in ('對', '錯', '拒'))) for 臂 in ('A', 'B')]
        print(f'{名}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
    return 0
if __name__ == '__main__':
    sys.exit(main())
