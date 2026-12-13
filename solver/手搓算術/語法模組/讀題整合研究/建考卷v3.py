# -*- coding: utf-8 -*-
import collections, json, random, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD / '資訊句'))
sys.path.insert(0, '__internal__/ai-call')
import 範圍守門
N_MOTHER = 150
SEED = 20261128
CACHE = HERE / '考卷v3_回覆.jsonl'
OUT = HERE / '考卷v3_保留C.json'
POOL = HERE / '考卷v3_母題池.json'
V2 = HERE / '考卷v2.json'

def 官方():
    off = {}
    for i, x in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        d = json.loads(x)
        off[f'train-{i}'] = (d['question'], d['answer'].split('####')[-1].strip().replace(',', ''))
    return off

def 掃池():
    for q in (MOD, MOD / '資訊句', MOD / '句法讀題', HERE):
        sys.path.insert(0, str(q))
    import 逐句多路 as M
    import 考v2_程式讀題 as X2
    off = 官方()
    w109 = json.loads((HERE / 'W109關係普查_全量.json').read_text(encoding='utf-8'))['逐題']
    w950 = {p for p, v in w109.items() if v['證書'] != 'closed_source'}
    out, t0 = ({}, time.time())
    for n, (p, (q, g)) in enumerate(off.items()):
        if not 範圍守門.可用(p, q):
            continue
        r = {'W109有表未證書': p in w950}
        for on in (False, True):
            M.說法正規化強制 = on
            try:
                a = X2.主線(q)
                r['開' if on else '關'] = [X2.judge(a['status'], a['value'], g), a['路由']]
            except Exception as e:
                r['開' if on else '關'] = ['例外', f'{type(e).__name__}: {str(e)[:80]}']
        out[p] = r
        if n % 500 == 0:
            print('掃池', n, round(time.time() - t0), flush=True)
    M.說法正規化強制 = None
    POOL.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    return out

def 母題():
    pool = json.loads(POOL.read_text(encoding='utf-8'))
    v2 = {m['id'] for m in json.loads(V2.read_text(encoding='utf-8'))['母題']}
    both = lambda r: r['關'][0] == '對' and r['開'][0] == '對'
    a = sorted([p for p, r in pool.items() if r['W109有表未證書'] and both(r) and (p not in v2)], key=lambda s: int(s.split('-')[1]))
    b1 = [p for p, r in pool.items() if not r['W109有表未證書'] and both(r) and (p not in v2)]
    b2 = [p for p, r in pool.items() if not r['W109有表未證書'] and r['開'][0] == '對' and (not both(r)) and (p not in v2)]
    rng = random.Random(SEED)
    need = N_MOTHER - len(a)
    pick = [(p, 'W109有表未證書／關開都對') for p in a]
    s1 = rng.sample(sorted(b1), min(need, len(b1)))
    pick += [(p, '其他train／主線關開都對／' + pool[p]['開'][1]) for p in s1]
    need -= len(s1)
    if need > 0:
        pick += [(p, '其他train／主線開才對／' + pool[p]['開'][1]) for p in rng.sample(sorted(b2), min(need, len(b2)))]
    return (pick, {'W109關開都對（未扣v2）': sum((r['W109有表未證書'] and both(r) for r in pool.values())), '其他關開都對可選': len(b1), '其他開才對可選': len(b2), '扣掉v2母題': len(v2)})
NUMW = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion half halves twice thrice double doubled triple tripled quadruple quarter quarters third thirds dozen dozens once first second fourth fifth sixth seventh eighth ninth tenth'.split()
NUMW_RE = re.compile('\\b(' + '|'.join(NUMW) + ')\\b', re.I)
DIG_RE = re.compile('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?')
STOP = set('the a an of in on at to for and or is are was were be been do does did will would can could should how many much more less what which who whom total all altogether in all he she they it his her their them him its this that these those there if then each every per has have had get gets got make makes made need needs left remaining now still also than as by with from into after before so total amount number find calculate determine combined together money worth cost spend spent pay paid'.split())

def 數字_原字(t):
    ds = [x.replace(',', '') for x in DIG_RE.findall(t)]
    t2 = DIG_RE.sub(' ', t)
    ws = [w.lower() for w in NUMW_RE.findall(t2)]
    return collections.Counter(ds + ws)
UNITS = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
TENS = {w: 10 * i for i, w in enumerate('_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()) if w != '_'}
SCALE = {'hundred': 100, 'thousand': 1000, 'million': 10 ** 6, 'billion': 10 ** 9}
ORDFRAC = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'fourth': 4, 'fourths': 4, 'quarter': 4, 'quarters': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
MULTW = {'twice': 2, 'double': 2, 'doubled': 2, 'thrice': 3, 'triple': 3, 'tripled': 3, 'quadruple': 4, 'dozen': 12, 'dozens': 12, 'once': 1}
TOK_RE = re.compile('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?|[a-z]+', re.I)

def 數字(t):
    from fractions import Fraction
    toks = [x.lower() for x in TOK_RE.findall(t.replace('-', ' '))]
    out, i = ([], 0)
    while i < len(toks):
        w = toks[i]
        if w[0].isdigit():
            s = w.replace(',', '')
            try:
                out.append(Fraction(s))
            except (ValueError, ZeroDivisionError):
                out.append(s)
            i += 1
            continue
        if w in UNITS or w in TENS or (w in ('a', 'an') and i + 1 < len(toks) and (toks[i + 1] in SCALE)):
            total, cur, j = (0, 0, i)
            while j < len(toks):
                x = toks[j]
                if x in UNITS:
                    cur += UNITS[x]
                elif x in TENS:
                    cur += TENS[x]
                elif x in ('a', 'an') and j == i:
                    cur += 1
                elif x in SCALE:
                    cur = max(cur, 1) * SCALE[x]
                    if SCALE[x] >= 1000:
                        total, cur = (total + cur, 0)
                elif x == 'and' and j + 1 < len(toks) and (toks[j + 1] in UNITS or toks[j + 1] in TENS) and (total or cur >= 100):
                    pass
                else:
                    break
                j += 1
            n = total + cur
            if j < len(toks) and toks[j] in ORDFRAC and (n >= 1):
                out.append(Fraction(n, ORDFRAC[toks[j]]))
                j += 1
            elif j < len(toks) and toks[j] in ('dozen', 'dozens'):
                out += [Fraction(n), Fraction(12)]
                j += 1
            else:
                out.append(Fraction(n))
            i = j
            continue
        if w in ORDFRAC:
            out.append(Fraction(1, ORDFRAC[w]))
        elif w in MULTW:
            out.append(Fraction(MULTW[w]))
        elif w in ('first', 'second'):
            out.append(w)
        i += 1
    return collections.Counter((str(x) for x in out if x != 1))

def 句(t):
    t = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr|Sr)\\.', '\\1<DOT>', t.strip())
    return [s.strip().replace('<DOT>', '.') for s in re.split('(?<=[.?!])\\s+', t) if s.strip()]

def 問句(t):
    ss = 句(t)
    q = [s for s in ss if s.endswith('?')]
    return q[-1] if q else ss[-1]

def 詞形(w):
    w = w.lower().strip("'")
    s = {w}
    if w.endswith('ies'):
        s.add(w[:-3] + 'y')
    if w.endswith('es'):
        s.add(w[:-2])
    if w.endswith('s'):
        s.add(w[:-1])
    return s
AUX = set('do does did will would is are was were has have had can could should must may might'.split())
QSTOP = STOP - {'money', 'cost', 'number', 'amount'} | AUX

def 所求名詞(q):
    s = 問句(q).lower()
    ws = re.findall("[a-z'-]+", s)
    skip = QSTOP | {'more', 'fewer', 'less', 'total', 'remaining', 'dollars', 'dollar', 'average', 'number', 'amount', 'percentage', 'percent', 'sum', 'count'}
    trig = []
    for i, w in enumerate(ws):
        if w in ('many', 'much') and i and (ws[i - 1] == 'how'):
            trig.append(i)
        elif w == 'of' and i and (ws[i - 1] in ('number', 'amount', 'total', 'cost', 'price', 'sum', 'percentage', 'percent', 'weight', 'value')):
            trig.append(i)
        elif w == 'the' and any((x in ws[:i] for x in ('what', "what's", 'calculate', 'find', 'determine'))):
            trig.append(i)
    for i in trig:
        for w in ws[i + 1:i + 5]:
            if w in AUX:
                break
            if w not in skip and len(w) > 1:
                return [w]
    return []
RHINT = set('times multiplied multiply divided divide equals equal equaling plus minus subtract subtracted product quotient so therefore hence thus'.split())
QUANT = set('all entire whole every each both only remaining rest per apiece'.split())

def 驗收(orig, rw):
    if not rw or len(rw) < 20:
        return '空或太短'
    if rw.strip() == orig.strip():
        return '與原題相同'
    if 數字(rw) != 數字(orig):
        return '數字多重集合不同'
    ow = set(re.findall('[a-z]+', orig.lower()))
    if any((w in RHINT and w not in ow for w in re.findall('[a-z]+', rw.lower()))):
        return '加了算式提示'
    qn = lambda t: sum((w in QUANT for w in re.findall('[a-z]+', t.lower())))
    if qn(rw) > qn(orig):
        return '量詞變多（可能改題意）'
    need = 所求名詞(orig)
    qs = 問句(rw).lower()
    roots = set().union(*([詞形(w) for w in re.findall("[a-z'-]+", qs)] or [set()]))
    for n in need:
        if not 詞形(n) & roots:
            return '所求名詞不在問句'
    if not ('?' in rw or any((k in qs for k in ('calculate', 'find', 'determine', 'what', 'how')))):
        return '沒有問句'
    return None
PROMPT = 'Rewrite the following math word problem TWO different ways.\nRules (strict):\n- Keep EVERY number exactly as written in the original (same digits or same number words, e.g. "twice", "half", "three" stay as those words; do not convert words to digits or digits to words; do not add any new number or number word such as "one", "first", "double").\n- Keep all quantity relationships and the exact question being asked (same unknown, same unit).\n- Only change sentence structure, word order, synonyms (for verbs/adjectives), active/passive voice, or merge/split sentences.\n- Keep person names unchanged. Keep every noun (items, units, the thing asked about) with the same meaning; you may change singular/plural only where grammar requires.\n- Do not solve the problem. Do not add hints, calculations, or extra facts (no "times", "so he consumed ...", no partial results).\n- The question asked must stay as the final sentence.\nReturn ONLY JSON: {{"r1": "...", "r2": "..."}}\n\nProblem:\n{q}'
RETRY = '\n\nNote: an earlier attempt was rejected because it added a number or a computed value, dropped a number, changed the question, or added words like all/each/only. Keep every number and every quantifier exactly; only rephrase.'

def 解析(txt):
    txt = re.sub('<think>.*?</think>', '', txt or '', flags=re.S)
    m = re.search('\\{.*\\}', txt, re.S)
    if not m:
        return []
    try:
        d = json.loads(m.group(0))
        return [d.get('r1', ''), d.get('r2', '')]
    except Exception:
        r = re.findall('"r[12]"\\s*:\\s*"((?:[^"\\\\]|\\\\.)*)"', m.group(0))
        return [json.loads('"' + x + '"') for x in r]

def main():
    off = 官方()
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == '掃池' or not POOL.exists():
        掃池()
        if mode == '掃池':
            return
    picks, poolstat = 母題()
    guard_drop = [p for p, _ in picks if not 範圍守門.可用(p, off[p][0])]
    picks = [(p, s) for p, s in picks if 範圍守門.可用(p, off[p][0])]
    picks.sort(key=lambda x: int(x[0].split('-')[1]))
    cache = {}
    if CACHE.exists():
        for line in open(CACHE, encoding='utf-8'):
            r = json.loads(line)
            if r.get('輪', 1) == 1:
                r.setdefault('追加', [])
                r['追加'] = cache.get(r['id'], {}).get('追加', []) + r['追加']
                cache[r['id']] = r
            else:
                cache.setdefault(r['id'], {'id': r['id'], '改寫': [], '追加': []})['追加'].extend(r['改寫'])
    calls = 0
    used, fails, bench = (collections.Counter(), collections.Counter(), {})
    st = {'last': 0.0, 'calls': 0}

    def 叫(p, prompt):
        import 免費AI池 as pool
        rw, err = ([], None)
        for attempt in range(3):
            gap = 3.2 + random.uniform(0, 2.5) - (time.time() - st['last'])
            if gap > 0:
                time.sleep(gap)
            st['last'] = time.time()
            allm = [('nvidia', m) for m in pool.NIM_ROTATE] + [('groq', 'groq')]
            order = [pm for pm in allm if bench.get(pm[1], 0) < time.time()] or allm[:]
            random.shuffle(order)
            for prov, m in order:
                st['calls'] += 1
                try:
                    txt = pool.ask(prov, prompt.format(q=off[p][0]), model=None if prov == 'groq' else m, max_tokens=1500, timeout=60)
                    rw, err = (解析(txt), None)
                    used[m] += 1
                    if len(rw) == 2:
                        break
                except Exception as e:
                    err = f'{m}: {type(e).__name__}: {str(e)[:100]}'
                    fails[f"{m.split('/')[0]}:{type(e).__name__}"] += 1
                    bench[m] = time.time() + 600
            if len(rw) == 2 or attempt == 2:
                break
            time.sleep(random.uniform(3, 8))
        return (rw, err)

    def 全部(p):
        c = cache.get(p, {})
        return list(c.get('改寫', [])) + list(c.get('追加', []))
    if mode not in ('只驗收',):
        for p, _ in picks:
            if p in cache and len(cache[p].get('改寫', [])) == 2:
                continue
            rw, err = 叫(p, PROMPT)
            rec = {'id': p, '改寫': rw, '錯誤': err, 't': time.strftime('%H:%M:%S')}
            cache[p] = {**rec, '追加': cache.get(p, {}).get('追加', [])}
            with open(CACHE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            print(p, len(rw), err or '', flush=True)
    if mode == '補輪':
        for rnd in (2, 3):
            todo = [p for p, _ in picks if not any((驗收(off[p][0], x) is None for x in 全部(p)))]
            print(f'第 {rnd} 輪：{len(todo)} 題', flush=True)
            for p in todo:
                rw, err = 叫(p, PROMPT + RETRY)
                rec = {'id': p, '輪': rnd, '改寫': rw, '錯誤': err, 't': time.strftime('%H:%M:%S')}
                cache.setdefault(p, {'id': p, '改寫': [], '追加': []})['追加'].extend(rw)
                with open(CACHE, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + '\n')
                print(rnd, p, sum((驗收(off[p][0], x) is None for x in rw)), err or '', flush=True)
    calls = st['calls']
    if calls:
        print('NIM 成功（依模型）', dict(used), '失敗', dict(fails), flush=True)
    items, why, made, ok = ([], collections.Counter(), 0, 0)
    for p, src in picks:
        q, g = off[p]
        rws = 全部(p)
        if not rws:
            why['NIM 無回覆'] += 2
        k = 0
        for rw in rws:
            made += 1
            bad = 驗收(q, rw)
            if bad:
                why[bad] += 1
                continue
            ok += 1
            if k < 2:
                k += 1
                items.append({'id': f'{p}#v3r{k}', '原': p, '母題來源': src, '原題': q, '改寫': rw, '標答': g, '標答來源': 'GSM8K 官方 train'})
    res = {'作者': 'Claude子代理-考卷v3保留集', '用途': '保留集 C：只量、不調規則', '日期': time.strftime('%Y-%m-%d'), '母題池': poolstat, '說明': '只換說法、數字與題意不變；標答＝GSM8K 官方 train 標答。驗收：數字正規化後多重集合相同（three＝3、a／an／one＝1 不計）＋問句所求名詞保留＋不加算式提示＋量詞不變多。不含 test、已過範圍守門。', '統計': {'母題': len(picks), '母題_W109關開都對': sum((s.startswith('W109') for _, s in picks)), '母題_其他train': sum((not s.startswith('W109') for _, s in picks)), '範圍守門擋': guard_drop, '產出': made, '通過': ok, '收進考卷（每母題至多 2）': len(items), '丟棄原因': dict(why), '本次NIM呼叫': calls, '通過母題數': len({x['原'] for x in items})}, '母題': [{'id': p, '來源': s, '原題': off[p][0], '標答': off[p][1]} for p, s in picks], '題': items}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(res['統計'], ensure_ascii=False))
if __name__ == '__main__':
    main()
