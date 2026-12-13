# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.chdir(MOD)
開關們 = ('事件框架', '事件框架_改答', '時序剝除')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _同(a, g):
    try:
        return abs(float(F(str(a))) - float(F(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        return False

def 裝hook():
    import 英文讀解 as ER
    import 事件框架
    import 時序剝除
    原 = ER.解
    深 = [0]

    def 解(q):
        if 深[0]:
            return 原(q)
        深[0] += 1
        try:
            if '--前剝' in sys.argv:
                x = 時序剝除.剝(q)
                r = 原(x[0] if x else q)
            else:
                r = 時序剝除.掛(q, 原(q), 原)
            return 事件框架.掛(q, r)
        finally:
            深[0] -= 1
    ER.解 = 解

def _train():
    尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
    封 = set(尺['驗收'])
    out = []
    for i, l in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        h = f'train-{i}'
        if h in 封 or not l.strip():
            continue
        d = json.loads(l)
        out.append((h, d['question'], d['answer'].split('####')[-1].strip().replace(',', '')))
    return out

def 題們(名):
    if 名 == 'train觸發':
        return _train()
    if 名 == 'GPT':
        return [(d['題號'], d['題目'], d['標答']) for d in map(json.loads, open(HERE / 'GPT新題_1207.jsonl', encoding='utf-8')) if d]
    if 名 == '外部':
        return [(d['題號'], d['題目'], d['標答']) for d in map(json.loads, open(HERE / 'GPT外部回歸_1208.jsonl', encoding='utf-8')) if d]
    if 名 == '事件題':
        return [(d['id'], d['question'], str(d['answer'])) for d in map(json.loads, open(HERE / 'GPT事件題_1208b.jsonl', encoding='utf-8')) if d]
    if 名 == '題檔':
        out = []
        for k, l in enumerate(open(_參('--檔'), encoding='utf-8')):
            l = l.rstrip('\n')
            if l.strip() and (not l.startswith('#')):
                q, g = (l.split('\t') + ['?'])[:2]
                out.append((f'例-{k}', q, g))
        return out
    import 引擎
    見 = set()
    return [(x[0], x[1], x[2]) for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def _答(r):
    return r.get('答') if r.get('欄') == '主' else None

def main():
    import 事件框架
    import 時序剝除
    名 = _參('--尺', '外池')
    出 = _參('--出')
    題 = 題們(名)
    if _參('--前'):
        題 = 題[:int(_參('--前'))]
    全 = '--全跑' in sys.argv or 名 in ('事件題', 'GPT', '外部')
    中 = []
    for h, q, g in 題:
        t1 = 時序剝除.剝(q) is not None
        d = 事件框架.讀(q)
        t2 = d.get('答') is not None
        if 全 or t1 or t2:
            中.append((h, q, g, t1, t2, d))
    print(f'{名}：{len(題)} 題；篩中 {len(中)}（時序 {sum((x[3] for x in 中))}、事件框架讀得出 {sum((x[4] for x in 中))}）', flush=True)
    if '--模擬' in sys.argv:
        裝hook()
    import 引擎

    def 判(a, g):
        if 名 == '外部':
            sys.path.insert(0, str(MOD.parent.parent / '團隊系統'))
            import 外部回歸
            if a is not None:
                try:
                    v = F(str(a))
                    a = str(v.numerator) if v.denominator == 1 else str(float(v))
                except Exception:
                    a = str(a)
            return 外部回歸.判(a, g)
        if g == '拒':
            return '對' if a is None else '錯'
        return '拒' if a is None else '對' if _同(a, g) else '錯'
    計 = {'開對': 0, '開錯': 0, '開拒': 0, '關對': 0, '關錯': 0, '關拒': 0, '不同': 0}
    變 = {}
    fo = open(出, 'w', encoding='utf-8') if 出 else None
    for k, (h, q, g, t1, t2, d) in enumerate(中):
        for x in 開關們:
            os.environ[x] = '0'
        try:
            關 = _答(引擎.解(q))
        finally:
            for x in 開關們:
                os.environ[x] = '1'
        r開 = 引擎.解(q)
        開 = _答(r開)
        a, b = (判(開, g), 判(關, g))
        計['開' + a] += 1
        計['關' + b] += 1
        if a != b or str(開) != str(關):
            計['不同'] += 1
            鍵 = f'{b}→{a}' + ('（時序）' if t1 and (not t2) else '（事件框架）' if t2 and (not t1) else '（兩者）' if t1 else '')
            變[鍵] = 變.get(鍵, 0) + 1
        if fo and (str(開) != str(關) or 名 == '事件題'):
            fo.write(json.dumps({'題號': h, '開': str(開), '關': str(關), '標': str(g), '開判': a, '關判': b, '時序': t1, '事框': t2, '事框答': str(d.get('答')), '題': q[:400]}, ensure_ascii=False) + '\n')
            fo.flush()
        if (k + 1) % 100 == 0:
            print(k + 1, 計, flush=True)
    print('完', 計, 變, flush=True)
if __name__ == '__main__':
    main()
