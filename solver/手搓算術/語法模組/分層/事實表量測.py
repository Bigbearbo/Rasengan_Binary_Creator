# -*- coding: utf-8 -*-
import collections
import hashlib
import importlib.util
import json
import os
import pickle
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
_參 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--語法模組=')), None)
MOD = Path(_參).resolve() if _參 else HERE.parent
ROOT = MOD.parents[1]
快取夾 = Path(os.environ.get('事實表快取夾') or '__internal__/事實表快取')
版本 = '事實表量測v1'
NEON題 = Path('__internal__/neon30_題_1218.txt')
NEON基準 = Path('__internal__/neon30_基準_1218.txt')
尺表 = {'公開集': '公開集', '隨機開發': '隨機開發', '換說法4': '分層/英文開發換說法4_Gemini輝達_1216.jsonl', '換說法5': '分層/英文開發換說法5_Gemini輝達_1217.jsonl', '換說法7': '分層/英文開發換說法7_Gemini輝達_1217.jsonl', 'GPT30': '分層/使用者GPT30_1217.jsonl', 'GPT30泛化': '分層/使用者GPT30泛化_1217.jsonl', 'neon30': 'neon30', '對抗': '分層/對抗尺_1218.jsonl', 'Neon全': '分層/Neon全_1219.jsonl'}
小尺 = ('GPT30', 'GPT30泛化', 'neon30', '對抗')
不計環境 = ('MEMSCHED', '鎖版', '實驗小助手批輪', 'PYTHONHASHSEED', 'PYTEST', 'PROMPT', 'TEMP', 'TMP', 'PATH', 'PSMODULEPATH', '事實表快取夾', 'SESSIONNAME', 'LOGONSERVER', 'CLAUDE', 'TERM', '_')
_錄們: list = []
_寫過: set = set()
_裝了 = [False]

def _鉤(事, 參):
    if 事 in ('os.rename', 'os.replace', 'shutil.copyfile', 'shutil.copy', 'shutil.move'):
        try:
            _寫過.add(os.path.abspath(參[1]))
        except Exception:
            pass
        return
    if 事 != 'open':
        return
    try:
        路, 模式 = (參[0], 參[1])
        if not isinstance(路, str):
            return
        寫 = isinstance(模式, str) and any((c in 模式 for c in 'wax+'))
        p = os.path.abspath(路)
        if 寫:
            _寫過.add(p)
            return
        if _錄們 and _算依賴(p):
            for s in _錄們:
                s.add(p)
    except Exception:
        pass

def _算依賴(p):
    low = p.replace('\\', '/')
    if not low.lower().startswith(str(ROOT).replace('\\', '/').lower() + '/'):
        return False
    if '/__pycache__/' in low or '/.git/' in low or low.endswith(('.pyc', '.log', '.lock', '.tmp', '/分層/事實表量測.py')):
        return False
    return True

def 裝追蹤():
    if not _裝了[0]:
        sys.addaudithook(_鉤)
        _裝了[0] = True

class 區:

    def __init__(self):
        self.s = set()

    def __enter__(self):
        _錄們.append(self.s)
        return self.s

    def __exit__(self, *a):
        _錄們.remove(self.s)

def 載入的程式檔():
    out = set()
    for m in list(sys.modules.values()):
        f = getattr(m, '__file__', None)
        if f and f.endswith('.py') and _算依賴(os.path.abspath(f)):
            out.add(os.path.abspath(f))
    return out
_雜湊記: dict = {}
_blob表: dict = {}

def _鎖版blob(sha):
    if sha not in _blob表:
        表 = {}
        r = subprocess.run(['git', '-c', 'core.quotepath=false', 'ls-tree', '-r', '-z', sha, '--', '專案'], cwd=str(ROOT.parent), capture_output=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        for 項 in r.stdout.decode('utf-8', 'replace').split('\x00'):
            if '\t' in 項:
                頭, 路 = 項.split('\t', 1)
                表[路] = 頭.split()[2]
        _blob表[sha] = 表
    return _blob表[sha]

def _檔雜湊(p):
    鎖 = os.environ.get('鎖版跑')
    if 鎖:
        磁 = {os.path.abspath(x) for x in os.environ.get('鎖版磁碟', '').split(os.pathsep) if x}
        b = _鎖版blob(鎖).get('專案/' + _相對(p))
        if b and os.path.abspath(p) not in 磁:
            return 'g' + b
    try:
        st = os.stat(p)
    except OSError:
        return '無'
    k = (p, st.st_mtime_ns, st.st_size)
    if k not in _雜湊記:
        h = hashlib.sha256()
        try:
            with open(p, 'rb') as f:
                for 塊 in iter(lambda: f.read(1 << 20), b''):
                    h.update(塊)
        except FileNotFoundError:
            return '無'
        _雜湊記[k] = h.hexdigest()
    return _雜湊記[k]

def _相對(p):
    try:
        return Path(p).resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return Path(p).as_posix()

def _環境():
    return sorted(((k, v) for k, v in os.environ.items() if not k.upper().startswith(tuple((x.upper() for x in 不計環境)))))
_環0 = [None]

def 指紋(檔們, 附=''):
    if _環0[0] is None:
        _環0[0] = _環境()
    h = hashlib.sha256()
    for p in sorted({_相對(p) for p in 檔們}):
        h.update(p.encode('utf-8'))
        h.update(_檔雜湊(str(ROOT / p)).encode())
    h.update(json.dumps([_環0[0], sys.version, 版本, 附], ensure_ascii=False).encode('utf-8'))
    return h.hexdigest()[:20]

def 寫過記():
    try:
        return set(json.loads((快取夾 / '寫過.json').read_text(encoding='utf-8')))
    except (OSError, ValueError):
        return set()

def 存寫過():
    新 = {_相對(p) for p in _寫過 if _算依賴(p)} | 寫過記()
    if 新:
        快取夾.mkdir(parents=True, exist_ok=True)
        (快取夾 / '寫過.json').write_text(json.dumps(sorted(新), ensure_ascii=False), encoding='utf-8')

def 讀清單(名):
    try:
        排 = 寫過記()
        return {str(ROOT / x) for x in json.loads((快取夾 / f'清單_{名}.json').read_text(encoding='utf-8')) if _算依賴(str(ROOT / x)) and x not in 排}
    except (OSError, ValueError):
        return set()

def 存清單(名, 檔們):
    快取夾.mkdir(parents=True, exist_ok=True)
    排 = 寫過記() | {_相對(p) for p in _寫過}
    現 = {_相對(p) for p in 檔們 if os.path.exists(p) and _相對(p) not in 排}
    舊 = {x for x in json.loads((快取夾 / f'清單_{名}.json').read_text(encoding='utf-8')) if (ROOT / x).exists()} if (快取夾 / f'清單_{名}.json').exists() else set()
    終 = sorted(現 | 舊)
    (快取夾 / f'清單_{名}.json').write_text(json.dumps(終, ensure_ascii=False), encoding='utf-8')
    return {str(ROOT / x) for x in 終}

class _檔鎖:

    def __init__(self, p):
        self.鎖 = Path(str(p) + '.lock')
        self.拿到 = False

    def __enter__(self):
        t0 = time.time()
        while time.time() - t0 < 60:
            try:
                os.close(os.open(str(self.鎖), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                self.拿到 = True
                break
            except FileExistsError:
                try:
                    if time.time() - self.鎖.stat().st_mtime > 120:
                        self.鎖.unlink(missing_ok=True)
                        continue
                except OSError:
                    pass
                time.sleep(0.05)
        return self

    def __exit__(self, *a):
        if self.拿到:
            self.鎖.unlink(missing_ok=True)

class 層:

    def __init__(self, 名, 開):
        self.名, self.開, self.指 = (名, 開, None)
        self.命中 = self.未中 = 0
        self.秒 = 0.0
        self.新 = {}
        self.舊 = {}

    def 設指紋(self, fp):
        self.指 = fp
        p = 快取夾 / f'{self.名}_{fp}.pkl'
        self.舊 = {}
        if self.開 and p.exists():
            try:
                self.舊 = pickle.loads(p.read_bytes())
            except Exception:
                self.舊 = {}

    @staticmethod
    def 鍵(*x):
        return hashlib.sha256(json.dumps(x, ensure_ascii=False, default=repr).encode('utf-8')).hexdigest()[:24]

    def 取(self, k):
        if self.開 and k in self.新:
            self.命中 += 1
            return (True, pickle.loads(self.新[k]))
        if self.開 and k in self.舊:
            self.命中 += 1
            return (True, pickle.loads(self.舊[k]))
        return (False, None)

    def 放(self, k, v, 秒):
        self.未中 += 1
        self.秒 += 秒
        if not self.開:
            return
        try:
            self.新[k] = pickle.dumps(v)
        except Exception:
            pass

    def 存(self, fp, 寫=True):
        if not (self.開 and 寫 and self.新):
            return
        快取夾.mkdir(parents=True, exist_ok=True)
        p = 快取夾 / f'{self.名}_{fp}.pkl'
        with _檔鎖(p):
            合 = {}
            if p.exists():
                try:
                    合 = pickle.loads(p.read_bytes())
                except Exception:
                    合 = {}
            合.update(self.新)
            暫 = p.with_name(f'{p.name}.{os.getpid()}.tmp')
            暫.write_bytes(pickle.dumps(合))
            暫.replace(p)
        舊們 = sorted(快取夾.glob(f'{self.名}_*.pkl'), key=lambda x: x.stat().st_mtime, reverse=True)
        for x in 舊們[6:]:
            x.unlink(missing_ok=True)
_探針 = "\nimport sys, os, json\nsys.path.insert(0, MOD); os.chdir(MOD)\nsys.path.insert(0, HERE)\nimport 事實表量測 as T\nT.裝追蹤()\nwith T.區() as s:\n    __匯入__\n    for q in json.loads(sys.argv[1]):\n        try:\n            __呼叫__\n        except Exception:\n            pass\nT.存寫過()\nprint(json.dumps({'程式': sorted(T.載入的程式檔()), '資料': sorted(s)}))\n"
_探針式 = {'樹': ('import 三線_造表線 as Z', 'if Z.開(): Z.造表(q, [])'), '路線': ('import 引擎', '引擎.解(q)')}

def 探針清單(名, 題們, 快取):
    現 = 讀清單(名)
    記 = 快取夾 / f'探針指紋_{名}.txt'
    if 快取 and (not (現 and 記.exists() and (記.read_text(encoding='utf-8').strip() == 指紋(現)))):
        t0 = time.time()
        現 |= 探針檔(名, 題們)
        排 = 寫過記()
        現 = {p for p in 現 if _相對(p) not in 排}
        快取夾.mkdir(parents=True, exist_ok=True)
        記.write_text(指紋(現), encoding='utf-8')
        return (現, round(time.time() - t0, 1))
    return (現, 0.0)

def 探針檔(名, 題們, 個=12):
    取 = [t['文'] for t in 題們[::max(1, len(題們) // 個)]][:個]
    匯入, 呼叫 = _探針式[名]
    代碼 = f'MOD={str(MOD)!r}\nHERE={str(HERE)!r}\n' + _探針.replace('__匯入__', 匯入).replace('__呼叫__', 呼叫)
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', 代碼, json.dumps(取, ensure_ascii=False)], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900, env=dict(os.environ, 指揮前置量測='1', 結果沿用='0', 引擎後備秒='0', 事實表量測探針='1'), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), cwd=str(MOD))
    try:
        d = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise RuntimeError('樹相關檔探針失敗：' + (r.stdout + r.stderr)[-300:])
    return set(d['程式']) | set(d['資料'])

def _載(名, 檔):
    s = importlib.util.spec_from_file_location(名, MOD / '工具' / 檔)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def neon題():
    題們, 組 = ([], None)
    行們 = [l.strip() for l in NEON題.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    pend = None
    for l in 行們:
        if l.lower().startswith('group '):
            continue
        if l.lower().startswith('answer:'):
            if pend is not None:
                題們.append({'號': f'neon30-{len(題們) + 1:02d}', '文': pend, '標': l.split(':', 1)[1].strip()})
                pend = None
            continue
        pend = l
    return 題們

def 尺題(短):
    if 短 == 'neon30':
        return ('neon30', neon題())
    名 = 尺表[短]
    量 = _載('指揮前置量測', '指揮前置量測.py')
    return (名, 量.尺題(名))

def 讀帳(p):
    d = {}
    for l in open(p, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            d[r['尺'], r['號']] = r
    if not any((k[0] == 'neon30' for k in d)) and NEON基準.exists():
        for l in NEON基準.read_text(encoding='utf-8').splitlines():
            m = __import__('re').match('^(\\d\\d) (對|錯|拒)\\b', l)
            if m:
                d['neon30', f'neon30-{m.group(1)}'] = {'尺': 'neon30', '號': f'neon30-{m.group(1)}', '事實表': {'判': m.group(2), '答': None}}
    return d

def _爭議判():
    try:
        sys.path.append(str(Path(__file__).resolve().parents[3] / '團隊系統'))
        import 爭議題
        return 爭議題.是
    except ImportError:
        return lambda *_: False

def 對照(舊, 新, 只=None):
    out = {'對→錯': [], '對→拒': [], '拒→錯': [], '拒→對': [], '其他': [], '新題': 0, '各尺': {}}
    爭 = _爭議判()
    for k in sorted(新, key=lambda x: (x[0], str(x[1]))):
        if 只 is not None and k not in 只 or 爭(k[1]):
            continue
        b = 新[k]['事實表']['判']
        out['各尺'].setdefault(k[0], collections.Counter())[b] += 1
        if k not in 舊:
            out['新題'] += 1
            continue
        a = 舊[k]['事實表']['判']
        if a == b:
            continue
        類 = f'{a}→{b}'
        (out[類] if 類 in out else out['其他']).append(f'{k[1]}' + ('' if 類 in out else f'（{類}）'))
    return out

def _跑題帳():
    團 = '__internal__/團隊系統'
    if any((k.startswith(('指揮前置_', '通用求解', '教材_', '因果模擬_')) for k in os.environ)) or not os.path.exists(os.path.join(團, '版本指紋.py')):
        return None
    try:
        import importlib.util as U
        s = U.spec_from_file_location('帳_Space回歸', os.path.join(團, 'Space回歸.py'))
        S = U.module_from_spec(s)
        s.loader.exec_module(S)
        鎖, 根 = (os.environ.get('鎖版跑'), str(ROOT.parent))
        無窗 = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

        def 紋於(類, 物):
            r = subprocess.run([sys.executable, '-B', '-X', 'utf8', os.path.join(團, '版本指紋.py'), 類, 物], capture_output=True, env={k: v for k, v in os.environ.items() if not k.startswith('鎖版')} | {'PYTHONIOENCODING': 'utf-8'}, creationflags=無窗)
            if r.returncode:
                raise RuntimeError(r.stderr.decode('utf-8', 'replace')[-80:])
            return r.stdout.decode('utf-8').split()[0]

        def 現():
            return 紋於('提交', 鎖) if 鎖 else 紋於('樹', 根)
        號 = 鎖 or subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=根, capture_output=True, text=True, creationflags=無窗).stdout.strip()
        名 = '主線' if 鎖 else {'agent共用': '主線', 'agent共用_測試版': '測試版'}.get(os.path.basename(根).lower(), os.path.basename(根))
        紋 = 現()
        return (S, 現, 紋, f'{名} {號[:9]}' + ('' if 鎖 or 紋於('提交', 號) == 紋 else '＋未提交'))
    except Exception as e:
        print(f'（跑題帳開不了，照量不入帳：{type(e).__name__} {str(e)[:80]}）')
        return None

def _雲端先跑(題們, 出帳, 題帳, 標籤, 記, 機):
    if 題帳 is None:
        記(f'【退回本機】{機} 沒用：算不出版本指紋，或設了改行為的環境變數')
        return {}
    入, 出 = (str(出帳) + '.雲入.json', str(出帳) + '.雲果.jsonl')
    環 = {k: os.environ[k] for k in ('結果沿用', '引擎後備秒', '指揮前置量測', '指揮前置_樹讀者')}
    檔 = {尺: str(MOD / v) for 尺, v in 尺表.items() if v.endswith('.jsonl')}
    檔 |= {尺表[k]: v for k, v in 檔.items()}
    Path(入).write_text(json.dumps({'根': str(ROOT.parent), '紋': 題帳[2], '標籤': 標籤 or '抽樣', '環': 環, '題': [{'號': t['號'], '尺': 名, '檔': 檔.get(名), '文': t['文']} for 名, t in 題們]}, ensure_ascii=False), encoding='utf-8')
    Path(出).unlink(missing_ok=True)
    r = subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(ROOT / '團隊系統' / 'Space實驗.py'), *(['Colab'] if 機 == 'Colab' else []), '量', 入, 出], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), env={k: v for k, v in os.environ.items() if k not in 環})
    末 = ''
    for l in r.stdout:
        末 = l.strip() or 末
        記(f'〔{機}〕' + l.rstrip())
        sys.stdout.flush()
    果 = {}
    from fractions import Fraction
    型 = {'Fraction': Fraction, 'int': int, 'float': float}
    if os.path.exists(出):
        for l in open(出, encoding='utf-8'):
            try:
                x = json.loads(l)
            except ValueError:
                continue
            事 = x['果']
            if 事.get('答') is not None:
                事['答'] = 型.get(x['答型'], str)(事['答'])
            果[x['文']] = {'事': 事, '末路': x['末路'], '末各源': x['末各源']}
    if r.wait():
        記(f'【退回本機】{機} 沒跑完（{末[:200]}）；已收 {len(果)} 題照用，其餘本機跑')
    return 果

def 量(尺們, 出帳, 基準=None, 快取=True, 樹讀者='全部', 優先題=(), 前=None, 記=print, 標籤='', 選題=None, 比路線=True, 機='本機'):
    題帳 = _跑題帳()
    裝追蹤()
    os.chdir(MOD)
    sys.path.insert(0, str(MOD))
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1', '指揮前置_樹讀者': 樹讀者})
    跑 = _載('跑檔', '跑檔.py')
    t00 = time.time()
    秒 = collections.OrderedDict()
    t1 = time.time()
    全 = []
    for 短 in 尺們:
        名, 題們 = 尺題(短)
        題們 = 題們[:前] if 前 else 題們
        全 += [(名, t) for t in 題們 if 選題 is None or (名, t['號']) in 選題]
    秒['讀題'] = round(time.time() - t1, 1)
    記(f"讀題 {len(全)} 題，{秒['讀題']} 秒")
    舊帳 = 讀帳(基準) if 基準 else {}
    t1 = time.time()
    _環0[0] = _環境()
    探題 = [t for _, t in 全 if t]
    樹檔, 秒['樹探針'] = 探針清單('樹', 探題, 快取)
    路清單, 秒['路線探針'] = (讀清單('路線'), 0.0)
    事清單 = 讀清單('事實表')
    開始雜湊 = {p: _檔雜湊(p) for p in 事清單 | 路清單 | 樹檔 if os.path.exists(p)}
    L事 = 層('事實表', 快取)
    L事.設指紋(指紋(事清單))
    L樹 = 層('樹', 快取)
    L樹.設指紋(指紋(樹檔))
    L路 = 層('路線', False)
    L路.設指紋(指紋(路清單))
    雲 = {}
    if 機 in ('Space實驗', 'Colab'):
        t1 = time.time()
        雲 = _雲端先跑(全, 出帳, 題帳, 標籤, 記, 機)
        秒[機] = round(time.time() - t1, 1)
    import 指揮前置 as 指
    try:
        import 三線_造表線 as Z
        原造表 = Z.造表

        def 造表快(題, *a, **kw):
            k = L樹.鍵(題, repr(a), repr(sorted(kw.items())))
            中, v = L樹.取(k)
            if 中:
                return v
            t0 = time.time()
            v = 原造表(題, *a, **kw)
            L樹.放(k, v, time.time() - t0)
            return v
        Z.造表 = 造表快
    except Exception as e:
        記(f'樹層沒接上：{type(e).__name__}')
    事果, 路果 = ({}, {})
    原事實表答 = 指.事實表答

    def 事實表答快(q):
        k = L事.鍵(q)
        中, v = (True, 雲[q]) if q in 雲 else L事.取(k)
        if 中:
            指.末路[:] = v['末路']
            指.末各源[:] = v.get('末各源', [])
            return v['事']
        t0 = time.time()
        r = 原事實表答(q)
        L事.放(k, {'事': r, '末路': list(指.末路), '末各源': list(指.末各源)}, time.time() - t0)
        return r
    指.事實表答 = 事實表答快

    def 階段A(題們):
        前 = 載入的程式檔()
        with 區() as s:
            for 名, t in 題們:
                r = 指.事實表答(t['文'])
                事果[名, t['號']] = {'事': r, '末路': list(指.末路)}
        事讀.update(s)
        後 = 載入的程式檔()
        事載.update(後 if not 事載 else 後 - 前)

    def 階段B(題們):
        if not 比路線:
            for 名, t in 題們:
                路果[名, t['號']] = {'欄': None, '答': None}
            return
        import 引擎
        with 區() as s:
            for 名, t in 題們:
                k = L路.鍵(t['文'])
                中, v = L路.取(k)
                if not 中:
                    t0 = time.time()
                    try:
                        v = 引擎.解(t['文'])
                    except Exception as e:
                        v = {'欄': '例外', '拒因': type(e).__name__}
                    L路.放(k, v, time.time() - t0)
                路果[名, t['號']] = v
        路讀.update(s)
    事讀, 路讀, 事載 = (set(), set(), set())
    優先 = set(優先題)
    先 = [(n, t) for n, t in 全 if t['號'] in 優先 or n in {尺表[x] for x in 小尺}]
    先鍵 = {(n, t['號']) for n, t in 先}
    後 = [(n, t) for n, t in 全 if (n, t['號']) not in 先鍵]

    def 列們(題們):
        out = {}
        for 名, t in 題們:
            v = 事果[名, t['號']]
            事, 路, 標 = (v['事'], 路果[名, t['號']], t['標'])
            if 事['判'] == '答':
                判 = '答' if 標 is None else '對' if 跑._同(事['答'], 標) else '錯'
            else:
                判 = '拒'
            比 = 指.比對(事, 路)
            out[名, t['號']] = {'號': t['號'], '尺': 名, '事實表': {'判': 判, '答': None if 事['答'] is None else str(事['答']), '類': 事['類'], '因': 事['因'][:200], '表': 事['表'], '答者': 事.get('答者') or (指.答者(事) if hasattr(指, '答者') else '')}, '路線': {'欄': 路.get('欄'), '答': None if 路.get('答') is None else str(路.get('答'))}, '比對': 比, '警告': 比 == '答案不同'}
        return out
    初判 = None
    if 先 and 後:
        t1 = time.time()
        階段A(先)
        階段B(先)
        秒['初判段'] = round(time.time() - t1, 1)
        初列 = 列們(先)
        初判 = {'題數': len(先), '秒': 秒['初判段'], **{k: v for k, v in 對照(舊帳, 初列).items() if k != '各尺'}, '各尺': {k: dict(v) for k, v in 對照(舊帳, 初列)['各尺'].items()}}
        記(f"初判 {len(先)} 題 {秒['初判段']} 秒：對→錯 {len(初判['對→錯'])}、對→拒 {len(初判['對→拒'])}、拒→對 {len(初判['拒→對'])}")
    t1 = time.time()
    階段A(後 if 初判 else 全)
    秒['事實表段（其餘）'] = round(time.time() - t1, 1)
    t1 = time.time()
    階段B(後 if 初判 else 全)
    秒['路線段（其餘）'] = round(time.time() - t1, 1)
    全列 = 列們(全)
    Path(出帳).parent.mkdir(parents=True, exist_ok=True)
    with open(出帳, 'w', encoding='utf-8') as f:
        for 名, t in 全:
            f.write(json.dumps(全列[名, t['號']], ensure_ascii=False) + '\n')
    路計 = collections.Counter()
    for 名, t in 全:
        r = 全列[名, t['號']]['事實表']['判']
        if r in ('對', '錯', '答'):
            m = 事果[名, t['號']]['末路']
            路計[f"{(m[0] if m else '前段')}·{r}"] += 1
    存寫過()
    排 = 寫過記()
    事新清單 = 事清單 | {p for p in 事讀 | 事載 if p not in _寫過 and _相對(p) not in 排}
    路新清單 = 路清單 | {p for p in 路讀 if p not in _寫過 and _相對(p) not in 排}
    結束雜湊 = {p: _檔雜湊(p) for p in 開始雜湊}
    改檔 = sorted((_相對(p) for p in 開始雜湊 if 結束雜湊.get(p) != 開始雜湊[p]))
    if 改檔:
        記('量測中改檔：' + '、'.join(改檔[:6]) + '；本輪結果不寫快取')
    if 題帳 and (not 改檔) and (題帳[1]() == 題帳[2]):
        try:
            S, _, 紋, 版名 = 題帳
            c = S._庫()
            S.記名(c, 紋, 版名)
            for 名, t in 全:
                e = 全列[名, t['號']]['事實表']
                if e['判'] in ('對', '錯', '拒'):
                    S.入帳(c, 紋, t['文'], {'verdict': e['判'], 'answer': e['答'], 'gold': str(t['標']), 'column': e['答者'], 'reason': e['因'], 'hw': 機 if t['文'] in 雲 else '本機'})
            c.commit()
            c.close()
            記(f'結果已寫進跑題帳（{版名}，{紋}）')
        except Exception as e:
            記(f'跑題帳沒寫成：{type(e).__name__} {str(e)[:80]}')
    if 快取:
        事終, 樹終 = (存清單('事實表', 事新清單), 存清單('樹', 樹檔))
        寫 = not 改檔
        L事.存(指紋(事終), 寫)
        L樹.存(指紋(樹終), 寫)
        if 比路線:
            路終 = 存清單('路線', 路新清單)
            L路.存(指紋(路終), 寫)
    各尺秒 = collections.Counter()
    報 = {'標籤': 標籤, '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '題數': len(全), '快取': 快取, '總秒': round(time.time() - t00, 1), '分段秒': dict(秒), '快取層': {L.名: {'命中': L.命中, '未中': L.未中, '未中真算秒': round(L.秒, 1), '指紋': L.指, '檔數': len({'事實表': 事清單, '樹': 樹檔, '路線': 路清單}[L.名])} for L in (L事, L樹, L路)}, 'Space實驗題數': sum((t['文'] in 雲 for _, t in 全)), '路計': dict(路計), '量測中改檔': 改檔, '初判': 初判, '各尺判': {n: dict(collections.Counter((r['事實表']['判'] for (nn, _), r in 全列.items() if nn == n))) for n in dict.fromkeys((n for n, _ in 全))}}
    if 基準:
        對 = 對照(舊帳, 全列)
        報['對照'] = {'基準': str(基準), **{k: 對[k] for k in ('對→錯', '對→拒', '拒→錯', '拒→對', '其他', '新題')}}
    Path(str(出帳) + '.耗時.json').write_text(json.dumps(報, ensure_ascii=False, indent=1), encoding='utf-8')
    return 報

def 帳相同(a, b, 嚴=False):
    A, B = (讀帳(a), 讀帳(b))

    def 鍵(r):
        if r is None:
            return None
        事 = r['事實表']
        return (事.get('判'), 事.get('答'), 事.get('類'), r.get('路線'), r.get('比對')) if not 嚴 else r
    return [k for k in sorted(set(A) | set(B), key=str) if 鍵(A.get(k)) != 鍵(B.get(k))]

def main(a):
    if a[:1] == ['比'] and len(a) == 3:
        舊, 新 = (讀帳(a[1]), 讀帳(a[2]))
        c = 對照(舊, 新)
        for k in ('對→錯', '對→拒', '拒→對', '其他'):
            print(k, len(c[k]), c[k][:20])
        print('新題', c['新題'])
        for 尺, v in c['各尺'].items():
            print(尺, dict(v))
        return 1 if c['對→錯'] or c['對→拒'] else 0
    if a[:1] == ['跑']:
        kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
        if '--出' not in kv:
            raise SystemExit('要給 --出=帳.jsonl')
        尺們 = kv['--尺'].split(',') if '--尺' in kv else list(尺表)
        選 = None
        if '--選題檔' in kv:
            選 = {tuple(x) for x in json.loads(Path(kv['--選題檔']).read_text(encoding='utf-8'))}
        報 = 量(尺們, kv['--出'], kv.get('--基準'), '--不快取' not in a, kv.get('--樹讀者', '全部'), [x for x in kv.get('--受影響題', '').split(',') if x], int(kv['--前']) if '--前' in kv else None, 標籤=kv.get('--標籤', ''), 選題=選, 比路線='--不比路線' not in a, 機=kv.get('--機', '本機'))
        print(json.dumps({k: v for k, v in 報.items() if k not in ('初判',)}, ensure_ascii=False, indent=1))
        return 1 if 有退步(報.get('對照')) else 0
    return 流水線(a)

def 有退步(c):
    return bool(c and (c['對→錯'] or c['對→拒'] or c['拒→錯']))
正分層 = Path('__internal__/分層')
倉 = Path('__internal__/Agent共用')
團隊系統 = Path('__internal__/團隊系統')
工具檔 = 正分層 / '事實表量測.py'
佇列檔 = 正分層 / '實驗小助手_事實表待批.jsonl'
回條檔 = 正分層 / '實驗小助手_事實表回條.jsonl'
狀態檔 = 正分層 / '實驗小助手_事實表狀態.json'
白板回條 = Path('__internal__/實驗小助手_事實表回條.md')
帳夾 = Path('__internal__/事實表帳')
單程序MB = 900
CNW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

def _記(*x):
    print(time.strftime('%m-%d %H:%M'), *x, flush=True)

def _git(*a):
    r = subprocess.run(['git', '-c', 'core.quotepath=false', *a], cwd=str(倉), capture_output=True, creationflags=CNW)
    return r.stdout.decode('utf-8', 'replace').strip() if r.returncode == 0 else ''

def 讀狀態():
    try:
        return json.loads(狀態檔.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}

def 存狀態(d):
    暫 = 狀態檔.with_suffix('.tmp')
    暫.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    暫.replace(狀態檔)

def _活著(pid):
    import ctypes
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(4096, False, int(pid))
    if not h:
        return ctypes.get_last_error() == 5
    try:
        code = ctypes.c_ulong()
        k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(code))
        return code.value == 259
    finally:
        k.CloseHandle(ctypes.c_void_p(h))

def 推播(說, 鍵):
    try:
        r = subprocess.run([sys.executable, '-X', 'utf8', str(團隊系統 / '提醒.py'), '加', '--給', 'Claude', '--何時', time.strftime('%m-%d %H:%M'), '--說', 說[:900], '--急', '急' if re.search('對→錯 [1-9]', 說) else '一般', '--合併鍵', 鍵, '--開單人', '實驗小助手事實表量測'], capture_output=True, text=True, errors='replace', timeout=60, creationflags=CNW)
        return (r.stdout or r.stderr or '').strip()[:200]
    except Exception as e:
        return f'推播失敗：{e}'

def _加行(檔, d):
    with open(檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')

def _讀行們(檔):
    try:
        return [json.loads(l) for l in Path(檔).read_text(encoding='utf-8').splitlines() if l.strip()]
    except (OSError, ValueError):
        return []

def 寫回條(r):
    r = {'時間': time.strftime('%Y-%m-%d %H:%M:%S'), **r}
    _加行(回條檔, r)
    st = 讀狀態()
    行 = ['# 實驗小助手 事實表路回條（自動寫；線長讀這份就好）', '']
    if st.get('最後全尺通過版'):
        行 += [f"**最後全尺通過版：`{st['最後全尺通過版'][:9]}`**（{st.get('通過時間', '')}；帳 {st.get('通過帳', '')}；各尺判 {st.get('通過各尺', '')}）", 'Space／GitHub 發布只用這個版。這之後的提交沒量過或未過，不發布。', '']
        if st.get('通過軟門檻'):
            s = st['通過軟門檻']
            行 += [f"（軟門檻通過：對固定基準累計 對→拒 {s.get('累計')}／上限 {s.get('上限')}：{'、'.join(s.get('題', [])[:12])}；記在 白板\\全尺變化帳.jsonl，之後全尺自動複查，同拒因群 ≥5 題才開單）", '']
    else:
        行 += ['**最後全尺通過版：（尚未設起點）**', '']
    if st.get('未過'):
        行 += ['## 未過（要修；修好提交後守候會自動重量，也可 `實驗小助手.py 事實表 放行 <版>`）']
        for sha, u in st['未過'].items():
            行.append(f"- `{sha[:9]}` {u.get('時間', '')}：對→錯 {u.get('對→錯數')}、對→拒 {u.get('對→拒數')}、拒→錯 {u.get('拒→錯數')}；元凶：{u.get('元凶說', '（未二分）')}；例：{'、'.join(u.get('例', [])[:6])}")
        行.append('')
    行 += ['## 最近回條（新→舊）']
    for x in reversed(_讀行們(回條檔)[-12:]):
        行.append(f"- {x['時間']} {x.get('類', '')} {x.get('標籤', '')} 版 {str(x.get('版', ''))[:9]}｜{x.get('結論', '')}｜對→錯 {len(x.get('對→錯', []))}／對→拒 {len(x.get('對→拒', []))}／拒→錯 {len(x.get('拒→錯', []))}／拒→對 {x.get('拒→對數', 0)}｜{x.get('秒', '')} 秒｜{x.get('各尺判', '')}")
        if x.get('新路') is not None:
            新, 舊 = (x['新路'], x.get('舊路') or {})
            行.append(f"  - 新路（事實表）對 {新.get('對', 0)}／錯 {新.get('錯', 0)}｜舊路（後備）對 {舊.get('對', 0)}／錯 {舊.get('錯', 0)}" + (f"｜舊路錯（不擋）{'、'.join(x.get('舊路錯', [])[:12])}" if x.get('舊路錯') else ''))
    白板回條.write_text('\n'.join(行) + '\n', encoding='utf-8')

def _各尺簡(報):
    return '／'.join((f"{k.split('/')[-1][:8]} {v.get('對', 0)}" for k, v in (報.get('各尺判') or {}).items()))

def 登記(基準帳, 出帳, 標籤, 受影響題=(), 版='磁碟', 樹讀者='全部', 比路線=False):
    工 = {'類': '登記', 'id': f'{標籤}-{int(time.time())}', '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '標籤': 標籤, '基準帳': 基準帳, '出帳': 出帳, '受影響題': list(受影響題), '版': 版, '樹讀者': 樹讀者, '比路線': 比路線}
    _加行(佇列檔, 工)
    return 工['id']

def 待辦登記():
    行 = _讀行們(佇列檔)
    完 = {x['id'] for x in 行 if x.get('類') == '完成'}
    return [x for x in 行 if x.get('類') == '登記' and x['id'] not in 完]

def _命令(版, 參):
    相 = '分層/事實表量測.py'
    if not 版 or 版 == '磁碟':
        return [sys.executable, '-B', '-X', 'utf8', str(HERE / '事實表量測.py'), '跑', *參]
    return [sys.executable, '-B', '-X', 'utf8', str(團隊系統 / '鎖版跑.py'), f'--版={版}', f'--磁碟={相}', 相, '跑', *參]

def 量版(版, 出, 基準, 標籤, 選題=None, 比路線=True, 樹讀者='全部', 受影響題=(), 逾時=4 * 3600, 機='本機'):
    帳夾.mkdir(parents=True, exist_ok=True)
    參 = [f'--出={出}', f'--標籤={標籤}', f'--樹讀者={樹讀者}']
    if 基準:
        參.append(f'--基準={基準}')
    if 受影響題:
        參.append('--受影響題=' + ','.join(受影響題))
    if not 比路線:
        參.append('--不比路線')
    if 機 != '本機':
        參.append(f'--機={機}')
    if 選題 is not None:
        sf = Path(str(出) + '.選題.json')
        sf.write_text(json.dumps(sorted(選題), ensure_ascii=False), encoding='utf-8')
        參.append(f'--選題檔={sf}')
    Path(str(出) + '.耗時.json').unlink(missing_ok=True)
    log = open(str(出) + '.log', 'w', encoding='utf-8')
    try:
        subprocess.run(_命令(版, 參), cwd=str(HERE.parent if not 版 or 版 == '磁碟' else 正分層.parent), stdout=log, stderr=subprocess.STDOUT, timeout=逾時, creationflags=CNW, env=dict(os.environ, PYTHONHASHSEED='0'))
    except subprocess.TimeoutExpired:
        return None
    finally:
        log.close()
    try:
        return json.loads(Path(str(出) + '.耗時.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None

def _壞題們(對):
    return [('對→錯', 對['對→錯']), ('對→拒', 對['對→拒']), ('拒→錯', 對['拒→錯'])]

def _全壞號(對):
    return {x for _, 清 in _壞題們(對) for x in 清}

def 相關提交(基, 頭):
    if str(ROOT / '團隊系統') not in sys.path:
        sys.path.append(str(ROOT / '團隊系統'))
    import 版本指紋 as 指
    讀, 夾 = 指._範圍()
    自長 = 指._自長()
    out = _git('log', '--reverse', '--format=@@%H', '--name-only', f'{基}..{頭}', '--', '專案')
    cs, cur = ([], None)
    for l in out.splitlines():
        if l.startswith('@@'):
            cur = l[2:]
            cs.append([cur, False])
        elif cur and l.strip().startswith('專案/') and 指._要(l.strip()[len('專案/'):], 讀, 夾, 自長):
            cs[-1][1] = True
    return [c for c, 相 in cs if 相]

def 二分提交(基準帳, 良版, 壞版, 壞題, 標籤, 記=_記):
    cs = 相關提交(良版, 壞版)
    if not cs or cs[-1] != 壞版:
        cs.append(壞版)
    不確定 = [False]
    基 = 讀帳(基準帳)

    def 判壞(sha, qs):
        出 = 帳夾 / f'二分_{標籤}_{sha[:8]}_{len(qs)}_{abs(hash(tuple(sorted(qs)))) % 10 ** 6}.jsonl'
        報 = 量版(sha, 出, 基準帳, f'{標籤}二分', 選題=set(qs), 比路線=False, 逾時=3600)
        if 報 is None or '對照' not in 報:
            不確定[0] = True
            return set()
        壞 = _全壞號(報['對照'])
        return {q for q in qs if q[1] in 壞}
    out = {}

    def 找(qs, lo, hi):
        if not qs:
            return
        if hi - lo == 1:
            for q in qs:
                out[q] = cs[hi]
            return
        mid = (lo + hi) // 2
        壞 = 判壞(cs[mid], qs)
        記(f'二分 {cs[mid][:8]}：{len(壞)}／{len(qs)} 題已壞')
        找([q for q in qs if q in 壞], lo, mid)
        找([q for q in qs if q not in 壞], mid, hi)
    找(sorted(壞題), -1, len(cs) - 1)
    return (out, 不確定[0], cs)

def _作者說(sha):
    return _git('log', '-1', '--format=%h %an：%s', sha)[:100]
軟門檻檔 = 正分層 / '事實表軟門檻基準.json'

def _軟讀():
    try:
        return json.loads(軟門檻檔.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None

def _軟門檻(對, 出):
    基 = _軟讀()
    if not 基 or not Path(基.get('帳', '')).exists():
        return None
    新錯 = 對['對→錯'] + 對['拒→錯']
    if 新錯 and len(對['拒→對']) < 10 * len(新錯):
        return {'過': False, '累計': None, '上限': None, '題': [], '因': f"新錯 {len(新錯)}、多答對只有 {len(對['拒→對'])}（要 10 倍）"}
    新 = 讀帳(出)
    累 = 對照(讀帳(基['帳']), 新)['對→拒']
    上限 = int(len(新) * float(基.get('上限比', 0.005)))
    return {'過': len(累) <= 上限, '累計': len(累), '上限': 上限, '題': 累, '基準版': 基.get('版', '')[:9], '新錯': 新錯, '多對': len(對['拒→對'])}
變化帳檔 = Path('__internal__/全尺變化帳.jsonl')

def _拒因群(因):
    s = str(因 or '（無拒因）').split('：')[0]
    s = __import__('re').sub('\\d+(?:\\.\\d+)?|「[^」]*」|\'[^\']*\'|\\"[^\\"]*\\"', '', s)
    return s.strip()[:40] or '（無拒因）'

def 更新變化帳(軟, 版, 出, 元凶說=''):
    新 = {k[1]: r for k, r in 讀帳(出).items()}
    舊們 = []
    if 變化帳檔.exists():
        舊們 = [json.loads(l) for l in 變化帳檔.read_text(encoding='utf-8').splitlines() if l.strip()]
    在 = {x['題號']: x for x in 舊們}
    for x in 舊們:
        if x.get('狀態') == '拒' and x['題號'] in 新 and (新[x['題號']]['事實表']['判'] == '對'):
            x['狀態'] = f'已自己好了（{str(版)[:9]}）'
    for q in (軟 or {}).get('題', []):
        if q in 在 and 在[q].get('狀態') == '拒':
            continue
        e = (新.get(q) or {}).get('事實表') or {}
        x = {'題號': q, '尺': (新.get(q) or {}).get('尺'), '變於版': str(版)[:9], '時間': time.strftime('%m-%d %H:%M'), '元凶': 元凶說[:120], '拒因': str(e.get('因', ''))[:160], '群': _拒因群(e.get('因')), '狀態': '拒'}
        if q in 在:
            舊們[舊們.index(在[q])] = x
        else:
            舊們.append(x)
        在[q] = x
    基 = _軟讀() or {}
    已 = 基.setdefault('已開單群', {})
    群計 = collections.Counter((x['群'] for x in 舊們 if x.get('狀態') == '拒'))
    for g, n in 群計.items():
        if n < 5 or g in 已:
            continue
        例 = [x['題號'] for x in 舊們 if x.get('狀態') == '拒' and x['群'] == g][:8]
        try:
            t = subprocess.run([sys.executable, '-B', '-X', 'utf8', '__internal__/待辦.py', '加', f"全尺變化帳：同一拒因群「{g}」累計 {n} 題原本答對、現在拒答（例 {'、'.join(例)}）；查是修錯時誤傷還是本來太鬆，能一次救回就救（看 白板\\全尺變化帳.jsonl）", '思考迴圈線長', '低', '手搓算術', '--by', '實驗小助手'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            m = __import__('re').search('#(\\d+)', t.stdout or '')
            已[g] = f'#{m.group(1)}' if m else '開單失敗'
        except Exception as e:
            已[g] = f'開單失敗 {type(e).__name__}'
    if 基:
        軟門檻檔.write_text(json.dumps(基, ensure_ascii=False, indent=1), encoding='utf-8')
    變化帳檔.write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 舊們)), encoding='utf-8')

def _軟門檻收尾(軟, 版, 出):
    if 軟['累計'] == 0:
        基 = _軟讀() or {}
        基.update(版=str(版), 帳=str(出), 推進時間=time.strftime('%m-%d %H:%M'))
        軟門檻檔.write_text(json.dumps(基, ensure_ascii=False, indent=1), encoding='utf-8')

def 做全尺(類, 版, 基準帳, 出, 標籤, 受影響題=(), 樹讀者='全部', 記=_記, 比路線=False):
    t0 = time.time()
    報 = 量版(版, 出, 基準帳, 標籤, 受影響題=受影響題, 樹讀者=樹讀者, 比路線=比路線)
    回 = {'類': 類, '標籤': 標籤, '版': 版, '基準帳': 基準帳, '出帳': str(出)}
    if 報 is None:
        回.update(結論='沒量成（子程序失敗或逾時；看 ' + str(出) + '.log）', 秒=round(time.time() - t0))
        寫回條(回)
        推播(f'事實表量測 {類} {標籤} 沒量成，看 {出}.log', f'事實表沒量成{標籤}')
        return (回, None)
    對 = 報['對照']
    回.update({'各尺判': _各尺簡(報), '秒': 報['總秒'], '分段秒': 報['分段秒'], '快取層': 報['快取層'], **{k: 對[k] for k in ('對→錯', '對→拒', '拒→錯')}, '拒→對數': len(對['拒→對']), '其他變動': 對['其他'][:10], '量測中改檔': 報['量測中改檔']})
    try:
        import 指揮前置 as 指
        舊路 = set(getattr(指, '舊路答者', ()))
        路計 = {'新路': collections.Counter(), '舊路': collections.Counter()}
        舊錯 = []
        for k, r in 讀帳(出).items():
            e = r['事實表']
            舊 = e.get('答者') in 舊路
            路計['舊路' if 舊 else '新路'][e['判']] += 1
            if 舊 and e['判'] == '錯':
                舊錯.append(f'{k[0]}:{k[1]}')
        回.update(新路=dict(路計['新路']), 舊路=dict(路計['舊路']), 舊路錯=sorted(舊錯)[:60])
    except (OSError, ValueError, KeyError, ImportError) as e:
        回.update(新舊路分欄略=str(e)[:100])
    st = 讀狀態()
    軟 = _軟門檻(對, 出) if 類 == 'HEAD' else None
    if 軟 and 軟['過']:
        回.update(軟門檻=軟)
    if 有退步(對) and (not (軟 and 軟['過'])):
        新 = 讀帳(出)
        壞題 = {k for k, r in 新.items() if k[1] in _全壞號(對)}
        元, 不確定, cs = ({}, False, [])
        if 類 == 'HEAD' and st.get('最後全尺通過版') and (版 != st['最後全尺通過版']):
            try:
                元, 不確定, cs = 二分提交(基準帳, st['最後全尺通過版'], 版, 壞題, 標籤, 記)
            except Exception as e:
                記(f'二分出錯 {type(e).__name__}: {e}')
        說 = '；'.join((f"{c[:8]}（{_作者說(c)}）→ {', '.join(sorted((q[1] for q, cc in 元.items() if cc == c)))}" for c in dict.fromkeys(元.values()))) or '（沒二分／沒找到）'
        回.update(結論='未過', 元凶=說, 二分不確定=不確定)
        if 類 == 'HEAD':
            st.setdefault('未過', {})[版] = {'時間': time.strftime('%m-%d %H:%M'), '對→錯數': len(對['對→錯']), '對→拒數': len(對['對→拒']), '拒→錯數': len(對['拒→錯']), '元凶說': 說, '例': (對['對→錯'] + 對['對→拒'] + 對['拒→錯'])[:8]}
        st['最後量過版'] = 版 if 類 == 'HEAD' else st.get('最後量過版')
        存狀態(st)
        推播(f"事實表路全尺未過 {標籤} 版 {str(版)[:9]}：對→錯 {len(對['對→錯'])}、對→拒 {len(對['對→拒'])}、拒→錯 {len(對['拒→錯'])}；元凶 {說[:300]}；題 {'、'.join((對['對→錯'] + 對['對→拒'] + 對['拒→錯'])[:6])}。看 白板\\實驗小助手_事實表回條.md", f'事實表未過{標籤}')
    else:
        回.update(結論='過' + (f"（軟：對→拒 {軟['累計']}）" if 軟 and 軟['累計'] else '') + (f"（多答對 {軟['多對']}、新錯 {len(軟['新錯'])}：{'、'.join(軟['新錯'][:6])}）" if 軟 and 軟.get('新錯') else ''))
        if 軟 and 類 == 'HEAD':
            _軟門檻收尾(軟, 版, 出)
        if 類 == 'HEAD':
            st['最後全尺通過版'], st['通過帳'], st['通過時間'] = (版, str(出), time.strftime('%m-%d %H:%M'))
            st['通過軟門檻'] = {'累計': 軟['累計'], '上限': 軟['上限'], '題': 軟['題'][:30]} if 軟 and 軟['累計'] else None
            st['通過各尺'] = _各尺簡(報)
            st['最後量過版'] = 版
            try:
                sys.path.insert(0, '__internal__/團隊系統')
                import 版本表
                版本表.標(版, '全尺')
            except Exception:
                pass
            st.get('未過', {}).pop(版, None)
            存狀態(st)
    if 類 == 'HEAD' and 軟 is not None:
        try:
            更新變化帳(軟 if 軟.get('過') else {'題': []}, 版, 出, str(回.get('元凶', '')))
        except Exception as e:
            記(f'變化帳更新失敗 {type(e).__name__}: {e}')
    寫回條(回)
    return (回, 報)

def 工作(類, 參數):
    st = 讀狀態()
    st['跑中'] = {'pid': os.getpid(), '類': 類, '參': 參數, '開始': time.strftime('%m-%d %H:%M')}
    存狀態(st)
    try:
        if 類 == '登記':
            x = next((y for y in 待辦登記() if y['id'] == 參數), None)
            if x:
                做全尺('登記', None if x['版'] == '磁碟' else x['版'], x['基準帳'], x['出帳'], x['標籤'], x['受影響題'], x['樹讀者'], 比路線=bool(x.get('比路線')))
                _加行(佇列檔, {'類': '完成', 'id': 參數, '時間': time.strftime('%Y-%m-%d %H:%M:%S')})
        elif 類 == 'HEAD':
            st = 讀狀態()
            出 = 帳夾 / f'head_{參數[:8]}.jsonl'
            做全尺('HEAD', 參數, st.get('通過帳'), 出, 'HEAD' + 參數[:7])
    except Exception as e:
        import traceback
        寫回條({'類': 類, '版': 參數, '結論': f'工作例外 {type(e).__name__}: {e}'})
        _記(traceback.format_exc()[-1500:])
        if 類 == '登記':
            _加行(佇列檔, {'類': '完成', 'id': 參數, '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '例外': str(e)[:200]})
    finally:
        st = 讀狀態()
        st.pop('跑中', None)
        存狀態(st)
    return 0

def 新的提交(st, 頭) -> list:
    上 = st.get('最後量過版')
    if 上 and (not 相關提交(上, 頭)):
        return []
    return 相關提交(st['最後全尺通過版'], 頭)

def 待驗提交():
    st = 讀狀態()
    頭, 基 = (_git('rev-parse', 'HEAD'), st.get('最後全尺通過版'))
    if not 頭 or not 基 or 頭 == st.get('最後量過版') or (頭 in st.get('未過', {})):
        return (0, 頭)
    return (len(新的提交(st, 頭)), 頭)

def tick(記=_記):
    st = 讀狀態()
    if st.get('跑中') and _活著(st['跑中']['pid']):
        return '事實表工作在跑'
    if st.get('跑中'):
        st.pop('跑中')
        存狀態(st)
    待 = 待辦登記()
    起 = None
    if 待:
        起 = ('登記', 待[0]['id'])
    else:
        頭 = _git('rev-parse', 'HEAD')
        基 = st.get('最後全尺通過版')
        if not 頭 or not 基 or 頭 == st.get('最後看過HEAD') or (頭 == st.get('最後量過版')) or (頭 in st.get('未過', {})):
            return '事實表：沒事'
        cs = 新的提交(st, 頭)
        if not cs:
            st['最後看過HEAD'] = 頭
            存狀態(st)
            return '事實表：HEAD 之後沒有碰事實表路檔的提交'
        起 = ('HEAD', 頭)
    try:
        sys.path.insert(0, str(團隊系統))
        import 記憶體排程 as M
        av = M.avail_mb()
        if av < M.直跑下限MB + 單程序MB:
            return f'事實表：要開 {起[0]} 但可用記憶體 {av:.0f} MB 不夠（要 ≥{M.直跑下限MB + 單程序MB}），下輪再看'
    except Exception:
        pass
    log = open(正分層 / '實驗小助手_事實表.log', 'a', encoding='utf-8')
    子 = subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(工具檔), '工作', 起[0], 起[1]], cwd=str(正分層.parent), stdout=log, stderr=subprocess.STDOUT, creationflags=CNW | 512)
    st = 讀狀態()
    st['跑中'] = {'pid': 子.pid, '類': 起[0], '參': 起[1], '開始': time.strftime('%m-%d %H:%M')}
    if 起[0] == 'HEAD':
        st['最後看過HEAD'] = 起[1]
    存狀態(st)
    return f'事實表：開了 {起[0]} {str(起[1])[:12]}（pid {子.pid}）'

def 抽樣選題(基準帳, 受影響題, n=200, 種子=None):
    import random
    基 = 讀帳(基準帳)
    種子 = 種子 if 種子 is not None else int(time.time())
    小標籤 = {尺表[x] for x in 小尺}
    影 = set(受影響題)
    必 = {k for k in 基 if k[0] in 小標籤 or k[1] in 影}
    for x in 小尺:
        try:
            名, 題們 = 尺題(x)
        except (OSError, KeyError, ValueError):
            continue
        必 |= {(名, t['號']) for t in 題們}
    對題 = sorted((k for k, r in 基.items() if r['事實表']['判'] == '對' and k not in 必))
    抽 = random.Random(種子).sample(對題, min(n, len(對題)))
    return (必 | set(抽), 種子, len(必), len(抽))

def 算受影響題(基準帳, 樣們=()):
    影 = _載('受影響題', '受影響題.py')
    os.environ.setdefault('指揮前置量測', '1')
    return 影.算(影.載題(基準帳), list(樣們))

def 前提交帳():
    try:
        p = 讀狀態().get('通過帳')
        return p if p and Path(p).exists() else None
    except (OSError, ValueError):
        return None

def 抽樣快驗(基準帳, 受影響題=None, n=200, 種子=None, 標籤='抽樣', 樹讀者='全部', 記=_記, 樣們=(), 前帳=None, 機='本機'):
    if 受影響題 is None:
        受影響題 = 算受影響題(基準帳, 樣們)
        記(f'受影響題自動算：{len(受影響題)} 題')
    選, 種子, 必數, 抽數 = 抽樣選題(基準帳, 受影響題, n, 種子)
    出 = 帳夾 / f"抽樣_{標籤}_{time.strftime('%m%d_%H%M%S')}.jsonl"
    記(f'抽樣快驗：受影響＋小尺 {必數} 題、上一版答對隨機抽 {抽數} 題（種子 {種子}），共 {len(選)} 題；量磁碟現況（不比舊路線）｜樹 {ROOT.parent}')
    報 = 量版('磁碟', 出, 基準帳, 標籤, 選題=選, 比路線=False, 樹讀者=樹讀者, 逾時=3600, 機=機)
    if 報 is None:
        記('沒量成，看 ' + str(出) + '.log')
        return 2
    if 機 != '本機':
        for l in open(str(出) + '.log', encoding='utf-8', errors='replace'):
            if l.startswith('【退回本機】'):
                記(l.strip())
        記(f"{機} 跑 {報['Space實驗題數']} 題、本機跑其餘 {報['題數'] - 報['Space實驗題數']} 題；分段秒 {json.dumps(報['分段秒'], ensure_ascii=False)}")
    對 = 報['對照']
    記(f"【對基準帳（累計：含基準之後前幾批的功勞）】{Path(基準帳).name}｜{報['總秒']} 秒｜對→錯 {len(對['對→錯'])} {對['對→錯'][:8]}｜對→拒 {len(對['對→拒'])} {對['對→拒'][:8]}｜拒→錯 {len(對['拒→錯'])}｜拒→對 {len(對['拒→對'])}｜快取 {json.dumps({k: v['命中'] for k, v in 報['快取層'].items()}, ensure_ascii=False)}｜量測中改檔 {報['量測中改檔'] or '無'}")
    前帳 = 前帳 or 前提交帳()
    前對 = None
    if 前帳 and Path(前帳).exists() and (Path(前帳).resolve() != Path(基準帳).resolve()):
        try:
            前對 = 對照(讀帳(前帳), 讀帳(出))
            記(f"【對上一個提交的帳（這一批新增）】{Path(前帳).name}｜對→錯 {len(前對['對→錯'])} {前對['對→錯'][:8]}｜對→拒 {len(前對['對→拒'])} {前對['對→拒'][:8]}｜拒→錯 {len(前對['拒→錯'])}｜拒→對 {len(前對['拒→對'])} {前對['拒→對'][:8]}｜上一提交帳沒有的題 {前對['新題']}")
        except (OSError, ValueError, KeyError) as e:
            記(f'（對上一個提交的帳略：{e}）')
    elif not 前帳:
        記('【對上一個提交的帳】沒有全尺通過帳可比（先 事實表 起點／放行）')
    try:
        爭 = _爭議判()
        基, 新 = (讀帳(基準帳), {k: v for k, v in 讀帳(出).items() if not 爭(k[1])})
        影 = set(受影響題)
        for k in sorted(新):
            if k[1] in 影:
                記(f"  受影響 {k[1]}（{k[0]}）：{基.get(k, {}).get('事實表', {}).get('判', '?')} → {新[k]['事實表']['判']}")
        小標籤 = {尺表[x] for x in 小尺}
        計 = collections.Counter((新[k]['事實表']['判'] for k in 新 if k[0] in 小標籤 and k[0] != 尺表['對抗']))
        記(f"小尺（GPT30／泛化／neon30）：對 {計['對']}／錯 {計['錯']}／拒 {計['拒']}")
        import 指揮前置 as 指
        舊路 = set(getattr(指, '舊路答者', ()))
        路計 = {False: collections.Counter(), True: collections.Counter()}
        舊錯 = []
        for k in 新:
            e = 新[k]['事實表']
            舊 = e.get('答者') in 舊路
            路計[舊][e['判']] += 1
            if 舊 and e['判'] == '錯':
                舊錯.append(f"{k[0]}:{k[1]}（{e.get('答者')}）")
        記(f"抽樣全部 新路（事實表）對 {路計[False]['對']}／錯 {路計[False]['錯']}｜舊路（後備）對 {路計[True]['對']}／錯 {路計[True]['錯']}｜拒 {路計[False]['拒'] + 路計[True]['拒']}")
        if 舊錯:
            記(f'舊路錯（不擋提交，列清單）{len(舊錯)}：{sorted(舊錯)[:40]}')
        抗錯 = sorted((k[1] for k in 新 if k[0] == 尺表['對抗'] and 新[k]['事實表']['判'] == '錯' and (新[k]['事實表'].get('答者') not in 舊路)))
        抗舊錯 = sorted((k[1] for k in 新 if k[0] == 尺表['對抗'] and 新[k]['事實表']['判'] == '錯' and (新[k]['事實表'].get('答者') in 舊路)))
        抗計 = collections.Counter((新[k]['事實表']['判'] for k in 新 if k[0] == 尺表['對抗']))
        記(f"對抗尺：對 {抗計['對']}／錯 {抗計['錯']}／拒 {抗計['拒']}" + (f'｜新路錯題 {抗錯}' if 抗錯 else '') + (f'｜舊路錯（不擋）{抗舊錯}' if 抗舊錯 else ''))
        if 抗錯:
            對 = dict(對, **{'對→錯': list(對['對→錯']) + [f'對抗尺:{x}' for x in 抗錯]})
    except (OSError, ValueError, KeyError) as e:
        記(f'（逐題列表略：{e}）')
    退 = 有退步(對) or bool(前對 and 有退步(前對))
    _加行(回條檔, {'時間': time.strftime('%Y-%m-%d %H:%M:%S'), '類': '抽樣', '標籤': 標籤, '種子': 種子, '題數': len(選), '秒': 報['總秒'], '對→錯': 對['對→錯'], '對→拒': 對['對→拒'], '拒→錯': 對['拒→錯'], '拒→對數': len(對['拒→對']), '對基準帳拒→對': len(對['拒→對']), '對上一提交拒→對': len(前對['拒→對']) if 前對 else None, '結論': '有退步' if 退 else '抽樣過（不代表全尺過）', '出帳': str(出)})
    return 1 if 退 else 0
包夾預設 = Path('__internal__/pkg')
包工作夾 = Path('__internal__/包一致')
倉名 = str(倉).lower()
_包跑碼 = '\nimport sys, os, json, time\ng, 入, 出 = sys.argv[1:4]\n洩 = set()\ndef _鉤(事, 參):\n    if 事 == "open" and 參 and isinstance(參[0], str):\n        p = os.path.abspath(參[0])\n        if p.lower().startswith(%(倉)r):\n            洩.add(p)\nsys.addaudithook(_鉤)\nsys.path.insert(0, g); os.chdir(g)\nif os.environ.get("包一致_無nltk") == "1":      # 12-18 八任：模擬沒裝 nltk 的機器（Neon／GitHub 使用者）；import nltk 一律 ImportError\n    sys.modules["nltk"] = None\nos.environ.update({"結果沿用": "0", "引擎後備秒": "0", "指揮前置量測": "1", "指揮前置_樹讀者": "全部"})\nimport 指揮前置 as Z\ndef 同(a, b):\n    if "&" in str(b):          # 標答寫兩個（80&81、3&拒）\n        return any(同(a, x) for x in str(b).split("&"))\n    try:\n        return abs(float(a) - float(b)) < 1e-6\n    except (TypeError, ValueError):\n        return str(a).strip() == str(b).strip()\n題們 = json.load(open(入, encoding="utf-8"))\n結 = []\nfor t in 題們:\n    try:\n        r = Z.事實表答(t["文"])\n    except Exception as e:\n        r = {"判": "拒", "答": None, "因": "例外 " + type(e).__name__, "類": "例外"}\n    判 = "拒"\n    if r.get("判") == "答":\n        判 = "答" if t["標"] is None else ("對" if 同(r.get("答"), t["標"]) else "錯")\n    結.append({"尺": t["尺"], "號": t["號"], "判": 判, "答": None if r.get("答") is None else str(r.get("答")), "類": r.get("類"), "因": (r.get("因") or "")[:160]})\njson.dump({"結": 結, "讀了倉內": sorted(洩)}, open(出, "w", encoding="utf-8"), ensure_ascii=False)\n'
_讀檔跑碼 = '\nimport sys, os, json\ng, 入, 出 = sys.argv[1:4]\n讀 = set()\ndef _鉤(事, 參):\n    if 事 == "open" and 參 and isinstance(參[0], str):\n        讀.add(os.path.abspath(參[0]))\nsys.addaudithook(_鉤)\nsys.path.insert(0, g); os.chdir(g)\nif os.environ.get("包一致_無nltk") == "1":      # 12-18 八任：模擬沒裝 nltk 的機器（Neon／GitHub 使用者）；import nltk 一律 ImportError\n    sys.modules["nltk"] = None\nos.environ.update({"結果沿用": "0", "引擎後備秒": "0", "指揮前置量測": "1", "指揮前置_樹讀者": "全部"})\nimport 指揮前置 as Z\n全 = {}\nfor t in json.load(open(入, encoding="utf-8")):\n    讀.clear()\n    try:\n        Z.事實表答(t["文"])\n    except Exception:\n        pass\n    全[t["尺"] + "|" + t["號"]] = sorted(讀)\njson.dump(全, open(出, "w", encoding="utf-8"), ensure_ascii=False)\n'

def 包內對應(p, 倉根=None, 包根=None):
    倉根 = str(倉根 or 倉)
    p = str(p)
    if not p.lower().startswith(倉根.lower()):
        return None
    rel = p[len(倉根):].lstrip('\\/')
    if '__pycache__' in rel:
        d, f = os.path.split(rel)
        rel = os.path.join(os.path.dirname(d), f.split('.')[0] + '.py')
    parts = rel.replace('/', '\\').split('\\')
    if parts[0] == '專案':
        parts = ['solver'] + parts[1:]
    return '\\'.join(parts)

def _語意同(a, b):
    import ast
    try:
        if a.endswith('.py'):

            def 剝(t):
                for x in ast.walk(t):
                    if isinstance(x, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and x.body and isinstance(x.body[0], ast.Expr) and isinstance(getattr(x.body[0], 'value', None), ast.Constant) and isinstance(x.body[0].value.value, str):
                        x.body = x.body[1:] or [ast.Pass()]
                return ast.dump(t)
            return 剝(ast.parse(open(a, encoding='utf-8-sig').read())) == 剝(ast.parse(open(b, encoding='utf-8-sig').read()))
        if a.endswith(('.json', '.jsonl')):

            def 載(p):
                t = open(p, encoding='utf-8-sig').read()
                return [json.loads(l) for l in t.splitlines() if l.strip()] if p.endswith('.jsonl') else json.loads(t)

            def 去說明(x):
                if isinstance(x, dict):
                    return {k: 去說明(v) for k, v in x.items() if k not in ('說明', '_說明')}
                return [去說明(v) for v in x] if isinstance(x, list) else x
            return 去說明(載(a)) == 去說明(載(b))
    except (OSError, ValueError, SyntaxError):
        pass
    return open(a, 'rb').read().replace(b'\r\n', b'\n') == open(b, 'rb').read().replace(b'\r\n', b'\n')

def 原因(讀們, 包根):
    缺, 異 = ([], [])
    for p in 讀們:
        rel = 包內對應(p)
        if rel is None or not os.path.isfile(p) or p.lower().endswith(('.sqlite', '.sqlite-wal', '.sqlite-shm')):
            continue
        if os.path.basename(rel) in ('團隊參數.py', '團隊參數.json'):
            continue
        if p.lower().endswith('.pyc'):
            p = os.path.join(os.path.dirname(os.path.dirname(p)), os.path.basename(rel))
        q = os.path.join(包根, rel)
        if not os.path.exists(q):
            缺.append(rel)
        elif not _語意同(p, q):
            異.append(rel)
    缺, 異 = (sorted(set(缺)), sorted(set(異)))
    if 缺:
        return '包缺檔：' + '、'.join(缺[:4]) + (f'（共 {len(缺)}）' if len(缺) > 4 else '')
    if 異:
        return '包內檔語意不同：' + '、'.join(異[:4]) + (f'（共 {len(異)}）' if len(異) > 4 else '')
    return '讀到的檔包裡都有且語意同（原因待查：環境／快取／雜湊種子？）'

def 比包帳(本機, 包結):
    out = {'對→拒': [], '對→錯': [], '拒→對': [], '拒→錯': [], '其他': [], '同': 0, '本機無': []}
    for r in 包結:
        k = (r['尺'], r['號'])
        if k not in 本機:
            out['本機無'].append(k)
            continue
        a = 本機[k]['事實表']
        if (a.get('答') or None) == (r['答'] or None) and (a['判'] == '拒') == (r['判'] == '拒'):
            out['同'] += 1
            continue
        類 = f"{a['判']}→{r['判']}"
        (out[類] if 類 in out else out['其他']).append((k, 類, a.get('答'), r['答'], r['因']))
    return out

def 包一致(包夾=None, 基準帳=None, 尺們=None, 標籤='包一致', 記=_記, 前=None, 無nltk=False):
    包夾 = Path(包夾 or 包夾預設)
    solver = 包夾 / 'solver'
    if not (solver / '手搓算術' / '語法模組').is_dir():
        記(f'包夾不對（要有 solver\\手搓算術\\語法模組）：{包夾}')
        return 2
    st = 讀狀態()
    基準帳 = 基準帳 or st.get('通過帳')
    凍 = ''
    try:
        凍 = (solver / 'FROZEN_COMMIT.txt').read_text(encoding='utf-8').strip()
    except OSError:
        pass
    if not 基準帳 or not Path(基準帳).exists():
        記('沒有本機帳可比（--帳=…）')
        return 2
    if 凍 and st.get('通過帳') == 基準帳 and st.get('最後全尺通過版', '') and (not st['最後全尺通過版'].startswith(凍[:9])):
        記(f"注意：包版 {凍[:9]}，本機通過帳是 {st['最後全尺通過版'][:9]}（不同版，差異可能只是版不同）")
    本機 = 讀帳(基準帳)
    題們 = []
    for 短 in 尺們 or list(尺表):
        名, ts = 尺題(短)
        題們 += [{'尺': 名, '號': t['號'], '文': t['文'], '標': t['標']} for t in (ts[:前] if 前 else ts)]
    包工作夾.mkdir(parents=True, exist_ok=True)
    工作 = 包工作夾 / f"工作_{time.strftime('%m%d_%H%M%S')}"
    r = subprocess.run(['robocopy', str(solver), str(工作 / 'solver'), '/E', '/NFL', '/NDL', '/NJH', '/NJS', '/NP'], capture_output=True, creationflags=CNW)
    if r.returncode >= 8:
        記('複製包失敗')
        return 2
    入 = 工作 / '題.json'
    入.write_text(json.dumps(題們, ensure_ascii=False), encoding='utf-8')
    碼 = 工作 / '跑包.py'
    碼.write_text(_包跑碼 % {'倉': 倉名}, encoding='utf-8')
    出 = 工作 / '包結果.json'
    記(f'包一致：{len(題們)} 題，包 {凍[:9] or 包夾}，本機帳 {基準帳}')
    t0 = time.time()
    p = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(碼), str(工作 / 'solver' / '手搓算術' / '語法模組'), str(入), str(出)], capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=CNW, env=dict(os.environ, PYTHONHASHSEED='0', **{'包一致_無nltk': '1'} if 無nltk else {}), timeout=3 * 3600)
    if not 出.exists():
        記('包程序沒出結果：' + (p.stderr or '')[-300:])
        return 2
    res = json.loads(出.read_text(encoding='utf-8'))
    對 = 比包帳(本機, res['結'])
    if 對['本機無'] and len(對['本機無']) <= 120:
        缺鍵 = set(對['本機無'])
        入3, 出3 = (工作 / '本機補.json', 工作 / '本機補結果.json')
        入3.write_text(json.dumps([t for t in 題們 if (t['尺'], t['號']) in 缺鍵], ensure_ascii=False), encoding='utf-8')
        subprocess.run([sys.executable, '-B', '-X', 'utf8', str(碼), str(MOD), str(入3), str(出3)], capture_output=True, creationflags=CNW, env=dict(os.environ, PYTHONHASHSEED='0'), timeout=3600)
        if 出3.exists():
            補 = {(r['尺'], r['號']): {'事實表': {'判': r['判'], '答': r['答']}} for r in json.loads(出3.read_text(encoding='utf-8'))['結']}
            對補 = 比包帳(補, [r for r in res['結'] if (r['尺'], r['號']) in 缺鍵])
            對['同'] += 對補['同']
            for k in ('對→拒', '對→錯', '拒→對', '拒→錯', '其他'):
                對[k] += 對補[k]
            對['本機無'] = []
            記(f"本機帳沒有的 {len(缺鍵)} 題：本機現跑（磁碟現況）補比，差 {sum((len(對補[k]) for k in ('對→拒', '對→錯', '拒→對', '拒→錯', '其他')))} 題")
    記(f"{round(time.time() - t0)} 秒：同 {對['同']}／差 {sum((len(對[k]) for k in ('對→拒', '對→錯', '拒→對', '拒→錯', '其他')))}（對→拒 {len(對['對→拒'])}、對→錯 {len(對['對→錯'])}、拒→對 {len(對['拒→對'])}、拒→錯 {len(對['拒→錯'])}、其他 {len(對['其他'])}）；本機帳沒有的題 {len(對['本機無'])}")
    if res['讀了倉內']:
        記(f"警告：包程序讀到倉內（__internal__/Agent共用）{len(res['讀了倉內'])} 個檔，包不乾淨：{res['讀了倉內'][:3]}")
    差題 = [x for k in ('對→拒', '對→錯', '拒→對', '拒→錯', '其他') for x in 對[k]]
    原因們 = {}
    if 差題:
        差題們 = [t for t in 題們 if (t['尺'], t['號']) in {x[0] for x in 差題}][:60]
        入2 = 工作 / '差題.json'
        出2 = 工作 / '讀檔.json'
        入2.write_text(json.dumps(差題們, ensure_ascii=False), encoding='utf-8')
        碼2 = 工作 / '讀檔.py'
        碼2.write_text(_讀檔跑碼, encoding='utf-8')
        subprocess.run([sys.executable, '-B', '-X', 'utf8', str(碼2), str(MOD), str(入2), str(出2)], capture_output=True, creationflags=CNW, env=dict(os.environ, PYTHONHASHSEED='0'), timeout=3600)
        讀 = json.loads(出2.read_text(encoding='utf-8')) if 出2.exists() else {}
        for 題 in 差題們:
            原因們[題['尺'], 題['號']] = 原因(讀.get(題['尺'] + '|' + 題['號'], []), str(工作))
    帳出 = 包工作夾 / f"{標籤}_{time.strftime('%m%d_%H%M%S')}.jsonl"
    with open(帳出, 'w', encoding='utf-8') as f:
        for k, 類, 本答, 包答, 因 in 差題:
            f.write(json.dumps({'尺': k[0], '號': k[1], '變': 類, '本機答': 本答, '包答': 包答, '包拒因': 因, '原因': 原因們.get(k, '（超過 60 題未查）')}, ensure_ascii=False) + '\n')
    統 = collections.Counter(原因們.values())
    for 因, n in 統.most_common(5):
        記(f'  原因 {n} 題：{因}')
    for k, 類, 本答, 包答, 因 in 差題[:3]:
        記(f"  例 {k[1]}（{k[0]}）{類}：本機答 {本答}／包答 {包答}｜包拒因 {因[:60]}｜{原因們.get(k, '')}")
    記(f'差異題逐題：{帳出}')
    _加行(回條檔, {'時間': time.strftime('%Y-%m-%d %H:%M:%S'), '類': '包一致', '標籤': 標籤, '包': 凍[:9], '題數': len(題們), '同': 對['同'], '差': len(差題), '原因': dict(((str(k), v) for k, v in 統.items())), '結論': '包一致' if not 差題 else '包與本機不一致', '出帳': str(帳出)})
    return 1 if 差題 else 0

def 流水線(a):
    kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
    指 = a[0] if a else ''
    if 指 == '待驗':
        n, 頭 = 待驗提交()
        print(n, 頭)
        return 0
    if 指 == '包一致':
        return 包一致(kv.get('--包'), kv.get('--帳'), kv['--尺'].split(',') if '--尺' in kv else None, kv.get('--標籤', '包一致'), 前=int(kv['--前']) if '--前' in kv else None, 無nltk='--無nltk' in a)
    if 指 == '工作' and len(a) >= 3:
        return 工作(a[1], a[2])
    if 指 == '登記':
        i = 登記(kv['--基準帳'], kv.get('--出', str(帳夾 / f"{kv['--標籤']}帳.jsonl")), kv['--標籤'], [x for x in kv.get('--受影響題', '').split(',') if x], kv.get('--版', '磁碟'), kv.get('--樹讀者', '全部'), '--比路線' in a)
        print('已登記', i, '（守候下一輪會開；急用 `事實表 盯一次`）')
        return 0
    if 指 == '抽樣':
        return 抽樣快驗(kv['--基準帳'], [x for x in kv['--受影響題'].split(',') if x] if '--受影響題' in kv else None, int(kv.get('--n', 200)), int(kv['--種子']) if '--種子' in kv else None, kv.get('--標籤', '抽樣'), kv.get('--樹讀者', '全部'), 樣們=[a[i + 1] for i, x in enumerate(a) if x == '--樣' and i + 1 < len(a)], 前帳=kv.get('--前帳'))
    if 指 == '盯一次':
        print(tick())
        return 0
    if 指 == '起點':
        sha = _git('rev-parse', kv['--版'])
        st = 讀狀態()
        st.update(最後全尺通過版=sha, 通過帳=kv['--帳'], 通過時間=time.strftime('%m-%d %H:%M'), 最後量過版=sha, 通過各尺=kv.get('--說', '起點（人設）'))
        存狀態(st)
        寫回條({'類': '起點', '版': sha, '結論': '設起點', '標籤': '起點'})
        print('起點', sha)
        return 0
    if 指 == '放行' and len(a) >= 2:
        sha = _git('rev-parse', a[1])
        st = 讀狀態()
        帳 = 帳夾 / f'head_{sha[:8]}.jsonl'
        st.update(最後全尺通過版=sha, 通過帳=str(帳) if 帳.exists() else st.get('通過帳'), 通過時間=time.strftime('%m-%d %H:%M'), 最後量過版=sha, 通過各尺='人工放行')
        st.get('未過', {}).pop(sha, None)
        存狀態(st)
        寫回條({'類': '放行', '版': sha, '結論': '人工放行', '標籤': '放行'})
        print('放行', sha)
        return 0
    if 指 == '狀態':
        print(json.dumps(讀狀態(), ensure_ascii=False, indent=1))
        print('待辦登記', [x['id'] for x in 待辦登記()])
        return 0
    print(__doc__)
    return 0
if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
