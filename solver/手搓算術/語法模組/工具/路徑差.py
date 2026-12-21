# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
這 = os.path.dirname(os.path.abspath(__file__))
模組 = os.path.dirname(這)
根 = os.path.normpath(os.path.join(模組, '..', '..', '..'))
相對 = os.path.relpath(模組, 根)
暫 = '__internal__/u0449'
垃圾 = '__internal__/預備垃圾桶'
禁 = re.compile('test|保留|盲測|驗收半|隨機驗收|封存', re.I)

def _git(*a, cwd=根):
    return subprocess.run(['git', '-C', cwd, *a], capture_output=True, text=True, encoding='utf-8', errors='replace')

def _跑(題檔, 模組夾, 出):
    subprocess.run([sys.executable, '-B', '-X', 'utf8', os.path.join('工具', '一題.py'), '--標檔', 題檔, '--帳', 出, '--不查帳'], cwd=模組夾, capture_output=True, timeout=7200)
    if not os.path.exists(出):
        sys.exit(f'路徑差：{模組夾} 沒產出帳（一題.py 失敗？）')
    return {x['號']: x.get('事實表') or {} for x in (json.loads(l) for l in open(出, encoding='utf-8') if l.strip())}

def _一臂(題檔, commit, 夾):
    出 = os.path.join(夾, f"帳_{commit or '工作樹'}.jsonl")
    if commit is None:
        v = _git('rev-parse', '--short=9', 'HEAD').stdout.strip()
        return (_跑(題檔, 模組, 出), f'工作樹（{v}＋未提交）', None)
    樹 = os.path.join(夾, f'樹_{commit[:9]}')
    r = _git('worktree', 'add', '--detach', 樹, commit)
    if r.returncode != 0:
        sys.exit(f'路徑差：開 worktree 失敗：{r.stderr.strip()[:200]}')
    return (_跑(題檔, os.path.join(樹, 相對), 出), commit[:9], 樹)

def _收(樹):
    if 樹 and os.path.isdir(樹):
        os.makedirs(垃圾, exist_ok=True)
        shutil.move(樹, os.path.join(垃圾, f"路徑差_{os.path.basename(樹)}_{time.strftime('%m%d%H%M%S')}"))
    _git('worktree', 'prune')

def 比(題檔, A, B=None):
    題檔 = os.path.abspath(題檔)
    if 禁.search(題檔):
        sys.exit(f'拒跑：{題檔} 看起來是受保護題集')
    夾 = os.path.join(暫, f"路徑差_{time.strftime('%m%d_%H%M%S')}_{uuid.uuid4().hex[:4]}")
    os.makedirs(夾, exist_ok=True)
    樹們 = []
    try:
        a, 標A, t = _一臂(題檔, A, 夾)
        樹們.append(t)
        b, 標B, t = _一臂(題檔, B, 夾)
        樹們.append(t)
    finally:
        for t in 樹們:
            _收(t)
    題文 = {}
    import importlib.util as iu
    s = iu.spec_from_file_location('一題_載題', os.path.join(這, '一題.py'))
    Y = iu.module_from_spec(s)
    s.loader.exec_module(Y)
    for t in Y.載題檔(題檔, None, None, None, None):
        題文[t['號']] = t['題']
    計 = {'換路': 0, '換判': 0, '換答': 0, '同': 0}
    for 號 in a:
        x, y = (a[號], b.get(號, {}))
        變 = []
        if x.get('答者') != y.get('答者'):
            變.append('換路')
        if x.get('判') != y.get('判'):
            變.append('換判')
        if str(x.get('答')) != str(y.get('答')):
            變.append('換答')
        if not 變:
            計['同'] += 1
            continue
        for k in 變:
            計[k] += 1
        print(f"{號}｜{'＋'.join(變)}｜{x.get('判')} {x.get('答')}［{x.get('答者') or '—'}］→ {y.get('判')} {y.get('答')}［{y.get('答者') or '—'}］｜{(題文.get(號) or '')[:80]}")
    print(f"路徑差 {標A} → {標B}｜{len(a)} 題：換路 {計['換路']}、換判 {計['換判']}、換答 {計['換答']}、沒變 {計['同']}（帳在 {夾}）")
if __name__ == '__main__':
    a = sys.argv[1:]

    def 取(k):
        if k in a:
            i = a.index(k)
            v = a[i + 1]
            del a[i:i + 2]
            return v
        return None
    A, B = (取('--A'), 取('--B'))
    if not a or not A:
        print(__doc__)
        sys.exit(0)
    比(a[0], A, B)
