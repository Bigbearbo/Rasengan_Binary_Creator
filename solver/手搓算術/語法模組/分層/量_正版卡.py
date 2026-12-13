# -*- coding: utf-8 -*-
import sys, json, re, zipfile, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
from 分層 import 轉換層 as C
Z = Path(sys.argv[1]) if len(sys.argv) > 1 else G.parent.parent.parent / '視窗AI(APP)用' / '20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.zip'
R = [json.loads(l) for l in (G / '正版卡' / '正版卡_共用.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
拒 = set(re.findall('^- (train-\\d+)：', (G / '讀題統合v2_視窗Claude' / '正版卡_程式缺口.md').read_text(encoding='utf-8'), re.M))
out = {}
for 名, 開 in (('嚴', None), ('寬', C.寬)):
    res = {x['題號']: C.答(J.parse(x['卡']), 開=開) for x in R}
    gold = json.load(zipfile.ZipFile(Z).open('gold.json'))
    c = collections.Counter()
    逐 = {}
    for k, r in res.items():
        g = '程式腦拒' if k in 拒 else '程式腦答'
        判 = '拒' if r['status'] != 'ok' else '對' if F(r['value']) == F(str(gold[k]).replace(',', '')) else '錯'
        c[f'{g}→{判}'] += 1
        逐[k] = {'判': 判, '值': r.get('value'), '標': gold[k], '拒因': r.get('reason'), '式': r.get('式'), '程式腦': g}
    out[名] = {'統計': dict(c), '逐題': 逐}
    print(名, dict(sorted(c.items())))
(Path(__file__).resolve().parent / 'result_正版卡100.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
