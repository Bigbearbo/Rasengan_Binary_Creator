# -*- coding: utf-8 -*-
import importlib.util
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 核心
from 核心 import INCONSISTENT, INSUFFICIENT, UNSUPPORTED, Refusal

def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
units = _load('語法模組_單位', HERE / '單位' / '模組.py')
fmt = _load('語法模組_輸出格式', HERE / '輸出格式' / '模組.py')
comparison = _load('語法模組_比較', HERE / '比較' / '模組.py')
transfer = _load('語法模組_移轉', HERE / '移轉' / '模組.py').create(comparison.solve)
partwhole = _load('語法模組_部分與整體', HERE / '部分與整體' / '模組.py').create(comparison.solve)
rates = _load('語法模組_速率', HERE / '速率' / '模組.py').create(units, comparison)
VERSION = 'v0-20261125+comparison-v1+transfer-v1+partwhole-v1+linear-v1+rate-udg-v2'
