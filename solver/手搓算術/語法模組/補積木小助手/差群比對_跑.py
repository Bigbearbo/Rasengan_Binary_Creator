# -*- coding: utf-8 -*-
import os, subprocess, sys
G = '__internal__/語法模組'
環 = dict(os.environ, PYTHONHASHSEED='0', PYTHONIOENCODING='utf-8')
舊 = '差額,問句差多,對應_底層'
for 路 in (['--方言'], []):
    for 臂, 名 in (('舊', 舊), ('新', '-')):
        cmd = [sys.executable, '-B', '-X', 'utf8', '補積木小助手\\整理比對.py', 臂, 名, '--', *路, '--只問未知', f'--標籤=差群{臂}']
        print('跑', 臂, 路, flush=True)
        r = subprocess.run(cmd, cwd=G, env=環, capture_output=True, text=True, encoding='utf-8', errors='replace')
        print('rc', r.returncode, (r.stdout or '')[-300:], (r.stderr or '')[-800:], flush=True)
