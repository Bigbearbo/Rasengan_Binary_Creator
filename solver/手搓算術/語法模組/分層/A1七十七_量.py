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
身分 = 'A1線第七十七任'
保留 = ('驗收半', '隨機驗收')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預
_餘 = re.compile('(?i)\\b(?:the rest|the remainder|the remaining|the others)\\b')
_分 = re.compile('(?i)\\d+/\\d+|%|\\bpercent\\b|\\bhalf\\b|\\b(?:a|one) (?:third|quarter|fourth|fifth|sixth|tenth)\\b|\\b(?:two|three)[- ](?:thirds|quarters|fourths|fifths)\\b')
_二 = False
_七觸 = re.compile('(?i)\\b(?:all the way back|the way back|back home|returned home|round trip)\\b|\\benough\\b[^.]*?\\bto [a-z]+|\\broom (?:left )?for\\b|\\bspace (?:left )?for\\b|\\bcan still (?:hold|fit|take)\\b|\\binto (?:\\d+|two|three|four|five|six|seven|eight|nine|ten) [a-z]+s\\b|\\b(?:half|third|quarter|fourth|fifth|\\d+/\\d+) of (?:his|her|their) |\\bthan\\b[^?]*\\b(?:total|together|combined|sum|in all|altogether|both)\\b|\\b(?:total|together|combined|sum|in all|altogether|both)\\b[^?]*\\bthan\\b|\\b(?:the same|an equal|equal) (?:amount|number)\\b')
_二_舊 = '--二' in sys.argv
_二觸 = re.compile('(?i)\\baway\\b|\\benough\\b[^.]*?\\bto [a-z]+|\\bleft to [a-z]+|\\broom (?:for|to)\\b|\\bspace for\\b|\\bcan (?:still )?(?:hold|fit|take)\\b|\\b(?:back home|all the way back|way back|round trip|return(?:ed|s)? home)\\b')
_移 = re.compile('(?i)\\b(walk|ran|run|jog|bik|cycl|driv|drove|swam|swim|skat|rode|ride|hik)\\w*')

def _觸發(q):
    return bool(_七觸.search(q) or len({m.group(1).lower() for m in _移.finditer(q)}) >= 2)

def 題們(名):
    import A1倍數表_量 as 倍
    if 名 in 保留:
        import 引擎
        return [(x[0], x[1], x[2], x[3]) for x in 引擎.題集(名)]
    return 倍.題們(名)

def 跑臂():
    臂 = _參('--臂')
    assert 臂 in ('關', '開'), '--臂 關／開'
    for 變 in ('A1七七', 'A1七七回程'):
        assert os.environ.get(變, '1') == ('0' if 臂 == '關' else '1'), f'環境變數 {變} 要在啟動前設好'
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,NIM,變形卡,驗收半,隨機驗收').split(',')
    抽 = int(_參('--抽', '20'))
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f'A1七十七 兩臂 {臂}臂', mb=700, 分=20, 直跑MB=1300)
    import A1倍數表_量 as 倍
    import 引擎
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(x[1])]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261277).sample(沒, min(抽, len(沒)))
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
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, '階': str(階), '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'{臂}臂 完成 {time.time() - t0:.0f} 秒 → {出}')

def 比():
    i = sys.argv.index('--比')
    關 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 1], encoding='utf-8')) if d}
    開 = {(d['尺'], d['題號']): d for d in map(json.loads, open(sys.argv[i + 2], encoding='utf-8')) if d}
    計, 階計 = (Counter(), Counter())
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
    print('== 引擎 ==')
    for k in sorted(計):
        print(k, 計[k])
    print('== 保留尺 分階（觸發＋抽樣，只總數）==')
    for k in sorted(階計, key=str):
        print(k, 階計[k])

def 各路():
    尺 = _參('--尺') or 'NIM'
    assert 尺 not in 保留, '保留尺不跑逐題各路'
    出 = _參('--出') or sys.exit('要 --出')
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門(身分, f'A1七十七 各路 {尺}', mb=900, 分=15, 直跑MB=1300)
    import A1倍數表_量 as 倍
    import 引擎
    L = 題們(尺)
    只拒 = '--只拒' in sys.argv
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for 號, q, g, *子 in L:
            行 = {'題號': 號, '子': 子[0] if 子 else '', '標': str(g) if not isinstance(g, dict) else str(g.get('期望'))}
            for p in ('英文讀解', '程式讀題', '混合入口'):
                if 只拒 and p != '英文讀解' and (行['英文讀解']['判'] == '答'):
                    continue
                try:
                    x = 引擎._跑路(p, q)
                    答 = x['答'] if x['判'] == '答' else None
                    行[p] = {'判': x['判'], '答': None if 答 is None else str(答), '判分': 倍._判(尺, 答, g, x['步驟']) if 答 is not None else '拒'}
                except Exception as e:
                    行[p] = {'判': '拒', '答': None, '判分': '拒', '例外': str(e)[:80]}
            f.write(json.dumps(行, ensure_ascii=False) + '\n')
            f.flush()
    print(f'各路 {尺} {len(L)} 題 完成 {time.time() - t0:.0f} 秒 → {出}')

def 獨家():
    p = _參('--獨家')
    計 = Counter()
    for l in open(p, encoding='utf-8'):
        d = json.loads(l)
        英 = d.get('英文讀解', {})
        英判 = 英.get('判分')
        後 = [k for k in ('程式讀題', '混合入口') if (d.get(k) or {}).get('判分') == '對']
        後錯 = [k for k in ('程式讀題', '混合入口') if (d.get(k) or {}).get('判分') not in (None, '對', '拒')]
        計['英', 英判] += 1
        if 英判 == '拒':
            if 後:
                計['獨家對'] += 1
                print('獨家對', d['題號'], d.get('子', ''), '／'.join(後), [(d.get(k) or {}).get('答') for k in ('程式讀題', '混合入口')], '標', d.get('標'))
            elif 後錯:
                計['獨家錯'] += 1
                print('獨家錯', d['題號'], d.get('子', ''), '／'.join(後錯), [(d.get(k) or {}).get('答') for k in ('程式讀題', '混合入口')], '標', d.get('標'))
    print(dict(計))
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    elif '--各路' in sys.argv:
        各路()
    elif '--獨家' in sys.argv:
        獨家()
    else:
        跑臂()
