# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction as _F
from pathlib import Path
MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))

def 沒消費的數(q: str, 表) -> list:
    import 指揮前置 as Z
    return Z.出口沒消費的數(q, [表])

def main(a):
    if not a:
        print(__doc__)
        return 2
    if a[0] == '帳':
        sys.path.insert(0, str(MOD / '分層'))
        import 事實表量測 as 量
        題 = {}
        for 尺 in 量.尺表:
            try:
                for d in 量.尺題(尺)[1]:
                    if isinstance(d, dict):
                        題[d.get('號') or d.get('題號') or d.get('id')] = d.get('題目') or d.get('文') or d.get('question')
                    else:
                        題[d[0]] = d[1]
            except Exception:
                pass
        n = 0
        for k, d in 量.讀帳(a[1]).items():
            f = d.get('事實表', {})
            if f.get('判') == '對' and isinstance(f.get('表'), str) and 題.get(k[1]):
                缺 = 沒消費的數(題[k[1]], f['表'])
                if 缺:
                    n += 1
                    print(f'{k[1]}（{k[0]}）沒消費 {缺}｜{題[k[1]][:150]}')
        print(f'答對但有數沒消費：{n} 題')
        return 0
    import 指揮前置 as Z
    for q in a:
        r = Z.事實表答(q)
        print(r.get('判'), r.get('答'), '沒消費', 沒消費的數(q, r.get('表') or '') if r.get('判') == '答' else '-', '｜', q[:90])
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
