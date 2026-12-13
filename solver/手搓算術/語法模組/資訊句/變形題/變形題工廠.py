# -*- coding: utf-8 -*-
import argparse, concurrent.futures as cf, contextlib, copy, json, pickle, random, re, sys, threading, time, urllib.error
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))
import 缺一塊全掃 as S
OUTD = HERE
JL = OUTD / '變形題.jsonl'
GENLOG = OUTD / '生成原始.jsonl'
READP = OUTD / '讀結果.json'
CACHE = OUTD / '讀題快取.jsonl'
RES = OUTD / 'result.json'
SEED = 20261127
N = 150
CAP = 650
_lk = threading.Lock()
ST = {'calls': 0, '429': 0, 'err': 0}
GEN_MODEL = 'openai/gpt-oss-20b'

def _post_groq(prompt, max_tokens, timeout):
    import json as _j, urllib.request as _u
    sys.path.insert(0, '__internal__/ai-call')
    import importlib
    pool = importlib.import_module('免費AI池')
    payload = {'model': GEN_MODEL, 'max_tokens': max_tokens, 'reasoning_effort': 'low', 'messages': [{'role': 'user', 'content': prompt}]}
    r = _u.Request(pool.base_url('groq') + '/chat/completions', data=_j.dumps(payload).encode(), headers={'Authorization': 'Bearer ' + pool.load('groq'), 'Content-Type': 'application/json', 'User-Agent': 'free-pool/1.0'})
    return _j.load(_u.urlopen(r, timeout=timeout))['choices'][0]['message']['content']

def groq(prompt, max_tokens, timeout=120, provider='groq'):
    sys.path.insert(0, '__internal__/ai-call')
    import importlib
    pool = importlib.import_module('免費AI池')
    for attempt in range(6):
        with _lk:
            if ST['calls'] >= CAP:
                raise RuntimeError('呼叫上限 650')
            ST['calls'] += 1
        try:
            if provider == 'groq':
                return _post_groq(prompt, max_tokens, timeout)
            return pool.ask(provider, prompt, max_tokens=max_tokens, timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                with _lk:
                    ST['429'] += 1
                time.sleep(60)
                continue
            with _lk:
                ST['err'] += 1
            if attempt >= 1:
                raise
            time.sleep(3)
        except Exception:
            with _lk:
                ST['err'] += 1
            if attempt >= 1:
                raise
            time.sleep(3)
    raise RuntimeError('429 重試用盡')
NUM = re.compile('\\d+\\s*/\\s*\\d+|\\d[\\d,]*(?:\\.\\d+)?')

def nums(text):
    out = []
    for m in NUM.findall(text):
        m = m.replace(',', '').replace(' ', '').rstrip('.')
        try:
            out.append(Fraction(m))
        except Exception:
            pass
    return out

def fr(s):
    return Fraction(str(s).replace(',', '').replace('%', '').strip())
GEN = 'You write variants of a grade-school math word problem. Original problem:\n\n"""{q}"""\n\nWrite TWO variants and return ONLY one JSON object, no other text:\n{{"a": {{"question": "...", "map": {{"old number": "new number", ...}}}}, "b": {{"question": "..."}}}}\n\nVariant a: change ONLY the digit numbers written in the problem (every digit number gets a new, different value; keep the wording identical otherwise). Choose new values so every division in the solution still comes out exact and the final answer is a positive whole number. "map" lists every old digit number in the original and its new value (plain digits, no commas or units).\nVariant b: change the people\'s names and the objects/things (keep their roles) and reorder sentences where it stays natural. All digit numbers must stay exactly the same. Do not add or drop any number.\n'

def pick():
    import pickle
    S.setup()
    import 範圍守門
    gold = S.X.load_gold()
    PR = pickle.loads(S.PKL.read_bytes())
    cand = []
    for p in sorted(PR, key=lambda s: int(s.split('-')[-1])):
        P = PR[p]
        if not 範圍守門.可用(p, P['q']):
            continue
        b = P['基準']['嚴']
        if b['status'] != 'ok' or 'v7' not in P['源']:
            continue
        A = P['源']['v7']['A']
        if A['status'] != 'ok' or S.judge(A['value'], gold[p]) != '對' or (not A['objs']):
            continue
        if len(P['q']) > 900:
            continue
        cand.append(p)
    random.Random(SEED).shuffle(cand)
    return (PR, gold, cand[:N], len(cand))

def sub_objs(objs, mapping):
    used = set()

    def rep(x, keys):
        if isinstance(x, dict):
            return {k: rep(v, keys) if k == '參數' else v for k, v in x.items()}
        if isinstance(x, list):
            return [rep(i, keys) for i in x]
        if isinstance(x, str):
            try:
                f = Fraction(x)
            except Exception:
                return x
            n = None
            if f in keys:
                used.add(f)
                n = mapping[f]
            elif f < 0 and -f in keys:
                used.add(-f)
                n = -mapping[-f]
            elif pct and f * 100 in keys:
                used.add(f * 100)
                n = mapping[f * 100] / 100
            if n is not None:
                return str(n.numerator) if n.denominator == 1 else f'{n.numerator}/{n.denominator}'
        return x
    out = []
    for o in objs:
        t = o.get('原文') or ''
        pct = '%' in t or 'percent' in t.lower()
        keys = set(nums(t))
        keys = {k for k in keys if k in mapping}
        if keys:
            o2 = rep(o, keys)

            def tok(m):
                try:
                    f = Fraction(m.group(0).replace(',', '').replace(' ', ''))
                except Exception:
                    return m.group(0)
                if f in keys:
                    n = mapping[f]
                    return str(n.numerator) if n.denominator == 1 else f'{n.numerator}/{n.denominator}'
                return m.group(0)
            o2['原文'] = NUM.sub(tok, t)
            out.append(o2)
        else:
            out.append(o)
    return (out, used)

def cmd_gen(a):
    PR, gold, ids, ncand = pick()
    print('候選', ncand, '取', len(ids), flush=True)
    done = {}
    if GENLOG.exists():
        for l in GENLOG.read_text(encoding='utf-8').splitlines():
            d = json.loads(l)
            done[d['pid']] = d
    todo = [p for p in ids if p not in done]

    def one(p):
        t = groq(GEN.format(q=PR[p]['q']), 2500)
        return {'pid': p, 'raw': t}
    with cf.ThreadPoolExecutor(a.並行) as ex:
        futs = {ex.submit(one, p): p for p in todo}
        for f in cf.as_completed(futs):
            try:
                d = f.result()
            except Exception as e:
                d = {'pid': futs[f], 'raw': '', 'err': str(e)[:150]}
            with open(GENLOG, 'a', encoding='utf-8') as fh:
                fh.write(json.dumps(d, ensure_ascii=False) + '\n')
    print('生成呼叫', ST, flush=True)
    done = {}
    for l in GENLOG.read_text(encoding='utf-8').splitlines():
        d = json.loads(l)
        done[d['pid']] = d
    stat = {'a_收': 0, 'b_收': 0}
    drop = {}
    rows = []

    def dropc(t, why):
        drop[t + ':' + why] = drop.get(t + ':' + why, 0) + 1
    for p in ids:
        P = PR[p]
        raw = (done.get(p) or {}).get('raw', '')
        m = re.search('\\{.*\\}', raw, re.S)
        try:
            j = json.loads(m.group(0))
        except Exception:
            dropc('a', 'JSON壞')
            dropc('b', 'JSON壞')
            continue
        oldn = nums(P['q'])
        A = P['源']['v7']['A']
        try:
            qb = j['b']['question']
            if sorted(nums(qb)) != sorted(oldn):
                dropc('b', '數字不符')
            elif qb.strip() == P['q'].strip():
                dropc('b', '沒變')
            else:
                rows.append({'id': f'{p}-b', '原題': p, '型': 'b', 'q': qb, '答': str(gold[p]).replace(',', ''), '原q': P['q']})
        except Exception:
            dropc('b', '欄位壞')
        try:
            qa = j['a']['question']
            if not oldn:
                dropc('a', '原題無數字')
                continue
            newn = nums(qa)
            if len(newn) != len(oldn):
                dropc('a', '數字個數不符')
                continue
            mp = {}
            bad = False
            for o_, n_ in zip(oldn, newn):
                if mp.setdefault(o_, n_) != n_:
                    bad = True
            if bad:
                dropc('a', '同數換成不同值')
                continue
            mm = {}
            for k, v in (j['a'].get('map') or {}).items():
                try:
                    mm[fr(k)] = fr(v)
                except Exception:
                    pass
            if any((mp.get(k) != v for k, v in mm.items() if k in mp)):
                dropc('a', '自報map與對位不符')
                continue
            if all((k == v for k, v in mp.items())):
                dropc('a', '沒換')
                continue
            if sorted(newn) != sorted((mp[x] for x in oldn)):
                dropc('a', '數字集合不符')
                continue
            newobjs, used = sub_objs(A['objs'], mp)
            changed = {k for k in mp if mp[k] != k}
            if not changed <= used:
                dropc('a', '有數換不進資訊句')
                continue
            r = S.B.solve(newobjs)
            if r['status'] != 'ok':
                dropc('a', '程式腦算不出')
                continue
            v = Fraction(r['value'])
            if v.denominator != 1 or v <= 0:
                dropc('a', '非正整數')
                continue
            rows.append({'id': f'{p}-a', '原題': p, '型': 'a', 'q': qa, '答': str(v), '原q': P['q'], '數字對應': {str(k): str(v2) for k, v2 in mp.items()}})
        except Exception as e:
            dropc('a', '欄位壞')
    with open(JL, 'w', encoding='utf-8') as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + '\n')
    gen = {'候選池': ncand, '取題': len(ids), '收a': sum((r['型'] == 'a' for r in rows)), '收b': sum((r['型'] == 'b' for r in rows)), '丟': drop, '呼叫': ST}
    (OUTD / '生成統計.json').write_text(json.dumps(gen, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(gen, ensure_ascii=False))
PROV = ['nvidia']

def setup_read(provider='nvidia', cache=None):
    import contextlib
    PROV[0] = provider
    S.setup()
    R = S.R

    class _G:

        @staticmethod
        def chat(messages, model='flash', max_tokens=1500, who=None, reasoning=None, **k):
            prompt = '\n\n'.join((m['content'] for m in messages))
            t = groq(prompt, 3500, provider=PROV[0])
            if not (t or '').strip():
                raise RuntimeError('空白')
            return (t.strip(), 0.0, PROV[0])
    R.ds = _G()
    R._ds_lock = contextlib.nullcontext()
    R.CACHE = cache or CACHE
    R._cache = None
    R.use_prompt('v7')
    S._wrap_guards()
    R._未用資訊.set(S.MODE)
    return R
CTRLP = OUTD / '對照讀結果.json'
GP = OUTD / 'google小樣讀結果.json'

def cmd_gsmall(a):
    R = setup_read('google', OUTD / '讀題快取_google.jsonl')
    rows = [json.loads(l) for l in JL.read_text(encoding='utf-8').splitlines()]
    by = {}
    for r in rows:
        by.setdefault(r['原題'], {})[r['型']] = r
    pids = sorted((p for p, v in by.items() if len(v) == 2))
    random.Random(SEED).shuffle(pids)
    pids = pids[:a.題數]
    items = []
    for p in pids:
        items += [('o-' + p, by[p]['a']['原q']), ('a-' + p, by[p]['a']['q']), ('b-' + p, by[p]['b']['q'])]
    done = json.loads(GP.read_text(encoding='utf-8')) if GP.exists() else {}

    def one(it):
        i, q = it
        x = R.read_once_ext('g-' + i, 'A', R.sentences(q))
        return (i, S.slim(x) | {'err': (x.get('rec') or {}).get('err')})
    with cf.ThreadPoolExecutor(a.並行) as ex:
        for f in cf.as_completed([ex.submit(one, it) for it in items if it[0] not in done]):
            try:
                i, d = f.result()
                done[i] = d
            except Exception as e:
                print('fail', str(e)[:80], flush=True)
    GP.write_text(json.dumps(done, ensure_ascii=False), encoding='utf-8')
    print('讀完', len(done), ST)

def cmd_ctrl(a):
    R = setup_read()
    rows = [json.loads(l) for l in JL.read_text(encoding='utf-8').splitlines()]
    src = {}
    for r in rows:
        src[r['原題']] = r['原q']
    done = json.loads(CTRLP.read_text(encoding='utf-8')) if CTRLP.exists() else {}
    todo = [p for p in src if p not in done]

    def one(p):
        x = R.read_once_ext('ctrl-' + p, 'A', R.sentences(src[p]))
        return (p, S.slim(x) | {'err': (x.get('rec') or {}).get('err')})
    n = 0
    with cf.ThreadPoolExecutor(a.並行) as ex:
        for f in cf.as_completed([ex.submit(one, p) for p in todo]):
            try:
                p, d = f.result()
                done[p] = d
            except Exception:
                pass
            n += 1
            if n % 30 == 0:
                CTRLP.write_text(json.dumps(done, ensure_ascii=False), encoding='utf-8')
                print(n, len(todo), ST, flush=True)
    CTRLP.write_text(json.dumps(done, ensure_ascii=False), encoding='utf-8')
    print('讀完', len(done), ST)

def cmd_read(a):
    R = setup_read()
    rows = [json.loads(l) for l in JL.read_text(encoding='utf-8').splitlines()]
    done = json.loads(READP.read_text(encoding='utf-8')) if READP.exists() else {}
    todo = [r for r in rows if r['id'] not in done]

    def one(r):
        sents = R.sentences(r['q'])
        x = R.read_once_ext('var-' + r['id'], 'A', sents)
        return (r['id'], S.slim(x) | {'err': (x.get('rec') or {}).get('err')})
    n = 0
    with cf.ThreadPoolExecutor(a.並行) as ex:
        futs = [ex.submit(one, r) for r in todo]
        for f in cf.as_completed(futs):
            try:
                i, d = f.result()
                done[i] = d
            except Exception as e:
                pass
            n += 1
            if n % 30 == 0:
                READP.write_text(json.dumps(done, ensure_ascii=False), encoding='utf-8')
                print(n, len(todo), ST, flush=True)
    READP.write_text(json.dumps(done, ensure_ascii=False), encoding='utf-8')
    print('讀完', len(done), ST)

def cmd_judge(a):
    rows = {json.loads(l)['id']: json.loads(l) for l in JL.read_text(encoding='utf-8').splitlines()}
    done = json.loads(READP.read_text(encoding='utf-8'))
    gen = json.loads((OUTD / '生成統計.json').read_text(encoding='utf-8'))
    cnt = {t: {'對': 0, '錯': 0, '拒': 0, '未讀': 0} for t in 'ab'}
    wrong = []
    for i, r in rows.items():
        d = done.get(i)
        t = r['型']
        if d is None or d.get('err'):
            cnt[t]['未讀'] += 1
            continue
        if d['status'] != 'ok':
            cnt[t]['拒'] += 1
            continue
        j = S.judge(d['value'], r['答'])
        cnt[t][j] += 1
        r['讀值'] = d['value']
        if j == '錯':
            wrong.append((r, d))
    PRP = pickle.loads(S.PKL.read_bytes())
    out = {'作者': 'Claude子代理-變形題', '日期': '2026-11-27', '生成': gen, '判分': cnt, '呼叫': ST, '原題基準': '選題條件＝原題 v7 A 讀已答對，故原題對率＝100%（選擇偏誤，非全體）'}
    for t in 'ab':
        c = cnt[t]
        n = sum(c.values())
        out[f'{t}_對率'] = round(c['對'] / (n - c['未讀']), 3) if n - c['未讀'] else None
        out[f'{t}_掉成'] = round(1 - c['對'] / (n - c['未讀']), 3) if n - c['未讀'] else None
    out['原對變錯例'] = [{'id': r['id'], '原句': r['原q'], '新句': r['q'], '標答': r['答'], '讀值': r['讀值'], '原讀法': PRP[r['原題']]['源']['v7']['A']['lines'], '新讀法': d['lines']} for r, d in wrong[:8]]
    RES.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '原對變錯例'}, ensure_ascii=False))

def cmd_judge2(a):
    rows = {json.loads(l)['id']: json.loads(l) for l in JL.read_text(encoding='utf-8').splitlines()}
    done = json.loads(READP.read_text(encoding='utf-8'))
    ctrl = json.loads(CTRLP.read_text(encoding='utf-8'))
    gen = json.loads((OUTD / '生成統計.json').read_text(encoding='utf-8'))
    S.setup()
    gold = S.X.load_gold()
    PRP = pickle.loads(S.PKL.read_bytes())

    def jd(d, ans):
        if d is None or d.get('err'):
            return '未讀'
        if d['status'] != 'ok':
            return '拒'
        return S.judge(d['value'], ans)
    cj = {p: jd(d, str(gold[p]).replace(',', '')) for p, d in ctrl.items()}
    cnt = {t: {'對': 0, '錯': 0, '拒': 0, '未讀': 0} for t in 'ab'}
    pair = {t: {'對': 0, '錯': 0, '拒': 0, '未讀': 0} for t in 'ab'}
    ex_wrong, ex_ref = ([], [])
    for i, r in rows.items():
        t = r['型']
        j = jd(done.get(i), r['答'])
        cnt[t][j] += 1
        if cj.get(r['原題']) == '對':
            pair[t][j] += 1
            item = {'id': i, '原句': r['q'] and r['原q'], '新句': r['q'], '標答': r['答'], '新讀值': (done.get(i) or {}).get('value'), '新拒因': (done.get(i) or {}).get('拒答原因'), '原讀法(同讀題模型)': ctrl[r['原題']]['lines'], '新讀法': (done.get(i) or {}).get('lines')}
            (ex_wrong if j == '錯' else ex_ref if j == '拒' else []).append(item)
    cc = {k: sum((1 for v in cj.values() if v == k)) for k in ('對', '錯', '拒', '未讀')}
    out = {'作者': 'Claude子代理-變形題', '日期': '2026-11-27', '生成': gen, '讀題模型': '輝達 NIM（v7 提示約 1 萬 token，超過 groq 8000 TPM，groq 讀不了）；出題＝groq gpt-oss-20b（120b 今日 TPD 20 萬已用完）', '判分_全部變形題': cnt, '判分_只算原題用同模型也讀對的': pair, '對照_同模型讀原題': cc, '原題DeepSeek基準': '選題條件＝原題 v7 A（DeepSeek 讀）已答對，故為 100%（選擇偏誤）', '呼叫': ST}
    for t in 'ab':
        c = pair[t]
        n = sum(c.values())
        out[f'{t}_配對對率'] = round(c['對'] / n, 3) if n else None
        out[f'{t}_配對掉成'] = round(1 - c['對'] / n, 3) if n else None
        out[f'{t}_配對錯率_已答中'] = round(c['錯'] / (c['對'] + c['錯']), 3) if c['對'] + c['錯'] else None
    out['原對變錯例'] = ex_wrong[:8]
    out['原對變拒例'] = ex_ref[:3]
    RES.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('原對變錯例', '原對變拒例')}, ensure_ascii=False))
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['出', '讀', '判', '對照', '小樣'])
    ap.add_argument('--題數', type=int, default=22)
    ap.add_argument('--並行', type=int, default=4)
    a = ap.parse_args()
    {'出': cmd_gen, '讀': cmd_read, '判': cmd_judge2, '對照': cmd_ctrl, '小樣': cmd_gsmall}[a.cmd](a)
