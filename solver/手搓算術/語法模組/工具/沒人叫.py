# -*- coding: utf-8 -*-
import ast
import re
import subprocess
import time
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
庫 = 根.parents[2]
出 = 庫 / '白板' / '寫好沒人叫.md'
夾們 = ('', '概念', '基本', '基本/中文', '常識', '語形')
_測 = ('測', '考_', '試算_')

def _讀(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace')

def _叫了誰(文: str) -> set:
    try:
        樹 = ast.parse(文)
    except SyntaxError:
        return set()
    出們 = set()
    for n in ast.walk(樹):
        if isinstance(n, ast.Import):
            出們 |= {段 for a in n.names for 段 in a.name.split('.')}
        elif isinstance(n, ast.ImportFrom):
            出們 |= {a.name for a in n.names} | {*(n.module or '').split('.')}
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and (len(n.value) < 60):
            出們 |= {*re.split('[.:/\\\\]', n.value)}
    return 出們

def 找() -> tuple:
    檔 = [p for 夾 in 夾們 for p in sorted((根 / 夾).glob('*.py'))]
    文 = {p: _讀(p) for p in 檔}
    正 = [p for p in 檔 if not p.name.startswith((*_測, '__', '自測', '跑全部'))]
    登 = {段 for 夾 in 夾們 for p in (根 / 夾).glob('*.json') if p.stat().st_size < 3000000 for w in re.findall('"([^"\\n]{1,60})"', _讀(p)) for 段 in re.split('[.:/\\\\]', w)}
    叫 = {p: _叫了誰(文[p]) for p in 正}
    外 = {段 for 夾 in ('工具', '分層') for p in (根 / 夾).glob('*.py') if not p.name.startswith(_測) for 段 in _叫了誰(_讀(p))}
    包 = {w for p in 檔 if p.name == '__init__.py' for w in _叫了誰(文[p])}
    沒 = set()
    while True:
        活 = {w for p in 正 if p not in 沒 for w in 叫[p] - {p.stem}} | 登 | 外 | 包
        新 = {p for p in 正 if p.stem not in 活}
        if 新 <= 沒:
            break
        沒 |= 新
    測文 = '\n'.join((t for p, t in 文.items() if p.name.startswith('測')))
    return (len(正), [(p, bool(re.search(f'\\b{re.escape(p.stem)}\\b', 測文))) for p in sorted(沒)])

def _說明(p: Path) -> str:
    try:
        return (ast.get_docstring(ast.parse(_讀(p))) or '').split('\n')[0][:120].replace('|', '／')
    except SyntaxError:
        return '（讀不起來）'

def _哪天(p: Path) -> str:
    r = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', str(p)], cwd=庫, capture_output=True, text=True, encoding='utf-8')
    return r.stdout.strip() or '還沒提交'

def 寫表(總: int, 沒: list) -> str:
    行們 = ['摘要：寫好了、卻沒有人叫的程式。寫新功能前先看這裡有沒有現成的。程式自動列，不要手改；接上或搬走就會消失。', f"更新：{time.strftime('%Y-%m-%d %H:%M')}（工具/沒人叫.py）", '', f'{總} 支裡有 {len(沒)} 支沒人叫，其中 {sum((t for _, t in 沒))} 支有自測。', '', '| 程式 | 它會什麼 | 有自測 | 最後改 |', '|---|---|---|---|']
    列 = sorted(((_哪天(p), p, t) for p, t in 沒), key=lambda x: (x[2], x[0]), reverse=True)
    行們 += [f"| {p.relative_to(根).as_posix()} | {_說明(p)} | {('有' if t else '')} | {天} |" for 天, p, t in 列]
    return '\n'.join(行們) + '\n'
if __name__ == '__main__':
    總, 沒 = 找()
    出.write_text(寫表(總, 沒), encoding='utf-8')
    print(f'{總} 支裡沒人叫 {len(沒)} 支，有自測 {sum((t for _, t in 沒))} 支 → {出}')
