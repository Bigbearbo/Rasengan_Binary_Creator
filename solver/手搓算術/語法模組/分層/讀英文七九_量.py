# -*- coding: utf-8 -*-
import json
import os
import re
import subprocess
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
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'

def 觸發(q, 型=None):
    import 英文讀解_七九 as 七九
    old = dict(os.environ)
    try:
        os.environ['讀英七九'] = '1'
        if 型:
            for 名, _ in 七九._型們:
                os.environ[f'讀英七九_{名}'] = '1' if 名 == 型 else '0'
        s2, 改 = 七九.前寫(q)
        return bool(改)
    finally:
        os.environ.clear()
        os.environ.update(old)

def _題們(名):
    if 名 == 'Orca批8':
        import A1九六_量 as 量96
        return 量96.批八()
    return [x for x in 量87.題們(名) if (名, x[0]) not in 量87.排除]

def _子臂(題檔, 出檔, 臂):
    os.environ['讀英七九'] = 臂
    import 英文讀解 as ER
    with open(出檔, 'w', encoding='utf-8') as f:
        for d in map(json.loads, open(題檔, encoding='utf-8')):
            r = ER.解(d['題'])
            丟 = sum((1 for s in r.get('過程', []) if '【丟失】' in s and '讀不出' in s))
            f.write(json.dumps({'題號': d['題號'], '尺': d['尺'], '答': None if r.get('status') != 'ok' else str(r.get('value')), '通報答': None if r.get('通報答') is None else str(r.get('通報答')), '丟': 丟}, ensure_ascii=False) + '\n')

def 離線():
    import A1倍數表_量 as 倍
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = [x for x in (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8').split(',') if x not in 保留]
    型 = _參('--型')
    題 = {}
    with open(出 + '_題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = _題們(名)
            中 = [x for x in L if 觸發(x[1], 型)]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}', flush=True)
            for x in 中:
                題[名, x[0]] = x
                f.write(json.dumps({'尺': 名, '題號': x[0], '題': x[1]}, ensure_ascii=False) + '\n')
    旗 = 134217728 if os.name == 'nt' else 0
    ps = [subprocess.Popen([sys.executable, '-B', '-X', 'utf8', __file__, '--子', 出 + '_題.jsonl', 出 + f'_{臂}.jsonl', v], creationflags=旗) for 臂, v in (('A', '0'), ('B', '1'))]
    for p in ps:
        p.wait()
    A = {(d['尺'], d['題號']): d for d in map(json.loads, open(出 + '_A.jsonl', encoding='utf-8'))}
    B = {(d['尺'], d['題號']): d for d in map(json.loads, open(出 + '_B.jsonl', encoding='utf-8'))}
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    for k, x in 題.items():
        a, b = (A[k], B[k])
        名 = k[0]
        if 名 == 'Orca批8':
            ja, jb = ['拒' if v is None else '對' if 量87._同(float(v), x[2]) else '錯' for v in (a['答'], b['答'])]
        else:
            from fractions import Fraction
            ja, jb = (簡(倍._判(名, a['答'] and float(Fraction(a['答'])), x[2], [])), 簡(倍._判(名, b['答'] and float(Fraction(b['答'])), x[2], [])))
        計[名, 'A', ja] += 1
        計[名, 'B', jb] += 1
        計[名, '丟A'] += a['丟']
        計[名, '丟B'] += b['丟']
        if ja != jb or a['答'] != b['答'] or a['通報答'] != b['通報答']:
            print(f"  [{ja}→{jb}] {名} {k[1]} {a['答']}→{b['答']} 通報 {a['通報答']}→{b['通報答']}｜{x[1][-140:]}")
    for 名 in 尺們:
        print(f'{名}（對/錯/拒）：A ' + '/'.join((str(計[名, 'A', j]) for j in ('對', '錯', '拒'))) + '｜B ' + '/'.join((str(計[名, 'B', j]) for j in ('對', '錯', '拒'))) + f"｜丟失句 {計[名, '丟A']}→{計[名, '丟B']}")

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or 全尺).split(',')
    型 = _參('--型')
    檔 = 服.連線檔()
    開A, 開B = ({'讀英七九': False}, {'讀英七九': True})
    A = 服.遠端解(檔, None, 開A)
    B = 服.遠端解(檔, A.規則版, 開B)
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = _題們(名)
            中 = [x for x in L if 觸發(x[1], 型)]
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
                if 名 == 'Orca批8':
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
    print(f'== 讀英七九（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        列 = [f'{臂} ' + '/'.join((str(計[名, 臂, j]) for j in ('對', '錯', '拒'))) for 臂 in ('A', 'B')]
        print(f'{名}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
    return 0
if __name__ == '__main__':
    if '--子' in sys.argv:
        i = sys.argv.index('--子')
        _子臂(*sys.argv[i + 1:i + 4])
    elif '--離線' in sys.argv:
        離線()
    else:
        sys.exit(服務())
