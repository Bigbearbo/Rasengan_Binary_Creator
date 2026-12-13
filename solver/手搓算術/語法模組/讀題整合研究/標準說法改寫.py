# -*- coding: utf-8 -*-
import collections, hashlib, json, queue, random, re, sys, threading, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ai-call')
import 考v2_程式讀題 as X
import 建考卷v2 as B
PV = 'v0.4'
CACHE = HERE / '標準說法改寫_回覆.jsonl'
STD = 'Allowed sentence patterns (S, T = a person or thing; N, K = numbers copied exactly from the problem; X, Y = nouns):\n1. S has N X.                              e.g. Tom has 12 apples.\n2. There are N X.                          e.g. There are 400 students.\n3. S has N more X than T.                  e.g. Ann has 5 more apples than Tom.\n4. S has N fewer X than T.                 e.g. Ann has 5 fewer apples than Tom.\n5. S has K times as many X as T.           e.g. Ann has 3 times as many apples as Tom.\n6. S has twice / half as many X as T.      e.g. Ann has half as many apples as Tom.\n7. S has N more X than twice the number of X T has.   e.g. Ann has 2 more apples than twice the number of apples Tom has.\n8. Each Y has N X.                         e.g. Each box has 6 pencils.\n9. S buys N more X.                        e.g. Tom buys 5 more apples.\n10. S eats / uses / loses / gives away N X.   e.g. Tom gives away 5 apples.\n11. S has $N. / S spends $N.               e.g. Tom has $50. Tom spends $20.\n12. S spends N minutes on Y.               e.g. Tom spends 15 minutes on math.\n13. S is N years old. / S is N years older than T. / S is twice as old as T.\n14. Each X costs $N. / S earns $N per hour. / S reads N X per day.   (prices and rates: keep this exact shape)\n15. N of the X are Y. / The rest are Y.    e.g. 120 students take dance. The rest take music.\n16. Question (last sentence only), e.g.: How many X does S have? / How many X does S have now? / How many X are left? /\n    How many X do they have in total? / How many more X does S have than T? / How old is S? / How much money does S spend?'
EXAMPLES = [('Lizzie has half as many crayons as Bobbie. Bobbie has three times as many crayons as Billie. If Billie has 18 crayons, how many crayons does Lizzie have?', 'Billie has 18 crayons. Bobbie has three times as many crayons as Billie. Lizzie has half as many crayons as Bobbie. How many crayons does Lizzie have?'), ('Susan has 21 cats and Bob has 3 cats. If Susan gives Robert 4 of her cats, how many more cats does Susan have than Bob?', 'Susan has 21 cats. Bob has 3 cats. Susan gives away 4 cats. How many more cats does Susan have than Bob?'), ('Bill has 6 times as many nuts as Harry, and Harry has twice as many nuts as Sue. If Sue has 48 nuts, how many do Bill and Harry have combined?', 'Sue has 48 nuts. Harry has twice as many nuts as Sue. Bill has 6 times as many nuts as Harry. How many nuts do Bill and Harry have in total?')]
PROMPT = 'Rewrite the math word problem below using ONLY short standard sentences, one fact per sentence.\n{std}\n\nRules (strict):\n- Copy EVERY number exactly as written (same digits, or the same number word like "three", "half", "twice", "dozen"). Do not add any number, do not drop any number, do not compute anything.\n- Keep the same people, the same nouns and units, and the same question (same unknown). Use names instead of he/she/they.\n- One fact per sentence. Put the facts in time order. The question is the last sentence and must start with "How".\n- Do not solve the problem. Do not add hints or partial results.\nReturn ONLY JSON: {{"rewrite": "..."}}\n\nExamples:\n{ex}\n\nProblem:\n{q}'

def 提示(q):
    ex = '\n'.join((f"Problem: {a}\nJSON: {json.dumps({'rewrite': b})}" for a, b in EXAMPLES))
    return PROMPT.format(std=STD, ex=ex, q=q)

def 解析(txt):
    txt = re.sub('<think>.*?</think>', '', txt or '', flags=re.S)
    m = re.search('\\{.*\\}', txt, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0)).get('rewrite')
    except Exception:
        r = re.search('"rewrite"\\s*:\\s*"((?:[^"\\\\]|\\\\.)*)"', m.group(0))
        return json.loads('"' + r.group(1) + '"') if r else None
ORDER = ['nvidia', 'groq', 'openrouter']
OR_MODEL = 'nvidia/nemotron-3-ultra-550b-a55b:free'
GAP = {'nvidia': 3.2, 'groq': 30.0, 'openrouter': 6.0}
bench = {}
used = collections.Counter()
fails = collections.Counter()
_lock = threading.Lock()

def _groq(prompt):
    import urllib.request
    import 免費AI池 as pool
    body = json.dumps({'model': 'openai/gpt-oss-120b', 'max_tokens': 3000, 'reasoning_effort': 'low', 'messages': [{'role': 'user', 'content': prompt}]}).encode()
    r = urllib.request.Request(pool.base_url('groq') + '/chat/completions', data=body, headers={'Authorization': 'Bearer ' + pool.load('groq'), 'Content-Type': 'application/json', 'User-Agent': 'free-pool/1.0'})
    resp = urllib.request.urlopen(r, timeout=90)
    d = json.load(resp)
    try:
        u = d.get('usage') or {}
        with open(Path(pool.HERE) / '免費AI池-用量.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M:%S'), '服務': 'groq', '模型': 'openai/gpt-oss-120b', 'tokens': u.get('total_tokens'), 'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens')}, ensure_ascii=False) + '\n')
        pool.write_usage('groq', resp.headers)
    except (OSError, ValueError):
        pass
    return d['choices'][0]['message']['content'] or ''

def _openrouter(prompt):
    sys.path.insert(0, '__internal__/openrouter-worker')
    import worker
    rec, _ = worker.run({'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 2500, 'model': OR_MODEL, 'data_classification': 'public_or_synthetic'})
    if not rec.get('success'):
        raise RuntimeError(str(rec.get('error'))[:200])
    ch = (rec.get('response') or {}).get('choices') or [{}]
    return (ch[0].get('message') or {}).get('content') or ''

def 叫(prov, prompt):
    if prov == 'groq':
        return ('groq/gpt-oss-120b', _groq(prompt))
    if prov == 'openrouter':
        return ('openrouter/' + OR_MODEL, _openrouter(prompt))
    import 免費AI池 as pool
    ms = [m for m in pool.NIM_ROTATE if bench.get(m, 0) < time.time()]
    if not ms:
        raise RuntimeError('NIM 三模型都在停叫')
    m = ms[0] if random.random() < 0.7 else random.choice(ms)
    try:
        return (m, pool.ask('nvidia', prompt, model=m, max_tokens=1500, timeout=60))
    except Exception:
        with _lock:
            bench[m] = time.time() + 600
        raise

def _key(q, model_slot):
    return hashlib.sha1(f'{PV}|{model_slot}|{q}'.encode('utf-8')).hexdigest()[:16]

def 快取():
    c = {}
    if CACHE.exists():
        for line in open(CACHE, encoding='utf-8'):
            r = json.loads(line)
            c[r['鍵']] = r
    return c

def 驗收(orig, rw):
    if not rw or len(rw) < 15:
        return '空或太短'
    if B.數字(rw) != B.數字(orig):
        return '數字多重集合不同'
    ow = set(re.findall('[a-z]+', orig.lower()))
    if any((w in B.RHINT and w not in ow for w in re.findall('[a-z]+', rw.lower()))):
        return '加了算式提示'
    qn = lambda t: sum((w in B.QUANT - {'each', 'per', 'rest'} for w in re.findall('[a-z]+', t.lower())))
    if qn(rw) > qn(orig):
        return '量詞變多（可能改題意）'
    need = B.所求名詞(orig)
    qs = B.問句(rw).lower()
    roots = set().union(*([B.詞形(w) for w in re.findall("[a-z'-]+", qs)] or [set()]))
    for n in need:
        if not B.詞形(n) & roots:
            return '所求名詞不在問句'
    if not B.句(rw)[-1].rstrip().endswith('?'):
        return '最後一句不是問句'
    qo = B.問句(orig).lower()
    for w in ('percent', 'how much', 'how tall', 'how old', 'how long', 'how far', 'fraction', 'ratio', 'average'):
        if (w in qo) != (w in qs):
            return '問句種類變了'
    cmp_ = lambda t: sum((w in ('more', 'fewer', 'less', 'additional', 'extra', 'another', 'older', 'younger', 'taller', 'shorter') for w in re.findall('[a-z]+', t.lower())))
    if cmp_(rw) < cmp_(orig):
        return '比較詞變少（可能改題意）'
    return None

def _式(line):
    return line.split('. "')[0]

def 讀全(rw, a):
    if not str(a.get('路由', '')).startswith('逐句多路'):
        return None
    ls = [_式(x) for x in a.get('lines') or [] if not _式(x).startswith('ask(')]
    have = B.數字(' '.join(ls))
    need = B.數字(' '.join((s for s in B.句(rw) if not s.rstrip().endswith('?'))))
    miss = need - have
    if miss:
        return '數字沒進讀法：' + ','.join(sorted(miss))
    names = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', rw)} - {'each', 'how', 'there', 'the', 'a', 'an'}
    for x in ls:
        m = re.match('\\w+\\(([^)]*)\\)', x)
        if not m:
            continue
        for f in m.group(1).split(',')[1:3]:
            toks = f.strip().split()
            if len(toks) > 1 and any((t in names for t in toks)):
                return '讀法單位混了人名：' + x[:60]
    return None

def 改寫解(q, cache, mode, log):
    tried = []
    provs = ORDER[:]
    random.shuffle(provs)
    n = 0
    for slot in provs:
        if n >= 2:
            break
        k = _key(q, slot)
        rec = cache.get(k)
        if rec is None and bench.get(slot, 0) > time.time():
            continue
        n += 1
        if rec is None:
            if mode == '只快取':
                tried.append({'家': slot, '拒因': '無快取'})
                continue
            rec = 工作池.submit(slot, q, k)
            cache[k] = rec
        rw = rec.get('改寫')
        if rec.get('錯誤'):
            tried.append({'家': slot, '模型': rec.get('模型'), '拒因': '呼叫失敗：' + rec['錯誤'][:80]})
            continue
        bad = 驗收(q, rw)
        if bad:
            tried.append({'家': slot, '模型': rec.get('模型'), '拒因': bad, '改寫': rw})
            continue
        a = X.主線(rw)
        if a['status'] != 'ok':
            tried.append({'家': slot, '模型': rec.get('模型'), '拒因': '程式讀不出：' + str(a.get('逐句多路拒因') or a['路由'])[:80], '改寫': rw})
            continue
        bad = 讀全(rw, a)
        if bad:
            tried.append({'家': slot, '模型': rec.get('模型'), '拒因': '讀全守門：' + bad, '改寫': rw, 'lines': a.get('lines')})
            continue
        return {'status': 'ok', 'value': a['value'], '路由': '標準說法改寫→' + a['路由'], '改寫': rw, '模型': rec.get('模型'), 'lines': a.get('lines'), '試': tried}
    return {'status': 'refused', 'value': None, '路由': '標準說法改寫拒', '試': tried}

class _Pool:

    def __init__(self):
        self.q = {p: queue.Queue() for p in ORDER}
        self.started = False

    def start(self):
        if self.started:
            return
        self.started = True
        for p in ORDER:
            threading.Thread(target=self._run, args=(p,), daemon=True).start()

    def _run(self, prov):
        last = 0.0
        while True:
            q, k, box = self.q[prov].get()
            gap = GAP[prov] + random.uniform(0, 2.0) - (time.time() - last)
            if gap > 0:
                time.sleep(gap)
            last = time.time()
            rec = {'鍵': k, '版': PV, '家': prov, '題文': q[:80], 't': time.strftime('%H:%M:%S')}
            if bench.get(prov, 0) > time.time():
                rec['錯誤'] = '停叫中'
            else:
                try:
                    m, txt = 叫(prov, 提示(q))
                    rec['模型'], rec['改寫'] = (m, 解析(txt))
                    with _lock:
                        used[m] += 1
                    if rec['改寫'] is None:
                        rec['錯誤'] = '解析不到 JSON：' + (txt or '')[:120]
                except Exception as e:
                    rec['錯誤'] = f'{type(e).__name__}: {str(e)[:150]}'
                    with _lock:
                        fails[f'{prov}:{type(e).__name__}'] += 1
                        if prov != 'nvidia':
                            bench[prov] = time.time() + 600
            if not rec.get('錯誤', '').startswith('停叫中'):
                with _lock, open(CACHE, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            box.put(rec)

    def submit(self, prov, q, k):
        self.start()
        box = queue.Queue()
        self.q[prov].put((q, k, box))
        return box.get()
工作池 = _Pool()

def 組題(half):
    if half == 'C':
        exam = json.loads((HERE / '考卷v3_保留C.json').read_text(encoding='utf-8'))
        keep = {x['原'] for x in exam['題']}
    else:
        sp = json.loads((HERE / '考卷v2_AB切分.json').read_text(encoding='utf-8'))
        keep = set(sp[half])
        exam = json.loads((HERE / '考卷v2.json').read_text(encoding='utf-8'))
    moth = {m['id']: m for m in exam['母題']}
    return [(p, '原', moth[p]['原題'], moth[p]['標答'], p) for p in sorted(keep, key=lambda s: int(s.split('-')[1]))] + [(x['id'], '改', x['改寫'], x['標答'], x['原']) for x in exam['題'] if x['原'] in keep]

def main():
    half = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else ''
    X.M.說法正規化強制 = True
    rows = 組題(half)
    cache = 快取()
    t0 = time.time()
    base = {rid: X.主線(q) for rid, _, q, _, _ in rows}
    print('主線先讀完', round(time.time() - t0), flush=True)
    per, lock = ({}, threading.Lock())

    def one(row):
        rid, typ, q, g, mo = row
        a = base[rid]
        r = {'型': typ, '母': mo, '標答': g, '主線': {'判': X.judge(a['status'], a['value'], g), 'value': a['value'], '路由': a['路由']}}
        if a['status'] == 'ok':
            r['接後'] = dict(r['主線'])
        else:
            b = 改寫解(q, cache, mode, None)
            r['接後'] = {'判': X.judge(b['status'], b['value'], g), 'value': b['value'], '路由': b['路由']}
            r['改寫器'] = b
        with lock:
            per[rid] = r
            if len(per) % 10 == 0:
                print(len(per), '/', len(rows), round(time.time() - t0), flush=True)
    ths = []
    todo = list(rows)
    random.Random(355).shuffle(todo)
    sem = threading.Semaphore(6)

    def wrap(row):
        with sem:
            one(row)
    for row in todo:
        t = threading.Thread(target=wrap, args=(row,))
        t.start()
        ths.append(t)
    for t in ths:
        t.join()
    out = {'作者': 'Claude 分身-#355標準說法改寫器', '日期': time.strftime('%Y-%m-%d'), '組': half, '提示版': PV, '題數': len(rows), '秒': round(time.time() - t0), '模型成功': dict(used), '模型失敗': dict(fails)}
    for typ in ('原', '改'):
        for k in ('主線', '接後'):
            out[f'{typ}_{k}'] = dict(collections.Counter((r[k]['判'] for r in per.values() if r['型'] == typ)))
        keep = [r for r in per.values() if r['型'] == '改' and per[r['母']]['主線']['判'] == '對'] if typ == '改' else []
        if keep:
            for k in ('主線', '接後'):
                s = sum((r[k]['判'] == '對' for r in keep))
                out[f'原對→改寫仍對_{k}'] = f'{s}/{len(keep)}（{s / len(keep):.0%}）'
    out['對變錯'] = sorted((k for k, r in per.items() if r['主線']['判'] == '對' and r['接後']['判'] != '對'))
    out['新錯'] = sorted((k for k, r in per.items() if r['主線']['判'] != '錯' and r['接後']['判'] == '錯'))
    out['新對'] = sorted((k for k, r in per.items() if r['主線']['判'] != '對' and r['接後']['判'] == '對'))
    out['改寫器拒因'] = dict(collections.Counter((t['拒因'].split('：')[0] for r in per.values() if '改寫器' in r for t in r['改寫器'].get('試', []))))
    out['逐題'] = dict(sorted(per.items()))
    (HERE / f'result_標準說法改寫_{half}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '逐題'}, ensure_ascii=False, default=str))
if __name__ == '__main__':
    main()
