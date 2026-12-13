# -*- coding: utf-8 -*-
import importlib.util
import os
import sys
_團隊 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '團隊系統', '鎖追加.py'))

def _模():
    m = sys.modules.get('鎖追加')
    if m is None and os.path.exists(_團隊):
        spec = importlib.util.spec_from_file_location('鎖追加', _團隊)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        sys.modules['鎖追加'] = m
    return m

def 追加(路徑, 行):
    m = None
    try:
        m = _模()
    except Exception:
        m = None
    if m is not None:
        return m.追加(路徑, 行)
    文 = ''.join((str(x).rstrip('\r\n') + '\n' for x in 行)) if isinstance(行, (list, tuple)) else str(行).rstrip('\r\n') + '\n'
    fd = os.open(str(路徑), os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, 'O_BINARY', 0), 420)
    try:
        os.write(fd, 文.encode('utf-8'))
    finally:
        os.close(fd)
