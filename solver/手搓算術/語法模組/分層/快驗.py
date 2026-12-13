# -*- coding: utf-8 -*-
import ast, collections, hashlib, json, os, random, re, subprocess, sys, tempfile, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent
量檔 = HERE / '量_正版卡全部.py'
樣本檔 = HERE / '快驗樣本.json'
待驗檔 = HERE / '待全卡驗收.jsonl'
最近檔 = HERE / '快驗_最近.json'
紀錄檔 = HERE / '快驗紀錄.jsonl'
路們 = {'方言': ['--方言', '--只問未知'], '翻譯': ['--只問未知']}
核心 = {'分層.量_正版卡全部', '分層.轉換層', '分層.拆所求', '分層.正版卡翻譯', '分層.方言', '解析', '分層.前處理'}
根 = Path(subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=G, capture_output=True).stdout.decode('utf-8', 'replace').strip())

def git(*a, ok=False):
    r = subprocess.run(['git', '-c', 'core.quotepath=false', *a], cwd=根, capture_output=True)
    if r.returncode and (not ok):
        raise SystemExit('git ' + ' '.join(a) + ' 失敗：' + r.stderr.decode('utf-8', 'replace')[:300])
    return r.stdout.decode('utf-8', 'replace')
相G = G.resolve().relative_to(根.resolve()).as_posix()

def 短(c):
    return git('rev-parse', '--short=8', c).strip()

def 開發題():
    if str(G) not in sys.path:
        sys.path.insert(0, str(G))
    from 取題 import 開發題 as 取開發題
    return {d['題號']: d for d in 取開發題()}

def 模組名(rel):
    p = Path(rel)
    if p.suffix != '.py':
        return []
    parts = list(p.with_suffix('').parts)
    if parts[-1] == '__init__':
        parts = parts[:-1]
    if not parts:
        return []
    名 = ['.'.join(parts)]
    if len(parts) == 2 and parts[0] in ('資訊句', '正版卡'):
        名.append(parts[1])
    return 名

def 差異檔(甲, 乙=None):
    out = git('diff', '--name-only', 甲, *([乙] if 乙 else []), '--', 相G).splitlines()
    if 乙 is None:
        out += git('ls-files', '--others', '--exclude-standard', '--', 相G).splitlines()
    pre = 相G + '/'
    return sorted({x[len(pre):] for x in out if x.startswith(pre) and x.endswith('.py')})
_讀器 = None

def 讀器():
    global _讀器
    if _讀器 is None:
        p = '__internal__/團隊系統'
        if p not in sys.path:
            sys.path.insert(0, p)
        from git批讀 import 批讀
        _讀器 = 批讀(根)
    return _讀器

def 版檔(spec, ok=False):
    b = 讀器().讀(spec)
    if b is None:
        if ok:
            return ''
        raise SystemExit(f'git show {spec} 失敗：那版沒有這個檔')
    return b.decode('utf-8', 'replace')

def 換表(版, 只換=None):
    out = {}
    for rel in 只換 if 只換 is not None else 差異檔(版):
        b = 讀器().讀(f'{版}:{相G}/{rel}')
        out[rel] = b.decode('utf-8') if b is not None else None
    return out

def import圖():
    圖 = {}
    for f in list(HERE.glob('*.py')) + list(G.glob('*.py')) + list((G / '資訊句').glob('*.py')) + list((G / '正版卡').glob('*.py')):
        rel = f.relative_to(G).as_posix()
        名 = 模組名(rel)
        if not 名:
            continue
        try:
            t = ast.parse(f.read_text(encoding='utf-8'))
        except Exception:
            continue
        包 = 名[0].rpartition('.')[0]
        用 = set()
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom):
                if n.level:
                    base = 包 if n.level == 1 else 包.rsplit('.', n.level - 1)[0]
                    mod = base + '.' + n.module if n.module else base
                else:
                    mod = n.module or ''
                if n.module is None or mod == 包 or mod == '分層':
                    for a in n.names:
                        用.add(mod + '.' + a.name if mod else a.name)
                else:
                    用.add(mod)
            elif isinstance(n, ast.Import):
                for a in n.names:
                    用.add(a.name)
        for x in 名:
            圖[x] = 用
    return 圖

def 波及(改名):
    圖 = import圖()
    反 = collections.defaultdict(set)
    for a, us in 圖.items():
        for u in us:
            反[u].add(a)
    看, 堆 = (set(改名), list(改名))
    while 堆:
        x = 堆.pop()
        for y in 反.get(x, ()):
            if y not in 看:
                看.add(y)
                堆.append(y)
    return 看

def 影響集(改檔, 題):
    改名 = {n for r in 改檔 for n in 模組名(r)}
    if not 改名:
        return (set(), '沒有改到 .py')
    量名 = '分層.量_正版卡全部'
    if 改名 == {量名}:
        return (set(題), '只改量檔（開關／順序）＝全部開發題')
    改名.discard(量名)
    波 = 波及(改名) - {量名}
    if 波 & 核心:
        return (set(題), '改到核心（' + '、'.join(sorted(波 & 核心)) + '）＝全部開發題')
    sys.path[:0] = [str(G), str(G / '資訊句')]
    from 分層 import 積木選取 as 選
    表 = json.loads((HERE / '積木登記表.json').read_text(encoding='utf-8'))
    中 = set()
    for b in 表['主鏈積木']:
        if '分層.' + b['檔'][:-3] in 波:
            中.add(b['名'])
    卡改 = set()
    for r in 改檔:
        stem = Path(r).stem
        if r.startswith('正版卡/'):
            for j in (G / '正版卡').glob(stem + '_v*.jsonl'):
                for l in j.read_text(encoding='utf-8').splitlines():
                    if l.strip():
                        卡改.add(json.loads(l).get('題號'))
    影 = {k for k in 題 if k in 卡改}
    量用 = import圖().get(量名, set())
    沒登記 = sorted((m for m in 波 & 量用 if m.startswith('分層.') and m[3:] + '.py' not in {b['檔'] for b in 表['主鏈積木']}))
    if 沒登記:
        return (set(題), '量檔直接用、但登記表沒有的積木（' + '、'.join(沒登記) + '；先跑 積木選取 登記）＝全部開發題')
    if 中:
        for k, x in 題.items():
            s, _ = 選.選(x['卡'])
            if any((n in 中 for n, _r in s)):
                影.add(k)
    說 = '波及積木：' + ('、'.join(sorted(中)) or '（無）') + (f'；改卡 {len(卡改 & set(題))} 題' if 卡改 else '')
    return (影, 說)

def _主欄(結果):
    cs = [k for k in 結果 if '另報' not in k and k not in ('嚴', '寬')]
    return max(cs, key=len)

def _判表(path):
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    return {k: v['判'] for k, v in d['結果'][_主欄(d['結果'])]['逐題（不含批次2）'].items()}

def 建樣本(n=150, 種=361):
    題 = 開發題()
    方 = _判表(HERE / 'result_正版卡全部_方言_只問未知.json')
    翻 = _判表(HERE / 'result_正版卡全部_只問未知.json')
    謂 = {}
    for k, x in 題.items():
        ask = next((str(l) for l in x['卡'] if str(l).lstrip().startswith('ask(')), '')
        m = re.match('\\s*ask\\(\\s*(\\w+)\\(', ask)
        謂[k] = m.group(1) if m else '其他'
    常見 = {p for p, c in collections.Counter(謂.values()).items() if c >= 30}
    層 = collections.defaultdict(list)
    for k in sorted(題):
        層[方.get(k, '拒') + 翻.get(k, '拒'), 謂[k] if 謂[k] in 常見 else '其他'].append(k)
    rnd = random.Random(種)
    取 = [k for s, ks in 層.items() if '錯' in s[0] for k in ks][:40]
    額度 = {'對對': 55, '對拒': 25, '拒對': 25, '拒拒': 45}
    for 組, 額 in 額度.items():
        組層 = {s: ks for s, ks in 層.items() if s[0] == 組}
        總 = sum((len(v) for v in 組層.values()))
        for s, ks in sorted(組層.items()):
            q = max(1, round(額 * len(ks) / 總))
            取 += rnd.sample(ks, min(q, len(ks)))
    取 = sorted(set(取))
    out = {'種子': 種, '建於': time.strftime('%Y-%m-%d %H:%M'), '基準結果': ['result_正版卡全部_方言_只問未知.json', 'result_正版卡全部_只問未知.json'], '分層': {f'{a}|{b}': len(v) for (a, b), v in sorted(層.items())}, '題': 取}
    樣本檔.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    return out

def 樣本():
    if not 樣本檔.exists():
        return 建樣本()
    return json.loads(樣本檔.read_text(encoding='utf-8'))
啟動碼 = '\nimport sys, json, re, os, atexit, ctypes, importlib.abc, importlib.util, importlib.machinery, subprocess\ncfg = json.load(open(sys.argv[1], encoding="utf-8"))\nG = cfg["G"]; 量 = os.path.join(G, "分層", "量_正版卡全部.py")\ndef _逐檔(spec):\n    r = subprocess.run(["git", "show", spec], cwd=G, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))\n    return (r.stdout if r.returncode == 0 else None), r.stderr\n_讀器 = None\nif cfg.get("鎖版"):   # 12-09 #414：在裝 舊版 finder 之前載（之後 import 會被鎖版攔）；載不起來就走 _逐檔（舊路）\n    try:\n        sys.path.insert(0, cfg["團隊"]); from git批讀 import 批讀 as _批讀類; _讀器 = _批讀類(cfg["根"] or G)\n    except Exception: _讀器 = None\n    finally:\n        if sys.path and sys.path[0] == cfg.get("團隊"): sys.path.pop(0)\n_快讀G, _快讀 = os.path.normcase(os.path.abspath(G)) + os.sep, {}   # 名字別跟 細選._追蹤頭 的 _讀／_稽 撞（它接在本段前面、同一個命名空間）\ndef _快稽讀(ev, a):   # 12-01 X 第四任：記下這臂真的讀了哪些資料檔（語法模組底下、非 .py）＋讀的當下大小／修改時間 → 快取只看這些\n    if ev == "open" and a and isinstance(a[0], str):\n        m = a[1] if len(a) > 1 else "r"\n        if m is not None and any(c in str(m) for c in "wax+"):\n            return\n        if m is None and len(a) > 2 and isinstance(a[2], int) and a[2] & 3:\n            return\n        p = os.path.abspath(a[0]); n = os.path.normcase(p)\n        if n.startswith(_快讀G) and not n.endswith((".py", ".pyc")):\n            r = p[len(_快讀G):].replace(os.sep, "/")\n            if r not in _快讀:\n                try:\n                    s = os.stat(p); _快讀[r] = [s.st_size, s.st_mtime_ns]\n                except OSError:\n                    _快讀[r] = None\nsys.addaudithook(_快稽讀)\nclass 舊版(importlib.abc.MetaPathFinder, importlib.abc.Loader):\n    def __init__(self, 源, 沒有): self.源, self.沒有 = 源, 沒有\n    def find_spec(self, name, path, target=None):\n        if name in self.沒有: raise ModuleNotFoundError(name)\n        if name not in self.源 and _鎖版:\n            self._鎖(name, path)\n        if name in self.源:\n            return importlib.util.spec_from_loader(name, self, origin="git:" + name, is_package=self.源[name][1])\n        return None\n    def _鎖(self, name, path):\n        # 12-01 X 第六任（批8 train-3307 根因）：換表只在開臂那一刻比 磁碟 vs 版；量檔裡很多積木是「用到才 import」\n        # （折扣、利潤…跑到那一欄才 import，開臂後幾十秒），這段時間別的線長存檔 → 臂讀到磁碟上半成品，整批拒、單題重跑又對。\n        # 指定了版就一律從 git 拿那版的源碼（import 當下才拿），磁碟之後怎麼改都讀不到。\n        s = importlib.machinery.PathFinder.find_spec(name, path)   # importlib.machinery、subprocess 在檔頭先 import（這裡 import 會遞迴）\n        if s is None or not s.origin or not s.origin.endswith(".py"): return\n        o = os.path.abspath(s.origin)\n        # 12-01 X 第九任：鎖整個倉庫（倉鼠\\詞層 等 語法模組 外的 .py 也從那版拿；--倉鼠核心 預設開後 給算式路會 import 雙核守門）\n        if _鎖根 and os.path.normcase(o).startswith(_鎖根): rel = o[len(_鎖根):].replace(os.sep, "/")\n        elif os.path.normcase(o).startswith(_鎖G): rel = cfg["相G"] + "/" + o[len(_鎖G):].replace(os.sep, "/")\n        else: return\n        # 12-09 #414：一臂共用一個長駐 git cat-file --batch（團隊系統\\git批讀.py），不再每個模組一次 git show\n        #   cat-file 說沒有 → 照舊 git show 一次確認（也拿原本的錯誤訊息）；讀器載不起來 → 全走 git show（舊路）\n        b = _讀器.讀(_鎖版 + ":" + rel, 確認沒有=False) if _讀器 is not None else None\n        if b is None:\n            b, 誤 = _逐檔(_鎖版 + ":" + rel)\n        if b is not None:\n            self.源[name] = (b.decode("utf-8"), s.submodule_search_locations is not None, o)\n        else:\n            r = type("R", (), {"stderr": 誤 or b""})\n            # 12-01 X 第八任（Codex 核對 20261201_0950）：那版沒有這個檔（工作區新檔／半成品）→ 當「不存在」，不准退回讀磁碟。\n            # git 其他失敗也一樣不退回（讀磁碟＝又讀到半成品）；import 失敗會在臂輸出看得到。\n            self.沒有.add(name)\n            raise ModuleNotFoundError(f"鎖版 {_鎖版[:8]} 沒有 {name}（磁碟有，不讀）：" + r.stderr.decode("utf-8", "replace").strip()[:120], name=name)\n    def create_module(self, spec): return None\n    def exec_module(self, m):\n        src, pkg, f = self.源[m.__name__]\n        m.__file__ = f\n        if pkg: m.__path__ = [os.path.dirname(f)]\n        exec(compile(src, f, "exec"), m.__dict__)\n源, 沒有 = {}, set()\n_鎖版, _鎖G = cfg.get("鎖版"), os.path.normcase(os.path.abspath(G)) + os.sep\n_鎖根 = os.path.normcase(os.path.abspath(cfg["根"])) + os.sep if cfg.get("根") else None\nif _鎖版: os.environ["鎖版跑"] = _鎖版   # 量檔結果檔的「版」欄記這個 commit（12-01 X 第九任）\nfor rel, (名們, src) in cfg["換"].items():\n    for n in 名們:\n        if src is None: 沒有.add(n)\n        else: 源[n] = (src, rel.endswith("__init__.py"), os.path.join(G, rel))\nif 源 or 沒有 or _鎖版:\n    sys.meta_path.insert(0, 舊版(源, 沒有))\ns = cfg["量源"] if cfg["量源"] is not None else open(量, encoding="utf-8").read()\n題 = set(cfg["題"]) if cfg["題"] is not None else None     # None＝全卡（全卡補驗用）\nn1 = 1\nif 題 is not None:\n    s, n1 = re.subn(r\'\\n(\\s+)R\\[x\\["題號"\\]\\] = x\', lambda m: "\\n" + m.group(1) + "if x[\'題號\'] not in __快驗題: continue\\n" + m.group(1) + \'R[x["題號"]] = x\', s, count=1)\n# 出檔兩種寫法都認：舊版 Path(__file__).resolve().parent、0bb50a8d 之後 _出夾()（--只題 改寫 局部結果\\）\ns, n2 = re.subn(r\'\\((?:Path\\(__file__\\)\\.resolve\\(\\)\\.parent|_出夾\\(\\)) / \\("result_\', \'(Path(__快驗出) / ("result_\', s)\nif n1 != 1 or n2 != 1:\n    raise SystemExit(f"量檔改不動（濾題 {n1}、出檔 {n2}）")\nif cfg.get("倒序"):\n    # 讀英文五九（外部巡查「驗收驗收器」metamorphic 檢查）：臂內解題順序倒過來（元凶排在受害題後面時，正序抓不到外洩）\n    s, n3 = re.subn(r\'\\n只題 = next\\(\', "\\nR = dict(reversed(list(R.items())))\\n只題 = next(", s, count=1)\n    if n3 != 1:\n        raise SystemExit("量檔改不動（倒序）")\nclass PMC(ctypes.Structure):\n    _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong), ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),\n                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),\n                ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]\ndef 峰():\n    try:\n        c = PMC(); c.cb = ctypes.sizeof(c)\n        k32, ps = ctypes.windll.kernel32, ctypes.windll.psapi\n        k32.GetCurrentProcess.restype = ctypes.c_void_p\n        ps.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]\n        ps.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)\n        print("快驗峰值MB", round(c.PeakWorkingSetSize / 2**20))\n    except Exception: pass\n    print("快驗讀檔", json.dumps(_快讀, ensure_ascii=False), flush=True)\natexit.register(峰)\nos.chdir(G)\nsys.argv = [量] + cfg["argv"]\nexec(compile(s, 量, "exec"), {"__name__": "__main__", "__file__": 量, "__快驗題": 題, "__快驗出": cfg["出"]})\n'

def 開臂(名, 版, 只換, 題, argv, 出夾, 倒序=False):
    換 = {}
    if 版 is not None:
        for rel, src in 換表(版, 只換).items():
            換[rel] = [模組名(rel), src]
    出 = Path(出夾) / 名
    出.mkdir(parents=True, exist_ok=True)
    量rel = '分層/量_正版卡全部.py'
    量源 = 換.pop(量rel)[1] if 量rel in 換 else None
    鎖 = git('rev-parse', 版).strip() if 版 is not None and 只換 is None else None
    cfg = {'G': str(G), '換': 換, '量源': 量源, '題': sorted(題) if 題 is not None else None, 'argv': argv, '出': str(出), '鎖版': 鎖, '相G': 相G, '根': str(根), '團隊': '__internal__/團隊系統', **({'倒序': True} if 倒序 else {})}
    cf = Path(出夾) / f'{名}.json'
    cf.write_text(json.dumps(cfg, ensure_ascii=False), encoding='utf-8')
    boot = Path(出夾) / '啟動.py'
    boot.write_text(啟動碼, encoding='utf-8')
    env = dict(os.environ, PYTHONHASHSEED='0', PYTHONIOENCODING='utf-8')
    p = _安全().開([sys.executable, '-B', '-X', 'utf8', str(boot), str(cf)], Path(出夾) / f'{名}.log', 臂逾時秒, cwd=G, env=env, 排程=False)
    return (p, 出)
臂逾時秒 = float(os.environ.get('快驗臂逾時分', '40')) * 60

def _安全():
    p = '__internal__/團隊系統'
    if p not in sys.path:
        sys.path.insert(0, p)
    import 安全啟動
    return 安全啟動

def _綁父(p):
    return _安全().綁父(p)
_讀檔記 = {}

def 讀臂(p, 出):
    try:
        rc = p.等()
    except _安全().逾時 as e:
        raise SystemExit(f'臂逾時（{e}）')
    o = p.輸出()
    if rc:
        raise SystemExit('臂失敗：\n' + o[-2000:])
    m = re.search('快驗峰值MB (\\d+)', o)
    r = re.search('^快驗讀檔 (\\{.*\\})\\s*$', o, re.M)
    try:
        _讀檔記[str(出)] = json.loads(r.group(1)) if r else None
    except ValueError:
        _讀檔記[str(出)] = None
    f = max(出.glob('result_*.json'), key=lambda q: q.stat().st_mtime)
    d = json.loads(f.read_text(encoding='utf-8'))
    主 = _主欄(d['結果'])
    return ({k: v for k, v in d['結果'][主]['逐題（不含批次2）'].items()}, 主, int(m.group(1)) if m else None)
待修檔 = HERE / '逐題解待修.md'
已知標 = '（已知標答／卡問題）'

def 只記不修():
    try:
        s = 待修檔.read_text(encoding='utf-8')
    except OSError:
        return set()
    m = re.search('^##\\s*只記不修[^\\n]*\\n(.*?)(?=^##\\s|\\Z)', s, re.M | re.S)
    if not m:
        return set()
    out, 深 = ([], 0)
    for ch in m.group(1):
        if ch == '（':
            深 += 1
        elif ch == '）':
            深 = max(0, 深 - 1)
        elif 深 == 0:
            out.append(ch)
    return set(re.findall('\\d+', ''.join(out)))

def 比(舊, 新, *, 退步題=None):
    轉 = collections.Counter()
    例 = collections.defaultdict(list)
    已知 = 只記不修()
    for k in sorted(set(舊) | set(新)):
        a, b = (舊.get(k, {}).get('判', '缺'), 新.get(k, {}).get('判', '缺'))
        if a == b and (not (a == '錯' and str(舊[k].get('值')) != str(新[k].get('值')))):
            continue
        t = f'{a}→{b}' if a != b else '錯值變'
        if b == '錯' and a != '錯':
            mm = re.search('train-(\\d+)$', k)
            if mm and mm.group(1) in 已知:
                t += 已知標
        轉[t] += 1
        if 退步題 is not None and t in ('對→錯', '拒→錯', '對→拒'):
            退步題[k] = t
        if len(例[t]) < 5:
            例[t].append(k)
    return (dict(轉), {k: v for k, v in 例.items()})
快取夾 = HERE / '.快驗快取'
_資料副檔 = {'.jsonl', '.json', '.txt', '.csv'}
_非輸入 = re.compile('(^|/)(result_[^/]*\\.json|RESULT[^/]*|快驗[^/]*|待全卡驗收\\.jsonl)$')

def _樹(c):
    pre, out = (相G + '/', {})
    for l in git('ls-tree', '-r', c, '--', 相G).splitlines():
        meta, _, p = l.partition('\t')
        if p.startswith(pre) and p.endswith('.py'):
            out[p[len(pre):]] = meta.split()[2]
    return out

def _磁碟雜湊(rels):
    在 = [r for r in rels if (G / r).exists()]
    out = {r: None for r in rels}
    if 在:
        r = subprocess.run(['git', 'hash-object', '--stdin-paths'], cwd=根, capture_output=True, input='\n'.join((f'{相G}/{x}' for x in 在)).encode('utf-8'))
        hs = r.stdout.decode().split()
        if r.returncode or len(hs) != len(在):
            raise RuntimeError('hash-object 失敗')
        out.update(zip(在, hs))
    return out

def 程式指紋(版, 只換):
    if 版 is None:
        樹 = _樹('HEAD')
        蓋 = _磁碟雜湊(差異檔('HEAD'))
    else:
        樹 = _樹(版)
        蓋 = _磁碟雜湊([r for r in 差異檔(版) if r not in set(只換)]) if 只換 is not None else {}
    for r, h in 蓋.items():
        if h is None:
            樹.pop(r, None)
        else:
            樹[r] = h
    for r in ('分層/快驗.py', '分層/全卡補驗.py'):
        樹.pop(r, None)
    return hashlib.sha256(json.dumps(sorted(樹.items())).encode('utf-8')).hexdigest()

def 資料指紋():
    h = hashlib.sha256()
    for d, 夾們, 檔們 in os.walk(G):
        夾們[:] = sorted((x for x in 夾們 if x not in ('.快驗快取', '__pycache__', '.git')))
        for f in sorted(檔們):
            if os.path.splitext(f)[1] not in _資料副檔:
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, G).replace(os.sep, '/')
            if _非輸入.search(rel):
                continue
            s = os.stat(p)
            h.update(f'{rel}|{s.st_size}|{s.st_mtime_ns}\n'.encode('utf-8'))
    return h.hexdigest()
快取格式 = '快驗快取v2'
_雜湊記 = {}
分片門檻 = 100

def _檔雜湊(rel):
    if rel not in _雜湊記:
        try:
            _雜湊記[rel] = hashlib.sha256((G / rel).read_bytes()).hexdigest()[:16]
        except OSError:
            _雜湊記[rel] = None
    return _雜湊記[rel]

def 讀檔指紋(讀檔):
    if not isinstance(讀檔, dict):
        return None
    out = {}
    for rel, st in 讀檔.items():
        p = G / rel
        try:
            s = os.stat(p)
            if st is None or [s.st_size, s.st_mtime_ns] != list(st):
                return None
        except OSError:
            if st is not None:
                return None
            out[rel] = None
            continue
        out[rel] = _檔雜湊(rel)
    return out

def 環境指紋():
    import importlib.util
    有 = [m for m in ('nltk', 'sympy', 'spacy') if importlib.util.find_spec(m) is not None]
    return f"{sys.version_info[0]}.{sys.version_info[1]}|{sys.executable}|{','.join(有)}"

def 快取鍵(版, 只換, argv, 資料=None):
    return hashlib.sha256(json.dumps([快取格式, 程式指紋(版, 只換), list(argv), hashlib.sha256(啟動碼.encode('utf-8')).hexdigest(), 環境指紋()]).encode('utf-8')).hexdigest()[:32]

def 讀快取(鍵, 說=None):
    try:
        f = 快取夾 / f'{鍵}.cache'
        if not f.exists():
            說 is not None and 說.append('沒有這版的快取')
            return {'題': {}, '主': None}
        d = json.loads(f.read_text(encoding='utf-8'))
        if d.get('格式') == 快取格式 and d.get('鍵') == 鍵 and isinstance(d.get('題'), dict) and isinstance(d.get('讀檔'), dict):
            變 = [r for r, h in d['讀檔'].items() if _檔雜湊(r) != h]
            if not 變:
                return d
            說 is not None and 說.append('資料檔變了：' + '、'.join(變[:3]) + (' …' if len(變) > 3 else ''))
        else:
            說 is not None and 說.append('快取格式不對')
    except Exception as e:
        說 is not None and 說.append(f'讀快取出錯 {type(e).__name__}')
    return {'題': {}, '主': None}

def 寫快取(鍵, 主, 題, 讀檔=None):
    if 讀檔 is None:
        return
    try:
        快取夾.mkdir(exist_ok=True)
        d = 讀快取(鍵)
        if d.get('主') not in (None, 主):
            d = {'題': {}}
        d.update(格式=快取格式, 鍵=鍵, 主=主, 更新=time.strftime('%Y-%m-%d %H:%M'))
        d['讀檔'] = {**(d.get('讀檔') or {}), **讀檔}
        d['題'].update(題)
        tmp = 快取夾 / f'{鍵}.{os.getpid()}.{threading.get_ident()}.tmp'
        tmp.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, 快取夾 / f'{鍵}.cache')
    except Exception as e:
        print('（快取寫入失敗，不影響結果：', e, '）')

def 跑(舊='HEAD', 新=None, 旗=(), 只檔=None, 上限=1500, 路名=('方言',), 只樣本=False, 用快取=True, 細選=False, 收退步題=False):
    t0 = time.time()
    題 = 開發題()
    舊c = 短(舊)
    新c = 短(新) if 新 else None
    if 新:
        改 = 差異檔(舊c, 新c)
    else:
        改 = sorted(set(只檔)) if 只檔 else 差異檔(舊c)
    樣 = [k for k in 樣本()['題'] if k in 題]
    if 只樣本:
        影, 說 = (set(), '只樣本')
    else:
        影, 說 = 影響集(改, 題)
    細報, 抽 = (None, set())
    if 細選 and (not 只樣本):
        try:
            _根 = str(Path(__file__).resolve().parent.parent)
            if _根 not in sys.path:
                sys.path.insert(0, _根)
            from 分層 import 細選 as _細
            影2, 說2 = _細.影響集(舊c, 新c, 改, 題, 旗=旗, 路名=路名)
        except Exception as e:
            影2, 說2 = (None, f'細選出錯（{type(e).__name__}: {str(e)[:80]}）')
        細報 = {'檔案層級題數': len(影), '函式層級題數': None if 影2 is None else len(影2), '說明': 說2}
        if 影2 is not None:
            影, 說 = (set(影2) & set(影), 說2 + f'（檔案層級 {len(影)} 題、函式層級 {len(影2)} 題，取交集）')
            細報['交集題數'] = len(影)
            try:
                盲, 盲說 = _細.盲檔題(改, 舊c)
            except Exception as e:
                盲, 盲說 = (set(), f'盲檔補選出錯（{type(e).__name__}）')
            if 盲 - 影:
                影 = 影 | 盲 & 題.keys()
                說 += f'｜補 {盲說}'
                細報['盲檔補題數'] = len(盲 & 題.keys())
            抽 = _細.抽檢(set(影) | set(樣), 題, 新c or '工作區')
        else:
            說 = 說 + '｜細選退回：' + 說2
            try:
                盲, 盲說 = _細.盲檔題(改, 舊c)
                if 盲 - set(影):
                    影 = set(影) | 盲 & 題.keys()
                    說 += f'｜補 {盲說}'
                    細報['盲檔補題數'] = len(盲 & 題.keys())
            except Exception:
                pass
    影太大 = len(影) > 上限
    影取 = sorted(影) if not 影太大 else sorted(random.Random(新c or '工作區').sample(sorted(影), 上限))
    全 = sorted((set(影取) | set(樣) | 抽) & 題.keys())
    if not 全:
        raise SystemExit('沒有可快驗的開發題')
    if 新:
        新版, 新換 = (新c, None)
    elif 只檔:
        新版, 新換 = (舊c, [r for r in 差異檔(舊c) if r not in set(只檔)])
    else:
        新版, 新換 = (None, None)
    夾 = Path(tempfile.mkdtemp(prefix='快驗_'))
    報 = {'舊': 舊c, '新': 新c or ('工作區（只檔）' if 只檔 else '工作區'), '旗': list(旗), '改檔': 改, '影響': 說, '影響題數': len(影), '影響太大': 影太大, '樣本題數': len(樣), '跑題數': len(全), '路': {}}
    if not 新:
        報['工作區差異雜湊'] = hashlib.sha256(git('diff', 舊c, '--', *[相G + '/' + r for r in 改]).encode('utf-8')).hexdigest()[:16] if 改 else ''
    峰們 = []
    for 路 in 路名:
        argv = 路們[路] + list(旗) + [f'--標籤=快驗{路}']
        臂們, 沒吃 = ([], {})
        for 名, 版, 換 in ((f'舊{路}', 舊c, None), (f'新{路}', 新版, 新換)):
            鍵 = 快取鍵(版, 換, argv) if 用快取 else None
            說 = []
            c = 讀快取(鍵, 說) if 用快取 else {'題': {}, '主': None}
            有 = {k: c['題'][k] for k in 全 if k in c['題']}
            缺 = [k for k in 全 if k not in 有]
            if 說:
                沒吃[名[0]] = 說[0]
            臂們.append([鍵, c.get('主'), 有, 缺, (名, 版, 換)])
        要跑 = [x for x in 臂們 if x[3]]
        分 = 2 if len(要跑) == 1 and len(要跑[0][3]) >= 分片門檻 else 1
        for x in 臂們:
            名, 版, 換 = x[4]
            x[4] = [開臂(名 + (f'_{i}' if 分 > 1 else ''), 版, 換, x[3][i::分], argv, 夾) for i in range(分 if x[3] else 0)]
        結 = []
        for 鍵, 主, 有, 缺, pos in 臂們:
            m = None
            if pos:
                得, 讀, ms = ({}, {}, [])
                for po in pos:
                    g, 主, mm = 讀臂(*po)
                    得.update({k: v for k, v in g.items() if k in set(缺)})
                    ms.append(mm)
                    r = _讀檔記.get(str(po[1]))
                    讀 = None if r is None or 讀 is None else {**讀, **r}
                m = max([v for v in ms if v] or [None]) if any(ms) else None
                if 用快取:
                    寫快取(鍵, 主, 得, 讀檔指紋(讀))
                有 = {**有, **得}
            結.append((有, 主, m, len(全) - len(缺)))
        報.setdefault('分片', {})[路] = 分
        (A, 主a, ma, 快a), (B, 主b, mb, 快b) = 結
        退步題 = {} if 收退步題 else None
        轉, 例 = 比(A, B, 退步題=退步題)
        cA, cB = (collections.Counter((v['判'] for v in A.values())), collections.Counter((v['判'] for v in B.values())))
        報['路'][路] = {'舊': dict(cA), '新': dict(cB), '變動': 轉, '例': 例, '主欄同名': 主a == 主b, '峰值MB': [ma, mb], '取自快取': {'舊': 快a, '新': 快b}, '快取沒吃到': 沒吃}
        if 退步題 is not None:
            報['路'][路]['退步題'] = 退步題
        if 抽:
            有變 = sorted((k for k in 抽 if k in A and k in B and ((A[k].get('判'), A[k].get('值')) != (B[k].get('判'), B[k].get('值')))))
            報['路'][路]['細選抽檢'] = {'題數': len(抽), '有變': 有變}
        if 細報 is not None:
            報['細選'] = 細報
        峰們 += [m for m in (ma, mb) if m]
    新錯 = sum((r['變動'].get('對→錯', 0) + r['變動'].get('拒→錯', 0) for r in 報['路'].values()))
    報['通過'] = 新錯 == 0 and (not any((r.get('細選抽檢', {}).get('有變') for r in 報['路'].values())))
    報['秒'] = round(time.time() - t0, 1)
    報['峰值MB（單臂最大）'] = max(峰們) if 峰們 else None
    報['時間'] = time.strftime('%Y-%m-%d %H:%M')
    if not 新:
        報['檔雜湊'] = {r: git('hash-object', '--', 相G + '/' + r, ok=True).strip() for r in 改}
    最近檔.write_text(json.dumps(報, ensure_ascii=False, indent=1), encoding='utf-8')
    with open(紀錄檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(報, ensure_ascii=False) + '\n')
    return 報

def 印(報):
    print(f"快驗 {報['舊']} → {報['新']}\u3000旗 {' '.join(報['旗']) or '—'}")
    print(f"  改檔 {len(報['改檔'])}：{'、'.join(報['改檔'][:8])}{(' …' if len(報['改檔']) > 8 else '')}")
    print(f"  {報['影響']}；影響 {報['影響題數']} 題{('（太大，只取上限）' if 報['影響太大'] else '')}＋樣本 {報['樣本題數']} ＝ 跑 {報['跑題數']} 題")
    for 路, r in 報['路'].items():
        print(f"  {路}：舊 {r['舊']} → 新 {r['新']}\u3000變動 {r['變動'] or '無'}\u3000峰值MB {r['峰值MB']}")
        if r.get('取自快取'):
            print(f"      舊版 {r['取自快取']['舊']} 題、新版 {r['取自快取']['新']} 題取自快取（共 {報['跑題數']} 題）" + ''.join((f'；{k}臂沒吃到：{v}' for k, v in (r.get('快取沒吃到') or {}).items())) + (f"；只剩一臂要跑，切 {報['分片'][路]} 片並跑" if (報.get('分片') or {}).get(路, 1) > 1 else ''))
        for t, ks in r['例'].items():
            print(f"      {t}：{'、'.join(ks)}")
        if r.get('細選抽檢'):
            c = r['細選抽檢']
            print(f"      細選抽檢 {c['題數']} 題：" + ('沒變（追蹤沒漏）' if not c['有變'] else '⚠ 有變 ' + '、'.join(c['有變']) + '（覆蓋追蹤有漏，這次不算通過）'))
    if 報.get('細選'):
        print(f"  細選：檔案層級 {報['細選']['檔案層級題數']} 題 → 函式層級 {(報['細選']['函式層級題數'] if 報['細選']['函式層級題數'] is not None else '退回')}" + (f" → 交集 {報['細選']['交集題數']} 題" if '交集題數' in 報['細選'] else ''))
    print(f"  {('通過' if 報['通過'] else '擋下：有新錯（對→錯／拒→錯）或細選抽檢有變')}\u3000{報['秒']} 秒")
    if 報['通過'] and 報['新'].startswith('工作區'):
        print('  提交後跑：python -B -X utf8 分層\\快驗.py 登記 [commit]  → 進 待全卡驗收.jsonl（用檔內容雜湊對回這次快驗；提交前別再改這些檔）')

def _對得上(報, c):
    if not 報.get('通過'):
        return False
    if not 報['新'].startswith('工作區'):
        return 報['新'] == c
    h = 報.get('檔雜湊') or {}
    return bool(h) and all((git('rev-parse', f'{c}:{相G}/{r}', ok=True).strip() == v for r, v in h.items()))

def 登記(commit='HEAD'):
    c = 短(commit)
    紀錄 = [json.loads(l) for l in 紀錄檔.read_text(encoding='utf-8').splitlines() if l.strip()] if 紀錄檔.exists() else []
    報 = next((r for r in reversed(紀錄) if _對得上(r, c)), None)
    註 = []
    if 報 is None:
        raise SystemExit(f'找不到測過 {c} 這版程式、而且通過的快驗（快驗紀錄.jsonl）。先 跑 再提交；提交後又改檔就要重跑')
    列 = {'commit': c, '基準': 報['舊'], '旗': 報.get('旗', []), '登記': time.strftime('%Y-%m-%d %H:%M'), '快驗': {k: 報[k] for k in ('改檔', '影響題數', '跑題數', '秒')}, '快驗變動': {路: r['變動'] for 路, r in 報['路'].items()}, '注意': 註, '狀態': '待驗'}
    with open(待驗檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(列, ensure_ascii=False) + '\n')
    print('已登記', c, '；' + '；'.join(註) if 註 else '')

def 測鎖版(版='HEAD'):
    import tempfile
    sys.path.insert(0, '__internal__/團隊系統')
    from 安全啟動 import 跑 as 安跑
    新名 = '_鎖版測試_新檔'
    新檔 = G / f'{新名}.py'
    舊 = git('ls-files', '--', 相G + '/*.py').splitlines()
    有 = next((Path(x).stem for x in 舊 if str(Path(x).parent.as_posix()) == 相G and Path(x).stem.isidentifier()))
    夾 = Path(tempfile.mkdtemp(prefix='測鎖版_'))
    量源 = f"""import sys, importlib.util\nsys.path.insert(0, {str(G)!r})\ntry:\n    import {新名}\n    print('鎖版測試 新檔 讀到', {新名}.X)\nexcept ModuleNotFoundError as e:\n    print('鎖版測試 新檔 讀不到')\nprint('鎖版測試 舊檔 origin', importlib.util.find_spec({有!r}).origin)\nsys.path.insert(0, {str(根 / '專案' / '倉鼠' / '詞層')!r})\nprint('鎖版測試 外檔 origin', importlib.util.find_spec('雙核守門').origin)\nif False:\n    for x in []:\n        R[x["題號"]] = x\n    (Path(__file__).resolve().parent / ("result_"))\n"""
    cfg = {'G': str(G), '換': {}, '量源': 量源, '題': [], 'argv': [], '出': str(夾), '鎖版': git('rev-parse', 版).strip(), '相G': 相G, '根': str(根)}
    (夾 / 'c.json').write_text(json.dumps(cfg, ensure_ascii=False), encoding='utf-8')
    (夾 / '啟動.py').write_text(啟動碼, encoding='utf-8')
    try:
        新檔.write_text("X = '磁碟半成品'\n", encoding='utf-8')
        _, 文 = 安跑([sys.executable, '-B', '-X', 'utf8', str(夾 / '啟動.py'), str(夾 / 'c.json')], 出檔=夾 / 'out.log', 逾時秒=120, 排程=False)
    finally:
        新檔.unlink()
    結 = [('新檔讀不到（不退回磁碟）', '鎖版測試 新檔 讀不到' in 文), ('有追蹤的檔從 git 拿', f'origin git:{有}' in 文), ('語法模組外（倉鼠\\詞層）也從 git 拿', '外檔 origin git:雙核守門' in 文)]
    for n, ok in 結:
        print(('✓ ' if ok else '✗ ') + n)
    if not all((ok for _, ok in 結)):
        print(文[-800:])
    return all((ok for _, ok in 結))

def 排程(誰, 做什麼, mb, 分):
    p = '__internal__/團隊系統'
    if p not in sys.path:
        sys.path.insert(0, p)
    from 排程守門 import 守門
    return 守門(誰, 做什麼, mb=mb, 分=分)
if __name__ == '__main__':
    if sys.argv[1:2] == ['跑']:
        排程('快驗', '快驗 ' + ' '.join((x for x in sys.argv[2:] if x not in ('--不排程', '--不等')))[:80], 700, 3)
    a = sys.argv[1:]
    kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
    if a[:1] == ['跑']:
        報 = 跑(舊=kv.get('--舊', 'HEAD'), 新=kv.get('--新'), 旗=[x for x in kv.get('--旗', '').split(',') if x], 只檔=[x for x in kv.get('--只檔', '').split(',') if x] or None, 上限=int(kv.get('--上限', 1500)), 路名=tuple(kv.get('--路', '方言').split(',')), 只樣本='--只樣本' in a, 用快取='--不用快取' not in a, 細選='--不細選' not in a)
        印(報)
        sys.exit(0 if 報['通過'] else 1)
    elif a[:1] == ['登記']:
        登記(a[1] if len(a) > 1 and (not a[1].startswith('--')) else 'HEAD')
    elif a[:1] == ['測鎖版']:
        sys.exit(0 if 測鎖版() else 1)
    elif a[:1] == ['樣本']:
        s = 建樣本() if '--重抽' in a else 樣本()
        print('樣本', len(s['題']), '題；種子', s['種子'], '；分層', len(s['分層']))
    else:
        print(__doc__)
