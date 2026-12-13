# -*- coding: utf-8 -*-
from __future__ import annotations
import base64
import json
import os
import secrets
import sys
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 語言客戶 as 客
_鎖 = threading.Lock()
import 語言替身 as 替
_計 = {'剖': 0, '剖批': 0, '詞網': 0, '版': 0, '剖純': 0, '剖純輕中': 0}
_管線 = {}
_wn = {}
_最後 = [time.time()]
_待 = {'剖': [], '詞': [], '純': []}
_待鎖 = threading.Lock()

def 刷():
    with _待鎖:
        剖, 詞, 純 = (_待['剖'], _待['詞'], _待['純'])
        _待['剖'], _待['詞'], _待['純'] = ([], [], [])
    客.寫庫('INSERT OR IGNORE INTO 剖輕 (鍵, 版, 值) VALUES (?,?,?)', 剖)
    客.寫庫('INSERT OR IGNORE INTO 詞 (鍵, 簽, 值) VALUES (?,?,?)', 詞)
    客.寫庫(f'INSERT OR IGNORE INTO {客.純表} (鍵, 版, 值) VALUES (?,?,?)', 純)

def _放(類, 列):
    with _待鎖:
        _待[類].extend(列)
        滿 = sum((len(v) for v in _待.values())) >= 500
    if 滿:
        刷()

def 記憶體MB():
    if os.name != 'nt':
        return None
    import ctypes
    from ctypes import wintypes

    class PMC(ctypes.Structure):
        _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in ('PeakWorkingSetSize', 'WorkingSetSize', 'a', 'b', 'c', 'd', 'PagefileUsage', 'e')]
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = wintypes.HANDLE
    ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    c = PMC()
    c.cb = ctypes.sizeof(c)
    ctypes.windll.psapi.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(c), c.cb)
    return round(c.WorkingSetSize / 2 ** 20)

def _管線取(設):
    名 = 設['名']
    kw = {k: tuple(v) for k, v in (設.get('kw') or {}).items()}
    if 名 != 客.模型名 or not set(kw) <= {'disable', 'exclude'}:
        raise ValueError(f'不支援的管線 {設}')
    鍵 = tuple(sorted(kw.items()))
    x = _管線.get(鍵)
    if x is None:
        import spacy
        import 剖句快取
        nlp = spacy.load(名, **{k: list(v) for k, v in kw.items()})
        版 = 剖句快取._管線版本(nlp)
        簽 = 客.剖簽(名, kw.get('disable', ()), kw.get('exclude', ()))
        客.寫庫('INSERT OR REPLACE INTO 簽版 (簽, 版) VALUES (?,?)', [(簽, 版)])
        x = _管線[鍵] = (nlp, 版)
    return x

def _詞網():
    if 'wn' not in _wn:
        from nltk.corpus import wordnet as wn
        from nltk.corpus.reader.wordnet import WordNetCorpusReader as _R
        原 = _R.map_wn
        _R.map_wn = lambda self, version='wordnet': None
        try:
            wn.ensure_loaded()
        finally:
            _R.map_wn = 原
        _wn['wn'] = wn
        _wn['簽'] = 客.詞網簽()
    return (_wn['wn'], _wn['簽'])

def 處理(路, 參):
    _最後[0] = time.time()
    if 路 == '/狀態':
        return {'pid': os.getpid(), '記憶體MB': 記憶體MB(), '計': dict(_計), '載': [list(k) for k in _管線] + (['wn'] if _wn else [])}
    with _鎖:
        if 路 == '/版':
            _計['版'] += 1
            return {'版': _管線取(參['設'])[1]}
        if 路 == '/剖':
            nlp, 版 = _管線取(參['設'])
            文們 = list(參['文們'])
            _計['剖'] += len(文們)
            _計['剖批'] += 1
            值, 列 = ([], [])
            for t in 文們:
                b = 客.壓(nlp(t))
                值.append(base64.b64encode(b).decode('ascii'))
                列.append((客.剖鍵(版, t), 版, b))
            _放('剖', 列)
            return {'版': 版, '值': 值}
        if 路 == '/剖純':
            nlp, 版 = _管線取(參['設'])
            文們 = list(參['文們'])
            _計['剖純'] += len(文們)
            值, 列, 列輕 = ([], [], [])
            for t in 文們:
                鍵 = 客.剖鍵(版, t)
                row = 客._查一('SELECT 值 FROM 剖輕 WHERE 鍵=?', (鍵,))
                d = None
                if row:
                    try:
                        from spacy.tokens import Doc
                        d = Doc(nlp.vocab).from_bytes(zlib.decompress(row[0]))
                        d = d if d.text == t else None
                    except Exception:
                        d = None
                if d is None:
                    d = nlp(t)
                    列輕.append((鍵, 版, 客.壓(d)))
                else:
                    _計['剖純輕中'] += 1
                b = 替.壓純(替.轉純(d))
                值.append(base64.b64encode(b).decode('ascii'))
                列.append((鍵, 版, b))
            _放('剖', 列輕)
            _放('純', 列)
            return {'版': 版, '值': 值}
        if 路 == '/詞網':
            wn, 簽 = _詞網()
            if 參.get('簽') != 簽:
                return {'簽': 簽, '值': []}
            值, 列 = ([], [])
            for 呼 in 參['呼們']:
                _計['詞網'] += 1
                v = json.dumps(客.執行(wn, 呼), ensure_ascii=False, separators=(',', ':'))
                文 = json.dumps(呼, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
                值.append(v)
                列.append((客.詞鍵(簽, 文), 簽, v))
            _放('詞', 列)
            return {'簽': 簽, '值': 值}
    raise KeyError(路)

def 服務(閒置分=30.0):
    import ctypes
    k = ctypes.windll.kernel32 if os.name == 'nt' else None
    if k:
        k.CreateMutexW.restype = ctypes.c_void_p
        k.CreateEventW.restype = ctypes.c_void_p
        k.SetEvent.argtypes = k.ResetEvent.argtypes = [ctypes.c_void_p]
        鎖柄 = k.CreateMutexW(None, False, 'Local\\語言服務單例')
        if ctypes.GetLastError() == 183:
            print('語言服務已在跑，這份退出', flush=True)
            return
        事件 = k.CreateEventW(None, True, False, 客.就緒事件名)
        k.ResetEvent(事件)
    t0 = time.time()
    _管線取({'名': 客.模型名, 'kw': {}})
    _詞網()
    print(f"{time.strftime('%m-%d %H:%M:%S')} 載入完成 {time.time() - t0:.1f} 秒，記憶體 {記憶體MB()} MB", flush=True)
    權杖 = secrets.token_hex(16)

    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def setup(self):
            super().setup()
            import socket
            self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

        def log_message(self, *_):
            pass

        def _回(self, status, 值):
            b = json.dumps(值, ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_POST(self):
            n = int(self.headers.get('Content-Length') or 0)
            raw = self.rfile.read(n)
            if self.headers.get('X-Token') != 權杖:
                return self._回(403, {'錯': '權杖'})
            try:
                from urllib.parse import unquote
                路 = unquote(self.path)
                參 = json.loads(raw.decode('utf-8') or '{}')
                if 路 == '/關':
                    self._回(200, {'關': True})
                    threading.Thread(target=srv.shutdown, daemon=True).start()
                    return
                self._回(200, 處理(路, 參))
            except Exception as e:
                self._回(500, {'錯': f'{type(e).__name__}: {e}'})
    srv = ThreadingHTTPServer(('127.0.0.1', 0), H)
    srv.daemon_threads = True
    客.根.mkdir(parents=True, exist_ok=True)
    tmp = 客.連線檔.with_suffix('.tmp')
    tmp.write_text(json.dumps({'port': srv.server_port, 'token': 權杖, 'pid': os.getpid(), '開': time.strftime('%m-%d %H:%M:%S')}), encoding='utf-8')
    os.replace(tmp, 客.連線檔)
    if k:
        k.SetEvent(事件)
    停 = threading.Event()

    def 看閒置():
        while not 停.wait(60):
            if time.time() - _最後[0] > 閒置分 * 60:
                print(f"{time.strftime('%m-%d %H:%M:%S')} 閒置 {閒置分} 分，關", flush=True)
                srv.shutdown()
                return

    def 寫手():
        while not 停.wait(1):
            刷()
    threading.Thread(target=看閒置, daemon=True).start()
    threading.Thread(target=寫手, daemon=True).start()
    print(f"{time.strftime('%m-%d %H:%M:%S')} 服務 127.0.0.1:{srv.server_port} pid {os.getpid()}", flush=True)
    try:
        srv.serve_forever()
    finally:
        停.set()
        刷()
        if k:
            k.ResetEvent(事件)
        try:
            if json.loads(客.連線檔.read_text(encoding='utf-8')).get('pid') == os.getpid():
                客.連線檔.unlink()
        except Exception:
            pass
        print(f"{time.strftime('%m-%d %H:%M:%S')} 關；計 {_計}", flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['狀態']:
        print(json.dumps(客._送('/狀態', {}), ensure_ascii=False))
    elif a[:1] == ['關']:
        print(json.dumps(客._送('/關', {}), ensure_ascii=False))
    else:
        服務(float(a[a.index('--閒置分') + 1]) if '--閒置分' in a else 30.0)
