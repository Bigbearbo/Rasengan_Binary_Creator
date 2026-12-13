# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import ast
import concurrent.futures as cf
from collections import Counter, OrderedDict
from fractions import Fraction
import json
from pathlib import Path
import random
import re
import sys
import threading
import time
import types
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
WHO = 'Claude子代理（探索模式）'
TAG = 'W70_1000_20261125'
SAMPLE = HERE / f'探索模式_樣本題號_{TAG}.json'
OUT_FORMAL = HERE / f'探索模式_正式_結果_{TAG}.json'
OUT_EXPLORE = HERE / f'探索模式_探索_結果_{TAG}.json'
UNSOLVED = Path('__internal__/視窗AI(APP)用\\TRAIN未解_開發題_W70_20261125.jsonl')
UNSOLVED_ANS = Path('__internal__/視窗AI(APP)用\\TRAIN未解_答案_離線驗收用_W70_20261125.jsonl')
EXCLUDE_FILES = ['讀題_LLM_結果_未解_seed332.json', '讀題_LLM_結果_未解_seed333.json', '讀題_LLM_結果_中央24_v3_B7.json']
SEED = 20261125
N = 1000
GUARDS = {'所求主體與已綁定主體不符', '所求主體不符', '所求主體不明', '活動不一致', '活動不符', '指稱不明', '事件身份不明', '期末觀察時點不明', '比例份基準不明', '假設事件出處不符', '均分出處不符', '均分出處不足', '月份區間出處不足'}
_TLX = threading.local()

def _hits():
    if not hasattr(_TLX, 'hits'):
        _TLX.hits = []
    return _TLX.hits

def _探索_擋(exc):
    if getattr(_TLX, 'on', False):
        _hits().append('程式腦：' + exc.reason)
        return False
    return True

def _探索_出處(why):
    if why and getattr(_TLX, 'on', False):
        _hits().append('程式腦出處：' + re.split('[：:（(]', str(why))[0])
        return None
    return why

class _Patch(ast.NodeTransformer):
    n_raise = 0
    n_prov = 0

    def visit_Raise(self, node):
        self.generic_visit(node)
        e = node.exc
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and (e.func.id == 'Refuse') and e.args and isinstance(e.args[0], ast.Constant) and (e.args[0].value in GUARDS):
            self.n_raise += 1
            test = ast.Call(func=ast.Name('_探索_擋', ast.Load()), args=[e], keywords=[])
            return ast.copy_location(ast.If(test=test, body=[node], orelse=[]), node)
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == 'provenance_check':
            self.n_prov += 1
            return ast.copy_location(ast.Call(func=ast.Name('_探索_出處', ast.Load()), args=[node], keywords=[]), node)
        return node

def install_explore_brain():
    src_path = HERE / '程式腦.py'
    tree = ast.parse(src_path.read_text(encoding='utf-8'), str(src_path))
    p = _Patch()
    tree = ast.fix_missing_locations(p.visit(tree))
    mod = types.ModuleType('程式腦')
    mod.__file__ = str(src_path)
    mod._探索_擋 = _探索_擋
    mod._探索_出處 = _探索_出處
    sys.modules['程式腦'] = mod
    exec(compile(tree, str(src_path), 'exec'), mod.__dict__)
    return (mod, p.n_raise, p.n_prov)

def load_problems():
    rows = [json.loads(x) for x in UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()]
    return {r['id']: r['question'] for r in rows}

def make_sample():
    probs = load_problems()
    used = set()
    for f in EXCLUDE_FILES:
        d = json.loads((HERE / f).read_text(encoding='utf-8'))
        used |= {t['id'] for t in d['題']}
    pool = sorted((k for k in probs if k not in used), key=lambda x: int(x.split('-')[1]))
    ids = random.Random(SEED).sample(pool, N)
    SAMPLE.write_text(json.dumps({'seed': SEED, '排除': EXCLUDE_FILES, '排除題數': len(used), '池': len(pool), '題號': ids}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'池 {len(pool)} 題（排除 {len(used)}），抽 {len(ids)}：前 5 {ids[:5]}')

def sample():
    probs = load_problems()
    ids = json.loads(SAMPLE.read_text(encoding='utf-8'))['題號']
    return [(i, probs[i]) for i in ids]

def run_formal(workers):
    import 讀題_LLM as R
    R.use_prompt('v3')
    R.WHO = WHO
    R.ABLATE = True
    probs = sample()
    done = {}
    if OUT_FORMAL.exists():
        done = {t['id']: t for t in json.loads(OUT_FORMAL.read_text(encoding='utf-8'))['題']}
    todo = [(i, q) for i, q in probs if i not in done]
    print(f'正式：{len(todo)} 題要跑（已有 {len(done)}）', flush=True)
    t0 = time.time()
    lock = threading.Lock()

    def one(pid, q):
        r = R.read_problem(pid, q)
        cost = sum((r[v]['rec']['cost'] or 0 for v in 'AB'))
        rows = {v: r[v]['rows'] for v in 'AB'}
        return {'id': pid, 'q': q, 'final': r['final'], 'cost': cost, 'fresh': not (r['A']['cached'] and r['B']['cached']), 'token入': sum((r[v]['rec']['in'] or 0 for v in 'AB')), 'token出': sum((r[v]['rec']['out'] or 0 for v in 'AB')), 'A': {'status': r['A']['status'], 'value': r['A'].get('value'), '拒答原因': r['A']['拒答原因'], 'lines': r['A'].get('lines'), '守門': [x['守門'] for x in rows['A'] if x.get('守門')]}, 'B': {'status': r['B']['status'], 'value': r['B'].get('value'), '拒答原因': r['B']['拒答原因'], '守門': [x['守門'] for x in rows['B'] if x.get('守門')]}}

    def save():
        lst = sorted(done.values(), key=lambda t: int(t['id'].split('-')[1]))
        OUT_FORMAL.write_text(json.dumps({'模式': '正式（read_problem v3 兩讀一致＋守門全開）', '題': lst}, ensure_ascii=False, indent=1), encoding='utf-8')
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(one, i, q) for i, q in todo]
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                t = f.result()
            except Exception as e:
                print('例外', type(e).__name__, e, flush=True)
                continue
            with lock:
                done[t['id']] = t
            if k % 50 == 0:
                spent = sum((x['cost'] for x in done.values()))
                print(f'  {k}/{len(todo)}  {time.time() - t0:.0f}s  ${spent:.4f}', flush=True)
                save()
    save()
    import 算力帳
    for t in done.values():
        if t.get('fresh') and (not t.get('記帳')):
            算力帳.add({'任務': '探索模式對照（正式讀題）', '執行者': 'DeepSeek', '模型': 'deepseek-v4.1-flash', '美元': t['cost'], '通過': None, '結果': t['final']['status'], '驗證': '程式', '工單': '探索模式', 'token入': t['token入'], 'token出': t['token出'], '題': t['id'], '來源': WHO})
            t['記帳'] = True
    save()
    print(f"正式完成：{len(done)} 題，${sum((x['cost'] for x in done.values())):.4f}，{time.time() - t0:.0f}s")
ROOTS = [('quart', 4), ('quad', 4), ('tetra', 4), ('tri', 3), ('ter', 3), ('twi', 2), ('bi', 2), ('du', 2), ('pent', 5), ('quint', 5), ('hex', 6), ('oct', 8), ('dec', 10), ('cent', 100), ('kilo', 1000), ('milli', Fraction(1, 1000))]
ROOT_WORDS = {'dozen': 12, 'score': 20}
LIMIT = 10 ** 7

def root_guess(w):
    w = (w or '').lower()
    if ' ' in w:
        return None
    if w in ROOT_WORDS:
        return (w, ROOT_WORDS[w])
    for p, n in ROOTS:
        if w.startswith(p) and len(w) >= len(p) + 3:
            return (p, n)
    return None

def build_x(R, sents, lines):
    import 解析
    objs, guards, seen = ([], [], set())
    allow_by = [R.allowed_numbers(s) for s in sents]
    for line in lines:
        m = R.LINE_RE.match(line)
        if not m:
            continue
        n, body = (int(m.group(1)), m.group(2).strip().strip('`'))
        if not 1 <= n <= len(sents):
            continue
        seen.add(n)
        src = sents[n - 1]
        if body.lower().rstrip('.') == 'skip':
            if re.search('\\d', src):
                objs.append(dict(R.unread(src, 'skip 但句中有數', n), _探索='skip含數'))
                guards.append('讀題：skip含數')
            continue
        if not body.endswith('.'):
            body += '.'
        o = 解析.parse_one(f'{body} {解析._quote(src, True)} #{n}')
        if o['概念'] == '未讀' and str(o['參數'][1]).startswith('未讀：格式'):
            guards.append('讀題：格式')
            o['_探索'] = '格式'
        elif o['概念'] != '未讀':
            if R.pure_literal_arith(o):
                guards.append('讀題：純字面運算')
            bad = [x for x in R.literals(o) if x not in allow_by[n - 1]]
            if bad:
                guards.append('讀題：數字無出處')
            elif R.unit_swapped(src, o):
                guards.append('讀題：數字與單位不符')
        else:
            o['_探索'] = 'LLM未讀'
        objs.append(o)
    for n in range(1, len(sents) + 1):
        if n not in seen and re.search('\\d', sents[n - 1]):
            objs.append(dict(R.unread(sents[n - 1], 'LLM 漏寫', n), _探索='漏寫'))
            guards.append('讀題：漏寫')
    return (objs, guards)

def attempts_of(reply):
    lines = [x for x in reply.splitlines() if x.strip()]
    starts = [i for i, x in enumerate(lines) if re.match('^\\s*#\\s*1\\s*[:：]', x) and (i == 0 or not re.match('^\\s*#\\s*1\\s*[:：]', lines[i - 1]))]
    if len(starts) <= 1:
        return [lines]
    blocks = [lines[s:starts[k + 1] if k + 1 < len(starts) else len(lines)] for k, s in enumerate(starts)]
    return blocks[::-1]

def kb_options(B, objs, text):
    conv, cls = B._kb()
    explicit = {B.word(s['參數'][0]) for s in objs if s.get('概念') == '題內單位' and s.get('參數')}
    words = OrderedDict()
    for s in objs:
        if s.get('概念') in ('未讀', '定義'):
            continue
        for w in B._slot_words(s, OrderedDict()):
            words.setdefault(w, s)
    allw = [w for w in words if w]
    per_word = []
    for w in allw:
        if w in explicit:
            continue
        ents = conv.get(w)
        if ents:
            hit = [e for e in ents if B._kb_cue(e, text)]

            def numeric(e):
                cv = e.get('換算', {})
                val, unit = (B.num(str(cv.get('值', ''))), cv.get('單位'))
                return val is not None and val > 0 and isinstance(unit, str) and re.fullmatch('[A-Za-z ]+|個', unit)
            if len(hit) == 1 and numeric(hit[0]):
                continue
            pool = [e for e in hit or ents if numeric(e)] or [e for e in ents if numeric(e)]
            if pool:
                e = pool[0]
                cv = e['換算']
                add = {'概念': '題內單位', '參數': [w, str(cv['值']), cv['單位']], '出處': '知識庫', '原文': None, '句號': None, '_計數物': [x for x in allw if x != w] if cv['單位'] == '個' else []}
                per_word.append([([f"多義取常見義：{w}＝{cv['值']} {cv['單位']}（{e.get('語境')}；線索中 {len(hit)} 義）"], [add])])
            continue
        if B._core_knows(w):
            continue
        rg = root_guess(w)
        if not rg:
            continue
        p, n = rg
        others = [x for x in allw if x != w and x not in explicit]
        opts = [([f'詞根猜數×n：{w}（{p}→{n}）每個＝{n} 個'], [{'概念': '題內單位', '參數': [w, str(n), '個'], '出處': '猜', '原文': None, '句號': None, '_計數物': others}])]
        for u in others[:4]:
            opts.append(([f'詞根猜數換算：{w}（{p}→{n}）＝{n} {u}'], [{'概念': '題內單位', '參數': [w, str(n), u], '出處': '猜', '原文': None, '句號': None}]))
            inv = Fraction(1) / Fraction(n)
            opts.append(([f'詞根猜數÷n：{w}（{p}→{n}）＝1/{n} {u}'], [{'概念': '題內單位', '參數': [w, f'{inv.numerator}/{inv.denominator}' if inv.denominator != 1 else str(inv), u], '出處': '猜', '原文': None, '句號': None}]))
        per_word.append(opts)
    return per_word

def zero_start_adds(objs):
    has_start = set()
    evs = OrderedDict()
    for s in objs:
        c, a = (s.get('概念'), s.get('參數', []))
        if c == '擁有' and len(a) >= 2 and isinstance(a[0], str) and isinstance(a[1], str):
            has_start.add((a[0].lower(), a[1].lower()))
        elif c == '變化' and len(a) >= 2 and isinstance(a[0], str) and isinstance(a[1], str):
            evs.setdefault((a[0], a[1]), None)
        elif c == '移轉' and len(a) >= 3 and isinstance(a[2], str):
            for who in a[:2]:
                if isinstance(who, str) and who not in ('—', '-', '外', 'outside', '?', '？'):
                    evs.setdefault((who, a[2]), None)
    adds, why = ([], [])
    for o, i in evs:
        if (o.lower(), i.lower()) in has_start or o in ('?', '？') or i in ('?', '？'):
            continue
        adds.append({'概念': '擁有', '參數': [o, i, '0', '起'], '出處': '猜', '原文': None, '句號': None})
        why.append(f'起始＝0：{o} 的 {i}')
    return (why, adds)
NEED_RE = re.compile('\\b(required|requires?|(?:needs?|needed|has|have|must) (?:to )?(?:achieve|reach|score|get|earn|save|collect|win|tie|match|equal|beat)|in order to|to (?:tie|reach|match|equal|beat|win|catch up|break even))\\b', re.I)
TIMES_AS_RE = re.compile('\\b(?:\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|twice|thrice|half)(?: times)? as (?:long|many|much|far|big|large|tall|old|fast|high|heavy|often)\\b', re.I)
PLURAL_PEOPLE = {'parents', 'grandparents', 'brothers', 'sisters', 'siblings', 'kids', 'children', 'friends', 'cousins', 'twins', 'sons', 'daughters', 'boys', 'girls', 'uncles', 'aunts', 'neighbors', 'roommates', 'teammates'}
PEOPLE_ITEMS = {'person', 'people', 'member', 'guest', 'kid', 'child', 'student', 'friend', 'player'}
POSITION_RE = re.compile('\\b(beyond|past the|short of)\\b', re.I)

def _concepts_in(x, out):
    if isinstance(x, dict):
        out.append(x)
        for y in x.get('參數', []):
            _concepts_in(y, out)
    elif isinstance(x, list):
        for y in x:
            _concepts_in(y, out)
    return out

def 語意守門(sents, objs):
    hits = []
    live = [o for o in objs if o.get('概念') not in ('未讀',)]
    asks = [o for o in live if o.get('概念') == '問題']
    all_c = [c.get('概念') for o in live for c in _concepts_in(o, [])]
    for a in asks:
        n = a.get('句號')
        src = sents[n - 1] if n and 1 <= n <= len(sents) else ''
        inner = (a.get('參數') or [None])[0]
        if isinstance(inner, dict) and inner.get('概念') == '擁有' and NEED_RE.search(src) and (not any((c in ('目標', '還差') for c in all_c))):
            hits.append('語意：所求是還差（問句問要達到多少，ask 卻是現有量）')
    first_sent = {}
    for o in live:
        a = o.get('參數', [])
        if o.get('概念') == '擁有' and len(a) >= 3 and isinstance(a[0], str) and isinstance(a[1], str):
            key = (a[0].lower(), a[1].lower())
            n = o.get('句號')
            if isinstance(a[2], dict):
                refs = [c for c in _concepts_in(a[2], []) if c.get('概念') == '指代' and [str(x).lower() for x in c.get('參數', [])[:2]] == list(key)]
                src = sents[n - 1] if n and 1 <= n <= len(sents) else ''
                if refs and first_sent.get(key) == n and TIMES_AS_RE.search(src):
                    hits.append('語意：比較寫成同帳新版（times as 比的是另一件事）')
            first_sent.setdefault(key, n)
    for o in live:
        a = o.get('參數', [])
        n = o.get('句號')
        src = sents[n - 1] if n and 1 <= n <= len(sents) else ''
        if o.get('概念') == '擁有' and len(a) >= 3 and isinstance(a[0], str) and (a[0].lower().strip() in PLURAL_PEOPLE) and isinstance(a[1], str) and (a[1].lower() not in PLURAL_PEOPLE | PEOPLE_ITEMS) and any((x.get('概念') == '分配' and x.get('句號') == n for x in live)):
            hits.append('語意：群體各自或合計不明（each 句裡的複數人群）')
        if o.get('概念') == '比較差' and POSITION_RE.search(src):
            hits.append('語意：位置比較（beyond／past／short of）')
    return list(dict.fromkeys(hits))

def reasonable(v):
    try:
        f = Fraction(v)
    except Exception:
        return False
    return 0 <= f <= LIMIT

def explore_one(R, B, pid, q):
    _TLX.on = True
    sents = R.sentences(q)
    rec, cached = R.llm(pid, 'A', sents)
    base = {'id': pid, 'q': q, 'cost': 0.0 if cached else rec.get('cost') or 0, 'fresh': not cached, 'token入': rec.get('in') or 0, 'token出': rec.get('out') or 0}
    if rec['err']:
        return base | {'status': 'refused', 'value': None, '拒答原因': 'LLM 失敗', '猜': [], '守門': []}
    text = ' '.join(sents)
    tries = []
    blocks = attempts_of(rec['reply'])
    for bi, lines in enumerate(blocks):
        objs, rg = build_x(R, sents, lines)
        g0 = [] if bi == 0 else [f'多版取一：用第 {len(blocks) - bi} 版']
        unread = [o for o in objs if o.get('概念') == '未讀']
        kept = [o for o in objs if o.get('概念') != '未讀']
        drop_opts = [([], objs)]
        if unread:
            drop_opts.append(([f"未讀當無關：#{o.get('句號')}（{o.get('_探索') or '未讀'}）" for o in unread], kept))
        for dg, ob in drop_opts:
            kb = kb_options(B, ob, text)
            kb_choices = [([], [])]
            for opts in kb:
                nxt = []
                for g, a in kb_choices:
                    nxt.append((g, a))
                    for og, oa in opts:
                        nxt.append((g + og, a + oa))
                kb_choices = nxt[:24]
            zw, za = zero_start_adds(ob)
            for kg, ka in kb_choices:
                tries.append((g0 + dg + kg, ob + ka, rg, bi))
                if za:
                    tries.append((g0 + dg + kg + zw, ob + ka + za, rg, bi))
    tries.sort(key=lambda t: (len(t[0]), t[3]))
    first_ref = None
    best_nonint = None
    n_tried = 0
    chosen = None
    for g, ob, rg, bi in tries[:60]:
        n_tried += 1
        _TLX.hits = []
        try:
            r = B.solve(ob)
        except Exception as e:
            r = {'status': 'refused', 'value': None, '拒答原因': f'例外：{type(e).__name__}'}
        hits = list(dict.fromkeys(_TLX.hits))
        if r['status'] != 'ok' or not reasonable(r['value']):
            if first_ref is None:
                first_ref = (g, ob, rg, r, hits)
            continue
        if Fraction(r['value']).denominator != 1:
            if best_nonint is None:
                best_nonint = (g, ob, rg, r, hits)
            continue
        chosen = (g, ob, rg, r, hits)
        break
    if chosen is None and best_nonint is not None:
        chosen = best_nonint
    if chosen is None:
        g, ob, rg, r, hits = first_ref or ([], [], [], {'拒答原因': '沒有可試的讀法'}, [])
        return base | {'status': 'refused', 'value': None, '拒答原因': r.get('拒答原因'), '拒答類': r.get('拒答類'), '猜': [], '守門': list(dict.fromkeys(rg + hits)), '試': n_tried, 'lines': safe_render(ob), '教學': r.get('教學'), 'A正式守門前回覆': rec['reply'][:3000]}
    g, ob, rg, r, hits = chosen
    post = []
    try:
        miss = R.unused_literals(sents, [o for o in ob if o.get('原文') or o.get('出處') != '猜'], r['prefix'])
        if miss:
            post.append('答案：有字面數沒用到')
        _TLX.hits = []
        if R.unused_fact(ob, r['value']):
            post.append('答案：有資訊句沒用到')
    except Exception:
        pass
    if Fraction(r['value']).denominator != 1:
        post.append('答案：非整數')
    conv, cls = B._kb()
    virt = []
    for s in ob:
        if s.get('概念') in ('未讀', '定義', '題內單位'):
            continue
        for w in B._slot_words(s, OrderedDict()):
            if w and (not conv.get(w)) and (not B._core_knows(w)) and (cls.get(w) in B.UNIT_CLASSES - {'貨幣單位'}) and (not any((x.get('概念') == '題內單位' and B.word(x['參數'][0]) == w for x in ob))):
                virt.append(f'虛擬概念：{w}')
    guesses = g + list(dict.fromkeys(virt))
    if r.get('知識'):
        guesses += [f'（正式也會用）知識：{x}' for x in r['知識']]
    return base | {'status': 'ok', 'value': r['value'], 'prefix': r.get('prefix'), '猜': guesses, '猜數': len([x for x in guesses if not x.startswith('（正式')]), '守門': list(dict.fromkeys(rg + hits + post)), '試': n_tried, 'lines': safe_render(ob), '變數表': r.get('變數表'), '方程_代號': r.get('方程_代號'), '教學': r.get('教學'), '標註': r.get('標註')}

def safe_render(ob):
    import 解析
    try:
        return 解析.render([{k: v for k, v in o.items() if not k.startswith('_')} for o in ob], '英')
    except Exception:
        return [str(o.get('概念')) + str(o.get('參數')) for o in ob]

def run_explore(workers):
    B, nr, np_ = install_explore_brain()
    import 讀題_LLM as R
    assert R.程式腦 is B
    R.use_prompt('v3')
    R.WHO = WHO
    print(f'探索版程式腦：包了 {nr} 個守門 raise、{np_} 個出處檢查', flush=True)
    probs = sample()
    out = []
    t0 = time.time()
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(explore_one, R, B, i, q): i for i, q in probs}
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                out.append(f.result())
            except Exception as e:
                out.append({'id': futs[f], 'status': 'refused', 'value': None, '拒答原因': f'例外：{type(e).__name__}: {e}', '猜': [], '守門': []})
            if k % 100 == 0:
                print(f'  {k}/{len(probs)}  {time.time() - t0:.0f}s', flush=True)
    out.sort(key=lambda t: int(t['id'].split('-')[1]))
    OUT_EXPLORE.write_text(json.dumps({'模式': '探索（一讀即答、猜＋標記、守門只記錄）', '題': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    fresh = [t for t in out if t.get('fresh')]
    if fresh:
        import 算力帳
        for t in fresh:
            算力帳.add({'任務': '探索模式（讀題A）', '執行者': 'DeepSeek', '模型': 'deepseek-v4.1-flash', '美元': t['cost'], '通過': None, '結果': t['status'], '驗證': '程式', '工單': '探索模式', 'token入': t['token入'], 'token出': t['token出'], '題': t['id'], '來源': WHO})
    print(f"探索完成：{len(out)} 題，ok {sum((t['status'] == 'ok' for t in out))}，新呼叫 {len(fresh)}，{time.time() - t0:.0f}s")

def load_gold():
    out = {}
    for x in UNSOLVED_ANS.read_text(encoding='utf-8').split('\n'):
        if x.strip():
            r = json.loads(x)
            out[r['id']] = str(r.get('answer', r.get('gold', r.get('value'))))
    return out

def judge():
    F = {t['id']: t for t in json.loads(OUT_FORMAL.read_text(encoding='utf-8'))['題']}
    X = {t['id']: t for t in json.loads(OUT_EXPLORE.read_text(encoding='utf-8'))['題']}
    ids = json.loads(SAMPLE.read_text(encoding='utf-8'))['題號']
    assert set(ids) <= set(F) and set(ids) <= set(X), '兩邊都要跑完才讀答案'
    gold = load_gold()

    def j(status, value, g):
        if status != 'ok':
            return '拒'
        try:
            return '對' if Fraction(str(value)) == Fraction(str(g).replace(',', '')) else '錯'
        except Exception:
            return '錯'
    for i in ids:
        g = gold.get(i)
        F[i]['判'] = j(F[i]['final']['status'], F[i]['final'].get('value'), g)
        X[i]['判'] = j(X[i]['status'], X[i].get('value'), g)
        F[i]['gold'] = X[i]['gold'] = g
    jp = HERE / f'探索模式_判分_{TAG}.json'
    jp.write_text(json.dumps({'題': [{'id': i, 'gold': gold.get(i), '正式': F[i]['判'], '正式值': F[i]['final'].get('value'), '正式拒答': F[i]['final'].get('拒答原因'), '探索': X[i]['判'], '探索值': X[i].get('value'), '猜': X[i].get('猜'), '守門': X[i].get('守門'), '探索拒答': X[i].get('拒答原因')} for i in ids]}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('判分寫到', jp.name)
    print('正式', Counter((F[i]['判'] for i in ids)), '探索', Counter((X[i]['判'] for i in ids)))

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('抽樣')
    for c in ('正式', '探索'):
        p = sub.add_parser(c)
        p.add_argument('--workers', type=int, default=4)
    sub.add_parser('判分')
    a = ap.parse_args()
    if a.cmd == '抽樣':
        make_sample()
    elif a.cmd == '正式':
        run_formal(min(a.workers, 4))
    elif a.cmd == '探索':
        run_explore(min(a.workers, 4))
    else:
        judge()
if __name__ == '__main__':
    main()
