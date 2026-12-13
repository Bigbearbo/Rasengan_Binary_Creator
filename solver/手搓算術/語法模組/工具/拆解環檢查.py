# -*- coding: utf-8 -*-
import ast
import os
import subprocess
import sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
群 = ['拆解前處理', '拆解共用', '拆解第八步', '關係網', '拆解並列回寫', '拆句積木', '四七零積木', '短句讀法', '概念觸發', '字組']

def 邊():
    g = {}
    for m in 群:
        t = ast.parse(open(os.path.join(MOD, m + '.py'), encoding='utf-8').read())
        to = set()
        for n in t.body:
            if isinstance(n, ast.Import):
                to |= {a.name.split('.')[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module:
                to.add(n.module.split('.')[0])
        g[m] = sorted((x for x in to if x in 群 and x != m))
    return g

def 環(g):
    out, 色 = ([], {})

    def dfs(u, 路):
        色[u] = 1
        for v in g[u]:
            if 色.get(v) == 1:
                out.append(路[路.index(v):] + [v])
            elif not 色.get(v):
                dfs(v, 路 + [v])
        色[u] = 2
    for u in g:
        if not 色.get(u):
            dfs(u, [u])
    return out

def main():
    g = 邊()
    for m, to in g.items():
        print(f"{m} → {'、'.join(to) or '（無）'}")
    c = 環(g)
    print('環：', c or '沒有')
    壞 = []
    for m in 群:
        r = subprocess.run([sys.executable, '-B', '-c', f'import {m}'], cwd=MOD, capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if r.returncode:
            壞.append((m, r.stderr.strip().splitlines()[-1:]))
    print('單獨 import 壞：', 壞 or '沒有')
    return 1 if c or 壞 else 0
if __name__ == '__main__':
    sys.exit(main())
