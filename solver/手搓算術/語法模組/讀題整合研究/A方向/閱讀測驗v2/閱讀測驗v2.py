# -*- coding: utf-8 -*-
import collections, copy, json, random, re, sys, time
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', MOD / '分層', HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 逐句量尺 as Q
import 或呼叫 as O
import 寫法對齊 as W
import 解析 as J
from 分層 import 正規句 as RG, 正版卡翻譯 as T, 轉換層 as CV, 拆所求 as S, 量綱鏈 as L, 差額 as D
C = Q.C
SEED, 每標籤 = (20261130, 70)
標籤們 = ['比較句', '從句', '並列', 'per／each', '時點', '單純']
高錯 = {'比較句', 'per／each'}
保留批次 = set(range(25, 33))
樣本檔 = HERE / '樣本.json'
讀檔 = HERE / '讀出.json'
OUT = HERE / 'result.json'
對齊開 = False
模型們 = ['nvidia/nemotron-3-ultra-550b-a55b:free', 'nvidia/nemotron-3.5-super-vl:free', 'google/gemma-4-31b-it:free']
備用 = ['nvidia/nemotron-3.5-lightning:free', 'google/gemma-4-26b-a4b-it:free', 'baidu/ernie-5.5-flash-preview:free']

def _存(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')

def _讀(p, 空):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else 空

def 抽樣():
    pairs, _b2, _, _ = Q.對照()
    _R, 來, _ = C.卡們()

    def 批(k):
        m = re.match('批次(\\d+)_', 來.get(k, ''))
        return int(m.group(1)) if m else None
    by = collections.defaultdict(list)
    for p in pairs:
        if 批(p['題']) in 保留批次:
            continue
        by[p['題']].append(p)
    ids = sorted(by)
    random.Random(SEED).shuffle(ids)
    計 = collections.Counter()
    選 = []
    for k in ids:
        tags = collections.Counter((t for p in by[k] for t in p['標籤']))
        if any((計[t] < 每標籤 for t in tags)):
            選.append(k)
            計.update(tags)
        if all((計[t] >= 每標籤 for t in 標籤們)):
            break
    rows = [p for k in 選 for p in by[k]]
    return (選, rows, dict(計))

def 卡全(k):
    R, _, _ = C.卡們()
    return R[k]

def 程式讀(rows):
    out = {}
    t0 = time.time()
    for i, p in enumerate(rows, 1):
        out[f"{p['題']}#{p['句號']}"] = Q.共用程式讀題(p['原句'], p['整題'], p['句號'], p['全句'])
        if i % 50 == 0:
            print(f'  程式讀 {i}/{len(rows)} {time.time() - t0:.0f}s', flush=True)
    return out

def 程式狀(lines):
    if not lines:
        return '沒讀'
    if lines in (['衝突()'], ['讀成沒有事實()']):
        return '歧義'
    return '讀'
_例 = [('Lee mows one lawn and charges $33.', 'Lee earns 33 dollars per lawn.'), ('Last week he mowed 16 lawns and three customers each gave him a $10 tip.', 'Lee has 16 lawns. Lee earns 10 dollars per tip. Lee has 3 tips.'), ('How many dollars did Lee earn mowing lawns last week?', 'How many dollars does Lee earn in all?')]

def 提示a(全句):
    頭 = RG.樣子說明('事件').replace('Rewrite the problem as simple sentences', 'Rewrite EACH numbered sentence of the problem separately as simple sentences')
    例 = 'Example problem:\n' + '\n'.join((f'S{i}: {s}' for i, (s, _) in enumerate(_例, 1))) + '\nExample rewrite:\n' + '\n'.join((f'S{i}: {r}' for i, (_, r) in enumerate(_例, 1)))
    題 = '\n'.join((f'S{i}: {s}' for i, s in enumerate(全句, 1)))
    return f"""{頭}\n\nOutput exactly one line per numbered sentence, in order, like "S2: ...". Keep each fact on the line of the sentence it comes from. If a sentence has no fact with a number, write "S3: none". Use names from the problem (write the person's name, not he/she).\n\n{例}\n\nProblem:\n{題}\nRewrite:"""

def 拆a(回, n句):
    out = collections.defaultdict(list)
    for l in (回 or '').splitlines():
        m = re.match('\\s*\\**S(\\d+)\\**\\s*[:：.]\\s*(.*)$', l)
        if not m:
            continue
        n, t = (int(m.group(1)), m.group(2).strip())
        if 1 <= n <= n句 and t and (t.lower().strip(' .') != 'none'):
            out[n] += RG.切句(t) or [t]
    return out

def 轉a(改):
    列 = [(n, s) for n in sorted(改) for s in 改[n]]
    try:
        objs = RG.讀(列)
    except Exception:
        objs = []
        for n, s in 列:
            try:
                objs += [dict(o, 句號=n) for o in RG.讀一句(s, 句號=n) or []]
            except Exception:
                pass
    by = collections.defaultdict(list)
    for o in objs or []:
        if not isinstance(o, dict) or o.get('概念') in ('問題', '未讀', None):
            continue
        n = o.get('句號')
        if n is None:
            continue
        o2 = {k: v for k, v in o.items() if k in ('概念', '參數')}
        o2['出處'] = '無'
        try:
            by[n] += J.render([o2], style='英')
        except Exception:
            pass
    return dict(by)

def 檔(key):
    return HERE / ('讀出_' + key.replace('|', '_').replace('/', '_').replace(':', '_') + '.json')

def 全讀():
    d = _讀(讀檔, {})
    for f in HERE.glob('讀出_*.json'):
        d.update(_讀(f, {}))
    return d

def 跑a(模型, 題們, rows):
    key = f'a|{模型}'
    d = _讀(檔(key), {})
    d.setdefault(key, {})
    全句 = {p['題']: p['全句'] for p in rows}
    n = 0
    for k in 題們:
        if k in d[key]:
            continue
        try:
            回 = O.問(模型, 提示a(全句[k]), 上限=700)
        except O.額度用完 as e:
            print('額度用完：', e)
            break
        n += 1
        改 = 拆a(回, len(全句[k]))
        d[key][k] = {'回': 回, '改': 改, '行': 轉a(改)}
        if n % 10 == 0:
            print(f'  a {模型} {n}/{len(題們)}', flush=True)
            _存(檔(key), d)
    _存(檔(key), d)
QWEN = 'qwen3-8b（ZeroGPU）'
GROQ = 'groq/gpt-oss-120b'

def 跑a_別家(家, 題們, rows):
    key = f'a|{家}'
    d = _讀(檔(key), {})
    d.setdefault(key, {})
    全句 = {p['題']: p['全句'] for p in rows}
    待 = [k for k in 題們 if not (d[key].get(k) or {}).get('回')]
    if 家 == QWEN:
        sys.path.insert(0, '__internal__/ZeroGPU')
        import zerogpu
        for s in range(0, len(待), 24):
            part = 待[s:s + 24]
            try:
                outs, sk = zerogpu.ask_batch([提示a(全句[k]) for k in part], max_new_tokens=500)
            except RuntimeError as e:
                print('ZeroGPU 停：', e)
                break
            for k, o in zip(part, outs):
                o = re.sub('<think>.*?</think>', '', o, flags=re.S).strip() if o else None
                改 = 拆a(o, len(全句[k]))
                d[key][k] = {'回': o, '改': 改, '行': 轉a(改)}
            _存(檔(key), d)
            print(f'  qwen {s + len(part)}/{len(待)}  ZeroGPU 今天 {zerogpu._today_used()}', flush=True)
    else:
        sys.path.insert(0, '__internal__/ai-call')
        import 免費AI池 as pool
        服, 模 = ('nvidia', 家[4:]) if 家.startswith('nim/') else ('groq', None)
        for i, k in enumerate(待, 1):
            o = None
            ok, _p, _why = O.PRIV.check(提示a(全句[k]))
            if not ok:
                d[key][k] = {'回': None, '改': None, '行': {}, '擋': _why}
                continue
            for _ in range(3):
                try:
                    time.sleep(random.uniform(1.0, 3.0) if 服 == 'groq' else random.uniform(0.5, 2.0))
                    o = pool.ask(服, 提示a(全句[k]), model=模, max_tokens=2000, timeout=240, no_think=True) if 服 == 'nvidia' else pool.ask(服, 提示a(全句[k]), max_tokens=2000, timeout=90)
                    if o:
                        o = re.sub('<think>.*?</think>', '', o, flags=re.S).strip()
                    break
                except Exception as e:
                    print(f'  {服} 重試：', type(e).__name__, str(e)[:80], flush=True)
                    time.sleep(random.uniform(10, 30))
            改 = 拆a(o, len(全句[k]))
            d[key][k] = {'回': o, '改': 改, '行': 轉a(改)}
            if i % 10 == 0:
                print(f'  groq {i}/{len(待)}', flush=True)
                _存(檔(key), d)
        _存(檔(key), d)

def _接問():
    _argv, sys.argv = (sys.argv, sys.argv[:1])
    sys.path.insert(0, str(HERE.parent / '閱讀測驗v1'))
    import 接問閱讀 as AQ
    sys.argv = _argv
    原 = AQ.問

    def 問(p, 臂):
        if 臂 in ('全否', '先驗'):
            return 原(p, 臂)
        t = O.問(臂, p, 上限=40) or ''
        return re.sub('<think>.*?</think>', '', t, flags=re.S).strip()
    AQ.問 = 問
    return AQ

def 跑b(模型, rows, 程):
    AQ = _接問()
    key = f'b|{模型}'
    d = _讀(檔(key), {})
    d.setdefault(key, {})
    n = 0
    for p in rows:
        sid = f"{p['題']}#{p['句號']}"
        if 程式狀(程[sid]) == '讀' or sid in d[key]:
            continue
        上文 = ' '.join(p['全句'][:p['句號']])
        前 = sum((1 for _ in O.快))
        try:
            行, 不, 步 = AQ.讀一句(上文, p['原句'], 'v7', 模型)
        except O.額度用完 as e:
            print('額度用完：', e)
            break
        except Exception as e:
            行, 不, 步 = (None, f'例外 {type(e).__name__}', [])
        d[key][sid] = {'行': 行 or [], '不': 不, '問': sum((1 for s in 步 if '答' in s)), '步': 步}
        n += 1
        if n % 20 == 0:
            print(f'  b {模型} {n}', flush=True)
            _存(檔(key), d)
    _存(檔(key), d)

def 鍵(lines):
    return collections.Counter(((C.摘(o)['概'], tuple(C.摘(o)['數'])) for o in Q._物(lines)))

def 比(a, b):
    ka, kb = (鍵(a), 鍵(b))
    if not ka or not kb:
        return '缺'
    if ka == kb:
        return '一致'
    return '部分' if ka & kb else '衝突'

def 合併(p, 程行, a行, b行, 規則):
    st = 程式狀(程行)
    if 規則 == 2 and set(p['標籤']) & 高錯:
        if st == '讀':
            return 程行 if a行 and 比(程行, a行) == '一致' else []
        return b行 or []
    模 = a行 if 規則 in (1, 2) else b行
    if 規則 == '1b':
        模 = b行
    if st == '讀':
        if 模 and 比(程行, 模) == '衝突' and (規則 != '1b'):
            return []
        return 程行
    return 模 or []

def 四(c):
    n = sum(c.values())
    return {'句數': n, **{k: c[k] for k in Q._四}, '對%': round(100 * c['一致'] / n, 1) if n else 0, '錯%': round(100 * c['讀錯'] / n, 1) if n else 0}

def _類(m):
    概, 內 = (m['概'], set(m['內概']))
    if 概 == '比較倍' or (概 == '擁有' and '乘' in 內 and ('擁有' in 內) and ('速率' not in 內)):
        return '倍'
    if 概 == '比較差' or (概 == '擁有' and {'加', '減'} & 內):
        return '差'
    if 概 in ('擁有', '每組', '速率', '單價') and (not 內):
        return '量'
    if 概 in ('變化', '移轉'):
        return '變'
    return 概

def 判寬(pred_lines, gold_lines):
    r = Q.判句(pred_lines, gold_lines)
    if r in (None, '一致', '沒讀'):
        return r
    gold = [C.摘(o) for o in Q._物(gold_lines)]
    pool = [C.摘(o) for o in Q._物(pred_lines)]
    中 = 0
    for g in gold:
        gr = {Q._根(w) for w in g['字'] if w}
        for j, p in enumerate(pool):
            pr = {Q._根(w) for w in p['字'] if w}
            if sorted((abs(x) for x in p['數'])) == sorted((abs(x) for x in g['數'])) and _類(p) == _類(g) and (not gr or gr & pr):
                pool.pop(j)
                中 += 1
                break
    return '一致' if 中 == len(gold) else r

def 量讀(rows, 取, 判=None):
    判 = 判 or Q.判句
    tot = collections.Counter()
    tag = collections.defaultdict(collections.Counter)
    逐 = {}
    for p in rows:
        r = 判(取(p), p['卡行'])
        if r is None:
            continue
        sid = f"{p['題']}#{p['句號']}"
        逐[sid] = r
        tot[r] += 1
        for t in p['標籤']:
            tag[t][r] += 1
    return ({'總': 四(tot), '依標籤': {t: 四(tag[t]) for t in 標籤們}}, 逐)

def _解(lines):
    try:
        ls = T.翻(list(lines))
        ls, _, 狀 = S.拆卡(ls)
        ps = J.parse(ls)
    except Exception as e:
        return {'status': 'crash', 'reason': type(e).__name__}
    try:
        r = CV.答(copy.deepcopy(ps), 開=CV.全功能)
    except Exception as e:
        r = {'status': '拒', 'reason': f'例外 {type(e).__name__}'}
    for f in (L.答, D.答):
        if r.get('status') == 'ok':
            break
        try:
            r2 = f(copy.deepcopy(ps))
            if r2.get('status') == 'ok':
                r = r2
        except Exception:
            pass
    if r.get('status') == 'ok' and isinstance(r.get('式'), str) and (len(r['式'].split()) == 1):
        return {'status': '拒', 'reason': '現成數'}
    return r

def _換(line, 表):
    try:
        k = J._body_end(line.strip())
    except Exception:
        k = len(line)
    s = line.strip()
    body = re.sub('(?<![\\w./])(\\d+(?:\\.\\d+)?)(?![\\w/])', lambda m: 表.get(m.group(1), m.group(1)), s[:k])
    return body + s[k:]

def 換表(題文):
    新 = ['13', '17', '29', '31', '37', '41', '43', '47', '53', '59', '61', '67', '71', '73', '79', '83']
    舊 = []
    for m in re.finditer('(?<![\\w./])\\$?(\\d[\\d,]*(?:\\.\\d+)?)(?![\\w/])', 題文):
        v = m.group(1).replace(',', '')
        if v not in 舊 and v not in ('0', '1', '2') and ('.' not in v):
            舊.append(v)
    return dict(zip(舊, 新)) if len(舊) <= len(新) else None

def 整題參(k, 卡, 讀行, G):
    參 = [l for l in 卡 if l.lstrip().startswith('參考算法(')]
    m = re.match('\\s*參考算法\\((.*)\\)\\s*(#\\s*\\d+)?\\s*$', 參[-1]) if 參 else None
    if not m:
        return '沒參考算法'
    留 = [l for l in 卡 if C.是常識(l)] + [re.sub('^(\\s*)ask\\((.*)\\)(\\s*\\.?\\s*(?:\\".*|#.*)?)$', lambda a: f'{a.group(1)}ask({m.group(1)}){a.group(3)}', l) for l in 卡 if l.lstrip().startswith('ask(')]
    事 = [l for n in sorted(讀行) for l in 讀行[n]]
    if not 事:
        return '拒'
    try:
        r = CV.答(J.parse(T.翻(事 + 留)), 開=CV.全功能)
    except Exception:
        return '拒'
    if r.get('status') != 'ok':
        return '拒'
    try:
        return '對' if G is not None and F(str(r['value'])) == F(G) else '錯'
    except Exception:
        return '錯'

def 整題(k, 卡, 讀行, G):
    留 = [l for l in 卡 if C.是常識(l) or l.lstrip().startswith('ask(')]
    事 = [l for n in sorted(讀行) for l in 讀行[n]]
    if not 事:
        return ('拒', None)
    r = _解(事 + 留)
    if r.get('status') != 'ok':
        return ('拒', None)
    try:
        ok = G is not None and F(str(r['value'])) == F(G)
    except Exception:
        ok = False
    if not ok:
        return ('錯', None)
    q, _ = C.官方()
    表 = 換表(q[k])
    if not 表:
        return ('對', '換不了')
    參 = [l for l in 卡 if l.lstrip().startswith('參考算法(')]
    if not 參:
        return ('對', '沒參考算法')
    m = re.match('\\s*參考算法\\((.*)\\)\\s*(#\\s*\\d+)?\\s*$', 參[-1])
    標卡 = [l for l in 卡 if not l.lstrip().startswith('參考算法(')]
    標卡 = [re.sub('^(\\s*)ask\\((.*)\\)(\\s*\\.?\\s*(?:\\".*|#.*)?)$', lambda a: f'{a.group(1)}ask({m.group(1)}){a.group(3)}', l) if m and l.lstrip().startswith('ask(') else l for l in 標卡]
    try:
        ls = J.parse(T.翻([_換(l, 表) for l in 標卡]))
        e = CV.答(ls, 開=CV.全功能)
    except Exception:
        return ('對', '標答算不出')
    if e.get('status') != 'ok':
        return ('對', '標答算不出')
    r2 = _解([_換(l, 表) for l in 事 + 留])
    try:
        same = r2.get('status') == 'ok' and F(str(r2['value'])) == F(str(e['value']))
    except Exception:
        same = False
    return ('對', '換數字也對' if same else '換數字錯')

def 判全部():
    樣 = _讀(樣本檔, None)
    rows, 題們 = (樣['rows'], 樣['題們'])
    d = 全讀()
    程 = d['程式']
    q, G = C.官方()
    sid = lambda p: f"{p['題']}#{p['句號']}"
    out = {'樣本': {'題數': len(題們), '句數': len(rows), '標籤計': 樣['標籤計']}}
    基, 基逐 = 量讀(rows, lambda p: 程[sid(p)])
    out['共用程式讀題'] = 基
    out['寬判（診斷：概念同類也算一致）'] = {'共用程式讀題': 量讀(rows, lambda p: 程[sid(p)], 判寬)[0]['總']}
    out['模型'] = {}
    帳 = collections.defaultdict(collections.Counter)
    for l in (HERE / '算力帳.jsonl').read_text(encoding='utf-8').splitlines() if (HERE / '算力帳.jsonl').exists() else []:
        x = json.loads(l)
        帳[x['模型']]['呼叫'] += 1
        帳[x['模型']]['成功'] += bool(x['成功'])
    例們 = {}
    for 模 in sorted({k.split('|', 1)[1] for k in d if '|' in k}):
        A = {k: v for k, v in d.get(f'a|{模}', {}).items() if v.get('回')}
        B = d.get(f'b|{模}', {})
        if len(B) < 50 and 模 != '全否':
            B = {}
        if not A and (not B):
            continue
        a行0 = lambda p: (A.get(p['題'], {}).get('行') or {}).get(str(p['句號'])) or (A.get(p['題'], {}).get('行') or {}).get(p['句號']) or []
        if 對齊開:
            全句 = {p['題']: p['全句'] for p in rows}
            a行 = lambda p, A=A: W.對齊(a行0(p), 原句=p['原句'], 原文=' '.join(全句[p['題']]), 全行=[l for v in (A.get(p['題'], {}).get('行') or {}).values() for l in v])
        else:
            a行 = a行0
        b行 = lambda p: (B.get(sid(p)) or {}).get('行') or []
        題有a = [k for k in 題們 if k in A]
        rows_a = [p for p in rows if p['題'] in A]
        res = {'問法a題數': len(題有a), '問法b句數': len(B)}
        if rows_a:
            ra, 逐a = 量讀(rows_a, a行)
            res['a 直接改寫'] = ra
            res['a 寬判'] = 量讀(rows_a, a行, 判寬)[0]
            res['a 呼叫／句'] = round(len(題有a) / len(rows_a), 2)
            互 = collections.Counter()
            for p in rows_a:
                s = sid(p)
                程判 = 基逐.get(s)
                if 程判 is None:
                    continue
                st = 程式狀(程[s])
                if st != '讀' and 逐a.get(s) == '一致':
                    互['程式沒讀／歧義、模型對'] += 1
                if st != '讀' and 逐a.get(s) == '讀錯':
                    互['程式沒讀／歧義、模型錯'] += 1
                if st == '讀' and a行(p):
                    互['兩邊都讀：' + 比(程[s], a行(p))] += 1
                    if 比(程[s], a行(p)) == '衝突':
                        互['衝突裡程式對'] += 程判 == '一致'
                        互['衝突裡模型對'] += 逐a.get(s) == '一致'
                if st == '讀' and 程判 == '讀錯' and (逐a.get(s) == '一致'):
                    互['程式讀錯、模型對'] += 1
            res['a 互補'] = dict(互)
            例們[f'a|{模}'] = [{'句': sid(p), '原句': p['原句'], '卡': p['卡行'][:3], '模型改寫': A[p['題']]['改'].get(str(p['句號'])) or A[p['題']]['改'].get(p['句號']), '轉成': a行(p)} for p in rows_a if 逐a.get(sid(p)) == '讀錯'][:8]
        rows_b = [p for p in rows if sid(p) in B]
        if rows_b:
            rb, 逐b = 量讀(rows_b, b行)
            res['b 閱讀測驗（只程式沒讀／歧義的句）'] = rb
            res['b 寬判'] = 量讀(rows_b, b行, 判寬)[0]['總']
            Z = d.get('b|全否', {})
            if 模 != '全否' and Z:
                res['b 同句對照：全否（不叫模型，每格答 no）'] = 量讀(rows_b, lambda p: (Z.get(sid(p)) or {}).get('行') or [])[0]['總']
            res['b 呼叫／句'] = round(sum((B[sid(p)]['問'] for p in rows_b)) / len(rows_b), 2)
            res['b 拒因'] = dict(collections.Counter((B[sid(p)]['不'] or '有讀出' for p in rows_b)))
            例們[f'b|{模}'] = [{'句': sid(p), '原句': p['原句'], '卡': p['卡行'][:3], '步': B[sid(p)]['步'], '轉成': b行(p)} for p in rows_b if 逐b.get(sid(p)) == '讀錯'][:8]
        合 = {}
        for 名, 規 in (('規則1 程式優先＋a', 1), ('規則1b 程式優先＋b', '1b'), ('規則2 高錯雙讀（a 驗、程式沒讀走 b）', 2)):
            if 規 in (1, 2) and (not rows_a):
                continue
            rs = rows_a if 規 != '1b' else [p for p in rows if p['題'] in {x['題'] for x in rows_b}] if rows_b else []
            if not rs:
                continue
            fn = lambda p, 規=規: 合併(p, 程[sid(p)], a行(p), b行(p), 規)
            r, _ = 量讀(rs, fn)
            r['寬判'] = 量讀(rs, fn, 判寬)[0]['總']
            整 = collections.Counter()
            換 = collections.Counter()
            基整 = collections.Counter()
            參整 = collections.Counter()
            參基 = collections.Counter()
            for k in sorted({p['題'] for p in rs}):
                卡 = 卡全(k)
                ps = [p for p in rs if p['題'] == k]
                讀 = {p['句號']: fn(p) for p in ps}
                基讀 = {p['句號']: [x for x in 程[sid(p)] if x not in ('衝突()', '讀成沒有事實()')] for p in ps}
                j, h = 整題(k, 卡, 讀, G.get(k))
                整[j] += 1
                換[h] += bool(h)
                基整[整題(k, 卡, 基讀, G.get(k))[0]] += 1
                參整[整題參(k, 卡, 讀, G.get(k))] += 1
                參基[整題參(k, 卡, 基讀, G.get(k))] += 1
            r['整題（只問未知）'] = dict(整)
            r['整題換數字'] = {k: v for k, v in 換.items() if k}
            r['整題：只用共用程式讀題'] = dict(基整)
            r['整題（照參考算法，副量尺）'] = dict(參整)
            r['整題照參考算法：只用共用程式讀題'] = dict(參基)
            合[名] = r
        res['合併'] = 合
        res['算力帳'] = dict(帳.get(模, {}))
        out['模型'][模] = res
    U = 'nvidia/nemotron-3-ultra-550b-a55b:free'

    def a取(家):
        A = {k: v for k, v in d.get(f'a|{家}', {}).items() if v.get('回')}
        return (A, lambda p: (A.get(p['題'], {}).get('行') or {}).get(str(p['句號'])) or [])
    if d.get(f'a|{U}'):
        AU, fU = a取(U)
        互表 = {}
        for 家 in (QWEN, GROQ, 'nvidia/nemotron-3.5-super-vl:free'):
            AX, fX = a取(家)
            if not AX:
                continue
            rs = [p for p in rows if p['題'] in AX and p['題'] in AU]
            for 名, 判 in (('嚴判', Q.判句), ('寬判', 判寬)):
                c = collections.Counter()
                for p in rs:
                    u, x = (判(fU(p), p['卡行']), 判(fX(p), p['卡行']))
                    if u is None:
                        continue
                    c['句數'] += 1
                    c['兩家都對'] += u == '一致' and x == '一致'
                    c['只有 ultra 對'] += u == '一致' and x != '一致'
                    c[f'只有 {家} 對'] += x == '一致' and u != '一致'
                    c['聯集對'] += u == '一致' or x == '一致'
                    c['兩家都讀而且（概念＋數）一樣'] += bool(fU(p)) and bool(fX(p)) and (比(fU(p), fX(p)) == '一致')
                    c['其中對的'] += bool(fU(p)) and bool(fX(p)) and (比(fU(p), fX(p)) == '一致') and (u == '一致')
                互表[f'{家}｜{名}'] = dict(c)
        out['問法a 與 ultra 互補'] = 互表
    上 = collections.Counter()
    上參 = collections.Counter()
    for k in 題們:
        卡 = 卡全(k)
        事 = collections.defaultdict(list)
        for p in rows:
            if p['題'] == k:
                事[p['句號']] = p['卡行']
        上[整題(k, 卡, 事, G.get(k))[0]] += 1
        上參[整題參(k, 卡, 事, G.get(k))] += 1
    out['整題上限（正版卡事實行，同一條鏈）'] = dict(上)
    out['整題上限（照參考算法）'] = dict(上參)
    out['算力帳（全部）'] = {k: dict(v) for k, v in 帳.items()}
    _存(HERE / '錯例.json', 例們)
    _存(OUT, out)
    print(json.dumps({k: v for k, v in out.items() if k != '模型'}, ensure_ascii=False)[:1500])
    for m, v in out['模型'].items():
        print(m, json.dumps({k: x['總'] if isinstance(x, dict) and '總' in x else x for k, x in v.items() if k != '合併'}, ensure_ascii=False)[:900])
        for n, r in v.get('合併', {}).items():
            print('   ', n, r['總'], '寬', r['寬判'], '整題', r['整題（只問未知）'], r['整題換數字'], '程式only', r['整題：只用共用程式讀題'], '照參', r['整題（照參考算法，副量尺）'], '程式only', r['整題照參考算法：只用共用程式讀題'])

def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    if a[0] == '抽樣':
        題們, rows, 計 = 抽樣()
        _存(樣本檔, {'題們': 題們, 'rows': rows, '標籤計': 計})
        print('題', len(題們), '句', len(rows), 計, flush=True)
        d = _讀(讀檔, {})
        d['程式'] = 程式讀(rows)
        _存(讀檔, d)
    elif a[0] in ('a', 'b'):
        樣 = _讀(樣本檔, None)
        模 = a[1]
        if a[0] == 'a' and (模 in ('qwen', 'groq') or 模.startswith('nim/')):
            跑a_別家(QWEN if 模 == 'qwen' else GROQ if 模 == 'groq' else 模, 樣['題們'], 樣['rows'])
        elif a[0] == 'a':
            跑a(模, 樣['題們'], 樣['rows'])
        else:
            跑b(模, 樣['rows'], _讀(讀檔, {})['程式'])
    elif a[0] == '判':
        global 對齊開, OUT
        O.只快取 = True
        if '--對齊' in a:
            對齊開, OUT = (True, HERE / 'result_對齊開.json')
        判全部()
if __name__ == '__main__':
    main()
