# -*- coding: utf-8 -*-
import json
import os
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
_參 = 量87._參
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'

def 題們(名):
    if 名 == 'Orca批8':
        import A1九六_量 as 量96
        return 量96.批八()
    return [x for x in 量87.題們(名) if (名, x[0]) not in 排除]

def _算(q, 開):
    import 英文讀解_A1八八 as z
    舊 = os.environ.get('A1八八_同指')
    os.environ['A1八八_同指'] = '1' if 開 else '0'
    try:
        v, 說, _ = z.算(q)
        return (v, 說)
    except Exception as e:
        return (None, str(e))
    finally:
        if 舊 is None:
            os.environ.pop('A1八八_同指', None)
        else:
            os.environ['A1八八_同指'] = 舊

def 觸發(q):
    a, _ = _算(q, False)
    b, 說 = _算(q, True)
    return (a != b, a, b, 說)

def 離線():
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8').split(',')
    計 = Counter()
    for 名 in 尺們:
        if 名 in 保留:
            continue
        for x in 題們(名):
            中, a, b, 說 = 觸發(x[1])
            if not 中:
                continue
            j = '拒' if b is None else '對' if 量87._同(b, x[2]) else '錯'
            計[名, j] += 1
            print(f"  [{j}] {名} {x[0]} 關={a} 開={b} 標={(x[2] if not isinstance(x[2], dict) else x[2].get('期望'))}｜{str(說)[:200]}｜{x[1][:200]}", flush=True)
    for k in sorted(計):
        print(k, 計[k])

def 卡():
    p = HERE / '變形卡' / 'A1百四_同指_族.jsonl'
    for l in open(p, encoding='utf-8'):
        if not l.strip():
            continue
        d = json.loads(l)
        b, 說 = _算(d['題'], True)
        a, _ = _算(d['題'], False)
        期 = d['期望']
        ok = b is None if 期 == '拒' else b is not None and 量87._同(b, 期)
        print(f"[{('照' if ok else '不照')}] {d['題號']} 關={a} 開={b} 期望={期}｜{str(說)[:160]}")

def 池():
    import re
    from fractions import Fraction
    import 取題

    def 同(a, g):
        try:
            return abs(float(Fraction(str(a))) - float(Fraction(str(g).replace('$', '').replace(',', '').strip()))) < 1e-06
        except Exception:
            return False

    def train():
        p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
        for i, l in enumerate(open(p, encoding='utf-8')):
            if not l.strip():
                continue
            號 = f'train-{i}'
            if 號 == 'train-373' or 取題.是保留(號):
                continue
            d = json.loads(l)
            yield (號, d['question'], d['answer'].split('####')[-1].strip().replace(',', ''))

    def orca():
        p = json.load(open(MOD / '英文階梯' / 'orca池.json', encoding='utf-8'))
        標 = {r[0]: r[1] for r in p['列'] if not r[2]}
        for l in open(p['原始檔'], encoding='utf-8'):
            d = json.loads(l)
            if d['id'] in 標:
                yield (d['id'], d['question'], str(標[d['id']]))
    計 = Counter()
    for 名 in (_參('--池') or 'train,orca').split(','):
        for 號, q, g in train() if 名 == 'train' else orca():
            if not re.search('(?i)\\b(?:twice|half|times|more|fewer|less|%|percent|third|quarter)\\b', q):
                continue
            中, a, b, 說 = 觸發(q)
            if not 中:
                continue
            j = '拒' if b is None else '對' if 同(b, g) else '錯'
            計[名, j] += 1
            print(f'  [{j}] {名} {號} 關={a} 開={b} 標={g}｜{str(說)[:200]}｜{q[:220]}', flush=True)
    for k in sorted(計):
        print(k, 計[k])

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    抽 = int(_參('--抽', '5'))
    尺們 = (_參('--尺') or 全尺).split(',')
    檔 = 服.連線檔()
    A = 服.遠端解(檔, None, {'A1八八_同指': False})
    B = 服.遠端解(檔, A.規則版, {'A1八八_同指': True})
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    rnd = random.Random(104)
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if 觸發(x[1])[0]]
            非 = [x for x in L if x not in 中]
            對照 = rnd.sample(非, min(抽, len(非))) if 名 not in 保留 else []
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，對照 {len(對照)}（{time.time() - t0:.0f} 秒）', flush=True)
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
                    計[名, 類, 'A', ja] += 1
                    計[名, 類, 'B', jb] += 1
                    if 名 in 保留:
                        continue
                    if ja != jb:
                        print(f'  {名} {類} {號} A={aa}({ja}) B={ab}({jb}) ｜{q[:150]}', flush=True)
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, 'A': None if aa is None else str(aa), 'B': None if ab is None else str(ab), 'jA': ja, 'jB': jb, 'B過程': rb['步驟'][:4], '題': q}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'== A1八八_同指（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        for 類 in ('觸發', '對照'):
            列 = []
            for 臂 in ('A', 'B'):
                c = [計[名, 類, 臂, j] for j in ('對', '錯', '拒')]
                if sum(c):
                    列.append(f'{臂} {c[0]}/{c[1]}/{c[2]}')
            if 列:
                print(f'{名} {類}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--服務' in sys.argv:
        服務()
    elif '--池' in sys.argv:
        池()
    elif '--卡' in sys.argv:
        卡()
    else:
        離線()
