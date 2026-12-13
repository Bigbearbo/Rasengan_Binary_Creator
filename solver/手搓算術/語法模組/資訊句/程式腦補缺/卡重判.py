# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import sys
import zipfile
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import 缺一塊全掃 as S
ZIP = Path('__internal__/視窗AI(APP)用\\20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.zip')

def setup():
    _orig = S.G.load_brain
    S.G.load_brain = lambda rev='HEAD': _orig('工作區')
    try:
        S.setup()
    finally:
        S.G.load_brain = _orig
    return S.B

def 載入():
    z = zipfile.ZipFile(ZIP)
    P = [json.loads(l) for l in z.open('problems.jsonl')]
    gold = json.load(z.open('gold.json'))
    return (P, gold)

def 判一讀(sents, lines):
    objs = [S.R.解析.parse_one(l) for l in lines]
    return S.evaluate(sents, objs)

def 同(a, b):
    try:
        return Fraction(str(a)) == Fraction(str(b).replace(',', ''))
    except Exception:
        return False

def 題判(P, gold, only=None):
    out = {}
    for d in P:
        if only and d['id'] not in only:
            continue
        rs = {}
        for v in ('A', 'B'):
            r0 = d['reads'].get(v)
            if not r0 or not r0.get('lines'):
                continue
            r = 判一讀(d['sentences'], r0['lines'])
            rs[v] = {'status': r['status'], 'value': r.get('value'), '拒因': r.get('拒答原因')}
        oks = [r['value'] for r in rs.values() if r['status'] == 'ok']
        if not oks:
            fin = ('拒', None)
        elif len(set(map(str, oks))) > 1:
            fin = ('拒', None)
        else:
            fin = ('答', oks[0])
        g = gold.get(d['id'])
        judge = '拒' if fin[0] == '拒' else '對' if 同(fin[1], g) else '錯'
        out[d['id']] = {'判': judge, '值': fin[1], '標': g, '讀': rs}
    return out

def main():
    setup()
    args = sys.argv[1:]
    only = None
    if '--只' in args:
        i = args.index('--只')
        only = set(args[i + 1].split(','))
        args = args[:i] + args[i + 2:]
    P, gold = 載入()
    res = 題判(P, gold, only)
    from collections import Counter
    c = Counter((v['判'] for v in res.values()))
    print(dict(c))
    if args:
        Path(args[0]).write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding='utf-8')
if __name__ == '__main__':
    main()
