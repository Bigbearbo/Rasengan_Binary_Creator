# -*- coding: utf-8 -*-
import json
import os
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
import 英文讀解_七二百分 as 百
鍵們 = ('英文讀解_七二百分', '英文讀解_七二百分_蓋')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _train():
    import 取題
    p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    for i, l in enumerate(open(p, encoding='utf-8')):
        if not l.strip():
            continue
        d = json.loads(l)
        號 = f'train-{i}'
        if 號 == 'train-373':
            continue
        q = d['question']
        if not 百.適用(q) or 百.改寫(q) is None:
            continue
        if 取題.是保留(號):
            continue
        yield (號, q, d['answer'].split('####')[-1].strip().replace(',', ''))

def _orca():
    池 = json.load(open(MOD / '英文階梯' / 'orca池.json', encoding='utf-8'))
    標 = {r[0]: r[1] for r in 池['列'] if not r[2]}
    for l in open(池['原始檔'], encoding='utf-8'):
        d = json.loads(l)
        if d['id'] not in 標:
            continue
        q = d['question']
        if not 百.適用(q) or 百.改寫(q) is None:
            continue
        yield (d['id'], q, str(標[d['id']]))

def _同(a, g):
    try:
        return abs(float(Fraction(str(a))) - float(Fraction(str(g).replace('$', '').strip()))) < 1e-06
    except Exception:
        return False

def main():
    import 英文讀解 as Y
    出 = _參('--出') or sys.exit('要 --出')
    上限 = int(_參('--上限', '0'))

    def 跑(v, q):
        for k in 鍵們:
            os.environ[k] = v
        try:
            return Y.解(q) or {}
        except Exception as e:
            return {'status': '例外', '拒因': repr(e)}
        finally:
            for k in 鍵們:
                os.environ.pop(k, None)
    計 = Counter()
    t0 = time.time()
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in (_參('--池') or 'train,orca').split(','):
            n = 0
            for 號, q, g in _train() if 名 == 'train' else _orca():
                n += 1
                if 上限 and n > 上限:
                    break
                ra, rb = (跑('0', q), 跑('1', q))
                a = ra.get('value') if ra.get('status') == 'ok' else None
                b = rb.get('value') if rb.get('status') == 'ok' else None
                ja = '拒' if a is None else '對' if _同(a, g) else '錯'
                jb = '拒' if b is None else '對' if _同(b, g) else '錯'
                t = f'{ja}→{jb}'
                計[名, t] += 1
                rec = {'池': 名, '題號': 號, 't': t, '關': a, '開': b, '標': g}
                if a != b or ja != jb:
                    g2 = 百.改寫(q)
                    rec['改寫'] = g2[0] if g2 else None
                    rec['題'] = q
                    print(f'  [{t}] {名} {號} {a}→{b} 標={g}｜{q[-160:]}', flush=True)
                f.write(json.dumps(rec, ensure_ascii=False, default=str) + '\n')
                f.flush()
            print(f'{名}：觸發 {n}（{time.time() - t0:.0f} 秒）', flush=True)
    for k in sorted(計):
        print(k, 計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    main()
