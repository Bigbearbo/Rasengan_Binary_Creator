# -*- coding: utf-8 -*-
import json, sys, collections, random
from pathlib import Path
HERE = Path(__file__).resolve().parent
名 = sys.argv[1]
kind = sys.argv[2] if len(sys.argv) > 2 else '錯'
n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
格 = sys.argv[4] if len(sys.argv) > 4 else ''
f = sys.argv[5] if len(sys.argv) > 5 else 'result_問句量老實.json'
d = json.load(open(HERE / f, encoding='utf-8'))[名]
sys.path.insert(0, str(HERE.parents[0] / '問句量尺'))
import 判分 as J
xs = [x for x in d['細'] if x['結果'] == kind]
if 格:
    ys = []
    for x in xs:
        j = J.判({'主': x['標準'][0], '物': x['標準'][1], '時': x['標準'][2], '問句': x['問句']}, tuple(x['讀']) if x['讀'] else None)
        if j['格'] and (not j['格'].get(格, True)) and (sum((1 for v in j['格'].values() if not v)) == 1):
            ys.append(x)
    xs = ys
random.Random(3).shuffle(xs)
for x in xs[:n]:
    print(x['題號'], '|', x['問句'][:110], '| 讀', x['讀'], '| 標', x['標準'])
print(len(xs))
