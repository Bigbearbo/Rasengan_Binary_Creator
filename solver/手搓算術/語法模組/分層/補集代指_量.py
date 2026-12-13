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
身分 = '補集代指線第三任'
全尺 = '隨機開發,尺二,開發,外池,NIM,變形卡'

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 題們(名):
    import 比率骨架_量 as M
    return M.題們(名)

def 判(名, 答, g, 步驟=()):
    import 比率骨架_量 as M
    return M.判(名, 答, g, 步驟)
讀前 = '--讀前' in sys.argv

def 包讀前():
    import 英文讀解 as ER
    import 英文讀解_代指段 as D
    原 = ER.解
    深 = [0]

    def 解(q, *a, **k):
        if 深[0]:
            return 原(q, *a, **k)
        深[0] += 1
        try:
            q2, 綁 = D.前處理(q)
            r = 原(q2, *a, **k)
            if q2 != q and isinstance(r, dict):
                說 = '；'.join((f"{b.get('原字')}→{b.get('改寫成')}" for b in 綁 if b.get('改寫成')))
                r = dict(r, 過程=list(r.get('過程', [])) + [f'（補集代指讀前：{說}｜{q2[:200]}）'])
            return r
        finally:
            深[0] -= 1
    ER.解 = 解

def _觸發(D, q):
    return (D.前處理(q)[0] if 讀前 else D.解(q)[0]) != q

def 跑臂():
    臂 = _參('--臂')
    assert 臂 in ('關', '開'), '--臂 關／開'
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or 全尺).split(',')
    抽 = int(_參('--抽', '20'))
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f"補集代指{('讀前' if 讀前 else '')} 兩臂 {臂}臂", mb=700, 分=10, 直跑MB=1300)
    if 讀前:
        os.environ['補集代指'] = '0'
        os.environ['補集代指_讀前'] = '0'
        if 臂 == '開':
            包讀前()
    else:
        os.environ['補集代指'] = '1' if 臂 == '開' else '0'
    import 英文讀解_代指段 as D
    import 引擎
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(D, x[1])]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261205).sample(沒, min(抽, len(沒)))
            print(f'{名}：{len(L)} 題，改寫觸發 {len(中)}，抽沒觸發 {len(樣)}', flush=True)
            for 類, xs in (('觸發', 中), ('抽樣', 樣)):
                for 號, q, g, _子 in xs:
                    try:
                        r = 引擎.解(q)
                    except Exception as e:
                        r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': []}
                    j = 判(名, r['答'] if r['欄'] == '主' else None, g, r['步驟'])
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j, '補集代指': any(('補集代指：' in str(s) for s in r['步驟']))}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'{臂}臂 完成 {time.time() - t0:.0f} 秒 → {出}')

def 驗收總數():
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, '補集代指 隨機驗收 總數', mb=700, 分=3, 直跑MB=1300)
    import 英文讀解_代指段 as D
    import 引擎
    L = 引擎.題集('隨機驗收')
    中 = [x for x in L if _觸發(D, x[1])]
    計 = Counter()
    關 = {}
    os.environ['補集代指'] = '0'
    os.environ['補集代指_讀前'] = '0'
    for 號, q, g, _ in 中:
        r = 引擎.解(q)
        關[號] = 引擎.判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
    if 讀前:
        包讀前()
    else:
        os.environ['補集代指'] = '1'
    for 號, q, g, _ in 中:
        r = 引擎.解(q)
        開 = 引擎.判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
        計[f'{關[號]}→{開}'] += 1
    print(f'隨機驗收 400：改寫觸發 {len(中)}；轉移總數 {dict(計)}')

def 卡():
    from fractions import Fraction
    os.environ['補集代指'] = '1'
    import 英文讀解 as ER
    總 = 壞 = 自壞 = 0
    for p in sorted((HERE / '變形卡').glob('補集代指*_族.jsonl')):
        for l in open(p, encoding='utf-8'):
            if not l.strip():
                continue
            d = json.loads(l)
            os.environ['補集代指'] = '0'
            r0 = ER.解(d['題'])
            os.environ['補集代指'] = '1'
            r = ER.解(d['題'])
            得 = '拒' if r.get('status') != 'ok' or r.get('value') is None else r['value']
            if 讀前 or '期望改寫' in d:
                import 英文讀解_代指段 as D
                q2, _綁 = D.前處理(d['題'])
                r = ER.解(q2) if q2 != d['題'] else r0
                得 = '拒' if r.get('status') != 'ok' or r.get('value') is None else r['value']
            得0 = '拒' if r0.get('status') != 'ok' or r0.get('value') is None else r0['value']
            可 = [d['期望']] + list(d.get('可接受', []))
            ok = any((e == '拒' and 得 == '拒' or (e != '拒' and 得 != '拒' and (Fraction(str(e)) == Fraction(str(得)))) for e in 可))
            if '期望改寫' in d and (q2 != d['題']) != d['期望改寫']:
                ok = False
            我 = any(('補集代指：' in str(s) for s in r.get('過程', ()))) or ('期望改寫' in d and q2 != d['題'])
            總 += 1
            if not ok:
                壞 += 1
                自壞 += 我
            print(f"  {('✓' if ok else '✗')} {d['題號']} 期望 {d['期望']} 開 {得}（{('補集代指答' if 我 else '原讀法')}）關 {得0}")
    print(f'自己的族卡 {總 - 壞}/{總}；錯在補集代指答的 {自壞}（其餘是關臂原讀法本來就錯／拒）')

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
        else:
            c['觸發'] += 1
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
