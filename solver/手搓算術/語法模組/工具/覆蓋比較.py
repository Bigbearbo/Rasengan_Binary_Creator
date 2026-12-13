# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import subprocess
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))

def _讀(p):
    out, 重 = ({}, 0)
    for d in (json.loads(l) for l in open(p, encoding='utf-8') if l.strip()):
        k = str(d['號'])
        if k in out:
            重 += 1
            n = 2
            while f'{k}#{n}' in out:
                n += 1
            k = f'{k}#{n}'
        out[k] = d
    if 重:
        print(f'  ⚠ {os.path.basename(p)} 有 {重} 個重複題號（已加後綴分開，不覆蓋）')
    return out

def _因類(因):
    return re.split('[：:（(，,；;\\n]', (因 or '').strip())[0][:24] or '（沒寫拒因）'

def _句比(d):
    if d.get('讀到句') is None or not d.get('句數'):
        return None
    return min(1.0, max(0.0, d['讀到句'] / d['句數']))

def 比(A, B, 印=10):
    號們 = [k for k in A if k in B]
    衝突 = [k for k in 號們 if A[k].get('指紋') and B[k].get('指紋') and (A[k]['指紋'] != B[k]['指紋'])]
    無紋 = sum((1 for k in 號們 if not (A[k].get('指紋') and B[k].get('指紋'))))
    if 衝突:
        print(f'  ⚠ 同題號但題文／標答不同 {len(衝突)} 題（不算進比較）：{衝突[:8]}')
        號們 = [k for k in 號們 if k not in set(衝突)]
    if 無紋:
        print(f'  （{無紋} 題沒有指紋——舊版跑檔結果，只按題號配對，沒驗同題）')
    轉 = collections.Counter(((A[k]['判'], B[k]['判']) for k in 號們))
    計A = collections.Counter((A[k]['判'] for k in 號們))
    計B = collections.Counter((B[k]['判'] for k in 號們))
    print(f'共同題 {len(號們)}（A 獨有 {sum((k not in B for k in A))}、B 獨有 {sum((k not in A for k in B))}、指紋衝突 {len(衝突)}）')
    print(f'  A：{dict(計A)}')
    print(f'  B：{dict(計B)}')
    變 = '；'.join((f'{a}→{b} {n}' for (a, b), n in 轉.most_common() if a != b))
    print('  轉移（A→B，只列有變的）：' + (變 or '無變動'))
    淨 = 計B['對'] - 計A['對']
    print(f"  淨：對 {淨:+d}、新錯 {轉['對', '錯'] + 轉['拒', '錯']}、修好錯 {轉['錯', '對'] + 轉['錯', '拒']}")
    for 名, X in (('A', A), ('B', B)):
        對們 = [X[k] for k in 號們 if X[k]['判'] == '對' and '路' in X[k]]
        if 對們:
            路計 = collections.Counter(((d['路'] or '？').split(':')[0] for d in 對們))
            細 = collections.Counter((d['路'] or '？' for d in 對們))
            print(f"  概念化 {名}：對題走概念層 {路計['概念']}/{len(對們)}（{100 * 路計['概念'] / len(對們):.1f}%）｜" + '、'.join((f'{k} {v}' for k, v in 路計.most_common())) + '｜前幾名：' + '、'.join((f'{k} {v}' for k, v in 細.most_common(8))))
        elif any((X[k]['判'] == '對' for k in 號們)):
            print(f'  概念化 {名}：（舊版跑檔結果沒有「路」欄，不算）')
    for 名, X in (('A', A), ('B', B)):
        比們 = [v for v in (_句比(X[k]) for k in 號們) if v is not None]
        讀完 = sum((1 for k in 號們 if X[k].get('讀到句') is not None and X[k].get('讀到句') >= X[k].get('句數', 1)))
        if 比們:
            print(f'  句級覆蓋 {名}：平均讀到 {100 * sum(比們) / len(比們):.1f}% 的句子；整題讀完 {讀完}/{len(號們)}（{len(號們) - len(比們)} 題拒因沒標第幾句，不計平均）')
    句進 = sum((1 for k in 號們 if (_句比(A[k]) or 0) < (_句比(B[k]) or 0)))
    句退 = sum((1 for k in 號們 if (_句比(A[k]) or 0) > (_句比(B[k]) or 0)))
    print(f'  句級變化：多讀到句子 {句進} 題、少讀到 {句退} 題（含答案沒變的題——看得出「讀得更深但還沒答出」）')
    因A = collections.Counter((_因類(A[k].get('拒因')) for k in 號們 if A[k]['判'] == '拒'))
    因B = collections.Counter((_因類(B[k].get('拒因')) for k in 號們 if B[k]['判'] == '拒'))
    差 = sorted(set(因A) | set(因B), key=lambda x: -abs(因B[x] - 因A[x]))
    print('  拒因前後（A→B）：' + '；'.join((f'{x} {因A[x]}→{因B[x]}' for x in 差[:10] if 因A[x] != 因B[x])))
    類們 = sorted({A[k].get('類') or '' for k in 號們})
    if len(類們) > 1:
        print('  分類（A 對→B 對／題數）：')
        for c in 類們:
            ks = [k for k in 號們 if (A[k].get('類') or '') == c]
            print(f"    {c or '（無類）'}：{sum((A[k]['判'] == '對' for k in ks))}→{sum((B[k]['判'] == '對' for k in ks))}／{len(ks)}")
    for (a, b), n in 轉.most_common():
        if a == b or not 印:
            continue
        ks = [k for k in 號們 if A[k]['判'] == a and B[k]['判'] == b][:印]
        print(f'  [{a}→{b}] ' + '；'.join((f"{k}（A {A[k].get('答')}／B {B[k].get('答')}／標 {A[k].get('標')}）" for k in ks)))

def _跑一臂(題檔, 開關, 出, 前):
    cmd = [sys.executable, '-B', '-X', 'utf8', os.path.join(HERE, '跑檔.py'), 題檔, '--出', 出]
    if 前:
        cmd += ['--前', str(前)]
    if 開關.strip():
        cmd += ['--開關'] + 開關.split()
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PWD_原=os.getcwd())
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding='utf-8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    print((r.stdout or '').strip().splitlines()[0] if r.stdout else f"（跑檔失敗 rc={r.returncode}）{(r.stderr or '')[-300:]}")

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return
    印 = int(a[a.index('--印') + 1]) if '--印' in a else 10
    if a[0] == '跑':
        題檔 = os.path.abspath(a[1])
        取 = lambda 名: a[a.index(名) + 1] if 名 in a else ''
        前 = 取('--前')
        with tempfile.TemporaryDirectory(prefix='覆蓋比較_') as 夾:
            pa, pb = (os.path.join(夾, 'A.jsonl'), os.path.join(夾, 'B.jsonl'))
            print('A 臂：', end='')
            _跑一臂(題檔, 取('--A'), pa, 前)
            print('B 臂：', end='')
            _跑一臂(題檔, 取('--B'), pb, 前)
            if not (os.path.exists(pa) and os.path.exists(pb)):
                print('有一臂沒產出結果，停')
                return
            比(_讀(pa), _讀(pb), 印)
    else:
        比(_讀(a[0]), _讀(a[1]), 印)
if __name__ == '__main__':
    main(sys.argv[1:])
