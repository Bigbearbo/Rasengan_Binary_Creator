# -*- coding: utf-8 -*-
import json
import os
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
團隊 = Path('__internal__/團隊系統')
身分 = 'A1線第七十四任'
保留 = ('驗收半', '隨機驗收')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _問句(q):
    s = [x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x]
    qs = [x for x in s if x.endswith('?')]
    return qs[-1] if qs else s[-1] if s else ''
_腦 = {}

def _觸發(q):
    if 'm' not in _腦:
        import importlib.util
        spec = importlib.util.spec_from_file_location('程式腦_A74', MOD / '資訊句' / '程式腦.py')
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _腦['m'] = m
        _腦['類'] = re.compile('(?i)\\b(?:' + '|'.join(sorted(m.B12_COLLECTIVE)) + ')(?:s|es)?\\b|\\bchildren\\b|\\bfish\\b')
    m = _腦['m']
    t = _問句(q)
    return bool(_腦['類'].search(t) or m.A74_ANCHOR_NOUN_RE.search(t) or m.A74_ANCHOR_CLAUSE_RE.search(t))

def 題們(名):
    import A1倍數表_量 as 倍
    if 名 in 保留:
        import 引擎
        return [(x[0], x[1], x[2], x[3]) for x in 引擎.題集(名)]
    return 倍.題們(名)

def 跑臂():
    臂 = _參('--臂')
    assert 臂 in ('關', '開'), '--臂 關／開'
    for k in ('A1七十四B12成員', 'A1七十四時點錨'):
        assert os.environ.get(k, '1') == ('0' if 臂 == '關' else '1'), f'環境變數 {k} 要在啟動前設好'
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,NIM,變形卡,驗收半,隨機驗收').split(',')
    抽 = int(_參('--抽', '20'))
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f'A1七十四 兩臂 {臂}臂', mb=700, 分=20, 直跑MB=1300)
    import A1倍數表_量 as 倍
    import 引擎
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(x[1])]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261206).sample(沒, min(抽, len(沒)))
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，抽沒觸發 {len(樣)}', flush=True)
            for 類, xs in (('觸發', 中), ('抽樣', 樣)):
                for x in xs:
                    號, q, g = (x[0], x[1], x[2])
                    階 = x[3] if 名 in 保留 and len(x) > 3 else ''
                    try:
                        r = 引擎.解(q)
                    except Exception as e:
                        r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': []}
                    j = 倍._判(名, r['答'] if r['欄'] == '主' else None, g, r['步驟'])
                    路答 = None
                    if 類 == '觸發':
                        try:
                            p = 引擎.路_程式讀題(q)
                            路答 = None if p['判'] != '答' else str(p['答'])
                            路判 = 倍._判(名, p['答'], g, p['步驟']) if p['判'] == '答' else '拒'
                        except Exception:
                            路判 = '拒'
                    else:
                        路判 = None
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, '階': str(階), '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j, '程式答': 路答, '程式判': 路判}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'{臂}臂 完成 {time.time() - t0:.0f} 秒 → {出}')

def 比():
    i = sys.argv.index('--比')
    關 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 1], encoding='utf-8')) if d}
    開 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 2], encoding='utf-8')) if d}
    計, 路計, 階計 = (Counter(), Counter(), Counter())
    簡 = lambda j: None if j is None else '對' if j == '對' else '拒' if j == '拒' else '錯'
    for k in sorted(關):
        a, b = (關[k], 開.get(k))
        if b is None:
            continue
        t = f"{簡(a['判'])}→{簡(b['判'])}"
        計[k[0], a['類'], t] += 1
        if k[0] in 保留:
            階計[k[0], a.get('階'), '關', 簡(a['判'])] += 1
            階計[k[0], a.get('階'), '開', 簡(b['判'])] += 1
        elif t not in ('對→對', '拒→拒') or a['答'] != b['答']:
            print('引擎', k[0], a['類'], k[1], t, a['答'], '→', b['答'])
        if a['類'] == '觸發':
            u = f"{簡(a['程式判'])}→{簡(b['程式判'])}"
            路計[k[0], u] += 1
            if k[0] not in 保留 and (u not in ('對→對', '拒→拒') or a['程式答'] != b['程式答']):
                print('程式讀題路', k[0], k[1], u, a['程式答'], '→', b['程式答'])
    print('== 引擎 ==')
    for k in sorted(計):
        print(k, 計[k])
    print('== 程式讀題路（觸發題）==')
    for k in sorted(路計):
        print(k, 路計[k])
    print('== 保留尺 分階（觸發＋抽樣，只總數）==')
    for k in sorted(階計, key=str):
        print(k, 階計[k])
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    else:
        跑臂()
