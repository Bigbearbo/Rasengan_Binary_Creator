# -*- coding: utf-8 -*-
import collections
import glob
import json
import os
import re
import subprocess
import sys
模 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
表檔 = '英文階梯/說法表.jsonl'
取法 = re.compile('_二[四五]帳[樣表]\\(\\s*\\"([^\\"]+)\\"')

def _讀(相對, 版):
    if not 版:
        return open(os.path.join(模, 相對), encoding='utf-8').read()
    根 = subprocess.run(['git', '-C', 模, 'rev-parse', '--show-prefix'], capture_output=True, text=True, encoding='utf-8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout.strip()
    r = subprocess.run(['git', '-C', 模, 'show', f'{版}:{根}{相對}'], capture_output=True, encoding='utf-8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return r.stdout if r.returncode == 0 else ''

def 查(版=None):
    引 = collections.defaultdict(set)
    for f in glob.glob(os.path.join(模, '*.py')):
        名 = os.path.basename(f)
        for m in 取法.finditer(_讀(名, 版)):
            引[m.group(1)].add(名)
    列 = collections.Counter()
    for l in _讀(表檔, 版).splitlines():
        if l.strip():
            d = json.loads(l)
            if d.get('類') == '讀' and d.get('序'):
                列[d['序']] += 1
    錯 = [f"序＝{序} 說法表有 {列[序]} 行（要剛好 1）；引用：{'、'.join(sorted(檔))}" for 序, 檔 in sorted(引.items()) if 列[序] != 1]
    孤 = sorted((序 for 序 in 列 if 序.startswith('帳本') and 序 not in 引))
    return (錯, 孤)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    版 = sys.argv[sys.argv.index('--版') + 1] if '--版' in sys.argv else None
    錯, 孤 = 查(版)
    for x in 錯:
        print('錯：' + x)
    if 孤:
        print(f'孤列（程式沒人用 序 取，{len(孤)}）：' + '、'.join(孤))
    print('說法表引用一致' if not 錯 else f'不一致 {len(錯)} 處')
    sys.exit(1 if 錯 else 0)
