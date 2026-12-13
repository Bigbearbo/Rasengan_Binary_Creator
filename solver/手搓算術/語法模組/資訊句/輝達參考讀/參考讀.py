# -*- coding: utf-8 -*-
import argparse, concurrent.futures as cf, contextlib, hashlib, json, pickle, random, re, sys, threading, time
from collections import Counter
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
INFO = HERE.parent
sys.path.insert(0, str(INFO))
sys.path.insert(0, str(INFO / '變形題'))
import 缺一塊全掃 as S
WHO = 'Claude子代理（輝達參考讀題）'
REFP = HERE / '參考資料.json'
CACHE = HERE / '讀題快取.jsonl'
ERRP = HERE / '錯誤.jsonl'
_lk = threading.Lock()
ST = {'calls': 0, 'ok': 0, 'err': {}}
CALL_CAP = 1500
CUR = {'model': None, 'mode': None}
REFS = {}
_cache = {}
HEAD = '\n\n=== REFERENCE READINGS (for this problem only) ===\nOther readers already tried this problem. Their lines were all rejected by the checking program, or the program could\nnot finish. The reference lines MAY BE WRONG: compare each one with the original sentence and write the correct line\nyourself. Use ONLY numbers that are written in the sentence of that line. Do not copy a reference line that does not\nmatch the text. Keep the answer format above: one line per fact, "#n <line>", and one ask(...) line for the question.\nVocabulary (only these words): have, change, transfer, differ, times, partof, share, pergroup, rate, price, buy,\nconvert, defunit, split, duration, repeat, if, threshold, equation, define, unread, ask, quantity, count, each, cost,\nrevenue, profit, subset, ref, lost, default.\nExample lines: have(reggie, usd, 48, start).   ask(have(reggie, usd, ?, now)).\n'

def ref_text(rec):
    out = [HEAD]
    for i, rd in enumerate(rec['讀'], 1):
        out.append(f"[Reference reader {i}] (rejected: {rd['拒因'] or rd['狀態']})")
        for n, line, g in rd['行']:
            s = f'#{n} {line}' if line else f'#{n} (no line)'
            if g:
                s += f'    <-- blocked by the program: {g[:90]}'
            out.append(s)
    rt = rec['規則樹']
    if rt.get('行'):
        out.append('[Rule-based program: fragments it understood (clause text -> line)]')
        for n, line, txt in rt['行']:
            out.append(f'"{txt}" -> {line}')
    return '\n'.join(out) + '\n'
STOP = {'why': None}
WORKER = '__internal__/worker.py'

def orw(prompt, model, max_tokens):
    import subprocess, tempfile, os
    if STOP['why']:
        raise RuntimeError(STOP['why'])
    job = {'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': min(max_tokens, 4096), 'model': model[3:], 'data_classification': 'public_or_synthetic', 'reasoning_enabled': False}
    for attempt in range(6):
        with _lk:
            if ST['calls'] >= CALL_CAP:
                raise RuntimeError('呼叫上限')
            ST['calls'] += 1
        fd, jp = tempfile.mkstemp(suffix='.json', dir=str(HERE))
        os.close(fd)
        Path(jp).write_text(json.dumps(job, ensure_ascii=False), encoding='utf-8')
        try:
            pr = subprocess.run([sys.executable, '-B', WORKER, jp], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300, env=dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1'), cwd=str(Path(WORKER).parent))
        finally:
            try:
                os.remove(jp)
            except OSError:
                pass
        try:
            o = json.loads(pr.stdout.strip().splitlines()[-1])
        except Exception:
            o = {'success': False, 'error': (pr.stderr or pr.stdout)[:200]}
        if o.get('success'):
            rec = json.loads(Path(o['result_path']).read_text(encoding='utf-8'))
            t = ((rec.get('response') or {}).get('choices') or [{}])[0].get('message', {}).get('content') or ''
            with _lk:
                ST['ok'] += 1
            t = re.sub('<think>.*?</think>', '', t, flags=re.S).strip()
            if not t:
                raise RuntimeError('空白')
            return t
        err = str(o.get('error'))
        with _lk:
            ST['err'][err[:40]] = ST['err'].get(err[:40], 0) + 1
            with open(ERRP, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'t': time.strftime('%H:%M:%S'), 'model': model, 'msg': err[:200]}, ensure_ascii=False) + chr(10))
        if 'reserve reached' in err or 'daily limit' in err or 'quota unavailable' in err:
            STOP['why'] = err
            raise RuntimeError(err)
        if 'Another worker is running' in err:
            with _lk:
                ST['calls'] -= 1
            time.sleep(8)
            continue
        time.sleep(10)
    raise RuntimeError('worker 失敗')

def nim(prompt, model, max_tokens, timeout=240):
    if model.startswith('or:'):
        return orw(prompt, model, max_tokens)
    sys.path.insert(0, '__internal__/ai-call')
    import importlib
    pool = importlib.import_module('免費AI池')
    last = None
    for attempt in range(4):
        with _lk:
            if ST['calls'] >= CALL_CAP:
                raise RuntimeError('呼叫上限')
            ST['calls'] += 1
        try:
            t = pool.ask('nvidia', prompt, model=model, max_tokens=max_tokens, timeout=timeout)
            with _lk:
                ST['ok'] += 1
            t = re.sub('<think>.*?</think>', '', t or '', flags=re.S).strip()
            if not t:
                raise RuntimeError('空白')
            return t
        except Exception as e:
            code = str(getattr(e, 'code', type(e).__name__))
            with _lk:
                ST['err'][code] = ST['err'].get(code, 0) + 1
                with open(ERRP, 'a', encoding='utf-8') as f:
                    f.write(json.dumps({'t': time.strftime('%H:%M:%S'), 'model': model, 'code': code, 'msg': str(e)[:200]}, ensure_ascii=False) + '\n')
            last = e
            if code == '429':
                time.sleep(60)
            elif code in ('404', '400', '403', '401'):
                raise
            else:
                time.sleep(5)
    raise last

def _load_cache():
    if not _cache and CACHE.exists():
        for l in CACHE.read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(l)
                _cache[d['key']] = d
            except Exception:
                pass

def my_llm(pid, variant, sents):
    R = S.R
    mode, model = (CUR['mode'], CUR['model'])
    base = pid.split('|')[0]
    ref = ''
    if mode == '參考':
        ref = ref_text(REFS[base])
    um = R.user_msg(sents)
    if ref:
        um = ref + '\n=== THE PROBLEM TO READ ===\n' + um
    system = R.PROMPTS['A']
    h = hashlib.sha1((system + um + model).encode()).hexdigest()[:12]
    key = f'{pid}|{mode}|{model}|{h}'
    _load_cache()
    if key in _cache:
        return (_cache[key], True)
    t0 = time.time()
    err, text = (None, '')
    try:
        text = nim(system + '\n\n' + um, model, 3500 if model.startswith('or:') else 3000 if 'deepseek' in model or 'qwen3' in model else 1800)
    except Exception as e:
        err = f'{type(e).__name__}: {e}'[:300]
    rec = {'key': key, 'id': pid, 'variant': variant, 'reply': text, 'cost': 0.0, 'err': err, 'sec': round(time.time() - t0, 1)}
    if err is None:
        with _lk:
            _cache[key] = rec
            with open(CACHE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return (rec, False)

def setup():
    S.setup()
    R = S.R
    R.llm = my_llm
    R.use_prompt('v7')
    S._wrap_guards()
    R._未用資訊.set(S.MODE)
    import 讀法修補 as M
    M.setup()
    return (R, M)

def load_refs():
    d = json.loads(REFP.read_text(encoding='utf-8'))
    for r in d['題']:
        REFS[r['id']] = r
    return d['題']

def read_one(R, pid, sents):
    r = R.read_once_ext(pid, 'A', sents)
    return S.slim(r) | {'err': (r.get('rec') or {}).get('err')}
CANDS = ['deepseek-ai/deepseek-v3.2', 'qwen/qwen3-235b-a22b', 'nvidia/llama-3.3-nemotron-super-49b-v1.5', 'meta/llama-3.3-70b-instruct']

def cmd_test(a):
    R, M = setup()
    recs = load_refs()
    gold = S.X.load_gold()
    pick = recs[:a.題數]
    res = {}
    for model in a.模型 or CANDS:
        CUR['model'], CUR['mode'] = (model, '參考')
        t0 = time.time()
        row = []
        for rec in pick:
            try:
                x = read_one(R, rec['id'], rec['句'])
                row.append({'id': rec['id'], 'status': x['status'], 'value': x['value'], '標答': gold[rec['id']], 'err': x['err'], '拒因': x['拒答原因'], '行數': len(x['lines'])})
            except Exception as e:
                row.append({'id': rec['id'], 'err': str(e)[:200]})
        res[model] = {'秒': round(time.time() - t0), '列': row}
        print(model, round(time.time() - t0), 's', [(r.get('status'), (r.get('err') or '')[:60]) for r in row], flush=True)
    (HERE / '測模.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(ST)

def tag(model):
    return re.sub('[^A-Za-z0-9]+', '_', model.split('/')[-1])[:30]

def rpath(model, mode):
    return HERE / f'讀_{tag(model)}_{mode}.pkl'

def cmd_read(a):
    R, M = setup()
    recs = load_refs()[:a.上限題]
    CUR['model'], CUR['mode'] = (a.模型, a.模式)
    P = rpath(a.模型, a.模式)
    done = pickle.loads(P.read_bytes()) if P.exists() else {}
    todo = [r for r in recs if r['id'] not in done]
    print(f'{a.模型} {a.模式}：{len(recs)} 題，待讀 {len(todo)}', flush=True)
    t0, n = (time.time(), 0)

    def job(r):
        CUR['model'], CUR['mode'] = (a.模型, a.模式)
        return read_one(R, r['id'], r['句'])
    with cf.ThreadPoolExecutor(a.並行) as ex:
        futs = {ex.submit(job, r): r['id'] for r in todo}
        for f in cf.as_completed(futs):
            p = futs[f]
            try:
                done[p] = f.result()
            except Exception as e:
                done[p] = {'status': 'refused', 'err': f'{type(e).__name__}: {e}'[:200], 'lines': [], 'objs': [], 'rows': [], 'value': None}
            n += 1
            if n % 25 == 0:
                P.write_bytes(pickle.dumps(done))
                print(f"{n}/{len(todo)} {time.time() - t0:.0f}s 呼叫{ST['calls']} ok={sum((1 for v in done.values() if v['status'] == 'ok'))}", flush=True)
    P.write_bytes(pickle.dumps(done))
    print('完', len(done), ST, flush=True)

def final_of(M, rec, x):
    if x['status'] == 'ok':
        return (x['status'], x['value'], 'ok', x['value'], None)
    sents = rec['句']
    lines = M.從rows(x.get('rows'))
    if not lines:
        return (x['status'], None, 'refused', None, None)
    try:
        r = M.修補(sents, lines)
    except Exception as e:
        return (x['status'], None, 'refused', None, {'例外': str(e)[:100]})
    if r['status'] in ('ok',):
        return (x['status'], None, 'ok', r['value'], r['修補'])
    return (x['status'], None, 'refused', None, None)

def judge_mode(M, recs, gold, done):
    cnt, per = (Counter(), {})
    for rec in recs:
        p = rec['id']
        x = done.get(p)
        if x is None:
            continue
        s0, v0, s1, v1, ev = final_of(M, rec, x)
        j0 = S.judge(v0 if s0 == 'ok' else None, gold[p]) if s0 == 'ok' else '拒'
        j1 = S.judge(v1, gold[p]) if s1 == 'ok' else '拒'
        cnt['題'] += 1
        cnt['修補前_' + j0] += 1
        cnt['修補後_' + j1] += 1
        if j0 == '拒' and j1 != '拒':
            cnt['修補救_' + j1] += 1
        per[p] = {'修補前': j0, '修補後': j1, '值': v1, '原值': v0, '修補': bool(ev)}
    return (dict(cnt), per)

def cmd_judge(a):
    R, M = setup()
    recs = load_refs()
    gold = S.X.load_gold()
    out = {'作者': WHO, '日期': '2026-11-27', '模型': a.模型}
    pers = {}
    for mode in ('參考', '單獨'):
        P = rpath(a.模型, mode)
        if not P.exists():
            continue
        cnt, per = judge_mode(M, recs, gold, pickle.loads(P.read_bytes()))
        out[mode] = cnt
        pers[mode] = per
    if '參考' in pers and '單獨' in pers:
        c = Counter()
        for p, r in pers['參考'].items():
            s = pers['單獨'].get(p)
            if s:
                c[f"參考{r['修補後']}_單獨{s['修補後']}"] += 1
        out['配對_修補後'] = dict(c)
    out['呼叫'] = ST
    (HERE / f'判_{tag(a.模型)}.json').write_text(json.dumps({'統計': out, '逐題': pers}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1))

def make_variant(x, q, rnd):
    import 變形題工廠 as F
    B = S.B
    oldn = F.nums(q)
    ints = sorted({n for n in oldn if n.denominator == 1 and n > 1})
    pctlike = '%' in q or 'percent' in q.lower()
    if not ints:
        return None
    for _ in range(300):
        mp = {n: n for n in set(oldn)}
        chg = [n for n in ints if rnd.random() < 0.8] or ints[:1]
        for n in chg:
            if pctlike and n <= 100 and (n % 5 == 0) and (rnd.random() < 0.7):
                continue
            f = rnd.choice([2, 3, 4, 5, 6, 8, 10, 12])
            mp[n] = Fraction(max(2, int(n) + rnd.choice([-1, 1]) * rnd.randint(1, max(2, int(n) // 2)))) if n < 20 else n + rnd.randint(1, 4) * (5 if n % 5 == 0 else 1)
        changed = {k for k in mp if mp[k] != k}
        if not changed:
            continue
        try:
            newobjs, used = F.sub_objs(x['objs'], mp)
            if not changed <= used:
                continue
            r = B.solve(newobjs)
        except Exception:
            continue
        if r['status'] != 'ok':
            continue
        v = Fraction(r['value'])
        if v.denominator != 1 or v <= 0:
            continue
        it = iter(oldn)

        def tok(m):
            raw = m.group(0)
            try:
                f = Fraction(raw.replace(',', '').replace(' ', ''))
            except Exception:
                return raw
            n = mp.get(f, f)
            return raw if n == f else str(n.numerator) if n.denominator == 1 else f'{n.numerator}/{n.denominator}'
        qn = F.NUM.sub(tok, q)
        if qn == q:
            continue
        return (qn, str(v), {str(k): str(v2) for k, v2 in mp.items() if k != v2})
    return None

def cmd_variant(a):
    R, M = setup()
    recs = load_refs()
    gold = S.X.load_gold()
    P = rpath(a.模型, '參考')
    done = pickle.loads(P.read_bytes())
    Ps = rpath(a.模型, '單獨')
    done_s = pickle.loads(Ps.read_bytes()) if Ps.exists() else {}
    rnd = random.Random(20261127)
    vs = []
    for rec in recs:
        p = rec['id']
        x = done.get(p)
        if not x:
            continue
        s0, v0, s1, v1, ev = final_of(M, rec, x)
        if s1 == 'ok' and S.judge(v1, gold[p]) == '對':
            if s0 != 'ok':
                continue
            mv = make_variant(x, rec['q'], rnd)
            if mv:
                vs.append({'id': p, 'q': rec['q'], '新題': mv[0], '新標答': mv[1], '對應': mv[2]})
    print('原題對（未修補）可造變形題', len(vs), flush=True)
    vs = vs[:a.上限題]
    CUR['model'], CUR['mode'] = (a.模型, '單獨')
    outs = {}

    def job(v):
        CUR['model'], CUR['mode'] = (a.模型, '單獨')
        sents = R.sentences(v['新題'])
        return (read_one(R, v['id'] + '|v', sents), sents)
    with cf.ThreadPoolExecutor(a.並行) as ex:
        futs = {ex.submit(job, v): v for v in vs}
        for f in cf.as_completed(futs):
            v = futs[f]
            try:
                x, sents = f.result()
            except Exception as e:
                outs[v['id']] = {'j': '拒', 'err': str(e)[:100]}
                continue
            rec = {'句': sents}
            s0, v0, s1, v1, ev = final_of(M, rec, x)
            j = '拒' if s1 != 'ok' else S.judge(v1, v['新標答'])
            outs[v['id']] = {'j': j, '值': v1, '新標答': v['新標答'], '拒因': x['拒答原因'], 'lines': x['lines']}
    c = Counter((j['j'] for j in outs.values()))
    ex_one = None
    for v in vs:
        o = outs.get(v['id'])
        if o and o['j'] == '對':
            ex_one = {'原題': v['q'], '變形題': v['新題'], '對應': v['對應'], '新標答': v['新標答'], '輝達讀': o['lines'], '程式腦答': o['值']}
            break
    res = {'原題對_可造變形': len(vs), '變形判': dict(c), '原對變對比例': round(c['對'] / len(vs), 3) if vs else None, '例': ex_one, '呼叫': ST, '逐題': {v['id']: v | outs.get(v['id'], {}) for v in vs}}
    (HERE / f'變形_{tag(a.模型)}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: res[k] for k in ('原題對_可造變形', '變形判', '原對變對比例')}, ensure_ascii=False))

def cmd_grammar(a):
    R, M = setup()
    recs = load_refs()
    gold = S.X.load_gold()
    done = pickle.loads(rpath(a.模型, '參考').read_bytes())
    outp = HERE / '語法候選.jsonl'
    n_q = n_s = 0
    with open(outp, 'w', encoding='utf-8') as fh:
        for rec in recs:
            x = done.get(rec['id'])
            if not x:
                continue
            s0, v0, s1, v1, ev = final_of(M, rec, x)
            if s1 != 'ok' or S.judge(v1, gold[rec['id']]) != '對':
                continue
            n_q += 1
            covered = [t.lower() for _, _, t in rec['規則樹'].get('行', [])]
            by = {}
            for r in x.get('rows') or []:
                if r.get('行') and r['行'].strip().lower().rstrip('.') != 'skip' and (not r.get('守門')):
                    by.setdefault(r['n'], []).append(r['行'])
            for n, ls in sorted(by.items()):
                if not 1 <= n <= len(rec['句']):
                    continue
                sent = rec['句'][n - 1]
                sl = sent.lower()
                if any((c and (c in sl or sl.strip(' .?!') in c) for c in covered)):
                    continue
                fh.write(json.dumps({'id': rec['id'], '句號': n, '原句': sent, '輝達資訊句': ls, '整題判': '對', '經修補': bool(ev), '來源': '輝達參考讀（' + a.模型 + '）', '規則樹讀不出': True}, ensure_ascii=False) + chr(10))
                n_s += 1
    print('讀對題', n_q, '語法候選句', n_s)

def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    t = sp.add_parser('測模')
    t.add_argument('--題數', type=int, default=3)
    t.add_argument('--模型', nargs='*')
    r = sp.add_parser('讀')
    r.add_argument('--模型', required=True)
    r.add_argument('--模式', choices=['參考', '單獨'], required=True)
    r.add_argument('--上限題', type=int, default=300)
    r.add_argument('--並行', type=int, default=6)
    j = sp.add_parser('判')
    j.add_argument('--模型', required=True)
    v = sp.add_parser('變形')
    v.add_argument('--模型', required=True)
    v.add_argument('--上限題', type=int, default=120)
    v.add_argument('--並行', type=int, default=6)
    g = sp.add_parser('語法')
    g.add_argument('--模型', required=True)
    a = ap.parse_args()
    {'語法': cmd_grammar, '測模': cmd_test, '讀': cmd_read, '判': cmd_judge, '變形': cmd_variant}[a.cmd](a)
if __name__ == '__main__':
    main()
