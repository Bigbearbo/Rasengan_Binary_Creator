# -*- coding: utf-8 -*-
import importlib.util
import os
import sys
_檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '造表線', '查詢帳.py')
_m = sys.modules.get('查詢帳')
if _m is None or not hasattr(_m, '記帳'):
    _spec = importlib.util.spec_from_file_location('查詢帳', _檔)
    _m = importlib.util.module_from_spec(_spec)
    sys.modules['查詢帳'] = _m
    _spec.loader.exec_module(_m)
記帳 = _m.記帳
