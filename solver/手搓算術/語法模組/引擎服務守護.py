# -*- coding: utf-8 -*-
import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
MOD = Path(__file__).resolve().parent
sys.path.insert(0, str(MOD))
根 = Path(sys.argv[sys.argv.index('--根') + 1] if '--根' in sys.argv else '__internal__/引擎服務')
公開 = 根 / '連線.json'
自學公開 = 根 / '連線_自學.json'
自學下限MB = 1300
自學恢復MB = 1600
新工作者門檻MB = 1300
舊工作者估MB = 550
工作夾 = 根 / '工作者'
版本庫 = 根 / '版本庫'
LOG = 根 / '守護.log'
狀態檔 = 根 / '守護狀態.json'
鎖版跑 = MOD.parent.parent / '團隊系統' / '鎖版跑.py'
暖身題 = 'Tom has 5 apples. He buys 3 more apples. How many apples does Tom have now?'
NOWIN = 134217728
倉庫 = Path('__internal__/Agent共用')
_標 = ''

def 記(訊):
    行 = f"{time.strftime('%m-%d %H:%M:%S')} {_標}{訊}"
    print(行, flush=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(行 + '\n')

def _參(名, 預):
    a = sys.argv
    return type(預)(a[a.index(名) + 1]) if 名 in a else 預

def _git(*a):
    r = subprocess.run(['git', '-C', str(MOD), *a], capture_output=True, creationflags=NOWIN)
    return r.stdout.decode('utf-8', 'replace').strip() if r.returncode == 0 else None

def HEAD():
    g = 倉庫 / '.git'
    try:
        h = (g / 'HEAD').read_text(encoding='utf-8').strip()
        if not h.startswith('ref: '):
            return h
        ref = h[5:]
        p = g / ref
        if p.exists():
            return p.read_text(encoding='utf-8').strip()
        for ln in (g / 'packed-refs').read_text(encoding='utf-8').splitlines():
            if ln.endswith(' ' + ref):
                return ln.split(' ', 1)[0]
    except OSError:
        pass
    return None

def 可用MB():

    class M(ctypes.Structure):
        _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong), ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong), ('a', ctypes.c_ulonglong), ('b', ctypes.c_ulonglong), ('c', ctypes.c_ulonglong), ('d', ctypes.c_ulonglong), ('e', ctypes.c_ulonglong)]
    m = M()
    m.dwLength = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys // 2 ** 20

def 狀態(檔, timeout=10):
    from 引擎服務 import 呼叫
    try:
        return 呼叫(檔, '/status', {}, timeout=timeout)
    except Exception:
        return None

def _讀狀():
    try:
        return json.loads(狀態檔.read_text(encoding='utf-8'))
    except Exception:
        return {}

def _寫狀(d):
    from 引擎服務 import _換檔
    _換檔(狀態檔, d)

def _python():
    p = Path(sys.executable)
    if p.name.lower().startswith('pythonw'):
        q = p.with_name(p.name.lower().replace('pythonw', 'python'))
        if q.exists():
            return str(q)
    return str(p)

def 開工作者(sha, 前綴='', 等秒=900):
    工作夾.mkdir(parents=True, exist_ok=True)
    檔 = 工作夾 / f'{前綴}{sha[:8]}.json'
    if (s := 狀態(檔)) and s.get('code') == sha:
        return 檔
    檔.unlink(missing_ok=True)
    out = open(工作夾 / f'{前綴}{sha[:8]}.log', 'ab')
    cmd = [_python(), '-B', '-X', 'utf8', str(鎖版跑), f'--版={sha}', str(MOD / '引擎服務.py'), '啟動', '--程式版', sha, '--版本庫', str(版本庫), '--連線檔', str(檔)]
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    env.setdefault('語言服務_開', '1')
    p = subprocess.Popen(cmd, cwd=str(MOD), stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=NOWIN, env=env, close_fds=True)
    記(f'開工作者 {sha[:8]}（pid {p.pid}）')
    t = time.monotonic()
    while time.monotonic() - t < 等秒:
        if p.poll() is not None:
            記(f'工作者 {sha[:8]} 啟動失敗 rc={p.returncode}（看 工作者\\{前綴}{sha[:8]}.log；常見：記憶體排程不給開）')
            return None
        if 檔.exists() and 狀態(檔):
            break
        time.sleep(3)
    else:
        記(f'工作者 {sha[:8]} {等秒} 秒內沒就緒，停掉')
        p.kill()
        return None
    from 引擎服務 import 呼叫
    try:
        r = 呼叫(檔, '/solve', {'question': 暖身題}, timeout=600)['result']
        if r.get('欄') not in ('主', '拒', '通報'):
            raise ValueError(f"欄 {r.get('欄')}")
    except Exception as e:
        記(f'工作者 {sha[:8]} 驗證沒過（{type(e).__name__}: {str(e)[:80]}），停掉')
        停(檔)
        return None
    記(f"工作者 {sha[:8]} 就緒、暖身題 欄={r.get('欄')} 答={r.get('答')}")
    return 檔

def 停(檔):
    from 引擎服務 import 呼叫
    try:
        呼叫(檔, '/stop', {}, timeout=10)
    except Exception:
        pass

def 換公開(檔, 目標=None):
    from 引擎服務 import _換檔
    _換檔(目標 or 公開, json.loads(Path(檔).read_text(encoding='utf-8')))

def _有服務改動(舊, 新):
    from 引擎服務開關 import 相對目錄
    名們 = _git('diff', '--name-only', '--no-renames', '-z', '--relative', 舊, 新, '--', '.')
    if 名們 is None:
        return True
    return any((p.endswith('.py') or (p.startswith(相對目錄 + '/') and p.endswith('.json')) for p in 名們.split('\x00')))

def 規則跟磁碟(檔, s, 狀):
    import 引擎規則資料 as 資料
    from 引擎服務 import _原料, 呼叫
    try:
        raw = _原料(MOD / '英文階梯')
        碟版 = 資料.建版(raw['phrases'], raw['corrections'], raw['cards']).版號
    except Exception as e:
        記(f'讀磁碟規則失敗：{type(e).__name__}: {str(e)[:80]}')
        return
    if 碟版 == s.get('rules') or 碟版 == 狀.get('壞規則'):
        return
    try:
        r = 呼叫(檔, '/publish', dict(raw, previous=s.get('rules')), timeout=600)
        記(f"規則發布 {str(s.get('rules'))[:8]} → {r['rules'][:8]}（程式 {r['code'][:8]}）")
        狀.pop('壞規則', None)
    except Exception as e:
        記(f'規則 {碟版[:8]} 發布被拒（{type(e).__name__}: {str(e)[:120]}）；這份不再重試，等磁碟再改')
        狀['壞規則'] = 碟版

def _閒(s, 狀):
    閒 = s.get('solved') is not None and s.get('solved') == 狀.get('現解數') and (not (s.get('active') or s.get('queued')))
    狀['現解數'] = s.get('solved')
    return 閒

def _一次記(狀, 鍵, 值, 訊):
    if 狀.get(鍵) != 值:
        記(訊)
        狀[鍵] = 值

def _停自學(P, s, 狀, 因):
    記(f"停自學工作者 {str(s.get('code'))[:8]}（{因}；solved {s.get('solved')}）；連線_自學.json 刪掉，客戶端退回主服務")
    停(P)
    P.unlink(missing_ok=True)
    狀.pop('現檔', None)
    狀.pop('現解數', None)

def 巡(狀, 穩定秒, 要MB, 實=None):
    自學 = 實 is not None
    P = 實['公開'] if 自學 else 公開
    前綴 = 實['前綴'] if 自學 else ''
    now = time.time()
    head = HEAD()
    if 自學 and 實.get('主碼'):
        head = 實['主碼']
    s = 狀態(P) if P.exists() else None
    if s and s.get('workers') and (s.get('healthy_workers') == 0) and (not s.get('active')):
        記(f"{P.name} {str(s.get('code'))[:8]} 沒有健康的工作者（workers {s.get('workers')}、healthy 0），停掉、下輪開新")
        停(P)
        return
    留 = []
    for x in 狀.get('退休', []):
        ss = 狀態(x['檔'])
        if ss is None:
            continue
        閒 = ss.get('solved') is not None and ss.get('solved') == x.get('上次') and (not (ss.get('active') or ss.get('queued')))
        忙 = not 閒
        上限 = 7200 if 忙 and 可用MB() >= 1000 else 1800
        if 閒 and x.get('閒輪', 0) >= 1 or now - x['時'] > 上限:
            記(f"停舊工作者 {str(ss.get('code'))[:8]}（{('閒了' if 閒 else f'退休滿 {上限 // 60} 分')}；solved {ss.get('solved')}／上次 {x.get('上次')}、active {ss.get('active')}、閒輪 {x.get('閒輪', 0)}）")
            停(x['檔'])
            if x.get('連公開'):
                time.sleep(3)
                Path(x['檔']).unlink(missing_ok=True)
                if 狀.get('現檔') and Path(狀['現檔']).exists():
                    換公開(狀['現檔'], P)
            continue
        x['閒輪'] = x.get('閒輪', 0) + 1 if 閒 else 0
        x['上次'] = ss.get('solved')
        留.append(x)
    狀['退休'] = 留
    if 自學:
        av = 可用MB()
        if av < (自學恢復MB if 狀.get('暫停記過') else 自學下限MB):
            if s is None:
                _一次記(狀, '暫停記過', '沒開', f'可用記憶體 {av} MB < {自學下限MB}，自學服務暫停（不開新工作者；主服務不受影響）')
            elif _閒(s, 狀):
                _停自學(P, s, 狀, f'可用記憶體 {av} MB < {自學下限MB}，閒了就停')
                狀['暫停記過'] = '停'
            return
        if 狀.pop('暫停記過', None):
            記(f'可用記憶體 {av} MB ≥ {自學下限MB}，自學服務解除暫停')
        if s is not None and 實['主讓'] and _閒(s, 狀):
            _停自學(P, s, 狀, f'主服務待換版、可用記憶體 {av} MB 不夠並行換，自學讓出')
            return
        if s is None and (not 實['主在'] or 實['主讓']):
            _一次記(狀, '讓主記過', head, f"主服務{('不在' if not 實['主在'] else '等記憶體換版')}，自學先不開（主服務優先）")
            return
    if s is None:
        if 留 and 狀.get('現檔') and 狀態(狀['現檔']):
            換公開(狀['現檔'], P)
            return
        if not head:
            記('讀不到 git HEAD，這輪不開')
            return
        if 可用MB() < (自學下限MB if 自學 else 要MB // 2):
            記(f'沒服務，但可用記憶體 {可用MB()} MB 太少，下輪再試')
            return
        檔 = 開工作者(head, 前綴)
        if 檔:
            換公開(檔, P)
            狀['現檔'] = str(檔)
            狀.pop('讓主記過', None)
            記(f'{P.name} → {head[:8]}（原本沒服務）')
        return
    if s.get('code') != head and head:
        if not _有服務改動(s['code'], head):
            規則跟磁碟(P, s, 狀)
            return
        if 自學 and (not 實['主到頭']) and (not 實.get('主碼')):
            _一次記(狀, '讓主記過', head, f'HEAD {head[:8]} 有新程式，主服務還沒換，自學等主服務先換')
            規則跟磁碟(P, s, 狀)
            return
        if 狀.get('待換') != head:
            if not (狀.get('待換') and 狀.get('待換時') and (not _有服務改動(狀['待換'], head))):
                狀['待換時'] = now
            狀['待換'] = head
        if now - 狀['待換時'] < 穩定秒:
            return
        if 可用MB() < 要MB:
            if not 狀.get('缺記憶體記過') == head:
                記(f'HEAD {head[:8]} 有新程式，可用記憶體 {可用MB()} MB < {要MB}，等有空再換')
                狀['缺記憶體記過'] = head
            閒 = s.get('solved') is not None and s.get('solved') == 狀.get('現解數') and (not (s.get('active') or s.get('queued')))
            狀['現解數'] = s.get('solved')
            if now - 狀['待換時'] >= 3 * 穩定秒 and 閒 and (可用MB() + 舊工作者估MB >= 新工作者門檻MB + 600):
                記(f"記憶體不夠並行換：{s['code'][:8]} 閒了，先停舊、下輪在 {head[:8]} 開新")
                停(P)
                if 自學:
                    P.unlink(missing_ok=True)
                return
        else:
            新 = 開工作者(head, 前綴)
            if 新:
                舊檔 = 狀.get('現檔') if 狀.get('現檔') and Path(狀['現檔']).exists() and ((狀態(狀['現檔']) or {}).get('code') == s.get('code')) else None
                連公開 = 舊檔 is None
                if 連公開:
                    舊檔 = str(工作夾 / f"舊_{s['code'][:8]}.json")
                    Path(舊檔).write_bytes(P.read_bytes())
                換公開(新, P)
                狀['現檔'] = str(新)
                狀.setdefault('退休', []).append({'檔': 舊檔, '時': now, '上次': s.get('solved'), '連公開': 連公開})
                記(f"{P.name} {s['code'][:8]} → {head[:8]}（舊的閒下來再停）")
                s = 狀態(P) or s
    規則跟磁碟(P, s, 狀)

def 巡兩個(狀, 穩定秒, 要MB):
    global _標
    _標 = '[主] '
    try:
        巡(狀, 穩定秒, 要MB)
    finally:
        _標 = ''
    if '--無自學' in sys.argv:
        return
    head = HEAD()
    ms = 狀態(公開) if 公開.exists() else None
    主在 = bool(ms)
    主到頭 = 主在 and (ms.get('code') == head or not head or (not _有服務改動(ms['code'], head)))
    主讓 = bool(not 主到頭 and 主在 and (狀.get('待換') == head) and 狀.get('待換時') and (time.time() - 狀['待換時'] >= 穩定秒) and (可用MB() < 要MB))
    _標 = '[自學] '
    try:
        巡(狀.setdefault('自學', {}), 穩定秒, 要MB, {'公開': 自學公開, '前綴': '自學_', '主在': 主在, '主到頭': 主到頭, '主讓': 主讓, '主碼': (ms or {}).get('code')})
    finally:
        _標 = ''

def 主():
    根.mkdir(parents=True, exist_ok=True)
    from 引擎服務 import _服務鎖
    間隔, 穩定秒, 要MB = (_參('--間隔', 60), _參('--穩定秒', 300), _參('--要MB', 1800))
    try:
        with _服務鎖(根 / '守護.lock'):
            記(f'守護啟動（pid {os.getpid()}，間隔 {間隔} 秒）')
            while True:
                狀 = _讀狀()
                try:
                    巡兩個(狀, 穩定秒, 要MB)
                except Exception as e:
                    記(f'巡檢例外 {type(e).__name__}: {str(e)[:160]}')
                _寫狀(狀)
                if '--一次' in sys.argv:
                    return 0
                time.sleep(間隔)
    except RuntimeError as e:
        print(f'守護已在跑：{e}')
        return 0
if __name__ == '__main__':
    sys.exit(主())
