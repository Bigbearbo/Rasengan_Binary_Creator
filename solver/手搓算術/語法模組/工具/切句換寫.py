# -*- coding: utf-8 -*-
import ast
import os
import re
import subprocess
import sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, D)
import 題文正規
匯入行 = 'import 題文正規  # 三十四任 12-19 T11：切句唯一入口'
不換 = {'題文正規.py', '切句換寫.py', '切句搬家_比.py'}

def _類正規(p: str) -> str:

    def 排(m):
        內 = re.findall('\\\\.|[^\\\\]', m.group(1))
        return '[' + ''.join(sorted(內)) + ']'
    return re.sub('\\[((?:\\\\.|[^\\]\\\\])*)\\]', 排, p)
_式到模式 = {}
for _模, _式 in 題文正規.切句模式.items():
    _式到模式.setdefault(_類正規(_式), _模)

def 模式of(式):
    return _式到模式.get(_類正規(式))

def _是resplit(n):
    f = n.func
    return isinstance(f, ast.Attribute) and f.attr == 'split' and isinstance(f.value, ast.Name) and (f.value.id == 're') and (len(n.args) >= 2) and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)

def _是strip(n):
    return isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and (n.func.attr == 'strip') and (not n.args) and (not n.keywords)

def _行偏(src):
    偏 = [0]
    for 行 in src.splitlines(keepends=True):
        偏.append(偏[-1] + len(行))
    return 偏

def 找(src):
    樹 = ast.parse(src)
    偏 = _行偏(src)
    行們 = src.splitlines(keepends=True)
    位 = lambda ln, col: 偏[ln - 1] + len(行們[ln - 1].encode('utf-8')[:col].decode('utf-8'))
    換們, 略們 = ([], [])
    for n in ast.walk(樹):
        if not (isinstance(n, ast.Call) and _是resplit(n)):
            continue
        式 = n.args[0].value
        if '(?<' not in 式 or '[' not in 式:
            continue
        模 = 模式of(式)
        舊 = ast.get_source_segment(src, n)
        if 模 is None:
            略們.append((n.lineno, 舊))
            continue
        引 = n.args[1]
        if 模 == '舊' and _是strip(引):
            參 = [ast.get_source_segment(src, 引.func.value)]
        else:
            參 = [ast.get_source_segment(src, 引)] + ([] if 模 is None else [f'"{模}"'])
        if len(n.args) > 2:
            參.append('maxsplit=' + ast.get_source_segment(src, n.args[2]))
        if len(n.args) > 3 or any((k.arg != 'maxsplit' for k in n.keywords)):
            略們.append((n.lineno, 舊))
            continue
        參 += [f'maxsplit={ast.get_source_segment(src, k.value)}' for k in n.keywords]
        if any((p is None for p in 參)):
            略們.append((n.lineno, 舊))
            continue
        新 = '題文正規.切句(' + ', '.join(參) + ')'
        換們.append((位(n.lineno, n.col_offset), 位(n.end_lineno, n.end_col_offset), 新, n.lineno, 舊))
    return (sorted(換們), 略們)

def _import位(src, 是根):
    樹 = ast.parse(src)
    if any((isinstance(n, ast.Import) and any((a.name == '題文正規' for a in n.names)) for n in 樹.body)):
        return -1
    if 是根:
        for n in 樹.body:
            if isinstance(n, ast.Import) and any((a.name == 're' for a in n.names)):
                return n.end_lineno
        末 = 0
        for n in 樹.body:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                末 = n.end_lineno
            elif 末 and (not isinstance(n, (ast.Expr,))):
                break
        return 末 or None
    末 = None
    for n in 樹.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            break
        if 'sys.path' in (ast.get_source_segment(src, n) or ''):
            末 = n.end_lineno
    return 末

def 換檔(p, 只列):
    原 = open(p, 'rb').read().decode('utf-8')
    換們, 略們 = 找(原)
    for ln, s in 略們:
        print(f'  略 {p}:{ln} {s[:100]}')
    if not 換們:
        return 0
    for _, _, 新, ln, 舊 in 換們:
        print(f'  {os.path.relpath(p, D)}:{ln}  {舊[:90]}  →  {新[:90]}')
    if 只列:
        return len(換們)
    新src = 原
    for 起, 迄, 新, _, _ in reversed(換們):
        新src = 新src[:起] + 新 + 新src[迄:]
    是根 = os.path.dirname(os.path.abspath(p)) == D
    行 = _import位(新src, 是根)
    nl = '\r\n' if '\r\n' in 原 else '\n'
    插 = 匯入行
    if 行 is None:
        層 = os.path.relpath(os.path.dirname(os.path.abspath(p)), D).count(os.sep) + 1
        行 = _import位(新src, True)
        if 行 is None or 行 < 0:
            print(f'  !! {p} 找不到 import 位置，不改')
            return 0
        插 = nl.join(['from pathlib import Path as _語法模組路', 'import sys as _語法模組sys', f'if str(_語法模組路(__file__).resolve().parents[{層}]) not in _語法模組sys.path:', f'    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[{層}]))   # 語法模組（題文正規）', 'import 題文正規  # noqa: E402  三十四任 12-19 T11：切句唯一入口'])
    if 行 >= 0:
        列 = 新src.splitlines(keepends=True)
        列.insert(行, 插 + nl)
        新src = ''.join(列)
    if 're.' not in 新src.replace('題文正規.', ''):
        print(f'  註 {p}：換完已沒有 re. 用處（import re 留著，人工看）')
    open(p, 'wb').write(新src.encode('utf-8'))
    return len(換們)

def _標準化(src):

    class T(ast.NodeTransformer):

        def visit_Call(s, n):
            s.generic_visit(n)
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr == '切句' and isinstance(f.value, ast.Name) and (f.value.id == '題文正規'):
                if any((k.arg == '模式' for k in n.keywords)) or (len(n.args) > 1 and (not (isinstance(n.args[1], ast.Constant) and n.args[1].value in 題文正規.切句模式))):
                    return n
                if len(n.args) == 1:
                    參 = [ast.Constant(題文正規.切句模式['舊']), ast.Call(ast.Attribute(n.args[0], 'strip', ast.Load()), [], [])]
                else:
                    參 = [ast.Constant(題文正規.切句模式[n.args[1].value]), n.args[0]] + n.args[2:]
                return ast.Call(ast.Attribute(ast.Name('re', ast.Load()), 'split', ast.Load()), 參, n.keywords)
            if _是resplit(n) and 模式of(n.args[0].value):
                n.args[0] = ast.Constant(題文正規.切句模式[模式of(n.args[0].value)])
            if _是resplit(n) and len(n.args) == 3:
                n.keywords = [ast.keyword('maxsplit', n.args[2])] + n.keywords
                n.args = n.args[:2]
            return n

        def visit_Import(s, n):
            return None if any((a.name == '題文正規' or a.asname == '_語法模組sys' for a in n.names)) else n

        def visit_ImportFrom(s, n):
            return None if any((a.asname == '_語法模組路' for a in n.names)) else n

        def visit_If(s, n):
            if '_語法模組sys' in ast.dump(n.test) or 'HERE.parent' in ast.unparse(n.test):
                return None
            s.generic_visit(n)
            return n
    return ast.dump(T().visit(ast.parse(src)))

def 驗(基準='HEAD'):
    根 = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=D, capture_output=True, text=True, encoding='utf-8').stdout.strip()
    名們 = subprocess.run(['git', '-c', 'core.quotepath=off', 'diff', '--name-only', 基準, '--', '.'], cwd=D, capture_output=True, text=True, encoding='utf-8').stdout.split()
    壞 = 0
    for 名 in 名們:
        if not 名.endswith('.py') or not os.path.exists(os.path.join(根, 名)):
            continue
        舊 = subprocess.run(['git', 'show', f'{基準}:{名}'], cwd=根, capture_output=True, encoding='utf-8').stdout
        if not 舊:
            continue
        新 = open(os.path.join(根, 名), encoding='utf-8').read()
        同 = _標準化(舊) == _標準化(新)
        print(f"結構 {('同' if 同 else '異')} {名}")
        壞 += not 同
    return 壞

def 比(參考, 模式):
    import importlib
    import json
    模, 名 = 參考.rsplit('.', 1)
    f = getattr(importlib.import_module(模), 名)
    題庫 = os.path.join(D, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl')
    qs = [json.loads(l)['question'] for l in open(題庫, encoding='utf-8') if l.strip()]
    總 = 異 = 0
    for q in qs:
        for x in (q, '  ' + q + ' \n', q.lower(), re.sub('\\s+', ' ', q), q.replace('. ', '.  ')):
            總 += 1
            if f(x) != 題文正規.切句(x, 模式):
                異 += 1
                if 異 <= 3:
                    print('  異', repr(x[:100]), f(x)[:3], 題文正規.切句(x, 模式)[:3])
    print(f'{參考} vs 切句(x, {模式!r})：{總 - 異}/{總} 相同')
    return 1 if 異 else 0

def 換共用(p, 只列):
    src = open(p, 'rb').read().decode('utf-8')
    樹 = ast.parse(src)
    偏 = _行偏(src)
    行們 = src.splitlines(keepends=True)
    位 = lambda ln, col: 偏[ln - 1] + len(行們[ln - 1].encode('utf-8')[:col].decode('utf-8'))
    別名 = {a.asname or a.name for n in ast.walk(樹) if isinstance(n, ast.Import) for a in n.names if a.name == '共用前處理'}
    if not 別名:
        return 0
    換們 = []
    for n in ast.walk(樹):
        if not isinstance(n, ast.Call) or n.keywords or len(n.args) != 1:
            continue
        f = n.func
        if isinstance(f, ast.Attribute) and f.attr == 'sentences' and isinstance(f.value, ast.Name) and (f.value.id in 別名):
            模 = '縮寫合併'
        elif isinstance(f, ast.Attribute) and f.attr == 'split' and isinstance(f.value, ast.Attribute) and (f.value.attr == 'SPLIT_RE') and isinstance(f.value.value, ast.Name) and (f.value.value.id in 別名):
            模 = '舊前瞻句首'
        else:
            continue
        新 = f'題文正規.切句({ast.get_source_segment(src, n.args[0])}, "{模}")'
        換們.append((位(n.lineno, n.col_offset), 位(n.end_lineno, n.end_col_offset), 新, n.lineno))
    if not 換們:
        return 0
    for _, _, 新, ln in sorted(換們):
        print(f'  {os.path.relpath(p, D)}:{ln}  →  {新[:90]}')
    if 只列:
        return len(換們)
    新src = src
    for 起, 迄, 新, _ in sorted(換們, reverse=True):
        新src = 新src[:起] + 新 + 新src[迄:]
    樹2 = ast.parse(新src)
    還用 = {n.id for n in ast.walk(樹2) if isinstance(n, ast.Name)} & 別名
    已有 = any((isinstance(n, ast.Import) and any((a.name == '題文正規' for a in n.names)) for n in 樹2.body))
    nl = '\r\n' if '\r\n' in src else '\n'
    列 = 新src.splitlines(keepends=True)
    for n in sorted((n for n in ast.walk(樹2) if isinstance(n, ast.Import) and len(n.names) == 1 and (n.names[0].name == '共用前處理')), key=lambda n: -n.lineno):
        縮 = re.match('\\s*', 列[n.lineno - 1]).group(0)
        if (n.names[0].asname or '共用前處理') not in 還用:
            列[n.lineno - 1] = 縮 + 匯入行 + nl
        elif not 已有 or n.col_offset > 0:
            列.insert(n.lineno, 縮 + 匯入行 + nl)
    open(p, 'wb').write(''.join(列).encode('utf-8'))
    return len(換們)

def main():
    動作 = sys.argv[1] if len(sys.argv) > 1 else '列'
    if 動作 == '驗':
        return 1 if 驗(sys.argv[2] if len(sys.argv) > 2 else 'HEAD') else 0
    if 動作 == '比':
        return 比(sys.argv[2], sys.argv[3])
    if 動作 in ('共用列', '共用換'):
        共 = sum((換共用(os.path.abspath(p), 動作 == '共用列') for p in sys.argv[2:]))
        print(f"{('會換' if 動作 == '共用列' else '換了')} {共} 處")
        return 0
    檔們 = sys.argv[2:] or [os.path.join(D, f) for f in sorted(os.listdir(D)) if f.endswith('.py')]
    共 = 0
    for p in 檔們:
        if os.path.basename(p) in 不換:
            continue
        共 += 換檔(os.path.abspath(p), 動作 != '換')
    print(f"{('會換' if 動作 != '換' else '換了')} {共} 處")
    return 0
if __name__ == '__main__':
    sys.exit(main())
