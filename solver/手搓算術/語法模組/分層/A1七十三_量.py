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
for _p in (MOD, MOD / '英文階梯', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
團隊 = Path('__internal__/團隊系統')
身分 = 'A1線第七十三任'

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 題們(名):
    import A1倍數表_量 as 倍
    return 倍.題們(名)

def _值(q, v):
    import 英文樣板_A1五十五 as M
    原 = os.environ.get('A1七十三上位')
    os.environ['A1七十三上位'] = v
    try:
        r = M.背景列舉合計(q)
    except Exception:
        r = None
    finally:
        if 原 is None:
            os.environ.pop('A1七十三上位', None)
        else:
            os.environ['A1七十三上位'] = 原
    return None if r is None else str(r.get('value'))
_圈字 = re.compile('(?i)\\b(?:pets?|flowers?)\\b')

def _錨(q):
    import 英文樣板_A1時點錨 as T
    原 = os.environ.get('A1時點錨')
    os.environ['A1時點錨'] = '1'
    try:
        return T.時點錨(q) is not None
    except Exception:
        return False
    finally:
        if 原 is None:
            os.environ.pop('A1時點錨', None)
        else:
            os.environ['A1時點錨'] = 原

def _觸發(q):
    return bool(_圈字.search(q)) or _值(q, '0') != _值(q, '1') or _錨(q)

def 跑臂():
    臂 = _參('--臂')
    assert 臂 in ('關', '開'), '--臂 關／開'
    for k in ('A1七十三上位', 'A1圈角色', 'A1時點錨'):
        assert os.environ.get(k, '1') == ('0' if 臂 == '關' else '1'), f'環境變數 {k} 要在啟動前設好'
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,NIM,變形卡').split(',')
    抽 = int(_參('--抽', '20'))
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f'A1七十三 兩臂 {臂}臂', mb=700, 分=20, 直跑MB=1300)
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
                for 號, q, g, _子 in xs:
                    try:
                        r = 引擎.解(q)
                    except Exception as e:
                        r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': []}
                    j = 倍._判(名, r['答'] if r['欄'] == '主' else None, g, r['步驟'])
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'{臂}臂 完成 {time.time() - t0:.0f} 秒 → {出}')

def 比():
    i = sys.argv.index('--比')
    關 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 1], encoding='utf-8')) if d}
    開 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 2], encoding='utf-8')) if d}
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    for k in sorted(關):
        a, b = (關[k], 開.get(k))
        if b is None:
            continue
        t = f"{簡(a['判'])}→{簡(b['判'])}"
        計[k[0], a['類'], t] += 1
        if t not in ('對→對', '拒→拒') or a['答'] != b['答']:
            print(k[0], a['類'], k[1], t, a['答'], '→', b['答'])
    for k in sorted(計):
        print(k, 計[k])

def 總數():
    import 引擎
    for 名 in ('驗收半', '隨機驗收'):
        L = 引擎.題集(名)
        中 = [x for x in L if _觸發(x[1])]
        計 = Counter((x[3] for x in 中))
        print(f'{名}：{len(L)} 題；觸發 {sum(計.values())}（分階 {dict(計)}）')
        if '--臂' in sys.argv:
            判計 = Counter()
            for _號, q, g, 階 in 中:
                r = 引擎.解(q)
                判計[階, 引擎.判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'] += 1
            print(f"  {_參('--臂')}臂 觸發題判分：{dict(判計)}")
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    elif '--總數' in sys.argv:
        總數()
    else:
        跑臂()
