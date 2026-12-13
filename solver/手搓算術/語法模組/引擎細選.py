# -*- coding: utf-8 -*-
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROLES = ('開發半', '外池')
SCHEMA = '引擎覆蓋-v1'
FAMILY_FILE = re.compile('英文樣板_A1[^/]+\\.py\\Z')
_切詞 = re.compile('\\w+')
_字面詞組 = re.compile('[A-Za-z]+(?:\\\\s\\+[A-Za-z]+)*\\Z')

class 覆蓋:

    def __init__(self, root=HERE):
        self.root = os.path.normcase(str(root.resolve())) + os.sep
        self.paths = {}
        self.函式 = set()
        self.試族 = {}
        self.入口 = {}
        self.前鉤 = None
        self.題 = ''

    def _追(self, frame, event, arg):
        if event not in ('call', 'return'):
            return
        code = frame.f_code
        path = code.co_filename
        if path not in self.paths:
            name = os.path.normcase(os.path.abspath(path))
            self.paths[path] = name[len(self.root):].replace(os.sep, '/') if name.startswith(self.root) else ''
        rel = self.paths[path]
        if not rel:
            return
        key = path.replace('\\', '/')[len(self.root):]
        if event == 'call':
            self.函式.add(f'{rel}:{code.co_qualname}')
            if code.co_name == '試' and FAMILY_FILE.fullmatch(key):
                self.入口[rel] = self.入口.get(rel, True) and frame.f_locals.get('q') == self.題
        elif code.co_name == '試' and FAMILY_FILE.fullmatch(key) and isinstance(arg, tuple) and arg:
            if isinstance(arg[0], str):
                self.試族.setdefault(rel, set()).add(arg[0])

    def __enter__(self):
        self.前鉤 = sys.getprofile()
        sys.setprofile(self._追)
        return self

    def __exit__(self, *_):
        sys.setprofile(self.前鉤)

    def 收(self):
        return {'函式': sorted(self.函式), '族': {k: sorted(v) for k, v in sorted(self.試族.items())}, '入口原題': self.入口}

def _ast(node):
    return ast.dump(node, include_attributes=False)

def _名(node, name):
    return isinstance(node, ast.Name) and node.id == name

def _族表(tree):
    assignments = [n for n in tree.body if isinstance(n, ast.Assign) and len(n.targets) == 1 and _名(n.targets[0], '族們')]
    if len(assignments) != 1 or not isinstance(assignments[0].value, ast.Tuple):
        raise ValueError('族們必須是單一常值 tuple')
    node = assignments[0]
    names = {}
    for row in node.value.elts:
        if not isinstance(row, ast.Tuple) or len(row.elts) != 2:
            raise ValueError('格式不明的族')
        label, fn = row.elts
        if not isinstance(label, ast.Constant) or not isinstance(label.value, str) or (not isinstance(fn, ast.Name)):
            raise ValueError('格式不明的族名或入口')
        if label.value in names or fn.id in names.values():
            raise ValueError('族有重名或共用入口')
        names[label.value] = fn.id
    return (node, names)

def _守門(fn):
    if fn.decorator_list or _ast(fn.args) != _ast(ast.parse('def f(q): pass').body[0].args):
        raise ValueError('族有裝飾器或參數不是單一題文')
    body = fn.body[1:] if ast.get_docstring(fn) is not None else fn.body
    gate = body[0]
    if not isinstance(gate, ast.If) or gate.orelse or [_ast(n) for n in gate.body] != [_ast(ast.parse('return None').body[0])] or (not isinstance(gate.test, ast.UnaryOp)) or (not isinstance(gate.test.op, ast.Not)):
        raise ValueError('族的首個動作不是不命中即回 None')
    call = gate.test.operand
    if not isinstance(call, ast.Call) or _ast(call.func) != _ast(ast.parse('re.search', mode='eval').body) or call.keywords or (len(call.args) not in (2, 3)) or (not isinstance(call.args[0], ast.Constant)) or (not isinstance(call.args[0].value, str)) or (not _名(call.args[1], 'q')):
        raise ValueError('句型不是對原題使用常值 re.search')
    flag = 0
    if len(call.args) == 3:
        if _ast(call.args[2]) not in {_ast(ast.parse(k, mode='eval').body) for k in ('re.I', 're.IGNORECASE')}:
            raise ValueError('遇到未支援的正規式旗標')
        flag = re.I
    return (body, re.compile(call.args[0].value, flag))

def _純新增(body):
    pure_calls = {'int', 'len', 'str', 'abs', 're.search', 're.fullmatch', 're.findall'}
    variables = {n.id for statement in body for n in ast.walk(statement) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    globals_ok = {'q', 're', 'int', 'len', 'str', 'abs'}
    allowed = (ast.Return, ast.Assign, ast.If, ast.Constant, ast.Name, ast.Load, ast.Store, ast.BinOp, ast.UnaryOp, ast.Compare, ast.BoolOp, ast.Attribute, ast.Subscript, ast.Tuple, ast.List, ast.Dict, ast.Call, ast.operator, ast.unaryop, ast.boolop, ast.cmpop)
    for statement in body:
        for node in ast.walk(statement):
            if not isinstance(node, allowed):
                raise ValueError('新增族不是只做本地運算的葉節點')
            if isinstance(node, ast.Assign) and any((not isinstance(n, ast.Name) for n in node.targets)):
                raise ValueError('新增族寫入了本地變數以外的位置')
            if isinstance(node, ast.Call) and ast.unparse(node.func) not in pure_calls:
                raise ValueError('新增族呼叫了未驗證的函式')
            if isinstance(node, ast.Name) and node.id not in variables | globals_ok:
                raise ValueError('新增族讀取未驗證的全域值')
            if isinstance(node, ast.Attribute) and (not _名(node.value, 're')):
                raise ValueError('新增族讀取未驗證的物件屬性')

def _直傳題文(tree):
    trials = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '試']
    loads = [n for n in ast.walk(tree) if _名(n, '族們') and isinstance(n.ctx, ast.Load)]
    if len(trials) != 1 or len(loads) != 1:
        raise ValueError('族表有未確認的共用讀取')
    trial, = trials
    loops = [n for n in trial.body if isinstance(n, ast.For) and n.iter is loads[0]]
    if len(loops) != 1:
        raise ValueError('族表不是由樣板入口直接迭代')
    loop, = loops
    if not isinstance(loop.target, ast.Tuple) or len(loop.target.elts) != 2 or (not all((isinstance(n, ast.Name) for n in loop.target.elts))):
        raise ValueError('族表迴圈沒有明示族名和函式')
    binder = loop.target.elts[1]
    family = binder.id
    names = {'q', family}
    if family == 'q' or trial.decorator_list or _ast(trial.args) != _ast(ast.parse('def f(q): pass').body[0].args):
        raise ValueError('樣板入口不是單一原題參數')
    direct_calls = {n.func for stmt in loop.body for n in ast.walk(stmt) if isinstance(n, ast.Call) and _名(n.func, family) and (not n.keywords) and (len(n.args) == 1) and _名(n.args[0], 'q')}
    if not direct_calls:
        raise ValueError('沒有確認族函式收到原題')
    for stmt in trial.body:
        for n in ast.walk(stmt):
            if isinstance(n, ast.Name) and n.id in names and (n is not binder):
                if not isinstance(n.ctx, ast.Load) or (n.id == family and n not in direct_calls):
                    raise ValueError('樣板入口會改寫題文或替換族呼叫')
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Match, ast.Global, ast.Nonlocal)) or (isinstance(n, ast.ExceptHandler) and n.name in names) or (isinstance(n, ast.alias) and (n.asname or n.name.split('.')[0]) in names):
                raise ValueError('樣板入口有無法確認的題文或族函式綁定')

def _變更(old, new):
    a, b = (ast.parse(old), ast.parse(new))
    ar, an = _族表(a)
    br, bn = _族表(b)
    if [(k, v) for k, v in bn.items() if k in an] != list(an.items()):
        raise ValueError('移除、改名、改順序或換綁了舊族')
    for tree in (a, b):
        _直傳題文(tree)
    fa = {n.name: n for n in a.body if isinstance(n, ast.FunctionDef) and n.name in an.values()}
    fb = {n.name: n for n in b.body if isinstance(n, ast.FunctionDef) and n.name in bn.values()}
    if set(fa) != set(an.values()) or set(fb) != set(bn.values()):
        raise ValueError('族入口並非同檔明示函式')
    for t, table, fs in ((a, ar, fa), (b, br, fb)):
        removed = {id(table), *(id(n) for n in fs.values())}
        t.body = [n for n in t.body if id(n) not in removed]
    if _ast(a) != _ast(b):
        raise ValueError('共用函式、模組資料或分流改動')
    changed = set()
    triggers = []
    for name, fn in fb.items():
        if name in fa and _ast(fa[name]) == _ast(fn):
            continue
        body, trigger = _守門(fn)
        if name in fa:
            before, previous_gate = _守門(fa[name])
            if [_ast(n) for n in before[1:]] != [_ast(n) for n in body[1:]]:
                raise ValueError('既有族改動了句型門以外的內容')
            changed.add(name)
            triggers.append(previous_gate)
        _純新增(body)
        triggers.append(trigger)
    return (changed, triggers)

def _SHA(raw):
    return hashlib.sha256(raw).hexdigest()

def _寫(out, data):
    path = Path(out)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)

def 詞碼索引(rows):
    index = {}
    for qid, text in rows.items():
        for token in {w.lower() for w in _切詞.findall(text)}:
            index.setdefault(token, []).append(qid)
    return {word: sorted(ids) for word, ids in sorted(index.items())}

def 詞碼指紋(index):
    return _SHA(json.dumps(index, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())

def _必有詞(regex):
    source = regex.pattern.removeprefix('(?i)')
    if not source.startswith('\\b') or not source.endswith('\\b'):
        return None
    source = source[2:-2]
    if source.startswith('(?:') and source.endswith(')'):
        source = source[3:-1]
    elif '|' in source:
        return None
    alternatives = source.split('|')
    if not all((_字面詞組.fullmatch(branch) for branch in alternatives)):
        return None
    return [branch.lower().split('\\s+') for branch in alternatives]

def _新句型命中(gates, rows, index):
    unicode_ids = {qid for qid, text in rows.items() if not text.isascii()}
    hits = set()
    for gate in gates:
        branches = _必有詞(gate)
        if branches is None or index is None:
            candidates = rows.keys()
        else:
            candidates = set(unicode_ids)
            for branch in branches:
                postings = [set(index.get(token, [])) for token in branch]
                candidates.update(set.intersection(*postings))
        hits.update((qid for qid in candidates if gate.search(rows[qid])))
    return hits

def 計畫(baseline, coverage, target, rows, changes, fingerprints):
    raw = Path(baseline).read_bytes()
    old = json.loads(raw)
    trace = json.loads(Path(coverage).read_bytes())
    scopes = dict.fromkeys(ROLES)
    result = {'格式': '引擎影響清單-v1', '模式': '詞碼影子', '基準版': old['版'], '目標版': target, '基準SHA256': _SHA(raw), '影響': scopes, '依據': '', '各類數': {}}
    try:
        if old.get('未補驗') or old.get('版') != trace.get('版') or trace.get('格式') != SCHEMA or (trace.get('快照SHA256') != _SHA(raw)) or (trace.get('快照口徑') != old.get('快照口徑')):
            raise ValueError('覆蓋與完整基準的指紋不符')
        triggers, changed_funcs = ({}, set())
        for rel, (before, after) in changes.items():
            if not FAMILY_FILE.fullmatch(rel) or before is None or after is None:
                raise ValueError(f'不支援自動排除的改動 {rel}')
            changed, gates = _變更(before, after)
            triggers[rel.casefold()] = gates
            changed_funcs.update((f'{rel.casefold()}:{name}' for name in changed))
        for scope in ROLES:
            info = old[scope]
            by_id = trace['尺'][scope]
            ids, grades, report_bits = (info['ids'], info['判'], info['通報位'])
            if len(ids) != len(set(ids)) or len(ids) != len(grades) or len(ids) != len(report_bits):
                raise ValueError(f'{scope} 基準列不完整')
            if set(ids) != by_id.keys() or set(ids) != rows[scope].keys():
                raise ValueError(f'{scope} 題集或覆蓋範圍已換')
            if list((fingerprints[scope][q] for q in ids)) != info['題面指紋']:
                raise ValueError(f'{scope} 題文、標答或來源已換')
            old_hits, rejected, new_hits = (set(), set(), set())
            archived_index = trace.get('詞碼', {}).get(scope)
            if archived_index is not None and 詞碼指紋(archived_index) != trace.get('詞碼SHA256', {}).get(scope):
                raise ValueError(f'{scope} 詞碼索引與題面不符')
            for gates in triggers.values():
                new_hits.update(_新句型命中(gates, rows[scope], archived_index))
            for q, grade, report in zip(ids, grades, report_bits):
                record = by_id[q]
                if not isinstance(record['函式'], list) or not record['函式'] or (not isinstance(record['入口原題'], dict)):
                    raise ValueError(f'{scope} 有缺失的逐題覆蓋')
                if changed_funcs.intersection(record['函式']):
                    old_hits.add(q)
                if grade == '-' or report == '1':
                    rejected.add(q)
                for module, gates in triggers.items():
                    if gates and record['入口原題'].get(module) is False:
                        new_hits.add(q)
            scopes[scope] = sorted(old_hits | rejected | new_hits)
            result['各類數'][scope] = dict(舊函式=len(old_hits), 舊拒通報=len(rejected), 新句型=len(new_hits), 聯集=len(scopes[scope]))
        result['依據'] = '鎖版差異＋完整逐題覆蓋＋詞碼索引前置句型'
    except (ValueError, KeyError, TypeError, SyntaxError, re.error) as exc:
        result['依據'] = f'全量回退：{exc}'
        scopes.update(dict.fromkeys(ROLES))
        result['各類數'] = {}
    return result

def _git(*args):
    return subprocess.check_output(['git', '-c', 'safe.directory=__internal__/Agent共用', '-C', str(HERE), *args])

def 交清單(題集, 題面指紋, baseline, coverage, output):
    target = os.environ.get('鎖版跑', '')
    old = json.loads(Path(baseline).read_bytes())['版']
    if not all((re.fullmatch('[0-9a-f]{40}', x) for x in (old, target))):
        raise SystemExit('自動影響清單只接完整 Git 版號')
    root = Path(_git('rev-parse', '--show-toplevel').decode().strip())
    prefix = HERE.relative_to(root).as_posix() + '/'
    names = _git('diff', '--no-renames', '--name-only', '-z', old, target).decode().strip('\x00').split('\x00')
    changes = {}
    for path in filter(None, names):
        rel = path.removeprefix(prefix) if path.startswith(prefix) else '../' + path
        if FAMILY_FILE.fullmatch(rel):
            try:
                changes[rel] = tuple((_git('show', f'{rev}:{path}').decode('utf-8-sig') for rev in (old, target)))
                continue
            except (subprocess.CalledProcessError, UnicodeError):
                pass
        changes[rel] = (None, None)
    rows, keys = ({}, {})
    for name, scope in (('開發', '開發半'), ('外池', '外池')):
        current = 題集(name)
        rows[scope] = {qid: text for qid, text, _, _ in current}
        keys[scope] = {qid: 題面指紋(text, gold, source) for qid, text, gold, source in current}
        if len(rows[scope]) != len(current):
            changes[f'{scope} 有重複題號'] = (None, None)
    _寫(output, 計畫(baseline, coverage, target, rows, changes, keys))
