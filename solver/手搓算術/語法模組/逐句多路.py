# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
for p in (HERE, HERE / '資訊句', HERE / '句法讀題', HERE / '資訊句' / '自動放積木'):
    if str(p) not in sys.path:
        sys.path.append(str(p))
import 共用前處理 as P
import 題文正規
_S = {}
新關係開 = True

def 開():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('逐句多路_開', 0)))
    except Exception:
        return False

def _K鍵(K):
    import hashlib
    import types
    根 = str(HERE.parents[2]).lower()
    看, 待, 檔們 = (set(), [K], [])
    while 待:
        m = 待.pop()
        f = getattr(m, '__file__', None)
        if not f or m.__name__ in 看 or (not str(f).lower().startswith(根)) or (not str(f).endswith('.py')):
            continue
        看.add(m.__name__)
        檔們.append(str(f))
        for v in list(vars(m).values()):
            if isinstance(v, types.ModuleType):
                待.append(v)
            elif callable(v) and getattr(v, '__module__', None) in sys.modules and (v.__module__ != m.__name__):
                待.append(sys.modules[v.__module__])
    h = hashlib.sha256()
    for f in sorted(set(檔們)) + [str(K.DATA), str(K.OUTD / '資料_標準.json')]:
        with open(f, 'rb') as fh:
            h.update(f.lower().encode('utf-8') + b'\x00' + hashlib.sha256(fh.read()).digest())
    try:
        import spacy
        sv = spacy.__version__
    except Exception:
        sv = '-'
    h.update(repr((K.MIN_PREC, K.MIN_PROB, getattr(K, '細鍵門檻', None), K.Z.省略開, sv, sys.version_info[:2])).encode())
    return h.hexdigest()[:20]

def _K():
    if 'R' not in _S:
        import os
        import pickle
        import tempfile
        import 構式讀題 as K
        K.A.US = K.A.unitset()
        K.Z.省略開 = False
        K.MIN_PREC = 0.7
        R, 快 = (None, None)
        if os.environ.get('構式讀題器快取', '1') != '0':
            try:
                快 = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir()) / '語法模組快取' / f'構式讀題器_{_K鍵(K)}.pkl'
                if 快.exists():
                    with open(快, 'rb') as fh:
                        rules, list_on, list_stat = pickle.load(fh)
                    R = K.Reader()
                    R.rules, R.list_on, R.list_stat = (rules, list_on, list_stat)
            except Exception:
                R = None
        if R is None:
            D = K.load()
            DS = K.load(K.OUTD / '資料_標準.json')
            ids = sorted(D, key=lambda s: int(s.split('-')[1]))
            tr, _ = K.split_ids(ids)
            lab = {p: DS[p]['行'] for p in ids}
            F = {p: K.features_problem(D[p], lab[p]) for p in ids}
            R = K.train_reader(D, tr, lab, F)
            if 快 is not None:
                try:
                    快.parent.mkdir(parents=True, exist_ok=True)
                    暫 = 快.with_name(快.name + f'.{os.getpid()}.tmp')
                    with open(暫, 'wb') as fh:
                        pickle.dump((R.rules, R.list_on, R.list_stat), fh, protocol=pickle.HIGHEST_PROTOCOL)
                    os.replace(暫, 快)
                except Exception:
                    pass
        _S.update(K=K, R=R)
    return (_S['K'], _S['R'])

def _norm(x):
    return re.sub('\\s+', '', str(x).lower()).rstrip('.')

def _cards():
    p = HERE / '資訊句' / '自動放積木' / '轉正表.json'
    if 'cards' not in _S:
        _S['cards'] = [c for c in json.loads(p.read_text(encoding='utf-8'))['卡'].values() if (c.get('內容') or {}).get('句')]
    return _S['cards']

def 卡讀(sents, qn):
    import 自動放積木 as AB
    by, ask, used = ({}, None, [])
    for card in _cards():
        c = card['內容']
        hit = {}
        for spec in c['句']:
            for n, s in enumerate(sents, 1):
                if n == qn or n in hit:
                    continue
                env = AB.match_env(spec, s)
                if env is not None:
                    try:
                        hit[n] = [AB.fill(a, env) for a in spec['動作']]
                    except KeyError:
                        pass
                    break
        if not hit:
            continue
        if c.get('問'):
            env = AB.match_env(c['問'], sents[qn - 1]) if qn else None
            if env is None:
                continue
            try:
                ask = AB.fill(c['問']['動作'], env)
            except KeyError:
                continue
        by.update(hit)
        used.append(card['id'])
    return (by, ask, used)

def _w109(q):
    import 混合入口_守門 as G
    pipeline = G._載入(None)[0]
    with G._換入():
        return pipeline.translate(q, domain='gsm')

def _locate(src, sents):
    s0 = re.sub('\\s+', ' ', str(src or '')).strip().lower().rstrip('.')
    if not s0:
        return None
    hits = [n for n, s in enumerate(sents, 1) if s0 in re.sub('\\s+', ' ', s).lower()]
    return hits[0] if len(hits) == 1 else None
_IE = {'calories', 'cookies', 'movies', 'brownies', 'goalies', 'zombies', 'rookies', 'selfies', 'smoothies', 'veggies', 'freebies', 'aunties', 'hoodies', 'beanies', 'cuties', 'magpies', 'pixies', 'prairies', 'neckties'}

def _單(x):
    if x in _IE:
        return x[:-1]
    if len(x) > 4 and x.endswith('ies'):
        return x[:-3] + 'y'
    if len(x) > 4 and x.endswith(('sses', 'xes', 'ches', 'shes', 'zes')):
        return x[:-2]
    if len(x) > 3 and x.endswith('s') and (not x.endswith(('ss', 'us', 'is'))):
        return x[:-1]
    return x

def _sing(w):
    return ' '.join((_單(x) for x in str(w).lower().split()))
_NUM = re.compile('-?\\d+(\\.\\d+)?(/\\d+)?')
_STOPW = '(?:on|in|at|for|from|to|and|with|each|per|than|as|this|that|last|every|a|an|the|if|but|so|by)'

def _人名(x, q):
    ws = str(x or '').split()
    if not ws or len(ws) > 2:
        return False
    return all((re.search('\\b' + re.escape(w[:1].upper() + w[1:]) + '\\b', q) for w in ws)) and (not re.fullmatch(_STOPW + '|he|she|they|it|there|we|i|you|' + _日月 + '|' + _句首, ws[0]))
_句首 = 'how|what|which|who|whom|whose|when|where|why|after|before|then|now|one|two|three|four|five|six|seven|eight|nine|ten|his|her|their|our|my|its|these|those|some|all|both|half|there|here|today|tomorrow|yesterday|during|while|since|once|unfortunately|however|also|finally|next|later|first|second|third|meanwhile|together|altogether|instead|mr|mrs|ms|dr'
_日月 = '(?:mon|tues|wednes|thurs|fri|satur|sun)day|january|february|march|april|may|june|july|august|september|october|november|december|christmas|halloween|easter|thanksgiving'

def _單位(f, q):
    u = _單位0(f)
    return _sing(u.split(' of ')[0]) if u else None

def _單位0(f):
    ue = f.get('unit_evidence')
    if isinstance(ue, list):
        ue = next((u for u in ue if u), None)
    if ue:
        return ue
    if f.get('currency') or f.get('money_unit'):
        return 'usd'
    src = str(f.get('source') or '').lower()
    a = str(f.get('amount') or '')
    pats = ['(?:more|less|fewer)\\s+((?:[a-z]+ ){0,3}?[a-z]+)\\s+than', 'as (?:many|much)\\s+((?:[a-z]+ ){0,3}?[a-z]+)\\s+as']
    if a:
        pats.insert(0, '(?<![\\d.])' + re.escape(a) + '\\s+((?:(?!' + _STOPW + '\\b)[a-z]+ ){0,2}(?!' + _STOPW + '\\b)[a-z]+)\\b')
    for p in pats:
        m = re.search(p, src)
        if m and (not re.fullmatch('(?:times|twice|half|as|many|much)(?: .*)?', m.group(1))):
            return m.group(1)
    return None

def 轉(f, ctx=None):
    ctx = ctx or {'q': '', '單位': {}, '主體': None}
    rel = f.get('relation')
    src = str(f.get('raw_source') or f.get('source') or '')
    if not 新關係開 and rel in ('known_quantity', 'scaled_difference', 'phased_stock_flow', 'observed_stage'):
        return None
    if rel == 'known_quantity' and (not f.get('conditional')) and _NUM.fullmatch(str(f.get('amount'))):
        role, u = (f.get('role'), _單位(f, ctx['q']))
        if _人名(role, ctx['q']) and u:
            return [f"have({role.lower()}, {u}, {f['amount']}, -)"]
        return None
    if rel == 'scaled_difference':
        role, ref = (f.get('role'), f.get('reference'))
        c, o = (str(f.get('coefficient')), str(f.get('offset')))
        u = _單位(f, ctx['q']) or ctx['單位'].get(ref) or ctx['單位'].get(role)
        if not (_人名(role, ctx['q']) and _人名(ref, ctx['q']) and u and _NUM.fullmatch(c) and _NUM.fullmatch(o)):
            return None
        role, ref = (role.lower(), ref.lower())
        if Fraction(c) == 1:
            return [f'differ({role}, {ref}, {u}, {o})'] if Fraction(o) != 0 else None
        if Fraction(o) == 0:
            return [f'times({role}, {ref}, {u}, {c})']
        return [f'differ({role}, times(?, {ref}, {u}, {c}), {u}, {o})']
    if rel == 'phased_stock_flow':
        who, a = (ctx['主體'], str(f.get('amount')))
        if not who or f.get('rate') is not None or f.get('basis') not in ('observed_quantity', 'explicit_zero') or (f.get('direction') not in ('added', 'removed')) or (not _NUM.fullmatch(a)) or (not f.get('unit')):
            return None
        sgn = '' if f['direction'] == 'added' else '-'
        return [f"change({who}, {_sing(f['unit'])}, {sgn}{a}, -)"]
    if rel == 'observed_stage':
        return []
    if rel == 'assembly_root_count' and f.get('phase') == 'bound_whole_group':
        m = re.match('\\s*(?:a|an|the|one|each|every)\\s+([a-z]+)\\b', src, re.I)
        com = (f.get('type') or {}).get('commodity')
        if m and com and re.fullmatch('\\d+(\\.\\d+)?', str(f.get('amount'))):
            return [f"rate(-, {_sing(com)}, {f['amount']}, {_sing(m.group(1))})"]
    if rel == 'assembly_component_rate':
        par, com = ((f.get('parent') or {}).get('commodity'), (f.get('component') or {}).get('commodity'))
        if par and com and re.fullmatch('\\d+(\\.\\d+)?', str(f.get('per_parent'))):
            return [f"rate(-, {_sing(com)}, {f['per_parent']}, {_sing(par)})"]
    if rel is None and f.get('type') == 'initial-stock' and re.fullmatch('\\d+(\\.\\d+)?', str(f.get('expression'))):
        if f.get('owner') and f.get('item'):
            return [f"have({f['owner']}, {_sing(f['item'])}, {f['expression']}, start)"]
    return None

def W109讀(q, sents):
    try:
        dec = _w109(q)
    except Exception as e:
        return ({}, f'W109 例外 {type(e).__name__}')
    facts = (dec.get('state_table') or {}).get('facts') or []
    if not facts:
        return ({}, 'W109 無 state_table')
    by, bad = (defaultdict(list), set())
    unit = {}
    for f in facts:
        if f.get('relation') == 'known_quantity' and (u := _單位(f, q)):
            unit.setdefault(f.get('role'), u)
    names = {w for w in re.findall('\\b[A-Z][a-z]+\\b', q) if _人名(w.lower(), q) and (not re.fullmatch(_句首, w.lower()))}
    ctx = {'q': q, '單位': unit, '主體': next(iter(names)).lower() if len(names) == 1 else None}
    for f in facts:
        n = _locate(f.get('raw_source') or f.get('source'), sents)
        if n is None:
            continue
        got = 轉(f, ctx)
        if got is None:
            bad.add(n)
        else:
            by[n] += got
    return ({n: v for n, v in by.items() if n not in bad and v}, f'facts {len(facts)}、轉出 {sum((len(v) for v in by.values()))}')

def 並列主詞守門(sents, lines, owner, qn_o):
    import os
    if os.environ.get('A1六十七並列') == '0' or not lines or (not owner):
        return None
    for n, st in enumerate(sents[:qn_o - 1], 1):
        m = re.match('^\\s*(?:[A-Z][a-z]+,? )?([A-Z][a-z]+) and ([A-Z][a-z]+) (?:together )?(?:have|has|had|own|owns|owned|collected|saved|earned|made|got|bought|picked|scored|spent)\\b(?P<r>.*)$', st)
        if not m or not re.search('\\d', m.group('r')) or re.search('(?i)\\b(?:each|both|respectively|apiece|every one)\\b', st):
            continue
        a, b = (m.group(1).lower(), m.group(2).lower())
        事實 = []
        for x in lines:
            mk = re.search('#(\\d+)\\s*$', str(x))
            if mk and 0 < int(mk.group(1)) <= len(owner) and (owner[int(mk.group(1)) - 1] == n):
                事實.append(str(x).split('"')[0].lower())
        if not 事實:
            continue
        有a = any((re.search(f'\\b{a}\\b', f) for f in 事實))
        有b = any((re.search(f'\\b{b}\\b', f) for f in 事實))
        if 有a != 有b:
            return f'並列主詞守門：第 {n} 句主詞「{m.group(1)} and {m.group(2)}」，讀出的事實只綁 {(a if 有a else b)}'
    return None

def 所求守門(qs, ask):
    s, a = (qs.lower(), _norm(ask))
    if re.search('\\b(in total|total|together|altogether|combined|in all|both|sum|all of them|between them)\\b', s) and (not re.search('partof|add\\(|total|sum', a)):
        return '所求守門：問合計，所求只有單一主體'
    if re.search('\\bhow (?:many|much) (?:[a-z]+ ){1,3}?and (?:[a-z]+ )?[a-z]+\\b', s) and (not re.search('partof|add\\(|total|sum', a)):
        return '所求守門：問兩樣（A and B），所求只有一樣'
    if re.search('\\b(next year|last year|in \\w+ years?|years? ago|years? from now|how many years|how old will|how old was)\\b', s) and re.search('year', a) and (not re.search('add\\(|sub\\(|change|age\\(', a)):
        return '所求守門：問時間推移，所求是現在的歲數'
    import 英文讀解_A1七八 as _A78
    return _A78.等給守門(qs, a)
說法正規化強制 = None

def 說法正規化開():
    if 說法正規化強制 is not None:
        return 說法正規化強制
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('說法正規化_開', 0)))
    except Exception:
        return False
場景句強制 = None

def 場景句開():
    if 場景句強制 is not None:
        return 場景句強制
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('場景句_開', 0)))
    except Exception:
        return False
比例句強制 = None

def 比例句開():
    if 比例句強制 is not None:
        return 比例句強制
    try:
        import 比例句 as RB
        return RB.開()
    except Exception:
        return False
量綱鏈句強制 = None

def 量綱鏈句開():
    if 量綱鏈句強制 is not None:
        return 量綱鏈句強制
    try:
        import 量綱鏈句 as QL
        return QL.開()
    except Exception:
        return False
份額移轉句強制 = None

def 份額移轉句開():
    if 份額移轉句強制 is not None:
        return 份額移轉句強制
    try:
        import 份額移轉句 as SH
        return SH.開()
    except Exception:
        return False
句卡模板強制 = None

def 句卡模板開():
    if 句卡模板強制 is not None:
        return 句卡模板強制
    try:
        import 句卡模板 as SK
        return SK.開()
    except Exception:
        return False

def 讀(q, 路=('卡', '構式', 'W109'), *, 英文補讀=0):
    import 英文拆接 as EJ
    if EJ.開():
        q, _ejlg = EJ.前處理(q)
        r = 讀0(q, 路, 英文補讀=英文補讀)
        return {**r, '英文拆接前處理': [x[0] for x in _ejlg]} if _ejlg else r
    return 讀0(q, 路, 英文補讀=英文補讀)

def 讀0(q, 路=('卡', '構式', 'W109'), *, 英文補讀=0):
    r = _讀(q, 路, 英文補讀=英文補讀) if 英文補讀 else _讀(q, 路)
    if r['status'] == 'ok' or not 說法正規化開():
        return r
    q2, lg = P.說法正規化(q)
    if not lg:
        return r
    r2 = _讀(q2, 路)
    info = {'改寫': q2, '記錄': [x[0] for x in lg]}
    if r2['status'] == 'ok' and (g := 群體所求守門(題文正規.切句(q2, '縮寫合併')[-1], r2.get('lines') or [])):
        r2 = {**r2, 'status': 'refused', 'value': None, '拒因': g}
    if r2['status'] == 'ok':
        return {**r2, '說法正規化': info}
    return {**r, '說法正規化': {**info, '改寫後拒因': r2.get('拒因')}}

def 群體所求守門(qs, lines):
    if not re.search('\\b(they|we|in all|altogether|combined|together|in total)\\b', qs, flags=re.I):
        return None
    who = set()
    ask = ''
    for ln in lines:
        m = re.match('\\s*(?:\\d+\\.\\s*)?(ask\\()?(have|times|differ|change)\\(([a-z][a-z ]*?), ([a-z][a-z ]*?)[,)]', ln)
        if ln.lstrip().startswith(('ask(',)) or re.match('\\s*\\d+\\.\\s*ask\\(', ln):
            ask = ln
            continue
        if m:
            who.add(m.group(3))
            if m.group(2) in ('times', 'differ'):
                who.add(m.group(4))
    who.discard('-')
    if not ask:
        return None
    if 'partof(' not in ask:
        return '群體所求守門：問句問一群，所求不是合計'
    if not all((re.search('\\b' + re.escape(w) + '\\b', ask) for w in who)):
        return '群體所求守門：合計沒涵蓋全部人'
    return None
_期數詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'twelve': 12}
_期名 = '(?:days?|weeks?|months?|years?|hours?|minutes?|nights?|mornings?|evenings?|semesters?|seasons?|games?|rounds?|trips?|sessions?)'

def 期範圍守門(qs, lines):
    if '--不要期範圍守門' in sys.argv:
        return None
    m = re.search(f"\\b(?:in|over|for|during|within)(?: the)?(?: (?:next|past|last|first|following))? (\\d+|{'|'.join(_期數詞)}) {_期名}\\b", qs, flags=re.I)
    if not m:
        return None
    n = m.group(1).lower()
    n = int(n) if n.isdigit() else _期數詞[n]
    if n < 2:
        return None
    數們 = set()
    for ln in lines:
        x = re.sub('"[^"]*"', ' ', ln)
        x = re.sub('#\\d+', ' ', x)
        x = re.sub('^\\s*\\d+\\.\\s*', ' ', x)
        for t in re.findall('(?<![a-z_])\\d+(?:\\.\\d+)?(?:/\\d+)?', x):
            try:
                數們.add(float(eval(t)) if '/' in t else float(t))
            except Exception:
                pass
    if float(n) in 數們:
        return None
    return f'期範圍守門：問句問 {m.group(0)}，但期數 {n} 沒進任何一行（期數被丟掉）'

def _讀(q, 路=('卡', '構式', 'W109'), *, 英文補讀=0, 求解=True):
    K, R = _K()
    A = K.A
    sents = 題文正規.切句(q, '縮寫合併')
    qn_o = next((k for k in range(len(sents), 0, -1) if K.is_q(sents[k - 1])), len(sents))
    atoms, owner = ([], [])
    for n, s in enumerate(sents, 1):
        a = K.atomize(s) if not K.is_q(s) else [s]
        atoms += a
        owner += [n] * len(a)
    原子 = []
    for n, (s, 對位) in enumerate(P.句位(q), 1):
        if n > len(sents):
            break
        ds = K.atomize詳(s) if not K.is_q(s) else [{'text': s, '跨度': [[0, len(s)]], '補': []}]
        for d in ds:
            原子.append({'原子': len(原子) + 1, '句號': n, 'text': d['text'], '跨度': [P.換題位(對位, x) for x in d['跨度']], '補': [{'字': b['字'], '補自': P.換題位(對位, b['補自'])} for b in d['補']]})
    names = A.problem_names(sents)
    rp = K.read_problem(atoms, names, R)
    qn = rp['qn']
    by_k = defaultdict(list)
    pre = None
    for x in rp['逐句']:
        if x.get('問句前段'):
            pre = x
            continue
        by_k[owner[x['句號'] - 1]].append((x['句號'], x['讀']))
    card, card_ask, used = 卡讀(sents, qn_o) if '卡' in 路 else ({}, None, [])
    w, w_why = W109讀(q, sents) if 'W109' in 路 else ({}, '')
    lines, per, why = ([], [], None)
    _nm = {x.lower() for x in re.findall('\\b[A-Z][a-z]+\\b', q) if _人名(x.lower(), q) and (not re.fullmatch(_句首, x.lower()))}
    主體 = next(iter(_nm)) if len(_nm) == 1 else None
    比例行 = []
    比例 = 比例句開()
    if 比例:
        import 比例句 as RB
    份額 = 份額移轉句開()
    份額試 = {}
    p06模式 = 英文補讀
    if p06模式:
        import 英文補讀接口 as EN06
        p06names = EN06.補讀人名(names, _nm, A.NAMEBAD, P)
    if 份額:
        import 份額移轉句 as SH
    for n, s in enumerate(sents, 1):
        if n == qn_o:
            continue
        cand = {}
        拆接型 = None
        ks = by_k.get(n, [])
        rb = RB.讀(s) if 比例 else None
        份額ks = None
        if 份額 and rb is None:
            if (g := SH.讀(s, lines, 主體, _nm, sents[qn_o - 1])) is not None:
                cand['份額'] = g
            elif len(ks) > 1:
                ks2, hit, 試 = ([], False, [])
                for a, r in ks:
                    ctx = lines + [f'{x}. "{atoms[b - 1]}" #{b}' for b, rr in ks2 for x in rr or []]
                    g = SH.讀(atoms[a - 1], ctx, 主體, _nm, sents[qn_o - 1])
                    hit = hit or g is not None
                    ks2.append((a, g if g is not None else r))
                    試.append((atoms[a - 1], r, g))
                份額試[n] = 試
                if hit and all((r is not None for _, r in ks2)):
                    份額ks = ks2
                    cand['份額'] = [ln for _, r in ks2 for ln in r]
        if '份額' in cand:
            pass
        elif rb is not None and (rl := RB.解程式腦行(rb, 比例行)) is not None:
            cand['比例'] = rl
        else:
            if '卡' in 路 and n in card:
                cand['卡'] = card[n]
            if '構式' in 路 and ks and all((r is not None for _, r in ks)):
                cand['構式'] = [ln for _, r in ks for ln in r]
            if 'W109' in 路 and n in w:
                cand['W109'] = w[n]
        if not cand and 場景句開():
            import 場景句 as SC
            sc = SC.讀(s, q, 主體)
            if sc is not None:
                cand['場景'] = sc
        if not cand and 句卡模板開():
            import 句卡模板 as SK
            sk = SK.讀(s, sents, n, 前文行=lines)
            if sk:
                cand['句卡'] = sk
        if not cand and len(ks) > 1:
            import 並列攤平 as BP
            if BP.開():
                sub, ok = ([], True)
                for a, r in ks:
                    if r is not None:
                        sub += r
                        continue
                    g = None
                    try:
                        import 場景句 as SC
                        g = SC._買取句(atoms[a - 1].rstrip(' .').strip(), q, 主體)
                    except Exception:
                        g = None
                    if g is None:
                        ok = False
                        break
                    sub += g
                if ok and sub:
                    cand['攤平'] = sub
        if not cand and ks:
            import 標準句規則 as SR
            if SR.開():
                sub, ok, 用 = ([], True, 0)
                for a, r in ks:
                    if r is not None:
                        sub += r
                        continue
                    ctx = lines + [f'{x}. "{s}" #{a}' for x in sub]
                    g = SR.讀(atoms[a - 1], q, 主體, ctx)
                    if g is None:
                        ok = False
                        break
                    sub += g
                    用 += 1
                if ok and 用 and sub:
                    cand['標準句'] = sub
        if n != qn_o and (not cand or all((not v for v in cand.values()))):
            import 英文拆接 as EJ
            if EJ.開():
                g = EJ.讀(s, q, 主體, lines)
                if g:
                    cand = {'拆接': g}
                    拆接型 = EJ.最近型
        elif n != qn_o and cand:
            import 英文拆接 as EJ
            if (EJ.開('未知起點') or EJ.開('未知量')) and (g := EJ.讀(s, q, 主體, lines)) and (EJ.最近型 in ('最終量', '現有量', '多N')):
                cand = {'拆接': g}
                拆接型 = EJ.最近型
        p06候 = []
        p06原路 = None
        if p06模式:
            p06候 = EN06.候選(s, q, n, sents, per, p06names, K, P, HERE)
            ids = [j for j, o in enumerate(owner) if o == n]
            for r in p06候:
                r['接線'] = '影子候選'
            靜 = [r for r in p06候 if r['模組'] in ('P03', 'P04') and r.get('可補讀', True)]
            if p06模式 == 2 and len(靜) == 1 and (len(p06候) == 1) and EN06.可補空路(cand) and (len(ids) == 1) and (atoms[ids[0]] == s):
                r = 靜[0]
                p06原路 = dict(cand)
                cand = {r['模組']: r['lines']}
                r['接線'] = '原句補讀'
        row = {'句號': n, '原句': s, '路': cand}
        if 拆接型 and '拆接' in cand:
            row['拆接型'] = 拆接型
        if p06候:
            row['P06候選'] = p06候
        if p06原路 is not None:
            row['P06原路'] = p06原路
        if n in 份額試:
            row['份額試'] = 份額試[n]
        if not cand:
            row['判'] = '沒讀出'
            why = why or f'第 {n} 句沒有一路讀出'
        elif len({tuple(sorted((_norm(x) for x in v))) for v in cand.values()}) > 1:
            row['判'] = '衝突'
            why = f"第 {n} 句衝突：{'／'.join(cand)}"
        else:
            name = next(iter(cand))
            row['判'] = '用 ' + '＋'.join(cand)
            if '構式' in cand or 份額ks is not None:
                for a, r in 份額ks if 份額ks is not None else ks:
                    lines += [f'{x}. "{atoms[a - 1]}" #{a}' for x in r]
            else:
                a0 = owner.index(n) + 1
                lines += [f'{x}. "{s}" #{a0}' for x in cand[name]]
        per.append(row)
    if pre is not None:
        wq = w.get(qn_o) if 'W109' in 路 and 新關係開 else None
        if pre['讀'] is not None and wq and ({_norm(x) for x in pre['讀']} != {_norm(x) for x in wq}):
            why = why or '問句前段衝突：構式／W109'
        elif pre['讀'] is None and (not wq):
            why = why or '問句前段沒讀出'
        else:
            lines += [f'{x}. "{atoms[qn - 1]}" #{qn}' for x in (pre['讀'] if pre['讀'] is not None else wq)]
            per.append({'句號': qn_o, '原句': sents[qn_o - 1], '問句前段': True, '路': {'構式' if pre['讀'] is not None else 'W109': list(pre['讀'] if pre['讀'] is not None else wq)}, '判': '用 ' + ('構式' if pre['讀'] is not None else 'W109')})
    ask = rp['ask']
    比例ask = RB.所求(sents[qn_o - 1], 比例行, lines, q) if 比例行 else None
    if 比例ask is not None:
        ask = 比例ask
    elif 比例行 and RB.問子群(sents[qn_o - 1], 比例行):
        why = why or '比例句：問句問子群，群量或比例組不出'
    elif card_ask is not None:
        if ask is not None and _norm(ask) != _norm(card_ask):
            why = why or '問句衝突：卡／構式'
        ask = card_ask
    拆接們 = [row['拆接型'] for row in per if row.get('拆接型')]
    拆接所求 = False
    if 拆接們:
        import 英文拆接 as EJ
        if EJ.開() and (_a := EJ.所求(sents[qn_o - 1], lines, ask, 拆接們)):
            ask, 拆接所求 = (_a, True)
    if p06模式 == 2 and any(('P06原路' in row for row in per)):
        a = EN06.所求候選(q, sents, per, p06names, K, P) if pre is None and qn_o == len(sents) and (not 比例行) else None
        if a is None:
            why = why or 'P06: 所求或靜態範圍未證實'
        elif ask is None:
            ask = a
        elif not EN06.same_static(ask, a):
            why = why or 'P06: 所求衝突'
    if p06模式 == 2 and why in (None, '第 2 句沒有一路讀出') and (pre is None) and (not 比例行) and (atoms == sents) and (qn_o == len(sents) == 3):
        repair = EN06.子集計數試接(sents, per, ask, P, HERE)
        if repair is not None:
            fact, ask = repair
            row = per[1]
            row['P06原路'] = row['路']
            row['路'] = {'P02': [fact]}
            row['判'] = '用 P02'
            row['P06候選'][0]['接線'] = '子集計數轉持有'
            lines.append(f'{fact}. "{sents[1]}" #2')
            why = None
    if p06模式 == 2 and why in (None, '第 2 句沒有一路讀出') and (pre is None) and (ask is None) and (not 比例行) and (qn_o == len(sents) == 3):
        repair = EN06.合池均分試接(sents, atoms, per, P)
        if repair is not None:
            fact, ask = repair
            row = per[1]
            row['P06原路'] = row['路']
            row['路'] = {'合池均分': [fact]}
            row['判'] = '用 合池均分'
            lines.append(f'{fact}. "{sents[1]}" #{qn - 1}')
            why = None
    if p06模式 == 2 and why == '問句前段沒讀出' and (not card_ask) and (not 比例行) and (qn_o == len(sents) == 2) and (len(per) == 1) and (qn == len(atoms)):
        repair = EN06.同類存量扣除試接(sents, per[0], ask, P, HERE)
        if repair is not None:
            fact, ask = repair
            per.append({'句號': qn_o, '原句': sents[-1], '問句前段': True, '路': {'同類存量扣除': [fact]}, '判': '用 同類存量扣除'})
            lines.append(f'{fact}. "{atoms[qn - 1]}" #{qn}')
            why = None
    out = {'逐句': per, 'ask': ask, '卡': used, 'W109': w_why, '原子': 原子}
    if why:
        return {**out, 'status': 'refused', 'value': None, '拒因': why, 'lines': lines}
    if ask is None:
        return {**out, 'status': 'refused', 'value': None, '拒因': '問句：' + str(rp['問句種']), 'lines': lines}
    if 新關係開 and (not 拆接所求) and (g := 所求守門(sents[qn_o - 1], ask)):
        return {**out, 'status': 'refused', 'value': None, '拒因': g, 'lines': lines}
    if (g := 並列主詞守門(sents, lines, owner, qn_o)):
        return {**out, 'status': 'refused', 'value': None, '拒因': g, 'lines': lines}
    if (g := 期範圍守門(sents[qn_o - 1], lines + [str(ask)])):
        return {**out, 'status': 'refused', 'value': None, '拒因': g, 'lines': lines}
    Qm, _ = K.qmod()
    lines.append(Qm.ask_line(ask, atoms[qn - 1], qn))
    if not 求解:
        return {**out, 'status': '未求解', 'value': None, '拒因': None, 'lines': lines}
    v, w2 = A.solve_cached(lines)
    if v is None and 量綱鏈句開():
        import 量綱鏈句 as QL
        alt = QL.補救(lines[:-1], ask, sents[qn_o - 1], 比例行)
        if alt is not None:
            L2 = alt[0] + [Qm.ask_line(alt[1], atoms[qn - 1], qn)]
            v2, _w = A.solve_cached(L2)
            if v2 is not None:
                lines, v, out['量綱鏈句'] = (L2, v2, {'行': alt[0], 'ask': alt[1]})
    if v is None:
        return {**out, 'status': 'refused', 'value': None, '拒因': w2, 'lines': lines}
    try:
        notes = list(A.B.solve(A.P.parse(lines)).get('註記') or [])
    except Exception:
        notes = []
    return {**out, 'status': 'ok', 'value': A.fstr(v), '拒因': None, 'lines': lines, '註記': notes}
