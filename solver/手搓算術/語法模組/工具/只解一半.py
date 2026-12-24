# -*- coding: utf-8 -*-
import ast
import re
import time
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
出 = 根.parents[2] / '白板' / '只解一半_欠帳.md'
_欠 = re.compile('欠的能力[：:]?\\s*(.+)')

def 收(檔: Path) -> list:
    try:
        文 = 檔.read_text(encoding='utf-8')
        樹 = ast.parse(文)
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    列 = []
    段們 = [樹, *(n for n in ast.walk(樹) if isinstance(n, (ast.FunctionDef, ast.ClassDef)))]
    for n in 段們:
        說 = ast.get_docstring(n) or ''
        for m in _欠.finditer(說):
            列.append((檔.relative_to(根).as_posix(), getattr(n, 'lineno', 1), getattr(n, 'name', '（整個檔）'), 說.split('\n')[0][:110], m[1].strip()[:160]))
    for i, 行 in enumerate(文.split('\n'), 1):
        if '#' in 行 and (m := _欠.search(行.split('#', 1)[1])):
            列.append((檔.relative_to(根).as_posix(), i, '（註解）', '', m[1].strip()[:160]))
    return 列

def 全部() -> list:
    檔們 = [p for 夾 in (根, 根 / '概念', 根 / '基本', 根 / '常識', 根 / '語形') if 夾.is_dir() for p in sorted(夾.glob('*.py')) if not p.name.startswith('測試_')]
    return [x for p in 檔們 for x in 收(p)]

def 寫表(列: list) -> str:
    格 = lambda s: s.replace('|', '／')
    行們 = ['摘要：擋掉或只修好一種、整類還沒解的，全在這裡。程式自動列，不要手改；解完把程式裡「欠的能力」那行拿掉。', f"更新：{time.strftime('%Y-%m-%d %H:%M')}（工具/只解一半.py）", '', f'共 {len(列)} 件。', '', '| 在哪 | 遇到的例子 | 還欠什麼 |', '|---|---|---|']
    行們 += [f'| {f}:{n} {格(名)} | {格(例)} | {格(欠)} |' for f, n, 名, 例, 欠 in 列]
    return '\n'.join(行們) + '\n'
if __name__ == '__main__':
    列 = 全部()
    出.write_text(寫表(列), encoding='utf-8')
    print(f'只解一半 {len(列)} 件 → {出}')
