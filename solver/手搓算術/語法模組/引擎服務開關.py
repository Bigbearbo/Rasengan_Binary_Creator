# -*- coding: utf-8 -*-
import json
import os
import subprocess
from pathlib import Path
相對目錄 = '宣告/引擎服務開關'
目錄 = Path(__file__).resolve().parent / 相對目錄

def _不重複(項目):
    結果 = {}
    for 名, 註 in 項目:
        if 名 in 結果:
            raise ValueError(f'重複開關：{名}')
        結果[名] = 註
    return 結果

def _讀檔(夾):
    根, 版 = (os.environ.get('鎖版根'), os.environ.get('鎖版跑'))
    if 根 and 版 and 夾.is_relative_to(根):
        相對 = 夾.relative_to(根).as_posix()
        命令 = ['git', '-C', 根]
        隱藏 = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
        names = subprocess.check_output([*命令, 'ls-tree', '-z', '--name-only', f'{版}:{相對}'], creationflags=隱藏)
        for 名 in sorted(names.decode('utf-8').split('\x00')):
            if 名.endswith('.json'):
                文 = subprocess.check_output([*命令, 'show', f'{版}:{相對}/{名}'], creationflags=隱藏)
                yield (夾 / 名, 文.decode('utf-8'))
        return
    for 檔 in sorted(夾.glob('*.json')):
        yield (檔, 檔.read_text(encoding='utf-8'))

def 讀開關註解(夾=目錄):
    內容 = {}
    for 檔, 文 in _讀檔(夾):
        try:
            項目 = json.loads(文, object_pairs_hook=_不重複)
            if not isinstance(項目, dict):
                raise ValueError('須為開關名稱到註解的物件')
            for 名, 註 in 項目.items():
                if not 名 or '\x00' in 名 or any((c.isspace() for c in 名)) or ('=' in 名) or (not isinstance(註, str)):
                    raise ValueError(f'開關名稱或註解格式有誤：{名!r}')
                if 名 in 內容:
                    raise ValueError(f'重複開關：{名}')
                內容[名] = 註
        except ValueError as exc:
            raise ValueError(f'{檔.name}：{exc}') from exc
    if not 內容:
        raise ValueError(f'服務開關白名單為空：{夾}')
    return 內容
