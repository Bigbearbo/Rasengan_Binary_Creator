# -*- coding: utf-8 -*-
import json
import os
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
import A1八七_量 as 量87
保留 = 量87.保留
排除 = 量87.排除
_參, 題們 = (量87._參, 量87.題們)
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,驗收半,隨機驗收'
批8 = ['orca-126991', 'orca-127857', 'orca-192704', 'orca-176648', 'orca-176120', 'orca-158179', 'orca-030580', 'orca-153778', 'orca-150150', 'orca-015510', 'orca-026908', 'orca-042474']
批8外 = {'orca-035753': ('Ted needs to purchase 5 bananas and 10 oranges. If bananas cost $2 each and oranges cost $1.50 each, how much money does Ted need to purchase 5 bananas and 10 oranges?', '25')}

def _零件們():
    import 英文樣板_使用者規則一 as U1
    import 英文讀解_A1九四 as z94
    import 英文樣板_A1五十二 as a52
    import 英文樣板_A1五十三 as a53
    import 英文樣板_A1三十一 as a31
    import 英文讀解 as ER
    import 英文樣板_A1四十七 as a47
    import 英文讀解_比率表 as 比

    def _九四(q):
        try:
            return z94.算價(q)[0]
        except Exception:
            return None

    def _九四全(q):
        try:
            return z94.算(q)[0]
        except Exception:
            return None

    def _v(r):
        if r is None:
            return None
        if isinstance(r, dict):
            return r.get('value') if r.get('status') == 'ok' else None
        return r
    return {'公倍': lambda q: _v(U1.公倍公因(q)), '重述': _九四, '總分差': lambda q: _v(a52.總分差(q)), '乘除': lambda q: _v(a53.兩數乘除(q)), '關係量': lambda q: _v(a31.關係量(q)), '並列': lambda q: _v(ER._四十二數合計(q)), '打': lambda q: _v(a47.關係網通用(q)), '比率': lambda q: _v(比.試(q)), '九四': lambda q: _九四全(q)}

def _跑(f, q, on):
    os.environ['A1九六'] = '1' if on else '0'
    try:
        return f(q)
    except Exception:
        return None
    finally:
        os.environ.pop('A1九六', None)

def _判(v, g):
    if v is None:
        return '拒'
    return '對' if 量87._同(v, g) else '錯'

def 離線():
    零 = _零件們()
    尺們 = (_參('--尺') or 全尺).split(',')
    出 = _參('--出')
    計 = Counter()
    觸 = []
    for 名 in 尺們:
        for x in 題們(名):
            if (名, x[0]) in 排除:
                continue
            q, g = (x[1], x[2])
            for k, f in 零.items():
                a, b = (_跑(f, q, False), _跑(f, q, True))
                if a == b or (a is not None and b is not None and 量87._同(a, str(b))):
                    continue
                ja, jb = (_判(a, g), _判(b, g))
                計[名, k, ja + '→' + jb] += 1
                if 名 not in 保留:
                    觸.append({'尺': 名, '題號': x[0], '題': q, '零件': k})
                    print(f'  {名} {k} {x[0]} 關={a}({ja}) 開={b}({jb})｜{q[:160]}', flush=True)
    for k in sorted(計):
        print(k, 計[k])
    if 出:
        with open(出 + '_觸發.jsonl', 'w', encoding='utf-8') as f:
            for r in 觸:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')

def 批八():
    import orca池
    T = {x[0]: x for x in orca池.題集(8)}
    out = [(i, T[i][1], T[i][2]) for i in 批8]
    out += [(i, v[0], v[1]) for i, v in 批8外.items()]
    return out

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    題檔 = _參('--題檔')
    題組 = []
    if 題檔:
        看 = set()
        for line in open(題檔, encoding='utf-8'):
            r = json.loads(line)
            if (r['尺'], r['題號']) in 看:
                continue
            看.add((r['尺'], r['題號']))
            題組.append(r)
    抽 = int(_參('--抽', '0'))
    if 抽:
        import random
        rnd = random.Random(96)
        有 = {(r['尺'], r['題號']) for r in 題組}
        for 名 in ('隨機開發', '尺二', '開發', '外池', '變形卡', 'NIM'):
            L = [x for x in 題們(名) if (名, x[0]) not in 有 and (名, x[0]) not in 排除]
            for x in rnd.sample(L, min(抽, len(L))):
                題組.append({'尺': 名, '題號': x[0], '題': x[1]})
    if '--保留' in sys.argv:
        零 = _零件們()
        for 名 in 保留:
            for x in 題們(名):
                if any((_跑(f, x[1], False) != _跑(f, x[1], True) for f in 零.values())):
                    題組.append({'尺': 名, '題號': x[0], '題': x[1]})
    標 = {}
    for 名 in {r['尺'] for r in 題組}:
        for x in 題們(名):
            標[名, x[0]] = x[2]
    for i, q, g in 批八():
        題組.append({'尺': 'Orca批8', '題號': i, '題': q})
        標['Orca批8', i] = g
    檔 = 服.連線檔()
    加 = json.loads(_參('--加') or '{}')
    A = 服.遠端解(檔, None, {**加, 'A1九六': True})
    B = 服.遠端解(檔, A.規則版, {**加, 'A1九六': False})
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}；{len(題組)} 題', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    with open(出 + '_服務逐題.jsonl', 'w', encoding='utf-8') as f:
        for r in 題組:
            名, 號, q = (r['尺'], r['題號'], r['題'])
            g = 標[名, 號]
            try:
                ra = A(q)
                rb = B(q)
            except Exception as e:
                print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                return
            aa = ra['答'] if ra['欄'] == '主' else None
            ab = rb['答'] if rb['欄'] == '主' else None
            if 名 == 'Orca批8':
                ja, jb = (_判(aa, g), _判(ab, g))
            else:
                ja, jb = (簡(倍._判(名, aa, g, ra['步驟'])), 簡(倍._判(名, ab, g, rb['步驟'])))
            計[名, '開', ja] += 1
            計[名, '關', jb] += 1
            計[名, '關→開', jb + '→' + ja] += 1
            if 名 in 保留:
                continue
            if ja != jb:
                print(f'  {名} {號} 關={ab}({jb}) 開={aa}({ja})｜{q[:150]}', flush=True)
            f.write(json.dumps({'尺': 名, '題號': 號, '開': aa, '關': ab, 'j開': ja, 'j關': jb, '開過程': ra['步驟'][:6], '題': q}, ensure_ascii=False) + '\n')
            f.flush()
    print(f'== A1九六 兩臂（程式 {A.程式版[:12]}）==')
    for 名 in dict.fromkeys((r['尺'] for r in 題組)):
        c = {臂: [計[名, 臂, j] for j in ('對', '錯', '拒')] for 臂 in ('關', '開')}
        行 = f"{名}（對/錯/拒）：關 {c['關'][0]}/{c['關'][1]}/{c['關'][2]}｜開 {c['開'][0]}/{c['開'][1]}/{c['開'][2]}"
        if 名 not in 保留:
            轉 = {k[2]: v for k, v in 計.items() if k[0] == 名 and k[1] == '關→開' and (k[2][0] != k[2][-1])}
            if 轉:
                行 += '｜轉移 ' + '、'.join((f'{k} {v}' for k, v in sorted(轉.items())))
        print(行)
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--服務' in sys.argv:
        服務()
    else:
        離線()
