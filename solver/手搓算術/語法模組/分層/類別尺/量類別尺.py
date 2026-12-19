# -*- coding: utf-8 -*-
import json
import sys
import time
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for _p in (MOD, MOD / '英文階梯', HERE.parent, MOD / '資訊句', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
sys.path.insert(0, '__internal__/團隊系統')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _同(a, b):
    try:
        return Fraction(str(a).replace(',', '')) == Fraction(str(b).replace(',', ''))
    except Exception:
        return str(a).strip() == str(b).strip()

def main():
    種子 = int(_參('--種子', int(time.time()) % 1000000))
    每類 = int(_參('--每類', 10))
    import 指揮前置
    from 類別尺引擎 import 命名化樣板引擎
    try:
        import 版本表
        版 = 版本表.版號()[0]
    except Exception:
        版 = 'v?'
    引 = 命名化樣板引擎()
    題們 = 引.生成題組(每模板組數=每類, 種子=種子)
    類表 = defaultdict(lambda: {'對': 0, '錯': 0, '拒': 0, '錯例': []})
    熱 = defaultdict(lambda: {'對': 0, '錯': 0, '拒': 0})
    for t in 題們:
        try:
            r = 指揮前置.事實表答(t['題目'])
        except Exception as e:
            r = {'判': '拒', '答': None, '因': f'例外 {type(e).__name__}'}
        拒 = r.get('判') != '答'
        if t['應拒']:
            結 = '對' if 拒 else '錯'
        elif 拒:
            結 = '拒'
        else:
            結 = '對' if _同(r.get('答'), t['標答']) else '錯'
        for 表, 鍵 in ((類表, t['模板名']), (熱, t['格'])):
            表[鍵][結] += 1
        if 結 != '對' and len(類表[t['模板名']]['錯例']) < 3:
            類表[t['模板名']]['錯例'].append({'結': 結, '格': t['格'], '題': t['題目'], '標答': t['標答'], '答': r.get('答'), '因': r.get('因')})
    總 = {'對': 0, '錯': 0, '拒': 0}
    for v in 類表.values():
        for k in 總:
            總[k] += v[k]
    基 = {g: dict(熱.get(g, {'對': 0, '錯': 0, '拒': 0})) for g in ('C0×S0', 'C0×S1', 'C1×S0')}
    out = {'版號': 版, '種子': 種子, '每類': 每類, '題數': len(題們), '總': 總, '基礎三格': 基, '類別': {k: v for k, v in 類表.items()}, '熱圖': {k: v for k, v in sorted(熱.items())}}
    p = HERE / f'結果_{版}.json'
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'版號 {版} 種子 {種子} 每類 {每類} 題數 {len(題們)} 總 {總}')
    print('基礎三格', 基)
    for k, v in 類表.items():
        print(f"  {k}: 對{v['對']} 錯{v['錯']} 拒{v['拒']}")
    print('C×S 熱圖（對/錯/拒）')
    for k, v in sorted(熱.items()):
        print(f"  {k}: {v['對']}/{v['錯']}/{v['拒']}")
    n = 0
    for k, v in 類表.items():
        for e in v['錯例']:
            if n < 3:
                print('錯例', k, e)
                n += 1
    print('寫', p)
if __name__ == '__main__':
    main()
