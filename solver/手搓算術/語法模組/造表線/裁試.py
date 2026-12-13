# -*- coding: utf-8 -*-
import sys, os, json, time, importlib.util, subprocess
M = os.environ['語法模組']
sys.path.insert(0, M)
import 補丁
_P = subprocess.Popen

def P(a, *b, **k):
    return _P([x for x in a if x != '-I'] if isinstance(a, list) else a, *b, **k)
subprocess.Popen = P
os.environ.setdefault('造表線_接主答', '族先')
os.environ.setdefault('造表線_接主答_範圍', '族')
sp = importlib.util.spec_from_file_location('造表線接主答', sys.argv[1])
J = importlib.util.module_from_spec(sp)
sp.loader.exec_module(J)
import 英文讀解 as ER
c = {}
for o in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '異答案例.json'))):
    if o['版'] != '今樹':
        continue
    e = ER.解(o['題'])
    r = {'欄': '主', '答': e.get('value'), '路': e.get('讀法'), '步驟': [str(x) for x in e.get('過程') or []], '標記': [], '通報': e.get('通報') or [], '各路': {}, '拒因': ''}
    r = J.掛(o['題'], r)
    判 = '拒' if r['答'] is None else '對' if str(r['答']) == o['標'] else '錯'
    c[判] = c.get(判, 0) + 1
    print(o['題號'], '標', o['標'], '→', 判, r['答'], '|', (r.get('造表線') or {}).get('裁'), str((r.get('造表線') or {}).get('理由', ''))[:44], flush=True)
print(c)
