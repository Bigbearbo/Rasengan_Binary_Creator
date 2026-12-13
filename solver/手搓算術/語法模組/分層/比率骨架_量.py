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
for _p in (MOD, MOD / '英文階梯'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
團隊 = Path('__internal__/團隊系統')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 尺二():
    尺 = json.load(open(MOD / '英文階梯' / '隨機池二.json', encoding='utf-8'))
    號們 = 尺['開發']
    要 = set(號們)
    題 = {}
    for i, l in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        if l.strip():
            d = json.loads(l)
            k = d.get('id') or f'train-{i}'
            if k in 要:
                m = re.search('####\\s*(-?[\\d,\\.]+)', d['answer'])
                題[k] = (d['question'], m.group(1).replace(',', '') if m else None)
    return [(k, 題[k][0], 題[k][1], '尺二') for k in 號們 if k in 題]
身分 = '比率骨架線第四任'
全尺 = '隨機開發,尺二,開發,外池,NIM,變形卡'

def 判(名, 答, g, 步驟=()):
    if 名 == '變形卡':
        import 卡兩臂
        return 卡兩臂._判(g, {'value': 答})
    import 引擎
    return 引擎.判(答, g, 步驟) if 答 is not None else '拒'

def 題們(名):
    import 引擎
    if 名 == '尺二':
        return 尺二()
    if 名 == 'NIM':
        import 外池
        return [(pid, q, g, 'NIM') for _s, pid, q, g in 外池.NIM候選題()]
    if 名 == '變形卡':
        import 卡兩臂
        return [(d['題號'], d['題'], d, '卡') for d in 卡兩臂.卡們()]
    見 = set()
    return [x for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def 包開臂():
    import 英文讀解 as ER
    import 英文讀解_比率表 as B
    os.environ['比率表'] = '1'
    原 = ER.解
    深 = [0]

    def 解(q):
        if 深[0]:
            return 原(q)
        深[0] += 1
        try:
            r = 原(q)
        finally:
            深[0] -= 1
        return B.掛(q, r)
    ER.解 = 解

def 跑臂():
    臂 = _參('--臂')
    assert 臂 in ('關', '開'), '--臂 關／開'
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or 全尺).split(',')
    抽 = int(_參('--抽', '20'))
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f'比率表 兩臂 {臂}臂', mb=700, 分=6, 直跑MB=1300)
    import 英文讀解_比率表 as B
    if 臂 == '開':
        包開臂()
    else:
        os.environ['比率表'] = '0'
    import 引擎
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if B.試(x[1])]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261205).sample(沒, min(抽, len(沒)))
            print(f'{名}：{len(L)} 題，比率表觸發 {len(中)}，抽沒觸發 {len(樣)}', flush=True)
            for 類, xs in (('觸發', 中), ('抽樣', 樣)):
                for 號, q, g, _子 in xs:
                    try:
                        r = 引擎.解(q)
                    except Exception as e:
                        r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': []}
                    j = 判(名, r['答'] if r['欄'] == '主' else None, g, r['步驟'])
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j, '比率表': any(('比率表 骨架' in str(s) for s in r['步驟']))}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'{臂}臂 完成 {time.time() - t0:.0f} 秒 → {出}')

def 驗收總數():
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, '比率表 隨機驗收 總數', mb=700, 分=3, 直跑MB=1300)
    import 英文讀解_比率表 as B
    import 引擎
    L = 引擎.題集('隨機驗收')
    中 = [x for x in L if B.試(x[1])]
    計 = Counter()
    os.environ['比率表'] = '0'
    關 = {}
    for 號, q, g, _ in 中:
        r = 引擎.解(q)
        關[號] = 引擎.判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
    包開臂()
    for 號, q, g, _ in 中:
        r = 引擎.解(q)
        開 = 引擎.判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
        計[f'{關[號]}→{開}'] += 1
    print(f'隨機驗收 400：比率表觸發 {len(中)}；轉移總數 {dict(計)}')

def 卡():
    from fractions import Fraction
    import 英文讀解_比率表 as B
    總 = 壞 = 答 = 0
    if '--只族' in sys.argv:
        卡列 = [json.loads(l) for f in sorted((HERE / '變形卡').glob('比率骨架*_族.jsonl')) for l in open(f, encoding='utf-8') if l.strip()]
    else:
        import 卡兩臂
        卡列 = 卡兩臂.卡們()
    for d in 卡列:
        if True:
            自 = d['題號'].startswith('變形-比率骨架')
            r = B.試(d['題'])
            if r is None and (not 自):
                continue
            總 += 1
            答 += r is not None
            得 = '拒' if r is None else r['value']
            可 = [d['期望']] + list(d.get('可接受', []))
            ok = any((e == '拒' and 得 == '拒' or (e != '拒' and 得 != '拒' and (Fraction(str(e)) == Fraction(得))) for e in 可))
            if not ok:
                壞 += 1
                print(f"  ✗ {d['題號']} 期望 {d['期望']} 得 {得}（{(B.拒因() if r is None else '')}）")
    print(f'卡（自己的族全部＋別人的卡中比率表有答的）{總 - 壞}/{總}；比率表有答 {答}')

def 比():
    a, b = sys.argv[sys.argv.index('--比') + 1:sys.argv.index('--比') + 3]
    A = {(d['尺'], d['題號']): d for d in map(json.loads, open(a, encoding='utf-8'))}
    B_ = {(d['尺'], d['題號']): d for d in map(json.loads, open(b, encoding='utf-8'))}
    計 = {}
    for k in A:
        if k not in B_:
            continue
        x, y = (A[k], B_[k])
        c = 計.setdefault(k[0], Counter())
        if x['判'] != y['判']:
            c[f"{x['判']}→{y['判']}"] += 1
            print(f"  {k[0]} {k[1]}（{x['類']}）：{x['判']}→{y['判']}  關答 {x['答']}（{x['路']}）→ 開答 {y['答']}（{y['路']}）")
        if x['類'] == '抽樣':
            c['抽樣同' if (x['判'], x['答']) == (y['判'], y['答']) else '抽樣不同'] += 1
    for 名, c in 計.items():
        print(名, dict(c))
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    elif '--卡' in sys.argv:
        卡()
    elif '--驗收總數' in sys.argv:
        驗收總數()
    else:
        跑臂()
