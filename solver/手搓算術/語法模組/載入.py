# -*- coding: utf-8 -*-
import importlib
import os
import re
import sys
from pathlib import Path
模 = Path(__file__).resolve().parent
團隊系統 = 模.parents[1] / '團隊系統'
if 團隊系統.is_dir() and str(團隊系統) not in sys.path:
    sys.path.append(str(團隊系統))
_記: dict = {}
_試過: dict = {}
_開過: dict = {}

def _聽(事, 料):
    if 事 == 'import' and 料 and re.search('[一-龥]', str(料[0])):
        _試過[str(料[0])] = 1
    elif 事 == 'open' and isinstance(料[0], str) and ('r' in str(料[1] or 'r')) and (not 料[0].endswith('.pyc')):
        _開過[料[0]] = 1
sys.addaudithook(_聽)

def 說(種: str, 名: str, 有: bool, 話: str):
    _記[種, 名] = (有, 話)

def 模組(名: str):
    try:
        m = importlib.import_module(名)
    except ImportError as e:
        _記['模組', 名] = (False, f'沒拿到（{e}）')
        return None
    _記['模組', 名] = (True, Path(getattr(m, '__file__', None) or 名).name)
    return m

def 參數(名: str, 預設):
    m = 模組('團隊參數')
    if m is None:
        _記['參數', 名] = (False, f'{預設}（沒拿到 團隊參數，用預設）')
        return 預設
    缺 = object()
    try:
        v = m.get(名, 缺)
    except (OSError, ValueError) as e:
        _記['參數', 名] = (False, f'{預設}（團隊參數 讀不了：{type(e).__name__}，用預設）')
        return 預設
    _記['參數', 名] = (True, f'{v}（團隊參數）') if v is not 缺 else (False, f'{預設}（團隊參數 裡沒有這一個，用預設）')
    return 預設 if v is 缺 else v
_讀過表: dict = {}

def 表(相對: str):
    if 相對 not in _讀過表:
        import json
        _讀過表[相對] = json.loads((模 / 相對).read_text(encoding='utf-8'))
    return _讀過表[相對]

def 檔(*路徑):
    for p in 路徑:
        q = 模 / p
        if q.exists():
            _記['檔', str(路徑[0])] = (True, q.name)
            return q
    _記['檔', str(路徑[0])] = (False, '沒拿到，找過 ' + '、'.join(map(str, 路徑)))
    return None

def 本機夾(名: str) -> Path:
    根 = 模.parents[2] if len(模.parents) > 2 else 模
    夾 = (根.with_name('Agent共用_本機資料') if 根.name == 'Agent共用' else 模 / '知識庫') / 名
    try:
        夾.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        說('檔', str(夾), False, f'開不了資料夾：{e}')
    return 夾

def 情況() -> list:
    return [f'{種} {名}＝{話}' for (種, 名), (_, 話) in _記.items()] + [f'沒載到 {n}（自己載的，沒走 載入.py）' for n in _試過 if n not in sys.modules and ('模組', n) not in _記] + [f'沒載到 檔 {p}（自己開的，沒走 載入.py）' for p in _開過 if re.search('[一-龥]', p) and (not os.path.exists(p))]

def 沒拿到() -> list:
    return [f'{種} {名}＝{話}' for (種, 名), (有, 話) in _記.items() if not 有] + [x for x in 情況() if x.startswith('沒載到')]
