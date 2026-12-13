# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
插件夾 = HERE / '插件'
_表 = None
壞檔 = {}

def 載入(重載=False):
    global _表
    if _表 is not None and (not 重載):
        return _表
    from .介面 import 積木
    表 = {}
    壞檔.clear()
    for f in sorted(插件夾.glob('*.py')):
        if f.name.startswith('_'):
            continue
        try:
            m = importlib.import_module(f'{__package__}.插件.{f.stem}')
            if 重載:
                m = importlib.reload(m)
            items = list(getattr(m, '積木們', None) or ([m.積木] if hasattr(m, '積木') and isinstance(m.積木, 積木) else []))
            if not items:
                raise ValueError('檔裡沒有 積木們／積木')
            for it in items:
                if not it.名:
                    raise ValueError('積木沒有名')
                if it.名 in 表:
                    raise ValueError(f'積木重名：{it.名}（已在 {表[it.名].__module__}）')
                it.來源檔 = f.name
                表[it.名] = it
        except Exception as e:
            壞檔[f.name] = f'{type(e).__name__}: {e}'
    _表 = 表
    return 表

def 取(names):
    表 = 載入()
    if list(names) == ['*']:
        if 壞檔:
            raise SystemExit(f'註冊表：有插件載入失敗 {壞檔}')
        return sorted(表.values(), key=lambda b: (b.層, b.名))
    缺 = [n for n in names if n not in 表]
    if 缺:
        raise SystemExit(f'註冊表：找不到積木 {缺}；現有 {sorted(表)}；載入失敗 {壞檔}')
    return sorted((表[n] for n in dict.fromkeys(names)), key=lambda b: (b.層, b.名))

def 指紋():
    import hashlib
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:16] for f in sorted(插件夾.glob('*.py'))}
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for b in 載入().values():
        print(f'{b.名}｜層 {b.層}｜舊開關 {b.舊開關}｜{type(b).__mro__[1].__name__}｜{b.擁有者}｜{b.來源檔}｜{b.說明}')
    for f, e in 壞檔.items():
        print(f'載入失敗 {f}：{e}')
