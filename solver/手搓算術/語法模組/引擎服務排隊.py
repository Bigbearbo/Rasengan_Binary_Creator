# -*- coding: utf-8 -*-
import hashlib
import heapq
import itertools
import os
import sys
import threading
from concurrent.futures import ProcessPoolExecutor, TimeoutError as 期限到
from concurrent.futures.process import BrokenProcessPool
from contextlib import contextmanager
from pathlib import Path
from time import monotonic
import 引擎規則資料 as 資料

class 工作者中斷(RuntimeError):
    pass

class 單題逾時(工作者中斷):
    pass
單題逾時預設秒 = 90
換新驗證秒 = 900
_限時入口 = ('/solve', '/er')

def 單題逾時秒():
    try:
        根 = str(Path(__file__).resolve().parents[2] / '團隊系統')
        if 根 not in sys.path:
            sys.path.append(根)
        import 團隊參數
        秒 = 團隊參數.get('引擎服務_單題逾時秒', 單題逾時預設秒)
        return float(秒) if 秒 and 秒 > 0 else None
    except Exception:
        return 單題逾時預設秒

def 砍池(池):
    for 程 in list((getattr(池, '_processes', None) or {}).values()):
        try:
            程.kill()
        except Exception:
            pass
    try:
        池.shutdown(wait=False, cancel_futures=True)
    except TypeError:
        池.shutdown()
_擴工下限 = 1700
_收工下限 = 1300
_後端 = None

def _後端啟動(庫路, 程式版, 建服務):
    global _後端
    _後端 = 建服務(Path(庫路), 程式版)

def _後端處理(路, 參):
    if 路 == '/validate':
        with 資料.用(資料.建版(*參)):
            _後端.版本們.檢查()
        return None
    開始 = monotonic()
    結果 = _後端.處理(路, 參)
    return (結果, monotonic() - 開始)

class 優先門:

    def __init__(self):
        self._條 = threading.Condition()
        self._佔 = False
        self._等 = []
        self._號 = itertools.count()

    def acquire(self, 插隊=False):
        鍵 = (0 if 插隊 else 1, next(self._號))
        with self._條:
            heapq.heappush(self._等, 鍵)
            try:
                while self._佔 or self._等[0] != 鍵:
                    self._條.wait()
            except BaseException:
                self._等.remove(鍵)
                heapq.heapify(self._等)
                self._條.notify_all()
                raise
            heapq.heappop(self._等)
            self._佔 = True

    def release(self):
        with self._條:
            self._佔 = False
            self._條.notify_all()

    @contextmanager
    def 進(self, 插隊=False):
        self.acquire(插隊)
        try:
            yield
        finally:
            self.release()

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, *_):
        self.release()

class 工作者:

    def __init__(self, 池):
        self.池 = 池
        self.門 = 優先門()
        self.排隊 = 0
        self.佔用 = 0
        self.健康 = True
        self.接單 = True
        self.末次用 = monotonic()

    def 叫(self, 路, 參, 限秒=None):
        try:
            return self.池.submit(_後端處理, 路, 參).result(timeout=限秒)
        except 期限到 as e:
            self.健康 = False
            砍池(self.池)
            raise 單題逾時(f'單題超過 {限秒:g} 秒沒回（逾時）') from e
        except BrokenProcessPool as e:
            self.健康 = False
            raise 工作者中斷('指定工作者已中斷') from e

class 分派:

    def __init__(self, 庫, 程式版, 池們, *, 添工=None, 擴工隊長=3, 閒秒=600, 取時=monotonic, 換池=None, 限秒=單題逾時秒):
        self.庫 = 庫
        self.程式版 = 程式版
        self.工們 = [工作者(池) for 池 in 池們]
        self.計鎖 = threading.Lock()
        self.版鎖 = threading.Lock()
        self.等秒 = 0.0
        self.解秒 = 0.0
        self.題數 = 0
        self.批次 = {}
        self.添工 = 添工
        self.擴工隊長 = 擴工隊長
        self.閒秒 = 閒秒
        self.取時 = 取時
        self.下次擴工 = 0.0
        self.換池 = 換池 if 換池 is not None else 添工
        self.限秒 = 限秒 if callable(限秒) else lambda: 限秒
        self.換新數 = 0
        self.逾時數 = 0
        if 添工 is not None and len(self.工們) != 1:
            raise ValueError('彈性雙工須從單工作者開始')

    def 狀態(self):
        with self.計鎖:
            return {'code': self.程式版, 'rules': self.庫.預設, 'pid': os.getpid(), 'solved': self.題數, 'queued': sum((w.排隊 for w in self.工們)), 'active': sum((w.佔用 for w in self.工們)), 'queue_seconds': self.等秒, 'mean_solve_seconds': self.解秒 / self.題數 if self.題數 else 0.0, 'workers': len(self.工們), 'healthy_workers': sum((w.健康 for w in self.工們)), 'draining_workers': sum((not w.接單 for w in self.工們)), 'timeouts': self.逾時數, 'worker_replacements': self.換新數, 'batch_affinity': True}

    def 驗規則(self):
        列 = 資料.現用().封存列()
        with self.計鎖:
            工們 = [工 for 工 in self.工們 if 工.接單]
        for 工 in 工們:
            with 工.門:
                工.叫('/validate', 列)

    def 調節(self, 取記憶體):
        if self.添工 is None:
            return
        with self.版鎖:
            現在 = self.取時()
            可用MB = 取記憶體()
            with self.計鎖:
                主 = self.工們[0]
                副 = self.工們[1] if len(self.工們) == 2 else None
                if 副 is not None:
                    空 = not (副.排隊 or 副.佔用)
                    if 可用MB < _收工下限 or not 副.健康 or (空 and 現在 - 副.末次用 >= self.閒秒):
                        副.接單 = False
                    if 副.接單 or not 空:
                        return
                    self.工們.pop()
                elif not (主.健康 and 主.排隊 >= self.擴工隊長 and (可用MB >= _擴工下限) and (現在 >= self.下次擴工)):
                    return
            if 副 is not None:
                副.池.shutdown()
                return
            self.下次擴工 = 現在 + 30
            池 = None
            try:
                池 = self.添工()
                新 = 工作者(池)
                新.叫('/validate', self.庫.取(self.庫.預設).封存列())
            except Exception as e:
                if 池 is not None:
                    池.shutdown()
                print(f'引擎服務第二工作者未接單：{type(e).__name__}', file=sys.stderr, flush=True)
                return
            if 取記憶體() < _收工下限:
                池.shutdown()
                return
            新.末次用 = self.取時()
            with self.計鎖:
                self.工們.append(新)

    @contextmanager
    def 監看(self, 取記憶體, 間隔=1):
        if self.添工 is None:
            yield
            return
        停 = threading.Event()

        def 看():
            while not 停.wait(間隔):
                self.調節(取記憶體)
        緒 = threading.Thread(target=看, name='引擎工作者監看')
        緒.start()
        try:
            yield
        finally:
            停.set()
            緒.join()
            self.調節(lambda: 0)

    def _補工(self, 工):
        if 工.健康 or self.換池 is None:
            return 工.健康
        砍池(工.池)
        池 = None
        try:
            池 = self.換池()
            暫 = 工作者(池)
            暫.叫('/validate', self.庫.取(self.庫.預設).封存列(), 換新驗證秒)
        except Exception as e:
            if 池 is not None:
                砍池(池)
            print(f'引擎服務換新工作者失敗：{type(e).__name__}: {e}', file=sys.stderr, flush=True)
            return False
        with self.計鎖:
            工.池 = 池
            工.健康 = True
            self.換新數 += 1
        print('引擎服務：不健康的工作者已原地換新', file=sys.stderr, flush=True)
        return True

    def _選工(self, 批, 版):
        if 批 in self.批次:
            舊版, 工 = self.批次[批]
            if 舊版 != 版:
                raise ValueError('同一批次不可更換規則版')
            if not 工.健康 and self.換池 is None or not 工.接單:
                raise 工作者中斷('指定工作者已中斷或停止接單')
            return 工
        if 批 is not None and self.添工 is None:
            編號 = int.from_bytes(hashlib.sha256(批.encode('ascii')).digest()[:8], 'big')
            工 = self.工們[編號 % len(self.工們)]
            if not 工.健康 and self.換池 is None:
                raise 工作者中斷('指定工作者已中斷')
        elif 批 is not None:
            工 = self.工們[0]
            if not 工.健康 and self.換池 is None:
                raise 工作者中斷('指定工作者已中斷')
        else:
            活 = [w for w in self.工們 if w.健康 and w.接單]
            if not 活 and self.換池 is not None:
                活 = [w for w in self.工們 if w.接單]
            if not 活:
                raise 工作者中斷('沒有可用的工作者')
            工 = min(活, key=lambda w: w.排隊 + w.佔用)
        if 批 is not None:
            if len(self.批次) >= 16384:
                raise 工作者中斷('批次登記已滿，需更新服務')
            self.批次[批] = (版, 工)
        return 工

    def 處理(self, 路, 參, 批=None):
        if 路 == '/status':
            return self.狀態()
        if 路 == '/publish':
            if 'cards' in 參 and (not isinstance(參['cards'], str)):
                raise ValueError('cards 須為文字')
            with self.版鎖:
                版 = self.庫.發布(參['phrases'], 參['corrections'], 參['previous'], 參.get('cards'))
            return {'code': self.程式版, 'rules': 版}
        if 路 not in ('/solve', '/er', '/learn'):
            raise ValueError('沒有這個入口')
        if 批 is not None and (not 批 or len(批) > 80 or (not 批.isascii()) or (not 批.isprintable())):
            raise ValueError('批次識別不合法')
        if 批 is not None and 'rules' not in 參:
            raise ValueError('批次必須鎖定規則版')
        一題 = dict(參)
        插隊 = 一題.pop('插隊', False)
        if type(插隊) is not bool:
            raise ValueError('插隊 須為布林值')
        一題.setdefault('rules', self.庫.預設)
        入隊 = monotonic()
        with self.計鎖:
            工 = self._選工(批, 一題['rules'])
            工.排隊 += 1
        with 工.門.進(插隊):
            with self.計鎖:
                工.排隊 -= 1
                工.佔用 += 1
                self.等秒 += monotonic() - 入隊
            try:
                if not 工.健康:
                    self._補工(工)
                if not 工.健康:
                    raise 工作者中斷('指定工作者已中斷')
                限 = self.限秒() if 路 in _限時入口 else None
                try:
                    回, 秒 = 工.叫(路, 一題, 限)
                except 單題逾時 as e:
                    with self.計鎖:
                        self.逾時數 += 1
                    print(f"引擎服務：{e}；題首 {str(一題.get('question'))[:60]!r}", file=sys.stderr, flush=True)
                    換好 = self._補工(工)
                    if 路 != '/solve':
                        raise
                    return {'code': self.程式版, 'rules': 一題['rules'], 'solve_seconds': 限, 'timeout': True, 'worker_replaced': 換好, 'result': {'欄': '拒', '答': None, '逾時': True, '過程': [], '拒因': f'逾時：單題超過 {限:g} 秒（' + ('服務已換新工作者）' if 換好 else '換新工作者失敗，下一題會再試）')}}
                except 工作者中斷:
                    self._補工(工)
                    raise
                if (回['code'], 回['rules']) != (self.程式版, 一題['rules']):
                    with self.計鎖:
                        工.健康 = False
                    raise 工作者中斷('工作者回條版本不符')
                with self.計鎖:
                    self.題數 += 1
                    self.解秒 += 秒
                return 回
            finally:
                with self.計鎖:
                    工.佔用 -= 1
                    工.末次用 = self.取時()

def 工作者數(要求, 可用MB):
    return 2 if 要求 == 2 and 可用MB >= 2524 else 1

def 可用記憶體MB():
    if os.name == 'nt':
        from 引擎服務守護 import 可用MB
        return 可用MB()
    try:
        return os.sysconf('SC_AVPHYS_PAGES') * os.sysconf('SC_PAGE_SIZE') // 2 ** 20
    except (AttributeError, OSError, ValueError):
        return 0

def 程序池(庫路, 程式版, 建服務):
    return ProcessPoolExecutor(max_workers=1, initializer=_後端啟動, initargs=(庫路, 程式版, 建服務))
