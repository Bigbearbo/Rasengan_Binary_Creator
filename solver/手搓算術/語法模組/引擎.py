# -*- coding: utf-8 -*-
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '團隊系統'))
try:
    import 無窗
except Exception:
    pass
try:
    import 結果庫 as _結果庫早
except Exception:
    pass
import collections
import contextlib
import hashlib
import json
import os
import 引擎請求開關 as _請求
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
倉鼠詞層 = HERE.parent.parent / '倉鼠' / '詞層'
團隊 = HERE.parent.parent / '團隊系統'
for _p in (HERE, HERE / '英文階梯', HERE / '資訊句', HERE / '讀題整合研究', 倉鼠詞層):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.environ.setdefault('英文讀解', '1')
if os.environ.get('語言服務_開') == '1':
    import 語言客戶 as _語客
    _語客.裝()
import 規則事件 as _規事
路名們 = ('英文讀解', '倉鼠雙算', '程式讀題', '混合入口')
主答序 = ('英文讀解', '程式讀題', '混合入口')
缺量前綴 = '【缺量：'
_順序說明 = '（引擎線第一任 12-03 實測，各路單獨跑）開發半 556：英文讀解 答 212／對 212／錯 0；程式讀題 答 102／對 87／錯 15；\n混合入口（不叫模型）同程式讀題。兩路都答的 79 題有 15 題答案不同，15 題全是英文讀解對 → 英文讀解先答（6 種排列：英文讀解先 對 235／錯 0，\n程式讀題或混合入口先 對 220／錯 15）。英文讀解拒的「通報題」裡程式讀題答了 9 題全對 → 程式讀題、混合入口排在通報欄前面。\n倉鼠雙算只核對、不另出答案：開發半「讀解與倉鼠不同」20 題全是【捨去餘數】（卡不帶捨去，VM 給捨去前的商），讀解全對 → 不擋，捨去後同值算一致。'

def _開(名):
    if _請求.有旗(f'--不要引擎{名}'):
        return False
    if 名 in ('程式讀題', '混合入口'):
        return str(_請求.取('後備讀法', '0')) in ('1', 'True', 'true')
    return True

@contextlib.contextmanager
def _開關(開關):
    選項, 舊開關 = ({}, [])
    for x in 開關 or ():
        k, 分隔, v = x.partition('=')
        if 分隔 and k in _請求.環境鍵:
            選項[k] = v
        elif x in _請求.旗標鍵:
            選項[x] = True
        else:
            舊開關.append(x)
    with _請求.用(選項), _舊開關(舊開關):
        yield

@contextlib.contextmanager
def _舊開關(開關):
    if not 開關:
        yield
        return
    環 = [x for x in 開關 if '=' in x and (not x.startswith('--'))]
    原環 = {k: os.environ.get(k) for k in (x.split('=', 1)[0] for x in 環)}
    原argv = list(sys.argv)
    for x in 環:
        k, v = x.split('=', 1)
        os.environ[k] = v
    sys.argv = 原argv + [x for x in 開關 if x not in 環]
    try:
        yield
    finally:
        sys.argv = 原argv
        for k, v in 原環.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

def _分數(v):
    if v is None:
        return None
    try:
        return Fraction(str(v).replace(',', '').strip())
    except (ValueError, ZeroDivisionError):
        return None

def _方位答(r, 步):
    if r.get('status') != 'ok' or not isinstance(r.get('value'), str):
        return False
    try:
        import 空間模擬
    except Exception:
        return False
    return r['value'] in 空間模擬.方位詞表 and any(('概念觸發·整題解：空間模擬' in str(x) for x in 步))
_標記式 = re.compile('【([^】]+)】')

def 標記們(行們):
    out = []
    for x in 行們 or ():
        for m in _標記式.finditer(str(x)):
            t = '【' + m.group(1).split(' ')[0] + '】'
            if t not in out:
                out.append(t)
    return out

def _收思考標記(r, 前長):
    if r.get('路') != '思考迴圈' or os.environ.get('思考迴圈_標記收', '1') in ('0', 'false', 'False'):
        return
    標 = r.setdefault('標記', [])
    標 += [t for t in 標記們((r.get('步驟') or [])[前長:]) if t.startswith('【未用') and t not in 標]

def _空(路, 因):
    return {'路': 路, '判': '拒', '答': None, '通報答': None, '步驟': [], '標記': [], '拒因': 因}
_模 = {}

def _ER():
    if 'ER' not in _模:
        import 英文讀解 as ER
        _模['ER'] = ER
    return _模['ER']

def _訂正吸收():
    if '訂' not in _模:
        工 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '工具')
        if 工 not in sys.path:
            sys.path.append(工)
        import 訂正吸收 as 訂
        _模['訂'] = 訂
    return _模['訂']

def _記測試(r, 判定, q):
    if r.get('欄') == '通報' and any((str(s).startswith('【測試中規則】') for s in r.get('步驟') or ())):
        with contextlib.suppress(Exception):
            _訂正吸收().記測試帳(r['步驟'], 判定, q, 來源='引擎')

def 路_英文讀解(q):
    ER = _ER()
    if not ER.開():
        return _空('英文讀解', '英文讀解關（--不要英文讀解／團隊參數 英文讀解_開）')
    r = ER.解(q)
    ok = r.get('status') == 'ok'
    通 = r.get('通報答') if not ok else None
    步 = list(r.get('過程') or [])
    if not ok and 通 is not None:
        步 = list(r.get('通報過程') or 步)
    if not ok and 通 is None and (r.get('時刻') is None):
        try:
            測 = _訂正吸收().測試中試解(q, ER.解)
        except Exception:
            測 = None
        if 測:
            通, 步 = (測['答'], 測['過程'])
    return {'路': '英文讀解', '判': '答' if ok else '拒', '答': (_分數(r.get('value')) if ok else None) if not _方位答(r, 步) else r['value'], '通報答': _分數(通), '步驟': 步, '標記': 標記們(步), '拒因': '' if ok else str(r.get('拒因', '')), '推測': bool(r.get('推測')), '_原': r}

def 路_倉鼠雙算(q, 讀解原=None):
    if 'RH' not in _模:
        import 讀解轉倉鼠 as RH
        _模['RH'] = RH
    RH = _模['RH']
    x = RH.跑(q, 讀解原)
    if x.get('判') != 'ANS' and str(x.get('因', '')) == '讀解沒有資訊句卡' and 讀解原 and (os.environ.get('倉鼠雙算_轉卡', '1') != '0'):
        try:
            import sys as _s9
            _倉 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '倉鼠', '詞層'))
            if _倉 not in _s9.path:
                _s9.path.append(_倉)
            import 讀法轉卡 as _RC
            y = _RC.轉(q, 讀解原)
            if y.get('判') == 'ANS' and y.get('行') and (_分數(y.get('值')) == _分數(讀解原.get('value'))):
                x = dict(y, 通報=list(y.get('通報') or []), 因='')
        except Exception:
            pass
    ok = x.get('判') == 'ANS'
    標 = list(x.get('通報') or [])
    步 = []
    if x.get('行'):
        步 = ['倉鼠卡：' + ' '.join(x['行'])]
    if ok:
        步.append(f"倉鼠雙算：VM＝參考＝{x['值']}，和英文讀解同值" + ('；' + ''.join(標) if 標 else ''))
    else:
        步.append(f"倉鼠雙算沒核對到：{x.get('因', '')}")
    return {'路': '倉鼠雙算', '判': '答' if ok else '拒', '答': _分數(x.get('值')) if ok else None, '通報答': None, '步驟': 步, '標記': 標, '拒因': '' if ok else str(x.get('因', '')), '不同': str(x.get('因', '')).startswith('讀解與倉鼠不同'), '鼠值': x.get('鼠值')}

def _安靜匯入(名):
    with contextlib.redirect_stdout(sys.stderr):
        return __import__(名)

def 路_程式讀題(q):
    if 'K' not in _模:
        _模['K'] = _安靜匯入('考v2_程式讀題')
    K = _模['K']
    with _請求.用({'英文讀解': '0'}):
        r = K.主線(q)
    ok = r.get('status') == 'ok'
    步 = [f"程式讀題（{r.get('路由', '')}）"] + [f'  {x}' for x in r.get('lines') or []] + list(r.get('過程') or [])
    因 = '' if ok else '；'.join((str(x) for x in (r.get('路由'), r.get('逐句多路拒因'), r.get('守門') or '') if x))
    return {'路': '程式讀題', '判': '答' if ok else '拒', '答': _分數(r.get('value')) if ok else None, '通報答': None, '步驟': 步, '標記': 標記們(步), '拒因': 因, '路由': r.get('路由')}

def _空呼叫(*_a, **_k):
    return ''

def 路_混合入口(q):
    if 'H' not in _模:
        _模['H'] = _安靜匯入('混合入口')
    H = _模['H']
    try:
        with contextlib.redirect_stdout(sys.stderr):
            h = H.入口({'原文': q, '題號': None}, 題目=q, 呼叫=_空呼叫)
    except Exception as e:
        return _空('混合入口', f'例外 {type(e).__name__}: {str(e)[:80]}')
    f = h.get('final') or {}
    ok = f.get('status') == 'ok'
    步 = [f"混合入口（{h.get('路由', '')}；混合段不叫模型）"] + ([str(f.get('標註'))] if f.get('標註') else [])
    return {'路': '混合入口', '判': '答' if ok else '拒', '答': _分數(f.get('value')) if ok else None, '通報答': None, '步驟': 步, '標記': 標記們(步), '拒因': '' if ok else str(f.get('拒答原因') or h.get('路由', '')), '路由': h.get('路由')}
_路函式 = {'英文讀解': 路_英文讀解, '程式讀題': 路_程式讀題, '混合入口': 路_混合入口}
_計時器 = None

def _計路(名, 函式, *args):
    if _計時器 is None:
        return 函式(*args)
    t = time.perf_counter()
    try:
        return 函式(*args)
    finally:
        列 = _計時器[名]
        列['次'] += 1
        列['秒'] += time.perf_counter() - t

def _跑路(名, q):
    try:
        return _計路(名, _路函式[名], q)
    except Exception as e:
        return _空(名, f'例外 {type(e).__name__}: {str(e)[:80]}')

def _公開(x):
    return {k: str(v) if isinstance(v, Fraction) else v for k, v in x.items() if k in ('判', '答', '通報答', '標記', '拒因', '路由', '不同')}
_批次 = False
_後備預設秒 = 5.0
_後備全量預設秒 = 2.0
_後備路們 = ('程式讀題', '混合入口')
_暖身題 = 'A jar holds 40 marbles. Tom gives away 10 marbles to his friend who then loses 3. How many marbles does the friend have?'

def _團隊參數(名, 預設):
    try:
        import importlib.util as _u
        _m = sys.modules.get('團隊參數')
        if _m is None:
            _s = _u.spec_from_file_location('團隊參數', str(團隊 / '團隊參數.py'))
            _m = _u.module_from_spec(_s)
            _s.loader.exec_module(_m)
            sys.modules['團隊參數'] = _m
        return _m.get(名, 預設)
    except Exception:
        return 預設

def _後備秒():
    import math
    v = _請求.取('引擎後備秒')
    if v is None or not str(v).strip():
        v = _團隊參數('後備總時限秒_全量', _後備全量預設秒) if _批次 else _團隊參數('後備總時限秒', _後備預設秒)
    秒 = float(v)
    if not math.isfinite(秒) or 秒 < 0:
        raise ValueError('引擎後備秒 必須是非負有限數')
    return 秒

def _開子程序(模式):
    import subprocess
    cmd = [sys.executable, '-B', '-X', 'utf8']
    if os.environ.get('鎖版跑檔') and os.environ.get('鎖版根'):
        cmd.extend(['-c', "import runpy, sys; sys.argv.pop(0); runpy.run_path(sys.argv[0], run_name='__main__')"])
    cmd.extend([str(Path(__file__).resolve()), *sys.argv[1:], 模式])
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8', env=env, start_new_session=os.name != 'nt', creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    job = None
    if os.name == 'nt':
        if str(團隊) not in sys.path:
            sys.path.insert(0, str(團隊))
        from 安全啟動 import 新工作, 綁
        job = 新工作()
        if not 綁(job, p):
            _收子程序(p, job)
            raise RuntimeError('引擎 worker 無法加入 Windows Job')
    return (p, job)

def _收子程序(p, job):
    if p is None:
        return
    if job is not None:
        from 安全啟動 import _k32, 收
        收(job)
        _k32()[2].CloseHandle(job)
    if os.name != 'nt':
        import signal
        with contextlib.suppress(ProcessLookupError):
            os.killpg(p.pid, signal.SIGKILL)
    if p.poll() is None:
        p.kill()
    with contextlib.suppress(Exception):
        p.wait(timeout=5)
    for f in (p.stdin, p.stdout):
        with contextlib.suppress(Exception):
            f.close()

class _後備工作:

    def __init__(self):
        self.p = self.job = None
        self.欠, self.送出時 = (0, None)
        self.硬上限 = float(os.environ.get('引擎後備硬上限', 300))

    def _開(self):
        import queue
        import threading
        self.p, self.job = _開子程序('--後備工作模式')
        self.收件 = queue.Queue()
        self.欠, self.送出時 = (0, None)
        p, 收件 = (self.p, self.收件)

        def 讀():
            try:
                for line in p.stdout:
                    收件.put(line)
            except (OSError, ValueError):
                pass
            收件.put('')
        threading.Thread(target=讀, daemon=True).start()
        self.欠, self.送出時 = (1, time.monotonic())
        if _批次:
            self._收(time.monotonic() + float(os.environ.get('引擎預熱秒', 600)))

    def 關(self):
        p, job = (self.p, self.job)
        self.p = self.job = None
        self.欠, self.送出時 = (0, None)
        _收子程序(p, job)

    def _收(self, 到期):
        import queue
        try:
            raw = self.收件.get(timeout=max(0.0, 到期 - time.monotonic()))
        except queue.Empty:
            if self.送出時 is not None and time.monotonic() - self.送出時 > self.硬上限:
                self.關()
            return None
        if not raw:
            self.關()
            raise RuntimeError('後備 worker 提早退出')
        self.欠 -= 1
        self.送出時 = time.monotonic() if self.欠 else None
        return raw

    def 跑(self, 名, q, 到期):
        if self.p is None or self.p.poll() is not None:
            self.關()
            self._開()
        while self.欠:
            if self._收(到期) is None:
                return None
        後備鍵 = (_請求.環境鍵 | _請求.旗標鍵) - {'引擎後備秒'}
        選項 = {鍵: 值 for 鍵 in sorted(後備鍵) if (值 := _請求.指定(鍵)) is not None}
        self.p.stdin.write(json.dumps([名, q, 選項], ensure_ascii=False) + '\n')
        self.p.stdin.flush()
        self.欠, self.送出時 = (1, time.monotonic())
        raw = self._收(到期)
        if raw is None:
            return None
        x = json.loads(raw)
        x['答'] = _分數(x.get('答'))
        x['通報答'] = _分數(x.get('通報答'))
        return x
_後備存 = None

def _關後備():
    global _後備存
    if _後備存 is not None:
        w, _後備存 = (_後備存, None)
        w.關()

def _後備就緒():
    global _後備存
    if _後備存 is None:
        _後備存 = _後備工作()
    w = _後備存
    if w.p is None or w.p.poll() is not None:
        w.關()
        w._開()

def _限時後備(名, q, 到期):
    global _後備存
    if _後備存 is None:
        _後備存 = _後備工作()
    try:
        return _後備存.跑(名, q, 到期)
    except Exception:
        _關後備()
        raise

def _後備迴圈():
    os.environ['引擎後備秒'] = '0'
    out = sys.stdout
    with open(os.devnull, 'w', encoding='utf-8') as sink, contextlib.redirect_stdout(sink):
        if os.environ.get('引擎預熱', '1') != '0':
            for 名 in _後備路們:
                with contextlib.suppress(Exception):
                    _跑路(名, _暖身題)
        out.write('READY\n')
        out.flush()
        for line in sys.stdin:
            名, q, *附 = json.loads(line)
            if 名 not in _後備路們:
                raise ValueError('後備 worker 只跑 程式讀題／混合入口')
            with _請求.用(附[0] if 附 else {}):
                x = _跑路(名, q)
            out.write(json.dumps(x, default=str, ensure_ascii=False) + '\n')
            out.flush()

def _暖身():
    with contextlib.suppress(Exception):
        _解(_暖身題)
    秒 = _後備秒()
    for 名 in _後備路們:
        if _開(名):
            if 秒:
                with contextlib.suppress(Exception):
                    _限時後備(名, _暖身題, time.monotonic() + float(os.environ.get('引擎預熱秒', 600)))
            else:
                _跑路(名, _暖身題)
import atexit
atexit.register(_關後備)

def _加額外(r):
    if os.environ.get('額外回答區', '1') in ('0', 'false', 'False'):
        return
    額 = None
    try:
        if r.get('欄') == '主' and r.get('答') is not None:
            步 = [str(x) for x in r.get('步驟') or []]
            for i, x in enumerate(步):
                m = re.search('【捨去餘數\\s*(\\d+)】', x)
                if not m:
                    continue
                名 = None
                m2 = re.search("【捨去餘數\\s*\\d+】\\s*([A-Za-z][A-Za-z'\\-]*)\\s+(?:不可分|查不到)", x)
                if m2:
                    名 = m2.group(1)
                else:
                    for y in 步[:i + 1]:
                        m4 = re.search("短句：[\\d.]+ 個 ([A-Za-z][A-Za-z'\\-]*)", y)
                        if m4:
                            名 = m4.group(1)
                額 = f'餘 {m.group(1)}' + (f' {名}' if 名 else '')
                break
    except Exception:
        額 = None
    r['額外'] = 額

def _加單位(題文, r):
    try:
        import 答案單位
        if 答案單位.開():
            答案單位.加(題文, r)
    except Exception:
        pass
    try:
        import 答句
        答句.加(題文, r)
    except Exception:
        pass
_字元表 = str.maketrans({'‐': '-', '‑': '-', '\xa0': ' ', '\u202f': ' ', '’': "'", '‘': "'"})

def 解(題文, 開關=None, *, 取讀解=False):
    if 取讀解 or not isinstance(題文, str):
        return _解真(題文, 開關, 取讀解=取讀解)
    try:
        import 結果庫 as _庫
        走庫 = _庫.開()
    except Exception:
        走庫 = False
    if not 走庫:
        return _解真(題文, 開關)
    舊 = None
    if _庫.值得判斷():
        t0 = time.perf_counter()
        try:
            舊 = _庫.查(題文, 開關)
        except Exception:
            舊 = None
        _庫.記判斷(time.perf_counter() - t0, 舊 is not None)
    if 舊 is not None and (not _庫.抽檢()):
        if '同版' not in 舊[1]:
            try:
                _庫.搬(題文, 舊, 開關)
            except Exception:
                pass
        return _庫.還原(舊[0], 舊[1])
    t0 = time.perf_counter()
    r = _解真(題文, 開關)
    秒 = time.perf_counter() - t0
    _庫.記真跑(秒)
    try:
        _庫.標自設()
        if 舊 is not None:
            a = (舊[0].get('欄') == '主', 舊[0].get('答') if 舊[0].get('欄') == '主' else None)
            b = (r.get('欄') == '主', str(r.get('答')) if r.get('欄') == '主' and r.get('答') is not None else None)
            if a != b:
                _庫.作廢(舊[2] or ('同版', 舊[1]), f'抽檢不符：沿用 {a} 真跑 {b}')
        else:
            _庫.記(題文, r, 秒, 開關)
    except Exception:
        pass
    return r

def _解真(題文, 開關=None, *, 取讀解=False):
    層 = __import__('英文讀解')._引擎層
    if not 層 and hasattr(__import__('英文讀解'), '題備忘清'):
        __import__('英文讀解').題備忘清()
    層.append(1)
    try:
        r = _解外(題文, 開關, 取讀解=取讀解)
        if r.get('欄') == '拒' and isinstance(題文, str) and (not (r.get('吸附定拒') and os.environ.get('吸附定拒先決', '1') not in ('0', 'false', 'False'))):
            try:
                with _開關(開關):
                    import 降解重跑 as _降重
                    走 = _降重.開()
                if 走:
                    with _請求.用({'降解重跑_中': True}):
                        r = _降重.掛(題文, r, lambda x: _解外(x, 開關, 取讀解=取讀解))
            except Exception:
                pass
        if r.get('欄') == '拒' and isinstance(題文, str):
            try:
                r = __import__('概念觸發').拒後(題文, r)
            except Exception:
                pass
        if r.get('欄') == '主' and isinstance(題文, str):
            try:
                r = __import__('多所求').交付檢查(題文, r)
            except Exception:
                pass
        if isinstance(題文, str) and (not 取讀解):
            try:
                import 概念全掃 as _全
                if _全.開():
                    r['概念標註'] = _全.精簡(_全.掃(題文))
            except Exception:
                pass
        if isinstance(題文, str) and (not 取讀解) and (r.get('欄') in ('主', '通報')) and (r.get('答') is not None) and (os.environ.get('量錨_出口', '1') not in ('0', 'false', 'False')):
            try:
                import 量錨守門 as _量錨
                因 = _量錨.查(題文, r)
                報們 = _量錨.取通報() if hasattr(_量錨, '取通報') else []
                if 報們:
                    r['步驟'] = list(r.get('步驟') or []) + [f'［量錨守門·通報］{x}' for x in 報們]
                if 因:
                    原 = r.get('答')
                    r['欄'], r['答'], r['拒因'] = ('拒', None, 因)
                    for 欄名 in ('答顯示', '答句', '答句自檢', '單位', '單位來源'):
                        r.pop(欄名, None)
                    r['步驟'] = list(r.get('步驟') or []) + [f"［量錨守門·出口］原答 {原}（{r.get('路')}）改拒：{因}"]
            except Exception:
                pass
        return r
    finally:
        層.pop()
        if not 層 and hasattr(__import__('英文讀解'), '_題備忘'):
            __import__('英文讀解')._題備忘.clear()

def _吸附底層讀題結果(題文):
    if not isinstance(題文, str):
        return None
    try:
        import 吸附 as _吸
        if not _吸._嚴[0]:
            return None
        return _吸.解(題文)
    except Exception:
        return None

def _吸附主答(題文, x=None, *, 後備=False):
    if x is None:
        x = _吸附底層讀題結果(題文)
    if x and x.get('拒') and (not 後備) and (os.environ.get('吸附定拒先決', '1') not in ('0', 'false', 'False')):
        因 = '【缺量：吸附底層判定不能答】' + str(x['拒'])
        return {'答': None, '欄': '拒', '路': None, '拒因': 因, '步驟': [因] + [str(s) for s in x.get('過程') or []], '標記': [], '吸附定拒': True, '各路': {'吸附底層': {'判': '拒', '答': None, '通報答': None, '標記': [], '拒因': 因}}}
    規則定答 = bool(x and (not x.get('拒')) and x.get('規則定答') and (x.get('值') is not None) and (os.environ.get('吸附規則定答先決', '1') not in ('0', 'false', 'False')))
    if 規則定答 and (not 後備):
        r = _吸附主答(題文, x, 後備=True)
        if r is not None:
            r['步驟'] = [f"［吸附規則定答］{x['規則定答']}"] + r['步驟'][1:]
        return r
    if x and (not x.get('拒')) and (x.get('字答') is not None):
        if not 後備 and os.environ.get('吸附主答', '0') in ('0', 'false', 'False'):
            return None
        步 = [('［吸附後備］原流程都拒 → 吸附底層答 ' if 後備 else '［吸附主答］吸附底層答 ') + str(x['字答'])] + [str(s) for s in x.get('過程') or []]
        return {'答': x['字答'], '欄': '主', '路': '吸附底層', '步驟': 步, '標記': ['事實問句'], '拒因': '', '各路': {'吸附底層': {'判': '答', '答': str(x['字答']), '通報答': None, '標記': ['事實問句'], '拒因': ''}}}
    if not x or x.get('值') is None or x.get('拒'):
        return None
    if not 後備 and os.environ.get('吸附主答', '0') in ('0', 'false', 'False'):
        return None
    v = _分數(x['值'])
    if v is None:
        return None
    步 = [('［吸附後備］原流程都拒 → 吸附底層答 ' if 後備 else '［吸附主答］吸附底層全吸、答 ') + str(x['值'])] + [str(s) for s in x.get('過程') or []]
    r = {'答': v, '欄': '主', '路': '吸附底層', '步驟': 步, '標記': [], '拒因': '', '各路': {'吸附底層': {'判': '答', '答': str(x['值']), '通報答': None, '標記': [], '拒因': ''}}}
    if not 後備 and os.environ.get('吸附主答_樹通報', '1') != '0' and (_開('三線_造表線') is not False):
        try:
            import 三線_造表線 as _Z
            z = _Z.造表(題文, [])
            if z.get('值') is not None and _分數(z['值']) is not None and (_分數(z['值']) != v):
                r['造表線'] = {'值': str(z['值']), '採用': False, '理由': '吸附全吸主答；樹不同只通報（不駁）'}
                r['步驟'].append(f"［造表線·通報］樹算得 {z['值']}、吸附 {x['值']}，不同 → 只通報")
        except Exception:
            pass
    try:
        import 帳守恆守門 as _帳守
        r = _帳守.守主答(題文, r)
    except Exception:
        pass
    try:
        import 事件所求守恆 as _事求
        r = _事求.守主答(題文, r, 解器=lambda y: _解(y))
    except Exception:
        pass
    if r.get('欄') == '主' and r.get('答') is not None and (os.environ.get('答案規格層', '1') not in ('0', 'false', 'False')):
        try:
            import 答案規格 as _答案規格
            r = _答案規格.掛(題文, r)
        except Exception:
            pass
    if r.get('欄') != '主':
        return None
    _加額外(r)
    _加單位(題文, r)
    return r

def _解外(題文, 開關=None, *, 取讀解=False, _數字已篩=False):
    with _開關(開關):
        數字記 = None
        if not _數字已篩 and isinstance(題文, str) and (_請求.取('數字前處理', '1') not in ('0', False, 'false', 'False')):
            import 數字前處理
            數字記 = 數字前處理.處理(題文)
            新題 = 數字記['題文']
            if 新題 != 題文:
                原答 = _解外(題文, 取讀解=取讀解, _數字已篩=True)
                if 原答.get('欄') == '拒':
                    新答 = _解外(新題, 取讀解=取讀解, _數字已篩=True)
                    if 新答.get('欄') == '主' and 新答.get('答') is not None:
                        原答 = 新答
                        數字記['採用改寫'] = True
                原答['數字前處理'] = 數字記
                return 原答
        if isinstance(題文, str) and os.environ.get('引擎字元正規') != '0':
            題文 = 題文.translate(_字元表)
            題文 = __import__('英文讀解_倒裝').問句已知(題文)
        吸附讀的題文, 吸附結果 = (題文, _吸附底層讀題結果(題文))
        if (吸附定拒或主答 := _吸附主答(題文, 吸附結果)) is not None:
            if 數字記 and 數字記['識字']:
                吸附定拒或主答['數字前處理'] = 數字記
            if 取讀解:
                吸附定拒或主答['讀解'] = {}
            return 吸附定拒或主答
        痕 = os.environ.get('觸發痕跡', '1') != '0'
        外 = _規事.啟用()
        with contextlib.nullcontext() if 外 or not 痕 else _規事.收集(True):
            起 = len(_規事.目前() or ())
            題文, 不報 = __import__('英文讀解_不動帳').落地(題文)
            題文 = __import__('概念觸發').整題正規(題文)
            集前 = 題文
            try:
                題文, 集報 = __import__('集合表').入口(題文)
            except Exception:
                題文, 集報 = (集前, [])
            不報 = 集報 + 不報
            try:
                題文, 生報 = _訂正吸收().生字正規化(題文)
            except Exception:
                生報 = []
            不報 = 生報 + 不報
            q2, 句報 = __import__('英文讀解_句面正規').正規(題文)
            句報 = 不報 + 句報
            q2, 相報 = __import__('英文讀解_相對量').落地(q2 if 句報 else 題文)
            句報 = 句報 + [f'相對量·{x}' for x in 相報]
            r = _解(q2 if 句報 else 題文, 取讀解=取讀解)
            if 句報 and (not 相報) and (r.get('欄') != '主') and ((r1 := _解(題文, 取讀解=取讀解)).get('欄') == '主'):
                r, 句報 = (r1, 句報 + ['退回原句'])
            if r.get('欄') != '主':
                q4, 合報 = __import__('英文讀解_問合計').改寫(q2 if 句報 else 題文)
                if 合報 and (r4 := _解(q4, 取讀解=取讀解)).get('欄') == '主':
                    r, 句報, q2 = (r4, 句報 + 合報, q4)
            if 句報:
                r.setdefault('步驟', []).append(f"［句面正規］{'、'.join(句報)}｜{q2[:160]}")
            if (r.get('欄') != '主' or r.get('答') is None) and (吸附後備答 := _吸附主答(吸附讀的題文, 吸附結果, 後備=True)) is not None:
                吸附後備答['步驟'] = list(r.get('步驟') or []) + 吸附後備答['步驟']
                吸附後備答['各路'] = dict(r.get('各路') or {}, **吸附後備答['各路'])
                r = 吸附後備答
            else:
                _加額外(r)
                _加單位(題文, r)
            if isinstance(r.get('各路'), dict) and '吸附底層' not in r['各路']:
                吸附的答 = None if not 吸附結果 else 吸附結果.get('字答') if 吸附結果.get('字答') is not None else 吸附結果.get('值')
                r['各路']['吸附底層'] = {'判': '拒' if 吸附結果 and 吸附結果.get('拒') else '答' if 吸附的答 is not None else '讓位', '答': None if 吸附的答 is None else str(吸附的答), '通報答': None, '標記': [], '拒因': (吸附結果 or {}).get('拒') or ''}
            if _規事.啟用():
                欄, 路 = (r['欄'], r['路'])
                值 = None if r['答'] is None else str(r['答'])
                來源 = r.pop('_事件來源', None) or (f'{路}取值' if 路 else None)
                _規事.記('引擎採用', _解, {'欄': 欄, '路': 路, '值': 值}, {'最終答': 值, '最終欄': 欄}, (來源,) if 來源 else ())
            if 痕:
                try:
                    r['觸發'] = sorted({e['規則'] for e in (_規事.目前() or ())[起:] if e['規則'] != '引擎採用'})
                except Exception:
                    r['觸發'] = []
        if 數字記 and 數字記['識字']:
            r['數字前處理'] = 數字記
        return r

def _解(q, *, 取讀解=False):
    讀解收據 = []
    r = _解G1(q, 讀解收據)
    if '時刻' in r or (讀解收據 and (讀解收據[0].get('量測所求無解') or (讀解收據[0].get('確認缺量') and _開('缺量擋')))):
        if 取讀解:
            r['讀解'] = 讀解收據[0] if 讀解收據 else {}
        if '時刻' not in r and r.get('欄') == '拒' and (os.environ.get('思考迴圈_缺量後進場', '1') not in ('0', 'false', 'False')):
            try:
                import 思考迴圈 as _思考
                前長 = len(r.get('步驟') or [])
                r = _思考.掛(q, r)
                _收思考標記(r, 前長)
            except Exception:
                pass
        return r
    if r.get('欄') == '拒':
        try:
            import sys as _sys, os as _os
            _分 = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '分層')
            if _分 not in _sys.path:
                _sys.path.append(_分)
            import 候選層 as _候選層
            r = _候選層.掛(q, r, lambda x: _解G1(x, []), 事件=_規事 if _規事.啟用() else None)
        except Exception:
            pass
    if r.get('欄') == '拒':
        try:
            import 句型卡 as _句型卡
            r = _句型卡.掛(q, r, lambda x: _解G1(x, []))
        except Exception:
            pass
    if _請求.取('雙解', '1') != '0':
        try:
            import 雙解 as _雙解
            _雙解.掛(q, r, 讀解收據[0] if 讀解收據 else None)
        except Exception:
            pass
    if os.environ.get('倉鼠自查候選', '1') != '0' and r.get('欄') == '拒' and 讀解收據:
        try:
            import sys as _sys9
            _倉 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '倉鼠', '詞層'))
            if _倉 not in _sys9.path:
                _sys9.path.append(_倉)
            import 倉鼠自查 as _倉鼠自查
            _倉鼠自查.掛(q, r, 讀解收據[0])
        except Exception:
            pass
    if os.environ.get('事實表移轉_接主答', '1') == '1':
        try:
            import 事實表移轉 as _移轉
            r = _移轉.守主答(q, r)
        except Exception:
            pass
    if os.environ.get('比較方向傳所求', '1') not in ('0', 'false', 'False'):
        try:
            import 英文樣板_A1五十 as _A1五十
            r = _A1五十.守界限主答(q, r)
        except Exception:
            pass
    if os.environ.get('位置帳', '1') == '1' and r.get('欄') == '拒':
        try:
            import 事實表移轉 as _移轉
            r = _移轉.補主答(q, r)
        except Exception:
            pass
    if os.environ.get('種類改變', '1') == '1' and r.get('欄') == '拒':
        try:
            import 事實表句型 as _句型
            r = _句型.補主答(q, r)
        except Exception:
            pass
    if os.environ.get('同工同酬', '1') not in ('0', 'false', 'False') and r.get('欄') == '拒':
        try:
            import 事實表句型 as _句型
            r = _句型.補同工(q, r)
        except Exception:
            pass
    if os.environ.get('數的關係', '1') not in ('0', 'false', 'False') and r.get('欄') in ('拒', '通報'):
        try:
            import 數的關係 as _數關
            r = _數關.掛(q, r)
        except Exception:
            pass
    try:
        import 事件框架 as _事框
        r = _事框.引擎掛(q, r)
    except Exception:
        pass
    if os.environ.get('定速流動對帳', '1') not in ('0', 'false', 'False') and r.get('欄') == '主' and (r.get('答') is not None):
        try:
            import 思考迴圈_方程 as _方程
            _流 = _方程.進出水(q)
            if _流 and Fraction(str(r['答'])) != Fraction(_流['答']):
                r.setdefault('步驟', []).append(f"［定速流動對帳］主答 {r['答']} ≠ 起始＋淨率×時長 {_流['答']}（{'；'.join(_流['步'])}）→ 改拒交思考迴圈")
                r.update(欄='拒', 答=None, 拒因='定速流動對帳不合')
        except Exception:
            pass
    if os.environ.get('年齡線對帳', '1') not in ('0', 'false', 'False') and r.get('欄') == '主' and (r.get('答') is not None):
        try:
            import 思考迴圈 as _思考
            if _思考.時點.年齡題(q):
                _齡 = _思考.想(q)
                _b = _思考.末內部.get('b')
                if _齡.get('答') is not None and _b is not None and ((getattr(_b, '衍生', None) or {}).get('種') == '年齡') and (Fraction(str(r['答'])) != Fraction(_齡['答'])):
                    r.setdefault('步驟', []).append(f"［年齡線對帳］主答 {r['答']} ≠ 年齡線 {_齡['答']}（{'；'.join(_齡['步'][-3:])}）→ 改拒交思考迴圈")
                    r.update(欄='拒', 答=None, 拒因='年齡線對帳不合')
        except Exception:
            pass
    if os.environ.get('中間時點對帳', '1') not in ('0', 'false', 'False') and r.get('欄') == '主' and (r.get('答') is not None):
        try:
            import 思考迴圈_方程 as _方程
            _中 = _方程.中間時點解(q)
            if _中 and Fraction(str(r['答'])) != Fraction(_中['答']):
                r.setdefault('步驟', []).append(f"［中間時點對帳］主答 {r['答']} ≠ 只算那時點之前的事件 {_中['答']}（{_中['步'][1]}）→ 改拒交思考迴圈")
                r.update(欄='拒', 答=None, 拒因='中間時點對帳不合')
        except Exception:
            pass
    if os.environ.get('思考迴圈', '1') not in ('0', 'false', 'False') and r.get('欄') in ('拒', '通報'):
        try:
            import 思考迴圈 as _思考
            前長 = len(r.get('步驟') or [])
            r = _思考.掛(q, r)
            _收思考標記(r, 前長)
        except Exception:
            pass
    if r.get('欄') == '拒' and (not r.get('條件答案')) and (_請求.取('英文讀解_數位選取', '1') == '1') and _ER().開():
        r = _有限域補答(q, r)
    if os.environ.get('造表線_接主答', '族先') in ('族先', '拒才試'):
        try:
            import 造表線接主答 as _造接
            r = _造接.掛(q, r)
        except Exception:
            pass
    _守前欄 = r.get('欄')
    try:
        import 帳守恆守門 as _帳守
        r = _帳守.守主答(q, r)
    except Exception:
        pass
    if _守前欄 == '主' and r.get('欄') == '拒' and (os.environ.get('思考迴圈', '1') not in ('0', 'false', 'False')) and (os.environ.get('思考迴圈_守後重想', '1') not in ('0', 'false', 'False')):
        try:
            import 思考迴圈 as _思考
            前長 = len(r.get('步驟') or [])
            r = _思考.掛(q, r)
            _收思考標記(r, 前長)
        except Exception:
            pass
    try:
        import 事件所求守恆 as _事求
        r = _事求.守主答(q, r, 解器=lambda x: _解(x))
    except Exception:
        pass
    if os.environ.get('答案規格層', '1') not in ('0', 'false', 'False') and r.get('欄') == '主' and (r.get('答') is not None):
        try:
            import 答案規格 as _答案規格
            r = _答案規格.掛(q, r)
        except Exception:
            pass
    if r.get('欄') == '拒' and r.get('倉鼠自查'):
        try:
            倉 = r['倉鼠自查']
            訂 = _訂正吸收()
            正 = next((d for d in 訂.讀候選() if d.get('層') == '倉鼠段' and d.get('狀態') == '自學' and (d.get('段') == 倉.get('段'))), None) if 訂.自學開() else None
            測 = next((d for d in 訂.測試中們() if d.get('層') == '倉鼠段' and d.get('段') == 倉.get('段')), None) if 訂.測試中開() else None
            if 正:
                r.update(欄='主', 答=_分數(倉['答']), 路='倉鼠段', 拒因='')
                r['步驟'] = list(r.get('步驟') or []) + [f"［倉鼠段］已轉正規則 #{正['id']} v{正.get('版本', 1)}（段 {倉['段']}）算得 {倉['答']} → 主答欄"]
            elif 測:
                r.update(欄='通報', 答=_分數(倉['答']), 路=r.get('路') or '倉鼠段')
                r['步驟'] = list(r.get('步驟') or []) + [f"【測試中規則】#{測['id']} v{測.get('版本', 1)}（倉鼠段 {倉['段']}，{倉.get('層')}）", f"［通報欄］倉鼠段測試中規則算得 {倉['答']} → 只進通報欄、主答欄拒（規則轉正前不進主答）"]
        except Exception:
            pass
    if r.get('欄') == '拒' and os.environ.get('識字_旁白', '1') not in ('0', 'false', 'False'):
        try:
            import 識字_數字種類 as _識
            新, 去 = _識.去旁白(q)
            if 去:
                r2 = _解(新)
                if r2.get('欄') == '主' and r2.get('答') is not None:
                    r2['步驟'] = list(r2.get('步驟') or []) + [f'［識字］旁白句不進點名：{去}']
                    r2['路'] = (r2.get('路') or '') + '＋識字旁白'
                    r = r2
        except Exception:
            pass
    if r.get('欄') == '拒' and os.environ.get('訂正_套用', '1') not in ('0', 'false', 'False'):
        try:
            import importlib.util as _u訂
            _p訂 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '介面', '提供_訂正.py')
            if os.path.exists(_p訂):
                _s訂 = _u訂.spec_from_file_location('提供_訂正', _p訂)
                _m訂 = _u訂.module_from_spec(_s訂)
                _s訂.loader.exec_module(_m訂)
                新, 用 = _m訂.套(q)
                if 用:
                    r2 = _解(新)
                    if r2.get('欄') == '主' and r2.get('答') is not None:
                        r2['步驟'] = list(r2.get('步驟') or []) + [f"［訂正］套用 {'、'.join(用)}（支線交、驗過）"]
                        r2['路'] = (r2.get('路') or '') + '＋訂正'
                        r = r2
        except Exception:
            pass
    if 取讀解:
        r['讀解'] = 讀解收據[0] if 讀解收據 else {}
    return r

def _有限域補答(q, r):
    import 英文讀解_數位選取 as 數位
    if not 數位.適用(q):
        return r
    result = 數位.solve(q, physical=True, counts=True, positional=True)
    if result['status'] == 'unread' or result.get('value_type') == 'boolean':
        return r
    status, ask = (result['status'], result['ask'])
    domain = result['bindings'] if 'bindings' in result else result['domain']
    if status != 'ok':
        reason = {'underdetermined': '有限域的所求有多個可行值（欠定）', 'infeasible': '有限域沒有可行指派', 'rank_outside': '所求順位超出可行集合'}[status]
        r.update(拒因=reason, 有限域=result)
        return r
    value = result['value']
    code = domain.get('kind') == 'code' and ask['op'] == 'rank'
    steps = [f"［英文數位選取］{row['source_text']}" for row in result['trace']]
    steps.append(f'答：{value}')
    numeric = None if code else _分數(value)
    r.update(答=numeric, 欄='文字' if code else '主', 路='英文讀解', 步驟=[*r['步驟'], *steps], 拒因='', 有限域=result)
    r['各路']['英文讀解'] = {'判': '文字' if code else '答', '答': numeric, '步驟': steps, '拒因': '', **({'代碼': value} if code else {})}
    if code:
        r['代碼'] = value
    if _規事.啟用():
        r['_事件來源'] = '數位選取結果'
        _規事.記('數位選取', _有限域補答, {'領域': domain, '所求': ask}, {'數位選取結果': value}, ())
    return r

def _解G1(q, 讀解收據):
    import G1引擎接線 as G1
    if not G1.開():
        return _原解(q, 讀解收據)
    r = _原解(q, 讀解收據)
    if '時刻' in r or (讀解收據 and (讀解收據[0].get('量測所求無解') or (讀解收據[0].get('確認缺量') and _開('缺量擋')))):
        return r
    橋 = G1.候選(q, 讀解收據[0] if 讀解收據 else {})
    主答 = r['答'] if r['欄'] == '主' else None
    主路 = r['路'] if 主答 is not None else None
    判, 值, 因 = G1.合判(主答, 橋)
    r['G1合判'] = 判
    r['各路'][G1.NAME] = {'判': '答' if 橋['status'] == 'ok' else '拒', '答': 橋.get('value'), '拒因': 橋.get('reason', ''), '讀法': 橋.get('讀法', '')}
    r['步驟'].append(f'［G1事件橋］{判}：{因}')
    if 判 == '單解':
        r['通報'] = [f'【單解】{因}']
        r['標記'].append('【單解】')
        if 主答 is None:
            r.update(答=值, 欄='主', 路=G1.NAME, 拒因='')
    elif 判 == '衝突':
        r['標記'].append('【G1雙解衝突】')
        if os.environ.get('G1衝突擋') == '1':
            r.update(答=None, 欄='拒', 路=None, 拒因=因)
        else:
            r['通報'] = [*(r.get('通報') or []), f'【兩路不同】{因}']
    if _規事.啟用() and 橋['status'] == 'ok':
        候選值 = str(橋['value'])
        _規事.記('G1事件橋候選', G1.候選, {'題文': q}, {'G1候選值': 候選值, '讀法': 橋.get('讀法'), '事件數': 橋.get('events')})
        前置 = [f'{主路}取值'] if 主路 else []
        _規事.記('G1合判', G1.合判, {'主答': None if 主答 is None else str(主答), '候選': 候選值}, {'G1合判取值': None if r['答'] is None else str(r['答']), '合判欄': r['欄'], '合判': 判}, [*前置, 'G1候選值'])
        r['_事件來源'] = 'G1合判取值'
        if r['路'] == G1.NAME:
            r['族'] = G1.NAME
        elif 判 == '衝突':
            r.pop('族', None)
    return r

def _所求非已知(q, 答):
    import re
    try:
        v = Fraction(str(答))
    except Exception:
        return ''
    import 英文讀解_四八守 as 八
    s = 八._句(q)
    if not s:
        return ''
    問 = s[-1]
    m = None
    for m in re.finditer('\\b(?:how|what)\\b', 問, re.I):
        pass
    問段 = 問[m.start():] if m else 問
    前文 = ' '.join(s[:-1]) + ' ' + (問[:m.start()] if m else '')
    題數 = 八._題數(前文)
    if v not in 題數 or len(題數) < 2 or v in 八._題數(問段):
        return ''
    if not re.search('\\b(?:combined|total|in all|altogether|together|both|sum)\\b', 問段, re.I):
        return ''
    return f'所求非已知：問合計，答 {答} 卻就是題中直接給的其中一個數，其他條件都沒用上'
_缺證不全 = re.compile('\\b(?:(?:rest|remainder|other parts?) of the (?:\\w+ )?(?:log|records?|list|ledger|entries|history)|(?:log|records?|list|ledger|history))\\b[^.?!;]*\\b(?:unavailable|missing|lost|incomplete|partial|not (?:available|complete|recorded|known))\\b|\\bnot all (?:of the )?(?:transfers?|gifts?|payments?|events?|entries) (?:are|were) (?:recorded|listed|logged|known)\\b', re.I)
_缺證疑 = re.compile("\\bunknown (?:number|amount|quantity)\\b|\\bnot specified\\b|\\bunspecified\\b|\\b(?:does|did|do) not say\\b|\\bdoesn't say\\b|\\bunclear\\b|\\bwithout completing\\b|\\bor (?:only )?plans? to\\b|\\bnot (?:sure|known|certain)\\b|\\b(?:may|might) (?:or may not )?have\\b|\\b(?-i:[Ee]ither (?:to )?(?:[A-Z][a-z]+|\\d+ [a-z]+) or)\\b", re.I)
_缺證移 = re.compile('\\b(?:gives?|gave|given|giving|sends?|sent|pays?|paid|transfers?|transferred|hands?|handed|lends?|lent|donates?|donated|receives?|received|gets?|got|passes?|passed|mails?|mailed)\\b', re.I)

def _移轉缺證(q, 答, 步驟):
    import re as _re
    if 答 is None:
        return ''
    句們 = [s.strip() for s in _re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]
    if len(句們) < 2:
        return ''
    問, 陳 = (句們[-1], 句們[:-1])
    if not _re.search('\\b(?:receive|received|receives|get|got|gets|collect|collected|obtain|obtained|given)\\b', 問, _re.I):
        return ''
    for s in 陳:
        if _缺證不全.search(s):
            return f'移轉缺證：題中說紀錄不完整（{s[:60]}），收到多少查不清'
    m收 = _re.search('\\b(?:did|does|do|has|have|will|would|had) ([A-Z][a-z]+) (?:\\w+ )?(?:receive|get|collect|obtain)\\b', 問) or _re.search('\\b(?:was|were|has been|have been) ([A-Z][a-z]+) given\\b', 問)
    收 = m收.group(1) if m收 else None
    m源 = _re.search('\\bfrom ([A-Z][a-z]+)\\b', 問)
    源 = m源.group(1) if m源 else None
    m物 = _re.search('\\bhow (?:many|much) ([a-z]+)', 問, _re.I)
    物 = m物.group(1).lower().rstrip('s') if m物 else None
    for s in 陳:
        if not (_缺證疑.search(s) and _缺證移.search(s)):
            continue
        if _re.search('\\b(?:cancel(?:s|led|ed)?|never (?:happens?|made|completed)|called off)\\b', s, _re.I) and (not _re.search('\\bor\\b[^.?!;]*\\bcancel', s, _re.I)):
            continue
        mt = _re.search('\\bto (?:either )?([A-Z][a-z]+)(?: or ([A-Z][a-z]+))?\\b', s)
        收們 = {x for x in (mt.groups() if mt else ()) if x}
        if 收 and 收們 and (收 not in 收們):
            continue
        mg = _re.match('\\s*(?:Either )?([A-Z][a-z]+)(?: or ([A-Z][a-z]+))?\\b', s)
        給們 = {x for x in (mg.groups() if mg else ()) if x and x not in ('Either', 'The', 'A', 'An', 'Then', 'Also')}
        if 源 and 給們 and (源 not in 給們):
            continue
        if 收 and 給們 == {收}:
            continue
        if not 源 and 收 and (收們 == {收}) and (len(給們) == 2) and _re.search('\\d', s) and (not _缺證疑.search(_re.sub('\\beither\\b[^.?!;]*\\bor\\b|\\b(?:the )?giver is not specified\\b', ' ', s, flags=_re.I))):
            continue
        if 物:
            物們 = {w.lower().rstrip('s') for w in _re.findall('\\b(?:\\d+|number of|amount of) ([a-z]+)', s, _re.I)}
            if 物們 and 物 not in 物們:
                continue
        return f'移轉缺證：「{s[:70]}」有不確定的移轉，可能改變所求'
    if 源 and 收 and any(('ask(have(' in str(x) for x in 步驟 or ())):
        for s in 陳:
            mg = _re.match('\\s*([A-Z][a-z]+) (?:gives?|gave|sends?|sent|pays?|paid|hands?|handed|transfers?|transferred)\\b[^.?!;]*\\bto ' + 收 + '\\b', s)
            if mg and mg.group(1) != 源 and _re.search('\\d', s) and (not _缺證疑.search(s)):
                return f'移轉缺證：問從 {源} 收到，但 {mg.group(1)} 也給 {收}，後備路所求沒綁來源'
    return ''

def _原解(q, 讀解收據=None):
    各, 步 = ({}, [])
    結 = {'答': None, '欄': '拒', '路': None, '步驟': 步, '標記': [], '拒因': '', '各路': 各}
    英 = None
    後備秒, 到期, 逾時 = (None, None, '')
    缺量 = ''
    for 名 in 主答序:
        if not _開(名):
            各[名] = {'判': '關', '拒因': f'--不要引擎{名}'}
            continue
        if 名 in _後備路們 and 缺量:
            各[名] = {'判': '拒', '拒因': f'不交後備：{缺量[:60]}'}
            continue
        if 名 in _後備路們:
            if 後備秒 is None:
                後備秒 = _後備秒()
                if 後備秒 and _批次:
                    with contextlib.suppress(Exception):
                        _後備就緒()
                到期 = time.monotonic() + 後備秒 if 後備秒 else None
            if 逾時:
                x = None
            elif 到期 is None:
                x = _跑路(名, q)
            else:
                try:
                    x = _計路(名, _限時後備, 名, q, 到期)
                except Exception as e:
                    x = _空(名, f'例外 {type(e).__name__}: {str(e)[:80]}')
            if x is None:
                逾時 = 逾時 or f'後備逾時（{後備秒:g} 秒；停在{名}）'
                各[名] = {'判': '拒', '拒因': 逾時}
                步.append(f'［{名}］沒答：{逾時}')
                continue
        else:
            x = _跑路(名, q)
        各[名] = _公開(x)
        if _規事.啟用() and x['判'] == '答':
            _規事.記(名, _路函式[名], {'路由': x.get('路由')}, {f'{名}取值': str(x['答'])}, ('英文讀解結果',) if 名 == '英文讀解' else ())
        if 名 == '英文讀解':
            英 = x
            if 讀解收據 is not None:
                讀解收據.append(x.get('_原') or {})
            if (x.get('_原') or {}).get('量測所求無解'):
                步.extend(x['步驟'])
                結['拒因'] = x['拒因']
                return 結
            拒因 = str(x.get('拒因', '')).lstrip()
            確認缺量 = (x.get('_原') or {}).get('確認缺量')
            if x['判'] != '答' and (確認缺量 or 拒因.startswith(缺量前綴)) and _開('缺量擋'):
                缺量 = 拒因 or '所求缺量'
        if x['判'] != '答':
            步.append(f"［{名}］沒答：{x['拒因'][:120]}")
            continue
        if 名 in _後備路們 and _開('所求非已知'):
            因 = _所求非已知(q, x.get('答'))
            if 因:
                if _規事.啟用():
                    _規事.記('所求非已知', _所求非已知, {'路': 名, '答': str(x['答'])}, {f'{名}取值': None, '拒因': 因}, (f'{名}取值',))
                各[名] = dict(_公開(x), 判='拒', 拒因=因)
                步.append(f"［{名}］沒答：{因}（原答 {x['答']}）")
                continue
        if 名 in _後備路們 and _開('移轉缺證'):
            因 = _移轉缺證(q, x.get('答'), x.get('步驟'))
            if 因:
                各[名] = dict(_公開(x), 判='拒', 拒因=因)
                步.append(f"［{名}］沒答：{因}（原答 {x['答']}）")
                continue
        步.append(f"［{名}］答 {x['答']}")
        步.extend(x['步驟'])
        標 = list(x['標記'])
        if 名 == '英文讀解' and _開('倉鼠雙算'):
            try:
                y = _計路('倉鼠雙算', 路_倉鼠雙算, q, x['_原'])
            except Exception as e:
                y = dict(_空('倉鼠雙算', f'例外 {type(e).__name__}: {str(e)[:80]}'), 不同=False)
                y['步驟'] = [f"倉鼠雙算沒核對到：{y['拒因']}"]
            各['倉鼠雙算'] = _公開(y)
            步.append('［倉鼠雙算］' + y['步驟'][-1])
            標 += [t for t in y['標記'] if t not in 標]
            鼠 = _分數(y.get('鼠值'))
            if y['不同'] and '【捨去餘數】' in 標 and (鼠 is not None) and (Fraction(鼠.numerator // 鼠.denominator) == x['答']):
                步[-1] = f"［倉鼠雙算］VM＝參考＝{y['鼠值']}（捨去前的商），捨去餘數後＝{x['答']}，和英文讀解一致"
            elif y['不同']:
                標.append('【雙算不同】')
        結.update(答=x['答'], 欄='主', 路=名, 標記=標)
        if (x.get('_原') or {}).get('答們'):
            結['答們'] = [_分數(v) for v in x['_原']['答們']]
        return 結
    if 英 is not None:
        原 = 英.get('_原') or {}
        if 原.get('時刻') is not None:
            步.extend(英['步驟'])
            結.update(時刻=原['時刻'], 時刻分鐘=原['時刻分鐘'], 時刻跨日=原['時刻跨日'], 拒因=英['拒因'])
            if _請求.取('時刻答欄', '1') != '0':
                步.append(f"［時刻答欄］英文讀解（時間帳）答時刻 {原['時刻']}")
                結.update(答=原['時刻'], 欄='主', 路='英文讀解', 拒因='', 標記=標記們(英['步驟']))
            return 結
    if 英 is not None and 英.get('通報答') is not None:
        if any((str(s).startswith('【測試中規則】') for s in 英['步驟'])):
            步.append(f"［通報欄］英文讀解 套測試中訂正規則後算得 {英['通報答']} → 只進通報欄、主答欄拒（規則轉正前不進主答）")
        else:
            步.append(f"［通報欄］英文讀解 算得 {英['通報答']}，但有【丟失】／【未用】→ 照答進通報欄、主答欄拒")
        步.extend(英['步驟'])
        結.update(答=英['通報答'], 欄='通報', 路='英文讀解', 標記=標記們(英['步驟']) + (['【後備逾時】'] if 逾時 else []), 拒因=英['拒因'])
        return 結
    結['拒因'] = next((各[n].get('拒因', '') for n in 主答序 if n in 各 and 各[n].get('判') == '拒'), '')
    if 逾時:
        結['標記'] = ['【後備逾時】']
        結['拒因'] = f"{結['拒因']}；{逾時}" if 結['拒因'] and 逾時 not in 結['拒因'] else 逾時
    return 結

def _外池模():
    import 外池
    return 外池

def 題集(名):
    W = _外池模()
    if 名 == '開發':
        return [(號, q, g, 階) for 半, 階, 號, q, g in W.切半題() if 半 == '開發']
    if 名 == '驗收半':
        return [(號, q, g, 階) for 半, 階, 號, q, g in W.切半題() if 半 == '驗收']
    if 名 == '外池':
        return [(pid, q, g, s) for s, pid, q, g in W.外池題()]
    if 名 in ('隨機開發', '隨機驗收'):
        return _隨機尺(名)
    sys.exit(f'--題集 只接 開發／外池／驗收半／隨機開發／隨機驗收（{名}）')
_只總數 = ('驗收半', '隨機驗收')

def _隨機尺(名):
    import re as _re
    尺 = json.load(open(Path(__file__).resolve().parent / '英文階梯' / '隨機池.json', encoding='utf-8'))
    號們 = 尺['開發' if 名 == '隨機開發' else '驗收']
    要 = set(號們)
    題, 標 = ({}, {})
    p = Path(__file__).resolve().parent / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    for i, l in enumerate(open(p, encoding='utf-8')):
        if l.strip():
            d = json.loads(l)
            k = d.get('id') or f'train-{i}'
            if k in 要:
                題[k] = d['question']
                m = _re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
                標[k] = m.group(1).replace(',', '') if m else None
    return [(k, 題[k], 標[k], 名) for k in 號們]

def 判(答, 標, 步驟=()):
    if 答 is None:
        return '拒'
    if isinstance(答, str):
        import 事件框架_時間帳 as _時間帳
        j = _時間帳.時刻判(答, 標)
        if j is not None:
            return j
    return _外池模()._判({'status': 'ok', 'value': Fraction(答), '過程': list(步驟 or ())}, 標)
_判字 = {'對': 'O', '錯': 'X', '差': 'D', '壞': 'B', '近': 'R'}
_字判 = {'O': '對', 'X': '錯', 'D': '差', 'B': '壞', 'R': '近', '-': '拒'}

def _答數(c):
    return sum((c.get(k, 0) for k in ('對', '錯', '差', '壞', '近')))

def 格(c):
    多 = (f"／捨去體例差 {c['差']}" if c.get('差') else '') + (f"／題壞 {c['壞']}" if c.get('壞') else '') + (f"／四捨五入差 {c['近']}" if c.get('近') else '')
    return f"總 {sum(c.values())}：答 {_答數(c)}／對 {c.get('對', 0)}／錯 {c.get('錯', 0)}{多}／拒 {c.get('拒', 0)}"

def 通格(c):
    多 = (f"／捨去體例差 {c['差']}" if c.get('差') else '') + (f"／題壞 {c['壞']}" if c.get('壞') else '') + (f"／四捨五入差 {c['近']}" if c.get('近') else '')
    return f"答 {_答數(c)}／對 {c.get('對', 0)}／錯 {c.get('錯', 0)}{多}"

def _參(名, 預=None):
    for i, a in enumerate(sys.argv):
        if a == 名 and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if a.startswith(名 + '='):
            return a.split('=', 1)[1]
    return 預

def _排程(做什麼, mb=900, 分=40):
    try:
        sys.path.insert(0, str(團隊))
        import 排程守門
        return 排程守門.守門('引擎線', 做什麼, mb=mb, 分=分)
    except SystemExit:
        raise
    except Exception as e:
        print('（排程守門 沒接上：', type(e).__name__, str(e)[:80], '）', flush=True)
_條件計 = collections.Counter()
_單位明細 = {}

def _記單位(號, q, r, j):
    try:
        import 答案單位 as U
        標 = U.問句單位(q)
        _單位明細[號] = {'答顯示': r.get('答顯示'), '單位': r.get('單位'), '來源': r.get('單位來源'), '標答單位': 標['單位'], '標答狀態': 標['狀態'], '單位判': U.判(q, r, j) if r.get('欄') == '主' else None}
    except Exception:
        pass

def _印單位(名, 號們=None):
    import 答案單位 as U
    紀 = [dict(v, 題號=k) for k, v in _單位明細.items() if 號們 is None or k in 號們]
    行, 清 = U.彙總(紀)
    print(f'  答案單位：{行}')
    if 名 not in _只總數 and 清:
        print('  蒙對查錯清單（數字對、單位錯）：' + '；'.join((f"{x['題號']} 答 {x['答顯示']}／標答單位 {x['標答單位']}" for x in 清[:40])))

def _計(題們, 存=None, 印進度=True, 記測試=False):
    主, 通 = (collections.Counter(), collections.Counter())
    路 = collections.defaultdict(collections.Counter)
    標 = collections.Counter()
    逐 = []
    t0 = time.time()
    for i, (號, q, g, 子) in enumerate(題們):
        r = 解(q)
        j = 判(r['答'], g, r['步驟']) if r['欄'] != '拒' else '拒'
        _記單位(號, q, r, j)
        if r['欄'] == '主':
            主[j] += 1
            路[r['路']][j] += 1
        else:
            主['拒'] += 1
            if r['欄'] == '通報':
                通[j] += 1
                if 記測試:
                    _記測試(r, j, q)
        for t in r['標記']:
            標[t] += 1
        if r.get('條件答案'):
            _條件計['出'] += 1
            with contextlib.suppress(Exception):
                _條件計['中'] += g is not None and any((判(c['答'], g) == '對' for c in r['條件答案']))
        if 存 is not None:
            逐.append({'題號': 號, '子': 子, '標': str(g), '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '判': j, '標記': r['標記'], '各路': r['各路'], **({'條件答案': r['條件答案']} if r.get('條件答案') else {}), **({'單位': _單位明細[號]} if 號 in _單位明細 else {})})
        if 印進度 and (i + 1) % 500 == 0:
            print(f'  …{i + 1}/{len(題們)}（{time.time() - t0:.0f} 秒）', file=sys.stderr, flush=True)
    return (主, 通, 路, 標, 逐)

def 量():
    名 = _參('--題集') or sys.exit('要給 --題集=開發|外池|驗收半|隨機開發|隨機驗收')
    題們 = 題集(名)
    _排程(f'引擎 量 {名}', mb=900, 分=max(5, len(題們) // 150))
    t0 = time.time()
    存 = _參('--存')
    if 名 in _只總數 and 存:
        sys.exit(f'{名}只准看總數，不存逐題')
    主, 通, 路, 標, 逐 = _計(題們, 存=存, 記測試=名 not in _只總數)
    print(f'引擎 {名}（{len(題們)} 題，{time.time() - t0:.0f} 秒）')
    print(f'  主答欄 {格(主)}')
    print(f'  通報欄 {通格(通)}（主答欄拒、英文讀解有算出值但有【丟失】／【未用】）')
    print(f"  條件答案 出現 {_條件計['出']} 題，某分支等於標答 {_條件計['中']} 題（#394 雙解，通報性質、不進主分）")
    with contextlib.suppress(Exception):
        _印單位(名)
    if 名 not in _只總數:
        for k in 主答序:
            if 路.get(k):
                print(f'  主答欄 由 {k} 答：{通格(路[k])}')
        if 標:
            print('  標記：' + '、'.join((f'{k} {v}' for k, v in 標.most_common(12))))
    if 存:
        with open(存, 'w', encoding='utf-8') as f:
            for x in 逐:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
        print(f'  逐題 → {存}')
    print('引擎成績 ' + json.dumps({'題集': 名, '主': dict(主), '通報': dict(通)}, ensure_ascii=False))

def 各路():
    名 = _參('--題集') or sys.exit('要給 --題集=開發|外池')
    if 名 in _只總數:
        sys.exit(f'{名}只准看總數，不跑各路逐題')
    出 = _參('--出') or sys.exit('要給 --出 檔.jsonl')
    只路 = _參('--路')
    題們 = 題集(名)
    依 = _參('--依引擎')
    if 依 and 只路:
        要號 = {d['題號'] for d in map(json.loads, open(依, encoding='utf-8')) if d.get('路') == 只路 or (只路 == '倉鼠雙算' and d.get('路') == '英文讀解' and (d.get('欄') == '主'))}
        題們 = [x for x in 題們 if x[0] in 要號]
    _排程(f"引擎 各路 {名} {只路 or '全'}", mb=900, 分=max(5, len(題們) // 100))
    要 = [只路] if 只路 else list(路名們)
    計 = collections.defaultdict(collections.Counter)
    秒 = collections.Counter()
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for i, (號, q, g, 子) in enumerate(題們):
            行 = {'題號': 號, '子': 子, '標': str(g)}
            英原 = None
            for p in 要:
                t = time.time()
                if p == '倉鼠雙算':
                    try:
                        x = 路_倉鼠雙算(q, 英原)
                    except Exception as e:
                        x = dict(_空('倉鼠雙算', f'例外 {type(e).__name__}: {str(e)[:80]}'), 不同=False)
                else:
                    x = _跑路(p, q)
                    if p == '英文讀解':
                        英原 = x.get('_原')
                秒[p] += time.time() - t
                d = _公開(x)
                d['判分'] = 判(x['答'], g, x['步驟']) if x['判'] == '答' else '拒'
                d['通報判分'] = 判(x['通報答'], g, x['步驟']) if x.get('通報答') is not None else None
                行[p] = d
                計[p][d['判分']] += 1
            f.write(json.dumps(行, ensure_ascii=False) + '\n')
            if (i + 1) % 500 == 0:
                print(f'  …{i + 1}/{len(題們)}（{time.time() - t0:.0f} 秒）', file=sys.stderr, flush=True)
    for p in 要:
        print(f'{名} {p} 單獨：{格(計[p])}（每題 {秒[p] / max(1, len(題們)) * 1000:.0f} 毫秒）')

def 等價():
    引 = _參('--引擎') or sys.exit('要給 --引擎 量存檔')
    檔們 = []
    a = sys.argv
    if '--各路' in a:
        for x in a[a.index('--各路') + 1:]:
            if x.startswith('--'):
                break
            檔們.append(x)
    單 = collections.defaultdict(dict)
    for p in 檔們:
        for l in open(p, encoding='utf-8'):
            d = json.loads(l)
            for k in 路名們:
                if k in d:
                    單[k][d['題號']] = d[k]
    差, 數 = ([], collections.Counter())
    for l in open(引, encoding='utf-8'):
        d = json.loads(l)
        if d['欄'] == '拒':
            continue
        k = d['路']
        s = 單.get(k, {}).get(d['題號'])
        if s is None:
            數[f'{k} 沒有單獨跑的紀錄'] += 1
            continue
        單答 = s['答'] if d['欄'] == '主' else s.get('通報答')
        數[f"{k}（{d['欄']}欄）"] += 1
        if 單答 is None or Fraction(單答) != Fraction(d['答']):
            差.append((d['題號'], k, d['欄'], d['答'], 單答))
        if d['欄'] == '主' and k == '英文讀解' and ('倉鼠雙算' in 單):
            s2 = 單['倉鼠雙算'].get(d['題號'])
            e2 = (d.get('各路') or {}).get('倉鼠雙算')
            if s2 is not None and e2 is not None and (s2.get('判') != e2.get('判') or s2.get('答') != e2.get('答')):
                差.append((d['題號'], '倉鼠雙算', '核對', e2.get('答'), s2.get('答')))
    print('引擎答的題（依路、欄）：' + '、'.join((f'{k} {v}' for k, v in sorted(數.items()))))
    print(f'和該路單獨跑不同：{len(差)} 題')
    for x in 差[:30]:
        print('  ', x)
    sys.exit(1 if 差 else 0)
_尺名 = {'開發': '開發半', '外池': '外池', '驗收半': '驗收半'}

def _快照指紋(*欄):
    data = json.dumps(欄, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def _快照資料():
    夾 = os.environ.get('鎖版資料快照')
    訂正 = os.environ.get('訂正候選檔')
    try:
        副本 = hashlib.sha256(Path(訂正).read_bytes()).hexdigest() if 訂正 else None
        參檔 = 團隊.parent.parent / '團隊參數.json'
        if not 夾:
            try:
                with open(參檔, 'rb') as f:
                    參數 = hashlib.sha256(f.read()).hexdigest()
            except FileNotFoundError:
                參數 = None
            return {'凍結SHA256': None, '訂正副本SHA256': 副本, '團隊參數SHA256': 參數}
        清 = json.loads((Path(夾) / '清單.json').read_bytes())
        共用 = bool(清.get('共用版'))
        if not 清['檔']:
            raise ValueError('凍結資料清單為空')
        檔 = {}
        for 相對, 項 in 清['檔'].items():
            名 = 項['快照檔']
            if not 名 or 名 in ('.', '..') or Path(名).name != 名 or (':' in 名):
                raise ValueError(f'快照檔名不符：{相對}')
            雜 = hashlib.sha256((Path(夾) / 名).read_bytes()).hexdigest()
            if 雜 != 項['sha256']:
                raise ValueError(f'快照內容不符：{相對}')
            檔[相對] = 雜
        指紋 = hashlib.sha256(json.dumps(sorted(檔.items())).encode()).hexdigest()
        if 清['雜湊'] != 指紋[:16]:
            raise ValueError('快照雜湊不符')
        if 共用:
            訂正相對 = '專案/手搓算術/語法模組/英文階梯/訂正候選.jsonl'
            if 副本 is None or 副本 != 檔.get(訂正相對):
                raise ValueError('共用快照與訂正副本不符')
        參數 = 檔.get('團隊參數.json')
        with open(參檔, 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != 參數:
                raise ValueError('團隊參數與凍結資料不符')
        return {'凍結SHA256': 指紋, '訂正副本SHA256': 副本, '團隊參數SHA256': 參數}
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        raise SystemExit(f'引擎快照輸入核對失敗：{exc}') from None
_規則旗 = ('--規則觀察', '--規則尺', '--規則口徑')

def _快照口徑(資料):
    檔 = (Path(__file__), Path(_外池模().__file__))
    環境 = {k: v for k, v in os.environ.items() if not k.startswith('鎖版') and k not in ('MEMSCHED_HELD', '訂正候選檔')}
    旗 = [a for a in sys.argv[2:] if a.startswith('--') and a.split('=', 1)[0] not in ('--出', '--增量基準', '--影響清單', '--快照收據', '--慢題秒', '--逐題逾時', '--引擎覆蓋', '--影子對拍') + _規則旗]
    import G1引擎接線 as G1
    口徑 = ([hashlib.sha256(p.read_bytes()).hexdigest() for p in 檔], sys.executable, sys.version, 旗, 環境, G1.開(), 資料)
    return _快照指紋(*口徑)

def _增量來源(基準, 清單, 新版, 口徑, 資料):
    if not 基準 or not 清單 or (not 新版):
        return (None, '缺基準、已鎖版本或影響清單')
    if not 資料['凍結SHA256']:
        return (None, '缺凍結資料指紋')
    try:
        raw = Path(基準).read_bytes()
        舊 = json.loads(raw)
        計畫 = json.loads(Path(清單).read_text(encoding='utf-8'))
        if not isinstance(舊, dict) or not isinstance(計畫, dict) or (not 舊.get('版')) or 舊.get('未補驗') or (計畫.get('基準版') != 舊['版']) or (計畫.get('目標版') != 新版) or (計畫.get('基準SHA256') != hashlib.sha256(raw).hexdigest()) or (舊.get('快照口徑') != 口徑) or (舊.get('資料指紋') != 資料) or (計畫.get('格式') != '引擎影響清單-v1') or (not isinstance(計畫.get('依據'), str)) or (not 計畫['依據'].strip()) or (not isinstance(計畫.get('影響'), dict)):
            return (None, '版本、快照雜湊、口徑或影響清單不符')
        if 計畫.get('模式') == '詞碼影子' and '--影子對拍' not in sys.argv:
            return (None, '詞碼自動清單只用於影子對拍')
        return ((舊, 計畫['影響']), '')
    except (OSError, ValueError, UnicodeError):
        return (None, '基準或清單讀取失敗')

def _可沿用(來源, 尺, 題們):
    import G1引擎接線 as G1
    if G1.開():
        return {}
    if 尺 == '驗收半' or 來源 is None:
        return {}
    舊, 影響 = 來源
    影 = 影響.get(尺)
    if not isinstance(影, list) or any((not isinstance(i, str) for i in 影)):
        return {}
    ids = {x[0] for x in 題們}
    if len(ids) != len(題們) or not set(影) <= ids:
        return {}
    d = 舊.get(尺)
    if not isinstance(d, dict):
        return {}
    names, 主, 通, 通位, 入, 評分, 作答 = (d.get(k) for k in ('ids', '判', '通報判', '通報位', '題面指紋', '評分指紋', '原始作答'))
    if not all((isinstance(x, list) for x in (names, 入, 評分, 作答))) or any((not isinstance(x, str) for x in names + 入 + 評分)) or len(set(names)) != len(names) or (not all((isinstance(x, str) for x in (主, 通, 通位)))) or (len({len(names), len(主), len(通), len(通位), len(入), len(評分), len(作答)}) != 1) or (not set(主 + 通) <= _字判.keys()) or (not set(通位) <= {'0', '1'}) or any((c != '-' for c, b in zip(通, 通位) if b == '0')):
        return {}
    影 = set(影)
    return {i: (f, grade, a, b if t == '1' else None, r) for i, a, b, t, f, grade, r in zip(names, 主, 通, 通位, 入, 評分, 作答) if i not in 影 and _規事.欄位有效(r)}

def _標答識別(g):
    原 = getattr(g, '原', g)
    return (type(g).__name__, None if 原 is None else str(原), None if g is None else str(g), sorted((str(x) for x in getattr(g, '可', ()))))

def _題面指紋(q, g, 階):
    return _快照指紋(q, _標答識別(g), 階)

def _快照評分口徑():
    W = _外池模()
    return (hashlib.sha256(Path(W.__file__).read_bytes()).hexdigest(), W.評分參數())

def _快照判(q, g, 留答=False, 取規則=False, 取觀察=False):
    if 取規則 and (留答 or 取觀察):
        raise ValueError('只留規則計數時不能輸出逐題原答或觀察')
    with _規事.收集(留答 or 取規則 or 取觀察) as 事件:
        r = 解(q)
    j = 判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
    k = 判(r['答'], g, r['步驟']) if r['欄'] == '通報' else None
    判定 = (_判字.get(j, '-'), _判字.get(k, '-') if k is not None else None)
    if 取規則:
        return (*判定, sorted({e['規則'] for e in 事件}))
    附 = []
    if 留答:
        作答 = {'答': None if r['答'] is None else r['答'] if isinstance(r['答'], str) else str(Fraction(r['答'])), '欄': r['欄'], '步驟旗標': _外池模().評分步驟旗標(r['步驟'] or ()), '事件': 事件}
        附.append(作答)
    if 取觀察:
        from 分層 import 等價檢查 as 對拍
        附.append(對拍.trace(r))
    return (*判定, *附)

def _路秒空():
    return {名: {'次': 0, '秒': 0.0} for 名 in 路名們}

def _計題(q, g, 取覆=False, 留答=False, 取規則=False, 取觀察=False):
    if 取規則 and 取覆:
        raise ValueError('只留規則計數時不能輸出逐題覆蓋')
    global _計時器
    原, _計時器 = (_計時器, _路秒空())
    try:
        總 = time.perf_counter()
        if 取覆:
            import 引擎細選 as 選
            覆 = 選.覆蓋()
            覆.題 = q
            with 覆:
                j, k, *作答 = _快照判(q, g, 留答, 取規則, 取觀察)
            return (j, k, _計時器, time.perf_counter() - 總, 覆.收(), *作答)
        j, k, *作答 = _快照判(q, g, 留答, 取規則, 取觀察)
        return (j, k, _計時器, time.perf_counter() - 總, *作答)
    finally:
        _計時器 = 原

def _工作迴圈():
    out = sys.stdout
    with open(os.devnull, 'w', encoding='utf-8') as sink, contextlib.redirect_stdout(sink):
        if os.environ.get('引擎預熱', '1') != '0':
            _暖身()
        out.write('READY\n')
        out.flush()
        for line in sys.stdin:
            q, 值, 類別, 原標, *選項 = json.loads(line)
            取覆, 留答, 取規則, 取觀察 = (選項 + [False, False, False, False])[:4]
            if 類別 == '_題壞標':
                g = _外池模()._題壞標(值)
                g.原 = Fraction(原標) if 原標 is not None else None
            elif 類別 == '_爭議標':
                g = _外池模()._爭議標(值)
                g.可 = frozenset((Fraction(x) for x in (原標 or '').split('|') if x))
            else:
                g = 值
            out.write(json.dumps(_計題(q, g, bool(取覆), bool(留答), bool(取規則), bool(取觀察)), ensure_ascii=False) + '\n')
            out.flush()

class _快照工作:

    def __init__(self, 秒):
        self.秒 = 秒
        self.p = None
        self.job = None

    def _開(self):
        import subprocess
        cmd = [sys.executable, '-B', '-X', 'utf8']
        if os.environ.get('鎖版跑檔') and os.environ.get('鎖版根'):
            cmd.extend(['-c', "import runpy, sys; sys.argv.pop(0); runpy.run_path(sys.argv[0], run_name='__main__')"])
        cmd.extend([str(Path(__file__).resolve()), *sys.argv[1:], '--引擎工作模式'])
        env = dict(os.environ, PYTHONIOENCODING='utf-8')
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8', env=env, start_new_session=os.name != 'nt', creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        if os.name == 'nt':
            if str(團隊) not in sys.path:
                sys.path.insert(0, str(團隊))
            from 安全啟動 import 新工作, 綁
            self.job = 新工作()
            if not 綁(self.job, self.p):
                self.關()
                raise RuntimeError('引擎 worker 無法加入 Windows Job')

    def 關(self):
        p = self.p
        if p is None:
            return
        if self.job is not None:
            from 安全啟動 import _k32, 收
            收(self.job)
            _k32()[2].CloseHandle(self.job)
            self.job = None
        if os.name != 'nt':
            import signal
            with contextlib.suppress(ProcessLookupError):
                os.killpg(p.pid, signal.SIGKILL)
        if p.poll() is None:
            p.kill()
        p.wait(timeout=5)
        p.stdin.close()
        p.stdout.close()
        self.p = None

    def _等就緒(self):
        import queue
        import threading
        self.預熱秒 = getattr(self, '預熱秒', [])
        p, 讀到, t = (self.p, queue.Queue(maxsize=1), time.perf_counter())

        def 讀():
            try:
                讀到.put(p.stdout.readline())
            except (OSError, ValueError):
                讀到.put('')
        threading.Thread(target=讀, daemon=True).start()
        try:
            raw = 讀到.get(timeout=float(os.environ.get('引擎預熱秒', 600)))
        except queue.Empty:
            raw = ''
        self.預熱秒.append(round(time.perf_counter() - t, 3))
        if raw.strip() != 'READY':
            self.關()
            return False
        return True

    def 跑(self, q, g, 取覆=False, 留答=False, 取規則=False, 取觀察=False):
        import queue
        import threading
        if self.p is None:
            self._開()
            if not self._等就緒():
                return None
        p = self.p
        orig = getattr(g, '原', None)
        if type(g).__name__ == '_爭議標':
            orig = '|'.join(sorted((str(x) for x in getattr(g, '可', ()))))
        line = json.dumps([q, str(g), type(g).__name__, str(orig) if orig is not None else None, 取覆, 留答, 取規則, 取觀察], ensure_ascii=False)
        讀到 = queue.Queue(maxsize=1)

        def 交換():
            try:
                p.stdin.write(line + '\n')
                p.stdin.flush()
                讀到.put(p.stdout.readline())
            except (OSError, ValueError):
                讀到.put('')
        thread = threading.Thread(target=交換, daemon=True)
        thread.start()
        try:
            raw = 讀到.get(timeout=self.秒)
        except queue.Empty:
            self.關()
            thread.join(timeout=1)
            return None
        if not raw:
            self.關()
            raise RuntimeError('引擎 worker 提早退出')
        return json.loads(raw)

def _規則輸出(新版, 資料, 基準, 清單, *其他輸出):
    if not any((a.split('=', 1)[0] in _規則旗 for a in sys.argv[2:])):
        return (None, None, None)
    檔, 尺, 口徑 = (_參(k) for k in _規則旗)
    if not 檔 or 檔.startswith('--') or 尺 not in ('開發半', '外池') or (not 口徑):
        raise SystemExit('規則觀察需同時指定新輸出檔、公開量尺及口徑')
    if not re.fullmatch('[a-f0-9]{40}', 新版) or not 資料.get('凍結SHA256') or 基準 or 清單:
        raise SystemExit('規則觀察需要鎖版、凍結資料及完整重跑')
    from 分層 import 等價檢查 as 對拍
    try:
        對拍.digest(資料['凍結SHA256'], '凍結資料指紋')
        對拍.digest(口徑, '規則觀察口徑')
        路徑 = Path(檔).resolve()
        if 路徑.exists() or any((路徑 == Path(p).resolve() for p in 其他輸出 if p)):
            raise ValueError('規則觀察須使用獨立的新檔')
    except (OSError, ValueError) as e:
        raise SystemExit(str(e)) from None
    return (路徑, 尺, 口徑)

def 快照():
    出 = _參('--出') or sys.exit('要給 --出 檔')
    _排程('引擎 快照（三把尺）', mb=900, 分=60)
    新版 = os.environ.get('鎖版跑', '')
    資料 = _快照資料()
    口徑 = _快照口徑(資料)
    基準, 清單 = (_參('--增量基準'), _參('--影響清單'))
    收, 覆檔 = (_參('--快照收據'), _參('--引擎覆蓋'))
    規檔, 規尺, 規口徑 = _規則輸出(新版, 資料, 基準, 清單, 出, 收, 覆檔)
    來源, 因 = _增量來源(基準, 清單, 新版, 口徑, 資料)
    if (基準 or 清單) and 因:
        print(f'  增量回退全量：{因}', flush=True)
    評分版, 評分參數 = _快照評分口徑()
    存 = {'版': 新版, '快照口徑': 口徑, '資料指紋': 資料, '評分器版本': 評分版, '評分參數': 評分參數}
    摘要 = {'版': 新版, '資料指紋': 資料, '尺': {}, '回退': 因 if 基準 or 清單 else ''}
    if 覆檔 and (基準 or 清單 or (not 新版) or Path(覆檔).exists()):
        raise SystemExit('引擎覆蓋需要鎖版、完整重跑及新的輸出檔')
    覆蓋們 = {}
    詞碼們 = {}
    規則列 = {}
    if 規檔:
        from 分層 import 等價檢查 as 對拍
        規名 = next((名 for 名, 尺 in _尺名.items() if 尺 == 規尺))
        規題 = 題集(規名)
        if not 規題:
            raise SystemExit('規則觀察未完整涵蓋指定量尺')
        規ids = [號 for 號, _, _, _ in 規題]
        規組 = [階 for _, _, _, 階 in 規題] if len(規ids) != len(set(規ids)) else None
        規鍵 = 對拍.規則題序(規ids, 規組)
        if 規組 is not None and 覆檔:
            raise SystemExit('同號跨子集的規則觀察需與引擎覆蓋分開匯出')
    import math
    慢題秒 = float(_參('--慢題秒', 5))
    逾時秒 = float(_參('--逐題逾時', 0))
    if not math.isfinite(慢題秒) or 慢題秒 < 0 or (not math.isfinite(逾時秒)) or (逾時秒 < 0):
        raise SystemExit('慢題秒與逐題逾時須為非負有限數')
    if 逾時秒 and (not 收):
        raise SystemExit('逐題逾時須同時指定 --快照收據')
    worker = _快照工作(逾時秒) if 逾時秒 else None
    待補 = 0
    t0 = time.perf_counter()
    try:
        for 名 in ('驗收半', '開發', '外池'):
            尺 = _尺名[名]
            題們 = 規題 if 規檔 and 名 == 規名 else 題集(名)
            公開 = 名 in ('開發', '外池')
            取覆 = bool(覆檔 and 公開)
            取觀察 = bool(規檔 and 公開 and (尺 == 規尺))
            if 取覆:
                import 引擎細選 as 選
                覆蓋們[尺] = {}
                詞碼們[尺] = 選.詞碼索引({號: q for 號, q, _, _ in 題們})
            可用 = _可沿用(來源, 尺, 題們)
            判字, 通字, 通位, 入, 題文, 評分, 作答們 = ([], [], [], [], [], [], [])
            主, 通 = (collections.Counter(), collections.Counter())
            規則計 = collections.Counter()
            沿用 = 0
            完成號, 分組鍵 = ([], [])
            分組主 = collections.defaultdict(collections.Counter)
            分組通 = collections.defaultdict(collections.Counter)
            路計, 慢, 慢數, 逾時數, 逾時題 = (_路秒空(), [], 0, 0, [])
            for i, (號, q, g, 階) in enumerate(題們):
                if i and i % 500 == 0:
                    print(f'  {尺} …{i}/{len(題們)}（累計 {time.perf_counter() - t0:.0f} 秒）', flush=True)
                if 公開:
                    fp = _題面指紋(q, g, 階)
                    grade = _快照指紋(評分版, 評分參數, _標答識別(g))
                    舊列 = 可用.get(號)
                else:
                    舊列 = None
                if 舊列 and 舊列[:2] == (fp, grade):
                    _, _, j, k, 作答 = 舊列
                    沿用 += 1
                else:
                    if worker:
                        量 = worker.跑(q, g, 取覆, 留答=公開, 取規則=not 公開, 取觀察=取觀察)
                    else:
                        量 = _計題(q, g, 取覆, 留答=公開, 取規則=not 公開, 取觀察=取觀察) if 收 or 取覆 or 取觀察 else None
                    if worker and 量 is None:
                        逾時數 += 1
                        if 公開:
                            逾時題.append(號)
                        continue
                    if 量 is None:
                        j, k, *附 = _快照判(q, g, 留答=公開, 取規則=not 公開)
                    else:
                        j, k, 各路, 這題秒, *附 = 量
                        if 取覆:
                            覆蓋們[尺][號] = 附[0]
                        for 路, 列 in 各路.items():
                            路計[路]['次'] += 列['次']
                            路計[路]['秒'] += 列['秒']
                        if 這題秒 >= 慢題秒:
                            慢數 += 1
                            if 公開:
                                慢.append({'題號': 號, '秒': 這題秒})
                    if 取觀察:
                        規則列[規鍵[i]] = {'題面SHA256': hashlib.sha256(q.encode('utf-8')).hexdigest(), **附.pop()}
                    if 公開:
                        作答 = 附[-1]
                    else:
                        規則計.update(附[-1])
                完成號.append(號)
                分組鍵.append((號, 階))
                主[_字判[j]] += 1
                分組主[階][_字判[j]] += 1
                if k is not None:
                    通[_字判[k]] += 1
                    分組通[階][_字判[k]] += 1
                if 公開:
                    入.append(fp)
                    題文.append(_快照指紋(q, 階))
                    評分.append(grade)
                    作答們.append(作答)
                    判字.append(j)
                    通字.append(k if k is not None else '-')
                    通位.append('1' if k is not None else '0')
            ids = 完成號
            d = {'雜湊': hashlib.sha256('|'.join(ids).encode()).hexdigest()[:16], '計': dict(主), '通報計': dict(通)}
            if 公開:
                d.update(ids=ids, 判=''.join(判字), 通報判=''.join(通字), 通報位=''.join(通位), 題面指紋=入, 題文指紋=題文, 評分指紋=評分, 原始作答=作答們)
            if not 公開:
                d['規則計數'] = dict(規則計)
            d['分組雜湊'] = _快照指紋(分組鍵)
            d['分組計'] = {階: {'計': dict(計), '通報計': dict(分組通[階])} for 階, 計 in 分組主.items()}
            存[尺] = d
            待補 += 逾時數
            摘要['尺'][尺] = {'重跑': len(ids) - 沿用, '沿用': 沿用, '逾時': 逾時數, '慢題數': 慢數, '各路已完成': 路計}
            if 公開:
                摘要['尺'][尺].update(逾時題=逾時題, 慢題=sorted(慢, key=lambda d: -d['秒'])[:20])
            if 逾時數:
                print(f'  {尺}：逐題逾時 {逾時數}，待補驗', flush=True)
            print(f'{尺}：主答欄 {格(主)}；通報欄 {通格(通)}', flush=True)
            if 基準 or 清單:
                print(f'  {尺}：重跑 {len(題們) - 沿用}、沿用 {沿用}', flush=True)
    finally:
        if worker:
            worker.關()
    if 待補:
        存['未補驗'] = 待補
    if 規檔 and (not 待補):
        if 規組 is not None:
            存[規尺]['規則分組'] = 規組
        if list(規則列) != 對拍.判分規則題序(存[規尺]):
            raise SystemExit('規則觀察未完整涵蓋指定量尺')
        存['規則觀察'] = {'尺': 規尺, '逐題SHA256': 對拍.文件指紋(規則列)}
    Path(出).write_text(json.dumps(存, ensure_ascii=False), encoding='utf-8')
    if 覆檔 and (not 待補):
        import 引擎細選 as 選
        選._寫(覆檔, {'格式': 選.SCHEMA, '版': 新版, '快照口徑': 口徑, '快照SHA256': 選._SHA(Path(出).read_bytes()), '尺': 覆蓋們, '詞碼': 詞碼們, '詞碼SHA256': {尺: 選.詞碼指紋(索引) for 尺, 索引 in 詞碼們.items()}})
    if 規檔 and (not 待補):
        with 規檔.open('x', encoding='utf-8') as f:
            json.dump({'格式': 對拍.SCHEMAS['快照'], '版': 新版, '口徑': 規口徑, '題': 規則列, '引擎快照': {'尺': 規尺, '判分SHA256': 對拍.文件指紋(存)}}, f, ensure_ascii=False)
    摘要['秒'] = time.perf_counter() - t0
    摘要['未補驗'] = 待補
    if worker is not None:
        摘要['worker預熱秒'] = getattr(worker, '預熱秒', [])
    if 收:
        Path(收).write_text(json.dumps(摘要, ensure_ascii=False), encoding='utf-8')
    print(f"快照{('待補驗' if 待補 else '完成')}：總 {time.perf_counter() - t0:.0f} 秒", flush=True)
    if 待補:
        raise SystemExit(2)

def _分組比較(舊, 新):
    欄 = '分組計'
    if 欄 not in 舊 or 欄 not in 新:
        return ({}, '一側快照缺分組，只比合計')
    if not 舊.get('分組雜湊') or 舊['分組雜湊'] != 新.get('分組雜湊') or 舊[欄].keys() != 新[欄].keys():
        return ({}, '分組題單不同，無法分組對照')
    return ({名: {'舊': 舊[欄][名]['計'], '新': 新[欄][名]['計'], '通報舊': 舊[欄][名]['通報計'], '通報新': 新[欄][名]['通報計']} for 名 in sorted(舊[欄])}, '')

def _合格減或錯增(舊, 新):
    欄 = ('對', '差', '近')
    return sum((新.get(k, 0) for k in 欄)) < sum((舊.get(k, 0) for k in 欄)) or 新.get('錯', 0) > 舊.get('錯', 0)

def 比():
    a = [x for x in sys.argv[2:] if not x.startswith('--')]
    舊, 新 = (json.load(open(p, encoding='utf-8')) for p in a[:2])
    if 舊.get('未補驗') or 新.get('未補驗'):
        raise SystemExit('快照有逐題逾時，待補驗後才能比')
    名稱 = _字判
    總, 退 = ({}, [])
    for 名 in ('驗收半', '開發半', '外池'):
        o, n = (舊.get(名), 新.get(名))
        if not o or not n:
            總[名] = {'無法對照': '少一邊'}
            continue
        if o['雜湊'] != n['雜湊']:
            總[名] = {'無法對照': '題單不同（切半.json 或外池範圍變了）', '新': n['計']}
            print(f"{名}：題單不同，無法對照（新 {格(collections.Counter(n['計']))}）")
            continue
        c0, c1 = (collections.Counter(o['計']), collections.Counter(n['計']))
        分組, 分組狀態 = _分組比較(o, n)
        分組結果 = {'分組': 分組, '分組狀態': 分組狀態}
        if 名 == '驗收半':
            總[名] = {'舊': dict(c0), '新': dict(c1), '通報舊': o.get('通報計'), '通報新': n.get('通報計'), **分組結果}
            if 分組狀態:
                總[名]['分組舊'] = o.get('分組計')
                總[名]['分組新'] = n.get('分組計')
            print(f"{名}：舊 {格(c0)}｜新 {格(c1)}（{分組狀態 or '分階計數'}）")
            分階退 = False
            for 階, 列 in 分組.items():
                左, 右 = (collections.Counter(列['舊']), collections.Counter(列['新']))
                print(f'  {階}：舊 {格(左)}｜新 {格(右)}')
                if _合格減或錯增(左, 右):
                    退.append(f"驗收半退步〔{階}〕（對 {左['對']}→{右['對']}、錯 {左['錯']}→{右['錯']}、拒 {左['拒']}→{右['拒']}）")
                    分階退 = True
            if not 分階退 and _合格減或錯增(c0, c1):
                退.append(f"驗收半退步（對 {c0['對']}→{c1['對']}、錯 {c0['錯']}→{c1['錯']}）")
            continue
        移, 通移, 壞題 = (collections.Counter(), collections.Counter(), [])
        for i, (x, y) in enumerate(zip(o['判'], n['判'])):
            if x != y:
                k = f'{名稱[x]}→{名稱[y]}'
                移[k] += 1
                if k in ('對→錯', '對→拒', '拒→錯'):
                    壞題.append(o['ids'][i])
        for x, y in zip(o.get('通報判', ''), n.get('通報判', '')):
            if x != y:
                通移[f'{名稱[x]}→{名稱[y]}'] += 1
        總[名] = {'舊': dict(c0), '新': dict(c1), '轉移': dict(移), '通報轉移': dict(通移), '退步題': 壞題[:40], '退步數': len(壞題), **分組結果}
        print(f'{名}：舊 {格(c0)}｜新 {格(c1)}｜轉移 ' + ('、'.join((f'{k} {v}' for k, v in sorted(移.items()))) or '無') + '｜通報欄轉移 ' + ('、'.join((f'{k} {v}' for k, v in sorted(通移.items()))) or '無'))
        if 壞題:
            退.append(f'{名}退步 {len(壞題)} 題')
            print('  退步：' + '、'.join(壞題[:12]))
    print('引擎結果 ' + json.dumps({'退步': 退, '尺': 總}, ensure_ascii=False))
    sys.exit(1 if 退 else 0)

def _只題清單(檔):
    try:
        批們 = json.loads(Path(檔).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as e:
        raise SystemExit(f'只題批清單無法讀取：{e}') from e
    if not isinstance(批們, list) or not 批們:
        raise SystemExit('只題批清單須為非空陣列')
    名們 = set()
    for 批 in 批們:
        if not isinstance(批, dict) or 批.keys() != {'批', '題號'} or (not isinstance(批['批'], str)) or (not 批['批'].strip()) or (not isinstance(批['題號'], list)) or (not 批['題號']) or any((not isinstance(號, str) or not 號.strip() for 號 in 批['題號'])):
            raise SystemExit('每批須有批名與非空題號陣列')
        if 批['批'] in 名們 or len(set(批['題號'])) != len(批['題號']):
            raise SystemExit('批名或批內題號重複')
        名們.add(批['批'])
    return 批們

def _只題判分(池, 要):
    out = {}
    for 號 in 要:
        if 號 not in 池:
            out[號] = None
            continue
        _, q, g, _ = 池[號]
        try:
            r = 解(q)
        except Exception as e:
            out[號] = f'例外:最外層:{type(e).__name__}'
            continue
        if r['欄'] != '主':
            例 = next((f"例外:{名}:{(str(x.get('拒因'))[2:].strip().split(':')[0].split() or ['?'])[0]}" for 名, x in (r.get('各路') or {}).items() if str((x or {}).get('拒因') or '').startswith('例外')), None)
            if 例:
                out[號] = 例
                continue
        if str(g).strip() == '拒':
            out[號] = '該拒而拒' if r['欄'] != '主' else '錯'
            continue
        try:
            out[號] = 判(r['答'], g, r['步驟']) if r['欄'] == '主' else '拒'
            _記單位(號, q, r, out[號])
            if r['欄'] == '通報':
                _記測試(r, 判(r['答'], g, r['步驟']), q)
        except (ValueError, TypeError, ArithmeticError):
            數 = lambda s: [float(x) for x in re.findall('-?\\d+(?:\\.\\d+)?', str(s).replace(',', ' , ').replace(', ', ' '))]
            out[號] = '對' if 數(r['答']) and 數(r['答']) == 數(g) else f"標答無法判（答 {r['答']}／標 {g}）"
    return out

def _公開集池(名們):
    池 = {}
    for 名 in [x.strip() for x in (名們 or '').split(',') if x.strip()]:
        p = Path(__file__).resolve().parent / '分層' / Path(名).name
        if not p.name.startswith('GPT') or p.suffix != '.jsonl':
            raise SystemExit(f'--公開集 只收 分層\\GPT*.jsonl：{名}')
        for l in p.read_text(encoding='utf-8').splitlines():
            if not l.strip():
                continue
            d = json.loads(l)
            號 = d.get('題號') or d.get('id')
            q = d.get('題目') or d.get('question')
            g = d.get('標答') if d.get('標答') is not None else d.get('answer')
            if 號 and q:
                池[號] = (號, q, str(g), None)
    return 池

def 只題():
    出 = _參('--出') or sys.exit('要給 --出 檔')
    指定 = _參('--只題')
    清單 = _參('--批清單')
    if (清單 is not None or '--批清單' in sys.argv) and (not 清單 or 指定 is not None):
        raise SystemExit('請擇一指定 --只題 或 --批清單 檔')
    批們 = _只題清單(清單) if 清單 is not None else None
    池 = {x[0]: x for 名 in ('開發', '外池') for x in 題集(名)}
    池.update(_公開集池(_參('--公開集')))
    if 批們 is None:
        out = _只題判分(池, [x for x in (指定 or '').split(',') if x])
    else:
        out = [{'批': 批['批'], '判分': _只題判分(池, 批['題號'])} for 批 in 批們]
    文字 = json.dumps(out, ensure_ascii=False)
    Path(出).write_text(文字, encoding='utf-8')
    if _單位明細:
        Path(str(出) + '.單位.json').write_text(json.dumps(_單位明細, ensure_ascii=False), encoding='utf-8')
    print(文字)

def 印解(q):
    r = 解(q)
    答 = '—' if r['答'] is None else str(r['答'])
    print(f"答：{答}\u3000欄：{r['欄']}\u3000路：{r['路'] or '—'}\u3000標記：{''.join(r['標記']) or '無'}")
    if r['拒因']:
        print(f"拒因：{r['拒因']}")
    print('步驟：')
    for x in r['步驟']:
        print('  ' + x)
    print('各路：' + '；'.join((f"{k} {v.get('判')}{(' ' + str(v.get('答')) if v.get('答') is not None else '')}" for k, v in r['各路'].items())))
if __name__ == '__main__':
    a = [x for x in sys.argv[1:]]
    cmd = a[0] if a else ''
    _批次 = cmd in ('量', '各路', '等價', '快照', '只題') or '--引擎工作模式' in a
    if '--後備工作模式' in a:
        _後備迴圈()
    elif '--引擎工作模式' in a:
        _工作迴圈()
    elif cmd == '解' and len(a) > 1:
        印解(next((x for x in a[1:] if not x.startswith('--'))))
    elif cmd == '量':
        量()
    elif cmd == '各路':
        各路()
    elif cmd == '等價':
        等價()
    elif cmd == '快照':
        快照()
    elif cmd == '重評':
        import 引擎重評
        引擎重評.主(sys.modules[__name__])
    elif cmd == '快照影響':
        import 引擎細選 as 選
        必 = [_參(名) for 名 in ('--基準', '--覆蓋', '--出')]
        if any((x is None for x in 必)):
            raise SystemExit('快照影響要給 --基準、--覆蓋與--出')
        _排程('引擎快照自動挑題', mb=700, 分=5)
        選.交清單(題集, _題面指紋, *必)
    elif cmd == '比':
        比()
    elif cmd == '只題':
        只題()
    else:
        print(__doc__)
