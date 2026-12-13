# -*- coding: utf-8 -*-
import os, subprocess, sys, time
SCH = '__internal__/記憶體排程.py'
MD = '__internal__/記憶體排程.md'
ID, log = (sys.argv[1], sys.argv[2])
旗 = sys.argv[sys.argv.index('--') + 1:]
while True:
    subprocess.run([sys.executable, SCH, '刷新'], capture_output=True)
    if f'先別開：{ID}' not in open(MD, encoding='utf-8').read():
        break
    time.sleep(60)
t = time.time()
env = dict(os.environ, PYTHONIOENCODING='utf-8')
with open(log, 'w', encoding='utf-8') as fo:
    for 路 in (['--方言'], []):
        cmd = [sys.executable, '-B', '-X', 'utf8', '分層\\量_正版卡全部.py'] + 路 + ['--只問未知'] + 旗
        fo.write('### ' + ' '.join(cmd) + '\n')
        fo.flush()
        p = subprocess.Popen(cmd, stdout=fo, stderr=subprocess.STDOUT, env=env)
        subprocess.run([sys.executable, SCH, '開始', ID, '--pid', str(p.pid)], capture_output=True)
        rc = p.wait()
        fo.write(f'### rc {rc}\n')
        fo.flush()
subprocess.run([sys.executable, SCH, '結束', ID], capture_output=True)
print(ID, '完成', round(time.time() - t), '秒', flush=True)
