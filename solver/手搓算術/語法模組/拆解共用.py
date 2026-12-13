# -*- coding: utf-8 -*-
import os
import sys
from pathlib import Path
_HERE = Path(__file__).resolve().parent
_八快 = {}
_強制 = [False]

def _取(鍵):
    try:
        import 引擎請求開關 as _請求
        return _請求.取(鍵)
    except Exception:
        return os.environ.get(鍵)

def 開():
    if '--不要拆解層' in sys.argv:
        return False
    if '--要拆解層' in sys.argv:
        return True
    v = _取('拆解層')
    return v is None or v == '' or str(v) in ('1', 'True', 'true')

def 步開(名):
    if _強制[0]:
        return True
    if not 開():
        return False
    v = _取(f'拆解層_{名}')
    return str(v) not in ('0', 'False', 'false')
