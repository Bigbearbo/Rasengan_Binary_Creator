# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import concurrent.futures as cf
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 讀題_LLM as R
import 探索模式 as X
WHO = R.REPAIR_WHO
R.use_prompt('v5')
OUT = HERE / '單句自修實驗'
OUT.mkdir(exist_ok=True)
CAND = OUT / '候選題號.json'
MODES = {'基準': (False, False), '豁免': (False, True), '自修': (True, False), '兩者': (True, True), '自修守門': (True, False), '兩者守門': (True, True)}

def wire():
    orig_llm = R.llm

    def llm(pid, variant, sents):
        key = f'{pid}|{variant}|{R.PROMPT_HASH[variant]}'
        if not R.cache_get(key):
            return ({'key': key, 'id': pid, 'variant': variant, 'reply': '', 'cost': 0.0, 'in': 0, 'out': 0, 'cached': None, 'sec': 0, 'err': '未快取（本實驗不送新讀題）'}, True)
        return orig_llm(pid, variant, sents)
    R.llm = llm
    for name in ('read_once', 'read_once_ext'):
        orig = getattr(R, name)

        def wrapped(*a, _orig=orig, **k):
            r = _orig(*a, **k)
            if r['status'] == 'ok':
                g = X.語意守門(a[2], r['objs'])
                if g:
                    r = dict(r, status='refused', value=None, 拒答原因=g[0])
            return r
        setattr(R, name, wrapped)

def problems():
    rows = [json.loads(x) for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()]
    ex = set(R.V5_EXAMPLE_IDS)
    return {r['id']: r['question'] for r in rows if r['id'] not in ex}

def nid(i):
    return int(i.split('-')[1])

def select():
    probs = problems()
    formal = {t['id']: t for t in json.loads((HERE / '探索模式全量_正式_W70全量_v5_B10語意守門_20261126.json').read_text(encoding='utf-8'))['題']}
    kinds, cand = (Counter(), {})
    for pid, q in probs.items():
        sents = R.sentences(q)
        tags = set()
        for v in 'AB':
            rec = R.cache_get(f'{pid}|{v}|{R.PROMPT_HASH[v]}')
            if not rec:
                continue
            _, rows = R.build(sents, rec['reply'])
            for r in rows:
                g = str(r.get('守門') or '')
                if g.startswith(R.REPAIR_KINDS):
                    tags.add(re.split('：', g)[0])
            t = formal.get(pid, {}).get(v, {})
            if str(t.get('拒答原因') or '').startswith('有資訊句沒用到'):
                tags.add('抽掉測試')
        if tags:
            cand[pid] = sorted(tags)
            kinds.update(tags)
    CAND.write_text(json.dumps({'題數': len(cand), '種類': dict(kinds), '題': cand}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(probs), '題中候選', len(cand), dict(kinds))

def run(mode, cap, workers=4):
    import 探索模式_全量 as F
    F.parallel_ds(R)
    wire()
    repair, exempt = MODES[mode]
    R.REPAIR_SKIP_HIDDEN_OPERAND = '守門' in mode
    probs = problems()
    ids = sorted(json.loads(CAND.read_text(encoding='utf-8'))['題'], key=nid)
    path = OUT / f'結果_{mode}.json'
    done = {t['id']: t for t in json.loads(path.read_text(encoding='utf-8'))['題']} if path.exists() else {}
    todo = [i for i in ids if i not in done]
    spent = [0.0]
    stop = threading.Event()
    lock = threading.Lock()
    print(f'{mode}：{len(todo)} 題要跑（已有 {len(done)}）', flush=True)

    def one(pid):
        if stop.is_set():
            return None
        r = R.read_problem(pid, probs[pid], repair=repair, ablate_exempt=exempt)

        def side(x):
            return {'status': x['status'], 'value': x.get('value'), '拒答原因': x['拒答原因'], 'lines': [l.split(' "')[0] for l in x.get('lines') or []], '自修': x.get('自修') or [], '豁免': x.get('豁免') or []}
        return {'id': pid, 'final': r['final'], 'A': side(r['A']), 'B': side(r['B'])}
    t0 = time.time()
    import faulthandler
    faulthandler.dump_traceback_later(240, repeat=True)
    import 算力帳
    with cf.ThreadPoolExecutor(min(workers, 4)) as ex:
        futs = [ex.submit(one, i) for i in todo]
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
                for v in 'AB':
                    for e in t[v]['自修']:
                        if not e['cached'] and (not e['err']):
                            spent[0] += e['cost']
                            算力帳.add({'任務': '讀題單句自修', '執行者': 'DeepSeek', '模型': 'deepseek-v4.1-flash', '美元': e['cost'], '通過': not e.get('修後守門') or e.get('修後守門') == [None], '結果': '自修', '驗證': '程式', 'token入': e.get('in') or 0, 'token出': e.get('out') or 0, '題': t['id'], '來源': WHO})
                if spent[0] >= cap and (not stop.is_set()):
                    print(f'  花費 ${spent[0]:.4f} 到上限 ${cap}，停止', flush=True)
                    stop.set()
            if k % 100 == 0:
                print(f'  {k}/{len(todo)} {time.time() - t0:.0f}s ${spent[0]:.4f}', flush=True)
                path.write_text(json.dumps({'模式': mode, '題': sorted(done.values(), key=lambda t: nid(t['id']))}, ensure_ascii=False, indent=1), encoding='utf-8')
    path.write_text(json.dumps({'模式': mode, '題': sorted(done.values(), key=lambda t: nid(t['id']))}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{mode} 完成 {len(done)} 題，本輪新花 ${spent[0]:.4f}，{time.time() - t0:.0f}s', flush=True)

def j(fin, g):
    if fin['status'] != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(fin['value'])) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def judge():
    res = {m: {t['id']: t for t in json.loads((OUT / f'結果_{m}.json').read_text(encoding='utf-8'))['題']} for m in MODES}
    ids = sorted(set.intersection(*(set(v) for v in res.values())), key=nid)
    cand = json.loads(CAND.read_text(encoding='utf-8'))['題']
    probs = problems()
    gold = X.load_gold()
    old = {t['id']: t for t in json.loads((HERE / '探索模式全量_正式_W70全量_v5_B10語意守門_20261126.json').read_text(encoding='utf-8'))['題']}
    G = {m: {i: j(res[m][i]['final'], gold[i]) for i in ids} for m in MODES}
    S = {'候選題數': len(ids), '候選種類': dict(Counter((k for i in ids for k in cand[i]))), 'v5全量原跑（同一批題）': dict(Counter((j(old[i]['final'], gold[i]) for i in ids if i in old))), '基準重跑與原跑不同': [i for i in ids if i in old and j(old[i]['final'], gold[i]) != G['基準'][i]]}
    for m in MODES:
        c = Counter(G[m].values())
        S[m] = {'對錯拒': [c['對'], c['錯'], c['拒']]}
        if m == '基準':
            continue
        S[m] |= {'淨變化（對／錯／拒）': [c['對'] - Counter(G['基準'].values())['對'], c['錯'] - Counter(G['基準'].values())['錯'], c['拒'] - Counter(G['基準'].values())['拒']], '拒變對': [i for i in ids if G['基準'][i] == '拒' and G[m][i] == '對'], '新錯': [i for i in ids if G['基準'][i] != '錯' and G[m][i] == '錯'], '對變拒': [i for i in ids if G['基準'][i] == '對' and G[m][i] == '拒'], '錯變拒': [i for i in ids if G['基準'][i] == '錯' and G[m][i] == '拒']}
        S[m]['拒變對_依種類'] = dict(Counter((k for i in S[m]['拒變對'] for k in cand[i])))
        S[m]['新錯_明細'] = [{'id': i, 'q': probs[i], 'gold': gold[i], '值': res[m][i]['final']['value'], 'A': res[m][i]['A']['lines'], 'B': res[m][i]['B']['lines'], '自修': [e for v in 'AB' for e in res[m][i][v]['自修']], '豁免': [e for v in 'AB' for e in res[m][i][v]['豁免']]} for i in S[m]['新錯']]
    st = Counter()
    for i in ids:
        for v in 'AB':
            for e in res['自修'][i][v]['自修']:
                st['送修行'] += 1
                if not e['新行']:
                    st['沒回新行'] += 1
                elif all((x is None for x in e.get('修後守門') or [None])):
                    st['修後過守門'] += 1
                else:
                    st['修後仍被擋'] += 1
                st['種類_' + e['守門'].split('：')[0]] += 1
    S['自修行統計'] = dict(st)
    S['豁免觸發'] = dict(Counter((w[0] for i in ids for v in 'AB' for w in res['豁免'][i][v]['豁免'])))
    (OUT / '判分.json').write_text(json.dumps(S, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v if not isinstance(v, dict) else {a: b for a, b in v.items() if a != '新錯_明細'} for k, v in S.items()}, ensure_ascii=False, indent=1, default=str))

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('篩選')
    p = sub.add_parser('跑')
    p.add_argument('mode', choices=list(MODES))
    p.add_argument('--上限', type=float, default=0.5)
    p.add_argument('--workers', type=int, default=4)
    sub.add_parser('判分')
    a = ap.parse_args()
    if a.cmd == '篩選':
        select()
    elif a.cmd == '跑':
        run(a.mode, a.上限, a.workers)
    else:
        judge()
if __name__ == '__main__':
    main()
