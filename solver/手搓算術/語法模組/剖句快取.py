# -*- coding: utf-8 -*-
from __future__ import annotations
import atexit
import hashlib
import os
import sqlite3
import threading
from collections import OrderedDict
import 引擎請求開關 as _請求
import 載入
上限 = int(os.environ.get('剖句快取筆', '4000') or 4000)
預設檔 = '__internal__/剖句.sqlite'
磁碟上限 = 3 * 10 ** 9
_快: 'OrderedDict[tuple, object]' = OrderedDict()
_身分: dict = {}
_統 = {'中': 0, '磁中': 0, '未中': 0, '略過': 0, '寫': 0}
_原 = []
_庫 = {}
_待寫: list = []
_鎖 = threading.Lock()

def 開() -> bool:
    return str(_請求.取('剖句快取', '1')) != '0'

def 磁碟開() -> bool:
    return str(_請求.取('剖句磁碟', '1')) != '0'

def _管線版本(nlp):
    k = id(nlp)
    名們 = tuple(nlp.pipe_names)
    v = _身分.get(k)
    if v is None or v[1] != 名們:
        import spacy
        m = getattr(nlp, 'meta', {}) or {}
        try:
            cfg = nlp.config.to_str()
        except Exception:
            cfg = ''
        s = '\n'.join([spacy.__version__, str(m.get('lang')), str(m.get('name')), str(m.get('version')), ','.join(名們), cfg])
        v = (hashlib.sha1(s.encode('utf-8')).hexdigest()[:16], 名們)
        _身分[k] = v
    return v[0]

def _連():
    if '連' in _庫 or _庫.get('壞'):
        return _庫.get('連')
    try:
        p = os.environ.get('剖句快取檔') or 載入.參數('剖句快取檔', 預設檔)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        c = sqlite3.connect(p, timeout=10, check_same_thread=False, isolation_level=None)
        c.execute('PRAGMA journal_mode=WAL')
        c.execute('PRAGMA synchronous=NORMAL')
        c.execute('CREATE TABLE IF NOT EXISTS 剖 (鍵 TEXT PRIMARY KEY, 版 TEXT, 值 BLOB)')
        _庫['連'] = c
        return c
    except Exception:
        _庫['壞'] = True
        return None

def _磁鍵(版, text):
    return hashlib.sha1((版 + '\x00' + text).encode('utf-8')).hexdigest()

def _磁讀(nlp, 版, text):
    c = _連()
    if c is None:
        return None
    try:
        with _鎖:
            row = c.execute('SELECT 值 FROM 剖 WHERE 鍵=?', (_磁鍵(版, text),)).fetchone()
        if row is None:
            return None
        from spacy.tokens import Doc
        d = Doc(nlp.vocab).from_bytes(row[0])
        return d if d.text == text else None
    except Exception:
        return None

def 存():
    if not _待寫:
        return
    c = _連()
    if c is None or c.execute('PRAGMA page_count').fetchone()[0] * c.execute('PRAGMA page_size').fetchone()[0] > 磁碟上限:
        _待寫.clear()
        return
    try:
        with _鎖:
            批 = list(_待寫)
            _待寫.clear()
            c.execute('BEGIN')
            c.executemany('INSERT OR IGNORE INTO 剖 (鍵, 版, 值) VALUES (?,?,?)', 批)
            c.execute('COMMIT')
        _統['寫'] += len(批)
    except Exception:
        try:
            c.execute('ROLLBACK')
        except Exception:
            pass

def 裝():
    if _原:
        return
    try:
        from spacy.language import Language
    except Exception:
        return
    原 = Language.__call__
    _原.append(原)

    def __call__(self, text, *a, **k):
        if a or k or (not isinstance(text, str)) or (not 開()):
            _統['略過'] += 1
            return 原(self, text, *a, **k)
        版 = _管線版本(self)
        鍵 = (id(self), 版, text)
        d = _快.get(鍵)
        if d is not None:
            _快.move_to_end(鍵)
            _統['中'] += 1
            return d
        磁 = 磁碟開()
        d = _磁讀(self, 版, text) if 磁 else None
        if d is not None:
            _統['磁中'] += 1
        else:
            d = 原(self, text)
            _統['未中'] += 1
            if 磁:
                try:
                    _待寫.append((_磁鍵(版, text), 版, d.to_bytes()))
                except Exception:
                    pass
                if len(_待寫) >= 64:
                    存()
        _快[鍵] = d
        if len(_快) > 上限:
            _快.popitem(last=False)
        return d
    __call__.__wrapped__ = 原
    Language.__call__ = __call__
    atexit.register(存)

def 統計():
    return dict(_統, 筆=len(_快))

def 清():
    _快.clear()
    for k in _統:
        _統[k] = 0
