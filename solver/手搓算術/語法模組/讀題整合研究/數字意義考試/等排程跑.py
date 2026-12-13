# -*- coding: utf-8 -*-
import os, subprocess, sys, time
SCH = '__internal__/記憶體排程.py'
MD = '__internal__/記憶體排程.md'
ID, log = (sys.argv[1], sys.argv[2])
cmd = sys.argv[sys.argv.index('--') + 1:]
while True:
    subprocess.run([sys.executable, SCH, '刷新'], capture_output=True)
    if f'先別開：{ID}' not in open(MD, encoding='utf-8').read() and ID not in open(MD, encoding='utf-8').read().split('先別開：')[-1][:200]:
        break
    time.sleep(60)
t = time.time()
with open(log, 'w', encoding='utf-8') as fo:
    p = subprocess.Popen(cmd, stdout=fo, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    subprocess.run([sys.executable, SCH, '開始', ID, '--pid', str(p.pid)], capture_output=True)
    rc = p.wait()
subprocess.run([sys.executable, SCH, '結束', ID], capture_output=True)
print(ID, 'rc', rc, '秒', round(time.time() - t), flush=True)
