# -*- coding: utf-8 -*-
import ast
import collections
import json
import re
import sys
import time
from pathlib import Path
try:
    import re._parser as _P
    import re._constants as _C
except ImportError:
    import sre_parse as _P
    import sre_constants as _C
HERE = Path(__file__).resolve().parent
根 = HERE.parent
if str(根) not in sys.path:
    sys.path.insert(0, str(根))
標頭 = '# ── 觸發詞宣告（分層\\A1觸發抽取.py 自動產生，勿手改；#380 影響索引用，本檔不拿它擋路）──'
標尾 = '# ── 觸發詞宣告完 ──'
沒鑑別 = 0.9

def _參(名, 預=None):
    for i, a in enumerate(sys.argv):
        if a == 名 and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return 預
_庫 = []

def 題庫():
    if not _庫:
        import 引擎
        for 名 in ('開發', '外池', '隨機開發'):
            for 號, q, _, _ in 引擎.題集(名):
                _庫.append((號, q))
    return _庫
_低 = []

def _低庫():
    if not _低:
        _低.extend((q.lower() for _, q in 題庫()))
    return _低
_命 = {}

def 命中(w):
    if w not in _命:
        if ' ' in w or not w.isalpha():
            _命[w] = {i for i, t in enumerate(_低庫()) if w in t}
        else:
            rx = re.compile(f'\\b{re.escape(w)}\\b')
            _命[w] = {i for i, t in enumerate(_低庫()) if rx.search(t)}
    return _命[w]

def 分(集):
    return len(set().union(*(命中(w) for w in 集))) if 集 else 10 ** 9

def 有觸發(集, t):
    return any((w in t if ' ' in w or not w.isalpha() else re.search(f'\\b{re.escape(w)}\\b', t) for w in 集))
_界 = {_C.AT_BOUNDARY, _C.AT_BEGINNING, _C.AT_BEGINNING_STRING, _C.AT_END, _C.AT_END_STRING}
_非字類 = {_C.CATEGORY_SPACE, _C.CATEGORY_NOT_WORD}

def _字(op, av):
    if op is _C.LITERAL:
        return chr(av).lower()
    if op is _C.IN and av and all((o is _C.LITERAL for o, _ in av)):
        cs = {chr(a).lower() for _, a in av}
        if len(cs) == 1:
            return cs.pop()
    return None

def _非字(c):
    return not (c.isalnum() or c == '_')

def _邊(op, av):
    if op is _C.AT:
        return av in _界
    if op is _C.LITERAL:
        return _非字(chr(av))
    if op is _C.IN:
        return bool(av) and all((o is _C.CATEGORY and a in _非字類 or (o is _C.LITERAL and _非字(chr(a))) for o, a in av))
    if op in (_C.MAX_REPEAT, _C.MIN_REPEAT) and av[0] >= 1 and (len(av[2]) == 1):
        return _邊(*list(av[2])[0])
    return False

def _左界(items, i, l):
    if i == 0:
        return l
    op, av = items[i - 1]
    if _邊(op, av):
        return True
    外 = None

    def 外左():
        return _左界(items, i - 1, l)
    if op is _C.SUBPATTERN:
        b = list(av[-1])
        return _左界(b, len(b), 外左())
    if op is _C.BRANCH:
        外 = 外左()
        return all((_左界(list(b), len(list(b)), 外) for b in av[1]))
    if op in (_C.MAX_REPEAT, _C.MIN_REPEAT) and av[0] == 0 and (av[1] == 1):
        外 = 外左()
        b = list(av[2])
        return 外 and _左界(b, len(b), 外)
    return False

def _右界(items, j, r):
    n = len(items)
    if j >= n:
        return r
    op, av = items[j]
    if _邊(op, av):
        return True

    def 外右():
        return _右界(items, j + 1, r)
    if op is _C.SUBPATTERN:
        return _右界(list(av[-1]), 0, 外右())
    if op is _C.BRANCH:
        外 = 外右()
        return all((_右界(list(b), 0, 外) for b in av[1]))
    if op in (_C.MAX_REPEAT, _C.MIN_REPEAT) and av[0] == 0 and (av[1] == 1):
        外 = 外右()
        return 外 and _右界(list(av[2]), 0, 外)
    return False

def _序(items, l, r):
    cands, i, n = ([], 0, len(items))
    while i < n:
        op, av = items[i]
        if _字(op, av) is not None:
            j, s = (i, '')
            while j < n and _字(*items[j]) is not None:
                s += _字(*items[j])
                j += 1
            ll = _左界(items, i, l)
            rr = _右界(items, j, r)
            尾 = None
            if s.isalpha() and ll and (j < n):
                op2, av2 = items[j]
                if op2 in (_C.MAX_REPEAT, _C.MIN_REPEAT) and av2[0] == 0 and (av2[1] == 1) and (len(av2[2]) == 1):
                    c2 = _字(*list(av2[2])[0])
                    if c2 and c2.isalpha() and _右界(items, j + 1, r):
                        尾 = frozenset([s, s + c2])
            if s.strip(' .,?!\'"-'):
                if not s.isalpha():
                    cands.append(frozenset([s]))
                elif ll and rr:
                    cands.append(frozenset([s]))
                elif 尾:
                    cands.append(尾)
            i = j
            continue
        sub = _節(op, av, _左界(items, i, l), _右界(items, i + 1, r))
        if sub:
            cands.append(sub)
        i += 1
    return min(cands, key=分) if cands else None

def _節(op, av, l, r):
    if op is _C.SUBPATTERN:
        return _序(list(av[-1]), l, r)
    if op is _C.BRANCH:
        out = set()
        for b in av[1]:
            x = _序(list(b), l, r)
            if not x:
                return None
            out |= x
        return frozenset(out)
    if op in (_C.MAX_REPEAT, _C.MIN_REPEAT, getattr(_C, 'POSSESSIVE_REPEAT', None)) and av[0] >= 1:
        return _序(list(av[2]), l, r) if av[1] == 1 else _序(list(av[2]), False, False)
    if op is _C.ASSERT:
        return _序(list(av[1]), False, False)
    return None

def 正規必要(pat):
    try:
        tree = _P.parse(pat)
    except Exception:
        return None
    return _序(list(tree), False, False)
_派法 = {'lower', 'strip', 'casefold', 'rstrip', 'lstrip'}
_切句 = {'_句們', '句們', '_句'}

def _常字(n):
    return n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else None

class 抽器:

    def __init__(self, tree):
        self.編 = {}
        self.常 = {}
        for n in tree.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                v = self.字串(n.value)
                if v is not None:
                    self.常[n.targets[0].id] = v
        for n in tree.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Call) and (ast.unparse(n.value.func) == 're.compile') and n.value.args and (self.字串(n.value.args[0]) is not None):
                self.編[n.targets[0].id] = self.字串(n.value.args[0])

    def 字串(self, e):
        if _常字(e) is not None:
            return e.value
        if isinstance(e, ast.Name):
            return getattr(self, '常', {}).get(e.id)
        if isinstance(e, ast.JoinedStr):
            out = ''
            for p in e.values:
                if _常字(p) is not None:
                    out += p.value
                elif isinstance(p, ast.FormattedValue) and p.conversion == -1 and (p.format_spec is None):
                    v = self.字串(p.value)
                    if v is None:
                        return None
                    out += v
                else:
                    return None
            return out
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
            a, b = (self.字串(e.left), self.字串(e.right))
            return a + b if a is not None and b is not None else None
        return None

    def _源(self, e, 派):
        if isinstance(e, ast.Name):
            return e.id in 派
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute):
            if e.func.attr in _派法 and (not e.args):
                return self._源(e.func.value, 派)
            if e.func.attr == 'replace' and len(e.args) == 2 and (_常字(e.args[0]) is not None) and (_常字(e.args[1]) is not None):
                return e.args[0].value.lower() == e.args[1].value.lower() and self._源(e.func.value, 派)
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and (e.func.id in _切句) and (len(e.args) == 1):
            return self._源(e.args[0], 派)
        if isinstance(e, ast.Subscript):
            return self._源(e.value, 派)
        return isinstance(e, (ast.Call, ast.ListComp, ast.JoinedStr, ast.BinOp)) and any((isinstance(n, ast.Name) and n.id in 派 for n in ast.walk(e)))

    def _正(self, c, 派):
        if not isinstance(c, ast.Call):
            return None
        f = ast.unparse(c.func)
        if f in ('re.search', 're.match', 're.fullmatch') and len(c.args) >= 2 and (self.字串(c.args[0]) is not None) and self._源(c.args[1], 派):
            return self.字串(c.args[0])
        if isinstance(c.func, ast.Attribute) and c.func.attr in ('search', 'match', 'fullmatch') and isinstance(c.func.value, ast.Name) and (c.func.value.id in self.編) and (len(c.args) == 1) and self._源(c.args[0], 派):
            return self.編[c.func.value.id]
        return None

    def _必(self, test, 派, 綁):
        out = []
        if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            x = test.operand
            parts = x.values if isinstance(x, ast.BoolOp) and isinstance(x.op, ast.And) else [x]
            for p in parts:
                pat = self._正(p, 派)
                if pat is not None:
                    out.append(('re', pat))
                elif isinstance(p, ast.Name) and p.id in 綁:
                    out.append(('re', 綁[p.id]))
                elif isinstance(p, ast.Compare) and len(p.ops) == 1 and isinstance(p.ops[0], ast.In) and (_常字(p.left) is not None) and self._源(p.comparators[0], 派):
                    out.append(('in', p.left.value.lower()))
        elif isinstance(test, ast.BoolOp) and isinstance(test.op, ast.Or):
            for v in test.values:
                out += self._必(v, 派, 綁)
        elif isinstance(test, ast.BoolOp) and isinstance(test.op, ast.And):
            各 = [self._必(v, 派, 綁) for v in test.values]
            if all(各):
                out.append(('或', [x for 組 in 各 for x in 組[:1]]))
        elif isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Is) and isinstance(test.left, ast.Name) and (test.left.id in 綁) and isinstance(test.comparators[0], ast.Constant) and (test.comparators[0].value is None):
            out.append(('re', 綁[test.left.id]))
        elif isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.NotIn) and (_常字(test.left) is not None) and self._源(test.comparators[0], 派):
            out.append(('in', test.left.value.lower()))
        return out

    def 門(self, fn):
        if fn.args.args == [] or fn.args.vararg:
            return ([], '沒有題目參數')
        派 = {fn.args.args[0].arg}
        綁 = {}
        out = []
        for st in fn.body:
            if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant):
                continue
            if isinstance(st, ast.If) and (not st.orelse) and (len(st.body) == 1) and isinstance(st.body[0], ast.Return) and (st.body[0].value is None or (isinstance(st.body[0].value, ast.Constant) and st.body[0].value.value is None)):
                out += self._必(st.test, 派, 綁)
                continue
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                v = st.targets[0].id
                pat = self._正(st.value, 派)
                派.discard(v)
                綁.pop(v, None)
                if pat is not None:
                    綁[v] = pat
                    continue
                if self._源(st.value, 派):
                    派.add(v)
                    continue
            else:
                for n in ast.walk(st):
                    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                        派.discard(n.id)
                        綁.pop(n.id, None)
            if any((isinstance(n, ast.Return) and n.value is not None and (not (isinstance(n.value, ast.Constant) and n.value.value is None)) for n in ast.walk(st))) or any((isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(st))):
                break
        return (out, '' if out else '頂層沒有對題文的必要門')

def 族函式們(檔):
    tree = ast.parse(Path(檔).read_text(encoding='utf-8-sig'))
    fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    族 = {}
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and (n.targets[0].id == '族們') and isinstance(n.value, ast.Tuple):
            for row in n.value.elts:
                if isinstance(row, ast.Tuple) and len(row.elts) == 2 and (_常字(row.elts[0]) is not None) and isinstance(row.elts[1], ast.Name) and (row.elts[1].id in fns):
                    族.setdefault(row.elts[0].value, fns[row.elts[1].id])
            break
    已宣告 = set()
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and (n.targets[0].id in ('觸發詞', '觸發')) and isinstance(n.value, ast.Dict):
            已宣告 |= {k.value for k in n.value.keys if isinstance(k, ast.Constant)}
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Subscript) and (ast.unparse(n.targets[0].value) in ('觸發詞', '觸發')) and (_常字(n.targets[0].slice) is not None):
            已宣告.add(n.targets[0].slice.value)
    return (tree, 族, 已宣告)

def 抽一族(tree, fn):
    門們, 因 = 抽器(tree).門(fn)
    best, 用 = (None, None)

    def 集(kind, x):
        if kind == 'in':
            return frozenset([x]) if x.strip() else None
        if kind == 're':
            return 正規必要(x)
        各 = [集(*y) for y in x]
        return frozenset().union(*各) if all(各) else None
    for kind, x in 門們:
        s = 集(kind, x)
        if kind == '或':
            x = ' 或 '.join((str(y[1])[:30] for y in x))
        if s and (best is None or 分(s) < 分(best)):
            best, 用 = (s, x)
    if best is None:
        return (None, 因 or '門的正規式抽不到必要字面')
    if 分(best) > 沒鑑別 * len(_低庫()):
        return (None, f'沒鑑別力（{分(best)}/{len(_低庫())} 題命中）')
    return (sorted(best), f'門 {用[:70]}')

def 頻():
    d = json.load(open(HERE / '巧合檢查快取.json', encoding='utf-8'))
    c = collections.Counter()
    for k, v in d.items():
        if isinstance(v, dict) and str(v.get('族', '')).startswith('A1'):
            c[v['族']] += 1
    族計 = collections.Counter()
    for lab, n in c.items():
        m = list(re.finditer('(A1[一二三四五六七八九十]+)[：:]', lab))
        if not m:
            continue
        檔 = m[-1].group(1)
        族 = lab[m[-1].end():].split('·')[0]
        族計[檔, 族] += n
    return 族計

def 檔名(代):
    return 根 / f'英文樣板_{代}.py'

def 目標(前):
    out = []
    for (代, 族), n in 頻().most_common():
        p = 檔名(代)
        if not p.exists():
            continue
        tree, 族們, 已 = 族函式們(p)
        if 族 in 已 or 族 not in 族們:
            continue
        out.append((代, 族, n, tree, 族們[族]))
        if len(out) >= 前:
            break
    return out

def 反證(代, 族, 集, 秒=300):
    import importlib
    M = importlib.import_module(f'英文樣板_{代}')
    f = dict(M.族們)[族]
    改 = getattr(M, '_改寫', None) if 代 == 'A1三十三' and 族 != '說法改寫' else None
    查, 反 = (0, [])
    t0 = time.time()
    for (號, q), t in zip(題庫(), _低庫()):
        if 有觸發(集, t):
            continue
        try:
            q2 = 改(q)[0] if 改 else q
            if 改 and q2 != q and 有觸發(集, q2.lower()):
                反.append((號, '改寫後才含觸發詞'))
                continue
            r = f(q2)
        except Exception:
            r = None
        查 += 1
        if r is not None:
            反.append((號, str(r.get('value') if isinstance(r, dict) else r)[:20]))
        if time.time() - t0 > 秒:
            break
    return (查, 反)

def 抽(前, 驗):
    題庫()
    結果 = []
    for 代, 族, n, tree, fn in 目標(前):
        集, 因 = 抽一族(tree, fn)
        列 = {'檔': 代, '族': 族, '答對題': n, '函式': fn.name, '觸發詞': 集, '因': 因}
        if 集:
            列['命中題'] = 分(frozenset(集))
            if 驗:
                查, 反 = 反證(代, 族, 集)
                應 = sum((1 for t in _低庫() if not 有觸發(集, t)))
                列.update(反證查=查, 反證應=應, 反例=反[:5])
                if 反:
                    列['觸發詞'], 列['因'] = (None, f'反證失敗 {len(反)} 題（{反[:2]}）')
                elif 查 < 應:
                    列['觸發詞'], 列['因'] = (None, f'反證逾時（查 {查}／{應}）')
        結果.append(列)
        print(f"{代}:{族:<10} 答對{n:>3}｜{('；'.join(集) if 列['觸發詞'] else '—')}｜命中 {列.get('命中題', '—')}／{len(_低庫())}｜{列['因']}" + (f"｜反證 {列.get('反證查')} 題 0 反例" if 驗 and 列['觸發詞'] else ''), flush=True)
    return 結果

def 宣告(前):
    結果 = 抽(前, True)
    by = collections.defaultdict(list)
    for x in 結果:
        if x['觸發詞']:
            by[x['檔']].append(x)
    for 代, 們 in by.items():
        print(f'\n### {檔名(代).name}')
        print(標頭)
        print('觸發詞 = {')
        for x in 們:
            print(f"    {x['族']!r}: {{{', '.join((repr(w) for w in x['觸發詞']))}}},")
        print('}')
        print(標尾)
    自 = sum((len(v) for v in by.values()))
    print(f'\n自動宣告 {自} 族／目標 {len(結果)} 族（抽不到或反證失敗 {len(結果) - 自} 族要人看）')
    json.dump(結果, open(HERE / 'A1觸發抽取_結果.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def 查():
    題庫()
    差 = 0
    for p in sorted(根.glob('英文樣板_A1*.py')):
        src = p.read_text(encoding='utf-8-sig')
        if 標頭 not in src:
            continue
        塊 = src.split(標頭, 1)[1].split(標尾, 1)[0]
        宣 = ast.literal_eval(塊.split('=', 1)[1].strip())
        tree, 族們, _ = 族函式們(p)
        for 族, 舊 in 宣.items():
            新, 因 = 抽一族(tree, 族們[族]) if 族 in 族們 else (None, '族不在族們')
            if set(新 or ()) != set(舊):
                差 += 1
                print(f'不一致 {p.name}:{族}  檔裡 {sorted(舊)}  重抽 {新}（{因}）')
    print(f'查完：不一致 {差} 族')
    return 差
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    前 = int(_參('--前', '20'))
    if cmd == '頻':
        for (代, 族), n in 頻().most_common(前):
            print(n, 代, 族)
    elif cmd == '抽':
        抽(前, '--驗' in sys.argv)
    elif cmd == '宣告':
        宣告(前)
    elif cmd == '查':
        sys.exit(1 if 查() else 0)
    else:
        print(__doc__)
