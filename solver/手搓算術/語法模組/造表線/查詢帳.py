# -*- coding: utf-8 -*-
import datetime as _dt
import functools
import json
import os
帳檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '查詢帳_WordNet.jsonl')
_帳 = None
_型 = {}

def _鍵(名, 參):
    return 名 + '\x1f' + json.dumps(參, ensure_ascii=False, sort_keys=True)

def _載():
    global _帳
    if _帳 is None:
        _帳 = {}
        if os.path.exists(帳檔):
            with open(帳檔, encoding='utf-8', errors='replace') as f:
                for l in f:
                    try:
                        d = json.loads(l)
                        _帳[_鍵(d['函'], d['參'])] = d['值']
                    except Exception:
                        continue
    return _帳

def _寫(名, 參, 值):
    行 = json.dumps({'函': 名, '參': 參, '值': 值, '時': _dt.datetime.now().strftime('%m-%d %H:%M')}, ensure_ascii=False) + '\n'
    try:
        _鎖追加().追加(帳檔, 行)
    except Exception:
        try:
            fd = os.open(帳檔, os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, 'O_BINARY', 0), 420)
            try:
                os.write(fd, 行.encode('utf-8'))
            finally:
                os.close(fd)
        except Exception:
            pass

def _鎖追加():
    import sys
    m = sys.modules.get('鎖追加')
    if m is None:
        import importlib.util
        p = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '團隊系統', '鎖追加.py'))
        spec = importlib.util.spec_from_file_location('鎖追加', p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        sys.modules['鎖追加'] = m
    return m
_有外部 = None

def _外部可用():
    global _有外部
    if _有外部 is None:
        try:
            from nltk.corpus import wordnet as wn
            _有外部 = bool(wn.synsets('dog'))
        except Exception:
            _有外部 = False
    return _有外部

def 記帳(名, 是元組=False):

    def 包(fn):

        @functools.wraps(fn)
        def 新(*a, **k):
            模式 = os.environ.get('查詢帳', '1')
            if 模式 == '0' or os.environ.get('造表線_WordNet', '1') == '0':
                return fn(*a, **k)
            參 = [list(a), k] if k else list(a)
            try:
                鍵 = _鍵(名, 參)
            except Exception:
                return fn(*a, **k)
            帳 = _載()
            if 鍵 in 帳:
                v = 帳[鍵]
                return tuple(v) if 是元組 and isinstance(v, list) else v
            v = fn(*a, **k)
            if not _外部可用():
                return v
            try:
                存 = list(v) if isinstance(v, tuple) else v
                json.dumps(存, ensure_ascii=False)
            except Exception:
                return v
            帳[鍵] = 存
            if 模式 != '讀':
                _寫(名, 參, 存)
            return v
        return 新
    return 包

def 看():
    import collections
    帳 = _載()
    c = collections.Counter((k.split('\x1f')[0] for k in 帳))
    print(f'{帳檔}：{len(帳)} 筆')
    for n, x in c.most_common():
        print(f'  {n}: {x}')
if __name__ == '__main__':
    看()
