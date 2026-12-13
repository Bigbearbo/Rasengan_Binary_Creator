# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import concurrent.futures as cf
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 讀題_LLM as R
import 探索模式 as X
ds = R.ds
程式腦 = R.程式腦
WHO = 'Claude子代理（查說明讀題）'
R.WHO = WHO
LIB = HERE / '概念說明'
CACHE = HERE / '讀題_查說明_快取.jsonl'
V6 = dict(R.PROMPTS_V6)
V6_HASH = {k: hashlib.sha1(v.encode()).hexdigest()[:10] for k, v in V6.items()}
ORDER = []

def load_lib():
    lib = {}
    for p in sorted(LIB.glob('*.txt'), key=lambda p: p.name):
        t = p.read_text(encoding='utf-8')
        head, _, body = t.partition('\n---\n')
        cat = re.search('^目錄:\\s*(.+)$', head, re.M).group(1).rstrip()
        order = int(re.search('^順序:\\s*(\\d+)', head, re.M).group(1))
        expects = re.findall('^%expect\\s+(\\S+)', body, re.M)
        body = '\n'.join((x for x in body.splitlines() if not x.startswith('%'))).strip()
        lib[p.stem] = {'目錄': cat, '順序': order, '說明': body, 'expect': expects}
    ORDER[:] = sorted(lib, key=lambda k: lib[k]['順序'])
    return lib
LIBRARY = load_lib()
CORE = (LIB / '_核心規則.md').read_text(encoding='utf-8').split('\n---\n', 1)[1].strip()

def catalog():
    w = max((len(k) for k in ORDER))
    return '\n'.join((f"{k.ljust(w)}  {LIBRARY[k]['目錄']}" for k in ORDER))
CATALOG = catalog()
INTRO = {'A': 'You turn each sentence of a math word problem into info sentences, a small fixed predicate language. A separate program reads your lines and does all the math.', 'B': 'You are a careful reader. Your only job: rewrite each numbered sentence as facts in a fixed predicate language. You do not do arithmetic; a program will. First write one line `entities: owner/item, ...` listing the things whose amounts are tracked, then the `#n:` lines.'}
HELP_HINT = 'Concept catalog (name, then a one-line summary). Before you write, look up the full entry - argument meaning, a worked example and common mistakes - of every concept you are not sure about with the help tool: help(concepts=["have", "rate"]). You may call help at most 2 times.'
TOOLS = [{'type': 'function', 'function': {'name': 'help', 'description': 'Return the full help entries (usage, arguments, examples, common mistakes) for the named concepts from the catalog.', 'parameters': {'type': 'object', 'properties': {'concepts': {'type': 'array', 'items': {'type': 'string'}, 'description': 'concept names from the catalog'}}, 'required': ['concepts']}}}]
STAGE1 = 'You will later turn a math word problem into info sentences, a small fixed predicate language (a program does the math). Now only choose which concepts of the catalog you will need, so their full help entries can be shown to you. Include every concept you might use for a fact or for the question. Reply with exactly one line: need: name1, name2, ...'

def norm(name):
    m = re.match('\\s*([a-z_]+)', str(name).lower())
    n = m.group(1) if m else ''
    alias = {'ask': 'question', 'pergroup': 'each', 'duration': 'output', 'quantity': 'unknown', 'shortfall': 'goal', 'progress': 'goal', 'revenue': 'sell', 'profit': 'sell', 'cost': 'sell', 'mishap': 'chance', 'branch': 'chance', 'stepping': 'chance', 'skip': 'unread', 'add': 'expression', 'mul': 'expression', 'sub': 'expression', 'div': 'expression', 'neg': 'expression', 'split': 'each', 'area': 'expression'}
    return n if n in LIBRARY else alias.get(n, n)

def help_text(names):
    got, miss = ([], [])
    for n in names:
        k = norm(n)
        if k in LIBRARY and k not in got:
            got.append(k)
        elif k not in LIBRARY:
            miss.append(str(n))
    got.sort(key=lambda k: LIBRARY[k]['順序'])
    out = '\n\n'.join((f"== {k} ==\n{LIBRARY[k]['說明']}" for k in got))
    if miss:
        out += f"\n\n(No entry for: {', '.join(miss)}. Names: {', '.join(ORDER)}.)"
    return (out, got)

def prompt_tool(v):
    return INTRO[v] + '\n\n' + CORE + '\n\n' + HELP_HINT + '\n\n' + CATALOG

def prompt_stage2(v, keys):
    return INTRO[v] + '\n\n' + CORE + '\n\nCatalog:\n' + CATALOG + '\n\nHelp entries:\n\n' + help_text(keys)[0]
_ds_lock = threading.Lock()
_lock = threading.Lock()
_cache = None
SPENT = {'usd': 0.0}
LIMIT = {'usd': 0.6}

def call(messages, tools=None, tool_choice=None, max_tokens=1500):
    c = ds.conf()
    try:
        d, m = ds.spent()
    except ValueError:
        d, m = (0.0, 0.0)
    if d >= c['每日上限美元'] or m >= c['每月上限美元']:
        raise RuntimeError(f'DeepSeek 到上限（今天 ${d:.3f}／本月 ${m:.3f}）')
    if SPENT['usd'] >= LIMIT['usd']:
        raise RuntimeError(f"本實驗到上限 ${LIMIT['usd']}")
    mid = c['模型']['flash']
    pin, pout = c['單價上限每百萬']['flash']
    body = {'model': mid, 'messages': messages, 'max_tokens': max_tokens, 'usage': {'include': True}, 'reasoning': {'enabled': False}, 'provider': {'data_collection': 'deny', 'sort': 'price', 'allow_fallbacks': True, 'max_price': {'prompt': pin, 'completion': pout}}}
    if tools:
        body['tools'] = tools
        body['provider']['require_parameters'] = True
        if tool_choice:
            body['tool_choice'] = tool_choice
    t0 = time.time()
    r = ds._req('chat/completions', ds._key(), body)
    u = r.get('usage') or {}
    cost = float(u.get('cost') or 0)
    ch = (r.get('choices') or [{}])[0]
    rec = {'t': time.strftime('%Y-%m-%d %H:%M:%S'), 'who': WHO, 'model': r.get('model'), 'requested': mid, 'fallback': not str(r.get('model') or '').startswith(mid), 'provider': r.get('provider'), 'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens'), 'cost': cost, 'sec': round(time.time() - t0, 1), 'finish': ch.get('finish_reason'), 'cached': (u.get('prompt_tokens_details') or {}).get('cached_tokens')}
    with _ds_lock:
        with open(ds.LEDGER, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        SPENT['usd'] += cost
    return (ch.get('message') or {}, rec)

def cache_get(key):
    global _cache
    with _lock:
        if _cache is None:
            _cache = {}
            if CACHE.exists():
                for line in CACHE.read_text(encoding='utf-8').split('\n'):
                    if line.strip():
                        r = json.loads(line)
                        _cache[r['key']] = r
        return _cache.get(key)

def cache_put(rec):
    cache_get('')
    with _lock:
        _cache[rec['key']] = rec
        with open(CACHE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
LIB_HASH = hashlib.sha1((CORE + json.dumps(LIBRARY, sort_keys=True, ensure_ascii=False) + HELP_HINT + STAGE1 + json.dumps(INTRO)).encode()).hexdigest()[:10]

def tot(calls):
    return {'in': sum((c['in'] or 0 for c in calls)), 'out': sum((c['out'] or 0 for c in calls)), 'cached': sum((c['cached'] or 0 for c in calls)), 'cost': sum((c['cost'] or 0 for c in calls))}

def llm_tool(pid, v, sents):
    key = f'{pid}|tool|{v}|{LIB_HASH}'
    hit = cache_get(key)
    if hit:
        return (hit, True)
    msgs = [{'role': 'system', 'content': prompt_tool(v)}, {'role': 'user', 'content': R.user_msg(sents)}]
    calls, looked, err, text = ([], [], None, '')
    try:
        for rnd in range(4):
            choice = 'none' if rnd >= 2 else None
            msg, rec = call(msgs, tools=TOOLS, tool_choice=choice)
            calls.append(rec)
            tcs = msg.get('tool_calls') or []
            if tcs and rnd < 2:
                msgs.append({'role': 'assistant', 'content': msg.get('content') or '', 'tool_calls': tcs})
                for tc in tcs:
                    try:
                        names = json.loads(tc['function'].get('arguments') or '{}').get('concepts') or []
                    except ValueError:
                        names = []
                    body, got = help_text(names)
                    looked.append([norm(n) for n in names])
                    msgs.append({'role': 'tool', 'tool_call_id': tc['id'], 'content': body or '(nothing)'})
                continue
            text = (msg.get('content') or '').strip()
            break
        if not text:
            err = '空白回覆'
    except Exception as e:
        err = f'{type(e).__name__}: {e}'[:300]
    rec = {'key': key, 'id': pid, 'mode': 'tool', 'variant': v, 'reply': text, '查': looked, 'calls': calls, **tot(calls), 'err': err}
    if err is None:
        cache_put(rec)
    return (rec, False)

def llm_two(pid, v, sents):
    key = f'{pid}|two|{v}|{LIB_HASH}'
    hit = cache_get(key)
    if hit:
        return (hit, True)
    calls, err, text, need = ([], None, '', [])
    try:
        msg, rec = call([{'role': 'system', 'content': STAGE1 + '\n\nCatalog:\n' + CATALOG}, {'role': 'user', 'content': R.user_msg(sents)[:-len('Answer:')] + 'need:'}], max_tokens=120)
        calls.append(rec)
        t1 = msg.get('content') or ''
        m = re.search('need\\s*:\\s*(.+)', t1, re.I | re.S)
        raw = [x for x in re.split('[,\\n]', m.group(1) if m else t1) if x.strip()]
        need = [x for x in dict.fromkeys((norm(x) for x in raw)) if x in LIBRARY]
        need.sort(key=lambda k: LIBRARY[k]['順序'])
        msg, rec = call([{'role': 'system', 'content': prompt_stage2(v, need)}, {'role': 'user', 'content': R.user_msg(sents)}])
        calls.append(rec)
        text = (msg.get('content') or '').strip()
        if not text:
            err = '空白回覆'
    except Exception as e:
        err = f'{type(e).__name__}: {e}'[:300]
    rec = {'key': key, 'id': pid, 'mode': 'two', 'variant': v, 'reply': text, '查': [need], 'calls': calls, **tot(calls), 'err': err}
    if err is None:
        cache_put(rec)
    return (rec, False)

def llm_full(pid, v, sents):
    key = f'{pid}|{v}|{V6_HASH[v]}'
    hit = R.cache_get(key) or cache_get('full|' + key)
    if hit:
        return ({**hit, '查': [], 'calls': [hit], 'cost': hit.get('cost') or 0}, True)
    msg, rec = (None, None)
    try:
        msg, rec = call([{'role': 'system', 'content': V6[v]}, {'role': 'user', 'content': R.user_msg(sents)}])
        text, err = ((msg.get('content') or '').strip(), None)
        if not text:
            err = '空白回覆'
    except Exception as e:
        text, err = ('', f'{type(e).__name__}: {e}'[:300])
    out = {'key': key, 'id': pid, 'variant': v, 'reply': text, 'cost': (rec or {}).get('cost', 0), 'in': (rec or {}).get('in'), 'out': (rec or {}).get('out'), 'cached': (rec or {}).get('cached'), 'sec': (rec or {}).get('sec'), 'err': err}
    if err is None:
        cache_put(dict(out, key='full|' + key))
    return ({**out, '查': [], 'calls': [out] if rec else []}, False)
LLM = {'full': llm_full, 'tool': llm_tool, 'two': llm_two}

def finish(sents, reply):
    objs, rows = R.build(sents, reply)
    try:
        r = 程式腦.solve(objs)
    except Exception as e:
        r = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': f'例外：{type(e).__name__}: {e}', '方程': []}
    if r['status'] == 'ok':
        miss = R.unused_literals(sents, objs, r['prefix'])
        uf = None if miss else R.unused_fact(objs, r['value']) if R.ABLATE else None
        if miss:
            r = dict(r, status='refused', value=None, 拒答原因=f"有字面數沒用到：{', '.join(map(str, miss[:3]))}")
        elif uf:
            r = dict(r, status='refused', value=None, 拒答原因=f'有資訊句沒用到：{uf}')
        elif Fraction(r['value']).denominator != 1:
            r = dict(r, status='refused', value=None, 拒答原因=f"非整數答案：{r['value']}")
        else:
            try:
                g = X.語意守門(sents, objs)
            except Exception:
                g = None
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
    return {'status': r['status'], 'value': r['value'], 'prefix': r['prefix'], '拒答原因': r['拒答原因'], 'lines': 解析_render(objs), 'rows': rows}

def 解析_render(objs):
    try:
        return R.解析.render(objs, '英')
    except Exception:
        return []

def read_once(mode, pid, v, sents):
    rec, cached = LLM[mode](pid, v, sents)
    if rec.get('err'):
        res = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': 'LLM 失敗：' + rec['err'], 'lines': [], 'rows': []}
    else:
        res = finish(sents, rec['reply'])
    return res | {'variant': v, 'rec': rec, 'cached': cached}

def read_problem(mode, pid, q):
    sents = R.sentences(q)
    a = read_once(mode, pid, 'A', sents)
    b = read_once(mode, pid, 'B', sents)
    if a['status'] == 'ok' and b['status'] == 'ok':
        final = {'status': 'ok', 'value': a['value'], '拒答原因': None} if Fraction(a['value']) == Fraction(b['value']) else {'status': 'refused', 'value': None, '拒答原因': '兩次讀題答值不一致'}
    else:
        bad = a if a['status'] != 'ok' else b
        final = {'status': 'refused', 'value': None, '拒答原因': f"讀題{bad['variant']}：{bad['拒答原因']}" if (a['status'] == 'ok') != (b['status'] == 'ok') else f"兩次都拒：{a['拒答原因']}"}
    return {'id': pid, 'q': q, '句': sents, 'mode': mode, 'final': final, 'A': a, 'B': b}
EX_RE = re.compile('Example[^\\n]*\\n((?:#\\d+ [^\\n]+\\n)+)Answer:\\n((?:(?:#\\d+:|entities:)[^\\n]*\\n?)+)')

def verify():
    bad = 0
    for k in ORDER:
        body = (LIB / f'{k}.txt').read_text(encoding='utf-8').split('\n---\n', 1)[1]
        exs = EX_RE.findall(body)
        exp = LIBRARY[k]['expect']
        if len(exs) != len(exp):
            print(f'✗ {k}：例子 {len(exs)} 個、expect {len(exp)} 個')
            bad += 1
        for (qs, ans), e in zip(exs, exp):
            sents = [re.sub('^#\\d+ ', '', x) for x in qs.strip().splitlines()]
            r = finish(sents, ans)
            ok = r['status'] == 'ok' and Fraction(r['value']) == Fraction(e)
            bad += not ok
            print(f"{('✓' if ok else '✗')} {k}：期望 {e}，得 {r['status']} {r['value']} {r['拒答原因'] or ''}")
            if not ok:
                for row in r['rows']:
                    if row.get('守門'):
                        print('     守門', row)
    print(f'錯 {bad}')
    return bad
EXCL_FILES = [HERE / '讀題_LLM_結果_中央24與W92_20_v5_B10.json', HERE / '建造助手契約_W97驗收結果_20261126.json']

def excluded_ids(probs):
    ex = set(R.V5_EXAMPLE_IDS)
    for p in EXCL_FILES:
        d = json.loads(p.read_text(encoding='utf-8'))['題']
        for grp in d.values():
            ex |= {t['id'] for t in grp}
    texts = V6['A'] + V6['B'] + '\n'.join((LIBRARY[k]['說明'] for k in ORDER))
    firsts = set(re.findall('^#1 (.{25,}?)$', texts, re.M))
    for pid, q in probs:
        s = R.sentences(q)
        if s and any((s[0].startswith(f[:40]) for f in firsts)):
            ex.add(pid)
    return ex

def sample(n, seed):
    rows = [json.loads(x) for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()]
    probs = sorted(((r['id'], r['question']) for r in rows), key=lambda r: int(r[0].split('-')[1]))
    ex = excluded_ids(probs)
    pool = [p for p in probs if p[0] not in ex]
    return (random.Random(seed).sample(pool, n), len(ex & {p[0] for p in probs}))

def run(args):
    LIMIT['usd'] = args.上限
    probs, nex = sample(args.n, args.seed)
    modes = args.modes.split(',')
    print(f'{len(probs)} 題（seed {args.seed}，扣 {nex} 題）；方法 {modes}；前 5：{[p[0] for p in probs[:5]]}', flush=True)
    results = {m: [] for m in modes}
    t0 = time.time()
    with cf.ThreadPoolExecutor(min(args.workers, 4)) as ex:
        futs = {ex.submit(read_problem, m, pid, q): (m, pid) for m in modes for pid, q in probs}
        for i, f in enumerate(cf.as_completed(futs), 1):
            m, pid = futs[f]
            results[m].append(f.result())
            if i % 50 == 0:
                print(f"  {i}/{len(futs)}  {time.time() - t0:.0f}s  本輪 ${SPENT['usd']:.4f}", flush=True)
    gold = X.load_gold()
    import 算力帳
    summ, per = ({}, {})
    for m in modes:
        tally, reasons, concepts = (Counter(), Counter(), Counter())
        tin = tout = tcache = cost = paid = 0
        nlook = []
        for r in results[m]:
            fin = r['final']
            g = R.to_frac(gold.get(r['id']))
            fin['判'] = '拒' if fin['status'] != 'ok' else '對' if g is not None and Fraction(fin['value']) == g else '錯'
            fin['gold'] = gold.get(r['id'])
            tally[fin['判']] += 1
            if fin['判'] == '拒':
                reasons[re.split('[：:（(「]', re.sub('^(兩次都拒|讀題[AB])：', '', fin['拒答原因'] or '?'))[0][:20]] += 1
            pc = 0.0
            for v in 'AB':
                rec = r[v]['rec']
                for c in rec.get('calls') or []:
                    tin += c.get('in') or 0
                    tout += c.get('out') or 0
                    tcache += c.get('cached') or 0
                pc += rec.get('cost') or 0
                if not r[v]['cached']:
                    paid += rec.get('cost') or 0
                for grp in rec.get('查') or []:
                    concepts.update(grp)
                nlook.append(len({x for grp in rec.get('查') or [] for x in grp}))
            cost += pc
            r['cost'] = pc
            if not args.no_ledger and (not (r['A']['cached'] and r['B']['cached'])):
                算力帳.add({'任務': f'查說明讀題-{m}', '執行者': 'DeepSeek', '模型': 'deepseek-v4.1-flash', '美元': pc, '通過': fin['判'] == '對', '結果': fin['判'], '驗證': '程式', '工單': '332', 'token入': sum((c.get('in') or 0 for v in 'AB' for c in r[v]['rec'].get('calls') or [])), 'token出': sum((c.get('out') or 0 for v in 'AB' for c in r[v]['rec'].get('calls') or [])), '題': r['id'], '來源': WHO})
        n = len(results[m])
        summ[m] = {'對錯拒': [tally['對'], tally['錯'], tally['拒']], '錯答': sorted((r['id'] for r in results[m] if r['final']['判'] == '錯')), 'token入_每題': round(tin / n), 'token出_每題': round(tout / n), '快取命中率': round(tcache / max(tin, 1), 3), '美元_含快取紀錄': round(cost, 5), '本輪實付': round(paid, 5), '美元_每題': round(cost / n, 7), '每讀查概念數_平均': round(sum(nlook) / max(len(nlook), 1), 2), '查的概念': dict(concepts.most_common()), '拒答原因': dict(reasons.most_common(12))}
    ids = [p[0] for p in probs]
    by = {m: {r['id']: r for r in results[m]} for m in modes}
    cross = {}
    for a in modes:
        for b in modes:
            if a < b:
                cross[f'{a}對{b}不對'] = [i for i in ids if by[a][i]['final']['判'] == '對' and by[b][i]['final']['判'] != '對']
                cross[f'{b}對{a}不對'] = [i for i in ids if by[b][i]['final']['判'] == '對' and by[a][i]['final']['判'] != '對']
    out = {'summary': summ, '交叉': cross, '題號': ids, 'seed': args.seed, '秒': round(time.time() - t0, 1), '本輪實付總計': round(SPENT['usd'], 5), '題': {m: [{'id': r['id'], 'q': r['q'], 'final': r['final'], 'cost': r['cost'], **{v: {k: r[v].get(k) for k in ('status', 'value', '拒答原因', 'lines')} | {'查': r[v]['rec'].get('查'), 'reply': r[v]['rec'].get('reply'), 'cached': r[v]['cached']} for v in 'AB'}} for r in sorted(results[m], key=lambda r: int(r['id'].split('-')[1]))] for m in modes}}
    path = HERE / f'讀題_查說明_結果_seed{args.seed}_n{args.n}.json'
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({'summary': {m: {k: v for k, v in s.items() if k != '錯答'} | {'錯答數': len(s['錯答'])} for m, s in summ.items()}, '交叉': {k: len(v) for k, v in cross.items()}, '本輪實付總計': out['本輪實付總計']}, ensure_ascii=False, indent=1))
    print('結果：', path)

def one(q, mode):
    r = read_problem(mode, 'adhoc-' + hashlib.sha1(q.encode()).hexdigest()[:8], q)
    for v in 'AB':
        print(f"--- {mode} {v}：{r[v]['status']} {r[v]['value']} {r[v]['拒答原因']}  查 {r[v]['rec'].get('查')}")
        print(r[v]['rec'].get('reply'))
    print('最終', r['final'])

def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('驗算')
    sub.add_parser('目錄')
    p = sub.add_parser('一題')
    p.add_argument('q')
    p.add_argument('--mode', choices=list(LLM), default='two')
    p = sub.add_parser('跑')
    p.add_argument('--n', type=int, default=300)
    p.add_argument('--seed', type=int, default=1126)
    p.add_argument('--modes', default='full,tool,two')
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--上限', type=float, default=0.6)
    p.add_argument('--no-ledger', action='store_true')
    a = ap.parse_args()
    if a.cmd == '驗算':
        sys.exit(1 if verify() else 0)
    elif a.cmd == '目錄':
        print(CORE + '\n\n' + CATALOG)
        print(f"\n核心規則 {len(CORE)} 字、目錄 {len(CATALOG)} 字；v6 全塞 A {len(V6['A'])}、B {len(V6['B'])} 字；工具提示 A {len(prompt_tool('A'))} 字（{len(prompt_tool('A')) / len(V6['A']):.0%}）；說明全部 {sum((len(LIBRARY[k]['說明']) for k in ORDER))} 字")
    elif a.cmd == '一題':
        one(a.q, a.mode)
    else:
        run(a)
if __name__ == '__main__':
    main()
