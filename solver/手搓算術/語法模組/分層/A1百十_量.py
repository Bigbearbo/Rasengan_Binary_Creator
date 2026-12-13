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
import A1八七_量 as 量87
保留 = 量87.保留
排除 = 量87.排除
_參 = 量87._參
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'

def 題們(名):
    if 名 == 'Orca批8':
        import A1九六_量 as 量96
        return 量96.批八()
    return [x for x in 量87.題們(名) if (名, x[0]) not in 排除]

def _觸發(q):
    import 英文讀解 as ER
    import 英文讀解_A1百十 as z
    句們 = [x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x]
    if len(句們) < 2:
        return False
    問 = 句們[-1].strip()
    if z._範圍(問) or any((rx.match(問) for _, rx in z._屬問們)) or z._換問.match(問):
        return True
    rx = z._合帳式(ER)
    for t in 句們[:-1]:
        m = rx.fullmatch(t.strip().rstrip('.'))
        if m and (m.group('a') or m.group('a2')):
            return True
    return False

def _本機(q, 值):
    import 英文讀解 as ER
    舊 = os.environ.get('A1百十')
    os.environ['A1百十'] = 值
    try:
        r = ER.解(q)
        v = r.get('value') if r.get('status') == 'ok' else None
        return (v, [x for x in r.get('過程') or [] if '【丟失】' in x])
    except Exception:
        return (None, [])
    finally:
        if 舊 is None:
            os.environ.pop('A1百十', None)
        else:
            os.environ['A1百十'] = 舊

def _判(v, g):
    if v is None:
        return '拒'
    if isinstance(g, dict) and g.get('期望') == '拒':
        return '錯'
    return '對' if 量87._同(v, g) else '錯'

def 離線():
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8').split(',')
    計 = Counter()
    for 名 in 尺們:
        if 名 in 保留:
            continue
        L = [x for x in 題們(名) if _觸發(x[1])]
        print(f'{名}：觸發 {len(L)}', flush=True)
        for x in L:
            a, 丟a = _本機(x[1], '0')
            b, 丟b = _本機(x[1], '1')
            ja, jb = (_判(a, x[2]), _判(b, x[2]))
            計[名, 'A', ja] += 1
            計[名, 'B', jb] += 1
            計[名, '丟A'] += len(丟a)
            計[名, '丟B'] += len(丟b)
            if (a, ja) != (b, jb) or 名 == '變形卡':
                g = x[2].get('期望') if isinstance(x[2], dict) else x[2]
                print(f'  {名} {x[0]} A={a}({ja}) B={b}({jb}) 標={g} 丟 {len(丟a)}→{len(丟b)}｜{x[1][:150]}', flush=True)
    for 名 in 尺們:
        if 名 in 保留:
            continue
        c = lambda 臂: '/'.join((str(計[名, 臂, j]) for j in ('對', '錯', '拒')))
        print(f"{名}（對/錯/拒）A {c('A')}｜B {c('B')}｜丟失句 {計[名, '丟A']}→{計[名, '丟B']}")

def er():
    from fractions import Fraction
    L = [json.loads(l) for l in open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    E = [json.loads(l) for l in open(_參('--er檔') or '__internal__/讀英文七八_er.jsonl', encoding='utf-8')]
    計 = Counter()
    for d in E:
        i = int(d['題號'].split('-')[1])
        q, g = (L[i]['question'], L[i]['answer'].split('####')[-1].strip())
        a, 丟a = _本機(q, '0')
        b, 丟b = _本機(q, '1')
        for 臂, v, 丟 in (('A', a, 丟a), ('B', b, 丟b)):
            計[臂, '丟句'] += len(丟)
            計[臂, '有丟題'] += bool(丟)
            計[臂, _判(v, g)] += 1
        if len(丟a) != len(丟b) or a != b:
            print(f"  {d['題號']} 標={g} A={a} B={b} 丟 {len(丟a)}→{len(丟b)}｜B首丟 {(丟b or [''])[0][:140]}", flush=True)
    for 臂 in ('A', 'B'):
        print(f"{臂}：丟失句 {計[臂, '丟句']}、有丟題 {計[臂, '有丟題']}、對/錯/拒 {計[臂, '對']}/{計[臂, '錯']}/{計[臂, '拒']}")

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    抽 = int(_參('--抽', '5'))
    尺們 = (_參('--尺') or 全尺).split(',')
    檔 = 服.連線檔()
    A = 服.遠端解(檔, None, {'A1百十': False})
    B = 服.遠端解(檔, A.規則版, {'A1百十': True})
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    rnd = random.Random(110)
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(x[1])]
            非 = [x for x in L if x not in 中]
            對照 = rnd.sample(非, min(抽, len(非))) if 名 not in 保留 else []
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，對照 {len(對照)}（{time.time() - t0:.0f} 秒）', flush=True)
            for 類, 群 in (('觸發', 中), ('對照', 對照)):
                for x in 群:
                    號, q, g = (x[0], x[1], x[2])
                    try:
                        ra = A(q)
                        rb = B(q)
                    except Exception as e:
                        print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                        return
                    aa = ra['答'] if ra['欄'] == '主' else None
                    ab = rb['答'] if rb['欄'] == '主' else None
                    if 名 == 'Orca批8':
                        ja, jb = ['拒' if v is None else '對' if 量87._同(v, g) else '錯' for v in (aa, ab)]
                    else:
                        ja, jb = (簡(倍._判(名, aa, g, ra['步驟'])), 簡(倍._判(名, ab, g, rb['步驟'])))
                    計[名, 類, 'A', ja] += 1
                    計[名, 類, 'B', jb] += 1
                    if 名 in 保留:
                        continue
                    if ja != jb:
                        print(f'  {名} {類} {號} A={aa}({ja}) B={ab}({jb}) ｜{q[:150]}', flush=True)
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, 'A': None if aa is None else str(aa), 'B': None if ab is None else str(ab), 'jA': ja, 'jB': jb, 'B過程': rb['步驟'][:6], '題': q}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'== A1百十（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        for 類 in ('觸發', '對照'):
            列 = []
            for 臂 in ('A', 'B'):
                c = [計[名, 類, 臂, j] for j in ('對', '錯', '拒')]
                if sum(c):
                    列.append(f'{臂} {c[0]}/{c[1]}/{c[2]}')
            if 列:
                print(f'{名} {類}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--服務' in sys.argv:
        服務()
    elif '--er' in sys.argv:
        er()
    else:
        離線()
