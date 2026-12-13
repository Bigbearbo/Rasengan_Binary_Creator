# -*- coding: utf-8 -*-
import json
import sys
import time
from collections import Counter
from fractions import Fraction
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
_參 = 量87._參

class _假解:

    def __init__(self):
        self.叫 = 0

    def __call__(self, *a, **k):
        self.叫 += 1
        return {'status': '拒'}

def 觸發(q):
    import 英文讀解_A1八十 as z80
    d = _假解()
    try:
        z80.算(q, d)
    except Exception:
        pass
    return d.叫 > 0

def _train():
    import 取題
    p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    for i, l in enumerate(open(p, encoding='utf-8')):
        if not l.strip():
            continue
        號 = f'train-{i}'
        if 號 == 'train-373' or 取題.是保留(號):
            continue
        d = json.loads(l)
        yield (號, d['question'], d['answer'].split('####')[-1].strip().replace(',', ''))

def _orca():
    p = json.load(open(MOD / '英文階梯' / 'orca池.json', encoding='utf-8'))
    標 = {r[0]: r[1] for r in p['列'] if not r[2]}
    for l in open(p['原始檔'], encoding='utf-8'):
        d = json.loads(l)
        if d['id'] in 標:
            yield (d['id'], d['question'], str(標[d['id']]))

def _尺(名):
    for x in 量87.題們(名):
        if (名, x[0]) in 排除:
            continue
        g = x[2]
        yield (x[0], x[1], g if not isinstance(g, dict) else g.get('期望'))

def 篩():
    出 = _參('--出') or sys.exit('要 --出')
    計 = Counter()
    with open(出, 'w', encoding='utf-8') as f:
        for 名 in (_參('--池') or 'train,orca,外池,NIM').split(','):
            src = _train() if 名 == 'train' else _orca() if 名 == 'orca' else _尺(名)
            for 號, q, g in src:
                計[名, '總'] += 1
                if 觸發(q):
                    計[名, '觸發'] += 1
                    f.write(json.dumps({'池': 名, '題號': 號, '題': q, '標': str(g)}, ensure_ascii=False) + '\n')
            print(名, 計[名, '總'], 計[名, '觸發'], flush=True)

def _同(a, g):
    try:
        return abs(float(Fraction(str(a))) - float(Fraction(str(g).replace('$', '').replace(',', '').strip()))) < 1e-06
    except Exception:
        return False

def 服務():
    import 服務量測 as 服
    入 = _參('--入') or sys.exit('要 --入')
    出 = _參('--出') or sys.exit('要 --出')
    起 = int(_參('--起', '0'))
    L = [json.loads(l) for l in open(入, encoding='utf-8') if l.strip()]
    檔 = 服.連線檔()
    A = 服.遠端解(檔, None, {})
    B = 服.遠端解(檔, A.規則版, {'A1八十': False})
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}；{len(L)} 題，從 {起}', flush=True)
    計 = Counter()
    t0 = time.time()
    with open(出 + '_逐題.jsonl', 'a', encoding='utf-8') as f:
        for i, x in enumerate(L):
            if i < 起:
                continue
            try:
                ra = A(x['題'])
                rb = B(x['題'])
            except Exception as e:
                print(f"服務失敗（停手）第 {i} 題 {x['題號']}：{type(e).__name__} {e}", flush=True)
                break
            aa = ra['答'] if ra['欄'] == '主' else None
            ab = rb['答'] if rb['欄'] == '主' else None
            ja, jb = ['拒' if v is None else '對' if _同(v, x['標']) else '錯' for v in (aa, ab)]
            計[x['池'], ja, jb] += 1
            if ja != jb:
                print(f"  [{ja}→{jb}] {x['池']} {x['題號']} A={aa} B={ab} 標={x['標']}｜{x['題'][:200]}", flush=True)
            f.write(json.dumps({**x, 'i': i, 'A': None if aa is None else str(aa), 'B': None if ab is None else str(ab), 'jA': ja, 'jB': jb, 'A過程': ra['步驟'][:6], 'B過程': rb['步驟'][:6], 'code': A.程式版[:12]}, ensure_ascii=False) + '\n')
            f.flush()
            if i % 50 == 0:
                print(f'  …{i}（{time.time() - t0:.0f} 秒）', flush=True)
    for k in sorted(計):
        print(k, 計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')

def 觸發八二(q):
    import 英文讀解_A1八二 as z82
    d = _假解()
    try:
        z82.算(q, d)
    except Exception:
        pass
    return d.叫 > 0

def 離線():
    import os
    import 英文讀解_A1九七 as z97
    開關 = ('A1九七_省略比', 'A1九七_帳主', 'A1九七_量句')

    def 跑(q, 值):
        for k in 開關:
            os.environ[k] = 值
        try:
            x = z97.算(q)
            return None if x is None else x[0]
        except Exception:
            return None
    計 = Counter()
    for 名 in (_參('--池') or 'train,orca,外池,NIM,隨機開發,尺二,開發,變形卡').split(','):
        src = _train() if 名 == 'train' else _orca() if 名 == 'orca' else _尺(名)
        for 號, q, g in src:
            if not (觸發(q) or 觸發八二(q)):
                continue
            a, b = (跑(q, '0'), 跑(q, '1'))
            ja, jb = ['拒' if v is None else '對' if _同(v, g) else '錯' for v in (a, b)]
            計[名, ja, jb] += 1
            if ja != jb or jb == '錯':
                print(f'  [{ja}→{jb}] {名} {號} 關={a} 開={b} 標={g}｜{q[:160]}', flush=True)
    for k in sorted(計):
        print(k, 計[k])
if __name__ == '__main__':
    if '--服務' in sys.argv:
        服務()
    elif '--離線' in sys.argv:
        離線()
    else:
        篩()
