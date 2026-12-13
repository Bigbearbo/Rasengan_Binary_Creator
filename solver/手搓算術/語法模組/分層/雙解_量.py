# -*- coding: utf-8 -*-
import json
import os
import random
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
身分 = '雙解線第一任'

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 題們(名):
    if 名 == '尺二':
        import 比率骨架_量 as 比
        return 比.尺二()
    import 引擎
    見 = set()
    return [x for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def _一題(引擎, q, g):
    r = 引擎.解(q)
    j = 引擎.判(r['答'], g, r['步驟']) if r['欄'] != '拒' else '拒'
    條 = r.get('條件答案') or []
    中 = False
    if 條 and g is not None:
        try:
            中 = any((引擎.判(c['答'], g) == '對' for c in 條))
        except Exception:
            中 = False
    return (r, j, 條, 中)

def 跑臂():
    臂 = _參('--臂')
    assert 臂 in ('關', '開'), '--臂 關／開'
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池').split(',')
    抽 = int(_參('--抽', '30'))
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f'雙解 兩臂 {臂}臂', mb=1100, 分=25)
    os.environ['雙解'] = '1' if 臂 == '開' else '0'
    import 引擎
    import 雙解
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if 雙解.觸發(x[1])]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261205).sample(沒, min(抽, len(沒)))
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，抽沒觸發 {len(樣)}', flush=True)
            for 類, xs in (('觸發', 中), ('抽樣', 樣)):
                for 號, q, g, _子 in xs:
                    r, j, 條, 命 = _一題(引擎, q, g)
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j, '標': str(g), '條件歧義': r.get('條件歧義'), '條件答案': 條, '分支中': 命}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'{臂}臂 完成 {time.time() - t0:.0f} 秒 → {出}')

def 比():
    i = sys.argv.index('--比')
    關 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 1], encoding='utf-8')) if d}
    開 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 2], encoding='utf-8')) if d}
    變, 計, 條, 中, 型 = (Counter(), Counter(), Counter(), Counter(), Counter())
    for k in sorted(關):
        a, b = (關[k], 開.get(k))
        if b is None:
            continue
        計[k[0]] += 1
        if (a['欄'], a['答'], a['判']) != (b['欄'], b['答'], b['判']):
            變[k[0]] += 1
            print('主答欄變動', k, a['欄'], a['答'], a['判'], '→', b['欄'], b['答'], b['判'])
        if b.get('條件答案'):
            條[k[0]] += 1
            中[k[0]] += bool(b.get('分支中'))
            型[k[0], b['條件歧義']] += 1
            print('條件答案', k[0], k[1], b['條件歧義'], [c['鍵'] + '=' + c['答'] for c in b['條件答案']], '標', b['標'], '中' if b.get('分支中') else '')
    for 名 in 計:
        print(f'{名}：比 {計[名]} 題，主答欄變動 {變[名]}；條件答案 {條[名]} 題，分支等於標答 {中[名]}')
    print('各型：', dict(型))

def 驗收總數():
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, '雙解 隨機驗收 總數', mb=1100, 分=10)
    import 引擎
    import 雙解
    L = [x for x in 引擎.題集('隨機驗收') if 雙解.觸發(x[1])]
    os.environ['雙解'] = '0'
    關 = [(_r['欄'], _r['答'], _j) for _r, _j, _c, _m in (_一題(引擎, q, g) for _號, q, g, _ in L)]
    os.environ['雙解'] = '1'
    變 = 條 = 中 = 0
    for (號, q, g, _), a in zip(L, 關):
        r, j, c, m = _一題(引擎, q, g)
        變 += (r['欄'], r['答'], j) != a
        條 += bool(c)
        中 += bool(m)
    print(f'隨機驗收 400：觸發 {len(L)}；主答欄變動 {變}；條件答案 {條} 題，分支等於標答 {中}')
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if '--比' in sys.argv:
        比()
    elif '--驗收總數' in sys.argv:
        驗收總數()
    else:
        跑臂()
