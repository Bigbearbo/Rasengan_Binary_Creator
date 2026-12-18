# -*- coding: utf-8 -*-
import datetime
import importlib.util
import json
import os
import random
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
os.chdir(MOD)
os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1'})
GPT30 = ('分層/使用者GPT30_1217.jsonl', '分層/使用者GPT30泛化_1217.jsonl')

def _載(名, 檔):
    s = importlib.util.spec_from_file_location(名, MOD / '工具' / 檔)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def main(a):
    if not a or a[0] in ('-h', '--help') or '--基' not in a:
        print(__doc__)
        return 2
    取 = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    基 = {}
    for l in open(取('--基'), encoding='utf-8'):
        o = json.loads(l)
        基[o['尺'], o['號']] = o['事實表']
    量 = _載('指揮前置量測', '指揮前置量測.py')
    跑 = _載('跑檔', '跑檔.py')
    import 指揮前置 as 指
    尺們 = sorted({r for r, _ in 基})
    題 = {}
    for r in 尺們:
        for t in 量.尺題(r):
            題[r, t['號']] = t
    種子 = int(取('--種子', datetime.datetime.now().strftime('%m%d%H%M')))
    對題 = sorted((k for k, v in 基.items() if v['判'] == '對' and k[0] not in GPT30 and (k in 題)))
    抽 = random.Random(種子).sample(對題, min(int(取('--抽', 200)), len(對題)))
    gpt = sorted((k for k in 題 if k[0] in GPT30))
    受 = [x for x in (取('--號', '') or '').split(',') if x]
    if '--號' not in a:
        受影響題 = _載('受影響題', '受影響題.py')
        受 = 受影響題.算(題, [a[i + 1] for i, x in enumerate(a) if x == '--樣' and i + 1 < len(a)])
    受鍵 = [k for k in 題 if k[1] in 受]

    def 判(k):
        t = 題[k]
        r = 指.事實表答(t['文'])
        if r['判'] != '答':
            return ('拒', None, r['因'][:120])
        return ('對' if 跑._同(r['答'], t['標']) else '錯', r['答'], '')
    print(f'種子 {種子}｜抽 {len(抽)}／對題 {len(對題)}｜GPT30 {len(gpt)}｜受影響 {len(受鍵)}')
    壞 = []
    for k in 受鍵:
        j, 答, 因 = 判(k)
        print(f"  受影響 {k[1]}（{k[0]}）：{基.get(k, {}).get('判', '?')} → {j} {(答 if 答 is not None else 因)}")
        if 基.get(k, {}).get('判') == '對' and j != '對' or j == '錯':
            壞.append((k, 基.get(k, {}).get('判'), j, 答, 因))
    計 = {'對': 0, '錯': 0, '拒': 0}
    for k in 抽 + gpt:
        j, 答, 因 = 判(k)
        if k in gpt:
            計[j] += 1
        舊 = 基.get(k, {}).get('判')
        if 舊 == '對' and j != '對' or j == '錯':
            壞.append((k, 舊, j, 答, 因))
    print(f"GPT30 兩份：對 {計['對']}／錯 {計['錯']}／拒 {計['拒']}")
    for k, 舊, j, 答, 因 in 壞:
        print(f'  ✗ {k[1]}（{k[0]}）：{舊} → {j} {(答 if 答 is not None else 因)}')
    print('過' if not 壞 else f'未過：{len(壞)} 題')
    return 0 if not 壞 else 1
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
