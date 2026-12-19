# -*- coding: utf-8 -*-
import collections, hashlib, json, os, random, re, sys, time
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
A方向 = HERE.parent
MOD = A方向.parent.parent
for p in (A方向, MOD, MOD / '資訊句', MOD / '讀題整合研究', MOD / '吸收讀題', MOD / '讀題統合v2_視窗Claude' / '經驗庫', Path('__internal__/ai-call')):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
_argv, sys.argv = (sys.argv, sys.argv[:1])
import 對照正版卡 as C
import 共用前處理 as P
import 題文正規
from 分層 import 正版卡翻譯 as T
import 範圍守門 as 守門
sys.argv = _argv
import importlib.util as _u
_s = _u.spec_from_file_location('隱私篩', '__internal__/隱私篩.py')
PRIV = _u.module_from_spec(_s)
_s.loader.exec_module(PRIV)
家, 模型 = ('nvidia', 'nvidia/nemotron-3.5-lightning-30b-a3b')
設定 = {'max_tokens': 40, 'timeout': 90}
只快取 = '只快取' in sys.argv[1:]
CACHE = HERE / '快取.jsonl'
OUT = HERE / 'result.json'
經驗檔 = HERE / '經驗_閱讀測驗v1.jsonl'
SEED, N抽, 前類, 每類 = (20261129, 200, 10, 10)
計 = collections.Counter()

def 指紋(提示):
    h = hashlib.sha256(提示.encode('utf-8')).hexdigest()
    return hashlib.sha256(json.dumps([家, 模型, h, 設定], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:24]

def _讀快取():
    d = {}
    if CACHE.exists():
        for l in CACHE.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                d[x['指紋']] = x
    return d
快 = _讀快取()

def 問(提示):
    ok, p2, why = PRIV.check(提示)
    if not ok:
        計['隱私擋'] += 1
        return None
    k = 指紋(p2)
    if k in 快:
        計['命中'] += 1
        return 快[k]['回']
    if 只快取:
        計['快取沒有'] += 1
        return None
    import 免費AI池 as pool
    t = None
    for i in range(3):
        try:
            time.sleep(random.uniform(1.0, 2.5))
            t = pool.ask(家, p2, model=模型, max_tokens=設定['max_tokens'], timeout=設定['timeout'])
            計['新呼叫'] += 1
            break
        except Exception:
            計['重試'] += 1
            time.sleep(random.uniform(8, 20))
    if t is not None:
        列 = {'指紋': k, '家': 家, '模型': 模型, '提示雜湊': hashlib.sha256(p2.encode()).hexdigest()[:16], '設定': 設定, '回': t}
        快[k] = 列
        with CACHE.open('a', encoding='utf-8') as f:
            f.write(json.dumps(列, ensure_ascii=False) + '\n')
    return t
L = 'ABCDEFGHIJ'

def 選擇題(上文, 句, 題, 選項):
    opts = list(選項) + ['Other: none of these fits']
    body = '\n'.join((f'{L[i]}. {o}' for i, o in enumerate(opts)))
    p = f'Read the passage, then answer one short question about ONE sentence. Do not solve the problem.\n\nPassage: {上文}\n\nSentence: "{句}"\n\nQuestion: {題}\n{body}\n\nAnswer with one letter only.\nAnswer:'
    t = 問(p)
    if not t:
        return (None, None)
    m = re.search('\\b([A-J])\\b', t.strip().split('\n')[0]) or re.search('\\b([A-J])\\b', t)
    if not m:
        return (None, t)
    i = L.index(m.group(1))
    if i >= len(opts) - 1:
        return (None, t)
    return (i, t)
_字數 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100, 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'half': F(1, 2), 'quarter': F(1, 4), 'third': F(1, 3)}
_停 = set('of for and to in at on by with each per a an every than as from that which who if is are was were it its his her their there this that these those but so or'.split())
_非名 = set('during while when where after before since until if how what why the a an in on at for each every there this that these those then also however today yesterday tomorrow monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december'.split())

def 複合字數(s):
    try:
        p = Path(__file__).resolve().parents[3]
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
        import 數字前處理 as P
        r = P.處理(s)
    except Exception:
        return []
    out = []
    for x in r['識字']:
        if x.get('上位') == '數字詞' and x.get('值') is not None and re.search('[\\s\\-]', x['詞']) and (x['類'] in ('基數', '大數')):
            try:
                out.append((x['原'][0], x['原'][1], F(x['值'])))
            except Exception:
                pass
    return out

def 抽數(s):
    out = []
    複 = 複合字數(s)
    for a, b, v in 複:
        後 = re.split('[,.;:?!]', s[b:])[0]
        ws = []
        for w in re.findall("[A-Za-z][A-Za-z\\-']*", 後)[:5]:
            if w.lower() in _停 or w.lower() in _字數:
                break
            ws.append(w.lower())
        物 = ' '.join(ws[:3]) or 'amount'
        out.append({'值': v, '起': a, '物': re.sub('s$', '', 物) if not 物.endswith('ss') else 物, '錢': False, '百': False, '字': s[a:b]})
    for m in re.finditer('(\\$)?(\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?)(\\s*%|\\s+percent\\b)?|\\b(' + '|'.join(_字數) + ')\\b', s, flags=re.I):
        if any((a <= m.start() < b for a, b, _ in 複)):
            continue
        if m.group(4):
            w = m.group(4).lower()
            if w in ('one',) and (not re.search('\\bone\\s+[a-z]', s[m.start():].lower())):
                continue
            v = F(_字數[w])
            錢 = False
            百 = False
        else:
            raw = m.group(2).replace(',', '')
            try:
                v = F(raw)
            except Exception:
                continue
            錢 = bool(m.group(1))
            百 = bool(m.group(3))
            if 百:
                v = v / 100
        後 = re.split('[,.;:?!]', s[m.end():])[0]
        ws = []
        for w in re.findall("[A-Za-z][A-Za-z\\-']*", 後)[:5]:
            if w.lower() in _停 or w.lower() in _字數:
                break
            ws.append(w.lower())
        物 = ' '.join(ws[:3]) or ('dollar' if 錢 else 'amount')
        if 錢:
            物 = 'dollar'
        out.append({'值': v, '起': m.start(), '物': re.sub('s$', '', 物) if not 物.endswith('ss') else 物, '錢': 錢, '百': 百, '字': m.group(0)})
    out.sort(key=lambda x: x['起'])
    return out

def _vs(v):
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def 名字們(上文, 句):
    nm = []
    for t in re.findall("\\b([A-Z][a-z]+(?:'s)?)\\b", 上文 + ' ' + 句):
        w = t.replace("'s", '')
        if w.lower() in C._功能 or w.lower() in C._代 or w.lower() in C._冠 or (w.lower() in _非名):
            continue
        if w not in nm:
            nm.append(w)
    for t in re.findall('\\b(?:the|a|an|his|her|their|each)\\s+([a-z]+)', 句):
        if t not in _停 and t not in nm and (len(t) > 2):
            nm.append(t)
    return nm[:6]
單位詞 = ['hour', 'minute', 'day', 'week', 'month', 'year', 'second', 'mile', 'item', 'person', 'page', 'pound', 'ounce', 'box', 'bag', 'pack', 'cup', 'foot', 'inch', 'meter', 'kilometer', 'gallon', 'liter', 'piece', 'dozen', 'night', 'class', 'game', 'trip', 'visit', 'ticket', 'student', 'child', 'friend', 'car', 'book', 'egg', 'apple']

def 每什麼候選(s, 物):
    c = []
    for m in re.finditer('\\b(?:per|each|every|a|an)\\s+([a-z]+)', s.lower()):
        w = re.sub('s$', '', m.group(1))
        if w not in _停 and w not in c and (w != 物):
            c.append(w)
    for w in 單位詞:
        if re.search('\\b' + w + 's?\\b', s.lower()) and w not in c and (w != 物):
            c.append(w)
    return c[:6]
種類 = [('有', 'it says how many or how much someone or something has, or how big/long something is'), ('價', 'it is the price of one item (cost for each one)'), ('率', 'it is a rate: an amount for each hour/day/item/person (per, each, every, an hour)'), ('變', 'someone gets more, or uses/loses/spends some (the amount goes up or down)'), ('給', 'someone gives it to someone else'), ('比', 'it compares with another amount (more than, less than, times as many as)'), ('部', 'it is a part or percent of a group')]

def 讀一句(上文, 句):
    數們 = 抽數(句)
    記 = {'題': [], '數': [_vs(x['值']) for x in 數們]}
    if not 數們:
        i, raw = 選擇題(上文, 句, 'Does this sentence give a number fact?', ['Yes, it gives a number fact', 'No, it only describes something or asks the question'])
        記['題'].append({'問': '有沒有數', '答': raw})
        return (None, '拒' if i != 0 else '轉不出', 記)
    人 = 名字們(上文, 句)
    主 = 人[0] if 人 else 'it'
    if len(人) >= 2:
        i, raw = 選擇題(上文, 句, 'In this sentence, who or what is the amount about?', 人)
        記['題'].append({'問': '主體', '選項': 人, '答': raw})
        if i is not None:
            主 = 人[i]
    行 = []
    剩 = 4 - len(記['題'])
    型們 = []
    for j, x in enumerate(數們):
        if j < min(2, 剩 - 1) or j == 0:
            i, raw = 選擇題(上文, 句, f'''In this sentence, what does "{x['字'].strip()}" tell us?''', [b for _, b in 種類])
            記['題'].append({'問': f"種類 {x['字'].strip()}", '答': raw})
            型 = 種類[i][0] if i is not None else None
        else:
            型 = 型們[-1] if 型們 else None
        型們.append(型)
    if all((t is None for t in 型們)):
        return (None, '拒', 記)
    for x, 型 in zip(數們, 型們):
        v, 物 = (_vs(x['值']), x['物'])
        if 型 is None:
            continue
        if 型 == '有':
            行.append(f'have({主}, {物}, {v}, -)')
        elif 型 == '價':
            行.append(f"price({(物 if 物 != 'dollar' else 'item')}, {v}, each)")
        elif 型 == '率':
            cs = 每什麼候選(句, 物)
            每 = cs[0] if cs else None
            if len(cs) >= 2 and len(記['題']) < 4:
                i, raw = 選擇題(上文, 句, f'''"{x['字'].strip()}" is for each what?''', cs)
                記['題'].append({'問': '每什麼', '選項': cs, '答': raw})
                每 = cs[i] if i is not None else None
            if not 每:
                return (None, '轉不出', 記)
            行.append(f'rate({主}, {物}, {v}, {每})')
        elif 型 == '變':
            號 = ''
            if len(記['題']) < 4:
                i, raw = 選擇題(上文, 句, f'''For {主}, does the amount "{x['字'].strip()}" go up or go down?''', [f'{主} gets more (goes up)', f'{主} has less (uses, loses, spends, gives away)'])
                記['題'].append({'問': '增減', '答': raw})
                if i is None:
                    return (None, '拒', 記)
                號 = '' if i == 0 else '-'
            行.append(f'change({主}, {物}, {號}{v})')
        elif 型 == '給':
            收 = [n for n in 人 if n != 主] or ['someone']
            r = 收[0]
            if len(收) >= 2 and len(記['題']) < 4:
                i, raw = 選擇題(上文, 句, 'Who receives it?', 收)
                記['題'].append({'問': '收方', '選項': 收, '答': raw})
                r = 收[i] if i is not None else None
            if not r:
                return (None, '拒', 記)
            行.append(f'transfer({主}, {r}, {物}, {v})')
        elif 型 == '比':
            基候 = [n for n in 人 if n != 主] or ['before']
            基 = 基候[0]
            if len(基候) >= 2 and len(記['題']) < 4:
                i, raw = 選擇題(上文, 句, 'It is compared with whom or what?', 基候)
                記['題'].append({'問': '比較基準', '選項': 基候, '答': raw})
                基 = 基候[i] if i is not None else None
            if len(記['題']) >= 4:
                return (None, '轉不出', 記)
            i, raw = 選擇題(上文, 句, f'''How does "{x['字'].strip()}" compare?''', ['it is that many MORE than the other amount', 'it is that many LESS than the other amount', 'it is that many TIMES the other amount'])
            記['題'].append({'問': '比較方式', '答': raw})
            if i is None or not 基:
                return (None, '拒', 記)
            ref = f'have({基}, {物}, ?, -)'
            e = [f'add({ref}, {v})', f'sub({ref}, {v})', f'mul({v}, {ref})'][i]
            行.append(f'have({主}, {物}, {e}, -)')
        elif 型 == '部':
            行.append(f'subset({主}, {物}, {v})')
    if not 行:
        return (None, '轉不出', 記)
    return (行, None, 記)
時間單位詞 = ['morning', 'afternoon', 'evening', 'night', 'day', 'week', 'weekend', 'hour', 'minute', 'second', 'month', 'year', 'time', 'trip', 'visit', 'session', 'shift', 'lesson', 'class', 'game', 'meal', 'serving', 'round', 'lap', 'semester', 'quarter', 'season', 'weekday', 'school day', 'workday']
_副每 = {'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year', 'annually': 'year', 'annual': 'year', 'hourly': 'hour', 'nightly': 'night'}
_每詞 = '(?:every|each|per|a|an)'

def 每單位(句):
    s = 句.lower()
    for w in sorted(時間單位詞, key=len, reverse=True):
        if re.search('\\b' + _每詞 + '\\s+(?:single\\s+|other\\s+)?' + w + 's?\\b', s):
            return w.replace('school day', 'day').replace('workday', 'day').replace('weekday', 'day')
    for a, w in _副每.items():
        if re.search('\\b' + a + '\\b', s):
            return w
    return None

def 鎖定每(句, x):
    try:
        import 語法排序 as S
        塊們 = S.鎖定(句)
    except Exception:
        return None
    for 塊, 分, 名 in 塊們:
        if x['字'].strip() not in 塊:
            continue
        b = 塊.lower()
        m = re.search('\\b' + _每詞 + '\\s+([a-z]+)', b)
        if m and m.group(1) not in _停:
            return re.sub('s$', '', m.group(1))
        for a, w in _副每.items():
            if re.search('\\b' + a + '\\b', b):
                return w
    return None

def 寬鬆讀(上文, 句):
    數們 = 抽數(句)
    if not 數們:
        return []
    本 = 名字們('', 句)
    前 = 名字們(上文, '')
    代首 = re.match('\\s*(he|she|they|it|his|her|their)\\b', 句, flags=re.I)
    大 = [w for w in 本 if w[:1].isupper()]
    主 = (大[0] if 大 else 前[-1] if 代首 and 前 else 本[0] if 本 else 前[-1] if 前 else 'it').lower()
    行 = []
    句每 = 每單位(句)
    for x in 數們:
        v = _vs(x['值'])
        後 = 句[x['起'] + len(x['字']):]
        m = re.match('\\s*(?:[a-z\\-]+\\s+){0,3}?(?:per|each|every|an?)\\s+([a-z]+)', 後.lower())
        塊每 = 鎖定每(句, x)
        if 塊每:
            行.append(f"rate({主}, {x['物']}, {v}, {塊每})")
        elif m and m.group(1) not in _停 and (m.group(1) not in ('lot', 'few', 'little', 'total')):
            分母 = re.sub('s$', '', m.group(1))
            行.append(f"rate({主}, {x['物']}, {v}, {分母})")
        elif 句每 and 句每 != x['物'] and (not x['百']):
            行.append(f"rate({主}, {x['物']}, {v}, {句每})")
        else:
            行.append(f"have({主}, {('percent ' + x['物'] if x['百'] else x['物'])}, {v}, -)")
    return 行

def 寬鬆整題(Q, G, R, 寫, 開們):
    import 考v2_程式讀題 as K2
    import 逐句多路 as M
    import 解析 as J
    from 分層 import 轉換層 as CV
    ids = [k for k in sorted(R, key=lambda k: int(k.split('-')[1])) if 守門.可用(k, Q.get(k))]
    逐 = {}
    句判 = collections.Counter()
    t0 = time.time()
    for n_i, k in enumerate(ids, 1):
        q = Q[k]
        try:
            r = K2.主線(q)
            st, v = (r.get('status'), r.get('value'))
        except Exception:
            st, v = ('crash', None)
        基 = K2.judge('ok' if st == 'ok' else 'refused', v, G.get(k))
        rec = {'程式': 基}
        if 基 == '拒':
            try:
                rr = M.讀(q)
            except Exception as e:
                rr = {'逐句': [], 'lines': [], 'ask': None}
            sents = 題文正規.切句(q, '縮寫合併')
            prog = list(rr.get('lines') or [])
            ask = rr.get('ask')
            沒讀 = [row['句號'] for row in rr.get('逐句') or [] if row.get('判') == '沒讀出']
            寬 = {}
            by = collections.defaultdict(list)
            for raw in R[k]:
                if C.是常識(raw) or raw.lstrip().startswith('ask('):
                    continue
                i = C.對句(raw, sents, 寫.get(k))
                if i:
                    by[i].append(raw)
            for n in 沒讀:
                if 1 <= n <= len(sents):
                    ls = 寬鬆讀(' '.join(sents[:n - 1]), sents[n - 1])
                    if ls:
                        寬[n] = ls
                        g = C.解(T.翻(by[n])) if by.get(n) else []
                        if g:
                            句判[判(ls, g)] += 1
            rec.update({'沒讀出句': 沒讀, '寬鬆讀': 寬, 'ask': ask})
            for 名, 開 in 開們.items():
                for 臂, 補 in (('只程式', {}), ('寬鬆讀', 寬)):
                    if ask is None:
                        rec[f'{名}|{臂}'] = {'判': '拒', '因': '問句程式讀不出'}
                        continue
                    lines = list(prog) + [f'{x}. "{sents[n - 1]}" #{n}' for n, ls in 補.items() for x in ls]
                    a0 = ask if str(ask).startswith('ask(') else f'ask({ask})'
                    lines.append(f'{a0}. "{sents[-1]}" #{len(sents)}')
                    try:
                        a = CV.答(J.parse(lines), 開=開)
                        st2, val = (a.get('status'), a.get('value'))
                    except Exception as e:
                        st2, val, a = ('crash', None, {'reason': f'例外 {type(e).__name__}'})
                    jd = K2.judge('ok' if st2 == 'ok' else 'refused', val, G.get(k))
                    rec[f'{名}|{臂}'] = {'判': jd, '值': None if val is None else str(val), '因': None if st2 == 'ok' else str(a.get('reason'))[:100]}
        逐[k] = rec
        if n_i % 100 == 0:
            print(f'寬鬆讀 {n_i}/{len(ids)} {time.time() - t0:.0f}s', flush=True)
    return (逐, 句判)

def 判(行, gold):
    try:
        ours = C.解(T.翻(行))
    except Exception:
        return '轉不出'
    if not ours:
        return '轉不出'
    ok, _ = C.涵蓋(ours, gold)
    return '對' if ok else '錯'

def 樣板(行, 句):
    out = []
    for l in 行:
        l2 = re.sub('(?<![\\w/])-?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', 'N', l)
        out.append(l2)
    return out

def 讀不出句們(Q, R, 寫):
    d = json.loads((A方向 / 'result.json').read_text(encoding='utf-8'))
    rows = []
    for k, v in d['逐題'].items():
        if not 守門.可用(k, Q.get(k)):
            continue
        sents = 題文正規.切句(Q[k], '縮寫合併')
        by = collections.defaultdict(list)
        for raw in R[k]:
            if C.是常識(raw) or raw.lstrip().startswith('ask('):
                continue
            i = C.對句(raw, sents, 寫.get(k))
            if i:
                by[i].append(raw)
        for s in v['句']:
            if s['類'] != '讀不出':
                continue
            n = s['句號']
            if n > len(sents):
                continue
            gold = C.解(T.翻(by[n]))
            if not gold:
                continue
            rows.append({'題': k, '句號': n, '句': sents[n - 1], '上文': ' '.join(sents[:n]), '卡': by[n], '類': C.類鍵(sents[n - 1])})
    return (rows, [x['句型'] for x in d['讀不出句型前50'][:前類]])

def 抽樣(rows, 前10):
    rnd = random.Random(SEED)
    by = collections.defaultdict(list)
    for r in rows:
        by[r['類']].append(r)
    pick = []
    for c in 前10:
        xs = list(by.get(c, []))
        rnd.shuffle(xs)
        pick += xs[:每類]
    rest = [r for r in rows if r not in pick]
    rnd.shuffle(rest)
    pick += rest[:N抽 - len(pick)]
    return pick

def 換數(s, gold_raw, rnd):
    nums = list(dict.fromkeys(re.findall('(?<![\\d.,/])\\d[\\d,]*(?:\\.\\d+)?(?![\\d/])', s)))
    if not nums:
        return None
    mp = {}
    for n in nums:
        v = float(n.replace(',', ''))
        pct = bool(re.search(re.escape(n) + '\\s*(%|percent)', s))
        if pct:
            nv = v + 5 if v + 5 < 100 else v - 5
        elif v < 10:
            nv = v + rnd.choice([1, 2, 3])
        else:
            nv = v + rnd.choice([3, 7, 11])
        ns = str(int(nv)) if float(nv).is_integer() else f'{nv:g}'
        mp[n] = ns

    def rep(t):
        return re.sub('(?<![\\d.,/])\\d[\\d,]*(?:\\.\\d+)?(?![\\d/])', lambda m: mp.get(m.group(0), m.group(0)), t)
    return (rep(s), [rep(g) for g in gold_raw], mp)

def 整題(Q, G, 題們, 補):
    import 考v2_程式讀題 as K2
    import 逐句多路 as M
    import 問句未知數 as QU
    out = {}
    for k in 題們:
        q = Q[k]
        try:
            r = K2.主線(q)
            st, v = (r.get('status'), r.get('value'))
        except Exception:
            st, v = ('crash', None)
        基 = K2.judge('ok' if st == 'ok' else 'refused', v, G.get(k))
        if 基 != '拒':
            out[k] = {'程式': 基, '補後': 基, '說明': '程式本來就有答案，不用補'}
            continue
        try:
            rr = M.讀(q)
        except Exception as e:
            out[k] = {'程式': 基, '補後': '拒', '說明': f'逐句多路例外 {type(e).__name__}'}
            continue
        sents = 題文正規.切句(q, '縮寫合併')
        lines = list(rr.get('lines') or [])
        已 = {int(m.group(1)) for l in lines for m in [re.search('#(\\d+)\\s*$', l)] if m}
        加 = 0
        for n, ls in 補.get(k, {}).items():
            if n in 已:
                continue
            lines += [f'{x}. "{sents[n - 1]}" #{n}' for x in ls]
            加 += 1
        ask = rr.get('ask')
        if not 加:
            out[k] = {'程式': 基, '補後': '拒', '說明': '這題沒有補上任何句'}
            continue
        if ask is None:
            out[k] = {'程式': 基, '補後': '拒', '說明': '問句程式讀不出'}
            continue
        lines.append(QU.ask_line(ask, sents[-1], len(sents)))
        try:
            val, why = QU.try_solve(lines)
        except Exception as e:
            val, why = (None, f'例外 {type(e).__name__}')
        後 = K2.judge('ok' if val is not None else 'refused', val, G.get(k))
        out[k] = {'程式': 基, '補後': 後, '補句數': 加, '值': None if val is None else str(val), '標': G.get(k), '說明': None if val is not None else str(why)[:80]}
    return out

def 閱讀補整題(Q, G, 寬逐, 題們, 臂, 開, 已答):
    import 考v2_程式讀題 as K2
    import 逐句多路 as M
    import 解析 as J
    from 分層 import 轉換層 as CV
    out = {}
    問句數 = 0
    for k in 題們:
        v = 寬逐.get(k)
        if not v or v['程式'] != '拒':
            continue
        a = v.get(f'{臂}|寬鬆讀', {})
        if a.get('判') != '拒' or v.get('ask') is None:
            out[k] = {'需要問': False, '判': a.get('判'), '因': '寬鬆讀已作答' if a.get('判') != '拒' else '問句程式讀不出'}
            continue
        q = Q[k]
        sents = 題文正規.切句(q, '縮寫合併')
        m = re.search('第\\s*(\\d+)\\s*句', str(a.get('因')))
        目 = [int(m.group(1))] if m and int(m.group(1)) in v['沒讀出句'] else [int(n) for n in list(v['寬鬆讀'])[:2]]
        if not 目:
            out[k] = {'需要問': False, '判': '拒', '因': '找不到要問的句（拒因沒點名、也沒有寬鬆讀的句）'}
            continue
        補 = {int(n): ls for n, ls in v['寬鬆讀'].items()}
        問記 = []
        for n in 目:
            if (k, n) in 已答:
                行 = 已答[k, n]
            else:
                行, _, 記 = 讀一句(' '.join(sents[:n]), sents[n - 1])
            問句數 += 1
            問記.append({'句號': n, '行': 行})
            if 行:
                補[n] = 行
        rr = M.讀(q)
        lines = list(rr.get('lines') or []) + [f'{x}. "{sents[n - 1]}" #{n}' for n, ls in 補.items() for x in ls]
        ask = v['ask']
        a0 = ask if str(ask).startswith('ask(') else f'ask({ask})'
        lines.append(f'{a0}. "{sents[-1]}" #{len(sents)}')
        try:
            r2 = CV.答(J.parse(lines), 開=開)
            st2, val = (r2.get('status'), r2.get('value'))
        except Exception as e:
            st2, val, r2 = ('crash', None, {'reason': f'例外 {type(e).__name__}'})
        jd = K2.judge('ok' if st2 == 'ok' else 'refused', val, G.get(k))
        out[k] = {'需要問': True, '問': 問記, '判': jd, '值': None if val is None else str(val), '標': G.get(k), '因': None if st2 == 'ok' else str(r2.get('reason'))[:100], '原拒因': a.get('因')}
    return (out, 問句數)

def _簽(objs):
    return '+'.join(sorted((o['概念'] for o in objs)))

def DeepSeek對照(Q, R, 寫):
    d = json.loads((MOD / '網路讀題' / '真題配對.json').read_text(encoding='utf-8'))['題']
    ds = {k: v for k, v in d.items() if v.get('切') in ('train', 'val') and 守門.可用(k, Q.get(k))}
    計 = collections.Counter()
    重疊題 = 0
    例 = []
    for k, v in ds.items():
        if k not in R:
            continue
        重疊題 += 1
        sents = v['句']
        by = collections.defaultdict(list)
        for raw in R[k]:
            if C.是常識(raw) or raw.lstrip().startswith('ask('):
                continue
            i = C.對句(raw, sents, 寫.get(k))
            if i:
                by[i].append(raw)
        for n_s, ls in v['行'].items():
            n = int(n_s)
            ls2 = [l for l in ls if not l.lstrip().startswith('ask(')]
            g = C.解(T.翻(by.get(n, []))) if by.get(n) else []
            if not ls2 or not g:
                continue
            o = C.解(ls2)
            a, _ = C.涵蓋(o, g)
            b, _ = C.涵蓋(g, o) if o else (False, False)
            類 = '一致（雙向）' if a and b else 'DeepSeek 涵蓋正版卡' if a else '正版卡涵蓋 DeepSeek' if b else '不一致'
            計[類] += 1
            if 類 == '不一致' and len(例) < 8:
                例.append({'題': k, '句': sents[n - 1], 'DeepSeek': ls2[:3], '正版卡': by[n][:3]})
    經 = {'正版卡': collections.defaultdict(collections.Counter), 'DeepSeek': collections.defaultdict(collections.Counter)}
    for k, lines in R.items():
        if not 守門.可用(k, Q.get(k)):
            continue
        sents = 題文正規.切句(Q[k], '縮寫合併')
        by = collections.defaultdict(list)
        for raw in lines:
            if C.是常識(raw) or raw.lstrip().startswith('ask('):
                continue
            i = C.對句(raw, sents, 寫.get(k))
            if i:
                by[i].append(raw)
        for n, ls in by.items():
            g = C.解(T.翻(ls))
            if g:
                經['正版卡'][C.類鍵(sents[n - 1])][_簽(g)] += 1
    for k, v in ds.items():
        for n_s, ls in v['行'].items():
            ls2 = [l for l in ls if not l.lstrip().startswith('ask(')]
            o = C.解(ls2) if ls2 else []
            if o:
                經['DeepSeek'][C.類鍵(v['句'][int(n_s) - 1])][_簽(o)] += 1

    def 候(src):
        out = {}
        for c, sig in 經[src].items():
            s, n = sig.most_common(1)[0]
            tot = sum(sig.values())
            if n >= 3 and n / tot >= 2 / 3:
                out[c] = {'簽名': s, '句數': n, '佔比': round(n / tot, 2)}
        return out
    候正, 候深 = (候('正版卡'), 候('DeepSeek'))
    深可升 = {c: x for c, x in 候深.items() if c in 經['正版卡'] and 經['正版卡'][c].get(x['簽名'], 0) >= 1}
    額外 = sorted(set(經['DeepSeek']) - set(經['正版卡']))
    return {'DeepSeek 題（train＋val，過守門）': len(ds), '重疊題數': 重疊題, '逐句': dict(計), '一致率（雙向）': round(計['一致（雙向）'] / max(1, sum(計.values())), 3), '一致率（DeepSeek 涵蓋正版卡）': round((計['一致（雙向）'] + 計['DeepSeek 涵蓋正版卡']) / max(1, sum(計.values())), 3), '不一致例': 例, '句型候選_正版卡': 候正, '句型候選_DeepSeek（單獨不升）': len(候深), 'DeepSeek 候選有正版卡同簽名佐證': 深可升, 'DeepSeek 額外帶進來的句型數': len(額外), '額外句型（前30）': 額外[:30]}

def 讀錯抽30():
    d = json.loads((A方向 / 'result.json').read_text(encoding='utf-8'))
    xs = [dict(類=c['類'], **e) for c in d['讀錯類前30'] for e in c['例']]
    rnd = random.Random(SEED + 2)
    rnd.shuffle(xs)
    return xs[:30]

def main():
    t0 = time.time()
    Q, G = C.官方()
    R, 來, 寫 = C.卡們()
    from 分層 import 轉換層 as CV
    開們 = {'寬': CV.寬, '寬＋事實可不用': dict(CV.寬, 事實可不用=True)}
    寬逐, 寬句判 = 寬鬆整題(Q, G, R, 寫, 開們)
    寬計 = {}
    for 名 in 開們:
        c = collections.Counter()
        for v in 寬逐.values():
            if v['程式'] != '拒':
                continue
            a, b = (v.get(f'{名}|只程式', {}).get('判'), v.get(f'{名}|寬鬆讀', {}).get('判'))
            c[f'{a}→{b}'] += 1
        寬計[名] = dict(c)
    print('寬鬆讀', 寬計, '逐句', dict(寬句判), flush=True)
    (HERE / '寬鬆讀_逐題.json').write_text(json.dumps(寬逐, ensure_ascii=False, indent=1), encoding='utf-8')
    rows, 前10 = 讀不出句們(Q, R, 寫)
    pick = 抽樣(rows, 前10)
    print('讀不出句（有正版卡）', len(rows), '抽', len(pick), flush=True)
    逐 = []
    計類 = collections.Counter()
    型計 = collections.defaultdict(collections.Counter)
    補 = collections.defaultdict(dict)
    for i, r in enumerate(pick, 1):
        gold = C.解(T.翻(r['卡']))
        行, 不, 記 = 讀一句(r['上文'], r['句'])
        類 = 不 if 不 else 判(行, gold)
        計類[類] += 1
        型計[r['類']][類] += 1
        if 行:
            補[r['題']][r['句號']] = 行
        逐.append({**{k: r[k] for k in ('題', '句號', '句', '類', '卡')}, '行': 行, '判': 類, '問答': 記['題'], '抽數': 記['數']})
        if i % 20 == 0:
            print(f'{i}/{len(pick)} {time.time() - t0:.0f}s {dict(計類)} {dict(計)}', flush=True)
    群 = collections.defaultdict(list)
    for x in 逐:
        群[x['類']].append(x)
    候選 = []
    經驗 = []
    for c, xs in 群.items():
        對 = [x for x in xs if x['判'] == '對']
        錯 = [x for x in xs if x['判'] == '錯']
        for x in 對:
            經驗.append({'題號': x['題'], '句號': x['句號'], '句型': c, '原句': x['句'], '卡': [f'''{l}. "{x['句']}" #{x['句號']}''' for l in x['行']], '樣板': 樣板(x['行'], x['句']), '來源': '逐句閱讀測驗v1（nemotron）'})
        if len(對) >= 3 and (not 錯):
            候選.append({'句型': c, '對': len(對), '錯': 0, '樣板例': 樣板(對[0]['行'], 對[0]['句']), '例句': [x['句'] for x in 對[:3]]})
    經驗檔.write_text(''.join((json.dumps(e, ensure_ascii=False) + '\n' for e in 經驗)), encoding='utf-8')
    rnd = random.Random(SEED + 1)
    for cd in 候選:
        xs = [x for x in 群[cd['句型']] if x['判'] == '對']
        rnd.shuffle(xs)
        試 = []
        for x in xs:
            if len(試) >= 2:
                break
            h = 換數(x['句'], x['卡'], rnd)
            if not h:
                continue
            ns, ng, mp = h
            上 = x['句'] if False else None
            src = next((r for r in pick if r['題'] == x['題'] and r['句號'] == x['句號']))
            上文2 = src['上文'].replace(x['句'], ns)
            行, 不, 記 = 讀一句(上文2, ns)
            g2 = C.解(T.翻(ng))
            類 = 不 if 不 else 判(行, g2)
            試.append({'題': x['題'], '原句': x['句'], '新句': ns, '換': mp, '行': 行, '判': 類})
        cd['換數字'] = 試
        cd['保留'] = len(試) == 2 and all((t['判'] == '對' for t in 試))
    print('候選', len(候選), '換數字後', sum((c['保留'] for c in 候選)), flush=True)
    題們 = sorted({x['題'] for x in 逐}, key=lambda k: int(k.split('-')[1]))
    已答 = {(x['題'], x['句號']): x['行'] for x in 逐}
    主臂 = '寬'
    閱, 問句數 = 閱讀補整題(Q, G, 寬逐, 題們, 主臂, 開們[主臂], 已答)
    整 = 整題(Q, G, 題們, 補)
    整計 = collections.Counter(((v['程式'], v['補後']) for v in 整.values()))
    型表 = sorted(((c, dict(v), v['對'] / sum(v.values())) for c, v in 型計.items() if sum(v.values()) >= 5), key=lambda t: -t[2])
    res = {'說明': '逐句閱讀測驗 v1：程式讀不出的句子，只針對那一句問 nemotron 選擇題，程式編成資訊句，逐句對正版卡（概念＋數值）。批次2 排除。', '模型': 模型, '設定': 設定, '抽樣': {'讀不出且有正版卡的句': len(rows), '抽': len(pick), '前10類每類': 每類, '種子': SEED}, '逐句四類': dict(計類), '依句型（≥5 句）正確率': [{'句型': c, '計': v, '對率': round(r, 3)} for c, v, r in 型表], '可升規則候選': 候選, '候選數': len(候選), '換數字後保留': sum((c['保留'] for c in 候選)), '整題': {'題數': len(整), '（程式, 補後）': {f'{a}→{b}': n for (a, b), n in 整計.items()}, '救回（程式拒→補後對）': sum((1 for v in 整.values() if v['程式'] == '拒' and v['補後'] == '對')), '新錯（程式拒→補後錯）': sum((1 for v in 整.values() if v['程式'] == '拒' and v['補後'] == '錯')), '逐題': 整}, '①寬鬆讀（全部題，不叫模型；（只程式→寬鬆讀）判分，只看程式拒的題）': 寬計, '①寬鬆讀逐句對正版卡': dict(寬句判), '②閱讀測驗只補寬鬆讀後還拒的題（抽樣句所屬題）': {'題數': len(閱), '需要問': sum((1 for v in 閱.values() if v['需要問'])), '問後': dict(collections.Counter((v['判'] for v in 閱.values() if v['需要問']))), '實際問小模型的句數': 問句數, '逐題': 閱}, '④讀錯30句（人工分類見 讀錯30_人工分類.md）': 讀錯抽30(), 'DeepSeek 卡對照（）': DeepSeek對照(Q, R, 寫), '呼叫': dict(計), '秒': round(time.time() - t0, 1), '平均每句問幾題': round(sum((len(x['問答']) for x in 逐)) / max(1, len(逐)), 2), '逐句': 逐}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('四類', dict(計類), '呼叫', dict(計))
    print('整題', res['整題']['（程式, 補後）'], '救', res['整題']['救回（程式拒→補後對）'], '新錯', res['整題']['新錯（程式拒→補後錯）'])
    for c, v, r in 型表[:5]:
        print('前', round(r, 2), c, v)
    for c, v, r in 型表[-5:]:
        print('後', round(r, 2), c, v)
if __name__ == '__main__':
    main()
