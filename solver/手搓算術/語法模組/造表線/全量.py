# -*- coding: utf-8 -*-
import subprocess, sys, json, os
r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '通報量.py', sys.argv[1], '全部'], capture_output=True, text=True, env=os.environ)
print(r.stdout.strip().split('\n')[-1])
for k, v, a, q in json.load(open(f'通報錯_{sys.argv[1]}_全部.json')):
    print(' ', k, '答', v, '標', a, '|', q[:int(sys.argv[2]) if len(sys.argv) > 2 else 150])
