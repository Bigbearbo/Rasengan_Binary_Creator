# -*- coding: utf-8 -*-
import ast
import sys
from functools import lru_cache
from pathlib import Path
根 = Path(__file__).resolve().parent.parent

def 換根(新) -> None:
    global 根
    根 = Path(新).resolve()
    _檔.cache_clear()
    有的.cache_clear()

@lru_cache(None)
def _檔(名: str):
    路 = 根.joinpath(*名.split('.'))
    return next((p for p in (路.with_suffix('.py'), 路 / '__init__.py') if p.is_file()), None)

@lru_cache(None)
def 有的(名: str):
    檔 = _檔(名)
    if 檔 is None:
        return None
    try:
        樹 = ast.parse(檔.read_text(encoding='utf-8-sig'))
    except SyntaxError:
        return None
    出 = {'__file__', '__name__', '__doc__', '__dict__', '__path__', '__spec__'}
    for x in ast.walk(樹):
        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            出.add(x.name)
            if x.name == '__getattr__':
                return None
        elif isinstance(x, (ast.Import, ast.ImportFrom)):
            if any((a.name == '*' for a in x.names)):
                return None
            出 |= {(a.asname or a.name).split('.')[0] for a in x.names}
        elif isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store):
            出.add(x.id)
        elif isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store):
            出.add(x.attr)
    if 檔.name == '__init__.py':
        出 |= {p.stem for p in 檔.parent.glob('*.py')} | {p.name for p in 檔.parent.iterdir() if p.is_dir()}
    return frozenset(出)

def 查(檔: Path) -> list:
    try:
        樹 = ast.parse(檔.read_text(encoding='utf-8-sig'))
    except SyntaxError as e:
        return [(e.lineno or 0, 檔.name, '編不過')]
    叫, 出, 別的 = ({}, [], set())
    包 = '.'.join(檔.resolve().relative_to(根).parts[:-1]) if 根 in 檔.resolve().parents else ''
    for x in ast.walk(樹):
        if isinstance(x, ast.Import):
            for a in x.names:
                if a.asname or '.' not in a.name:
                    叫.setdefault(a.asname or a.name, set()).add(a.name)
        elif isinstance(x, ast.ImportFrom):
            源 = '.'.join((p for p in (包 if x.level else '', x.module or '') if p))
            for a in x.names:
                if _檔(f'{源}.{a.name}' if 源 else a.name):
                    叫.setdefault(a.asname or a.name, set()).add(f'{源}.{a.name}' if 源 else a.name)
                elif a.name != '*' and _檔(源) and ((名們 := 有的(源)) is not None) and (a.name not in 名們):
                    出.append((x.lineno, 源, a.name))
        elif isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store):
            別的.add(x.id)
        elif isinstance(x, ast.arg):
            別的.add(x.arg)
    猜的 = {(x.args[0].id, x.args[1].value) for x in ast.walk(樹) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and (x.func.id in ('hasattr', 'getattr')) and (len(x.args) > 1) and isinstance(x.args[0], ast.Name) and isinstance(x.args[1], ast.Constant)}
    for x in ast.walk(樹):
        if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Load) and isinstance(x.value, ast.Name) and (x.value.id in 叫) and (x.value.id not in 別的):
            源們 = [有的(m) for m in 叫[x.value.id]]
            if (x.value.id, x.attr) not in 猜的 and all((s is not None and x.attr not in s for s in 源們)):
                出.append((x.lineno, '／'.join(sorted(叫[x.value.id])), x.attr))
    return sorted(set(出))

def main(參: list) -> int:
    檔們 = [q for p in map(Path, 參) for q in (sorted(p.rglob('*.py')) if p.is_dir() else [p])] or sorted((q for q in 根.rglob('*.py') if '__pycache__' not in q.parts))
    壞 = 0
    for 檔 in 檔們:
        for 行, 模, 名 in 查(檔):
            壞 += 1
            print(f'{(檔.relative_to(根) if 根 in 檔.resolve().parents else 檔.name)}:{行}\u3000{模} 裡沒有 {名}')
    print(f'看了 {len(檔們)} 支，叫了沒有的 {壞} 處')
    return 1 if 壞 else 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
