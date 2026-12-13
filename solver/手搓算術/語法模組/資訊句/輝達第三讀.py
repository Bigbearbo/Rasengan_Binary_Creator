# -*- coding: utf-8 -*-
import argparse, concurrent.futures as cf, contextlib, json, pickle, sys, threading, time
from collections import Counter
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺一塊全掃 as S
DATE = '20261127'
WHO = 'Claude子代理（輝達第三讀）'
CPKL = HERE / '輝達第三讀_20261127.pkl'
RES = HERE / '輝達第三讀_result.json'
CCACHE = HERE / '輝達第三讀_快取.jsonl'
_lk = threading.Lock()
STATE = {'calls': 0, 'ok': 0, 'fail_streak': 0, 'stop': False, 'last_err': None, 'codes': {}, 'first_quota_call': None}
ERRP = HERE / '輝達第三讀_錯誤.jsonl'

class _NV:

    @staticmethod
    def chat(messages, model='flash', max_tokens=1500, who=None, reasoning=None, **k):
        if STATE['stop']:
            raise RuntimeError('上限：輝達額度錯誤連續 5 次，停')
        sys.path.insert(0, '__internal__/ai-call')
        import 免費AI池 as pool
        prompt = '\n\n'.join((m['content'] for m in messages))
        try:
            text = pool.ask('nvidia', prompt, max_tokens=max_tokens, timeout=120)
            with _lk:
                STATE['calls'] += 1
                STATE['ok'] += 1
                STATE['fail_streak'] = 0
        except Exception as e:
            with _lk:
                STATE['calls'] += 1
                code = getattr(e, 'code', None)
                try:
                    body = e.read().decode('utf-8', 'replace')[:300] if hasattr(e, 'read') else ''
                except Exception:
                    body = ''
                msg = (body or str(e))[:300]
                k = str(code or type(e).__name__)
                STATE['codes'][k] = STATE['codes'].get(k, 0) + 1
                if code in (402, 429) and STATE['first_quota_call'] is None:
                    STATE['first_quota_call'] = STATE['calls']
                with open(ERRP, 'a', encoding='utf-8') as f:
                    f.write(json.dumps({'t': time.strftime('%H:%M:%S'), 'call_no': STATE['calls'], 'status': code, 'msg': msg}, ensure_ascii=False) + '\n')
                if code in (402, 429):
                    STATE['fail_streak'] += 1
                    if STATE['fail_streak'] >= 5:
                        STATE['stop'] = True
                STATE['last_err'] = f'{type(e).__name__}: {e}'[:200]
            raise
        if not (text or '').strip():
            raise RuntimeError('空白')
        return (text.strip(), 0.0, 'nvidia')

def setup():
    S.setup()
    R = S.R
    R.ds = _NV()
    R._ds_lock = contextlib.nullcontext()
    R.CACHE = CCACHE
    R._cache = None
    R.use_prompt('v7')
    S._wrap_guards()
    R._未用資訊.set(S.MODE)
    return R

def read_c(R, P):
    pid = P['id']
    r = R.read_once_ext(pid, 'A', P['句'])
    return S.slim(r) | {'err': (r.get('rec') or {}).get('err')}

def cmd_read(a):
    import 範圍守門
    R = setup()
    PR = pickle.loads(S.PKL.read_bytes())
    ids = [p for p, P in PR.items() if P['基準']['寬']['status'] != 'ok' and 範圍守門.可用(p, P['q'])]
    ids.sort(key=lambda s: int(s.split('-')[-1]))
    print(f'寬仍拒答且可用 {len(ids)} 題；取前 {a.上限題}', flush=True)
    ids = ids[:a.上限題]
    done = pickle.loads(CPKL.read_bytes()) if CPKL.exists() else {}
    todo = [p for p in ids if p not in done]
    t0 = time.time()
    n = 0
    with cf.ThreadPoolExecutor(a.並行) as ex:
        futs = {ex.submit(read_c, R, PR[p]): p for p in todo}
        for f in cf.as_completed(futs):
            p = futs[f]
            try:
                done[p] = f.result()
            except Exception as e:
                done[p] = {'status': 'refused', 'err': f'{type(e).__name__}: {e}'[:200], 'lines': [], 'objs': []}
            n += 1
            if n % 50 == 0:
                CPKL.write_bytes(pickle.dumps(done))
                print(f"{n}/{len(todo)} {time.time() - t0:.0f}s 呼叫{STATE['calls']} 答出{sum((1 for v in done.values() if v['status'] == 'ok'))}", flush=True)
            if STATE['stop']:
                for g in futs:
                    g.cancel()
    CPKL.write_bytes(pickle.dumps(done))
    print('完', len(done), STATE, flush=True)

def merged(P, c):
    R = S.R
    base = S.problem_final(P, '大膽')
    reads = []
    for src in ('v7', 'v5'):
        if src in P['源']:
            for k in ('A', 'B'):
                x = P['源'][src].get(k)
                if x is not None and x['status'] == 'ok':
                    reads.append(x)
            if reads:
                break
    cok = c is not None and c['status'] == 'ok'
    if not cok:
        return (base['value'], '基準') if base['status'] == 'ok' else (None, None)
    if not reads:
        return (c['value'], 'C單獨')
    groups = {}
    for x in reads + [c]:
        groups.setdefault(Fraction(x['value']), []).append(x)
    if len(groups) == 1:
        return (c['value'], '與A/B同')
    passed = [v for v, xs in groups.items() if any((R.收斂過(x) for x in xs))]
    if len(passed) == 1:
        return (str(passed[0]), '計算收斂')
    return (base['value'], '基準') if base['status'] == 'ok' else (None, None)

def cmd_judge(a):
    R = S.setup() or S.R
    PR = pickle.loads(S.PKL.read_bytes())
    C = pickle.loads(CPKL.read_bytes())
    gold = S.X.load_gold()
    cnt = Counter()
    ex = []
    for p, c in C.items():
        P = PR[p]
        cnt['讀題數'] += 1
        if c['status'] == 'ok':
            cnt['C答出'] += 1
            cnt['C單獨_' + S.judge(c['value'], gold[p])] += 1
        base = S.problem_final(P, '大膽')
        jb = S.judge(base['value'], gold[p]) if base['status'] == 'ok' else '拒'
        v, tag = merged(P, c)
        jn = S.judge(v, gold[p]) if v is not None else '拒'
        cnt[f'基準{jb}'] += 1
        cnt[f'合併{jn}'] += 1
        if jb == '拒' and jn in ('對', '錯'):
            cnt['新增' + jn] += 1
            if len(ex) < 6 or (jn == '對' and len(ex) < 8):
                ex.append({'題號': p, '判': jn, '值': v, '標答': gold[p], '標籤': tag, '原文': P['q'][:400], 'lines': c['lines']})
        if jb == '對' and jn != '對':
            cnt['原對被改壞'] += 1
    new = cnt['新增對'] + cnt['新增錯']
    out = {'作者': WHO, '日期': '2026-11-27', '統計': dict(cnt), '新增錯率': round(cnt['新增錯'] / new, 3) if new else None, '輝達呼叫': STATE['calls'], 'NIM': STATE, '例': ex}
    RES.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(out['統計'], ensure_ascii=False), out['新增錯率'])
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('讀')
    r.add_argument('--上限題', type=int, default=800)
    r.add_argument('--並行', type=int, default=6)
    sp.add_parser('判')
    a = ap.parse_args()
    cmd_read(a) if a.cmd == '讀' else cmd_judge(a)
