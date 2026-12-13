# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
from fractions import Fraction

def n(x):
    try:
        return Fraction(str(x).replace(',', '').replace('$', ''))
    except Exception:
        return None
Q = [json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf8') if l.strip()]
條 = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else '換字表.jsonl', encoding='utf8') if l.strip()]
Z.解._換表 = 條
出 = open('換字驗_結果.jsonl', 'w', encoding='utf8')
for c in 條:
    題 = [d for d in Q if re.search(c['原'], re.sub('\\s+', ' ', d['題目']))]
    k = {'拒→對': 0, '拒→錯': 0}
    錯例 = []
    for d in 題:
        os.environ['造表線_換字'] = '0'
        try:
            v0, _ = Z.解(d['題目'])
        except Exception:
            v0 = None
        if v0 is not None:
            continue
        os.environ['造表線_換字'] = '1'
        os.environ['造表線_換字只'] = c['名']
        try:
            v1, _ = Z.解(d['題目'])
        except Exception:
            v1 = None
        if v1 is not None:
            ok = n(v1) == n(d['標答'])
            k['拒→對' if ok else '拒→錯'] += 1
            if not ok:
                錯例.append(d['題號'])
    r = {'名': c['名'], '對得上': len(題), **k, '判': '可收' if k['拒→對'] and (not k['拒→錯']) else '沒用' if not k['拒→錯'] else '不收', '錯例': 錯例}
    出.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(r, flush=True)
