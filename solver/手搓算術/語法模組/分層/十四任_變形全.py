# -*- coding: utf-8 -*-
import glob
import json
import os
import sys
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
sys.stdout.reconfigure(encoding='utf-8')
import 思考迴圈 as T

def _同(a, g):
    try:
        return abs(float(F(str(a))) - float(F(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        return False
出 = open(sys.argv[sys.argv.index('--出') + 1], 'w', encoding='utf-8') if '--出' in sys.argv else None
for p in sorted(glob.glob(str(HERE / '思考迴圈_*變形.jsonl'))):
    好, 壞 = (0, [])
    for d in map(json.loads, (l for l in open(p, encoding='utf-8') if l.strip())):
        try:
            x = T.想(d['題'], 讀回=T.讀回_英文讀解)
            得 = '拒' if x['答'] is None else str(x['答'])
        except Exception as e:
            得 = f'例外 {type(e).__name__}'
        ok = 得 == '拒' if str(d['期望']) == '拒' else 得 != '拒' and _同(得, d['期望'])
        好 += ok
        if not ok:
            壞.append(f"{d['題號']}（得 {得} 期 {d['期望']}）")
        if 出:
            出.write(json.dumps({'檔': os.path.basename(p), '題號': d['題號'], '得': 得, '期': str(d['期望']), '對': ok}, ensure_ascii=False) + '\n')
    print(f'{os.path.basename(p)}：對 {好}／{好 + len(壞)}' + (f"｜不對：{'、'.join(壞)}" if 壞 else ''), flush=True)
