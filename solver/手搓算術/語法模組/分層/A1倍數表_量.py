# -*- coding: utf-8 -*-
import json
import os
import random
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
團隊 = Path('__internal__/團隊系統')
身分 = 'A1線第七十一任'

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 題們(名):
    if 名 in ('尺二', 'NIM', '變形卡'):
        import 比率骨架_量 as 比
        return 比.題們(名)
    import 引擎
    見 = set()
    return [x for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def _觸發(q):
    import 英文樣板_A1倍數表 as M
    if '--七十' in sys.argv or '--七十一' in sys.argv:
        return _七十差(q)
    try:
        return M.倍數表(q) is not None
    except Exception:
        return False
_七十旗 = '--不要A1倍數表七十一' if '--七十一' in sys.argv else '--不要A1倍數表七十'

def _七十設(關):
    sys.argv[:] = [a for a in sys.argv if a != _七十旗] + ([_七十旗] if 關 else [])

def _七十試(q, 關):
    import 英文樣板_A1倍數表 as M
    原 = list(sys.argv)
    _七十設(關)
    try:
        r = M.試(q)
    except Exception:
        r = None
    finally:
        sys.argv[:] = 原
    return None if r is None else (r[0], str(r[1].get('value')))

def _七十差(q):
    os.environ['A1倍數表'] = '1'
    return _七十試(q, True) != _七十試(q, False)

def _判(名, 答, g, 步驟):
    if 名 == '變形卡':
        import 比率骨架_量 as 比
        return 比.判(名, 答, g, 步驟)
    import 引擎
    return 引擎.判(答, g, 步驟) if 答 is not None else '拒'

def 跑臂():
    臂 = _參('--臂')
    assert 臂 in ('關', '開'), '--臂 關／開'
    出 = _參('--出') or sys.exit('要 --出')
    七十 = '--七十' in sys.argv or '--七十一' in sys.argv
    尺們 = (_參('--尺') or ('隨機開發,尺二,開發,外池,NIM,變形卡' if 七十 else '隨機開發,尺二,開發,外池')).split(',')
    抽 = int(_參('--抽', '20'))
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f'A1倍數表 兩臂 {臂}臂', mb=700, 分=20, 直跑MB=1300)
    os.environ['A1倍數表'] = '1' if 臂 == '開' or 七十 else '0'
    import 引擎
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(x[1])]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261205).sample(沒, min(抽, len(沒)))
            print(f'{名}：{len(L)} 題，倍數表觸發 {len(中)}，抽沒觸發 {len(樣)}', flush=True)
            for 類, xs in (('觸發', 中), ('抽樣', 樣)):
                for 號, q, g, _子 in xs:
                    if 七十:
                        _七十設(臂 == '關')
                    try:
                        r = 引擎.解(q)
                    except Exception as e:
                        r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': []}
                    j = _判(名, r['答'] if r['欄'] == '主' else None, g, r['步驟'])
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j, '倍數表': any(('A1倍數表' in str(s) for s in r['步驟']))}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'{臂}臂 完成 {time.time() - t0:.0f} 秒 → {出}')

def 比():
    i = sys.argv.index('--比')
    關 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 1], encoding='utf-8')) if d}
    開 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 2], encoding='utf-8')) if d}
    計 = Counter()
    for k in sorted(關):
        a, b = (關[k], 開.get(k))
        if b is None:
            continue
        簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
        t = f"{簡(a['判'])}→{簡(b['判'])}"
        計[k[0], a['類'], t] += 1
        if t != '對→對' and t != '拒→拒' or a['答'] != b['答']:
            print(k[0], a['類'], k[1], t, a['答'], '→', b['答'], '倍數表' if b['倍數表'] else '')
    for k in sorted(計):
        print(k, 計[k])

def 驗收總數():
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, 'A1倍數表 隨機驗收 總數', mb=700, 分=10, 直跑MB=1300)
    import 英文樣板_A1倍數表 as M
    import 引擎
    七十 = '--七十' in sys.argv or '--七十一' in sys.argv
    L = 引擎.題集('隨機驗收')
    os.environ['A1倍數表'] = '1'
    中 = [x for x in L if _觸發(x[1])]
    計 = Counter()
    if 七十:
        _七十設(True)
    else:
        os.environ['A1倍數表'] = '0'
    關 = {}
    for 號, q, g, _ in 中:
        r = 引擎.解(q)
        關[號] = 引擎.判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
    os.environ['A1倍數表'] = '1'
    if 七十:
        _七十設(False)
    for 號, q, g, _ in 中:
        r = 引擎.解(q)
        開 = 引擎.判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
        計[f'{關[號]}→{開}'] += 1
    print(f'隨機驗收 400：倍數表觸發 {len(中)}；轉移總數 {dict(計)}')

def 卡():
    os.environ['A1倍數表'] = '1'
    import 英文樣板_A1倍數表 as M
    總 = 壞 = 0
    for l in open(HERE / '變形卡' / 'A1倍數表_族.jsonl', encoding='utf-8'):
        if not l.strip():
            continue
        d = json.loads(l)
        總 += 1
        r = getattr(M, d.get('族') or '倍數表')(d['題'])
        得 = '拒' if r is None else r['value']
        可 = [d['期望']] + list(d.get('可接受', []))
        ok = any((e == '拒' and 得 == '拒' or (e != '拒' and 得 != '拒' and (Fraction(str(e)) == Fraction(得))) for e in 可))
        if not ok:
            壞 += 1
            print('壞', d.get('類'), d['題'][:120], '期望', d['期望'], '得', 得)
    print(f'A1倍數表 卡 {總 - 壞}/{總}')
    return 壞
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    elif '--驗收總數' in sys.argv:
        驗收總數()
    elif '--卡' in sys.argv:
        sys.exit(1 if 卡() else 0)
    else:
        跑臂()
