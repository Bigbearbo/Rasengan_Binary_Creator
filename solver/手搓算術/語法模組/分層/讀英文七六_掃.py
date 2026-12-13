# -*- coding: utf-8 -*-
import json
import re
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

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預
型 = _參('--型', '虛化')
_錢 = re.compile('(?i)\\b(?:dimes?|nickels?|pennies|penny)\\b|\\bquarters\\b(?! of)|\\b(?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten) quarters?\\b(?! of)')
_序 = re.compile('(?i)\\b(?:first|second|third|fourth|fifth|\\d+(?:st|nd|rd|th)) (?:in line|place|from the (?:front|back|left|right|top|bottom))\\b|\\bspots? (?:in front of|behind)\\b')
_分合 = re.compile("(?i)\\b(?:half|a third|a quarter|one-third|one-fourth|\\d+/\\d+|\\d+%) of (?:all (?:the|of the|their|his|her) [a-z]+|(?:the )?[A-Z][a-z]+ and [A-Z][a-z]+'s (?:total|combined)|their (?:total|combined))")

def _觸(q):
    if 型 == '虛化':
        import 英文讀解_七六虛化 as V
        return V.適用(q) and V.改寫(q) is not None
    return bool({'錢幣': _錢, '序位': _序, '分合': _分合}[型].search(q))

def _train():
    import 取題
    p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    for i, l in enumerate(open(p, encoding='utf-8')):
        if not l.strip():
            continue
        d = json.loads(l)
        號 = f'train-{i}'
        if 號 == 'train-373' or not _觸(d['question']) or 取題.是保留(號):
            continue
        yield (號, d['question'], d['answer'].split('####')[-1].strip().replace(',', ''))

def _orca(上限):
    池 = json.load(open(MOD / '英文階梯' / 'orca池.json', encoding='utf-8'))
    標 = {r[0]: r[1] for r in 池['列'] if not r[2]}
    n = 0
    for l in open(池['原始檔'], encoding='utf-8'):
        d = json.loads(l)
        if d['id'] not in 標 or not _觸(d['question']):
            continue
        n += 1
        if 上限 and n > 上限:
            return
        yield (d['id'], d['question'], str(標[d['id']]))

def _同(a, g):
    try:
        return abs(float(Fraction(str(a))) - float(Fraction(str(g).replace('$', '').strip()))) < 1e-06
    except Exception:
        return False

def _判(r, g):
    v = r.get('value') if r and r.get('status') == 'ok' else None
    return (v, '拒' if v is None else '對' if _同(v, g) else '錯')

def main():
    import 英文讀解 as Y
    import 英文讀解_七六虛化 as V
    出 = _參('--出') or sys.exit('要 --出')
    上限 = int(_參('--orca上限', '3000'))
    計 = Counter()
    t0 = time.time()
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in (_參('--池') or 'train,orca').split(','):
            n = 0
            for 號, q, g in _train() if 名 == 'train' else _orca(上限):
                n += 1
                try:
                    r0 = Y.解(q) or {}
                except Exception as e:
                    r0 = {'status': '例外', '拒因': repr(e)}
                a, ja = _判(r0, g)
                rec = {'池': 名, '題號': 號, '原': ja, '原答': a, '標': g}
                if 型 == '虛化' and ja == '拒':
                    q2, 說 = V.改寫(q)
                    try:
                        r1 = Y.解(q2) or {}
                    except Exception as e:
                        r1 = {'status': '例外', '拒因': repr(e)}
                    b, jb = _判(r1 if V._乾淨(r1) else {}, g)
                    rec.update(改=jb, 改答=b, 說=說, 改寫=q2)
                    if jb != '拒':
                        print(f'  [拒→{jb}] {名} {號} {b} 標={g}｜{說}｜{q2[:170]}', flush=True)
                    計[名, '拒→' + jb] += 1
                else:
                    計[名, ja] += 1
                    if ja != '對':
                        rec['題'] = q
                        rec['拒因'] = str(r0.get('拒因', ''))[:200]
                f.write(json.dumps(rec, ensure_ascii=False, default=str) + '\n')
                f.flush()
                if n % 50 == 0:
                    print(f'{名} {n} 題（{time.time() - t0:.0f} 秒）', flush=True)
            print(f'{名}：觸發 {n}（{time.time() - t0:.0f} 秒）', flush=True)
    for k in sorted(計):
        print(k, 計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    main()
