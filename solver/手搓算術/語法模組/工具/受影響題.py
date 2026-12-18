# -*- coding: utf-8 -*-
import importlib.util
import json
import os
import re
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
if str(MOD) not in sys.path:
    sys.path.insert(0, str(MOD))

def 算(題們: dict, 樣們=(), 看改寫差: bool=True) -> list:
    import 指揮前置 as 指
    編 = [re.compile(p) for p in 樣們]
    號們 = set()
    for (_, 號), t in 題們.items():
        q = t['文']
        if any((p.search(q) for p in 編)) or (看改寫差 and 指.題面正規化(q) != 指.題面正規化(q, 事實表改寫=False)):
            號們.add(號)
    return sorted(號們)

def 載題(基檔: str) -> dict:
    s = importlib.util.spec_from_file_location('指揮前置量測', MOD / '工具' / '指揮前置量測.py')
    量 = importlib.util.module_from_spec(s)
    s.loader.exec_module(量)
    尺們 = set()
    for l in open(基檔, encoding='utf-8'):
        if l.strip():
            尺們.add(json.loads(l)['尺'])
    題 = {}
    for r in sorted(尺們):
        if r == 'neon30':
            sys.path.insert(0, str(MOD / '分層'))
            import 事實表量測 as _量測
            題_ = _量測.neon題()
        else:
            題_ = 量.尺題(r)
        for t in 題_:
            題[r, t['號']] = t
    return 題

def main(a):
    if not a or a[0] in ('-h', '--help') or '--基' not in a:
        print(__doc__)
        return 2
    os.chdir(MOD)
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1'})
    樣們 = [a[i + 1] for i, x in enumerate(a) if x == '--樣' and i + 1 < len(a)]
    號們 = 算(載題(a[a.index('--基') + 1]), 樣們, '--不看改寫差' not in a)
    s = ','.join(號們)
    if '--出' in a:
        Path(a[a.index('--出') + 1]).write_text(s, encoding='utf-8')
    print(f'受影響 {len(號們)} 題')
    print(s)
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
