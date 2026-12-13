# -*- coding: utf-8 -*-
from __future__ import annotations
import concurrent.futures as cf
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import random
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 探索模式_全量 as F
import 探索模式 as X
import v7重讀 as V
WHO = 'Claude子代理（降級表驗證）'
OUTD = HERE / '降級表驗證_20261127'
OUTD.mkdir(exist_ok=True)
SEED = 1127
TRIG = {10: '\\b(a pair of|a couple of|pair of|couple of|a dozen|dozens?|score of|twice|thrice|double|triple|half|quarter|every other)\\b', 11: '(\\bfor every \\d|\\bevery \\d+ (?!times)\\w+|\\bper (half|quarter)|\\bfor each \\d|\\bfor \\d+ (pound|pounds|ounce|kg|lb|gallon|hour|hours|day|days|minute|minutes)\\b|\\d+ \\w+ for \\$\\d|\\$\\d[\\d.]* for (a|an|every|each)? ?\\d)', 12: '\\b(some|a few|several)\\b.*\\b(after|left|now|remain)', 16: '\\b(years? old|age[sd]?)\\b.*\\b(in \\d+ years|years ago|years from now|years later|will be|was)\\b|\\b(in \\d+ years|\\d+ years ago)\\b', 17: '\\b(to and from|back and forth|round[- ]trip|there and back)\\b'}
CAP10 = 600
CUT = {10: ('USER', '- Hidden numbers:', None), 11: ('USER', '- A price or rate for several units at once', 'apple deal'), 12: ('USER', '- "He had some X.', 'Dan had some marbles'), 16: ('ADD', '- An age is an amount of years', 'Leo is 8 years old'), 17: ('ADD', '- "to and from X"', 'It takes Lena 15 minutes')}
EXTRA = ['train-750', 'train-1790', 'train-840', 'train-2175', 'train-2338', 'train-4874', 'train-5713', 'train-1480', 'train-4907', 'train-3959', 'train-4270', 'train-4529', 'train-5336', 'train-5992', 'train-6580', 'train-547', 'train-796', 'train-1120', 'train-2113', 'train-2798', 'train-3027', 'train-5296', 'train-6127', 'train-1743', 'train-6478', 'train-480', 'train-5259', 'train-113', 'train-1429', 'train-3164', 'train-1631', 'train-5154', 'train-6294', 'train-1215', 'train-2501', 'train-18']
EXTRA_RULE = {10: EXTRA[:9], 11: EXTRA[9:25], 12: EXTRA[25:30], 16: EXTRA[30:35], 17: ['train-18']}

def cut_bullet(s, start):
    i = s.find(start)
    if i < 0:
        return (s, False)
    j = s.find('\n- ', i + 3)
    return (s[:i].rstrip('\n') + (s[j:] if j >= 0 else ''), True)

def prompts_for(R, V7, rule=None, null=False):
    saved = (V7.RULES_V7_ADD, V7.RULES_V7_USER, V7.EX_V7)
    try:
        if rule:
            where, start, ex = CUT[rule]
            add, user, exs = (V7.RULES_V7_ADD, V7.RULES_V7_USER, list(V7.EX_V7))
            ok = False
            if where == 'ADD':
                add, ok = cut_bullet(add, start)
            else:
                user, ok = cut_bullet(user, start)
            assert ok, f'找不到規則 {rule}'
            if ex:
                n0 = len(exs)
                exs = [e for e in exs if ex not in e[0]]
                assert len(exs) == n0 - 1, f'例子 {ex} 找到 {n0 - len(exs)} 個'
            V7.RULES_V7_ADD, V7.RULES_V7_USER, V7.EX_V7 = (add, user, exs)
        P = V7.build_prompts(R)
        if null:
            P = {k: v + '\n' for k, v in P.items()}
        return P
    finally:
        V7.RULES_V7_ADD, V7.RULES_V7_USER, V7.EX_V7 = saved

def pools():
    P = dict(F.all_problems())
    rng = random.Random(SEED)
    out = {}
    for r, rx in TRIG.items():
        ids = sorted((i for i, q in P.items() if re.search(rx, q, re.I)), key=F.nid)
        if r == 10 and len(ids) > CAP10:
            ids = sorted(rng.sample(ids, CAP10), key=F.nid)
        ids = sorted(set(ids) | {i for i in EXTRA_RULE[r] if i in P}, key=F.nid)
        out[r] = ids
    return (P, out)

def run(cap):
    import 讀題_LLM as R
    import 讀題_提示v7 as V7
    V7.install(R)
    R.WHO = WHO
    R.REPAIR_WHO = WHO
    R.ABLATE = True
    F.parallel_ds(R)
    spent = [0.0]
    lk = threading.Lock()
    real = R.ds.chat

    class _C:

        @property
        def last(self):
            return real.last

        def __call__(self, *a, **k):
            with lk:
                if spent[0] >= cap:
                    raise RuntimeError(f'本批到上限 ${cap}（已花 ${spent[0]:.4f}）')
            text, cost, model = real(*a, **k)
            with lk:
                spent[0] += cost or 0
            return (text, cost, model)
    R.ds.chat = _C()
    orig = R.read_once_ext

    def read_once_ext(pid, variant, sents, *a, **k):
        r = orig(pid, variant, sents, *a, **k)
        if r['status'] == 'ok':
            g = X.語意守門(sents, r['objs']) + V.V7G.守門(sents, r.get('lines') or [])
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
        return r
    R.read_once_ext = read_once_ext
    P, pl = pools()
    arms = {'control': prompts_for(R, V7), 'null': prompts_for(R, V7, null=True)}
    for r in CUT:
        arms[f'no{r}'] = prompts_for(R, V7, rule=r)
    for k, v in arms.items():
        R.PROMPT_SETS['v7_' + k] = v
    allids = sorted({i for v in pl.values() for i in v}, key=F.nid)
    plan = {'control': allids}
    for r in CUT:
        plan[f'no{r}'] = pl[r]
    rng = random.Random(SEED + 1)
    plan['null'] = sorted(rng.sample(allids, min(400, len(allids))), key=F.nid)
    if '--null全' in sys.argv:
        plan['null'] = allids
    json.dump({'pools': pl, 'plan': {k: len(v) for k, v in plan.items()}}, open(OUTD / '題集.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print({k: len(v) for k, v in plan.items()}, flush=True)
    stop = threading.Event()
    t0 = time.time()
    for arm in ['null'] if '--null全' in sys.argv else ['control', 'no17', 'no16', 'no12', 'no11', 'null', 'no10']:
        out_f = OUTD / f'讀_{arm}.json'
        done = json.loads(out_f.read_text(encoding='utf-8')) if out_f.exists() else {}
        todo = [i for i in plan[arm] if i not in done]
        R.use_prompt('v7_' + arm)
        print(f'arm {arm}: {len(todo)} 題要讀（已有 {len(done)}）', flush=True)

        def one(pid):
            if stop.is_set():
                return None
            r = R.read_problem(pid, P[pid])
            if '上限' in str(r['final'].get('拒答原因')):
                stop.set()
                return None
            return {'id': pid, 'final': {k: r['final'].get(k) for k in ('status', 'value', '拒答原因')}, 'A': {'status': r['A']['status'], 'value': r['A'].get('value'), '拒答原因': r['A']['拒答原因'], 'lines': r['A'].get('lines')}, 'cost': sum((r[v]['rec'].get('cost') or 0 for v in 'AB'))}
        with cf.ThreadPoolExecutor(8) as ex:
            futs = [ex.submit(one, i) for i in todo]
            for k, f in enumerate(cf.as_completed(futs), 1):
                try:
                    t = f.result()
                except Exception as e:
                    print('例外', type(e).__name__, e, flush=True)
                    continue
                if t:
                    done[t['id']] = t
                if k % 200 == 0:
                    print(f'  {arm} {k}/{len(todo)} {time.time() - t0:.0f}s ${spent[0]:.4f}', flush=True)
        out_f.write_text(json.dumps(done, ensure_ascii=False), encoding='utf-8')
        print(f'arm {arm} 完 {len(done)} 題 累計 ${spent[0]:.4f} {time.time() - t0:.0f}s', flush=True)
        if stop.is_set():
            print('到上限，停', flush=True)
            break
    print(f'全部完成 ${spent[0]:.4f}', flush=True)

def jd(t, gold):
    if not t or t['final']['status'] != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(t['final']['value'])) == Fraction(str(gold).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def judge():
    gold = X.load_gold()
    pl = {int(k): v for k, v in json.loads((OUTD / '題集.json').read_text(encoding='utf-8'))['pools'].items()}
    arms = {a: json.loads((OUTD / f'讀_{a}.json').read_text(encoding='utf-8')) for a in ['control', 'null', 'no10', 'no11', 'no12', 'no16', 'no17'] if (OUTD / f'讀_{a}.json').exists()}
    P = dict(F.all_problems())
    S = {}
    for r in CUT:
        a = f'no{r}'
        if a not in arms:
            continue
        ids = [i for i in pl[r] if i in arms['control'] and i in arms[a]]
        rows = []
        for i in ids:
            rows.append((i, jd(arms['control'][i], gold[i]), jd(arms[a][i], gold[i])))
        c = Counter((x[1] for x in rows))
        b = Counter((x[2] for x in rows))
        trans = Counter(((x[1], x[2]) for x in rows))
        nid_ = [i for i in pl[r] if i in arms.get('null', {}) and i in arms[a]]
        nr = [(i, jd(arms['null'][i], gold[i]), jd(arms[a][i], gold[i])) for i in nid_]
        S[f'{r}_對null'] = {'題數': len(nid_), 'null(等價提示)': dict(Counter((x[1] for x in nr))), '拿掉': dict(Counter((x[2] for x in nr))), '轉移': {f'{k[0]}→{k[1]}': v for k, v in Counter(((x[1], x[2]) for x in nr)).items() if k[0] != k[1]}, '變動題': [(i, x, y) for i, x, y in nr if x != y]}
        S[r] = {'題數': len(ids), 'control': dict(c), '拿掉': dict(b), '轉移': {f'{k[0]}→{k[1]}': v for k, v in trans.items() if k[0] != k[1]}, '變動題': [(i, x, y, arms['control'][i]['final']['value'], arms[a][i]['final']['value'], gold[i]) for i, x, y in rows if x != y]}
    if 'null' in arms:
        ids = [i for i in arms['null'] if i in arms['control']]
        rows = [(i, jd(arms['control'][i], gold[i]), jd(arms['null'][i], gold[i])) for i in ids]
        S['null'] = {'題數': len(ids), 'control': dict(Counter((x[1] for x in rows))), 'null': dict(Counter((x[2] for x in rows))), '轉移': {f'{k[0]}→{k[1]}': v for k, v in Counter(((x[1], x[2]) for x in rows)).items() if k[0] != k[1]}}
    use = {}
    for rid, nm, f in V.USER_RULES:
        if rid in (11, 12, 16, 17):
            ids = [i for i in pl[rid] if i in arms['control'] and f(P[i], '\n'.join(arms['control'][i]['A'].get('lines') or []))]
            use[rid] = {'用到': len(ids), '對錯拒': dict(Counter((jd(arms['control'][i], gold[i]) for i in ids)))}
    S['control用到'] = use
    (OUTD / '判分.json').write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding='utf-8')
    for k, v in S.items():
        v = {a: b for a, b in v.items() if a != '變動題'} if isinstance(v, dict) else v
        print(k, json.dumps(v, ensure_ascii=False))
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == '跑':
        cap = float(sys.argv[sys.argv.index('--上限') + 1]) if '--上限' in sys.argv else 0.3
        run(cap)
    elif cmd == '判分':
        judge()
    else:
        print(__doc__)
