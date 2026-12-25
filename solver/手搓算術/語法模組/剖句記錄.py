# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import importlib.abc
import importlib.util
import json
import os
import sqlite3
import sys
import threading
import time
from pathlib import Path
import 引擎請求開關 as _請求
import 分檔
import 載入
預設夾 = 載入.本機夾('spaCy查詢紀錄')
上限 = int(os.environ.get('spaCy查詢紀錄筆', '200000') or 200000)
_見: set = set()
_庫: dict = {}
_統 = {'記': 0, '重': 0, '錯': 0}
_鎖 = threading.Lock()
_已裝: list = []

def 開() -> bool:
    return str(_請求.取('spaCy查詢記錄', '1')) != '0'

def 檔() -> Path:
    return Path(os.environ.get('spaCy查詢紀錄檔') or 分檔.寫到哪(預設夾, '.sqlite', 100))

def _連():
    if '連' in _庫 or _庫.get('壞'):
        return _庫.get('連')
    try:
        p = 檔()
        p.parent.mkdir(parents=True, exist_ok=True)
        c = sqlite3.connect(str(p), timeout=10, check_same_thread=False, isolation_level=None)
        c.execute('PRAGMA journal_mode=WAL')
        c.execute('PRAGMA synchronous=NORMAL')
        c.execute('CREATE TABLE IF NOT EXISTS 查 (雜湊 TEXT PRIMARY KEY, 句 TEXT, 模型 TEXT, 詞 TEXT, 時 TEXT)')
        _庫['連'] = c
        _庫['寫'] = 0
        return c
    except Exception:
        _庫['壞'] = True
        return None

def 雜湊(text: str) -> str:
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:20]

def 記(doc, 模型=None):
    try:
        if not 開():
            return
        text = doc.text
        if not isinstance(text, str) or not text.strip():
            return
        h = 雜湊(text)
        if h in _見:
            _統['重'] += 1
            return
        _見.add(h)
        詞 = [[t.text, t.lemma_, t.pos_, t.dep_, int(t.head.i)] for t in doc]
        c = _連()
        if c is None:
            return
        with _鎖:
            cur = c.execute('INSERT OR IGNORE INTO 查 (雜湊, 句, 模型, 詞, 時) VALUES (?,?,?,?,?)', (h, text, 模型 or 'en_core_web_sm', json.dumps(詞, ensure_ascii=False), time.strftime('%Y-%m-%d %H:%M:%S')))
            if cur.rowcount:
                _統['記'] += 1
                _庫['寫'] += 1
                if _庫['寫'] % 1000 == 0:
                    n = c.execute('SELECT COUNT(*) FROM 查').fetchone()[0]
                    if n > 上限:
                        c.execute('DELETE FROM 查 WHERE rowid IN (SELECT rowid FROM 查 ORDER BY rowid LIMIT ?)', (n - 上限,))
            else:
                _統['重'] += 1
    except Exception:
        _統['錯'] += 1

def _模型名(nlp):
    try:
        m = getattr(nlp, 'meta', None) or {}
        return f"{m.get('lang', '')}_{m.get('name', '')} {m.get('version', '')}".strip()
    except Exception:
        return None

def _掛Language(mod):
    L = getattr(mod, 'Language', None)
    if L is None or getattr(L.__call__, '_剖句記錄', False):
        return
    原call, 原pipe = (L.__call__, L.pipe)

    def __call__(self, text, *a, **k):
        d = 原call(self, text, *a, **k)
        if isinstance(text, str):
            記(d, _模型名(self))
        return d

    def pipe(self, texts, *a, **k):
        名 = _模型名(self)
        for d in 原pipe(self, texts, *a, **k):
            記(d if not isinstance(d, tuple) else d[0], 名)
            yield d
    __call__.__wrapped__ = 原call
    pipe.__wrapped__ = 原pipe
    __call__._剖句記錄 = pipe._剖句記錄 = True
    L.__call__ = __call__
    L.pipe = pipe

def _掛替身(mod):
    D = getattr(mod, 'Doc', None)
    if D is None or getattr(D.__init__, '_剖句記錄', False):
        return
    原 = D.__init__

    def __init__(self, 純, *a, **k):
        原(self, 純, *a, **k)
        記(self, 'en_core_web_sm')
    __init__.__wrapped__ = 原
    __init__._剖句記錄 = True
    D.__init__ = __init__
_目標 = {'spacy.language': _掛Language, '語言替身': _掛替身}

class _載後掛(importlib.abc.MetaPathFinder):

    def find_spec(self, name, path=None, target=None):
        if name not in _目標:
            return None
        for f in sys.meta_path:
            if f is self:
                continue
            fs = getattr(f, 'find_spec', None)
            spec = fs(name, path, target) if fs else None
            if spec is not None and spec.loader is not None and hasattr(spec.loader, 'exec_module'):
                原exec = spec.loader.exec_module

                def exec_module(module, _原=原exec, _名=name):
                    _原(module)
                    try:
                        _目標[_名](module)
                    except Exception:
                        pass
                spec.loader.exec_module = exec_module
                return spec
        return None

def 裝():
    if _已裝:
        return
    _已裝.append(True)
    for 名, 掛 in _目標.items():
        m = sys.modules.get(名)
        if m is not None:
            try:
                掛(m)
            except Exception:
                pass
    sys.meta_path.insert(0, _載後掛())

def 統計():
    return dict(_統, 本程序已見=len(_見), 檔=str(檔()))
