# -*- coding: utf-8 -*-
import collections, hashlib, json, os, random, re, subprocess, sys, time
from pathlib import Path
本檔 = Path(__file__).resolve()
MOD = 本檔.parent.parent
共用 = Path('__internal__/Agent共用')
專案 = 共用 / '專案'
團隊 = 專案 / '團隊系統'
快取 = MOD / '分層' / '.覆蓋快取' / '兩臂'
無窗 = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
禁字 = ('保留', 'test', '驗收半', '盲測', '隨機驗收', '封存')
池名們 = ('GPT', 'GSM', '反例', '外測', '變形卡')
反例尾 = ('數詞與修飾容器反例', '場所放置反例', '上位總稱反例', '比較說法反例', '速率時間反例', '多義詞反例', '多義詞反例2', '干擾事件反例', '數字種類配對', '小詞讀題')
外測檔 = 'GPT外測回歸_1211.jsonl'
抽檢數 = 20
資料不計 = ('查詢帳', '查詢快照', '快取')
架構 = '兩臂-v1'

def _禁(s):
    return any((w in str(s) for w in 禁字))

def _讀jsonl(p):
    out = []
    with open(p, encoding='utf-8-sig') as f:
        for l in f:
            l = l.strip()
            if l.startswith('{'):
                try:
                    out.append(json.loads(l))
                except ValueError:
                    pass
    return out

def 題池(名們=池名們, 卡檔=None, 守門=True):
    out, 見 = ([], set())

    def 加(池, 號, 文, 標, 可=None, 源=''):
        if not 號 or not 文 or _禁(源) or _禁(號):
            return
        k = f'{池}:{號}'
        if k in 見:
            return
        見.add(k)
        out.append({'k': k, '池': 池, '號': str(號), '文': re.sub('\\s+', ' ', str(文)).strip(), '標': '拒' if 標 is None or str(標).strip().upper() in ('拒', 'REFUSE', 'NONE', '') else str(標).replace(',', '').strip(), '可': 可})
    if 'GPT' in 名們:
        p = MOD / '造表線' / '量測' / 'GPT開發題.jsonl'
        for d in _讀jsonl(p):
            加('GPT', d.get('題號'), d.get('題目'), d.get('標答'), 源=p)
    if 'GSM' in 名們:
        全 = _讀jsonl(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl')
        p = MOD / '造表線' / '量測' / '掛接對照_gsm.jsonl'
        for d in _讀jsonl(p):
            i = int(str(d['題號']).split('-')[1])
            加('GSM', d['題號'], 全[i]['question'], d.get('金'), 源=p)
    if '反例' in 名們:
        import glob
        for 尾 in 反例尾:
            ds = sorted(glob.glob(str(共用 / 'ai-call' / 'jobs' / ('*' + 尾))))
            if not ds:
                print(f'  題池：反例 {尾} 找不到 ai-call 工作夾，略過', flush=True)
                continue
            p = Path(ds[-1]) / 'answer.md'
            for d in _讀jsonl(p):
                加('反例', d.get('id') or d.get('題號'), d.get('problem') or d.get('題目'), d.get('answer', d.get('標答')), 源=p)
        p = MOD / '介面' / '訂正驗題.jsonl'
        for d in _讀jsonl(p):
            if str(d.get('題號', '')).startswith('g20'):
                加('反例', d['題號'], d.get('題目'), d.get('標答'), 源=p)
    for 池, 檔們 in (('外測', [MOD / '分層' / '變形卡' / 外測檔]), ('變形卡', sorted((MOD / '分層' / '變形卡').glob('*.jsonl')))):
        if 池 not in 名們:
            continue
        for p in 檔們:
            if 池 == '變形卡' and (p.name == 外測檔 or (卡檔 and p.stem not in 卡檔)):
                continue
            for d in _讀jsonl(p):
                if not isinstance(d, dict):
                    continue
                文 = d.get('題') or d.get('題目')
                標 = d.get('期望') if d.get('期望') not in (None, '') else d.get('標答')
                if 標 in (None, ''):
                    continue
                加(池, d.get('題號'), 文, '拒' if str(標) == '拒' else 標, d.get('可接受'), 源=p)
    return _守門(out) if 守門 else out
_守門記 = []

def _守門(out):
    for _p in (MOD, MOD / '工具', MOD / '英文階梯', MOD / '資訊句'):
        if str(_p) not in sys.path:
            sys.path.insert(0, str(_p))
    if not _守門記:
        import 取題, 範圍守門, Kaggle兩臂
        尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
        _守門記.append((取題, set(尺['驗收']), 範圍守門.排除()[1], Kaggle兩臂.掃描器()))
    取題, 隨驗, 指紋, 掃 = _守門記[0]
    留, 擋 = ([], collections.Counter())
    for t in out:
        號 = t['號']
        if 號.startswith('train-') and (號 in 隨驗 or 取題.是保留(號)):
            擋['保留', t['池']] += 1
        elif hashlib.sha256(t['文'].encode()).hexdigest() in 指紋:
            擋['保留指紋', t['池']] += 1
        elif (壞 := 掃.查文(t['文'])):
            for 類 in 壞:
                擋['掃描:' + 類, t['池']] += 1
        else:
            留.append(t)
    if 擋:
        print('  題池守門（#473 同一組）擋掉：' + '、'.join((f'{池} {類} {n}' for (類, 池), n in sorted(擋.items()))), flush=True)
    return 留

def 題單(a, 題們):
    檔 = _參(a, '--題單')
    if not 檔:
        return 題們
    單 = {json.loads(l)['k'] for l in open(檔, encoding='utf-8') if l.strip()}
    留 = [t for t in 題們 if t['k'] in 單]
    print(f'  題單 {Path(檔).name}：單 {len(單)} 題，兩臂題池對到 {len(留)} 題（對不到的池兩臂沒有）', flush=True)
    return 留

def 回寫分類(題們結果, 版sha):
    if not 題們結果:
        return
    p = 快取 / f'回寫_{os.getpid()}.jsonl'
    with open(p, 'w', encoding='utf-8') as f:
        for k, 判 in 題們結果:
            f.write(json.dumps({'k': k, '判': 判}, ensure_ascii=False) + '\n')
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(MOD / '工具' / '題庫分類.py'), '更新', '--結果', str(p), '--版', 版sha], capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=無窗, cwd=str(MOD))
    print(f'  回寫題庫分類：{len(題們結果)} 題 rc={r.returncode} ' + (r.stdout or r.stderr or '').strip().splitlines()[-1:][0:1].__str__(), flush=True)
    try:
        p.unlink()
    except OSError:
        pass

def 例外因(r):
    if r.get('欄') == '主':
        return None
    for 名, x in (r.get('各路') or {}).items():
        因 = str((x or {}).get('拒因') or '')
        if 因.startswith('例外'):
            return f"例外:{名}:{(因[2:].strip().split(':')[0].split()[0] if 因[2:].strip() else '?')}"
    因 = str(r.get('拒因') or '')
    if 因.startswith('例外'):
        return f"例外:?:{因[2:].strip().split(':')[0][:40]}"
    return None
五類 = ('對', '錯', '拒', '例外', '該拒而拒')
好類 = {'對', '該拒而拒'}

def 判(題, 欄, 答, 例外=None):
    from fractions import Fraction
    if 欄 == '例外' or 例外:
        return '例外'
    v = 答 if 欄 == '主' else None
    if v is not None and 題.get('可'):
        try:
            if Fraction(str(v)) in {Fraction(str(x)) for x in 題['可']}:
                return '對'
        except (ValueError, ZeroDivisionError):
            pass
    if 題['標'] == '拒':
        return '該拒而拒' if v is None else '錯'
    if v is None:
        return '拒'
    try:
        return '對' if Fraction(str(v)) == Fraction(題['標']) else '錯'
    except (ValueError, ZeroDivisionError):
        return '錯'

def git(*a, 輸入=None):
    r = subprocess.run(['git', '-c', 'core.quotepath=false', '-C', str(共用), *a], capture_output=True, input=輸入, creationflags=無窗)
    return r.stdout.decode('utf-8', 'replace')
_讀器 = []

def 讀物(spec):
    if not _讀器:
        sys.path.insert(0, str(團隊))
        from git批讀 import 批讀
        _讀器.append(批讀(共用))
    return _讀器[0].讀(spec)
_樹記 = {}

def 樹(sha):
    if sha not in _樹記:
        d = {}
        for x in git('ls-tree', '-r', '-z', sha, '--', '專案').split('\x00'):
            if '\t' in x:
                meta, p = x.split('\t', 1)
                d[p] = meta.split()[2]
        _樹記[sha] = d
    return _樹記[sha]

def blob(data):
    return hashlib.sha1(b'blob %d\x00' % len(data) + data).hexdigest()

def 解析版(spec, 檔=None):
    if spec in (None, '', '工作樹'):
        基 = git('rev-parse', 'HEAD').strip()
        if 檔:
            ps = []
            for f in 檔:
                a = MOD / f if not os.path.isabs(f) else Path(f)
                ps.append(a.resolve().relative_to(共用.resolve()).as_posix())
        else:
            ps = []
            for x in git('status', '--porcelain=v1', '-z', '-uall', '--', '專案').split('\x00'):
                if len(x) > 3 and x.endswith('.py'):
                    ps.append(x[3:])
        疊, 磁 = ({}, [])
        for p in sorted(set(ps)):
            a = 共用 / p
            if a.exists():
                疊[p] = blob(a.read_bytes())
                磁.append(str(a))
                if 疊[p] == 樹(基).get(p):
                    del 疊[p]
                    磁.pop()
            elif p in 樹(基):
                疊[p] = None
        名 = '工作樹' + (f'（{len(疊)} 檔改動）' if 疊 else '（＝HEAD）')
    else:
        基 = git('rev-parse', spec).strip()
        if not re.fullmatch('[0-9a-f]{40}', 基):
            raise SystemExit(f'解析不到版：{spec}')
        疊, 磁, 名 = ({}, [], spec)
    vid = 基[:10] + ('+' + hashlib.sha256(json.dumps(sorted(疊.items())).encode()).hexdigest()[:8] if 疊 else '')
    return {'基': 基, '疊': 疊, '磁碟': 磁, 'vid': vid, '名': 名}

def 版表(版):
    t = dict(樹(版['基']))
    for p, b in (版.get('疊') or {}).items():
        if b is None:
            t.pop(p, None)
        else:
            t[p] = b
    return t

def 源(b):
    if b is None:
        return None
    x = 讀物(b)
    return x.decode('utf-8', 'replace') if x is not None else None
_指快 = {}

def 指紋(b):
    if b is None:
        return None
    if b not in _指快:
        import pickle
        p = 快取 / '指紋' / f'{b}.pkl'
        try:
            _指快[b] = pickle.loads(p.read_bytes())
            return _指快[b]
        except (OSError, EOFError, pickle.UnpicklingError, AttributeError, ValueError):
            pass
        sys.path.insert(0, str(MOD))
        from 分層 import 細選 as 細
        s = 源(b)
        try:
            _指快[b] = 細._指紋(s, False) if s is not None else None
        except SyntaxError as e:
            _指快[b] = {'錯': str(e)}
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(pickle.dumps(_指快[b]))
        except (OSError, pickle.PicklingError, TypeError, AttributeError):
            pass
    return _指快[b]

def _資料視角(p, t):
    sys.path.insert(0, str(團隊))
    import 鎖版跑
    根n = os.path.normcase(str(共用.resolve())) + os.sep
    n = os.path.normcase(str((共用 / p).resolve()))
    if 鎖版跑._類於(n, 根n) is not None and p in t:
        return t[p]
    try:
        return blob((共用 / p).read_bytes())
    except OSError:
        return None
_差記 = {}
_快函記 = {}

def _敏感行(a, b, q):
    import ast
    import difflib
    細 = 細選()
    s = 細._敏感行(a, b, q)
    if s is not None or a is None or b is None:
        return s
    fa, fb = (細._找函式(a, q), 細._找函式(b, q))
    if fa is None or fb is None:
        return None
    sa = min([fa.lineno] + [x.lineno for x in fa.decorator_list])
    sb = min([fb.lineno] + [x.lineno for x in fb.decorator_list])
    la = [l.rstrip() for l in a.splitlines()[sa - 1:fa.end_lineno]]
    lb = [l.rstrip() for l in b.splitlines()[sb - 1:fb.end_lineno]]
    首 = fa.body[0].lineno - sa
    敏 = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        if i1 < 首 or i1 == i2:
            return None
        節 = [n for n in ast.walk(fa) if isinstance(n, ast.stmt) and n is not fa and (n.lineno - sa <= i2 - 1) and ((n.end_lineno or n.lineno) - sa >= i1)]
        if not 節:
            return None
        for n in 節:
            敏 |= set(range(n.lineno - sa, (n.end_lineno or n.lineno) - sa + 1)) if not hasattr(n, 'body') else {n.lineno - sa}
        敏 |= set(range(i1, i2))
    return 敏

def _模組層差(a, b):
    import ast
    D = lambda n: ast.dump(n, include_attributes=False)
    主 = D(ast.parse('__name__ == "__main__"', mode='eval').body)

    def 句們(s):
        out = []
        if not s:
            return out

        def 走(body, 類):
            for n in body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if isinstance(n, ast.ClassDef):
                    out.append(('類頭', n.name, '類頭' + n.name + str([D(x) for x in n.bases + n.decorator_list + n.keywords])))
                    走(n.body, n.name)
                    continue
                if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
                    continue
                if not 類 and isinstance(n, (ast.Import, ast.ImportFrom)):
                    continue
                if not 類 and isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and all((isinstance(x, (ast.Name, ast.Tuple, ast.List, ast.Starred, ast.Load, ast.Store)) for tt in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in ast.walk(tt))):
                    continue
                if not 類 and isinstance(n, ast.If) and (D(n.test) == 主):
                    continue
                out.append((類 or '', n, (類 or '') + D(n)))
        走(ast.parse(s).body, None)
        return out
    A, B = (句們(a), 句們(b))
    ca, cb = (collections.Counter((x[2] for x in A)), collections.Counter((x[2] for x in B)))
    名, 因, 閘 = (set(), None, set())

    def 觸發表(L):
        out = {}
        for 類, n, d in L:
            if 類 == '' and isinstance(n, ast.Assign) and (len(n.targets) == 1) and isinstance(n.targets[0], ast.Subscript) and isinstance(n.targets[0].value, ast.Name) and ('觸發' in n.targets[0].value.id) and isinstance(n.targets[0].slice, ast.Constant):
                try:
                    out[n.targets[0].value.id, n.targets[0].slice.value] = {str(w).lower() for w in ast.literal_eval(n.value)}
                except (ValueError, TypeError, SyntaxError):
                    out[n.targets[0].value.id, n.targets[0].slice.value] = None
        return out
    舊觸, 新觸 = (觸發表(A), 觸發表(B))
    for k in set(舊觸) | set(新觸):
        x, y = (舊觸.get(k, set()), 新觸.get(k, set()))
        if x is None or y is None:
            名.add(k[0])
        else:
            閘 |= x ^ y
    for 類, n, d in A + B:
        if ca[d] == cb[d]:
            continue
        if 類 == '' and isinstance(n, ast.Assign) and (len(n.targets) == 1) and isinstance(n.targets[0], ast.Subscript) and isinstance(n.targets[0].value, ast.Name) and isinstance(n.targets[0].slice, ast.Constant) and (新觸.get((n.targets[0].value.id, n.targets[0].slice.value), 舊觸.get((n.targets[0].value.id, n.targets[0].slice.value))) is not None) and ((n.targets[0].value.id, n.targets[0].slice.value) in set(舊觸) | set(新觸)):
            continue
        if 類 == '類頭':
            名.add(n)
            continue
        if 類:
            if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                for tt in n.targets if isinstance(n, ast.Assign) else [n.target]:
                    名 |= {x.id for x in ast.walk(tt) if isinstance(x, ast.Name)}
                名.add(類)
                continue
            因 = 因 or f'類別 {類} 本體有非賦值敘述改了'
            continue
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            基們 = set()
            for tt in n.targets if isinstance(n, ast.Assign) else [n.target]:
                x = tt
                while isinstance(x, (ast.Subscript, ast.Attribute)):
                    x = x.value
                if isinstance(x, ast.Name):
                    基們.add(x.id)
                else:
                    基們 = None
                    break
            if 基們:
                名 |= 基們
                continue
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute):
            x = n.value.func.value
            while isinstance(x, (ast.Subscript, ast.Attribute)):
                x = x.value
            if isinstance(x, ast.Name) and n.value.func.attr in ('update', 'append', 'extend', 'add', 'setdefault', 'insert', 'pop', 'remove', 'discard', 'clear'):
                名.add(x.id)
                continue
        因 = 因 or f"有非賦值的敘述改了（第 {getattr(n, 'lineno', '?')} 行 {type(n).__name__}）"
    return (名, 因, 閘)

def _快取函式(s):
    if not s:
        return set()
    k = hashlib.sha256(s.encode('utf-8')).hexdigest()
    if k not in _快函記:
        import ast
        out = set()

        def 走(body, pre):
            for n in body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if any(('cache' in ast.dump(d).lower() for d in n.decorator_list)):
                        out.add(pre + n.name)
                    走(n.body, pre + n.name + '.<locals>.')
                elif isinstance(n, ast.ClassDef):
                    走(n.body, pre + n.name + '.')
        try:
            走(ast.parse(s).body, '')
        except SyntaxError:
            pass
        _快函記[k] = out
    return _快函記[k]

def 差(甲, 乙, 載入, 讀檔=None):
    key = (甲['vid'], 乙['vid'], id(載入), 讀檔 is not None)
    if key in _差記:
        return _差記[key]
    t1, t2 = (版表(甲), 版表(乙))
    改, 整, 退, 註, 閘, 敏 = (set(), set(), [], [], set(), {})
    名變 = collections.defaultdict(set)
    改檔 = sorted((p for p in set(t1) | set(t2) if p.endswith('.py') and t1.get(p) != t2.get(p)))
    新檔 = []
    for p in 改檔:
        if p not in 載入:
            if t1.get(p) is None and t2.get(p) is not None:
                新檔.append(p)
            continue
        fa, fb = (指紋(t1.get(p)), 指紋(t2.get(p)))
        if fa and '錯' in fa or (fb and '錯' in fb):
            退.append(f'{p} 解析失敗')
            continue
        if fa is None or fb is None:
            整.add(p)
            註.append(f'{p} 只在一邊（整檔算變動）')
            continue
        if fa['殘'] != fb['殘']:
            ns, 因, 詞 = _模組層差(源(t1.get(p)), 源(t2.get(p)))
            for n in ns:
                名變[n].add(p)
            if 詞:
                閘 |= 詞
                註.append(f"{p} 觸發詞登記改了 → 詞閘（題文含 {'、'.join(sorted(詞)[:6])} 的題）")
            if 因:
                退.append(f'{p} 模組層{因}')
            elif ns:
                註.append(f"{p} 模組層改登記表（{'、'.join(sorted(ns)[:4])}）→ 用到的函式算變動")
        快函 = _快取函式(源(t1.get(p))) | _快取函式(源(t2.get(p)))
        for q in set(fa['函式']) | set(fb['函式']):
            if fa['函式'].get(q) != fb['函式'].get(q):
                改.add(f'{p}:{q}')
                try:
                    敏[f'{p}:{q}'] = _敏感行(源(t1.get(p)), 源(t2.get(p)), q)
                except Exception:
                    敏[f'{p}:{q}'] = None
                if q in 快函:
                    名變[q.rpartition('.')[2]].add(p)
        for v in set(fa['變數']) | set(fb['變數']):
            if fa['變數'].get(v) != fb['變數'].get(v):
                名變[v].add(p)
        while True:
            加 = {t for ts, refs in fb['層'] if ts for t in ts if t not in 名變 and refs & set(名變)}
            if not 加:
                break
            for t in 加:
                名變[t].add(p)
    for p in 新檔:
        stem = re.escape(Path(p).stem)
        引 = re.compile(f"""(?m)^\\s*(?:import|from)\\s+(?:[\\w.]+\\.)?{stem}\\b|^\\s*import\\s+[\\w., ]*\\b{stem}\\b|__import__\\(\\s*[\\"'](?:[\\w.]+\\.)?{stem}[\\"']|import_module\\(\\s*[\\"'](?:[\\w.]+\\.)?{stem}[\\"']""")
        提到 = [q for q in 載入 if q in t2 and q not in 改檔 and 引.search(源(t2[q]) or '')]
        if 提到:
            退.append(f'新檔 {p} 被沒改過的載入檔提到（{提到[0]} 等 {len(提到)} 檔；可能動態載入）')
    if 名變:
        for p in sorted(載入):
            for b in {t1.get(p), t2.get(p)} - {None}:
                s = 源(b) or ''
                if not any((n in s for n in 名變)):
                    continue
                f = 指紋(b)
                if not f or '錯' in f:
                    continue
                for q, refs in f['引用'].items():
                    for n, rs in 名變.items():
                        if n in refs and (p in rs or n in f['源']) or any((r.endswith('.' + n) for r in refs)):
                            改.add(f'{p}:{q}')
                            敏[f'{p}:{q}'] = None
                            break
        註.append('模組層名字改了：' + '、'.join(sorted(名變)[:8]) + ('…' if len(名變) > 8 else ''))
    for p, v in (讀檔 or {}).items():
        if any((w in p for w in 資料不計)):
            continue
        if _資料視角(p, t2) != v['blob']:
            整 |= set(v['讀者'])
            註.append(f"資料檔 {p} 變了 → 讀者 {len(v['讀者'])} 檔整檔算變動")
    r = {'改': 改, '整檔': 整, '退': 退, '註': 註, '檔數': len(改檔), '閘': 閘, '敏': 敏}
    _差記[key] = r
    return r

def 碰(rec, d, 文=None):
    if 文 is not None and d.get('閘'):
        t = 文.lower()
        if any((w in t for w in d['閘'])):
            return True
    if not d['改'] and (not d['整檔']):
        return False
    行, 敏 = (rec.get('行') or {}, d.get('敏') or {})
    for n in rec['函']:
        if n in d['改']:
            s, ls = (敏.get(n), 行.get(n))
            if s is None or ls is None or ls & s:
                return True
        elif n.partition(':')[0] in d['整檔']:
            return True
    return False
_細 = []

def 細選():
    if not _細:
        sys.path.insert(0, str(MOD))
        from 分層 import 細選 as 細
        import ast
        原找 = 細._找函式
        樹快 = {}

        def 找函式(src, qual):
            k = hashlib.sha1(src.encode('utf-8', 'replace')).hexdigest()
            if k not in 樹快:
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
                if len(樹快) > 64:
                    樹快.clear()
                樹快[k] = out
            return 樹快[k].get(qual)
        找函式.原 = 原找
        細._找函式 = 找函式
        _細.append(細)
    return _細[0]

def 環境(開關):
    sys.path.insert(0, str(MOD))
    import 結果庫
    return 結果庫.環境指紋(額外=開關)

class 跑紀:

    def __init__(self, 夾):
        self.夾 = Path(夾)
        self.版 = json.loads((self.夾 / '版.json').read_text(encoding='utf-8'))
        self.題 = {}
        self.載入, self.讀檔 = (set(), {})
        for 子 in sorted((p for p in self.夾.iterdir() if p.is_dir())):
            if not (子 / '函.txt').exists() or not (子 / '題.jsonl').exists():
                continue
            名 = (子 / '函.txt').read_text(encoding='utf-8').splitlines()
            元p = 子 / '元.json'
            if not 元p.exists():
                continue
            元 = json.loads(元p.read_text(encoding='utf-8'))
            self.載入 |= set(元.get('載入', ()))
            for p, v in 元.get('讀檔', {}).items():
                if p in self.讀檔 and self.讀檔[p]['blob'] != v['blob']:
                    self.讀檔[p] = {'blob': '不一致', '讀者': sorted(set(self.讀檔[p]['讀者']) | set(v['讀者']))}
                else:
                    self.讀檔[p] = {'blob': v['blob'], '讀者': sorted(set(self.讀檔.get(p, {}).get('讀者', [])) | set(v['讀者']))}
            with open(子 / '題.jsonl', encoding='utf-8') as f:
                for l in f:
                    try:
                        d = json.loads(l)
                    except ValueError:
                        continue
                    d['函'] = None if d.get('函') is None else [名[i] for i in d['函'] if i < len(名)]
                    d['行'] = {名[int(i)]: set(v) for i, v in (d.get('行') or {}).items() if int(i) < len(名)}
                    self.題[d['k'], d['文']] = d

def 載快取(env):
    out = []
    sys.path.insert(0, str(MOD))
    import 結果庫
    別 = [env, *[k for k, v in 結果庫.舊環境.items() if v == env]]
    for p in sorted((x for e in 別 for x in (快取 / '跑').glob(f'*_{e}'))):
        if (p / '版.json').exists():
            r = 跑紀(p)
            if r.題:
                out.append(r)
    return out

def 文雜(文):
    return hashlib.sha256(文.encode('utf-8')).hexdigest()[:16]

def 開臂(版, 題們, 開關, 標籤, 覆蓋=True, 剖析=False):
    env = 環境(開關)
    夾 = 快取 / '跑' / f"{版['vid']}_{env}"
    夾.mkdir(parents=True, exist_ok=True)
    (夾 / '版.json').write_text(json.dumps({k: 版[k] for k in ('基', '疊', 'vid', '名')} | {'環境': env, '開關': 開關}, ensure_ascii=False), encoding='utf-8')
    子 = 夾 / f"{標籤}_{time.strftime('%m%d%H%M%S')}_{os.getpid()}"
    子.mkdir(parents=True, exist_ok=True)
    with open(子 / '入.jsonl', 'w', encoding='utf-8') as f:
        for t in 題們:
            f.write(json.dumps(t, ensure_ascii=False) + '\n')
    e = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONHASHSEED='0', 引擎後備秒='0', 降解重跑_記帳='0', 結果沿用='0')
    e.update(開關)
    e['鎖版磁碟'] = os.pathsep.join([*版['磁碟'], str(本檔)])
    e['鎖版who'] = '兩臂'
    命令 = [sys.executable, '-B', '-X', 'utf8', str(團隊 / '鎖版跑.py'), f"--版={版['基']}", str(本檔), '_臂', '--入', str(子 / '入.jsonl'), '--出', str(子)] + (['--剖析'] if 剖析 else []) + ([] if 覆蓋 else ['--不覆蓋'])
    t0 = time.time()
    with open(子 / 'log.txt', 'w', encoding='utf-8') as log:
        r = subprocess.run(命令, cwd=str(MOD), env=e, stdout=log, stderr=subprocess.STDOUT, creationflags=無窗)
    if r.returncode != 0:
        尾 = (子 / 'log.txt').read_text(encoding='utf-8', errors='replace')[-1500:]
        raise SystemExit(f"臂失敗（{版['名']}，rc {r.returncode}）：{尾}")
    名 = (子 / '函.txt').read_text(encoding='utf-8').splitlines()
    out = {}
    for d in _讀jsonl(子 / '題.jsonl'):
        d['函'] = None if d.get('函') is None else [名[i] for i in d['函'] if i < len(名)]
        d['行'] = {名[int(i)]: set(v) for i, v in (d.get('行') or {}).items() if int(i) < len(名)}
        out[d['k']] = d
    print(f"  {版['名']} 跑 {len(題們)} 題 {time.time() - t0:.0f} 秒（{子.name}）", flush=True)
    return out

def _臂主(a):
    import threading
    入, 出 = (Path(a[a.index('--入') + 1]), Path(a[a.index('--出') + 1]))
    剖析, 覆蓋 = ('--剖析' in a, '--不覆蓋' not in a)
    os.chdir(MOD)
    sys.path.insert(0, str(MOD))
    根 = str(共用.resolve())
    根n = os.path.normcase(根) + os.sep
    本n = os.path.normcase(str(本檔))
    題們 = _讀jsonl(入)
    名們 = (出 / '函.txt').read_text(encoding='utf-8').splitlines() if (出 / '函.txt').exists() else []
    名id = {n: i for i, n in enumerate(名們)}
    做 = {d['k'] for d in _讀jsonl(出 / '題.jsonl')} if (出 / '題.jsonl').exists() else set()
    函檔 = open(出 / '函.txt', 'a', encoding='utf-8')
    碼表 = {}
    當 = set()
    讀 = collections.defaultdict(set)
    收 = [False]

    def 相(fn):
        return os.path.relpath(fn, 根).replace('\\', '/')

    def 碼id(code):
        fn = code.co_filename
        n = os.path.normcase(os.path.abspath(fn)) if fn and (not fn.startswith('<')) else ''
        if n.startswith(根n) and n != 本n:
            name = f'{相(fn)}:{code.co_qualname}'
            i = 名id.get(name)
            if i is None:
                i = 名id[name] = len(名們)
                名們.append(name)
                函檔.write(name + '\n')
            碼們[i] = code
            if name in 熱名:
                _掛行(i, code)
        else:
            i = -1
        碼表[code] = i
        return i
    熱檔 = 快取 / '熱.json'
    熱名 = set(json.loads(熱檔.read_text(encoding='utf-8'))) if 熱檔.exists() else set()
    碼們, 局, 行 = ({}, {}, {})

    def _掛行(i, code):
        base = code.co_firstlineno
        s = 行.setdefault(i, set())
        add = s.add

        def lt(f, ev, a):
            if ev == 'line':
                add(f.f_lineno - base)
            return lt
        局[i] = lt

    def _定熱(計, n題):
        out = []
        for i, m in 計.items():
            c = 碼們.get(i)
            if c is None or m < 0.2 * n題 or '<' in 名們[i].rpartition('.')[2]:
                continue
            ls = [l for _, _, l in c.co_lines() if l]
            if ls and max(ls) - c.co_firstlineno >= 20:
                out.append(名們[i])
        return sorted(out)
    _get = 碼表.get
    _局 = 局.get

    def 追(frame, event, arg):
        i = _get(frame.f_code)
        if i is None:
            i = 碼id(frame.f_code)
        if i >= 0:
            當.add(i)
            return _局(i)

    def 審(ev, args):
        if ev != 'open' or not 收[0]:
            return
        p, mode = (args[0], args[1])
        if not isinstance(p, str):
            return
        if isinstance(mode, str) and any((c in mode for c in 'wax+')):
            寫.add(os.path.normcase(os.path.abspath(p)))
            return
        n = os.path.normcase(os.path.abspath(p))
        if not n.startswith(根n) or n.endswith(('.py', '.pyc')) or '__pycache__' in n:
            return
        f = sys._getframe(1)
        while f is not None:
            fn = f.f_code.co_filename
            fnn = os.path.normcase(os.path.abspath(fn)) if fn and (not fn.startswith('<')) else ''
            if fnn.startswith(根n) and fnn != 本n and fnn.endswith('.py') and ('鎖版跑' not in fnn):
                讀[相(p)].add(相(fn))
                break
            f = f.f_back
    寫 = set()
    sys.addaudithook(審)

    def 寫元():
        載入 = sorted({相(m.__file__) for m in list(sys.modules.values()) if isinstance(getattr(m, '__file__', None), str) and os.path.normcase(os.path.abspath(m.__file__)).startswith(根n) and m.__file__.endswith('.py')})
        讀檔 = {}
        for p, rs in list(讀.items()):
            if os.path.normcase(os.path.abspath(os.path.join(根, p))) in 寫:
                continue
            try:
                with open(os.path.join(根, p), 'rb') as fh:
                    讀檔[p] = {'blob': blob(fh.read()), '讀者': sorted(rs)}
            except OSError:
                讀檔[p] = {'blob': None, '讀者': sorted(rs)}
        (出 / '元.json.tmp').write_text(json.dumps({'載入': 載入, '讀檔': 讀檔, '版': os.environ.get('鎖版跑'), '磁碟': os.environ.get('鎖版磁碟', '').split(os.pathsep)}, ensure_ascii=False), encoding='utf-8')
        os.replace(出 / '元.json.tmp', 出 / '元.json')
    收[0] = True
    import 引擎
    print(f"臂：鎖 {str(os.environ.get('鎖版跑'))[:10]}，{len(題們)} 題（已做 {len(做)}）", flush=True)
    out = open(出 / '題.jsonl', 'a', encoding='utf-8')
    t0, n = (time.time(), 0)
    計 = collections.Counter()
    for t in 題們:
        if t['k'] in 做:
            continue
        當.clear()
        if 剖析:
            import cProfile, pstats
            pr = cProfile.Profile()
        s = time.perf_counter()
        try:
            if 剖析:
                pr.enable()
            elif 覆蓋:
                threading.settrace(追)
                sys.settrace(追)
            r = 引擎.解(t['文'])
            o = {'欄': r.get('欄'), '答': None if r.get('答') is None else str(r.get('答')), '路': r.get('路'), '因': None if r.get('欄') == '主' else str(r.get('拒因') or '')[:160], '例外': 例外因(r), '步': [str(x) for x in r.get('步驟') or []][:200], '標記': [str(x) for x in r.get('標記') or []][:50], '各路': {名: {'判': v.get('判'), '答': None if v.get('答') is None else str(v.get('答')), '通報答': None if v.get('通報答') is None else str(v.get('通報答')), '拒因': str(v.get('拒因') or '')[:80]} for 名, v in (r.get('各路') or {}).items() if isinstance(v, dict)}}
        except Exception as ex:
            o = {'欄': '例外', '答': None, '路': None, '因': repr(ex)[:160], '例外': f'例外:最外層:{type(ex).__name__}'}
        finally:
            sys.settrace(None)
            threading.settrace(None)
            if 剖析:
                pr.disable()
        秒 = time.perf_counter() - s
        rec = {'k': t['k'], '文': 文雜(t['文']), **o, '判': 判(t, o['欄'], o['答'], o['例外']), '秒': round(秒, 3), '函': sorted(當) if 覆蓋 and (not 剖析) else None}
        if 覆蓋 and (not 剖析):
            rec['行'] = {str(i): sorted(v) for i, v in 行.items() if v and i in 當}
            for v in 行.values():
                v.clear()
            for i in 當:
                計[i] += 1
        if 剖析:
            st = pstats.Stats(pr)
            熱 = sorted(((v[2], v[3], k) for k, v in st.stats.items()), reverse=True)[:8]
            rec['熱'] = [[f'{(相(k[0]) if os.path.isabs(k[0]) else k[0])}:{k[2]}', round(tt, 2), round(ct, 2)] for tt, ct, k in 熱]
        out.write(json.dumps(rec, ensure_ascii=False) + '\n')
        out.flush()
        函檔.flush()
        n += 1
        if 覆蓋 and (not 剖析) and (not 熱名) and (n == 40):
            熱名.update(_定熱(計, n))
            for nm in 熱名:
                if nm in 名id and 名id[nm] in 碼們:
                    _掛行(名id[nm], 碼們[名id[nm]])
            if not 熱檔.exists():
                熱檔.write_text(json.dumps(sorted(熱名), ensure_ascii=False, indent=0), encoding='utf-8')
            print(f'  熱函式 {len(熱名)} 個（之後的題記行）', flush=True)
        if n % 50 == 0:
            寫元()
            print(f'  {n} 題 {time.time() - t0:.0f}s', flush=True)
    寫元()
    out.close()
    函檔.close()
    import 鎖版跑
    鎖版跑.版資訊()
    print(f'完 {n} 題 {time.time() - t0:.0f}s', flush=True)
    return 0

def _資料新(r, 目標表):
    return all((_資料視角(p, 目標表) == v['blob'] for p, v in r.讀檔.items() if not any((w in p for w in 資料不計))))

def 選(題們, 基, 新, 跑們):
    t基, t新 = (版表(基), 版表(新))

    def 距(r):
        t = 版表(r.版)
        return sum((1 for p in set(t) | set(t基) if p.endswith('.py') and t.get(p) != t基.get(p)))
    跑們 = sorted(跑們, key=距)
    資新 = {r.夾: (_資料新(r, t基), _資料新(r, t新)) for r in 跑們}
    候選, 舊有, 新有, 無, 退, 註, 碰到 = ([], {}, {}, [], [], [], {})

    def 收(d):
        for x in d['退']:
            if x not in 退:
                退.append(x)
        for x in d['註']:
            if x not in 註:
                註.append(x)

    def 有效(key, 函, C, 目標, d目標, i, 文):
        函 = C.題[key]
        for r in 跑們:
            if key not in r.題:
                continue
            if r.版['vid'] == 目標['vid'] and 資新[r.夾][i]:
                return r.題[key]
            if 資新[r.夾][i] and (not 碰(函, d目標, 文)) and (not 碰(函, 差(C.版, r.版, C.載入), 文)):
                return r.題[key]
        return None
    載入全 = set().union(*[r.載入 for r in 跑們]) if any((r.載入 for r in 跑們)) else None

    def 同引擎(r, 目標表):
        t = 版表(r.版)
        for p in set(t) | set(目標表):
            if p.endswith('.py') and t.get(p) != 目標表.get(p) and (p in 載入全 if 載入全 is not None else p.startswith(('專案/手搓算術/語法模組/', '專案/倉鼠/'))):
                return False
        return True
    同記 = {}

    def 無覆蓋取(key, 目標表, 目標vid):
        for r in 跑們:
            if key in r.題:
                k2 = (r.夾, 目標vid)
                if k2 not in 同記:
                    同記[k2] = r.版['vid'] == 目標vid or 同引擎(r, 目標表)
                if 同記[k2]:
                    return r.題[key]
        return None
    for t in 題們:
        key = (t['k'], 文雜(t['文']))
        C = next((r for r in 跑們 if key in r.題 and r.題[key].get('函') is not None), None)
        if C is None:
            無.append(t['k'])
            候選.append(t)
            o = 無覆蓋取(key, t基, 基['vid'])
            if o is not None:
                舊有[t['k']] = o
            o = 無覆蓋取(key, t新, 新['vid'])
            if o is not None:
                新有[t['k']] = o
            continue
        d1, d2 = (差(C.版, 基, C.載入, C.讀檔), 差(C.版, 新, C.載入, C.讀檔))
        收(d1)
        收(d2)
        函 = C.題[key]['函']
        rec = C.題[key]
        b1, b2 = (碰(rec, d1, t['文']), 碰(rec, d2, t['文']))
        o = 有效(key, 函, C, 基, d1, 0, t['文'])
        if o is not None:
            舊有[t['k']] = o
        if b1 or b2:
            候選.append(t)
            碰到[t['k']] = {n for n in 函 if n in d1['改'] or n in d2['改'] or n.partition(':')[0] in d1['整檔'] | d2['整檔']}
            if t['文'] and any((w in t['文'].lower() for w in d1['閘'] | d2['閘'])):
                碰到[t['k']].add('詞閘')
            o = 有效(key, 函, C, 新, d2, 1, t['文'])
            if o is not None:
                新有[t['k']] = o
    return {'候選': 候選, '舊有': 舊有, '新有': 新有, '無覆蓋': 無, '退': 退, '註': 註, '碰': 碰到, '跑們': [r.版['vid'] for r in 跑們]}

def 轉移(題, 舊, 新):
    a, b = (判(題, 舊.get('欄'), 舊.get('答'), 舊.get('例外')), 判(題, 新.get('欄'), 新.get('答'), 新.get('例外')))
    if a == b:
        if a == '錯' and 舊.get('答') != 新.get('答') and (舊.get('欄') == '主'):
            return '錯值變'
        return None
    return f'{a}→{b}'
新錯類 = {'對→錯', '對→拒', '拒→錯', '錯值變', '該拒而拒→錯', '對→例外', '拒→例外', '錯→例外', '該拒而拒→例外'}

def _參(a, 名, 預=None):
    for i, x in enumerate(a):
        if x == 名 and i + 1 < len(a):
            return a[i + 1]
        if x.startswith(名 + '='):
            return x.split('=', 1)[1]
    return 預

def _開關(a):
    out = {}
    if '--開關' in a:
        for x in a[a.index('--開關') + 1:]:
            if x.startswith('--'):
                break
            k, _, v = x.partition('=')
            out[k] = v
    return out

def _排程(a, 做什麼, mb, 分):
    if '--不排程' in a:
        return
    sys.path.insert(0, str(團隊))
    from 排程守門 import 守門
    守門('兩臂', 做什麼, mb=mb, 分=分, 最多等分=240)

def 看或跑(a, 跑=True):
    t0 = time.time()
    池 = tuple((_參(a, '--池') or ','.join(池名們)).split(','))
    開關 = _開關(a)
    檔 = [x for x in (_參(a, '--檔') or '').split(',') if x]
    基 = 解析版(_參(a, '--基', 'HEAD'))
    新 = 解析版(_參(a, '--新', '工作樹'), 檔 or None)
    卡檔 = [x for x in (_參(a, '--卡檔') or '').split(',') if x] or None
    題們 = 題單(a, 題池(池, 卡檔))
    print(f"兩臂：基 {基['名']}（{基['vid']}）→ 新 {新['名']}（{新['vid']}）；題池 {len(題們)} 題 " + str(dict(collections.Counter((t['池'] for t in 題們)))), flush=True)
    if 新['疊']:
        print('  新臂讀磁碟的檔：' + '、'.join((Path(p).name for p in 新['疊'])), flush=True)
    全量, 快 = ('--全量' in a, '--快訊號' in a)
    env = 環境(開關)
    摘 = {'基': 基['vid'], '新': 新['vid'], '池': 池, '開關': 開關, '題數': len(題們), '模式': '全量' if 全量 else '快訊號' if 快 else '細選'}
    if not 全量:
        s = 選(題們, 基, 新, 載快取(env))
        退回 = list(s['退'])
        if s['無覆蓋']:
            print(f"  {len(s['無覆蓋'])} 題沒有覆蓋（還沒 `建`）→ 當候選；舊臂照讀既有紀錄", flush=True)
        print(f"  細選：候選 {len(s['候選'])}／{len(題們)}（無覆蓋 {len(s['無覆蓋'])}）；舊臂取自快取 {len(s['舊有'])}；覆蓋來自 {s['跑們'][:3]}", flush=True)
        for x in s['註'][:12]:
            print('   ・' + x, flush=True)
        摘.update({'候選': len(s['候選']), '無覆蓋': len(s['無覆蓋']), '舊快取': len(s['舊有']), '註': s['註']})
        if 退回:
            print('  安全網：' + '；'.join(退回[:6]) + ' → 退回全量', flush=True)
            摘['退回全量'] = 退回
            全量 = True
    if not 跑:
        摘['秒'] = round(time.time() - t0, 1)
        return 摘
    記覆 = '--不記覆蓋' not in a
    if 全量:
        舊跑, 新跑, 舊有, 新有, 抽 = (題們, 題們, {}, {}, [])
    else:
        候 = s['候選']
        if 快:
            群 = collections.defaultdict(list)
            for t in 候:
                o = s['舊有'].get(t['k'])
                群[frozenset(s['碰'].get(t['k'], ())), (o or {}).get('路'), (o or {}).get('判'), t['池']].append(t)
            候 = [sorted(v, key=lambda t: t['k'])[0] for v in 群.values()]
            print(f"  快訊號：等價類 {len(群)} 類 → 代表題 {len(候)}（候選 {len(s['候選'])}）", flush=True)
            摘['代表題'] = len(候)
        候k = {t['k'] for t in s['候選']}
        餘 = [t for t in 題們 if t['k'] not in 候k]
        n = int(_參(a, '--抽檢', 抽檢數))
        抽 = random.Random(469).sample(餘, min(n, len(餘)))
        舊有, 新有 = (s['舊有'], s['新有'])
        舊跑 = [t for t in 候 if t['k'] not in 舊有] + 抽
        新跑 = [t for t in 候 if t['k'] not in 新有] + 抽
        print(f'  要真跑：舊臂 {len(舊跑)}（快取 {len(候) - len(舊跑) + len(抽)}）、新臂 {len(新跑)}（快取 {len(候) - len(新跑) + len(抽)}）、抽檢 {len(抽)}', flush=True)
    估分 = max(5, int((len(舊跑) * 2 + len(新跑) * (5 if 記覆 else 2)) / 60))
    if 舊跑 or 新跑:
        _排程(a, f"#469 兩臂 {基['vid'][:8]}→{新['vid'][:12]} {len(舊跑)}+{len(新跑)} 題", 1100, 估分)
        for 參, 舊版 in (('--基', 基), ('--新', 新)):
            符 = _參(a, 參, 'HEAD' if 參 == '--基' else '工作樹')
            if not re.fullmatch('[0-9a-f]{7,40}', 符 or '') and 解析版(符, 檔 or None if 參 == '--新' else None)['vid'] != 舊版['vid']:
                print(f"  排隊期間 {參}={符} 變了（{舊版['vid']} → 現在）→ 用開跑時的版重選", flush=True)
                b = [x for x in a if not x.startswith(('--基', '--不排程'))] + [f"--基={git('rev-parse', 基['基'] if 參 == '--新' else 符).strip()}", '--不排程']
                return 看或跑(b, 跑)
    舊 = dict(舊有)
    if 舊跑:
        舊.update(開臂(基, 舊跑, 開關, '舊', 覆蓋=False))
    新結 = dict(新有)
    if 新跑:
        新結.update(開臂(新, 新跑, 開關, '新', 覆蓋=記覆))
    if 抽:
        抽變 = [t['k'] for t in 抽 if 轉移(t, 舊[t['k']], 新結[t['k']]) or 舊[t['k']].get('答') != 新結[t['k']].get('答')]
        摘['抽檢'] = {'題': len(抽), '有變': 抽變}
        if 抽變:
            print(f'  抽檢 {len(抽)} 題有變 {抽變[:5]} → 追蹤有漏，退回全量', flush=True)
            摘.setdefault('退回全量', []).append(f'抽檢有變 {抽變[:5]}')
            真舊, 真新 = ({t['k'] for t in 舊跑}, {t['k'] for t in 新跑})
            舊.update(開臂(基, [t for t in 題們 if t['k'] not in 真舊], 開關, '舊補', 覆蓋=False))
            新結.update(開臂(新, [t for t in 題們 if t['k'] not in 真新], 開關, '新補', 覆蓋=記覆))
        else:
            print(f'  抽檢 {len(抽)} 題兩臂相同 ✓', flush=True)
    變 = collections.defaultdict(collections.Counter)
    列 = []
    for t in 題們:
        if t['k'] not in 新結 or t['k'] not in 舊:
            continue
        x = 轉移(t, 舊[t['k']], 新結[t['k']])
        if x:
            變[t['池']][x] += 1
            列.append({'k': t['k'], '轉': x, '標': t['標'], '舊': [舊[t['k']].get('欄'), 舊[t['k']].get('答')], '新': [新結[t['k']].get('欄'), 新結[t['k']].get('答')], '路': 新結[t['k']].get('路'), '例外': 新結[t['k']].get('例外') or 舊[t['k']].get('例外')})
    新錯 = [x for x in 列 if x['轉'] in 新錯類]
    例外們 = {臂: collections.Counter((d.get('例外') for d in 結.values() if d.get('例外'))) for 臂, 結 in (('舊', 舊), ('新', 新結))}
    摘['例外'] = {臂: dict(c) for 臂, c in 例外們.items()}
    for 臂, c in 例外們.items():
        if c:
            print(f'  {臂}臂 例外（程式出錯，不算拒）{sum(c.values())} 題：' + '、'.join((f'{k} {v}' for k, v in c.most_common(5))), flush=True)
    摘.update({'跑': {'舊': len(舊跑), '新': len(新跑)}, '比到': sum((1 for t in 題們 if t['k'] in 新結 and t['k'] in 舊)), '變化': {k: dict(v) for k, v in 變.items()}, '新錯': len(新錯), '逐題': 列, '秒': round(time.time() - t0, 1)})
    標 = '【快訊號，不算 0 新錯】' if 快 and (not 摘.get('退回全量')) else ''
    print(f"\n兩臂結果{標}（{摘['模式']}；舊臂真跑 {len(舊跑)}、新臂真跑 {len(新跑)}；總 {摘['秒']:.0f} 秒）", flush=True)
    for 池名, c in 變.items():
        print(f'  {池名}：' + '、'.join((f'{k} {v}' for k, v in sorted(c.items()))), flush=True)
    print(f'  新錯（對→錯／對→拒／拒→錯／錯值變／→例外；五類＝對／錯／拒／例外／該拒而拒）{len(新錯)}' + (f"：{[x['k'] for x in 新錯[:10]]}" if 新錯 else ''), flush=True)
    出 = _參(a, '--出')
    if 出:
        Path(出).write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    if '--不回寫' not in a:
        for 版, 跑們, 結 in ((基, 舊跑, 舊), (新, 新跑, 新結)):
            if not 版['疊']:
                回寫分類([(t['k'], 結[t['k']].get('判')) for t in 跑們 if t['k'] in 結 and 結[t['k']].get('判')], 版['基'])
    return 摘

def 建(a):
    池 = tuple((_參(a, '--池') or ','.join(池名們)).split(','))
    版參 = _參(a, '--版', 'HEAD')
    檔 = [x for x in (_參(a, '--檔') or '').split(',') if x] or None
    開關 = _開關(a)
    全題 = 題單(a, 題池(池, [x for x in (_參(a, '--卡檔') or '').split(',') if x] or None))
    片 = _參(a, '--分片')
    if 片:
        i, n = map(int, 片.split('/'))
        全題 = [t for j, t in enumerate(全題) if j % n == i]
    print(f"建：版 {版參}（開跑時才解析）池 {池} {('分片 ' + 片 if 片 else '')} 最多 {len(全題)} 題", flush=True)
    _排程(a, f"#469 兩臂建覆蓋 {版參[:10]} {'+'.join(池)} {片 or ''} {len(全題)} 題", 1100, max(10, len(全題) * 6 // 60))
    版 = 解析版(版參, 檔)
    落後 = int(git('rev-list', '--count', f"{版['基']}..HEAD").strip() or 0)
    if 落後 > 10:
        print(f'⚠ 建：{版參} 落後 HEAD {落後} 個提交——建出來的覆蓋一開始就舊了（不給 --版＝開跑時的 HEAD）', flush=True)
    已 = {k for r in 載快取(環境(開關)) if r.版['vid'] == 版['vid'] for k in r.題}
    題們 = [t for t in 全題 if (t['k'], 文雜(t['文'])) not in 已]
    print(f"建：開跑 {版['名']}（{版['vid']}）待跑 {len(題們)} 題", flush=True)
    if 題們:
        開臂(版, 題們, 開關, '建' + ''.join(池) + (片 or '').replace('/', 'of'))
    return 0

def 速度(a):
    版 = 解析版(_參(a, '--版', 'HEAD'))
    開關 = _開關(a)
    rs = [r for r in 載快取(環境(開關)) if r.版['vid'] == 版['vid']] or 載快取(環境(開關))[-1:]
    if not rs:
        raise SystemExit('快取裡沒有跑')
    recs = list(rs[0].題.values())
    秒 = sorted((d['秒'] for d in recs))

    def 分(q):
        return 秒[min(len(秒) - 1, int(q * len(秒)))]
    print(f"速度：{rs[0].版['vid']} {len(秒)} 題；平均 {sum(秒) / len(秒):.2f}s、中位 {分(0.5):.2f}、p90 {分(0.9):.2f}、p99 {分(0.99):.2f}、最大 {秒[-1]:.2f}；總 {sum(秒) / 60:.0f} 分")
    池秒 = collections.defaultdict(list)
    for d in recs:
        池秒[d['k'].split(':')[0]].append(d['秒'])
    for k, v in 池秒.items():
        print(f'  {k}：{len(v)} 題 平均 {sum(v) / len(v):.2f}s 總 {sum(v) / 60:.1f} 分')
    慢 = sorted(recs, key=lambda d: -d['秒'])[:10]
    for d in 慢:
        print(f"  慢 {d['秒']:.1f}s {d['k']} 路={d.get('路')} 判={d['判']}")
    n = int(_參(a, '--剖析', 0) or 0)
    if n:
        題 = {t['k']: t for t in 題池()}
        _排程(a, f'#469 兩臂 剖析最慢 {n} 題', 900, 10)
        結 = 開臂(版, [題[d['k']] for d in 慢[:n] if d['k'] in 題], 開關, '剖析', 覆蓋=False, 剖析=True)
        合 = collections.Counter()
        for k, d in 結.items():
            print(f"  {k} {d['秒']:.1f}s 熱：" + '；'.join((f'{h[0]} 自{h[1]}s' for h in d.get('熱', [])[:4])))
            for h in d.get('熱', []):
                合[h[0]] += h[1]
        print('  合計熱函式（自身秒）：' + '；'.join((f'{k} {v:.1f}s' for k, v in 合.most_common(10))))
    return 0
_暫 = Path('__internal__/scratchpad')
既有紀錄 = ((MOD / '雙解題器_盤點.jsonl', '0cc58ba3e', '雙解', '#351 雙解題器盤點 程式腦 GPT 2,641＋GSM 1,120（12-12 02:55 起跑在工作樹＝0cc58ba3e，約）'), (_暫 / '驗464' / '臂_新_篩.jsonl', '0cc58ba3e', '臂', '#464 線長新臂 1,081 題（＝0cc58ba3e）'), (_暫 / '驗464' / '臂_舊_篩.jsonl', '0cc58ba3e^', '臂', '#464 線長舊臂 1,081 題（＝0cc58ba3e^）'))
_集池 = {'gpt': 'GPT', 'gsm': 'GSM', '反例': '反例', '外測': '外測', '字卡': '變形卡', '獵人': '變形卡'}

def 匯入(a):
    來源 = [(Path(_參(a, '--檔')), _參(a, '--版'), _參(a, '--格式', '臂'), _參(a, '--說明', ''))] if _參(a, '--檔') else 既有紀錄
    題 = {(t['池'], t['號']): t for t in 題池()}
    env = 環境({})
    總 = 0
    for p, 版參, 格式, 說 in 來源:
        if not p.exists():
            print(f'  略過（沒有檔）：{p}')
            continue
        版 = 解析版(版參)
        夾 = 快取 / '跑' / f"{版['vid']}_{env}"
        子 = 夾 / f'匯入_{p.stem}'
        if (子 / '題.jsonl').exists():
            print(f'  已匯入：{p.name} → {子.parent.name}')
            continue
        子.mkdir(parents=True, exist_ok=True)
        (夾 / '版.json').write_text(json.dumps({k: 版[k] for k in ('基', '疊', 'vid', '名')} | {'環境': env, '開關': {}}, ensure_ascii=False), encoding='utf-8')
        n = 0
        with open(子 / '題.jsonl', 'w', encoding='utf-8') as out:
            for d in _讀jsonl(p):
                池 = _集池.get(str(d.get('集')))
                t = 題.get((池, str(d.get('題號'))))
                if t is None:
                    continue
                if 格式 == '雙解':
                    欄, 答, 路 = (d.get('主欄'), d.get('主答'), d.get('主路'))
                else:
                    欄, 答, 路 = (d.get('欄'), d.get('答'), d.get('路'))
                rec = {'k': t['k'], '文': 文雜(t['文']), '欄': 欄, '答': None if 答 is None else str(答), '路': 路, '例外': '例外:匯入:?' if 欄 == '例外' else None, '秒': d.get('秒主'), '函': None, '匯入': p.name}
                rec['判'] = 判(t, 欄, rec['答'], rec['例外'])
                out.write(json.dumps(rec, ensure_ascii=False) + '\n')
                n += 1
        (子 / '函.txt').write_text('', encoding='utf-8')
        (子 / '元.json').write_text(json.dumps({'載入': [], '讀檔': {}, '版': 版['基'], '匯入': str(p), '說明': 說}, ensure_ascii=False), encoding='utf-8')
        print(f'  匯入 {p.name}：{n} 題 → {夾.name}（{說}）')
        總 += n
    print(f'匯入共 {總} 題')
    return 0

def 列快取(a):
    for p in sorted((快取 / '跑').glob('*')):
        if not (p / '版.json').exists():
            continue
        v = json.loads((p / '版.json').read_text(encoding='utf-8'))
        子 = [x.name for x in p.iterdir() if x.is_dir()]
        n = sum((sum((1 for _ in open(x / '題.jsonl', encoding='utf-8'))) for x in p.iterdir() if (x / '題.jsonl').exists()))
        print(f"{p.name}  {v.get('名')}  題 {n}  子跑 {len(子)}  開關 {v.get('開關')}")
    return 0

def main(a):
    if not a:
        print(__doc__)
        return 0
    c, a = (a[0], a[1:])
    if c == '_臂':
        return _臂主(a)
    if c == '跑':
        摘 = 看或跑(a, True)
        return 1 if 摘.get('新錯') else 0
    if c == '看':
        摘 = 看或跑(a, False)
        print(json.dumps({k: v for k, v in 摘.items() if k != '註'}, ensure_ascii=False))
        return 0
    if c == '建':
        return 建(a)
    if c == '速度':
        return 速度(a)
    if c == '快取':
        return 列快取(a)
    if c == '匯入':
        return 匯入(a)
    print(__doc__)
    return 2
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
