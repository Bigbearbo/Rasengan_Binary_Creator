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
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
保留 = ('驗收半', '隨機驗收')
關開關 = {'英文讀解_六九': False, '--不要引擎移轉缺證': True}
排除 = {'train-373'}

def _參(名, 預設=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預設

def _切(f, q, 開):
    舊 = os.environ.get('英文讀解_六九')
    os.environ['英文讀解_六九'] = '1' if 開 else '0'
    try:
        x = f(q)
    except Exception:
        x = None
    finally:
        if 舊 is None:
            os.environ.pop('英文讀解_六九', None)
        else:
            os.environ['英文讀解_六九'] = 舊
    if isinstance(x, dict):
        return str(x.get('value') if 'value' in x else x.get('答'))
    return x and str(x)

def _觸發(q):
    import 英文讀解_比率表 as B
    if _切(B.試, q, True) != _切(B.試, q, False):
        return True
    try:
        import 英文樣板_使用者規則一 as U
        if _切(U.清單計價, q, True) != _切(U.清單計價, q, False):
            return True
    except Exception:
        pass
    import 引擎
    try:
        return bool(引擎._移轉缺證(q, 1, ['ask(have(x, y, ?, now))']))
    except Exception:
        return False

def 跑兩臂():
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '變形卡,開發,隨機開發,尺二,外池,NIM').split(',')
    if set(尺們) & set(保留):
        sys.exit('驗收半／隨機驗收 請用 服務量測.py 兩臂只看總數')
    抽 = int(_參('--抽', '20'))
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    檔 = 服.連線檔()
    臂們 = [_參('--只')] if _參('--只') else ['關', '開']
    臂解 = {k: 服.遠端解(檔, None, ({} if '--舊版關' in sys.argv else 關開關) if k == '關' else {}) for k in 臂們}
    x0 = next(iter(臂解.values()))
    print(f'走服務：程式 {x0.程式版[:12]}／規則 {x0.規則版[:12]}（臂 {臂們}）', flush=True)
    t0 = time.time()
    fs = {k: open(f'{出}_{k}.jsonl', 'w', encoding='utf-8') for k in 臂們}
    try:
        for 名 in 尺們:
            L = [x for x in 倍.題們(名) if str(x[0]) not in 排除]
            中 = [x for x in L if str(x[0]).startswith(('變形-讀英文六九', '變形-讀英文六八-收窄', '變形-讀英文六八-倍差-反代')) or _觸發(x[1])]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261269).sample(沒, min(抽, len(沒)))
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，抽沒觸發 {len(樣)}（{time.time() - t0:.0f} 秒）', flush=True)
            for 類, xs in (('觸發', 中), ('抽樣', 樣)):
                for x in xs:
                    號, q, g = (x[0], x[1], x[2])
                    for k in 臂們:
                        try:
                            r = 臂解[k](q)
                        except (ConnectionError, OSError) as e:
                            raise SystemExit(f'連線錯誤，停手：{e}')
                        答 = r['答'] if r['欄'] == '主' else None
                        j = 倍._判(名, 答, g, r['步驟'])
                        fs[k].write(json.dumps({'尺': 名, '類': 類, '題號': 號, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j}, ensure_ascii=False) + '\n')
                        fs[k].flush()
    finally:
        for f in fs.values():
            f.close()
    for k in 臂們:
        print(f'{k}臂 請求來回 {臂解[k].秒:.0f} 秒／{臂解[k].題數} 題（含排隊）', flush=True)
    print(f'兩臂 完成 {time.time() - t0:.0f} 秒 → {出}_關／開.jsonl')

def 比():
    i = sys.argv.index('--比')
    關 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 1], encoding='utf-8')) if d}
    開 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 2], encoding='utf-8')) if d}
    計 = Counter()
    簡 = lambda j: None if j is None else '對' if j == '對' else '拒' if j == '拒' else '錯'
    for k in sorted(關):
        a, b = (關[k], 開.get(k))
        if b is None:
            continue
        t = f"{簡(a['判'])}→{簡(b['判'])}"
        計[k[0], a['類'], t] += 1
        if t not in ('對→對', '拒→拒') or a['答'] != b['答']:
            print('引擎', k[0], a['類'], k[1], t, a['答'], '→', b['答'])
    print('== 引擎 ==')
    for k in sorted(計):
        print(k, 計[k])
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    else:
        跑兩臂()
