# -*- coding: utf-8 -*-
import ast, collections, hashlib, json, os, random, re, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent
if str(G) not in sys.path:
    sys.path.insert(0, str(G))
from 分層 import 快驗 as Q
快取夾 = HERE / '.覆蓋快取'
_圖記 = []
_原圖 = Q.import圖

def _一次圖():
    if not _圖記:
        _圖記.append(_原圖())
    return _圖記[0]
Q.import圖 = _一次圖
抽檢數 = 20
_追蹤頭 = '\nimport sys as _s, os as _o, json as _j, threading as _th, atexit as _ae, functools as _ft\nfrom time import perf_counter as _追鐘\n_追始 = _追鐘()\n_追計時 = {}\n_追cfg = _j.load(open(_s.argv[1], encoding="utf-8"))\n_追G = _o.path.normcase(_追cfg["G"]) + _o.sep\n_當前 = [None]\n_覆 = {}\n_表 = {}\n_rel = {}\n_熱 = set(_追cfg.get("熱") or ())\n_行 = {}\ndef _mk(i, base, clear):\n    def lt(frame, event, arg):\n        if event == "line":\n            q = _當前[0] or "*"\n            b = _行.get(q)\n            if b is None:\n                b = _行[q] = set()\n            b.add(i * 100000 + frame.f_lineno - base)\n        elif event == "return" and clear:\n            _當前[0] = None\n        return lt\n    return lt\ndef _tr(frame, event, arg):\n    co = frame.f_code\n    fn = co.co_filename\n    r = _rel.get(fn)\n    if r is None:\n        n = _o.path.normcase(fn)\n        r = fn.replace("/", _o.sep)[len(_追G):].replace("\\\\", "/") if n.startswith(_追G) and n.endswith(".py") else ""\n        _rel[fn] = r\n    loc = None\n    if _當前[0] is None:\n        # 量檔主迴圈（模組層 for k, x in R.items(): …）直接呼叫的函式：題號取那一圈的 k，回傳時清掉\n        fb = frame.f_back\n        if fb is not None and fb.f_code.co_name == "<module>" and fb.f_code.co_filename.endswith("量_正版卡全部.py"):\n            kk = fb.f_globals.get("k")\n            if isinstance(kk, str) and kk.startswith("train-"):\n                _當前[0] = kk\n                frame.f_trace_lines = False\n                loc = _清\n    if r:\n        k = r + ":" + co.co_qualname\n        i = _表.get(k)\n        if i is None:\n            i = _表[k] = len(_表)\n        q = _當前[0] or "*"\n        b = _覆.get(q)\n        if b is None:\n            b = _覆[q] = set()\n        b.add(i)\n        if k in _熱:\n            frame.f_trace_lines = True\n            return _mk(i, co.co_firstlineno, loc is _清)\n    return loc\ndef _清(frame, event, arg):\n    if event == "return":\n        _當前[0] = None\n    return _清\ndef __覆蓋包(f):\n    pos = 1 if f.__name__ == "跑" else 0\n    @_ft.wraps(f)\n    def w(*a, **k):\n        x = a[pos] if len(a) > pos else None\n        q = x.get("題號") if isinstance(x, dict) else None\n        prev = _當前[0]\n        _當前[0] = q or prev\n        try:\n            return f(*a, **k)\n        finally:\n            _當前[0] = prev\n    return w\n_讀 = set()\ndef _稽(ev, args):\n    if ev == "open" and args and isinstance(args[0], str):\n        m = args[1] if len(args) > 1 else "r"\n        if (m is None or "r" in str(m)) and not str(m).count("w") and not str(m).count("a"):\n            n = _o.path.normcase(_o.path.abspath(args[0]))\n            if n.startswith(_追G) and not n.endswith((".py", ".pyc")):\n                _讀.add(_o.path.abspath(args[0])[len(_追G):].replace("\\\\", "/"))\n_s.addaudithook(_稽)\ndef _寫覆():\n    cfg = _追cfg\n    開始 = _追鐘()\n    名 = [None] * len(_表)\n    for k, i in _表.items():\n        名[i] = k\n    覆蓋 = {"函式": 名, "題": {q: sorted(v) for q, v in _覆.items()}, "讀檔": sorted(_讀), "行": {q: sorted(v) for q, v in _行.items()}, "熱": sorted(_熱)}\n    整理完 = _追鐘()\n    with open(_o.path.join(cfg["出"], "覆蓋.json"), "w", encoding="utf-8") as f:\n        _j.dump(覆蓋, f, ensure_ascii=False)\n    _追計時.update({"覆蓋整理": 整理完 - 開始, "覆蓋暫檔寫入": _追鐘() - 整理完})\n    try:\n        with open(_o.path.join(cfg["出"], "覆蓋計時.json"), "w", encoding="utf-8") as f:\n            _j.dump(_追計時, f, ensure_ascii=False)\n    except OSError:\n        pass  # 計時檔寫不出時，仍可使用剛寫好的覆蓋暫檔。（電腦Codex 覆蓋索引分段計時，X 第十一任併入）\n_ae.register(_寫覆)\n_s.settrace(_tr)\n_th.settrace(_tr)\n'

def _追蹤啟動碼():
    s = Q.啟動碼
    old = 'exec(compile(s, 量, "exec"), {"__name__": "__main__", "__file__": 量, "__快驗題": 題, "__快驗出": cfg["出"]})'
    if old not in s:
        raise SystemExit('快驗.啟動碼 的 exec 行改了，細選對不上')
    包 = 'import re as _re2\ns, _n3 = _re2.subn(r"\\ndef 跑\\(f, x, 欄, 名\\):", "\\n@__覆蓋包\\ndef 跑(f, x, 欄, 名):", s, count=1)\ns, _n4 = _re2.subn(r"\\ndef 前處理\\(x\\):", "\\n@__覆蓋包\\ndef 前處理(x):", s, count=1)\nif _n3 != 1 or _n4 != 1:\n    raise SystemExit(f"量檔的 跑／前處理 定義改了（{_n3}、{_n4}），細選對不上")\n'
    new = 'exec(compile(s, 量, "exec"), {"__name__": "__main__", "__file__": 量, "__快驗題": 題, "__快驗出": cfg["出"], "__覆蓋包": __覆蓋包})'
    new = '_量始 = _追鐘()\n_追計時["子程序啟動配置"] = _量始 - _追始\ntry:\n    ' + new + '\nfinally:\n    _追計時["量檔執行含追蹤"] = _追鐘() - _量始'
    return _追蹤頭 + s.replace(old, 包 + new)

def _讀檔指紋(rels):
    h = {}
    for r in rels:
        p = G / r
        try:
            h[r] = hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.is_file() else None
        except OSError:
            h[r] = None
    return h
熱門檻 = 0.2

def 熱函式(c=None):
    d = 找快取(c) if c else None
    d = d or 找快取()
    if not d:
        return set()
    n = max(1, len(d['題']) - 1)
    c_ = collections.Counter((i for q, v in d['題'].items() if q != '*' for i in v))
    候 = {d['函式'][i] for i, m in c_.items() if m / n >= 熱門檻 and '<' not in d['函式'][i].rpartition('.')[2]}
    out, 源 = (set(), {})
    for k in 候:
        rel, _, qual = k.partition(':')
        if rel not in 源:
            源[rel] = _源(c or d['版'], rel)
        try:
            f = _找函式(源[rel], qual) if 源[rel] else None
        except SyntaxError:
            f = None
        if f is not None and f.end_lineno - f.lineno >= 20:
            out.add(k)
    return out

def 快取檔(c):
    return 快取夾 / f'{c}_方言.json'

def 建(版='HEAD'):
    開始 = time.perf_counter()
    c = Q.短(版)
    環境 = _覆蓋環境()
    選題資料 = _選題資料()
    if None in 選題資料.values():
        raise SystemExit('建覆蓋停止：有選題檔不存在或讀不了')
    題 = Q.開發題()
    選題完 = time.perf_counter()
    try:
        熱 = 熱函式(c)
    except (OSError, ValueError, TypeError, KeyError, IndexError, SystemExit) as e:
        print(f'舊覆蓋的熱函式清單不可用，從純函式追蹤重建：{str(e)[:100]}', flush=True)
        熱 = set()
    熱完 = time.perf_counter()
    d, 判, argv, 秒, 子分段, 段 = _追跑(c, 題, 熱)
    讀回完 = time.perf_counter()
    if _選題資料() != 選題資料:
        raise SystemExit('建覆蓋停止：量測期間選題資料有變')
    d.update({'版': c, '路': '方言', 'argv': argv, '資料': _讀檔指紋(d['讀檔']), '秒': 秒, '時間': time.strftime('%Y-%m-%d %H:%M'), '題數': len(題), '判': 判, '環境': 環境, '選題資料': 選題資料})
    雜湊完 = time.perf_counter()
    快取夾.mkdir(exist_ok=True)
    _覆蓋依賴(d)
    _寫收據(快取檔(c), d)
    寫完 = time.perf_counter()
    分段 = {'鎖版選題': 選題完 - 開始, '換表': 段['換表'], '啟動準備含熱函式': 熱完 - 選題完 + 段['準備'], '子程序': 段['子程序'], '讀回': 段['讀回'], '資料指紋': 雜湊完 - 讀回完, '正式快取寫入': 寫完 - 雜湊完, '合計': 寫完 - 開始}
    計時 = {'版': c, '單位': '秒', '父': {k: round(v, 3) for k, v in 分段.items()}, '子明細': 子分段}
    print('覆蓋重建分段 ' + json.dumps(計時, ensure_ascii=False), flush=True)
    n函 = len(d['函式'])
    平均 = sum((len(v) for q, v in d['題'].items() if q != '*')) / max(1, len(d['題']) - ('*' in d['題']))
    print(f"覆蓋快取 {快取檔(c).name}：{len(d['題'])} 桶（含 *）、函式 {n函} 個、每題平均 {平均:.0f} 個；{d['秒']} 秒")
    return d

def _追跑(c, 題, 熱):
    開始 = time.perf_counter()
    換 = {rel: [Q.模組名(rel), src] for rel, src in Q.換表(c).items()}
    換表完 = time.perf_counter()
    夾 = Path(tempfile.mkdtemp(prefix='細選建_'))
    出 = 夾 / '臂'
    出.mkdir()
    量rel = '分層/量_正版卡全部.py'
    量源 = 換.pop(量rel)[1] if 量rel in 換 else None
    argv = Q.路們['方言'] + ['--標籤=細選建']
    cfg = {'G': str(G), '換': 換, '量源': 量源, '題': sorted(題), 'argv': argv, '出': str(出), '熱': sorted(熱)}
    cf = 夾 / 'cfg.json'
    cf.write_text(json.dumps(cfg, ensure_ascii=False), encoding='utf-8')
    boot = 夾 / '啟動.py'
    boot.write_text(_追蹤啟動碼(), encoding='utf-8')
    env = dict(os.environ, PYTHONHASHSEED='0', PYTHONIOENCODING='utf-8')
    準備完 = time.perf_counter()
    t0 = time.time()
    try:
        rc, o = Q._安全().跑([sys.executable, '-B', '-X', 'utf8', str(boot), str(cf)], 夾 / '建.log', Q.臂逾時秒, cwd=G, env=env, 排程=False)
    except Q._安全().逾時 as e:
        raise SystemExit(f'建覆蓋逾時：{e}')
    if rc or not (出 / '覆蓋.json').exists():
        raise SystemExit('建覆蓋失敗：\n' + o[-2000:])
    子完 = time.perf_counter()
    d = json.loads((出 / '覆蓋.json').read_text(encoding='utf-8'))
    結果檔 = max(出.glob('result_*.json'), key=lambda q: q.stat().st_mtime)
    r = json.loads(結果檔.read_text(encoding='utf-8'))
    主 = Q._主欄(r['結果'])
    判 = {k: v['判'] for k, v in r['結果'][主]['逐題（不含批次2）'].items() if k in 題}
    d['讀檔'] = [r for r in d.get('讀檔', []) if not r.startswith(('分層/.覆蓋快取', '分層/.快驗快取'))]
    try:
        子分段 = json.loads((出 / '覆蓋計時.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        子分段 = None
    段 = {'換表': 換表完 - 開始, '準備': 準備完 - 換表完, '子程序': 子完 - 準備完, '讀回': time.perf_counter() - 子完}
    return (d, 判, argv, round(time.time() - t0, 1), 子分段, 段)
增量抽檢數 = 40
增量上限比 = 0.5
_動態讀者 = {'英文階梯/概念表_分/*.jsonl': {'概念詞.py': ('_表', '_掃', '_檔們'), '事件框架.py': ('_分檔動詞',)}, '英文階梯/概念表.jsonl': {'概念詞.py': ('_表', '_掃', '_檔們')}}
_資料API = {'概念詞.py', '規則語言.py', '事件框架.py'}

def _動態入口(rel):
    import fnmatch
    out = {}
    for 樣, 讀 in _動態讀者.items():
        if fnmatch.fnmatchcase(rel, 樣) and '/' not in rel[len(樣.rpartition('/')[0]) + 1:]:
            for m, fs in 讀.items():
                out[m] = tuple(dict.fromkeys(out.get(m, ()) + fs))
    return out

def _動態讀者們(c, rel, 源們):
    return set(_動態入口(rel))

def _資料污染(基準, c, 入口, 載入=None):
    種 = {}
    改 = set()
    if 載入 is not None:
        入口 = {m: fs for m, fs in 入口.items() if m in 載入}
        for f in sorted(載入):
            src = _源(c, f) or ''
            if re.search('^\\s*from\\s+(?:' + '|'.join((re.escape(Path(m).stem) for m in _資料API)) + ')\\s+import\\s+\\*', src, re.M):
                return (None, [f'{f} 星號 import 資料 API'])
    for m, fs in 入口.items():
        for f in fs:
            種.setdefault(f, set()).add(m)
            改.add(f'{m}:{f}')
    for _ in range(12):
        改2, 退 = 變動(基準, c, [], 種名=種, 載入=載入)
        if 退:
            return (None, 退)
        改 |= 改2
        新 = False
        for k in 改2:
            rel, _, q = k.partition(':')
            頂 = q.split('.')[0]
            if 載入 is not None and rel not in 載入:
                continue
            if rel in _資料API or rel in 入口:
                if rel not in 種.get(頂, set()):
                    種.setdefault(頂, set()).add(rel)
                    新 = True
                continue
            try:
                fp = _指紋(_源(c, rel), rel != '分層/量_正版卡全部.py')
            except SyntaxError:
                return (None, [f'{rel} 解析失敗'])
            for ts, refs in (fp or {}).get('層', []):
                if 頂 not in refs:
                    continue
                if ts is None:
                    if rel != '分層/量_正版卡全部.py':
                        return (None, [f'{rel} 模組層敘述在載入時用到受資料影響的 {頂}'])
                    continue
                for t in ts:
                    if rel not in 種.get(t, set()):
                        種.setdefault(t, set()).add(rel)
                        新 = True
        if not 新:
            return (改, [])
    return (None, ['資料污染擴散 12 輪未收斂'])

def _資料讀者(c, rel, 源們):
    名 = Path(rel).name
    out = _動態讀者們(c, rel, 源們)
    for f in sorted(源們):
        src = _源(c, f)
        if not src or 名 not in src:
            continue
        try:
            樹 = ast.parse(src)
        except SyntaxError:
            out.add(f)
            continue
        if any((isinstance(n, ast.Constant) and isinstance(n.value, str) and (名 in n.value) for n in ast.walk(樹))):
            out.add(f)
    return out

def _增量題(d, c, 異):
    if set(Q.開發題()) != set(d['判']):
        return (None, '開發題集合變了')
    名 = d['函式']
    改 = set()
    py = [r for r in 異 if r.endswith('.py')]
    源們 = {k.partition(':')[0] for k in 名}
    可 = set(_可達檔())
    外 = [r for r in py if r not in 可 and r not in 源們 and (r not in {'分層/細選.py', '取題.py', '抽題.py', '資訊句/範圍守門.py'})]
    if 外:
        return (None, f'{外[0]} 不在可比的範圍（沒被追蹤到、量檔也不 import）')
    比 = [r for r in py if r in 可 or r in 源們]
    if 比:
        舊可 = list(_可記)
        _可記[:] = [sorted(可 | 源們)]
        try:
            改, 退 = 變動(d['版'], c, 比)
        finally:
            _可記[:] = 舊可
        if 退:
            return (None, '；'.join(退[:2]))
    入口 = {}
    for r in 異:
        if r.endswith('.py'):
            continue
        if _正版資料名(r) or r in d.get('選題資料', {}):
            return (None, f'選題資料 {r} 變了')
        讀者 = _資料讀者(c, r, 源們)
        if not 讀者:
            return (None, f'{r} 找不到讀它的模組')
        改 |= {k for k in 名 if k.partition(':')[0] in 讀者 and (not k.endswith(':<module>'))}
        for m, fs in _動態入口(r).items():
            入口[m] = tuple(dict.fromkeys(入口.get(m, ()) + fs))
    if 入口:
        舊可 = list(_可記)
        _可記[:] = [sorted(可 | 源們)]
        try:
            改2, 退 = _資料污染(d['版'], c, 入口, 載入=源們)
        finally:
            _可記[:] = 舊可
        if 退:
            return (None, '資料讀者：' + '；'.join(退[:2]))
        改 |= {k for k in 改2 if not k.endswith(':<module>')}
    ids = {i for i, k in enumerate(名) if k in 改 or any((k.startswith(x + '.<locals>.') for x in 改))}
    if ids & set(d['題'].get('*', ())):
        return (None, '改到的函式在題外（載入時）也被執行')
    return ({q for q, v in d['題'].items() if q != '*' and ids & set(v)}, None)

def 盲檔題(改, 舊c):
    d = 找快取(舊c)
    if d is None:
        return (set(), '沒有覆蓋索引')
    可 = set(_可達檔())
    名 = d['函式']
    盲 = sorted({r for r in 改 if r.endswith('.py') and r not in 可} & {k.partition(':')[0] for k in 名})
    if not 盲:
        return (set(), '')
    ids = {i for i, k in enumerate(名) if k.partition(':')[0] in 盲}
    題 = {q for q, v in d['題'].items() if q != '*' and ids & set(v)}
    return (題, f"import 圖看不到但索引追蹤到的檔 {'、'.join(盲[:3])} → 執行到它的 {len(題)} 題")

def 增量建(d, c, 異):
    開始 = time.perf_counter()
    受, 因 = _增量題(d, c, 異)
    if 受 is None:
        print(f'覆蓋索引 {c} 不能增量：{因}', flush=True)
        return None
    全 = sorted(d['判'])
    if len(受) > 增量上限比 * len(全):
        print(f'覆蓋索引 {c} 不能增量：受影響 {len(受)}／{len(全)} 題太多', flush=True)
        return None
    選題資料 = _選題資料()
    餘 = [q for q in 全 if q not in 受]
    抽 = set(random.Random(c).sample(餘, min(增量抽檢數, len(餘))))
    部, 判, argv, 秒, _子, _段 = _追跑(c, 受 | 抽, set(d['熱']))
    if _選題資料() != 選題資料:
        print(f'覆蓋索引 {c} 不能增量：量測期間選題資料有變', flush=True)
        return None
    名 = list(d['函式'])
    位 = {k: i for i, k in enumerate(名)}
    映 = []
    for k in 部['函式']:
        if k not in 位:
            位[k] = len(名)
            名.append(k)
        映.append(位[k])

    def 線(v):
        return sorted((映[x // 100000] * 100000 + x % 100000 for x in v))
    缺 = [q for q in 受 | 抽 if q not in 部['題'] or q not in 判]
    if 缺:
        print(f'覆蓋索引 {c} 不能增量：重追沒跑到 {len(缺)} 題（{sorted(缺)[:3]}）', flush=True)
        return None
    不同 = []
    for q in sorted(抽):
        舊函 = {d['函式'][i] for i in d['題'][q]}
        新函 = {部['函式'][i] for i in 部['題'][q]}
        舊行 = {(d['函式'][x // 100000], x % 100000) for x in d['行'].get(q, ())}
        新行 = {(部['函式'][x // 100000], x % 100000) for x in 部['行'].get(q, ())}
        if 舊函 - 新函 or 舊行 - 新行 or d['判'][q] != 判[q]:
            不同.append(f"{q}（函式 −{len(舊函 - 新函)}＋{len(新函 - 舊函)}、行 −{len(舊行 - 新行)}＋{len(新行 - 舊行)}、判 {d['判'][q]}→{判[q]}）")
    if 不同:
        print(f"覆蓋索引 {c} 不能增量：抽檢 {len(抽)} 題有 {len(不同)} 題和舊索引不同：{'；'.join(不同[:3])}", flush=True)
        return None
    題, 行, 新判 = (dict(d['題']), dict(d['行']), dict(d['判']))
    for q in 受:
        題[q] = sorted((映[i] for i in 部['題'][q]))
        if q in 部['行']:
            行[q] = 線(部['行'][q])
        else:
            行.pop(q, None)
        新判[q] = 判[q]
    題['*'] = sorted(set(d['題'].get('*', ())) | {映[i] for i in 部['題'].get('*', ())})
    if '*' in 部['行'] or '*' in d['行']:
        行['*'] = sorted(set(d['行'].get('*', ())) | set(線(部['行'].get('*', ()))))
    讀檔 = sorted(set(d['讀檔']) | set(部.get('讀檔', ())))
    新 = dict(d)
    新.update({'函式': 名, '題': 題, '行': 行, '讀檔': 讀檔, '版': c, 'argv': argv, '資料': _讀檔指紋(讀檔), '秒': 秒, '時間': time.strftime('%Y-%m-%d %H:%M'), '判': 新判, '環境': _覆蓋環境(), '選題資料': 選題資料, '增量': {'自': d['版'], '重追': len(受), '抽檢': len(抽), '改動': list(異)[:20]}})
    _覆蓋依賴(新)
    快取夾.mkdir(exist_ok=True)
    _寫收據(快取檔(c), 新)
    變 = sum((1 for q in 受 if {名[i] for i in 題[q]} != {d['函式'][i] for i in d['題'][q]}))
    print(f"覆蓋索引 {c} 增量建（自 {d['版']}）：重追 受影響 {len(受)}＋抽檢 {len(抽)}／{len(全)} 題，受影響題函式集合有變 {變} 題；{time.perf_counter() - 開始:.0f} 秒", flush=True)
    return 新

def _指紋(src, 跳主=True):
    if src is None:
        return None
    k = (hashlib.sha256(src.encode('utf-8')).hexdigest(), 跳主)
    if k not in _指記:
        _指記[k] = _指紋0(src, 跳主)
    return _指記[k]

def _指紋0(src, 跳主=True):
    if src is None:
        return None
    t = ast.parse(src)
    fs, 引, 變, 殘, 類, 層, 源, 塊綁 = ({}, {}, {}, [], {}, [], {}, set())
    函源 = {}
    D = lambda n: ast.dump(n, include_attributes=False)

    def 名們(node):
        out = set()
        for x in ast.walk(node):
            if isinstance(x, ast.Name):
                out.add(x.id)
            elif isinstance(x, ast.Attribute):
                out.add(f'{x.value.id}.{x.attr}' if isinstance(x.value, ast.Name) else '.' + x.attr)
        return out

    def 走(body, pre, in_func, loc):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = pre + ('<locals>.' if loc else '') + n.name
                fs[q] = hashlib.sha256(D(n).encode('utf-8')).hexdigest()[:16]
                引[q] = 名們(n)
                if not in_func:
                    for x in ast.walk(n):
                        if isinstance(x, (ast.Import, ast.ImportFrom)):
                            for a in x.names:
                                v = (a.asname or a.name).split('.')[0]
                                函源.setdefault(v, set()).update({x.module or '', f'{x.module}.{a.name}' if x.module else a.name} if isinstance(x, ast.ImportFrom) else {a.name if a.asname else v})
                走(n.body, q + '.', True, True)
            elif isinstance(n, ast.ClassDef):
                q = pre + ('<locals>.' if loc else '') + n.name
                類[q] = bool(n.bases or n.keywords)
                if not in_func:
                    殘.append(('類頭', q, [D(b) for b in n.bases], [D(d) for d in n.decorator_list]))
                走(n.body, q + '.', in_func, False)
            elif in_func:
                continue
            elif 跳主 and (not pre) and isinstance(n, ast.If) and (D(n.test) == D(ast.parse('__name__ == "__main__"', mode='eval').body)):
                continue
            elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                continue
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and (not pre):
                ts = n.targets if isinstance(n, ast.Assign) else [n.target]
                ns = set()
                for tt in ts:
                    for x in ast.walk(tt):
                        if isinstance(x, ast.Name):
                            ns.add(x.id)
                if not ns or any((not isinstance(x, (ast.Name, ast.Tuple, ast.List, ast.Starred, ast.Load, ast.Store)) for tt in ts for x in ast.walk(tt))):
                    殘.append(D(n))
                else:
                    for v in ns:
                        變[v] = 變.get(v, '') + D(n)
                    層.append((ns, 名們(n.value) if n.value is not None else set()))
            elif isinstance(n, (ast.Import, ast.ImportFrom)) and (not pre):
                for a in n.names:
                    v = (a.asname or a.name).split('.')[0]
                    變[v] = 變.get(v, '') + D(n)
                    if isinstance(n, ast.ImportFrom):
                        源.setdefault(v, set()).update({n.module or '', f'{n.module}.{a.name}' if n.module else a.name})
                    else:
                        源.setdefault(v, set()).add(a.name if a.asname else v)
            else:
                if not pre:
                    堆 = [n]
                    while 堆:
                        x = 堆.pop()
                        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)) and x is not n:
                            if not isinstance(x, ast.Lambda):
                                塊綁.add(x.name)
                            continue
                        if isinstance(x, (ast.Import, ast.ImportFrom)):
                            for a in x.names:
                                v = (a.asname or a.name).split('.')[0]
                                塊綁.add(v)
                                if isinstance(x, ast.ImportFrom):
                                    源.setdefault(v, set()).update({x.module or '', f'{x.module}.{a.name}' if x.module else a.name})
                                else:
                                    源.setdefault(v, set()).add(a.name if a.asname else v)
                        elif isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store):
                            塊綁.add(x.id)
                        堆.extend(ast.iter_child_nodes(x))
                殘.append(('類身', pre, D(n)) if pre else D(n))
                層.append((None, 名們(n)))
            if isinstance(n, ast.ClassDef) and (not in_func):
                層.append((None, set().union(*[名們(b) for b in n.bases + n.decorator_list]) if n.bases or n.decorator_list else set()))
    走(t.body, '', False, False)
    素類 = {x[1] for x in 殘 if isinstance(x, tuple) and x[0] == '類頭' and (not x[3])}
    殘新 = [x for x in 殘 if not (isinstance(x, tuple) and (x[0] == '類頭' and (not x[3]) or (x[0] == '類身' and x[1].rstrip('.') in 素類)))]
    return {'函式': fs, '引用': 引, '變數': 變, '殘': hashlib.sha256(repr(殘).encode('utf-8')).hexdigest()[:16], '類': 類, '層': 層, '殘新': hashlib.sha256(repr(殘新).encode('utf-8')).hexdigest()[:16], '源': 源, '塊綁': 塊綁, '函源': 函源}
_源記, _指記, _可記 = ({}, {}, [])

def _源(版, rel):
    if 版 is not None and (版, rel) in _源記:
        return _源記[版, rel]
    if 版 is None:
        p = G / rel
        return p.read_text(encoding='utf-8') if p.exists() else None
    b = Q.讀器().讀(f'{版}:{Q.相G}/{rel}')
    _源記[版, rel] = b.decode('utf-8') if b is not None else None
    return _源記[版, rel]

def _量可達():
    圖 = Q.import圖()
    看, 堆 = (set(), ['分層.量_正版卡全部'])
    while 堆:
        x = 堆.pop()
        for y in 圖.get(x, ()):
            if y not in 看:
                看.add(y)
                堆.append(y)
    return 看 | {'分層.量_正版卡全部'}

def _可達檔():
    if _可記:
        return _可記[0]
    可達 = _量可達()
    out = []
    for f in list(HERE.glob('*.py')) + list(G.glob('*.py')) + list((G / '資訊句').glob('*.py')) + list((G / '正版卡').glob('*.py')):
        rel = f.relative_to(G).as_posix()
        if rel == '分層/量_正版卡全部.py' or set(Q.模組名(rel)) & 可達:
            out.append(rel)
    _可記.append(out)
    return out

def 變動(基準, 版, 檔們, 版源=None, 種名=None, 載入=None):
    可達檔 = set(_可達檔())
    改, 退, 變名 = (set(), [], {})
    for v, rs in (種名 or {}).items():
        變名.setdefault(v, set()).update(rs)
    檔們 = list(檔們) + sorted({r for rs in (種名 or {}).values() for r in rs} - set(檔們))
    for rel in 檔們:
        if not rel.endswith('.py') or rel not in 可達檔:
            continue
        a = _源(基準, rel)
        b = 版源[rel] if 版源 and rel in 版源 else _源(版, rel)
        if a == b:
            continue
        主 = rel != '分層/量_正版卡全部.py'
        try:
            fa, fb = (_指紋(a, 主), _指紋(b, 主))
        except SyntaxError as e:
            退.append(f'{rel} 解析失敗（{e}）')
            continue
        if fa is None or fb is None:
            if fa is None and fb is None:
                continue
            空 = _指紋('', 主)
            fa, fb = (fa or 空, fb or 空)
            if fa['殘新'] != fb['殘新']:
                退.append(f'{rel} 只在一邊（相對覆蓋快取基準 {基準}）且模組層有 import 時就執行的敘述')
                continue
        elif fa['殘'] != fb['殘']:
            退.append(f'{rel} 模組層有非賦值的敘述改了（if／for／呼叫／改別人的物件／類別頭）')
        for q in set(fb['函式']) - set(fa['函式']):
            cls = q.rpartition('.')[0]
            if q.rpartition('.')[2].startswith('__') or fb['類'].get(cls):
                退.append(f'{rel} 新增方法 {q}（可能覆寫父類或特殊方法）')
        for q in set(fa['函式']) | set(fb['函式']):
            if fa['函式'].get(q) != fb['函式'].get(q):
                改.add(f'{rel}:{q}')
        for v in set(fa['變數']) | set(fb['變數']):
            if fa['變數'].get(v) != fb['變數'].get(v):
                變名.setdefault(v, set()).add(rel)

    def 中名(rel, f, refs):
        綁, 源 = (set((f or {}).get('變數', {})) | (f or {}).get('塊綁', set()), (f or {}).get('源', {}))
        if 種名:
            源 = {k: set(源.get(k, set())) | set((f or {}).get('函源', {}).get(k, set())) for k in set(源) | set((f or {}).get('函源', {}))}
        out = set()
        基們 = collections.defaultdict(set)
        for r in refs:
            if '.' in r[1:]:
                b, _, a = r.partition('.')
                基們[a].add(b)
        for n, rs in 變名.items():
            模 = {m for r in rs for m in Q.模組名(r)}
            if '.' + n in refs and (not 種名):
                out.add(n)
            elif n in refs and (rel in rs or (n not in 綁 and (not 種名)) or 源.get(n, set()) & 模):
                out.add(n)
            elif any((b not in 源 and (not 種名) or (b in 源 and 源[b] & 模) or (b in 源 and {s.rpartition('.')[2] for s in 源[b]} & {m.rpartition('.')[2] for m in 模}) for b in 基們.get(n, ()))):
                out.add(n)
        return out
    if 變名:
        波 = Q.波及({n for r in 檔們 for n in Q.模組名(r)})
        掃 = sorted((r for r in 可達檔 if r in 檔們 or set(Q.模組名(r)) & 波))
    if 變名:
        指 = {}
        for rel in 掃:
            try:
                指[rel] = _指紋(版源[rel] if 版源 and rel in 版源 else _源(版, rel), rel != '分層/量_正版卡全部.py')
            except SyntaxError:
                指[rel] = None
        while True:
            加 = set()
            for rel, f in 指.items():
                if 載入 is not None and rel not in 載入:
                    continue
                for ts, refs in (f or {}).get('層', []):
                    中 = 中名(rel, f, refs)
                    if 中:
                        if ts is None:
                            退.append(f"{rel} 模組層敘述用到改過的名字（{'、'.join(sorted(中)[:3])}）")
                        else:
                            加 |= {(rel, t) for t in ts if rel not in 變名.get(t, ())}
            if not 加:
                break
            for rel, t in 加:
                變名.setdefault(t, set()).add(rel)
    if 變名:
        for rel in 掃:
            for src in {_源(基準, rel), 版源[rel] if 版源 and rel in 版源 else _源(版, rel)}:
                try:
                    f = _指紋(src, rel != '分層/量_正版卡全部.py')
                except SyntaxError:
                    continue
                if not f:
                    continue
                for q, ns in f['引用'].items():
                    if 中名(rel, f, ns):
                        改.add(f'{rel}:{q}')
    return (改, 退)

def _覆蓋環境():
    return hashlib.sha256(json.dumps(['覆蓋-20261204', Q.環境指紋(), Q.路們['方言'], 熱門檻, _追蹤啟動碼()], ensure_ascii=False).encode('utf-8')).hexdigest()

def _相對路徑(r):
    return isinstance(r, str) and '\\' not in r and (':' not in r) and (not any((p in ('', '.', '..') for p in r.split('/'))))

def _正版資料名(r):
    return bool(re.fullmatch('正版卡/批次[^/]*_(?:寫手A|題目)\\.jsonl', r))

def _選題資料():
    卡夾 = G / '正版卡'
    路徑 = {'正版卡/正版卡_共用.jsonl', '正版卡/題塊帳本.json', '英文階梯/切半.json', '資訊句/自動放積木/資料/gsm8k_train_官方.jsonl'}
    for 模式 in ('批次*_寫手A.jsonl', '批次*_題目.jsonl'):
        路徑.update((p.relative_to(G).as_posix() for p in 卡夾.glob(模式)))
    return _讀檔指紋(sorted(路徑))

def _覆蓋依賴(d):
    讀檔, 指紋, 函式 = (d['讀檔'], d['資料'], d['函式'])
    if not isinstance(讀檔, list) or not 讀檔 or (not all(map(_相對路徑, 讀檔))) or (not isinstance(指紋, dict)) or (set(讀檔) != set(指紋)) or (len(讀檔) != len(指紋)) or any((not isinstance(v, str) or not re.fullmatch('[0-9a-f]{16}', v) for v in 指紋.values())) or (not isinstance(函式, list)) or (not 函式) or any((not isinstance(x, str) or ':' not in x for x in 函式)) or (not isinstance(d['題'], dict)) or (not isinstance(d['判'], dict)) or (not d['判']) or (d['題數'] != len(d['判'])):
        raise ValueError('覆蓋的讀檔指紋或函式清單不完整')
    選題 = d.get('選題資料', {})
    if d.get('環境') and (not isinstance(選題, dict) or not 選題 or any((not _相對路徑(r) or not isinstance(v, str) or (not re.fullmatch('[0-9a-f]{16}', v)) for r, v in 選題.items()))):
        raise ValueError('覆蓋缺父程序選題資料指紋')
    源 = {x.partition(':')[0] for x in 函式}
    if not all((_相對路徑(r) and r.endswith('.py') for r in 源)):
        raise ValueError('覆蓋函式來源不合法')
    源.update({'分層/細選.py', '取題.py', '抽題.py', '資訊句/範圍守門.py'})
    for r in tuple(源):
        源.update((p.as_posix() + '/__init__.py' for p in Path(r).parents if p != Path('.')))
    return 源 | set(讀檔) | set(選題)

def _覆蓋改動(d, 版):
    依賴 = _覆蓋依賴(d)
    Q.git('merge-base', '--is-ancestor', d['版'], 版)
    路徑 = Q.git('diff', '--name-only', '--no-renames', '-z', d['版'], 版, '--', Q.相G).split('\x00')
    相對 = {r[len(Q.相G) + 1:] for r in 路徑 if r.startswith(Q.相G + '/')}
    return sorted(相對 & 依賴 | {r for r in 相對 if _正版資料名(r)})

def _覆蓋資料變動(d):
    現 = _讀檔指紋(d['讀檔'])
    異 = {r for r, h in 現.items() if h is None or h != d['資料'][r]}
    選題舊 = d.get('選題資料')
    if 選題舊 is None:
        新卡 = {p.relative_to(G).as_posix() for p in (G / '正版卡').glob('批次*_寫手A.jsonl')}
        return sorted(異 | 新卡 - set(現))
    選題現 = _選題資料()
    return sorted(異 | {r for r in 選題舊.keys() | 選題現.keys() if 選題現.get(r) is None or 選題現[r] != 選題舊.get(r)})

def _寫收據(p, d):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=p.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        with tmp.open('w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False)
        os.replace(tmp, p)
    finally:
        tmp.unlink(missing_ok=True)

def 確保覆蓋(版):
    c = Q.短(版)
    原因 = '沒有祖先索引'
    try:
        d = 找快取(c)
        if d is not None:
            if d.get('路') != '方言' or d.get('環境') != _覆蓋環境():
                原因 = '索引缺環境指紋或追蹤設定已變'
            else:
                異 = _覆蓋改動(d, c) + _覆蓋資料變動(d)
                if not 異:
                    if d['版'] != c:
                        _寫收據(快取夾 / f'{c}_方言.沿用.json', {'版': c, '追蹤原版': d['版'], '時間': time.strftime('%Y-%m-%d %H:%M')})
                    print(f"覆蓋索引 {c} 沿用 {d['版']}（依賴未變）", flush=True)
                    return '沿用'
                原因 = '依賴改變：' + '、'.join(dict.fromkeys(異[:5]))
                if os.environ.get('覆蓋不增量') != '1' and '--不增量' not in sys.argv:
                    print(f'覆蓋索引 {c} {原因} → 試增量建', flush=True)
                    if 增量建(d, c, 異) is not None:
                        return '增量'
    except (OSError, ValueError, TypeError, KeyError, AttributeError, SystemExit) as e:
        原因 = f'索引查核失敗：{str(e)[:120]}'
    print(f'覆蓋索引 {c} 重建：{原因}', flush=True)
    建(c)
    return '重建'

def 大檢覆蓋(版):
    今日 = time.strftime('%Y-%m-%d')
    p = 快取夾 / '大檢.json'
    try:
        if json.loads(p.read_text(encoding='utf-8')).get('日期') == 今日:
            return '今日已重建'
    except (FileNotFoundError, ValueError, AttributeError):
        pass
    print(f'覆蓋索引 {版} 大檢重建', flush=True)
    d = 建(版)
    _寫收據(p, {'日期': 今日, '追蹤原版': d['版']})
    return '重建'

def _載(c):
    f = 快取檔(c)
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None

def 找快取(舊c=None):
    fs = list(快取夾.glob('*_方言.json')) if 快取夾.exists() else []
    if not fs:
        return None
    if 舊c:
        best = None
        for f in fs:
            c = f.name.split('_')[0]
            if c == 舊c:
                return json.loads(f.read_text(encoding='utf-8'))
            if subprocess.run(['git', 'merge-base', '--is-ancestor', c, 舊c], cwd=G, capture_output=True).returncode == 0:
                n = int(Q.git('rev-list', '--count', f'{c}..{舊c}').strip() or 0)
                if best is None or n < best[0]:
                    best = (n, f)
        if best:
            return json.loads(best[1].read_text(encoding='utf-8'))
        return None
    fs.sort(key=lambda p: p.stat().st_mtime)
    return json.loads(fs[-1].read_text(encoding='utf-8'))

def _找函式(src, qual):
    out = {}

    def 走(body, pre, loc):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = pre + ('<locals>.' if loc else '') + n.name
                out[q] = n
                走(n.body, q + '.', True)
            elif isinstance(n, ast.ClassDef):
                走(n.body, pre + ('<locals>.' if loc else '') + n.name + '.', False)
    走(ast.parse(src).body, '', False)
    return out.get(qual)

def _敏感行(a, b, qual):
    import difflib
    if a is None or b is None:
        return None
    try:
        fa, fb = (_找函式(a, qual), _找函式(b, qual))
    except SyntaxError:
        return None
    if fa is None or fb is None:
        return None

    def 段(src, f):
        s = min([f.lineno] + [x.lineno for x in f.decorator_list])
        return (s, [l.rstrip() for l in src.splitlines()[s - 1:f.end_lineno]])
    sa, la = 段(a, fa)
    _, lb = 段(b, fb)
    if la == lb:
        return set()
    頭 = []

    def 收(body):
        for n in body:
            子 = [x for x in ('body', 'orelse', 'finalbody', 'handlers') for x in [getattr(n, x, None)] if isinstance(x, list) and x and isinstance(x[0], ast.AST)]
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                e = n.body[0].lineno - 1
                頭.append((n.lineno - sa, max(n.lineno, e) - sa))
                continue
            if 子:
                首 = min((x[0].lineno for x in 子))
                頭.append((n.lineno - sa, max(n.lineno, 首 - 1) - sa))
                for x in 子:
                    if isinstance(x[0], ast.ExceptHandler):
                        for h in x:
                            頭.append((h.lineno - sa, max(h.lineno, h.body[0].lineno - 1) - sa))
                            收(h.body)
                    else:
                        收(x)
            else:
                頭.append((n.lineno - sa, n.end_lineno - sa))
    收(fa.body)
    本體首 = fa.body[0].lineno - sa
    敏 = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        if i1 < 本體首:
            return None
        for L in range(i1, i2):
            for s, e in 頭:
                if s <= L <= e:
                    敏 |= set(range(s, e + 1))
        前 = [(s, e) for s, e in 頭 if e < i1]
        後 = [(s, e) for s, e in 頭 if s >= i2]
        if not 後:
            return None
        for s, e in ([max(前, key=lambda t: t[1])] if 前 else []) + [min(後, key=lambda t: t[0])]:
            敏 |= set(range(s, e + 1))
    return 敏

def 影響集(舊c, 新c, 改, 題, 旗=(), 路名=('方言',), 新源=None, 基準=None):
    if 旗 or tuple(路名) != ('方言',):
        return (None, '細選只有方言、不帶旗的覆蓋快取 → 退回檔案層級')
    d = _載(基準) if 基準 else 找快取(舊c)
    if d is None:
        return (None, '沒有覆蓋快取（先跑 細選.py 建）→ 退回檔案層級')
    try:
        if d.get('環境') != _覆蓋環境():
            return (None, '覆蓋快取環境未確認或已變 → 退回檔案層級')
        _覆蓋依賴(d)
        if set(題) - d['判'].keys():
            return (None, '現行題單包含未追蹤的開發題 → 退回檔案層級')
        異 = _覆蓋資料變動(d)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, SystemExit) as e:
        return (None, f'覆蓋查核失敗（{str(e)[:80]}）→ 退回檔案層級')
    if 異:
        return (None, f"建快取（{d['版']}）後這些讀到的資料檔變了：{'、'.join(異[:3])}{('…' if len(異) > 3 else '')} → 退回檔案層級（要重建：細選.py 建）")
    B = d['版']
    檔舊 = Q.差異檔(B, 舊c)
    檔新 = Q.差異檔(B, 新c) if 新c else sorted(set(Q.差異檔(B, 舊c)) | set(改))
    if 新c is None:
        版源 = {rel: _源(None, rel) for rel in 改}
        改1, 退1 = 變動(B, 舊c, 檔舊)
        改2, 退2 = 變動(B, 舊c, 檔新, 版源=版源)
    else:
        改1, 退1 = 變動(B, 舊c, 檔舊)
        改2, 退2 = 變動(B, 新c, 檔新)
    退 = 退1 + 退2
    if 退:
        return (None, '退回檔案層級：' + '；'.join(sorted(set(退))[:4]))
    改全 = 改1 | 改2
    if not 改全:
        return (set(), f'函式層級：沒有變動函式（基準 {B}）')
    名 = d['函式']
    中 = {i for i, k in enumerate(名) if any((k == c or k.startswith(c + '.<locals>.') for c in 改全))}
    if 中 & set(d['題'].get('*', [])):
        hit = sorted((名[i] for i in 中 & set(d['題']['*'])))[:3]
        return (None, '變動函式在題外也被呼叫（' + '、'.join(hit) + '）→ 退回檔案層級')
    熱 = set(d.get('熱', []))
    行 = {q: set(v) for q, v in d.get('行', {}).items()}
    版們 = [(舊c, None), (新c, None) if 新c else (舊c, 版源)]
    行選, 行說 = ({}, [])
    for i in sorted(中):
        k = 名[i]
        if k not in 熱 or not 行:
            continue
        rel, _, qual = k.partition(':')
        敏 = set()
        for v, vs in 版們:
            a = _源(B, rel)
            b = vs[rel] if vs and rel in vs else _源(v, rel)
            s = _敏感行(a, b, qual)
            if s is None:
                敏 = None
                break
            敏 |= s
        if 敏 is None:
            continue
        行選[i] = {i * 100000 + r for r in 敏}
        行說.append(f'{qual} {len(敏)} 行')

    def 選中(q, v):
        for i in 中 & v:
            if i not in 行選 or 行選[i] & 行.get(q, set()):
                return True
        return False
    影 = {q for q, v in d['題'].items() if q != '*' and q in 題 and 選中(q, set(v))}
    沒覆 = sorted((c for c in 改全 if not any((名[i] == c or 名[i].startswith(c + '.<locals>.') for i in 中))))
    說 = f'函式層級（基準 {B}）：變動函式 {len(改全)} 個（' + '、'.join(sorted(改全)[:4]) + ('…' if len(改全) > 4 else '') + '）'
    if 行說:
        說 += '；行層級：' + '、'.join(行說[:4])
    if 沒覆:
        說 += f'；其中 {len(沒覆)} 個開發題都沒執行到'
    return (影, 說)

def 抽檢(全, 題, 種):
    剩 = sorted(set(題) - set(全))
    return set(random.Random(str(種)).sample(剩, min(抽檢數, len(剩))))

def 簽章(x):
    from 分層 import 積木選取 as 選
    f = 選.特徵(x['卡'])
    s, _ = 選.選(x['卡'])
    return (tuple(sorted(f['形狀'])), tuple(sorted((k for k, v in f['條件'].items() if v))), tuple(sorted((n for n, _r in s))))
_群記 = {}

def 分群(題=None):
    題 = 題 or Q.開發題()
    鍵 = tuple(sorted(題))
    if 鍵 in _群記:
        return _群記[鍵]
    群 = _群記[鍵] = collections.defaultdict(list)
    for k, x in 題.items():
        try:
            群[簽章(x)].append(k)
        except Exception as e:
            群['例外', type(e).__name__].append(k)
    return 群
_數 = re.compile('(?<![\\w.])-?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w])')

def 邊界(x):
    值, 單位, 問單位, 參 = ([], set(), None, '')
    for l in x['卡']:
        頭 = str(l).split('"', 1)[0].strip()
        if 頭.startswith('參考算法'):
            參 = 頭
            continue
        m = re.match('(\\w+)\\((.*)\\)\\s*\\.?\\s*$', 頭)
        if not m:
            continue
        args = [a.strip() for a in re.split(',(?![^()]*\\))', m.group(2))]
        if m.group(1) == 'ask':
            u = re.findall(',\\s*([^,()?]+)\\)\\)?\\s*$', m.group(2))
            問單位 = u[-1].strip() if u else None
            continue
        for a in args:
            if _數.fullmatch(a):
                值.append(a)
        if args and (not _數.fullmatch(args[-1])):
            單位.add(args[-1])
    標 = set()
    if any(('.' in v or '/' in v for v in 值)):
        標.add('分數小數')
    if len(值) != len(set(值)):
        標.add('重複值')
    if any((v.startswith('-') for v in 值)):
        標.add('負數')
    if any((re.fullmatch('-?0+(\\.0+)?', v) for v in 值)):
        標.add('零')
    整 = [int(v) for v in 值 if re.fullmatch('\\d+', v) and int(v) > 0]
    if 'div(' in 參 and any((a % b and b % a for a in 整 for b in 整 if a != b)):
        標.add('可能除不盡')
    if 問單位 and 問單位 not in ('-', '') and 單位 and (問單位 not in 單位):
        標.add('單位不符')
    return 標

def 代表(群, 題=None):
    題 = 題 or Q.開發題()
    out = set()
    for g, ks in 群.items():
        ks = sorted(ks)
        out.add(ks[0])
        見 = set()
        for k in ks:
            新 = 邊界(題[k]) - 見
            if 新:
                out.add(k)
                見 |= 新
    return out
改寫表 = {'所求覆寫': {'ask'}, '問句改所求': {'ask'}, '中間量展開': {'值'}, '方程反推': {'值'}}
虛積木 = {'所求覆寫': {'名': '所求覆寫', '觸發': {}, '欄': None, '開關': '--不要所求覆寫；預設開'}}

def _積木表():
    表 = json.loads((HERE / '積木登記表.json').read_text(encoding='utf-8'))
    d = {b['名']: b for b in 表['主鏈積木']}
    d.update(虛積木)
    return d

def 吃(b):
    t = b.get('觸發') or {}
    out = set()
    if t.get('形狀'):
        out.add('ask')
    for p in t.get('卡行', []):
        out.add('謂:' + p)
    for c in t.get('條件', []):
        out |= {'所求無主人': {'ask'}, '所求主人是名單': {'ask'}, '有中間量': {'值'}, '有事件': {'事件'}, '沒有事件': {'事件'}, '有equation': {'謂:equation'}, '所求物不在事實': {'ask', '值'}}.get(c, {'?' + c})
    return out or {'*'}

def 寫(b):
    out = set(改寫表.get(b['名'], set()))
    if b.get('欄'):
        out.add('欄:' + b['欄'])
    return out

def 邊(A, B):
    why = []
    for x, y in ((A, B), (B, A)):
        改 = 寫(x) - {w for w in 寫(x) if w.startswith('欄:')}
        if 改 and (改 & 吃(y) or '*' in 吃(y)):
            why.append(f"{x['名']} 改寫 {'/'.join(sorted(改))} → {y['名']} 吃 {'/'.join(sorted(吃(y)))}")
    同 = {w for w in 寫(A) & 寫(B) if w.startswith('欄:')}
    if 同:
        why.append(f"兩塊寫同一帳格 {'/'.join(sorted(同))}")
    if 改寫表.get(A['名'], set()) & 改寫表.get(B['名'], set()):
        why.append('兩塊改同一個對象 ' + '/'.join(sorted(改寫表[A['名']] & 改寫表[B['名']])))
    return why

def 衝突(甲, 乙, 題=None):
    群 = 分群(題)
    表 = _積木表()
    A, B = (表[甲], 表[乙])
    why = 邊(A, B)

    def 中(n, g):
        return n in g[-1] or n in 虛積木
    交 = {g: v for g, v in 群.items() if 中(甲, g) and 中(乙, g)}
    return (交, 群, why)

def _旗(b, 開):
    m = re.match('(--\\S+)', b.get('開關') or '')
    if not m:
        return None
    f = m.group(1)
    預設開 = '預設開' in (b.get('開關') or '')
    if f.startswith('--不要'):
        return [] if 開 else [f]
    return [f] if 開 else []

def 對打(甲, 乙, 跑=False, 上限=16):
    題 = Q.開發題()
    交, 群, why = 衝突(甲, 乙, 題)
    表 = _積木表()
    A, B = (表[甲], 表[乙])
    報 = {'對': [甲, 乙], '相依邊': why, '交集類': len(交), '交集題': sum((len(v) for v in 交.values()))}
    if not 交 and (not why):
        報['判斷'] = '無相依，可跳過'
        return 報
    例 = sorted(代表(交, 題))
    random.Random(f'{甲}×{乙}').shuffle(例)
    例 = sorted(例[:上限])
    報['反例題'] = 例
    if _旗(A, False) is None or _旗(B, False) is None:
        沒 = [n for n, b in ((甲, A), (乙, B)) if _旗(b, False) is None]
        報['判斷'] = f"條件不明，留待補驗（{'、'.join(沒)} 沒有單獨開關，關不掉，四組合跑不了；交集 {報['交集題']} 題留給批次全卡）"
        return 報
    if not 跑:
        報['判斷'] = f'有交集，待跑四組合 {len(例)} 題（加 --跑）'
        return 報
    夾 = Path(tempfile.mkdtemp(prefix='細選對打_'))
    組 = {'都關': (False, False), '只開甲': (True, False), '只開乙': (False, True), '一起開': (True, True)}
    po = {}
    for n, (a, b) in 組.items():
        argv = Q.路們['方言'] + _旗(A, a) + _旗(B, b) + [f'--標籤=對打{n}']
        po[n] = Q.開臂(n, Q.短('HEAD'), None, 例, argv, 夾)
    得 = {n: Q.讀臂(*p)[0] for n, p in po.items()}
    鍵 = lambda v: (v.get('判'), v.get('值'), v.get('拒因')) if v else None
    打, 細 = ([], {})
    for k in 例:
        r = {n: 鍵(得[n].get(k)) for n in 組}
        細[k] = r
        a, b, ab, o = (r['只開甲'], r['只開乙'], r['一起開'], r['都關'])
        if a != o and b != o and (a != b) or ab not in (a, b, o):
            打.append(k)
    報['四組合'] = 細
    報['打架題'] = 打
    報['判斷'] = f"有交集，跑了反例 {len(例)} 題（{'、'.join(例[:6])}{('…' if len(例) > 6 else '')}）：" + ('沒有打架' if not 打 else f"⚠ 打架 {len(打)} 題：{'、'.join(打)}")
    return 報

def _main(a):
    if a and a[0] == '分群':
        群 = 分群()
        n = sum((len(v) for v in 群.values()))
        大 = sorted(群.items(), key=lambda kv: -len(kv[1]))
        print(f'開發 {n} 題 → {len(群)} 個簽章類；單題類 {sum((1 for v in 群.values() if len(v) == 1))} 個；前 5 大類：')
        for g, v in 大[:5]:
            print(f"  {len(v):4} 題｜形狀 {'/'.join(g[0])}｜積木 {'、'.join(g[-1])[:80]}")
        題 = Q.開發題()
        邊 = collections.Counter((t for k in 題 for t in 邊界(題[k])))
        print(f'邊界標記（題數）：{dict(邊)}')
        print(f'每類 1 正常代表＋每種邊界各 1 題＝{len(代表(群, 題))} 題（全部 {n}）')
        return 0
    if a and a[0] in ('衝突', '對打'):
        報 = 對打(a[1], a[2], 跑='--跑' in a)
        print(f"{a[1]} × {a[2]}：交集 {報['交集類']} 類、{報['交集題']} 題；相依邊：{'；'.join(報['相依邊']) or '無'}")
        print(f"  判斷：{報['判斷']}")
        return 0
    if a and a[0] == '全對':
        表 = _積木表()
        名 = sorted(表)
        c = collections.Counter()
        for i, x in enumerate(名):
            for y in 名[i + 1:]:
                r = 對打(x, y)
                c[r['判斷'].split('，')[0]] += 1
                if not r['判斷'].startswith('條件不明'):
                    print(f"  {x} × {y}：{r['判斷']}｜{'；'.join(r['相依邊'])[:120]}")
        print(f'{len(名)} 塊、{sum(c.values())} 對：{dict(c)}')
        return 0
    if not a or a[0] not in ('建', '看'):
        print(__doc__)
        return 0
    kv = dict((x[2:].split('=', 1) for x in a[1:] if x.startswith('--') and '=' in x))
    if a[0] == '建':
        Q.排程('細選建', f"細選 建 覆蓋快取 {kv.get('版', 'HEAD')}", 800, 4)
        建(kv.get('版', 'HEAD'))
        return 0
    舊c = Q.短(kv.get('舊', 'HEAD'))
    新c = Q.短(kv['新']) if '新' in kv else None
    題 = Q.開發題()
    改 = Q.差異檔(舊c, 新c)
    檔影, 檔說 = Q.影響集(改, 題)
    if 新c is None:
        影, 說 = 影響集(舊c, None, 改, 題, 新源=True, 基準=kv.get('基準'))
    else:
        影, 說 = 影響集(舊c, 新c, 改, 題, 基準=kv.get('基準'))
    print(f'改檔：{改}')
    print(f'檔案層級：{len(檔影)} 題｜{檔說}')
    print(f"函式層級：{('退回 ' + str(len(檔影)) if 影 is None else len(影))} 題｜{說}")
    if 影 is not None:
        print(f'交集（快驗 --細選 實際跑的）：{len(影 & 檔影)} 題')
    return 0
if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
