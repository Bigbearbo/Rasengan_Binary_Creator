# -*- coding: utf-8 -*-
import ast
import collections as C
import json
import math
import os
import re
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
共用 = json.loads(Path(__file__).with_name('共用零件.json').read_text(encoding='utf-8'))['零件']
_夾 = ('', '概念', '基本')
_舊 = re.compile('^(?:測試|試作|草稿|讀錯)|_舊版|備份')

def 函式們(根: Path) -> dict:
    出 = {}
    for 夾 in _夾:
        for p in sorted((根 / 夾).glob('*.py')):
            if _舊.search(p.name):
                continue
            try:
                樹 = ast.parse(p.read_text(encoding='utf-8'))
            except (SyntaxError, UnicodeDecodeError):
                continue
            for x in 樹.body:
                if isinstance(x, ast.FunctionDef):
                    說 = ast.get_docstring(x) or ''
                    身 = x.body[1:] if 說 else x.body
                    出[f'{夾}/{p.name}'.lstrip('/'), x.name] = (x.lineno, 說, ast.dump(ast.Module(身, [])), (x.end_lineno or x.lineno) - x.lineno + 1, len(x.args.args) - len(x.args.defaults))
    return 出

def 誰在叫(根: Path) -> C.Counter:
    數 = C.Counter()
    for 夾 in _夾:
        for p in (根 / 夾).glob('*.py'):
            if _舊.search(p.name):
                continue
            文 = p.read_text(encoding='utf-8', errors='ignore')
            叫 = {(a.split('.')[-1], b) for a, b in re.findall('([\\w.]+)\\.([\\w]+)\\s*\\(', 文)}
            for a, b in re.findall('(?m)^\\s*from ([\\w.]+) import ([^\\n(#]+)', 文):
                叫 |= {(a.split('.')[-1], n.split(' as ')[0].strip()) for n in b.split(',')}
            數.update({x for x in 叫 if x[0] != p.stem})
    return 數

def _字組(文: str) -> set:
    文 = re.sub('[（(][^（）()]*(?:視窗|總指揮|電腦Codex|使用者)[^（）()]*[）)]', '', 文)
    文 = re.sub('[A-Za-z][^一-龥]{12,}', ' ', 文)
    return {段[i:i + 2] for 段 in re.findall('[一-龥]+', 文) for i in range(len(段) - 1)}

def 像誰(名: str, 說: str, 全: dict, 叫: C.Counter, 不要=frozenset(), 幾=3) -> list:
    組 = {k: _字組(k[1].strip('_') + ' ' + v[1].split('\n')[0]) for k, v in 全.items()}
    見 = C.Counter((g for s in 組.values() for g in s))
    重 = lambda g: math.log(1 + len(組) / (1 + 見[g]))
    我 = _字組(名.strip('_') + ' ' + 說.split('\n')[0])
    if not 我:
        return []
    出 = []
    for k, s in 組.items():
        if k in 不要 or not (合 := (我 & s)) or len(合) < 2:
            continue
        分 = sum(map(重, 合)) / math.sqrt(sum(map(重, 我)) * sum(map(重, s)))
        出.append((round(分, 2), *k, 全[k][1].split('\n')[0][:70], 叫[Path(k[0]).stem, k[1]]))
    return sorted(出, key=lambda x: (-x[0], -x[4]))[:幾]

def _載(根: Path, 檔: str):
    import importlib
    if str(根) not in sys.path:
        sys.path.insert(0, str(根))
    os.chdir(根)
    return importlib.import_module(檔[:-3].replace('/', '.'))

def 做一樣的(根: Path, 檔: str, 名: str, 件) -> str:
    行, 說, 體, 幾行, 幾個 = 件
    if 幾個 != 1 or 幾行 > 14 or re.search("'(?:open|write|write_text|unlink|system|run|Popen|remove)'", 體):
        return ''
    try:
        f = getattr(_載(根, 檔), 名)
    except Exception:
        return ''
    for 共, d in 共用.items():
        對 = 0
        for 吃, 吐 in d['例'].items():
            try:
                對 += f(吃) == 吐
            except Exception:
                break
        if 對 == len(d['例']) or (對 >= 0.75 * len(d['例']) and 對 >= sum((a != b for a, b in d['例'].items()))):
            return 共 + ('' if 對 == len(d['例']) else f"（{len(d['例'])} 個例子只有 {對} 個一樣，你這份可能漏了）")
    return ''

def 比(根: Path, 舊: Path) -> list:
    新, 前 = (函式們(根), 函式們(舊))
    前體 = {v[2] for v in 前.values()}
    多 = {k: v for k, v in 新.items() if k not in 前 and v[2] not in 前體}
    叫 = 誰在叫(舊) if 多 else C.Counter()
    return [(k[0], v[0], k[1], '' if f'{Path(k[0]).stem}.{k[1]}' in 共用 else 做一樣的(根, *k, v), [x for x in 像誰(k[1], v[1], 前, 叫) if x[0] >= 0.33]) for k, v in 多.items()]

def 印(們: list) -> None:
    有 = [x for x in 們 if x[3] or x[4]]
    if not 們:
        return
    print(f'\n[現成的] 你新寫 {len(們)} 支，{len(有)} 支可能已經有了（只提醒；能用就叫它，差一點就去改它、加一個例子，別抄一份）')
    for 檔, 行, 名, 同, 像 in 有:
        print(f'  - {檔} L{行} {名}' + (f'｜★ 跟共用的 {同} 做一樣的事' if 同 else ''))
        for 分, 檔二, 名二, 說, 幾 in 像:
            print(f'      像 {Path(檔二).stem}.{名二}（{幾} 個檔在叫）：{說}')

def 份(根: Path) -> dict:
    全, 出 = (函式們(根), {})
    for 共, d in 共用.items():
        出[共] = [k for k, v in 全.items() if k[1] in d['別名'] and f'{Path(k[0]).stem}.{k[1]}' != 共]
    return 出

def 主(a: list) -> int:
    if a[:1] == ['問'] and len(a) > 1:
        全 = 函式們(MOD)
        像的 = 像誰('', ' '.join(a[1:]), 全, 誰在叫(MOD), 幾=8)
        if not 像的:
            print('沒有說明像的。要用中文說它做什麼（例：全部減掉說過的那一半），貼英文題目找不到。')
        for x in 像的:
            print(f'{x[0]}  {Path(x[1]).stem}.{x[2]}（{x[4]} 個檔在叫）：{x[3]}')
        return 0
    if a[:1] == ['份']:
        for 共, 們 in 份(MOD).items():
            print(f"{共}：還有 {len(們)} 個檔自己寫一份\u3000{'、'.join((Path(k[0]).stem for k in 們[:12]))}")
        return 0
    if a[:1] == ['比'] and len(a) > 1:
        印(比(MOD, Path(a[1]).resolve()))
        return 0
    print(__doc__)
    return 2
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(主(sys.argv[1:]))
