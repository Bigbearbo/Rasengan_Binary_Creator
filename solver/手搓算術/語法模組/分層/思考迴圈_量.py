# -*- coding: utf-8 -*-
import json
import os
import re
import sys
import time
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _同(a, g):
    if '&' in str(g):
        return any((_同(a, x) for x in str(g).split('&')))
    try:
        return abs(float(F(str(a))) - float(F(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        return False

def _train拒():
    尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
    封 = set(尺['驗收'])
    拒 = [json.loads(l) for l in open(HERE / '落實全量.jsonl', encoding='utf-8') if l.strip()]
    拒 = {x['題號'] for x in 拒 if not x.get('主對') and x.get('主值') is None and (x['題號'] not in 封)}
    out = []
    for i, l in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        h = f'train-{i}'
        if h in 拒:
            d = json.loads(l)
            out.append((h, d['question'], d['answer'].split('####')[-1].strip().replace(',', '')))
    return out

def 題們(名):
    if 名 == 'train拒':
        return _train拒()
    import 引擎
    見 = set()
    return [(x[0], x[1], x[2]) for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def 跑():
    sys.path.insert(0, '__internal__/團隊系統')
    import 排程守門
    排程守門.守門(_參('--身分', '思考迴圈五任'), '思考迴圈函式級量測（外池全量＋train 拒）', mb=700, 分=30)
    import 思考迴圈 as T
    出 = _參('--出')
    fo = open(出, 'w', encoding='utf-8')
    計 = Counter()
    for 名 in (_參('--尺') or '外池,train拒').split(','):
        t0 = time.time()
        for 號, q, g in 題們(名):
            try:
                x = T.想(q, 讀回=T.讀回_英文讀解)
            except Exception as e:
                x = {'答': None, '拒因': f'例外 {type(e).__name__}', '工具': [], '步': []}
            判 = '拒' if x['答'] is None else '對' if _同(x['答'], g) else '錯'
            計[名, 判] += 1
            fo.write(json.dumps({'尺': 名, '題號': 號, '判': 判, '答': None if x['答'] is None else str(x['答']), '標': str(g), '拒因': x.get('拒因', '')[:120], '工具': x.get('工具', []), '步': x.get('步', []), '候選答': None if x.get('候選答') is None else str(x['候選答']), '目標': list(x['目標']) if x.get('目標') else None, '格': x.get('格')}, ensure_ascii=False) + '\n')
            fo.flush()
        print(名, {k[1]: v for k, v in 計.items() if k[0] == 名}, round(time.time() - t0), '秒', flush=True)

def 比():
    a, b = sys.argv[sys.argv.index('--比') + 1:][:2]
    A = {(x['尺'], x['題號']): x for x in map(json.loads, open(a, encoding='utf-8'))}
    B = {(x['尺'], x['題號']): x for x in map(json.loads, open(b, encoding='utf-8'))}
    變 = [k for k in B if B[k]['答'] is not None and (k not in A or A[k]['答'] != B[k]['答'])]
    丟 = [k for k in A if A[k]['答'] is not None and (k not in B or B[k]['答'] is None)]
    print(f'新答出／答變 {len(變)}；原答出變拒 {len(丟)}')
    os.environ['思考迴圈'] = '0'
    import 引擎
    計 = Counter()
    題文 = {}
    for 名 in {k[0] for k in 變 + 丟}:
        題文.update({(名, 號): qq for 號, qq, g in 題們(名)})
    for k in 變 + 丟:
        x = B.get(k) or A[k]
        r = 引擎.解(題文[k])
        import 思考迴圈 as _T
        拒 = r.get('欄') == '拒' or _T.通報可進(r)
        舊判 = A[k]['判'] if k in A else '拒'
        新判 = B[k]['判'] if k in B else '拒'
        效 = f'{舊判}→{新判}' if 拒 else '引擎已答（hook 不進場）'
        計[效] += 1
        print(f"[{效}] {k[0]} {k[1]} 答={x['答']} 標={x['標']} 工具={'→'.join(B.get(k, x)['工具'])}")
    for k, v in 計.most_common():
        print(k, v)

def 變形():
    import 思考迴圈 as T
    p = sys.argv[sys.argv.index('--變形') + 1]
    計 = Counter()
    for d in map(json.loads, open(p, encoding='utf-8')):
        x = T.想(d['題'], 讀回=T.讀回_英文讀解)
        得 = '拒' if x['答'] is None else str(x['答'])
        ok = 得 == '拒' if d['期望'] == '拒' else 得 != '拒' and _同(得, d['期望'])
        計['對' if ok else '不對'] += 1
        print(f"[{('對' if ok else '不對')}] {d['題號']}（{d['工具']}）得 {得} 期望 {d['期望']}｜{x['拒因'][:60]}")
        for s in x['步']:
            print('     ', s)
    print(dict(計))

def 卡():
    p = sys.argv[sys.argv.index('--卡') + 1]
    c = Counter()
    for x in map(json.loads, open(p, encoding='utf-8')):
        if x['判'] == '拒':
            c[re.sub('[：（].*', '', x['拒因'])[:40]] += 1
    for k, v in c.most_common(30):
        print(v, k)
if __name__ == '__main__':
    if '--跑' in sys.argv:
        跑()
    elif '--比' in sys.argv:
        比()
    elif '--卡' in sys.argv:
        卡()
    elif '--變形' in sys.argv:
        變形()
