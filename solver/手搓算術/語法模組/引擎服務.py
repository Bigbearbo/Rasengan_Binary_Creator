# -*- coding: utf-8 -*-
import argparse
import hmac
import json
import os
import re
import secrets
import sys
import tempfile
import threading
from collections import OrderedDict
from contextlib import ExitStack, contextmanager
from copy import deepcopy
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from time import perf_counter
from urllib.request import Request, urlopen
import 引擎規則資料 as 資料
from 引擎等價快取 import 服務題
from 引擎服務開關 import 讀開關註解
上限 = 4 * 1024 * 1024
_版字元 = frozenset('0123456789abcdef')
開關白名單 = frozenset(讀開關註解())

def _換檔(路徑, 值):
    with tempfile.NamedTemporaryFile(dir=路徑.parent, delete=False) as out:
        name = Path(out.name)
        try:
            out.write(json.dumps(值, ensure_ascii=False).encode('utf-8'))
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            out.close()
            name.unlink()
            raise
    try:
        os.replace(name, 路徑)
    finally:
        name.unlink(missing_ok=True)

@contextmanager
def _服務鎖(檔):
    with 檔.open('a+b') as lock:
        lock.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as e:
            raise RuntimeError('這個連線檔已有服務在跑') from e
        yield

class 版本庫:

    def __init__(self, 目錄, 程式版, 檢查):
        self.目錄 = Path(目錄) / 程式版
        self.目錄.mkdir(parents=True, exist_ok=True)
        self.指標 = self.目錄 / '預設.json'
        self.檢查 = 檢查
        self.熱版 = OrderedDict()
        self.預設 = json.loads(self.指標.read_text(encoding='utf-8')) if self.指標.exists() else None

    def 發布(self, 說法文, 訂正文, 預期, 句型文=None):
        if 預期 != self.預設:
            raise ValueError('預設版已改，請先檢查目前版')
        if 句型文 is None and 預期 is not None:
            句型文 = self.取(預期).句型文
        版 = 資料.建版(說法文, 訂正文, 句型文)
        with 資料.用(版):
            self.檢查()
        檔 = self.目錄 / f'{版.版號}.json'
        if 檔.exists():
            self.取(版.版號)
        else:
            _換檔(檔, 版.封存列())
        _換檔(self.指標, 版.版號)
        self.預設 = 版.版號
        self._留(版)
        return 版.版號

    def _留(self, 版):
        self.熱版[版.版號] = 版
        self.熱版.move_to_end(版.版號)
        if len(self.熱版) > 3:
            self.熱版.popitem(last=False)

    def 取(self, 版號):
        if not isinstance(版號, str) or len(版號) != 64 or set(版號) - _版字元:
            raise ValueError('版號格式錯誤')
        if 版號 in self.熱版:
            self.熱版.move_to_end(版號)
            return self.熱版[版號]
        檔 = self.目錄 / f'{版號}.json'
        if not 檔.is_file():
            raise ValueError('找不到這個規則版')
        列 = json.loads(檔.read_text(encoding='utf-8'))
        if not isinstance(列, list) or len(列) not in (2, 3) or (not all((isinstance(s, str) for s in 列))):
            raise ValueError('規則版內容格式錯誤')
        版 = 資料.建版(*列)
        if 版.版號 != 版號:
            raise ValueError('規則版指紋不符')
        self._留(版)
        return 版

def _開關(選項):
    實用 = []
    for 名, 值 in 選項.items():
        if 名 not in 開關白名單 or type(值) is not bool:
            raise ValueError(f'不支援開關 {名}')
        if 名 == '語言服務_開':
            import 語言客戶
            語言客戶.裝雙臂()
        if 名.startswith('--'):
            if 值:
                實用.append(名)
        else:
            實用.append(f'{名}={int(值)}')
    return [*實用, '引擎後備秒=0']

class 服務:
    _快取筆數 = 128
    _快取單筆上限 = 32 * 1024

    def __init__(self, 解, 版本們, 程式版, 讀=None, *, 參數版=lambda: (), 學=None):
        self.解 = 解
        self.讀 = 讀
        self.學 = 學
        self.版本們 = 版本們
        self.程式版 = 程式版
        self.題數 = 0
        self._已解 = OrderedDict()
        self._已解算式 = OrderedDict()
        self._參數版 = 參數版

    def 處理(self, 路, 參):
        if 路 == '/status':
            return {'code': self.程式版, 'rules': self.版本們.預設, 'pid': os.getpid(), 'solved': self.題數}
        if 路 == '/er':
            if self.讀 is None:
                raise ValueError('沒有這個入口')
            題 = 參['question']
            if not isinstance(題, str) or not 題.strip() or len(題) > 20000:
                raise ValueError('題文須為 1–20000 字')
            選擇 = 參.get('rules', self.版本們.預設)
            with 資料.用(self.版本們.取(選擇)):
                結果 = self.讀(題, bool(參.get('rescue')))
            self.題數 += 1
            return {'code': self.程式版, 'rules': 選擇, 'result': 結果}
        if 路 == '/learn':
            if self.學 is None:
                raise ValueError('沒有這個入口')
            題, 行 = (參['question'], 參['correction'])
            if not isinstance(題, str) or not 題.strip() or len(題) > 20000:
                raise ValueError('題文須為 1–20000 字')
            if not isinstance(行, str) or not 行.strip() or len(行) > 2000:
                raise ValueError('correction 須為 1–2000 字')
            範圍 = 參.get('check', ['外池', 'train', 'GPT'])
            if not isinstance(範圍, list) or not set(範圍) <= {'外池', 'train', 'GPT'}:
                raise ValueError('check 須為 外池／train／GPT 的清單')
            結果 = self.學(題, 參.get('answer'), 行, str(參.get('source') or '模型:服務learn')[:80], 範圍, bool(參.get('trigger_only', True)))
            self.題數 += 1
            return {'code': self.程式版, 'rules': 參.get('rules', self.版本們.預設), 'result': 結果}
        if 路 == '/publish':
            if 'cards' in 參 and (not isinstance(參['cards'], str)):
                raise ValueError('cards 須為文字')
            return {'code': self.程式版, 'rules': self.版本們.發布(參['phrases'], 參['corrections'], 參['previous'], 參.get('cards'))}
        if 路 != '/solve':
            raise ValueError('沒有這個入口')
        題 = 參['question']
        if not isinstance(題, str) or not 題.strip() or len(題) > 20000:
            raise ValueError('題文須為 1–20000 字')
        選項 = 參.get('options', {})
        if not isinstance(選項, dict):
            raise ValueError('options 須為物件')
        用快取 = 參.get('cache', False)
        if type(用快取) is not bool:
            raise ValueError('cache 須為布林值')
        開關 = _開關(選項)
        選擇 = 參.get('rules', self.版本們.預設)
        版 = self.版本們.取(選擇)
        參數 = self._參數版() if 用快取 else None
        鍵 = (self.程式版, 選擇, tuple(開關), 參數, 題)
        命中 = 參數 is not None and 鍵 in self._已解
        解秒 = 0.0
        等價 = None
        if 命中:
            self._已解.move_to_end(鍵)
            結果 = deepcopy(self._已解[鍵])
        else:
            with 資料.用(版), 服務題(self._已解算式, 鍵[:-1] if 參數 is not None else None, 題, self._快取筆數) as 當題:
                起 = perf_counter()
                結果 = self.解(題, 開關=開關)
                解秒 = perf_counter() - 起
            可存 = 參數 is not None and self._參數版() == 參數
            if 可存 and 當題 is not None:
                等價 = 當題.採用(結果)
            if 可存 and 結果.get('欄') == '主' and (結果.get('答') is not None):
                大小 = len(json.dumps((鍵, 結果), ensure_ascii=False, default=str).encode('utf-8'))
                if 大小 <= self._快取單筆上限:
                    self._已解[鍵] = deepcopy(結果)
                    if len(self._已解) > self._快取筆數:
                        self._已解.popitem(last=False)
        self.題數 += 1
        回 = {'code': self.程式版, 'rules': 選擇, 'result': 結果, 'solve_seconds': 解秒, 'cache_hit': 命中 or 等價 is not None}
        if 等價 is not None:
            回.update(cache_kind='equivalent', cache_equivalence=等價)
        elif 命中:
            回['cache_kind'] = 'exact'
        return 回

class 本機HTTP(HTTPServer):
    request_queue_size = 128

    def get_request(self):
        連線, 位址 = super().get_request()
        連線.settimeout(5)
        return (連線, 位址)

class 並行HTTP(ThreadingMixIn, 本機HTTP):

    def __init__(self, *a, **kw):
        self.連線額 = threading.BoundedSemaphore(self.request_queue_size)
        super().__init__(*a, **kw)

    def process_request(self, request, address):
        if not self.連線額.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, address)
        except BaseException:
            self.連線額.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.連線額.release()

def 建出口(處理, 密碼, port, *, 批次=False):
    from 引擎服務排隊 import 工作者中斷

    class 接收(BaseHTTPRequestHandler):

        def log_message(self, *_):
            pass

        def 回覆(self, status, 值):
            data = json.dumps(值, ensure_ascii=False, default=str).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            授權 = self.headers.get('Authorization', '').encode('utf-8')
            if not hmac.compare_digest(授權, f'Bearer {密碼}'.encode('ascii')):
                self.回覆(HTTPStatus.UNAUTHORIZED, {'error': '授權不符'})
                return
            if self.path == '/stop':
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                self.回覆(HTTPStatus.OK, {'status': 'stopping'})
                return
            try:
                長 = int(self.headers.get('Content-Length', '0'))
                if not 0 < 長 <= 上限:
                    raise ValueError('請求長度不符')
                參 = json.loads(self.rfile.read(長))
                if not isinstance(參, dict):
                    raise ValueError('請求須為物件')
                if 批次:
                    結果 = 處理(self.path, 參, self.headers.get('X-Engine-Batch'))
                else:
                    結果 = 處理(self.path, 參)
            except 工作者中斷 as e:
                self.回覆(HTTPStatus.SERVICE_UNAVAILABLE, {'error': str(e)})
            except (KeyError, ValueError, re.error) as e:
                self.回覆(HTTPStatus.BAD_REQUEST, {'error': str(e)})
            except Exception as e:
                print(f'引擎服務錯誤：{type(e).__name__}: {e}', file=sys.stderr, flush=True)
                self.回覆(HTTPStatus.INTERNAL_SERVER_ERROR, {'error': '引擎服務失敗'})
            else:
                self.回覆(HTTPStatus.OK, 結果)
    型 = 並行HTTP if 批次 else 本機HTTP
    return 型(('127.0.0.1', port), 接收)

def 呼叫(連線檔, 路, 值, timeout=180):
    設 = json.loads(Path(連線檔).read_text(encoding='utf-8'))
    if type(設['port']) is not int or not 1 <= 設['port'] <= 65535:
        raise ValueError('連線檔 port 錯誤')
    headers = {'Content-Type': 'application/json', 'Authorization': f"Bearer {設['token']}"}
    if 路 in ('/solve', '/er') and 'rules' in 值 and ('batch' in 設):
        headers['X-Engine-Batch'] = 設['batch']
    req = Request(f"http://127.0.0.1:{設['port']}{路}", data=json.dumps(值, ensure_ascii=False).encode('utf-8'), headers=headers)
    with urlopen(req, timeout=timeout) as res:
        return json.load(res)

def _原料(階梯):
    raw = {key: (階梯 / name).read_text(encoding='utf-8-sig') for key, name in (('phrases', 資料.說法), ('corrections', 資料.訂正))}
    try:
        raw['cards'] = (階梯 / 資料.句型).read_text(encoding='utf-8-sig')
    except FileNotFoundError:
        raw['cards'] = ''
    return raw

def 驗規則():
    import 英文讀解
    import 句型卡
    from 工具 import 句型改寫
    from 英文樣板_A1四十五 import 序改
    英文讀解._說表全()
    句型卡.上線卡們()
    for row in 資料.逐列(資料.訂正):
        if row.get('狀態') != '自學':
            continue
        required = {'詞': ('id', '左', '右英'), '句型': ('id', '左句型', '右句型')}
        for col in required.get(row.get('層'), ()):
            if not isinstance(row.get(col), str) or not row[col].strip():
                raise ValueError(f'生效訂正缺少 {col}')
        if row.get('層') == '句型':
            import 引擎請求開關 as 請求開關
            放寬 = {'多句': bool(row.get('多句')) or str(請求開關.取('訂正多句右邊', '1')) != '0', '問句': bool(row.get('問句')) or str(請求開關.取('訂正問句改寫', '1')) != '0'}
            _, 缺 = 句型改寫.編譯(row['左句型'], row['右句型'], 放寬)
            if 缺:
                raise ValueError(f"{row['id']} 句型不合法：{缺}")
    for _, pat, *_ in 序改() or ():
        re.compile(pat)

def 建解題後端(庫路, 程式版):
    import 引擎
    庫 = 版本庫(庫路, 程式版, 驗規則)

    def 解(題文, 開關):
        return 引擎.解(題文, 開關=開關, 取讀解=True)

    def 讀(題文, 搶救):
        import 英文讀解 as ER
        with 引擎._開關(_開關({})):
            r = ER.解(題文)
            out = {'r': r, '錯因': ER.錯因分類(r.get('過程') or [], 題文)}
            if 搶救 and r.get('status') != 'ok':
                r2 = ER.搶救(題文)
                out['r2'] = r2
                out['錯因2'] = ER.錯因分類(r2['過程'], 題文) if r2 else []
        return out

    def 學(題文, 答, 行, 來源, 範圍=('外池', 'train', 'GPT'), 只觸發=True):
        工具夾 = str(Path(__file__).resolve().parent / '工具')
        if 工具夾 not in sys.path:
            sys.path.insert(0, 工具夾)
        import 訂正吸收 as 吸
        with open(吸.CAND, 'a', encoding='utf-8'):
            pass
        吸._快['mtime'] = None
        訂 = 吸.解析(行)
        if not 訂:
            return {'行': ['❓ 不是訂正行（訂正: X = Y／訂正: A … => …）'], '生效': False}
        with 引擎._開關(_開關({})):
            return 吸.學並檢測(題文, 答, 訂, 來源=來源, 範圍=tuple(範圍), 只觸發=只觸發)
    參數檔 = Path(__file__).resolve().parents[3] / '團隊參數.json'

    def 參數版():
        try:
            狀態 = 參數檔.stat()
            return (狀態.st_mtime_ns, 狀態.st_size)
        except OSError:
            return None
    return 服務(解, 庫, 程式版, 讀, 參數版=參數版, 學=學)

def _啟動(args):
    from 引擎服務排隊 import 分派, 可用記憶體MB, 工作者數, 程序池
    from 引擎服務 import 建解題後端
    根 = Path(__file__).resolve().parent
    sys.path.insert(0, str(根.parent.parent / '團隊系統'))
    from 排程守門 import 直跑守門
    彈性 = args.工作者 is None
    工數 = 1 if 彈性 else 工作者數(args.工作者, 可用記憶體MB())
    if not 彈性 and 工數 < args.工作者:
        print('引擎服務：可用記憶體不足，啟動單工作者', flush=True)
    預留MB = 1500 if 彈性 else 900 + 600 * (工數 - 1)
    直跑守門('引擎服務', '常駐解題', mb=預留MB, 分=7 * 24 * 60, 不等=True, 優先='高')
    sys.argv = sys.argv[:1]
    密碼 = secrets.token_hex(32)

    def 新池():
        return 程序池(args.版本庫, args.程式版, 建解題後端)
    with ExitStack() as resources:
        池們 = [resources.enter_context(新池()) for _ in range(工數)]
        庫 = 版本庫(args.版本庫, args.程式版, None)
        路由 = 分派(庫, args.程式版, 池們, 添工=新池 if 彈性 else None, 換池=新池)
        庫.檢查 = 路由.驗規則
        if 庫.預設 is None:
            raw = _原料(根 / '英文階梯')
            庫.發布(raw['phrases'], raw['corrections'], None, raw['cards'])
        else:
            with 資料.用(庫.取(庫.預設)):
                庫.檢查()
        resources.enter_context(路由.監看(可用記憶體MB))
        server = resources.enter_context(建出口(路由.處理, 密碼, args.port, 批次=True))
        _換檔(args.連線檔, {'port': server.server_port, 'token': 密碼})
        try:
            server.serve_forever()
        finally:
            args.連線檔.unlink(missing_ok=True)

def 主():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    run = sub.add_parser('啟動')
    run.add_argument('--程式版', required=True, help='這個工作者的凍結來源識別')
    run.add_argument('--版本庫', required=True, type=Path)
    run.add_argument('--port', type=int, default=0)
    用工 = run.add_mutually_exclusive_group()
    用工.add_argument('--工作者', type=int, choices=(1, 2), help='停用彈性調節，指定工作者數')
    用工.add_argument('--彈性雙工', action='store_true', help='先開一工，按佇列與記憶體增減（預設）')
    run.add_argument('--連線檔', required=True, type=Path)
    for cmd in ('狀態', '發布', '解', '停止'):
        p = sub.add_parser(cmd)
        p.add_argument('--連線檔', required=True, type=Path)
        if cmd == '發布':
            p.add_argument('--規則目錄', required=True, type=Path)
            p.add_argument('--前版', required=True)
        if cmd == '解':
            p.add_argument('題')
            p.add_argument('--規則版')
    args = parser.parse_args()
    if args.command == '啟動':
        if len(args.程式版) != 40 or set(args.程式版) - _版字元:
            parser.error('--程式版 須為 Git 來源識別')
        args.連線檔.parent.mkdir(parents=True, exist_ok=True)
        with _服務鎖(args.連線檔.with_suffix('.lock')):
            _啟動(args)
    else:
        path, body = ('/status', {})
        if args.command == '停止':
            path = '/stop'
        if args.command == '發布':
            path, body = ('/publish', dict(_原料(args.規則目錄), previous=args.前版))
        if args.command == '解':
            path, body = ('/solve', {'question': args.題})
            if args.規則版:
                body['rules'] = args.規則版
        print(json.dumps(呼叫(args.連線檔, path, body), ensure_ascii=False))
if __name__ == '__main__':
    主()
