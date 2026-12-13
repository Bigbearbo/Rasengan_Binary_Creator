# -*- coding: utf-8 -*-
import json
import re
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
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'
_341 = ('搶救-27e8d04e', '搶救-e0a344d8')

def _規341():
    out = {}
    for l in open(HERE / '候選規則' / '規則搶救_收.jsonl', encoding='utf-8'):
        if l.strip():
            c = json.loads(l)
            if c.get('id') in _341:
                out[c['id']] = (c['條目']['模式'], c['條目'].get('舊模式_341') or c['條目']['模式'], c.get('除外詞') or [])
    return out

def _中(式, 除, q):
    if 除 and any((re.search(f'\\b{re.escape(w)}\\b', q, re.I) for w in 除)):
        return False
    return bool(re.search(式, q, re.I))

def 掃341():
    規 = _規341()
    for 名 in (_參('--尺') or 全尺).split(','):
        L = 量79._題們(名)
        計 = Counter()
        for x in L:
            q = x[1]
            for rid, (新, 舊, 除) in 規.items():
                a, b = (_中(舊, 除, q), _中(新, 除, q))
                計[rid, a, b] += 1
                if a != b and 名 not in 保留:
                    print(f"  {名} {x[0]} {rid} 舊{('中' if a else '不')}→新{('中' if b else '不')}｜{q[:150]}")
            if re.search('\\bintact\\b', q, re.I) and 名 not in 保留:
                print(f'  {名} {x[0]} intact｜{q[:150]}')
        print(f'{名}：{len(L)} 題；' + '；'.join((f'{rid[-8:]} 舊中{計[rid, True, True] + 計[rid, True, False]}／新中{計[rid, True, True] + 計[rid, False, True]}' for rid in 規)), flush=True)

def _觸發(臂, q):
    if 臂 == '341':
        return any((_中(新, 除, q) for 新, _舊, 除 in _規341().values()))
    if 臂 == '錢':
        import 所求 as S
        句 = re.split('(?<=[.?!])\\s+(?=[A-Z])', q.strip())
        身, 問 = (' '.join(句[:-1]), 句[-1])
        if not ('$' in 身 or re.search('(?i)\\bdollars?\\b', 身)):
            return False
        return S._八十錢問(問, 身) != 問 or bool(re.search('(?i)\\bhow much (?=' + S._aux + '\\b)', 問))
    if 臂 == '錢七九':
        return _觸發('錢', q)
    if 臂 == '比例':
        import 英文讀解_八十 as 八十
        return 八十.觸發(q)
    raise SystemExit('臂 要 341／錢／比例')
_開 = {'341': ({'候選層_341停': True}, {}), '錢': ({'讀英八十錢': False}, {'讀英八十錢': True}), '錢七九': ({'讀英七九': True, '讀英八十錢': False}, {'讀英七九': True, '讀英八十錢': True}), '比例': ({'讀英八十比例': False}, {'讀英八十比例': True})}

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    臂 = _參('--臂') or '341'
    尺們 = (_參('--尺') or 全尺).split(',')
    檔 = 服.連線檔()
    開A, 開B = _開[臂]
    A = 服.遠端解(檔, None, 開A)
    B = 服.遠端解(檔, A.規則版, 開B)
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：臂 {臂}；程式 {A.程式版[:12]}／規則 {A.規則版[:12]}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 量79._題們(名)
            中 = [x for x in L if _觸發(臂, x[1])]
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
    print(f'== 讀英八十 臂 {臂}（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        列 = [f'{a} ' + '/'.join((str(計[名, a, j]) for j in ('對', '錯', '拒'))) for a in ('A', 'B')]
        print(f'{名}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
    return 0

def _子臂(題檔, 出檔, 臂, 側):
    import os
    for k, v in _開[臂][0 if 側 == 'A' else 1].items():
        os.environ[k] = '1' if v else '0'
    import 英文讀解 as ER
    with open(出檔, 'w', encoding='utf-8') as f:
        for d in map(json.loads, open(題檔, encoding='utf-8')):
            try:
                r = ER.解(d['題'])
            except Exception as e:
                r = {'status': '壞', 'value': f'{type(e).__name__}'}
            f.write(json.dumps({'題號': d['題號'], '尺': d['尺'], '答': None if r.get('status') != 'ok' else str(r.get('value')), '通報答': None if r.get('通報答') is None else str(r.get('通報答'))}, ensure_ascii=False) + '\n')

def 離線():
    import subprocess
    import A1倍數表_量 as 倍
    出 = _參('--出') or sys.exit('要 --出')
    臂 = _參('--臂') or '錢'
    尺們 = [x for x in (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8').split(',') if x not in 保留]
    題 = {}
    with open(出 + '_題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 量79._題們(名)
            中 = [x for x in L if _觸發(臂, x[1])]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}', flush=True)
            for x in 中:
                題[名, x[0]] = x
                f.write(json.dumps({'尺': 名, '題號': x[0], '題': x[1]}, ensure_ascii=False) + '\n')

    def _讀(p):
        try:
            return {(d['尺'], d['題號']): d for d in map(json.loads, open(p, encoding='utf-8'))}
        except OSError:
            return {}
    結 = {}
    for 側 in ('A', 'B'):
        舊 = _讀(出 + f'_{側}.jsonl') if 側 == 'A' and '--重用A' in sys.argv else {}
        缺 = [k for k in 題 if k not in 舊]
        if 缺:
            with open(出 + f'_{側}缺.jsonl', 'w', encoding='utf-8') as f:
                for k in 缺:
                    f.write(json.dumps({'尺': k[0], '題號': k[1], '題': 題[k][1]}, ensure_ascii=False) + '\n')
            subprocess.Popen([sys.executable, '-B', '-X', 'utf8', __file__, '--子', 出 + f'_{側}缺.jsonl', 出 + f'_{側}新.jsonl', 臂, 側], creationflags=134217728).wait()
            舊.update(_讀(出 + f'_{側}新.jsonl'))
        結[側] = {k: 舊[k] for k in 題}
        with open(出 + f'_{側}.jsonl', 'w', encoding='utf-8') as f:
            for d in 結[側].values():
                f.write(json.dumps(d, ensure_ascii=False) + '\n')
    A, B = (結['A'], 結['B'])
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    from fractions import Fraction
    for k, x in 題.items():
        a, b = (A[k], B[k])
        名 = k[0]
        if 名 == 'Orca批8':
            ja, jb = ['拒' if v is None else '對' if 量87._同(float(v), x[2]) else '錯' for v in (a['答'], b['答'])]
        else:
            ja, jb = [簡(倍._判(名, v and float(Fraction(v)), x[2], [])) for v in (a['答'], b['答'])]
        計[名, 'A', ja] += 1
        計[名, 'B', jb] += 1
        if ja != jb or a['答'] != b['答'] or a['通報答'] != b['通報答']:
            print(f"  [{ja}→{jb}] {名} {k[1]} {a['答']}→{b['答']} 通報 {a['通報答']}→{b['通報答']}｜{x[1][-140:]}")
    for 名 in 尺們:
        print(f'{名}（對/錯/拒）：' + '｜'.join((f'{s} ' + '/'.join((str(計[名, s, j]) for j in ('對', '錯', '拒'))) for s in ('A', 'B'))))
if __name__ == '__main__':
    if '--子' in sys.argv:
        i = sys.argv.index('--子')
        _子臂(*sys.argv[i + 1:i + 5])
    elif '--離線' in sys.argv:
        離線()
    elif '--掃341' in sys.argv:
        掃341()
    else:
        sys.exit(服務())
