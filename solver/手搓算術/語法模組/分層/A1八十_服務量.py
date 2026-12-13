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
保留 = ('驗收半', '隨機驗收')
_他方 = re.compile('(?i)\\bthan (?:the other|another)\\b')
_移動 = re.compile('(?i)\\b(?:ran|run|runs|swam|swim|swims|walked|walks|biked|bikes|jogged|hiked|skated|rode|drove|rowed)\\b.*\\b(?:miles?|kilometers?|km|meters?|blocks|laps|yards|feet)\\b')
_每人 = re.compile('(?i)\\b(?:each|apiece|of them)\\b')
_率句 = re.compile('(?i)\\b(?:each|every|a|an|one) [a-z]+(?: [a-z]+)? (?:has|have|had|contains?|contained|holds?|held|takes?|took|costs?|weighs?|uses?|needs?|requires?|is worth) \\$?\\d')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _率句講U(q):
    if not _率句.search(q):
        return False
    import 英文讀解_A1八十 as A
    try:
        句們 = A._句(A._正規(q))
        候 = [(i, A._率(t)) for i, t in enumerate(句們[:-1])]
        候 = [(i, r) for i, r in 候 if r]
        if len(候) != 1 or 候[0][1][2] == '$':
            return False
        i, (X, _, U, _) = 候[0]
        return any((re.search('(?i)\\b(?:' + re.escape(U) + '|' + re.escape(A._複(U)) + ')\\b', t) for j, t in enumerate(句們[:-1]) if j != i))
    except Exception:
        return True

def _觸發(q):
    import 英文讀解_六三 as X
    if _他方.search(q) or _率句講U(q) or (_移動.search(q) and _每人.search(q)):
        return True
    舊 = os.environ.get('A1八十')
    try:
        os.environ['A1八十'] = '1'
        a = X.觸發(q)
        os.environ['A1八十'] = '0'
        b = X.觸發(q)
    finally:
        if 舊 is None:
            os.environ.pop('A1八十', None)
        else:
            os.environ['A1八十'] = 舊
    return a != b or (a and bool(re.search('(?i)\\b(?:sold|found|broke|broken|cracked|spoiled|threw|thrown|discarded|picked up)\\b', q)))

def _觸發(q):
    import 英文讀解_A1八十 as X
    try:
        if X._補述式.search(X._正規(q)):
            return True
        return X.算(q, lambda _: {'status': 'ok', 'value': 1}) is not None
    except Exception:
        return False

def 題們(名):
    import A1倍數表_量 as 倍
    if 名 in 保留:
        import 引擎
        return [(x[0], x[1], x[2], x[3]) for x in 引擎.題集(名)]
    return 倍.題們(名)

def 跑兩臂():
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,NIM,變形卡,驗收半,隨機驗收').split(',')
    抽 = int(_參('--抽', '20'))
    限 = int(_參('--限', '0'))
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    檔 = 服.連線檔()
    assert 檔, '要設 引擎服務連線檔（自己的工作者）'
    臂解 = {k: 服.遠端解(檔, None, {'A1八十': v, 'A1八十分數補述': v}) for k, v in (('關', False), ('開', True))}
    print(f"走服務：程式 {臂解['開'].程式版[:12]}／規則 {臂解['開'].規則版[:12]}", flush=True)
    t0 = time.time()
    fs = {k: open(f'{出}_{k}.jsonl', 'w', encoding='utf-8') for k in ('關', '開')}
    try:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(x[1]) or str(x[0]).startswith('變形-A1八十')]
            沒 = [x for x in L if x not in 中]
            樣 = random.Random(20261280).sample(沒, min(抽, len(沒)))
            if 限:
                中, 樣 = (中[:限], 樣[:限])
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，抽沒觸發 {len(樣)}（{time.time() - t0:.0f} 秒）', flush=True)
            for 類, xs in (('觸發', 中), ('抽樣', 樣)):
                for x in xs:
                    號, q, g = (x[0], x[1], x[2])
                    階 = x[3] if 名 in 保留 and len(x) > 3 else ''
                    for k in ('關', '開'):
                        try:
                            r = 臂解[k](q)
                        except Exception as e:
                            r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': []}
                        答 = r['答'] if r['欄'] == '主' else None
                        j = 倍._判(名, 答, g, r['步驟'])
                        fs[k].write(json.dumps({'尺': 名, '類': 類, '題號': 號, '階': str(階), '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j}, ensure_ascii=False) + '\n')
                        fs[k].flush()
    finally:
        for f in fs.values():
            f.close()
    print(f'兩臂 完成 {time.time() - t0:.0f} 秒 → {出}_關／開.jsonl')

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
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    else:
        跑兩臂()
