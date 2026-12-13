# -*- coding: utf-8 -*-
import hashlib, json, os, random, re, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
共用 = Path('__internal__/Agent共用')
快取 = HERE / '分層' / '.覆蓋快取' / '兩臂'
抽檢率 = float(os.environ.get('結果沿用抽檢', '0.02'))
無窗 = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
_鎖 = threading.Lock()

def 開():
    if os.environ.get('結果沿用', '0') != '1':
        return False
    if not HERE.is_relative_to(共用.resolve()) and (not HERE.is_relative_to(共用)):
        return False
    if any((os.environ.get(k) for k in ('鎖版追蹤資料', '鎖版凍結加'))):
        return False
    for f in sys.meta_path:
        類 = f if isinstance(f, type) else type(f)
        m = 類.__module__
        檔 = getattr(sys.modules.get(m), '__file__', None) or ''
        if 檔 and os.path.normcase(os.path.abspath(檔)).startswith(os.path.normcase(str(共用)) + os.sep):
            continue
        if not (m.startswith(('_frozen_importlib', 'importlib', '_distutils_hack', 'six', 'pkg_resources', 'setuptools', 'zipimport')) or (m in ('鎖版跑', '__main__') and 類.__name__ == '鎖')):
            return False
    return True
_白 = []
舊環境 = {'1ffb5e71': '982fd924'}

def _白名單():
    if not _白:
        try:
            import 引擎服務開關
            _白.append(frozenset(引擎服務開關.讀開關註解()))
        except Exception:
            _白.append(frozenset())
    return _白[0]

def 環境指紋(額外=None, 開關=None):
    e = {k: v for k, v in os.environ.items() if (k in _白名單() or not k.isascii()) and (not k.startswith(('鎖版', '結果', '引擎服務', '引擎後備秒', '降解重跑_記帳', '雲端')))}
    e.update({k: str(v) for k, v in (額外 or {}).items()})
    自 = _自設()
    e = {k: _值(v) for k, v in e.items() if 自.get(k) != v}
    旗 = sorted({*[x for x in sys.argv if str(x).startswith('--不要')], *[str(x) for x in 開關 or []]})
    return hashlib.sha256(json.dumps(['結果庫-v1', sorted(e.items()), 旗], ensure_ascii=False).encode()).hexdigest()[:8]
_值記 = {}

def _值(v):
    if len(v) > 3 and (':' in v[:3] or v.startswith(('/', '\\'))):
        if v not in _值記:
            try:
                with open(v, 'rb') as f:
                    _值記[v] = '檔:' + hashlib.sha256(f.read()).hexdigest()[:16]
            except OSError:
                _值記[v] = v
        return _值記[v]
    return v

def _環境項():
    自 = _自設()
    return sorted(((k, v[:40]) for k, v in os.environ.items() if (k in _白名單() or not k.isascii()) and (not k.startswith(('鎖版', '結果', '引擎服務', '引擎後備秒', '降解重跑_記帳', '雲端'))) and (自.get(k) != v)))
_起環境 = dict(os.environ)
_自設記 = []

def _自設():
    if not _自設記:
        try:
            _自設記.append(json.loads((快取 / '自設.json').read_text(encoding='utf-8')))
        except (OSError, ValueError):
            _自設記.append({})
    return _自設記[0]

def 標自設():
    新 = {k: v for k, v in os.environ.items() if k not in _起環境 and (not k.isascii())}
    自 = _自設()
    加 = {k: v for k, v in 新.items() if k not in 自}
    if 加:
        自.update(加)
        try:
            快取.mkdir(parents=True, exist_ok=True)
            (快取 / '自設.json').write_text(json.dumps(自, ensure_ascii=False, indent=0), encoding='utf-8')
        except OSError:
            pass
_現 = []

def _臂():
    sys.path.insert(0, str(HERE / '工具'))
    import 兩臂
    return 兩臂

def 現版():
    if not _現:
        臂 = _臂()
        鎖 = os.environ.get('鎖版跑')
        if 鎖:
            v = dict(臂.解析版(鎖))
            樹 = 臂.樹(v['基'])
            來 = {}
            for p in os.environ.get('鎖版磁碟', '').split(os.pathsep):
                p = p.strip()
                if p and Path(p).resolve().is_relative_to(共用.resolve()) and ('兩臂.py' not in p):
                    來[Path(p).resolve().relative_to(共用.resolve()).as_posix()] = str(Path(p).resolve())
            if os.environ.get('鎖版覆蓋'):
                with open(os.environ['鎖版覆蓋'], encoding='utf-8') as fh:
                    for rel, src in json.load(fh).items():
                        來[rel.replace('\\', '/')] = src
            疊 = {}
            for rel, src in sorted(來.items()):
                if os.path.exists(src):
                    b = 臂.git('hash-object', '-w', '--', src).strip()
                    if b != 樹.get(rel):
                        疊[rel] = b
                elif rel in 樹:
                    疊[rel] = None
            v['疊'] = 疊
            if 疊:
                v['vid'] = v['基'][:10] + '+' + hashlib.sha256(json.dumps(sorted(疊.items())).encode()).hexdigest()[:8]
                v['名'] = f"{v['基'][:9]}＋{len(疊)} 檔（磁碟／覆蓋）"
        else:
            檔 = [x[3:] for x in 臂.git('status', '--porcelain=v1', '-z', '-uall', '--', '專案/手搓算術/語法模組', '專案/倉鼠').split('\x00') if len(x) > 3 and x.endswith('.py') and ('/工具/' not in x) and ('/.覆蓋快取/' not in x)]
            v = 臂.解析版('工作樹', 檔) if 檔 else 臂.解析版('HEAD')
            for rel, b in v['疊'].items():
                if b is not None:
                    臂.git('hash-object', '-w', '--', str(共用 / rel))
        _現.append(v)
    return _現[0]

class _跑:

    def __init__(self, 夾):
        self.夾 = 夾
        self.版 = json.loads((夾 / '版.json').read_text(encoding='utf-8'))
        self.子們 = {}

class _子:

    def __init__(self, 跑, 夾):
        self.跑, self.夾 = (跑, 夾)
        self._名 = None
        元p = 夾 / '元.json'
        元 = json.loads(元p.read_text(encoding='utf-8')) if 元p.exists() else {}
        self.載入 = set(元.get('載入', ()))
        self.讀檔 = 元.get('讀檔', {})
        self.有元 = 元p.exists()

    def 名(self):
        if self._名 is None:
            p = self.夾 / '函.txt'
            self._名 = p.read_text(encoding='utf-8').splitlines() if p.exists() else []
        return self._名

    def 讀(self, 位):
        with open(self.夾 / '題.jsonl', 'rb') as f:
            f.seek(位)
            return json.loads(f.readline().decode('utf-8'))
_索 = {}
_跑們 = {}
_資新記 = {}
_差記 = {}
_作廢 = set()
_列 = re.compile(b'^\\{"k": "((?:[^"\\\\]|\\\\.)*)", "\\xe6\\x96\\x87": "([0-9a-f]{16})"')

def _索引子(子, 環境):
    p = 子.夾 / '題.jsonl'
    大 = p.stat().st_size
    ip = 子.夾 / '索引.json'
    舊 = {}
    try:
        舊 = json.loads(ip.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        pass
    列 = 舊.get('列', []) if 舊.get('大小', 0) <= 大 else []
    起 = 舊.get('大小', 0) if 列 else 0
    if 起 < 大:
        with open(p, 'rb') as f:
            f.seek(起)
            位 = 起
            for l in f:
                if not l.endswith(b'\n'):
                    break
                m = _列.match(l)
                if m:
                    列.append([m.group(2).decode(), m.group(1).decode('utf-8'), 位, b'"\xe5\x87\xbd": null' not in l])
                位 += len(l)
            起 = 位
        try:
            ip.write_text(json.dumps({'大小': 起, '列': 列}, ensure_ascii=False), encoding='utf-8')
        except OSError:
            pass
    for 文, k, 位, 有函 in 列:
        _索.setdefault((文, 環境), []).append((子, 位, 有函))

def _載():
    if _跑們:
        return
    for 夾 in sorted((快取 / '跑').glob('*_*')):
        if not (夾 / '版.json').exists():
            continue
        r = _跑(夾)
        _跑們[夾.name] = r
        環境 = 夾.name.rsplit('_', 1)[1]
        環境 = 舊環境.get(環境, 環境)
        for 子夾 in sorted((x for x in 夾.iterdir() if x.is_dir())):
            if (子夾 / '題.jsonl').exists() and (子夾 / '元.json').exists():
                s = _子(r, 子夾)
                r.子們[子夾.name] = s
                _索引子(s, 環境)
    p = 快取 / '沿用作廢.jsonl'
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(l)
                _作廢.add((d['樞'], d['源'], d['現']))
            except (ValueError, KeyError):
                pass
_視角記 = {}

def _視角(p, 目標表):
    if os.environ.get('鎖版跑'):
        疊 = 現版()['疊']
        if p in 疊:
            return 疊[p]
        return _臂()._資料視角(p, 目標表)
    if p not in _視角記:
        try:
            _視角記[p] = _臂().blob((共用 / p).read_bytes())
        except OSError:
            _視角記[p] = None
    return _視角記[p]

def _資新(子, 目標表):
    k = (str(子.夾), 現版()['vid'], bool(os.environ.get('鎖版跑')))
    if k not in _資新記:
        臂 = _臂()
        _資新記[k] = all((_視角(p, 目標表) == v['blob'] for p, v in 子.讀檔.items() if not any((w in p for w in 臂.資料不計))))
    return _資新記[k]

def _差(C, 目標版):
    k = (str(C.夾), 目標版['vid'])
    if k in _差記:
        return _差記[k]
    臂 = _臂()
    鍵 = hashlib.sha256(json.dumps([C.跑.版['vid'], 目標版['vid'], sorted(C.載入), sorted(((p, v['blob']) for p, v in C.讀檔.items()))], ensure_ascii=False).encode()).hexdigest()[:20]
    p = 快取 / '差' / f'{鍵}.json'
    d = None
    if p.exists():
        try:
            x = json.loads(p.read_text(encoding='utf-8'))
            d = {'改': set(x['改']), '整檔': set(x['整檔']), '退': x['退'], '註': x['註'], '閘': set(x['閘']), '敏': {n: set(v) if v is not None else None for n, v in x['敏'].items()}}
        except (OSError, ValueError, KeyError):
            d = None
    if d is None:
        d = 臂.差(C.跑.版, 目標版, C.載入, C.讀檔)
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({'改': sorted(d['改']), '整檔': sorted(d['整檔']), '退': d['退'], '註': d['註'], '閘': sorted(d['閘']), '敏': {n: sorted(v) if v is not None else None for n, v in d['敏'].items()}}, ensure_ascii=False), encoding='utf-8')
        except OSError:
            pass
    名 = C.名()
    ids = {i for i, n in enumerate(名) if n in d['改'] or n.partition(':')[0] in d['整檔']}
    _差記[k] = (d, ids)
    return _差記[k]

def _碰(C, rec, d, ids, 文):
    if d['退']:
        return True
    t = 文.lower()
    if d['閘'] and any((w in t for w in d['閘'])):
        return True
    名 = C.名()
    行 = rec.get('行') or {}
    for i in rec['函']:
        if i in ids:
            n = 名[i]
            s, ls = (d['敏'].get(n), 行.get(str(i)))
            if s is None or ls is None or set(ls) & s:
                return True
    return False

def 查(題文, 開關=None, 要步=True):
    文 = hashlib.sha256(題文.encode('utf-8')).hexdigest()[:16]
    本 = _本程序.get((文, 環境指紋(開關=開關)))
    if 本 is not None:
        return (本, f"沿用 {現版()['基'][:9]}（同版、本程序剛跑過）", None, None)
    _載()
    候 = _索.get((文, 環境指紋(開關=開關)))
    if not 候:
        return None
    現 = 現版()
    t現 = _臂().版表(現)
    結 = []
    for 子, 位, 有函 in 候:
        結.append((子, 位, 有函))
    載入全 = set().union(*[s.載入 for s, _, h in 結])
    for 子, 位, 有函 in sorted(結, key=lambda x: x[0].跑.版['vid'] != 現['vid']):
        rec = 子.讀(位)
        if 要步 and '步' not in rec or rec.get('基準') is False:
            continue
        if not _資新(子, t現):
            continue
        if 子.跑.版['vid'] == 現['vid']:
            return (rec, f"沿用 {子.跑.版['基'][:9]}（同版）", None, None)
        if 子.載入 and _同引擎(子.跑.版, t現, 載入全 | 子.載入):
            return (rec, f"沿用 {子.跑.版['基'][:9]}（引擎載入檔全同）", None, None)
    for C, 位C, 有函 in 結:
        if not 有函 or not C.有元:
            continue
        recC = C.讀(位C)
        if recC.get('基準') is False:
            continue
        d現, ids現 = _差(C, 現)
        if _碰(C, recC, d現, ids現, 題文):
            continue
        for 子, 位, _h in 結:
            rec = recC if 子 is C and 位 == 位C else 子.讀(位)
            if 要步 and '步' not in rec or rec.get('基準') is False:
                continue
            if (str(C.夾), str(子.夾), 現['vid']) in _作廢 or not _資新(子, t現):
                continue
            dR, idsR = _差(C, 子.跑.版)
            if not _碰(C, recC, dR, idsR, 題文):
                return (rec, f"沿用 {子.跑.版['基'][:9]}（這題走過的函式沒被改到；覆蓋 {C.跑.版['基'][:9]}）", (str(C.夾), str(子.夾)), (C, recC))
    return None

def _同引擎(版, 目標表, 載入全):
    t = _臂().版表(版)
    return not any((p.endswith('.py') and t.get(p) != 目標表.get(p) and (p in 載入全) for p in set(t) | set(目標表)))

def 還原(rec, 說):
    from fractions import Fraction
    答 = rec.get('答')
    try:
        答 = Fraction(答) if 答 is not None else None
    except (ValueError, ZeroDivisionError):
        pass
    return {'答': 答, '欄': rec.get('欄'), '路': rec.get('路'), '步驟': list(rec.get('步') or []), '標記': list(rec.get('標記') or []), '拒因': rec.get('因') or '', '各路': {}, '沿用': 說}
_寫 = []

def _寫處(開關):
    if not _寫:
        現 = 現版()
        夾 = 快取 / '跑' / f"{現['vid']}_{環境指紋(開關=開關)}"
        子 = 夾 / f"入口_{time.strftime('%m%d%H%M%S')}_{os.getpid()}"
        子.mkdir(parents=True, exist_ok=True)
        (夾 / '版.json').write_text(json.dumps({k: 現[k] for k in ('基', '疊', 'vid', '名')}, ensure_ascii=False), encoding='utf-8')
        (子 / '函.txt').write_text('', encoding='utf-8')
        _寫.append(子)
        _元(子)
    return _寫[0]

def _元(子):
    載入 = sorted({os.path.relpath(m.__file__, 共用).replace('\\', '/') for m in list(sys.modules.values()) if isinstance(getattr(m, '__file__', None), str) and m.__file__.endswith('.py') and os.path.normcase(os.path.abspath(m.__file__)).startswith(os.path.normcase(str(共用)) + os.sep)})
    讀檔 = {}
    for rel, rs in list(_讀.items()):
        if os.path.normcase(os.path.abspath(共用 / rel)) in _寫過:
            continue
        try:
            with open(共用 / rel, 'rb') as fh:
                讀檔[rel] = {'blob': _臂().blob(fh.read()), '讀者': sorted(rs)}
        except OSError:
            讀檔[rel] = {'blob': None, '讀者': sorted(rs)}
    (子 / '元.json').write_text(json.dumps({'載入': 載入, '讀檔': 讀檔, '版': 現版()['基'], '來源': '引擎.解 入口'}, ensure_ascii=False), encoding='utf-8')
_讀 = {}
_寫過 = set()
_根n = os.path.normcase(str(共用)) + os.sep
_本n = os.path.normcase(str(Path(__file__).resolve()))

def _審(ev, args):
    if ev != 'open' or not 開():
        return
    p, mode = (args[0], args[1])
    if not isinstance(p, str):
        return
    if isinstance(mode, str) and any((c in mode for c in 'wax+')):
        _寫過.add(os.path.normcase(os.path.abspath(p)))
        return
    n = os.path.normcase(os.path.abspath(p))
    if not n.startswith(_根n) or n.endswith(('.py', '.pyc')) or '__pycache__' in n or ('覆蓋快取' in n):
        return
    f = sys._getframe(1)
    while f is not None:
        fn = f.f_code.co_filename
        fnn = os.path.normcase(os.path.abspath(fn)) if fn and (not fn.startswith('<')) else ''
        if fnn.startswith(_根n) and fnn != _本n and fnn.endswith('.py') and ('鎖版跑' not in fnn):
            _讀.setdefault(os.path.relpath(p, 共用).replace('\\', '/'), set()).add(os.path.relpath(fn, 共用).replace('\\', '/'))
            break
        f = f.f_back
if 開() and os.environ.get('結果庫不追讀檔') != '1':
    sys.addaudithook(_審)
_計 = {'t': None, 'c': None, 'p': None, 'n判': 0, 'n命': 0, 'n跑': 0}

def _滑(舊, 新, a=0.1):
    return 新 if 舊 is None else 舊 * (1 - a) + 新 * a

def 值得判斷():
    if _計['n判'] < 20 or _計['t'] is None or _計['c'] is None or (_計['p'] is None):
        return True
    return _計['c'] < _計['p'] * _計['t'] or random.random() < 0.05

def 記判斷(秒, 命中):
    _計['c'] = _滑(_計['c'], 秒)
    _計['p'] = _滑(_計['p'], 1.0 if 命中 else 0.0, 0.05)
    _計['n判'] += 1
    _計['n命'] += bool(命中)

def 記真跑(秒):
    _計['t'] = _滑(_計['t'], 秒)
    _計['n跑'] += 1

def 期望():
    t, c, p = (_計['t'], _計['c'], _計['p'])
    選 = '判斷' if 值得判斷() else '直接跑'
    return {'t': t, 'c': c, 'p': p, '選': 選, '判斷數': _計['n判'], '命中數': _計['n命'], '真跑數': _計['n跑'], '說': f"t={t:.2f}s c={c * 1000:.1f}ms p={p:.2f} → c {('<' if c < p * t else '≥')} p·t={p * t:.2f}s → {選}" if None not in (t, c, p) else '資料不足（先判斷）'}
_本程序 = {}
_元態 = [None]

def 記(題文, r, 秒, 開關=None):
    with _鎖:
        子 = _寫處(開關)
        答 = r.get('答')
        rec = {'k': '入口:' + hashlib.sha256(題文.encode('utf-8')).hexdigest()[:12], '文': hashlib.sha256(題文.encode('utf-8')).hexdigest()[:16], '欄': r.get('欄'), '答': None if 答 is None else str(答), '路': r.get('路'), '因': None if r.get('欄') == '主' else str(r.get('拒因') or '')[:200], '例外': None, '秒': round(秒, 3), '函': None, '步': [str(x) for x in r.get('步驟') or []][:200], '標記': [str(x) for x in r.get('標記') or []][:50]}
        with open(子 / '題.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        _本程序[rec['文'], 環境指紋(開關=開關)] = rec
        態 = (len(sys.modules), sum((len(v) for v in _讀.values())))
        if 態 != _元態[0]:
            _元態[0] = 態
            _元(子)

def 作廢(鍵, 說):
    p = 快取 / '沿用作廢.jsonl'
    with _鎖:
        _作廢.add((鍵[0], 鍵[1], 現版()['vid']))
        with open(p, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'樞': 鍵[0], '源': 鍵[1], '現': 現版()['vid'], '說': 說, '時間': time.strftime('%m-%d %H:%M:%S')}, ensure_ascii=False) + '\n')

def 抽檢():
    return random.random() < 抽檢率

def 搬(題文, 舊, 開關=None):
    rec, 說, _鍵, 覆 = 舊
    with _鎖:
        子 = _寫處(開關)
        rec2 = {k: v for k, v in rec.items() if k not in ('函', '行')}
        rec2.update({'k': rec.get('k'), '文': hashlib.sha256(題文.encode('utf-8')).hexdigest()[:16], '秒': 0.0, '沿用自': 說, '基準': not 現版()['疊'], '函': None})
        if 覆 is not None:
            C, recC = 覆
            名C = C.名()
            名p = 子 / '函.txt'
            名們 = 名p.read_text(encoding='utf-8').splitlines()
            id = {n: i for i, n in enumerate(名們)}
            新名 = []

            def 號(n):
                if n not in id:
                    id[n] = len(名們) + len(新名)
                    新名.append(n)
                return id[n]
            rec2['函'] = [號(名C[i]) for i in recC['函'] if i < len(名C)]
            rec2['行'] = {str(號(名C[int(i)])): v for i, v in (recC.get('行') or {}).items() if int(i) < len(名C)}
            if 新名:
                with open(名p, 'a', encoding='utf-8') as f:
                    f.write(''.join((n + '\n' for n in 新名)))
        rec2 = {'k': rec2.pop('k'), '文': rec2.pop('文'), **rec2}
        with open(子 / '題.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec2, ensure_ascii=False) + '\n')
        _本程序[rec2['文'], 環境指紋(開關=開關)] = rec2

def 自測(題文=None, 改檔='專案/手搓算術/語法模組/關係網.py'):
    import tempfile
    臂 = _臂()
    sha = 臂.git('rev-parse', 'HEAD').strip()
    題文 = 題文 or 'Tom has 3 apples and buys 2 more. How many apples does he have?'
    題文 = 題文 + f" ({time.strftime('%H%M%S')})" if '(' not in 題文 else 題文
    磁 = [str(HERE / f) for f in ('結果庫.py', '引擎.py')]
    暫 = Path(tempfile.mkdtemp(prefix='結果庫自測_'))
    原 = 臂.git('show', f'{sha}:{改檔}')
    改 = 暫 / Path(改檔).name
    改.write_text(原 + '\n# 結果庫自測：改一行\n_結果庫自測 = 1\n', encoding='utf-8')
    清單 = 暫 / '覆蓋.json'
    清單.write_text(json.dumps({改檔: str(改)}, ensure_ascii=False), encoding='utf-8')
    題檔 = 暫 / '題.txt'
    題檔.write_text(題文, encoding='utf-8')
    結 = []
    for 名, 覆 in (('①真跑', False), ('②同版', False), ('③改檔', True)):
        e = dict(os.environ, 結果沿用='1', 結果沿用抽檢='0', PYTHONIOENCODING='utf-8', 鎖版磁碟=os.pathsep.join(磁), 鎖版who='結果庫自測')
        e.pop('鎖版覆蓋', None)
        if 覆:
            e['鎖版覆蓋'] = str(清單)
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(共用 / '專案' / '團隊系統' / '鎖版跑.py'), f'--版={sha}', str(HERE / '結果庫.py'), '_解一', str(題檔)], capture_output=True, text=True, encoding='utf-8', errors='replace', env=e, cwd=str(HERE), creationflags=無窗)
        行 = [l for l in (r.stdout or '').splitlines() if l.startswith('{')]
        x = json.loads(行[-1]) if 行 else {'錯': (r.stderr or '')[-300:]}
        結.append((名, x))
        print(名, json.dumps(x, ensure_ascii=False), flush=True)
    過 = not 結[0][1].get('沿用') and bool(結[1][1].get('沿用')) and ('錯' not in 結[2][1]) and (not 結[2][1].get('沿用'))
    print('自測', '過' if 過 else '不過', '（①真跑、②同版要沿用、③改了 ' + Path(改檔).name + ' 不得沿用）', flush=True)
    return 過
if __name__ == '__main__':
    if sys.argv[1:2] == ['_解一']:
        sys.path.insert(0, str(HERE))
        import 引擎
        q = Path(sys.argv[2]).read_text(encoding='utf-8')
        r = 引擎.解(q)
        print(json.dumps({'答': None if r.get('答') is None else str(r.get('答')), '欄': r.get('欄'), '沿用': r.get('沿用'), '版': 現版()['vid'], '期望': sys.modules['結果庫'].期望()['說'], '開': 開(), '環境': 環境指紋(), '環境項': _環境項(), '候': len(_索.get((hashlib.sha256(q.encode('utf-8')).hexdigest()[:16], 環境指紋()), []))}, ensure_ascii=False))
    elif sys.argv[1:2] == ['連跑']:
        sys.path.insert(0, str(HERE))
        import 引擎
        N = int(sys.argv[2]) if sys.argv[2:3] else 300
        t0 = time.time()
        題們 = [json.loads(l) for l in open(HERE / '造表線' / '量測' / 'GPT開發題.jsonl', encoding='utf-8') if l.strip()][:N]
        沿 = 0
        例 = None
        for d in 題們:
            r = 引擎.解(d['題目'])
            if r.get('沿用'):
                沿 += 1
                例 = 例 or [d['題號'], r.get('欄'), None if r.get('答') is None else str(r.get('答')), r.get('沿用')]
        print(json.dumps({'題': N, '沿用': 沿, '真跑': N - 沿, '總秒': round(time.time() - t0, 1), '版': 現版()['vid'], '期望': sys.modules['結果庫'].期望(), '例': 例}, ensure_ascii=False, default=str))
    elif sys.argv[1:2] == ['自測']:
        sys.exit(0 if 自測(*(sys.argv[2:3] or [None])) else 1)
    else:
        print(__doc__)
