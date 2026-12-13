# -*- coding: utf-8 -*-
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
G = HERE.parent
sys.path[:0] = [str(G), str(G / '資訊句')]

def 樣本():
    return json.load(open(HERE / '快驗樣本.json', encoding='utf-8'))['題']

def 統計(ms):
    v = sorted(ms)
    if not v:
        return {'題數': 0, '中位毫秒': None, 'P90毫秒': None}
    return {'題數': len(v), '中位毫秒': round(v[len(v) // 2], 2), 'P90毫秒': round(v[min(len(v) - 1, int(len(v) * 0.9))], 2)}

def 量英文(題們):
    os.environ.setdefault('英文讀解', '1')
    import 英文讀解 as ER
    import 取題
    ms, 答 = ({}, 0)
    for k in 題們:
        d = 取題.取(k)
        t = time.perf_counter()
        r = ER.解(d['題目'])
        ms[k] = (time.perf_counter() - t) * 1000
        答 += r.get('status') == 'ok'
    return {'毫秒': ms, '答': 答}

def 量倉鼠(題們):
    詞層 = G.parent.parent / '倉鼠' / '詞層'
    sys.path.insert(0, str(詞層))
    import 組譯 as A
    import 取題
    exe = str(詞層 / 'word_run.exe')
    ms, 答 = ({}, 0)
    for k in 題們:
        lines = list(取題.取(k)['卡'])
        無參 = [l for l in lines if not str(l).lstrip().startswith('參考算法(')]
        t = time.perf_counter()
        try:
            e = A.編任一(無參)
            pkg = A.包(e)
            out = subprocess.run([exe], input=pkg, capture_output=True, text=True, encoding='utf-8').stdout
            答 += bool(re.match('ANS ', out.strip()))
        except Exception:
            pass
        ms[k] = (time.perf_counter() - t) * 1000
    return {'毫秒': ms, '答': 答}
if __name__ == '__main__':
    a = sys.argv[1:]
    路 = a[0] if a else ''
    出 = a[a.index('--出') + 1] if '--出' in a else None
    if 路 not in ('英文', '倉鼠') or not 出:
        sys.exit(__doc__)
    r = 量英文(樣本()) if 路 == '英文' else 量倉鼠(樣本())
    Path(出).write_text(json.dumps(r, ensure_ascii=False), encoding='utf-8')
    print(路, 統計(list(r['毫秒'].values())), '有答', r['答'])
