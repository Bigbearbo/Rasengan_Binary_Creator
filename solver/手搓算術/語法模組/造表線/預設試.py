# -*- coding: utf-8 -*-
import sys, os, json, importlib.util, subprocess, re, random
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁
_P = subprocess.Popen
subprocess.Popen = lambda a, *b, **k: _P([x for x in a if x != '-I'] if isinstance(a, list) else a, *b, **k)
for k in list(os.environ):
    if k.startswith('造表線_接主答'):
        del os.environ[k]
sp = importlib.util.spec_from_file_location('造表線接主答', sys.argv[1])
J = importlib.util.module_from_spec(sp)
sp.loader.exec_module(J)
import 英文讀解 as ER
from fractions import Fraction as F
主 = {json.loads(l)['題號']: json.loads(l) for l in open('表對照.jsonl')}
Q = {json.loads(l)['題號']: json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf8') if l.strip()}
random.seed(7)
拒 = random.sample([i for i in Q if 主[i]['主答'] in (None, 'None')], 60)
答 = random.sample([i for i in Q if 主[i]['主答'] not in (None, 'None')], 30)
c = {}
for 組, 題 in (('主拒', 拒), ('主答', 答)):
    for i in 題:
        q = re.sub('\\s+', ' ', Q[i]['題目']).strip()
        e = ER.解(q)
        有 = e.get('value') is not None
        r = {'欄': '主' if 有 else '拒', '答': e.get('value'), '路': e.get('讀法'), '步驟': [], '標記': [], '通報': e.get('通報') or [], '各路': {}, '拒因': ''}
        前 = r['答']
        r = J.掛(q, r)
        判 = '拒' if r['答'] is None else '對' if F(str(r['答'])) == F(str(Q[i]['標答'])) else '錯'
        動 = '動' if str(r['答']) != str(前) else '不動'
        k = f"{組}｜{判}｜{動}｜{(str(r.get('路'))[:6] if 動 == '動' else '')}"
        c[k] = c.get(k, 0) + 1
for k in sorted(c):
    print(c[k], k)
