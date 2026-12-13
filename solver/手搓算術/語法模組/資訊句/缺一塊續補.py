# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter
import concurrent.futures as cf
import contextlib
import json
from pathlib import Path
import pickle
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺一塊全掃 as M
import 重寫保資訊守門 as KG
WHO = 'Claude子代理（缺一塊續補）'
STATE = HERE / '缺一塊續補_補.pkl'
OUT = HERE / '缺一塊續補_結果_20261126.json'
收題 = HERE / '缺一塊續補_收題_20261126.json'
LIB = M.LIB
M.PKL = HERE / '缺一塊續補_掃.pkl'
M.GAPS = HERE / '缺一塊續補_缺口_20261126.json'
DS_CAP = 0.5
FREE = {'calls': 0, 'fail': 0, 'dead': False, 'ds_calls': 0}
_lock = threading.Lock()

def patch():
    M.WHO = WHO
    M.COST_CAP = DS_CAP
    M.ds_chat.__defaults__ = ('flash', 600, WHO, None)
    for i, (hid, pat, h) in enumerate(M.HINTS):
        if hid == 10:
            M.HINTS[i] = (hid, pat.replace('|every other', ''), h)
    orig_rewrite = M.rewrite

    def rewrite(P, read, n, error, pool):
        e, info = orig_rewrite(P, read, n, error, pool)
        if e is not None:
            v = KG.check(info.get('原行'), info.get('新行'), P['句'][n - 1])
            if v:
                info['保資訊守門'] = v
                info['status'] = '擋（保資訊）'
                return (None, info)
        return (e, info)
    M.rewrite = rewrite
    M.call_model = call_model

def call_model(pool, system, user, key):
    c = M._cache()
    alt = [key] + [key.replace(f'|{pool}|', f'|{p}|') for p in ('deepseek', 'google') if p != pool]
    for k in alt:
        if k in c:
            return (c[k]['reply'], 0.0)
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool_mod
    text, cost, used = ('', 0.0, 'google')
    if not FREE['dead']:
        for t in range(3):
            try:
                text = pool_mod.ask('google', system + '\n\n' + user, max_tokens=1200, timeout=120)
                with _lock:
                    FREE['calls'] += 1
                break
            except Exception as e:
                with _lock:
                    FREE['fail'] += 1
                    if '額度' in str(e) or '上限' in str(e) or FREE['fail'] >= 40:
                        FREE['dead'] = True
                time.sleep(5 * (t + 1))
                text = ''
                if FREE['dead']:
                    break
    if not text:
        used = 'deepseek'
        for t in range(3):
            try:
                text, cost, _ = M.ds_chat([{'role': 'system', 'content': system}, {'role': 'user', 'content': user}], max_tokens=600, reasoning={'enabled': False})
                with _lock:
                    FREE['ds_calls'] += 1
                break
            except Exception as e:
                if '上限' in str(e):
                    raise
                time.sleep(3 * (t + 1))
                text = ''
    if text:
        k2 = key.replace(f'|{pool}|', f'|{used}|')
        with M._ledger_lock:
            c[k2] = {'key': k2, 'reply': text, 'cost': cost, 'pool': used, 'who': WHO}
            with open(M.CACHE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(c[k2], ensure_ascii=False) + '\n')
    return (text, cost)

def keep_refusal(done, base):
    for p, x in done.items():
        if 'A' not in x:
            continue
        for v in ('A', 'B'):
            r, o = (x.get(v), (base.get(p) or {}).get(v))
            if r is not None and r['status'] != 'ok' and (r is not o) and (o is not None) and M.real(o):
                x[v + '續'] = r
                x[v] = o
    return done

def run_round(PR, todo, par, base=None):
    base = base or {p: dict(PR[p]['源'][PR[p]['缺一塊']['源']]) for p in todo}
    done = {}
    t0 = time.time()
    with cf.ThreadPoolExecutor(par) as ex:
        futs = {ex.submit(M.fix_problem, PR[p], 'google', 'rewrite'): p for p in todo}
        for k, f in enumerate(cf.as_completed(futs), 1):
            p = futs[f]
            try:
                done[p] = f.result()
            except Exception as e:
                done[p] = {'源': PR[p]['缺一塊']['源'], '錯誤': f'{type(e).__name__}: {e}'[:300]}
            if k % 50 == 0:
                print(f"重寫 {k}/{len(todo)} 免費 {FREE['calls']} 次 DS ${M.SPENT['usd']:.3f} {time.time() - t0:.0f}s", flush=True)
    keep_refusal(done, base)
    for src in ('v7', 'v5'):
        need = [p for p in done if done[p].get('源') == src and done[p].get('A') and (done[p]['A']['status'] == 'ok') and (not M.real(done[p].get('B')))]
        if not need:
            continue
        M.R.use_prompt(src)

        def job(p):
            b = M.read_B(PR[p], src)
            log = done[p].setdefault('log', [])
            log.append({'讀B': b['status'], '值': b.get('value'), '拒答原因': b.get('拒答原因')})
            b2 = b
            if b['status'] != 'ok' and M.real(b):
                b2 = M.fix_read(PR[p], b, 'google', log)
            if b2['status'] != 'ok' and b2 is not b:
                return (p, b, b2)
            return (p, b2, None)
        with cf.ThreadPoolExecutor(par) as ex:
            for f in cf.as_completed([ex.submit(job, p) for p in need]):
                try:
                    p, b, b2 = f.result()
                    done[p]['B'] = b
                    if b2 is not None:
                        done[p]['B續'] = b2
                except Exception as e:
                    print('讀B 失敗', e, flush=True)
    M.R.use_prompt('v7')
    return done

def setup():
    M.setup()
    patch()
    M.R.ds = M._Shim()
    M.R._ds_lock = contextlib.nullcontext()
    return pickle.loads(M.PKL.read_bytes())

def load_state():
    return pickle.loads(STATE.read_bytes()) if STATE.exists() else {}

def save_state(S):
    STATE.write_bytes(pickle.dumps(S))

def cur_fx(S, upto=None):
    out = {}
    for tag in sorted(S, key=lambda t: int(t[1:])):
        if upto is not None and int(tag[1:]) > upto:
            break
        out.update(S[tag])
    return out

def sig_of(x):
    return tuple((tuple(r.get('lines') or []) for r in (x.get('A續') or x.get('A'), x.get('B續') or x.get('B')) if r is not None))

def regap(PR, fx):
    out = {}
    for pid, x in fx.items():
        if 'A' not in x:
            continue
        P = PR[pid]
        if M.new_final(P, x, '收斂')['status'] == 'ok':
            continue
        A, Bb = (x.get('A續') or x['A'], x.get('B續') or x.get('B'))
        if A['status'] == 'ok' and Bb is not None and (Bb['status'] == 'ok'):
            out[pid] = ('不一致', '兩讀都 ok 值不同')
            continue
        reads = [r for r in (A, Bb) if r is not None and r['status'] != 'ok' and M.real(r)]
        sig = M.OrderedDict_union([M.gap_info(r, P['句'], A.get('原ask')) for r in reads])
        if not reads and A['status'] == 'ok':
            out[pid] = ('讀B', '只差讀B')
        elif len(sig) == 1:
            (k, (ly, g)), = sig.items()
            out[pid] = (ly, k)
        else:
            out[pid] = (f'多塊{min(len(sig), 4)}', '')
    return out

def cmd_verify(a):
    PR = setup()
    todo = [p for p, P in PR.items() if P.get('缺一塊') and P['缺一塊']['層'] in ('讀題', '知識庫')]
    print(f'r1 重放（加保資訊守門）{len(todo)} 題', flush=True)
    S = load_state()
    S['r1'] = run_round(PR, todo, a.並行)
    save_state(S)
    spent_log('r1', len(todo))

def cmd_fix(a):
    PR = setup()
    S = load_state()
    prev = cur_fx(S, a.輪 - 1)
    before = cur_fx(S, a.輪 - 2) if a.輪 > 2 else {p: {'A': PR[p]['源'][PR[p]['缺一塊']['源']]['A'], 'B': PR[p]['源'][PR[p]['缺一塊']['源']].get('B')} for p in prev}
    G = regap(PR, prev)
    print('重算缺口（仍拒答的題）', dict(Counter((v[0] for v in G.values())).most_common()), flush=True)
    todo = [p for p, (ly, k) in G.items() if ly in ('讀題', '知識庫') and sig_of(prev[p]) != sig_of(before.get(p, {}))]
    print(f'第 {a.輪} 輪：只缺 1 塊（讀題／知識庫）且上一輪有變 {len(todo)} 題', flush=True)
    base = {}
    for p in todo:
        src = prev[p]['源']
        base[p] = {'A': prev[p]['A'], 'B': prev[p].get('B')}
        PR[p]['源'][src] = {'A': prev[p].get('A續') or prev[p]['A'], 'B': prev[p].get('B續') or prev[p].get('B')}
        PR[p]['缺一塊'] = dict(PR[p]['缺一塊'], 層=G[p][0], 簽名=G[p][1])
    S[f'r{a.輪}'] = run_round(PR, todo, a.並行, base)
    S[f'r{a.輪}_缺口'] = {'依層': dict(Counter((v[0] for v in G.values()))), '依簽名': dict(Counter((v[1] for v in G.values() if v[0] in ('讀題', '知識庫'))).most_common(40)), '送補': len(todo)}
    save_state({k: v for k, v in S.items()})
    spent_log(f'r{a.輪}', len(todo))

def spent_log(tag, n):
    rec = {'t': time.strftime('%Y-%m-%d %H:%M:%S'), 'who': WHO, '標籤': tag, '題': n, '免費google次': FREE['calls'], '免費失敗': FREE['fail'], 'DeepSeek次': FREE['ds_calls'], 'DeepSeek美元': round(M.SPENT['usd'], 4)}
    print(rec, flush=True)
    with open(HERE / '缺一塊續補_花費.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

def cmd_judge(a):
    M.setup()
    PR = pickle.loads(M.PKL.read_bytes())
    S0 = pickle.loads(M.FIXP.read_bytes())['deepseek']
    S = {k: v for k, v in load_state().items() if k[0] == 'r' and k[1:].isdigit()}
    gold = M.X.load_gold()
    w109 = json.loads(Path('__internal__/FORMAL-3.json').read_text(encoding='utf-8'))
    w109a = {k: v.get('status') for k, v in w109['datasets']['GSM8K-train']['answered'].items()}
    meta = load_state()

    def tally(FX):
        c, rows = (Counter(), {})
        for pid, P in PR.items():
            b = P['基準']['收斂']
            jb = M.judge(b['value'], gold[pid]) if b['status'] == 'ok' else '拒'
            n = M.new_final(P, FX.get(pid), '收斂')
            jn = M.judge(n['value'], gold[pid]) if n['status'] == 'ok' else '拒'
            c[f'新{jn}'] += 1
            if jb == '拒' and jn != '拒':
                c['救回對' if jn == '對' else '拒變錯'] += 1
                rows[pid] = {'題號': pid, '判': jn, '值': n['value'], '標答': gold[pid], '放行': n.get('放行'), '源': n.get('源'), '原簽名': P['缺一塊']['簽名'] if P.get('缺一塊') else None}
            if jb == '對' and jn != '對':
                c['原本對被改壞'] += 1
            if jn == '對' and w109a.get(pid) != 'correct':
                c['新對_非W109'] += 1
            if jn == '錯' and pid not in w109a:
                c['新錯總_非W109'] += 1
        return (c, rows)
    R0, rows0 = tally(S0)
    out = {'作者': WHO, '第1輪原版（缺一塊全掃 deepseek）': dict(R0)}
    prev_rows = rows0
    cum = {}
    allrows = {}
    for tag in sorted(S, key=lambda t: int(t[1:])):
        cum.update(S[tag])
        c, rows = tally(cum)
        new_ok = [p for p in rows if p not in (allrows if tag != 'r1' else {}) and rows[p]['判'] == '對']
        new_bad = [p for p in rows if p not in (allrows if tag != 'r1' else {}) and rows[p]['判'] == '錯']
        lost = [p for p in (allrows if tag != 'r1' else {}) if p not in rows]
        out[tag] = {**dict(c), '本輪新救回對': len(new_ok), '本輪新錯': len(new_bad), '本輪掉回拒': len(lost), '缺口': meta.get(f'{tag}_缺口')}
        if tag == 'r1':
            out['r1對照第1輪原版'] = {'原版救回仍在': sum((1 for p in rows0 if rows0[p]['判'] == '對' and rows.get(p, {}).get('判') == '對')), '原版救回掉了': [p for p in rows0 if rows0[p]['判'] == '對' and rows.get(p, {}).get('判') != '對'], '原版錯被擋': [p for p in rows0 if rows0[p]['判'] == '錯' and p not in rows], '原版錯仍錯': [p for p in rows0 if rows0[p]['判'] == '錯' and p in rows], 'r1新增': {p: rows[p]['判'] for p in rows if p not in rows0}}
        for p in rows:
            rows[p]['輪'] = allrows.get(p, {}).get('輪', tag) if p in allrows and allrows[p]['判'] == rows[p]['判'] else tag
        allrows = rows
    blk = Counter()
    for tag in S:
        for x in S[tag].values():
            for l in x.get('log') or []:
                for v in l.get('保資訊守門') or []:
                    blk[v.split(':')[0]] += 1
    out['保資訊守門擋下次數'] = dict(blk)
    out['最後'] = {'收題（對）': sorted((p for p in allrows if allrows[p]['判'] == '對')), '新錯': sorted((p for p in allrows if allrows[p]['判'] == '錯'))}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    收 = {'作者': WHO, '日期': '2026-11-26', '口徑': 'GSM8K train W70 未解開發題；HEAD 程式腦重放已存讀題（v5／v7 A,B＋視窗DeepSeek）＋缺一塊定點重寫（DeepSeek 第 1 輪＋免費池 google 續補），放行＝收斂；加 重寫保資訊守門。欄名：規則＋DeepSeek（續補輪用 google 重寫，仍記在這一欄並標輪次）。', '題': {p: {**allrows[p], '收': '收' if allrows[p]['判'] == '對' else '錯題庫'} for p in sorted(allrows)}}
    收題.write_text(json.dumps(收, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    lib = json.loads(LIB.read_text(encoding='utf-8'))
    have = {x['題號'] for x in lib['錯題']}
    blocked = set(out.get('r1對照第1輪原版', {}).get('原版錯被擋', []))
    for x in lib['錯題']:
        x['續補處理'] = '保資訊守門擋下（不再作答）' if x['題號'] in blocked else '仍作答錯（長尾）'
    for p in out['最後']['新錯']:
        if p in have:
            continue
        fx = cum.get(p) or {}
        lib['錯題'].append({**allrows[p], '原文': PR[p]['q'][:500], 'log': fx.get('log'), 'A資訊句': (fx.get('A') or {}).get('lines'), 'B資訊句': (fx.get('B') or {}).get('lines') if fx.get('B') else None, '類': {'簽名': '缺一塊補錯', '層': PR[p]['缺一塊']['層'], '題數': 1, '題鍵': [p]}, '分群標籤': f"缺一塊補錯｜續補｜{allrows[p].get('原簽名')}", '作者': WHO})
    LIB.write_text(json.dumps(lib, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '最後'}, ensure_ascii=False, default=str, indent=1))

def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    a1 = sp.add_parser('驗')
    a1.add_argument('--並行', type=int, default=4)
    a2 = sp.add_parser('補')
    a2.add_argument('--輪', type=int, required=True)
    a2.add_argument('--並行', type=int, default=2)
    sp.add_parser('判')
    sp.add_parser('掃')
    a = ap.parse_args()
    {'驗': cmd_verify, '補': cmd_fix, '判': cmd_judge, '掃': M.cmd_scan}[a.cmd](a)
if __name__ == '__main__':
    main()
