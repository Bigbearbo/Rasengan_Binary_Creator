# -*- coding: utf-8 -*-
import json
import os
import random
import sys
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
根 = HERE.parent
if str(根) not in sys.path:
    sys.path.insert(0, str(根))
種子 = 20261205
份數 = 5

def _參(名, 預=None):
    for i, a in enumerate(sys.argv):
        if a == 名 and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if a.startswith(名 + '='):
            return a.split('=', 1)[1]
    return 預

def 分份(號們, 種=種子, k=份數):
    號 = sorted(set(號們))
    random.Random(種).shuffle(號)
    return {x: i % k for i, x in enumerate(號)}

def 隨機尺二():
    import re
    號們 = json.load(open(根 / '英文階梯' / '隨機池二.json', encoding='utf-8'))['開發']
    要, 題, 標 = (set(號們), {}, {})
    for i, l in enumerate(open(根 / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        if l.strip():
            d = json.loads(l)
            k = d.get('id') or f'train-{i}'
            if k in 要:
                題[k] = d['question']
                m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
                標[k] = m.group(1).replace(',', '') if m else None
    return [(k, 題[k], 標[k], '隨機開發二') for k in 號們]

def _可序(r):
    if not isinstance(r, dict):
        return None
    v = r.get('value')
    return {'status': r.get('status'), 'value': None if v is None else str(v), '過程': [str(x) for x in r.get('過程') or []], '拒因': str(r.get('拒因') or ''), '推測': bool(r.get('推測'))}

def _結(e, g):
    import 引擎
    j = 引擎.判(e['答'], g, e['步驟']) if e['欄'] != '拒' else '拒'
    return {'欄': e['欄'], '答': None if e['答'] is None else str(e['答']), '判': j if e['欄'] == '主' else '拒', '路': e['路']}

def 快照():
    出 = _參('--出') or sys.exit('要給 --出 檔.jsonl')
    sys.path.insert(0, str(根.parent.parent / '團隊系統'))
    import 排程守門
    排程守門.守門('讀英文線', '交叉驗證 快照 隨機開發', mb=900, 分=15)
    import 引擎
    引擎._批次 = True
    import 英文讀解 as ER
    import 英文讀解_四八守 as 守
    import 英文讀解_數字出處 as 處
    原守, 原處門 = (守.守, 處.守門)
    狀 = {'r0': None, '處擋': False, '強拒': False}

    def 假守(q, r):
        狀['r0'] = r
        if 狀['強拒'] and isinstance(r, dict) and (r.get('status') == 'ok'):
            return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': '交叉驗證：守門擋（模擬）', '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], '沒答：交叉驗證模擬擋']}
        return r

    def 假處門(q, r, 開, 數字詞=None, 解=None):
        if 狀['強拒']:
            return r
        x = 原處門(q, r, True, 數字詞, 解)
        x = 守.出處放行(q, r, x) if hasattr(守, '出處放行') else x
        狀['處擋'] = isinstance(r, dict) and r.get('status') == 'ok' and (x.get('status') != 'ok')
        return 原處門(q, r, False, 數字詞, None)
    import 英文讀解_四九守 as 守九
    原九 = 守九.守
    守.守, 處.守門, 守九.守 = (假守, 假處門, lambda q, r: r)
    集 = _參('--題集', '隨機開發')
    if 集 in 引擎._只總數:
        sys.exit(f'{集}只准看總數，不做逐題快照')
    題們 = 隨機尺二() if 集 == '隨機開發二' else 引擎.題集(集)
    只 = _參('--只題')
    if 只:
        要 = set(只.split(','))
        題們 = [x for x in 題們 if x[0] in 要]
    開關 = [a for a in sys.argv[2:] if a.startswith('--不要') or a.startswith('--要') or ('=' in a and (not a.startswith('--')))]
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for i, (號, q, g, _子) in enumerate(題們):
            狀.update(r0=None, 處擋=False, 強拒=False)
            e = 引擎.解(q, 開關)
            r0, 處擋 = (狀['r0'], 狀['處擋'])
            列 = {'題號': 號, '題': q, '標': str(g), 'r0': _可序(r0), '處擋': 處擋, '基': _結(e, g)}
            if r0 and r0.get('status') == 'ok':
                狀['強拒'] = True
                列['拒後'] = _結(引擎.解(q, 開關), g)
                狀['強拒'] = False
            f.write(json.dumps(列, ensure_ascii=False) + '\n')
            if (i + 1) % 50 == 0:
                print(f'  …{i + 1}/{len(題們)}（{time.time() - t0:.0f} 秒）', file=sys.stderr, flush=True)
    守.守, 處.守門, 守九.守 = (原守, 原處門, 原九)
    print(f'快照 {len(題們)} 題 → {出}（{time.time() - t0:.0f} 秒）')

def 讀快照(p):
    return [json.loads(l) for l in open(p, encoding='utf-8-sig') if l.strip()]

def 守門們():
    import 英文讀解_四八守 as 四八
    來 = getattr(四八, '來源', {})
    out = [(f'四八{名}', f, 來.get(名)) for 名, f in 四八._守們]
    try:
        import 英文讀解_四九守 as 四九
        out += [(f'四九{名}', f, 四九.來源.get(名)) for 名, f in 四九._守們]
    except ImportError:
        pass
    out.append(('四八出處', None, 來.get('出處')))
    return out

def _r(列):
    r = 列.get('r0')
    if not r:
        return None
    r = dict(r)
    if r.get('value') is not None:
        r['value'] = Fraction(r['value'])
    return r

def 命中表(快, 們):
    表 = {名: set() for 名, _, _ in 們}
    for 列 in 快:
        r = _r(列)
        if not r or r.get('status') != 'ok':
            continue
        for 名, f, _ in 們:
            if f is None:
                if 列.get('處擋'):
                    表[名].add(列['題號'])
                continue
            try:
                因 = f(列['題'], r)
            except Exception:
                因 = None
            if 因:
                表[名].add(列['題號'])
    return 表

def _判(列, 擋):
    return (列.get('拒後') or 列['基'])['判'] if 擋 else 列['基']['判']

def _計(列們, 擋集):
    c = {'對': 0, '錯': 0, '其他': 0, '拒': 0}
    for 列 in 列們:
        j = _判(列, 列['題號'] in 擋集)
        c[j if j in ('對', '錯', '拒') else '其他'] += 1
    return c

def _精(c):
    n = c['對'] + c['錯']
    return f"{c['對'] / n * 100:.1f}%" if n else '—'

def _效(列們, 題們):
    錯減 = 對減 = 0
    for 列 in 列們:
        if 列['題號'] not in 題們:
            continue
        a, b = (列['基']['判'], _判(列, True))
        錯減 += (a == '錯') - (b == '錯')
        對減 += (a == '對') - (b == '對')
    return (錯減, 對減)

def 守門驗():
    快 = [x for p in (_參('--快照') or sys.exit('要給 --快照 檔[,檔2]')).split(',') for x in 讀快照(p)]
    們 = 守門們()
    外 = _參('--外')
    if 外:
        外快 = 讀快照(外)
        外表 = 命中表(外快, 們)
        外全 = set().union(*外表.values())
        a, b = (_計(外快, set()), _計(外快, 外全))
        print(f"外驗 {外}（{len(外快)} 題）：守門前 對 {a['對']}／錯 {a['錯']}（{_精(a)}）→ 全開 對 {b['對']}／錯 {b['錯']}（{_精(b)}）")
        for 名, _, _ in 們:
            e, o = _效(外快, 外表[名])
            if 外表[名]:
                print(f'    {名:<14} 命中 {len(外表[名]):>3}｜錯減 {e}／對減 {o}')
    只 = _參('--只')
    if 只:
        要 = set(只.split(','))
        們 = [x for x in 們 if x[0] in 要]
    表 = 命中表(快, 們)
    份 = 分份([x['題號'] for x in 快])
    依號 = {x['題號']: x for x in 快}
    來源 = {名: set(來) if 來 is not None else {h for h in 表[名] if 依號[h]['基']['判'] == '錯' and _判(依號[h], True) != '錯'} for 名, _, 來 in 們}
    全 = set().union(*表.values()) if 表 else set()
    基c, 全c = (_計(快, set()), _計(快, 全))
    print(f'開發 {len(快)} 題（種子 {種子} 切 {份數} 份）')
    print(f"  守門前（全看過）\u3000對 {基c['對']}／錯 {基c['錯']}／拒 {基c['拒']}\u3000精度 {_精(基c)}")
    print(f"  守門全開（全看過）對 {全c['對']}／錯 {全c['錯']}／拒 {全c['拒']}\u3000精度 {_精(全c)}")
    留 = {'對': 0, '錯': 0, '其他': 0, '拒': 0}
    逐 = {名: [0, 0, 0] for 名, _, _ in 們}
    細 = '--細' in sys.argv
    for k in range(份數):
        訓 = [x for x in 快 if 份[x['題號']] != k]
        驗 = [x for x in 快 if 份[x['題號']] == k]
        開集 = set()
        for 名, _, 來 in 們:
            有外 = 來 is not None and (not 來源[名]) or any((份[h] != k for h in 來源[名] if h in 份))
            錯減, 對減 = _效(訓, 表[名])
            if 有外 and 錯減 > 對減:
                開集.add(名)
        擋 = set().union(*(表[n] for n in 開集)) if 開集 else set()
        c = _計(驗, 擋)
        for kk in 留:
            留[kk] += c[kk]
        for 名 in 開集:
            e, o = _效(驗, 表[名])
            逐[名][0] += e
            逐[名][1] += o
            逐[名][2] += 1
        if 細:
            print(f"  第 {k} 份（{len(驗)} 題）開 {len(開集)} 條：對 {c['對']}／錯 {c['錯']}；" + '；'.join((f'{n}:{sorted((h for h in 表[n] if 份[h] == k))}' for n in sorted(開集) if any((份[h] == k for h in 表[n])))))
    print(f"  留出（5 份合計） 對 {留['對']}／錯 {留['錯']}／拒 {留['拒']}\u3000精度 {_精(留)}")
    print('  逐條（全看過 錯減／對減｜留出 錯減／對減／開幾份）：')
    for 名, _, _ in 們:
        e, o = _效(快, 表[名])
        le, lo, n = 逐[名]
        判語 = '沒泛化' if le <= 0 else '誤擋多' if lo >= le else ''
        print(f'    {名:<14} 命中 {len(表[名]):>3}｜全 {e:>2}／{o:<2}｜留出 {le:>2}／{lo:<2}／{n} 份 {判語}')
    print('交叉驗證結果 ' + json.dumps({'守門前': 基c, '全開': 全c, '留出': 留, '逐條': {n: {'全': list(_效(快, 表[n])), '留出': 逐[n]} for n, _, _ in 們}}, ensure_ascii=False))

def _讀逐(p):
    列們 = [json.loads(l) for l in open(p, encoding='utf-8-sig') if l.strip()]
    快 = [x for x in 列們 if 'r0' in x]
    擋 = set()
    if 快 and '--守門前' not in sys.argv:
        擋 = set().union(*命中表(快, 守門們()).values())
    d = {}
    for x in 列們:
        if 'r0' in x:
            j = _判(x, x['題號'] in 擋)
        else:
            j = x.get('判')
            if x.get('欄', '主') != '主':
                j = '拒'
        d[x['題號']] = j
    return d

def 比():
    A, B = (_讀逐(_參('--基') or sys.exit('要給 --基')), _讀逐(_參('--新') or sys.exit('要給 --新')))
    號們 = sorted(set(A) & set(B))
    份 = 分份(號們)
    變 = [h for h in 號們 if A[h] != B[h]]

    def 分(h):
        return ((A[h] == '錯') - (B[h] == '錯'), (A[h] == '對') - (B[h] == '對'), (B[h] == '對') - (A[h] == '對'))
    來 = _參('--來源')
    來源 = set(來.split(',')) if 來 else {h for h in 變 if B[h] == '對' or (A[h] == '錯' and B[h] != '錯')}

    def 計(集, 用新):
        c = {'對': 0, '錯': 0, '拒': 0, '其他': 0}
        for h in 集:
            j = B[h] if 用新 else A[h]
            c[j if j in c else '其他'] += 1
        return c
    a, b = (計(號們, False), 計(號們, True))
    print(f"共同 {len(號們)} 題，變 {len(變)} 題：基 對 {a['對']}／錯 {a['錯']}（{_精(a)}）→ 新 對 {b['對']}／錯 {b['錯']}（{_精(b)}）")
    留 = {'對': 0, '錯': 0, '拒': 0, '其他': 0}
    開份 = 0
    for k in range(份數):
        訓 = [h for h in 變 if 份[h] != k]
        淨 = sum(((B[h] == '對') - (A[h] == '對') - 2 * ((B[h] == '錯') - (A[h] == '錯')) for h in 訓))
        有外 = any((份[h] != k for h in 來源))
        用 = 有外 and 淨 > 0
        開份 += 用
        c = 計([h for h in 號們 if 份[h] == k], 用)
        for kk in 留:
            留[kk] += c[kk]
        print(f"  第 {k} 份：{('開' if 用 else '關')}（其他 4 份淨 {淨:+d}）留出 對 {c['對']}／錯 {c['錯']}；本份變動 {[(h, A[h], B[h]) for h in 變 if 份[h] == k]}")
    print(f"  留出 對 {留['對']}／錯 {留['錯']}（{_精(留)}），開 {開份}/{份數} 份")
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == '快照':
        快照()
    elif cmd == '守門':
        守門驗()
    elif cmd == '比':
        比()
    else:
        print(__doc__)
