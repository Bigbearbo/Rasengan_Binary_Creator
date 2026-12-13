# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import concurrent.futures as cf
from collections import Counter, OrderedDict
from fractions import Fraction
import json
from pathlib import Path
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 探索模式 as X
WHO = 'Claude子代理（探索全量）'
TAG = 'W70全量_20261125'
OUT = {k: HERE / f'探索模式全量_{k}_{TAG}.json' for k in ('正式', '探索', '規則樹', '判分')}
W92 = HERE / '探索模式全量_W92已答題號_20261125.json'
CACHED_IDS = HERE / f'探索模式全量_快取題號_{TAG}.json'
CFG = {'版': 'v3', '題號': None}

def set_version(ver, ids_file=None, zero_off=False):
    global TAG
    CFG['版'] = ver
    if ids_file:
        d = json.loads(Path(ids_file).read_text(encoding='utf-8'))
        CFG['題號'] = set(d['前1000新題_題號'] if isinstance(d, dict) else d)
    if zero_off:
        X.zero_start_adds = lambda objs: ([], [])
    if ver != 'v3' or zero_off:
        TAG = f"W70前1000_{ver}{('_無起始0' if zero_off else '')}_20261125"
        for k in ('正式', '探索', '判分'):
            OUT[k] = HERE / f'探索模式全量_{k}_{TAG}.json'

def all_problems():
    rows = [json.loads(x) for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()]
    return [(r['id'], r['question']) for r in rows if CFG['題號'] is None or r['id'] in CFG['題號']]

def nid(i):
    return int(i.split('-')[1])

def kb_options_no_polysemy(B, objs, text):
    out = []
    for opts in X._orig_kb_options(B, objs, text):
        keep = [o for o in opts if not any((g.startswith('多義取常見義') for g in o[0]))]
        if keep:
            out.append(keep)
    return out
X._orig_kb_options = X.kb_options
X.kb_options = kb_options_no_polysemy

def explore_solve(R, B, sents, blocks, n_blocks):
    text = ' '.join(sents)
    tries = []
    for objs, rg, bi in blocks:
        g0 = [] if bi == 0 else [f'多版取一：用第 {n_blocks - bi} 版']
        unread = [o for o in objs if o.get('概念') == '未讀']
        kept = [o for o in objs if o.get('概念') != '未讀']
        drop_opts = [([], objs)]
        if unread:
            drop_opts.append(([f"未讀當無關：#{o.get('句號')}（{o.get('_探索') or '未讀'}）" for o in unread], kept))
        for dg, ob in drop_opts:
            kb = X.kb_options(B, ob, text)
            kb_choices = [([], [])]
            for opts in kb:
                nxt = []
                for g, a in kb_choices:
                    nxt.append((g, a))
                    for og, oa in opts:
                        nxt.append((g + og, a + oa))
                kb_choices = nxt[:24]
            zw, za = X.zero_start_adds(ob)
            for kg, ka in kb_choices:
                tries.append((g0 + dg + kg, ob + ka, rg, bi))
                if za:
                    tries.append((g0 + dg + kg + zw, ob + ka + za, rg, bi))
    tries.sort(key=lambda t: (len(t[0]), t[3]))
    first_ref = best_nonint = chosen = None
    n_tried = 0
    for g, ob, rg, bi in tries[:60]:
        n_tried += 1
        X._TLX.hits = []
        try:
            r = B.solve(ob)
        except Exception as e:
            r = {'status': 'refused', 'value': None, '拒答原因': f'例外：{type(e).__name__}'}
        hits = list(dict.fromkeys(X._TLX.hits))
        if r['status'] != 'ok' or not X.reasonable(r['value']):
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
        return {'status': 'refused', 'value': None, '拒答原因': r.get('拒答原因'), '拒答類': r.get('拒答類'), '猜': [], '守門': list(dict.fromkeys(rg + hits)), '試': n_tried, 'lines': X.safe_render(ob)}
    g, ob, rg, r, hits = chosen
    post = []
    try:
        miss = R.unused_literals(sents, [o for o in ob if o.get('原文') or o.get('出處') != '猜'], r['prefix'])
        if miss:
            post.append('答案：有字面數沒用到')
        X._TLX.hits = []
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
    return {'status': 'ok', 'value': r['value'], 'prefix': r.get('prefix'), '猜': guesses, '猜數': len([x for x in guesses if not x.startswith('（正式')]), '守門': list(dict.fromkeys(rg + hits + post)), '試': n_tried, 'lines': X.safe_render(ob), '變數表': r.get('變數表'), '教學': r.get('教學')}

def explore_llm(R, B, pid, q, only_cache):
    X._TLX.on = True
    sents = R.sentences(q)
    key = f"{pid}|A|{R.PROMPT_HASH['A']}"
    if only_cache and (not R.cache_get(key)):
        return None
    rec, cached = R.llm(pid, 'A', sents)
    base = {'id': pid, 'cost': 0.0 if cached else rec.get('cost') or 0, 'fresh': not cached, 'token入': rec.get('in') or 0, 'token出': rec.get('out') or 0}
    if rec['err']:
        return base | {'status': 'refused', 'value': None, '拒答原因': 'LLM 失敗', '猜': [], '守門': []}
    blocks = X.attempts_of(rec['reply'])
    bl = []
    for bi, lines in enumerate(blocks):
        objs, rg = X.build_x(R, sents, lines)
        bl.append((objs, rg, bi))
    return base | explore_solve(R, B, sents, bl, len(blocks))

def run_tree(workers):
    B, nr, np_ = X.install_explore_brain()
    import 讀題_LLM as R
    assert R.程式腦 is B
    sys.path.insert(0, '__internal__/規則樹')
    import 資訊句輸出 as T
    assert T.B is B
    P = T.P
    tree = T.E.default_tree()
    probs = all_problems()
    print(f'規則樹：{len(probs)} 題；探索版程式腦包了 {nr} 個守門、{np_} 個出處檢查', flush=True)
    out = []
    t0 = time.time()

    def one(pid, q):
        X._TLX.on = False
        X._TLX.hits = []
        try:
            f = T.solve(q, tree)
            formal = {'status': 'ok' if f.get('value') is not None and (not f.get('拒答')) else 'refused', 'value': f.get('value'), '拒答原因': f.get('拒答')}
        except Exception as e:
            formal = {'status': 'refused', 'value': None, '拒答原因': f'例外：{type(e).__name__} {e}'}
        X._TLX.on = True
        try:
            r = T.read(q, tree)
        except Exception as e:
            return {'id': pid, '正式': formal, 'status': 'refused', 'value': None, '拒答原因': f'讀題例外：{e}', '猜': [], '守門': []}
        if r['拒答']:
            return {'id': pid, '正式': formal, 'status': 'refused', 'value': None, '拒答原因': '讀題：' + r['拒答'], '猜': [], '守門': [], '讀懂': r['讀懂'], '子句': r['子句']}
        rg = []
        if T.unread_guard(r['資訊句']):
            rg.append('規則樹：未讀句帶數量')
        objs = P.parse(P.render([{k: v for k, v in s.items() if not k.startswith('_')} for s in T.lower(r['資訊句'])], '英'))
        for o in objs:
            if o.get('概念') == '未讀':
                if str(o['參數'][1]).startswith('未讀：格式'):
                    rg.append('讀題：格式')
                o.setdefault('_探索', '規則樹未讀')
        sents = R.sentences(q)
        res = explore_solve(R, B, sents, [(objs, rg, 0)], 1)
        return {'id': pid, '正式': formal, '讀懂': r['讀懂'], '子句': r['子句']} | res
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(one, i, q): i for i, q in probs}
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                out.append(f.result())
            except Exception as e:
                out.append({'id': futs[f], '正式': {'status': 'refused'}, 'status': 'refused', 'value': None, '拒答原因': f'例外：{type(e).__name__}: {e}', '猜': [], '守門': []})
            if k % 500 == 0:
                print(f'  {k}/{len(probs)}  {time.time() - t0:.0f}s', flush=True)
    out.sort(key=lambda t: nid(t['id']))
    OUT['規則樹'].write_text(json.dumps({'模式': '規則樹讀題（資訊句輸出.py，無 LLM）→ 正式 solve／探索放寬', '題': out}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(f"規則樹完成：正式 ok {sum((t['正式']['status'] == 'ok' for t in out))}，探索 ok {sum((t['status'] == 'ok' for t in out))}，{time.time() - t0:.0f}s")

class _ParallelDS:

    def __init__(self, ds):
        self.ds = ds
        self.tl = threading.local()
        self.write_lock = threading.Lock()
        self._chat_impl = self._make_impl()

    def _make_impl(self):
        ds, me = (self.ds, self)
        orig_open = open

        def chat(messages, model='flash', max_tokens=4096, who='?', reasoning=None):
            c = ds.conf()
            d, m = ds.spent()
            if d >= c['每日上限美元']:
                raise RuntimeError(f"DeepSeek 今天已花 ${d:.3f}，到每日上限 ${c['每日上限美元']}")
            if m >= c['每月上限美元']:
                raise RuntimeError(f"DeepSeek 本月已花 ${m:.3f}，到每月上限 ${c['每月上限美元']}")
            tier = model if model in c['模型'] else 'flash'
            mid = c['模型'][tier]
            pin, pout = c['單價上限每百萬'][tier]
            body = {'model': mid, 'messages': messages, 'max_tokens': min(int(max_tokens), c['單次輸出上限']), 'usage': {'include': True}, 'provider': {'data_collection': 'deny', 'sort': 'price', 'allow_fallbacks': True, 'max_price': {'prompt': pin, 'completion': pout}}}
            if reasoning:
                body['reasoning'] = reasoning
            key = ds._key()
            t0 = time.time()
            r = ds._req('chat/completions', key, body)
            u = r.get('usage') or {}
            cost = float(u.get('cost') or 0)
            est = None
            if not cost and (u.get('prompt_tokens') or u.get('completion_tokens')):
                est = ds.estimate(r.get('model') or mid, u.get('prompt_tokens') or 0, u.get('completion_tokens') or 0, key)
                cost = est or 0.0
            ch = (r.get('choices') or [{}])[0]
            text = (ch.get('message') or {}).get('content') or ''
            rec = {'t': time.strftime('%Y-%m-%d %H:%M:%S'), 'who': who, 'model': r.get('model'), 'requested': mid, 'fallback': not str(r.get('model') or '').startswith(mid), 'provider': r.get('provider'), 'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens'), 'cost': cost, 'sec': round(time.time() - t0, 1), 'finish': ch.get('finish_reason'), 'cached': (u.get('prompt_tokens_details') or {}).get('cached_tokens')}
            if est is not None:
                rec['cost_estimated'] = True
            me.tl.last = rec
            with me.write_lock:
                with orig_open(ds.LEDGER, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            if not text.strip():
                raise RuntimeError(f"DeepSeek 回了空白（{rec['provider']}，finish={ch.get('finish_reason')}）")
            return (text.strip(), cost, r.get('model'))
        return chat

class _NoLock:

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

def parallel_ds(R):
    shim = _ParallelDS(R.ds)
    real = shim._chat_impl

    class _Mod:
        pass
    m = _Mod()

    class _C:

        @property
        def last(self):
            return getattr(shim.tl, 'last', {})

        def __call__(self, *a, **k):
            return real(*a, **k)
    m.chat = _C()
    R.ds = m
    R._ds_lock = _NoLock()

def run_formal(workers, only_cache, cap):
    import 讀題_LLM as R
    parallel_ds(R)
    R.use_prompt(CFG['版'])
    R.WHO = WHO
    R.ABLATE = True
    probs = all_problems()
    done = {}
    if OUT['正式'].exists():
        done = {t['id']: t for t in json.loads(OUT['正式'].read_text(encoding='utf-8'))['題']}

    def cached(pid):
        return all((R.cache_get(f'{pid}|{v}|{R.PROMPT_HASH[v]}') for v in 'AB'))
    todo = [(i, q) for i, q in probs if i not in done and (not only_cache or cached(i))]
    todo.sort(key=lambda t: (not cached(t[0]), nid(t[0])))
    print(f'正式：{len(todo)} 題要跑（已有 {len(done)}；只快取={only_cache}）', flush=True)
    t0 = time.time()
    lock = threading.Lock()
    stop = threading.Event()
    spent = [sum((t.get('cost', 0) for t in done.values() if t.get('fresh')))]

    def one(pid, q):
        if stop.is_set():
            return None
        r = R.read_problem(pid, q)
        cost = sum((r[v]['rec']['cost'] or 0 for v in 'AB'))
        return {'id': pid, 'final': r['final'], 'cost': cost, 'fresh': not (r['A']['cached'] and r['B']['cached']), 'token入': sum((r[v]['rec']['in'] or 0 for v in 'AB')), 'token出': sum((r[v]['rec']['out'] or 0 for v in 'AB')), 'A': {'status': r['A']['status'], 'value': r['A'].get('value'), '拒答原因': r['A']['拒答原因']}, 'B': {'status': r['B']['status'], 'value': r['B'].get('value'), '拒答原因': r['B']['拒答原因']}}

    def save():
        lst = sorted(done.values(), key=lambda t: nid(t['id']))
        OUT['正式'].write_text(json.dumps({'模式': '正式（read_problem v3 兩讀一致＋守門全開）', '題': lst}, ensure_ascii=False, indent=1), encoding='utf-8')
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(one, i, q) for i, q in todo]
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                t = f.result()
            except Exception as e:
                print('例外', type(e).__name__, e, flush=True)
                continue
            if t is None:
                continue
            with lock:
                done[t['id']] = t
                if t['fresh']:
                    spent[0] += t['cost']
                    if spent[0] >= cap and (not stop.is_set()):
                        print(f'  花費 ${spent[0]:.4f} 到上限 ${cap}，停止送新題', flush=True)
                        stop.set()
                if t['fresh'] and t['final'].get('拒答原因') and ('上限' in str(t['final']['拒答原因'])):
                    stop.set()
            if k % 200 == 0:
                print(f'  {k}/{len(todo)}  {time.time() - t0:.0f}s  本輪新花 ${spent[0]:.4f}', flush=True)
                save()
    save()
    import 算力帳
    n = 0
    for t in done.values():
        if t.get('fresh') and (not t.get('記帳')):
            算力帳.add({'任務': '探索模式全量（正式讀題 A＋B）', '執行者': 'DeepSeek', '模型': 'deepseek-v4.1-flash', '美元': t['cost'], '通過': None, '結果': t['final']['status'], '驗證': '程式', '工單': '探索模式全量', 'token入': t['token入'], 'token出': t['token出'], '題': t['id'], '來源': WHO})
            t['記帳'] = True
            n += 1
    save()
    print(f'正式完成：{len(done)} 題，本輪新花 ${spent[0]:.4f}，記帳 {n} 筆，{time.time() - t0:.0f}s')

def run_explore(workers, only_cache):
    B, nr, np_ = X.install_explore_brain()
    import 讀題_LLM as R
    assert R.程式腦 is B
    R.use_prompt(CFG['版'])
    R.WHO = WHO
    probs = all_problems()
    out = []
    t0 = time.time()
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(explore_llm, R, B, i, q, only_cache): i for i, q in probs}
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                t = f.result()
            except Exception as e:
                t = {'id': futs[f], 'status': 'refused', 'value': None, '拒答原因': f'例外：{type(e).__name__}: {e}', '猜': [], '守門': []}
            if t is not None:
                out.append(t)
            if k % 500 == 0:
                print(f'  {k}/{len(probs)}  {time.time() - t0:.0f}s', flush=True)
    out.sort(key=lambda t: nid(t['id']))
    OUT['探索'].write_text(json.dumps({'模式': '探索（一讀即答、猜＋標記、守門只記錄；多義取常見義關掉）', '題': out}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    fresh = [t for t in out if t.get('fresh')]
    if fresh:
        import 算力帳
        for t in fresh:
            算力帳.add({'任務': '探索模式全量（讀題A）', '執行者': 'DeepSeek', '模型': 'deepseek-v4.1-flash', '美元': t['cost'], '通過': None, '結果': t['status'], '驗證': '程式', '工單': '探索模式全量', 'token入': t['token入'], 'token出': t['token出'], '題': t['id'], '來源': WHO})
    print(f"探索完成：{len(out)} 題，ok {sum((t['status'] == 'ok' for t in out))}，新呼叫 {len(fresh)}，{time.time() - t0:.0f}s")

def blocks_of(lines):
    out = set()
    for ln in lines or []:
        m = re.match('\\s*([a-z_]+)\\((?:([a-z_]+)\\()?', str(ln))
        if not m:
            continue
        out.add('ask:' + (m.group(2) or '?') if m.group(1) == 'ask' else m.group(1))
    return out

def guess_kind(g):
    return re.split('[：:]', g)[0]

def judge():
    F = {t['id']: t for t in json.loads(OUT['正式'].read_text(encoding='utf-8'))['題']}
    Xp = {t['id']: t for t in json.loads(OUT['探索'].read_text(encoding='utf-8'))['題']}
    T = {t['id']: t for t in json.loads(OUT['規則樹'].read_text(encoding='utf-8'))['題']}
    ids = [i for i, _ in all_problems()]
    missing = {'正式': len(set(ids) - set(F)), '探索': len(set(ids) - set(Xp)), '規則樹': len(set(ids) - set(T))}
    print('缺題（沒跑到）', missing)
    gold = X.load_gold()

    def j(status, value, g):
        if status != 'ok':
            return '拒'
        try:
            return '對' if Fraction(str(value)) == Fraction(str(g).replace(',', '')) else '錯'
        except Exception:
            return '錯'
    rows = []
    for i in ids:
        f, x, t = (F.get(i), Xp.get(i), T.get(i))
        g = gold.get(i)
        jf = j(f['final']['status'], f['final'].get('value'), g) if f else '未跑'
        jx = j(x['status'], x.get('value'), g) if x else '未跑'
        jm = jx if x and x['status'] == 'ok' and (not x.get('守門')) else '拒' if x else '未跑'
        jtf = j(t['正式']['status'], t['正式'].get('value'), g)
        jtx = j(t['status'], t.get('value'), g)
        jtm = jtx if t['status'] == 'ok' and (not t.get('守門')) else '拒'
        rows.append({'id': i, 'gold': g, '正式': jf, '中間': jm, '探索': jx, '探索值': x.get('value') if x else None, '猜': (x or {}).get('猜', []), '猜數': (x or {}).get('猜數', 0), '守門': (x or {}).get('守門', []), '積木': sorted(blocks_of((x or {}).get('lines'))), '探索拒答': (x or {}).get('拒答原因'), '正式拒答': f['final'].get('拒答原因') if f else None, '規則樹正式': jtf, '規則樹中間': jtm, '規則樹探索': jtx, '規則樹值': t.get('value'), '規則樹猜': t.get('猜'), '規則樹守門': t.get('守門')})
    OUT['判分'].write_text(json.dumps({'缺題': missing, '題': rows}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    R = {r['id']: r for r in rows}
    S = {}

    def tier(sub, key):
        c = Counter((R[i][key] for i in sub))
        return {k: c.get(k, 0) for k in ('對', '錯', '拒', '未跑')}
    allids = ids
    cached = json.loads(CACHED_IDS.read_text()) if CACHED_IDS.exists() else []
    S['全量'] = {k: tier(allids, k) for k in ('正式', '中間', '探索', '規則樹正式', '規則樹中間', '規則樹探索')}
    S['快取重算_1121'] = {k: tier(cached, k) for k in ('正式', '中間', '探索')}
    cset = set(cached)
    new = sorted((i for i in allids if i in F and i in Xp and (i not in cset)), key=nid)[:1000]
    S['前1000新題'] = {k: tier(new, k) for k in ('正式', '中間', '探索')}
    S['前1000新題_題號'] = new
    nset = set(new)
    S['前1000_正式拒答原因'] = Counter((re.split('[：:（(「]', re.sub('^(兩次都拒|讀題[AB])：', '', str(R[i]['正式拒答'])))[0][:24] for i in new if R[i]['正式'] == '拒')).most_common(10)
    S['前1000_探索拒答原因'] = Counter((re.split('[：:（(「]', str(R[i]['探索拒答']))[0][:24] for i in new if R[i]['探索'] == '拒')).most_common(10)
    S['前1000_探索錯_積木'] = Counter((b for i in new if R[i]['探索'] == '錯' for b in R[i]['積木'])).most_common(10)
    S['前1000_探索錯_積木組合'] = Counter(('+'.join(R[i]['積木']) for i in new if R[i]['探索'] == '錯')).most_common(10)
    S['前1000_探索錯_守門'] = Counter((g for i in new if R[i]['探索'] == '錯' for g in R[i]['守門'])).most_common(10)
    S['前1000_探索錯_猜法'] = Counter((guess_kind(g) for i in new if R[i]['探索'] == '錯' for g in R[i]['猜'] if not g.startswith('（正式'))).most_common(10)
    S['前1000_探索拒_積木'] = Counter((b for i in new if R[i]['探索'] == '拒' for b in blocks_of(Xp[i].get('lines')))).most_common(10)
    S['前1000_中間錯'] = [i for i in new if R[i]['中間'] == '錯']
    S['前1000_正式錯'] = [i for i in new if R[i]['正式'] == '錯']
    smp = json.loads(X.SAMPLE.read_text(encoding='utf-8'))['題號'] if X.SAMPLE.exists() else []
    S['上一輪1000題樣本'] = {k: tier(smp, k) for k in ('正式', '中間', '探索')}
    ans = [r for r in rows if r['探索'] in ('對', '錯') and (not new or r['id'] in nset or r['id'] in cset)]

    def ratio(key_fn):
        c = {}
        for r in ans:
            for k in key_fn(r):
                c.setdefault(k, Counter())[r['探索']] += 1
        return {k: [v['對'], v['錯'], round(v['對'] / (v['對'] + v['錯']), 3)] for k, v in sorted(c.items(), key=lambda kv: -(kv[1]['對'] + kv[1]['錯']))}
    S['依守門數'] = ratio(lambda r: [min(len(r['守門']), 3)])
    S['依猜數'] = ratio(lambda r: [min(r['猜數'], 3)])
    S['猜法'] = ratio(lambda r: {guess_kind(g) for g in r['猜'] if not g.startswith('（正式')})
    S['守門'] = ratio(lambda r: set(r['守門']))
    S['積木'] = ratio(lambda r: r['積木'])
    S['答錯_積木'] = Counter((b for r in ans if r['探索'] == '錯' for b in r['積木'])).most_common(15)
    S['答錯_猜法'] = Counter((guess_kind(g) for r in ans if r['探索'] == '錯' for g in r['猜'] if not g.startswith('（正式'))).most_common()
    S['答錯_沒猜沒守門'] = [r['id'] for r in ans if r['探索'] == '錯' and (not r['守門']) and (not r['猜數'])]
    S['交叉_正式拒探索對'] = sum((1 for r in rows if r['正式'] == '拒' and r['探索'] == '對'))
    S['交叉_正式拒探索錯'] = sum((1 for r in rows if r['正式'] == '拒' and r['探索'] == '錯'))
    S['正式錯'] = [r['id'] for r in rows if r['正式'] == '錯']
    S['中間錯'] = [r['id'] for r in rows if r['中間'] == '錯']
    S['探索拒答原因'] = Counter((re.split('[：:（(「]', str(r['探索拒答']))[0][:20] for r in rows if r['探索'] == '拒')).most_common(12)
    S['錯誤概念'] = {k: ratio(lambda r, k=k: [k] if k in r['守門'] or any((g.startswith(k) for g in r['猜'])) else []).get(k) for k in ('讀題：數字無出處', '讀題：純字面運算', '起始＝0', '未讀當無關', '詞根猜數', '虛擬概念', '多版取一')}
    w92 = json.loads(W92.read_text(encoding='utf-8')) if W92.exists() else {}
    inside = set(w92) & set(allids)
    S['W92'] = {'W92已答': len(w92), 'W92已答且在6305裡': len(inside), '其中W92對': sum((1 for i in inside if w92[i] == 'correct'))}
    for k in ('正式', '中間', '探索'):
        new_ok = [i for i in allids if R[i][k] == '對' and w92.get(i) != 'correct']
        new_bad = [i for i in allids if R[i][k] == '錯' and i not in w92]
        S['W92'][k] = {'6305中對': tier(allids, k)['對'], '去重後新增對': len(new_ok), '去重後新增錯': len(new_bad), '整個train估計對': 1217 + len(new_ok), '整個train估計錯': 1 + len(new_bad), '對率_7473': round((1217 + len(new_ok)) / 7473, 4)}
    p = OUT['判分'].with_name(f'探索模式全量_統計_{TAG}.json')
    p.write_text(json.dumps(S, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in S.items() if k not in ('前1000新題_題號', '答錯_沒猜沒守門')}, ensure_ascii=False, indent=1, default=str))

def compare():
    import 讀題_LLM as R
    v3tag, v4tag = ('W70全量_20261125', f"W70前1000_{CFG['版']}_無起始0_20261125")

    def load(kind, tag):
        return {t['id']: t for t in json.loads((HERE / f'探索模式全量_{kind}_{tag}.json').read_text(encoding='utf-8'))['題']}
    F3, F4 = (load('正式', v3tag), load('正式', f"W70前1000_{CFG['版']}_20261125"))
    X3, X4 = (load('探索', 'W70前1000_v3_無起始0_20261125'), load('探索', v4tag))
    ids = sorted((i for i in CFG['題號'] if i not in R.V4_EXAMPLE_IDS and i in F4 and (i in X4)), key=nid)
    gold = X.load_gold()

    def j(status, value, g):
        if status != 'ok':
            return '拒'
        try:
            return '對' if Fraction(str(value)) == Fraction(str(g).replace(',', '')) else '錯'
        except Exception:
            return '錯'

    def grade(F, Xx, i):
        f, x = (F[i], Xx[i])
        jf = j(f['final']['status'], f['final'].get('value'), gold[i])
        jx = j(x['status'], x.get('value'), gold[i])
        jm = jx if x['status'] == 'ok' and (not x.get('守門')) else '拒'
        return {'正式': jf, '中間': jm, '探索': jx}
    G3 = {i: grade(F3, X3, i) for i in ids}
    G4 = {i: grade(F4, X4, i) for i in ids}
    out = {'題數': len(ids), '扣掉例子題': R.V4_EXAMPLE_IDS, 'v3': {}, 'v4': {}}
    for name, G in (('v3', G3), ('v4', G4)):
        for k in ('正式', '中間', '探索'):
            c = Counter((G[i][k] for i in ids))
            out[name][k] = [c['對'], c['錯'], c['拒']]

    def qbm_f(F):
        return sum((1 for i in ids if '所求不明' in str(F[i]['final'].get('拒答原因') or '')))

    def qbm_x(Xx):
        return sum((1 for i in ids if Xx[i]['status'] != 'ok' and str(Xx[i].get('拒答原因') or '').startswith('所求不明')))

    def gen_ask(Xx):
        return sum((1 for i in ids if any((str(l).startswith('ask(quantity(') for l in Xx[i].get('lines') or []))))
    out['所求不明'] = {'正式': [qbm_f(F3), qbm_f(F4)], '探索': [qbm_x(X3), qbm_x(X4)], '探索讀題A寫泛用ask(quantity)': [gen_ask(X3), gen_ask(X4)]}
    out['v4拒答原因前10_探索'] = Counter((re.split('[：:（(「]', str(X4[i].get('拒答原因')))[0][:24] for i in ids if G4[i]['探索'] == '拒')).most_common(10)
    out['v4拒答原因前10_正式'] = Counter((re.split('[：:（(「]', re.sub('^(兩次都拒|讀題[AB])：', '', str(F4[i]['final'].get('拒答原因'))))[0][:24] for i in ids if G4[i]['正式'] == '拒')).most_common(10)
    new_wrong = {}
    for k in ('正式', '中間', '探索'):
        new_wrong[k] = [{'id': i, 'gold': gold[i], 'v3': G3[i][k], 'v4值': F4[i]['final'].get('value') if k == '正式' else X4[i].get('value'), '守門': X4[i].get('守門'), '猜': X4[i].get('猜'), 'ask': [l for l in X4[i].get('lines') or [] if str(l).startswith('ask(')][:1]} for i in ids if G4[i][k] == '錯' and G3[i][k] != '錯']
    out['新增錯答'] = new_wrong
    out['交叉'] = {k: Counter((f'{G3[i][k]}→{G4[i][k]}' for i in ids)) for k in ('正式', '中間', '探索')}
    out['v3拒v4對_正式'] = [i for i in ids if G3[i]['正式'] == '拒' and G4[i]['正式'] == '對']
    out['v3拒v4對_中間'] = [i for i in ids if G3[i]['中間'] == '拒' and G4[i]['中間'] == '對']
    spent = sum((t.get('cost', 0) for t in F4.values() if t.get('fresh')))
    out['v4花費'] = round(spent, 4)
    p = HERE / f"探索模式全量_比較v3v4_{CFG['版']}_20261125.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '新增錯答'}, ensure_ascii=False, indent=1, default=str))
    print('新增錯答數', {k: len(v) for k, v in new_wrong.items()})

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('規則樹')
    p.add_argument('--workers', type=int, default=4)
    p = sub.add_parser('正式')
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--只快取', action='store_true')
    p.add_argument('--上限', type=float, default=1.5)
    p = sub.add_parser('探索')
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--只快取', action='store_true')
    sub.add_parser('判分')
    p = sub.add_parser('比較')
    for q in ('正式', '探索', '比較'):
        sp = sub.choices[q]
        sp.add_argument('--版', default='v3')
        sp.add_argument('--題號檔')
        sp.add_argument('--關起始0', action='store_true')
    a = ap.parse_args()
    if a.cmd in ('正式', '探索', '比較'):
        set_version(a.版, a.題號檔, a.關起始0)
    if a.cmd == '比較':
        return compare()
    if a.cmd == '規則樹':
        run_tree(min(a.workers, 4))
    elif a.cmd == '正式':
        run_formal(min(a.workers, 4), a.只快取, a.上限)
    elif a.cmd == '探索':
        run_explore(min(a.workers, 4), a.只快取)
    elif a.cmd == '判分':
        judge()
if __name__ == '__main__':
    main()
