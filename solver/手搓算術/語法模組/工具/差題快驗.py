# -*- coding: utf-8 -*-
import sys, json, importlib.util, contextlib, io, time
sys.path[:0] = ['.', '工具']
t0 = time.time()
import 指揮前置量測 as 量, 指揮前置 as Z, importlib
from 數量正規 import 正規
新 = importlib.import_module(sys.argv[2])
s = importlib.util.spec_from_file_location('舊版', sys.argv[1])
舊 = importlib.util.module_from_spec(s)
舊.__file__ = 新.__file__
src = open(sys.argv[1], encoding='utf-8').read()
exec(compile(src, 新.__file__, 'exec'), 舊.__dict__)
f, g = (getattr(舊, sys.argv[3]), getattr(新, sys.argv[3]))
帳 = {}
for l in open('__internal__/head_82094227.jsonl', encoding='utf-8'):
    d = json.loads(l)
    帳[d['尺'], str(d['號'])] = d['事實表']['判']
尺們 = sorted({k[0] for k in 帳})
n = 0
差 = []
for 尺 in 尺們:
    try:
        題 = 量.尺題(尺)
    except Exception as e:
        print('讀不到', 尺, type(e).__name__)
        continue
    for t in 題:
        n += 1
        q, _, 拒 = 正規(t['文'])
        if 拒:
            continue
        if f(q) != g(q):
            差.append((尺, t))
print('全部', n, '題（', len(尺們), '份尺）｜改寫結果有差', len(差), '題｜', round(time.time() - t0), '秒', flush=True)
import collections
計 = collections.Counter()
from 跑檔 import *
from fractions import Fraction

def 值(x):
    try:
        return Fraction(str(x).strip().split()[0].replace('$', '').replace(',', ''))
    except Exception:
        return str(x).strip()
for 尺, t in 差:
    with contextlib.redirect_stdout(io.StringIO()):
        r = Z.事實表答(t['文'])
    應拒 = str(t['標']).strip() in ('拒', 'None', '') or t['標'] is None
    判 = ('錯' if 應拒 else '對' if 值(r['答']) == 值(t['標']) else '錯') if r['判'] == '答' else '拒'
    前 = 帳.get((尺, str(t['號'])), '?')
    計[前 + '→' + 判] += 1
    if 前 != 判 or 判 == '錯':
        print(前, '→', 判, t['號'], '標', t['標'], '答', r['答'], '|', t['文'][:230])
print(dict(計), round(time.time() - t0), '秒')
