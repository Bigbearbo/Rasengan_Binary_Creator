# -*- coding: utf-8 -*-
import collections
import os
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MOD / '資訊句'))
os.environ.setdefault('英文讀解', '1')

def _題們(名):
    import 外池
    if 名 == '外池':
        return [(pid, q, g) for _, pid, q, g in 外池.外池題()]
    if 名 == '開發':
        return [(號, q, g) for 半, _, 號, q, g in 外池.切半題() if 半 == '開發']
    import json
    out = []
    for f in ('讀英文三_七例.jsonl', '讀英文四_句型族.jsonl', '讀英文五_句型族.jsonl', '讀英文六_句型族.jsonl', '讀英文五_速率時段_預設關.jsonl', '讀英文六_預設關.jsonl', '讀英文七_句型族.jsonl'):
        p = MOD / '分層' / '變形卡' / f
        if p.exists():
            for ln in open(p, encoding='utf-8'):
                if ln.strip():
                    c = json.loads(ln)
                    out.append((c['題號'], c['題'], c['期望']))
    return out

def 驗(名):
    import 英文讀解 as ER
    import 程式腦 as B
    計 = collections.Counter()
    例 = []
    for 號, q, g in _題們(名):
        r = ER.解(q)
        if r['status'] != 'ok':
            continue
        計['答'] += 1
        卡 = r.get('資訊句卡')
        if not 卡:
            continue
        計['有卡'] += 1
        if 卡[-1]['概念'] == '未讀':
            計['所求型未涵蓋'] += 1
            continue
        try:
            b = B.solve(卡)
        except Exception as e:
            b = {'status': 'refused', '拒答原因': f'例外 {type(e).__name__}'}
        if b.get('status') != 'ok':
            計['卡拒'] += 1
            例.append((號, '卡拒', r['value'], b.get('拒答原因')))
            continue
        if Fraction(str(b['value'])) == Fraction(r['value']):
            計['卡同答'] += 1
        else:
            計['卡異答'] += 1
            例.append((號, '卡異答', r['value'], b['value']))
    print(f"{名}：答 {計['答']}／有卡 {計['有卡']}／卡同答 {計['卡同答']}／卡異答 {計['卡異答']}／卡拒 {計['卡拒']}／所求型未涵蓋 {計['所求型未涵蓋']}")
    for x in 例[:10]:
        print('   ', *x)
    return 計
if __name__ == '__main__':
    a = sys.argv[1:]
    只 = a[a.index('--只') + 1] if '--只' in a else None
    for 名 in ('變形', '開發', '外池'):
        if 只 is None or 只 == 名:
            驗(名)
