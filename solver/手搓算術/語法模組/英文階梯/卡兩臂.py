# -*- coding: utf-8 -*-
import collections
import glob
import json
import os
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
os.environ.setdefault('英文讀解', '1')
必跑 = ('變形-A1三十六-每種多N-1', '變形-讀英文二十-晉升反例-Amy時數', '變形-A1三十二-時序帳-6')

def 卡們():
    out = []
    for p in sorted(glob.glob(str(MOD / '分層' / '變形卡' / '*.jsonl'))):
        for l in open(p, encoding='utf-8'):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if isinstance(d, dict) and d.get('題') and (d.get('期望') not in (None, '')) and d.get('題號'):
                out.append(d)
    return out

def _判(d, r):
    v = r.get('value')
    g = str(d['期望'])
    if v is not None and d.get('可接受'):
        try:
            if Fraction(str(v)) in {Fraction(str(x)) for x in d['可接受']}:
                return '對'
        except Exception:
            pass
    if g == '拒':
        return '對' if v is None else '錯'
    if v is None:
        return '拒'
    try:
        return '對' if Fraction(str(v)) == Fraction(g) else '錯'
    except Exception:
        return '錯'

def _跑(卡, 加參):
    import 英文讀解 as ER
    原 = list(sys.argv)
    基 = list(原)
    for 旗 in ('--臂', '--基'):
        if 旗 in 基:
            i = 基.index(旗)
            del 基[i:i + 2]
    環 = [x for x in 加參 if '=' in x and (not x.startswith('--'))]
    原環 = {k: os.environ.get(k) for k in (x.split('=', 1)[0] for x in 環)}
    for x in 環:
        k, v = x.split('=', 1)
        os.environ[k] = v
    sys.argv = 基 + [x for x in 加參 if x and x not in 環]
    try:
        out = []
        for d in 卡:
            try:
                r = ER.解(d['題'])
            except Exception as e:
                r = {'value': None, '拒因': f'例外 {e}'}
            out.append((_判(d, r), r.get('value')))
        return out
    finally:
        sys.argv = 原
        for k, v in 原環.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

def 比(基, 臂, 印=True):
    卡 = 卡們()
    a0, a1 = (_跑(卡, 基), _跑(卡, 臂))
    移 = collections.Counter()
    新錯 = []
    for d, (j0, v0), (j1, v1) in zip(卡, a0, a1):
        if j0 != j1:
            移[f'{j0}→{j1}'] += 1
            if j0 == '對':
                新錯.append((d['題號'], j0, j1, v0, v1, d['期望']))
        if 印 and (j0 != j1 or d['題號'] in 必跑):
            print(f"  {('必跑 ' if d['題號'] in 必跑 else '')}[{j0}→{j1}] {d['題號']} 期望 {d['期望']} 臂0 {v0} 臂1 {v1}")
    if 印:
        print(f'變形卡兩臂：卡 {len(卡)}，轉移 ' + ('、'.join((f'{k} {v}' for k, v in sorted(移.items()))) or '無') + (f'；【卡擋】新錯 {len(新錯)} 張（臂0 對→臂1 錯／拒）：' + '、'.join((x[0] for x in 新錯[:12])) if 新錯 else '；新錯 0'))
    return (新錯, 移)
if __name__ == '__main__':

    def _參(名):
        a = sys.argv[1:]
        return a[a.index(名) + 1] if 名 in a else ''
    錯, _ = 比(_參('--基').split(), _參('--臂').split())
    sys.exit(1 if 錯 else 0)
