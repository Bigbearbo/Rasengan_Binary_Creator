# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from pathlib import Path
import re
HERE = Path(__file__).resolve().parent
MAP = json.loads((HERE / '欄位對應.json').read_text(encoding='utf-8'))['種類']
NUM_RE = re.compile('^[+\\-−]?\\d+(\\.\\d+)?(/\\d+)?$')
EN = {'數量': 'quantity', '擁有': 'have', '變化': 'change', '移轉': 'transfer', '比較差': 'differ', '比較倍': 'times', '部分整體': 'partof', '比例份': 'share', '每組': 'pergroup', '速率': 'rate', '單價': 'price', '購買': 'buy', '換算': 'convert', '題內單位': 'defunit', '均分': 'split', '時段': 'duration', '週期': 'repeat', '條件': 'if', '門檻': 'threshold', '方程': 'equation', '定義': 'define', '未讀': 'unread', '問題': 'ask', '輸出格式': 'format', '年齡': 'age', '當': 'when', '目標': 'goal', '進度': 'progress', '還差': 'shortfall', '價值': 'worth', '加': 'add', '減': 'sub', '乘': 'mul', '除': 'div', '負': 'neg'}
ZH = {v: k for k, v in EN.items()}
EN_WORD = {'？': '?', '—': '-', '起': 'start', '現在': 'now', '外': 'outside', '全部': 'all'}

def S(concept, *params):
    return {'概念': concept, '參數': list(params)}

def lit(x):
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return str(x)
    if not isinstance(x, str):
        return None
    t = x.strip()
    if NUM_RE.match(t.replace('−', '-')):
        return t
    m = re.match('^小 (負號 )?(\\d+) (\\d+)$', t)
    if m:
        from fractions import Fraction
        v = Fraction(int(m.group(2)), 10 ** int(m.group(3)))
        return str(-v if m.group(1) else v)
    return None
WORDNUM = {'half': '1/2', 'a half': '1/2', 'a third': '1/3', 'one third': '1/3', 'a quarter': '1/4', 'one quarter': '1/4', 'a fourth': '1/4', 'one half': '1/2', 'twice': '2', 'double': '2', 'thrice': '3', 'triple': '3', 'two thirds': '2/3', 'three quarters': '3/4', 'three fourths': '3/4'}
SMALL = dict(zip('one two three four five six seven eight nine ten eleven twelve'.split(), range(1, 13)))

def factor_word(x):
    if x is None:
        return None
    t = str(x).strip().lower()
    if t in WORDNUM:
        return WORDNUM[t]
    m = re.match('^(\\S+)\\s+times$', t)
    if m:
        w = m.group(1)
        return lit(w) or (str(SMALL[w]) if w in SMALL else None)
    if t.endswith('%') and lit(t[:-1]):
        from fractions import Fraction
        return str(Fraction(lit(t[:-1])) / 100)
    return lit(t)

def neg(v):
    if v is None:
        return None
    return v[1:] if v.startswith('-') else '-' + v

class Ctx:

    def __init__(self, question):
        self.q = question or ''
        self.sents = _split(self.q)
        self.owners = []
        self.lot = 0
        self.last_lot = None
        self.parts = []
        self.whole = None
        self.samples = []
        self.skipped = []
        self.age_subjects = []

    def owner(self, name):
        if name and name not in self.owners:
            self.owners.append(name)

def _split(q):
    out, start = ([], 0)
    for m in re.finditer('[.?!](\\s+|$)', q):
        out.append((start, m.end()))
        start = m.end()
    if start < len(q):
        out.append((start, len(q)))
    return out

def provenance(ctx, src):
    if not src or not isinstance(src, str):
        return {'原文': None, '句號': None, '出處': '無'}
    low, s = (ctx.q.lower(), src.strip().lower())
    i = low.find(s)
    if s and i >= 0 and (low.find(s, i + 1) < 0):
        n = next((k + 1 for k, (a, b) in enumerate(ctx.sents) if a <= i < b), None)
        return {'原文': ctx.q[i:i + len(s)], '句號': n, '出處': '逐字'}
    return {'原文': src.strip(), '句號': None, '出處': '文字'}

def F(c, fm, key):
    spec = fm.get(key)
    if spec is None:
        return None
    for f in spec.split('|'):
        if f.startswith('='):
            return f[1:]
        v = c.get(f)
        if v not in (None, '', []):
            return v
    return None

def h_略過(c, fm, ctx):
    ctx.skipped.append(c.get('relation') or c.get('rule') or c.get('type'))
    return []

def word_eq(a, b):
    a, b = ((a or '').lower().rstrip('s'), (b or '').lower().rstrip('s'))
    return bool(a) and a == b

def h_問題單位(c, fm, ctx):
    out = []
    last = ctx.q[ctx.sents[-1][0]:].lower() if ctx.sents else ''
    if isinstance(ctx.whole, dict) and ctx.parts and re.search('\\b(left|remain|remaining|rest|finish)\\b', last):
        out.append(S('部分整體', ctx.whole, list(ctx.parts) + ['？剩下'], '—'))
        ctx.whole = None
    if c.get('subject') and (not c.get('base') is None):
        return [S('問題', S('擁有', c['subject'], '—', '？', '現在'))]
    if c.get('owner') and c.get('item') and (c.get('when') in ('final', 'start')):
        return [S('問題', S('擁有', c['owner'], c['item'], '？', '現在' if c['when'] == 'final' else '起'))]
    if getattr(ctx, 'bought', False) and re.search('\\b(spend|spent|cost|pay|paid|total)\\b', last):
        out.append(S('問題', S('擁有', '買方', '花費', '？', '現在')))
    prods = getattr(ctx, 'products', [])
    if prods and getattr(ctx, 'material', None) and word_eq(ctx.material, F(c, fm, '單位')):
        xs = [S('價值', n, p) for n, p in prods]
        out.append(S('問題', xs[0] if len(xs) == 1 else S('加', *xs)))
    areas = getattr(ctx, 'areas', [])
    if areas and getattr(ctx, 'deduct', False) and (len(areas) > 1):
        out.append(S('問題', S('減', *[S('擁有', r, u, '？', '現在') for r, u in areas])))
    elif len(areas) == 1:
        out.append(S('問題', S('擁有', areas[0][0], areas[0][1], '？', '現在')))
    return out + [S('問題', S('數量', '？', F(c, fm, '單位') or '—', '—')), S('輸出格式', F(c, fm, '單位') or '—', '數')]

def h_擁有(c, fm, ctx):
    subj, item = (F(c, fm, '主體'), F(c, fm, '物'))
    raw = F(c, fm, '值')
    v = lit(raw)
    if v is None:
        if raw not in (None, ''):
            ctx.skipped.append('推導值')
            return []
        return [S('未讀', '', '擁有沒有值')]
    if c.get('money_unit') == 'cent' and (c.get('currency') or '').lower() in ('dollar', 'usd'):
        v = S('換算', v, 'cent', 'dollar')
    ctx.owner(subj)
    return [S('擁有', subj or '—', item or '—', v, F(c, fm, '時點') or '起')]

def h_線性比較(c, fm, ctx):
    tgt, base, item = (F(c, fm, '目標'), F(c, fm, '基準'), F(c, fm, '物'))
    k, d = (lit(F(c, fm, '倍') or '1'), lit(F(c, fm, '差') or '0'))
    if k is None or d is None:
        return [S('未讀', '', '比較的倍或差不是字面數')]
    ctx.owner(base)
    ctx.owner(tgt)
    if c.get('money_unit') == 'cent' and d not in ('0', '0.0'):
        d = S('換算', d, 'cent', 'dollar')
    if k in ('1', '1.0'):
        return [S('比較差', tgt, base, item or '—', d)]
    if d in ('0', '0.0'):
        return [S('比較倍', tgt, base, item or '—', k)]
    return [S('比較差', tgt, S('比較倍', '？', base, item or '—', k), item or '—', d)]

def h_運算比較(c, fm, ctx):
    op, q = (c.get('operator'), lit(c.get('quantity')))
    tgt, base, item = (F(c, fm, '目標'), F(c, fm, '基準'), F(c, fm, '物'))
    if q is None:
        return [S('未讀', '', '比較量不是字面數')]
    from fractions import Fraction
    if op == '乘':
        return [S('比較倍', tgt, base, item or '—', q)]
    if op == '除':
        return [S('比較倍', tgt, base, item or '—', str(1 / Fraction(q)))]
    if op == '加':
        return [S('比較差', tgt, base, item or '—', q)]
    if op == '減':
        return [S('比較差', tgt, base, item or '—', neg(q))]
    return [S('未讀', '', f'比較運算 {op}')]

def h_巢狀比較(c, fm, ctx):
    tgt, base, item = (c.get('owner'), c.get('reference'), c.get('unit'))
    ctx.owner(base)
    ctx.owner(tgt)
    e = base
    from fractions import Fraction
    for op, q in c.get('operations') or []:
        q = lit(q)
        if q is None:
            return [S('未讀', '', '巢狀比較量不是字面數')]
        if op == '乘':
            e = S('比較倍', '？', e, item, q)
        elif op == '除':
            e = S('比較倍', '？', e, item, str(1 / Fraction(q)))
        elif op == '加':
            e = S('比較差', '？', e, item, q)
        elif op == '減':
            e = S('比較差', '？', e, item, neg(q))
        else:
            return [S('未讀', '', f'運算 {op}')]
    if not isinstance(e, dict):
        return [S('未讀', '', '沒有運算')]
    e['參數'][0] = tgt
    return [e]

def h_問句補(c, fm, ctx):
    last = ctx.q[ctx.sents[-1][0]:].lower() if ctx.sents else ''
    m = re.search('\\b(how many|how much|what|who)\\b', last)
    if m:
        last = last[m.start():]
    hit = [o for o in ctx.owners if o and re.search('\\b' + re.escape(o.lower()) + '\\b', last)]
    item = F(c, fm, '物')
    if len(hit) == 1:
        return [S('問題', S('擁有', hit[0], item or '—', '？', '現在'))]
    return [S('問題', S('數量', '？', item or '—', '—'))]

def h_名稱問題(c, fm, ctx):
    roles = c.get('roles') or []
    mode = c.get('mode')
    if mode == 'difference' and len(roles) == 2:
        return [S('問題', S('比較差', roles[0], roles[1], '—', '？'))]
    if mode not in ('single', 'total', None):
        return [S('未讀', '', f'問法 {mode}')]
    if len(roles) == 1 and mode != 'total':
        return [S('問題', S('擁有', roles[0], '—', '？', '現在'))]
    if roles:
        return [S('問題', S('部分整體', '？', roles, '—'))]
    return h_問題單位({'unit': c.get('unit')}, {'單位': 'unit'}, ctx)

def h_加總問題(c, fm, ctx):
    roles = c.get('roles') or []
    view = (c.get('view') or c.get('operation') or '').lower()
    unit = c.get('unit')
    if not roles:
        return [S('問題', S('數量', '？', unit or '—', '—'))]
    if any((w in view for w in ('diff', 'more', 'less', 'fewer'))):
        if len(roles) == 2:
            return [S('問題', S('比較差', roles[0], roles[1], '—', '？'))]
        return [S('未讀', '', f'差的問法 {view}')]
    if len(roles) == 1:
        return [S('問題', S('擁有', roles[0], '—', '？', '現在'))]
    if view in ('selected', 'category_aggregate', 'aggregate', 'total', 'sum', ''):
        return [S('問題', S('部分整體', '？', roles, '—'))]
    return [S('未讀', '', f'問法 {view}')]

def h_運算問題(c, fm, ctx):
    op, ops = (c.get('operation'), c.get('operands') or [])
    refs = [S('擁有', o[0], o[1] if len(o) > 1 else '—', '？', '現在') for o in ops]
    if op == 'total' and refs:
        return [S('問題', S('部分整體', '？', refs, '—'))]
    if op in ('holding', 'single') and len(refs) == 1:
        return [S('問題', refs[0])]
    if op in ('difference',) and len(refs) == 2:
        return [S('問題', S('比較差', refs[0], refs[1], '—', '？'))]
    return [S('未讀', '', f'問法 {op}')]

def h_年齡(c, fm, ctx):
    terms = c.get('terms') or []
    rule = c.get('rule')
    exprs = []
    for t in terms:
        w = lit(t.get('weight'))
        if w is None:
            return [S('未讀', '', '年齡權重不是字面數')]
        ctx.owner(t.get('subject'))
        if 'years_from_now' in t:
            y = lit(t.get('years_from_now'))
            if y is None:
                return [S('未讀', '', '年齡時點不是字面數')]
            a = S('年齡', t['subject'], y if y.startswith('-') else '+' + y)
        elif 'at_age_of' in t:
            anc = lit(t.get('anchor_age'))
            if anc is None:
                return [S('未讀', '', '年齡錨點不是字面數')]
            a = S('年齡', t['subject'], S('當', t['at_age_of'], anc))
        else:
            return [S('未讀', '', '年齡項欄位不明')]
        exprs.append(a if w in ('1',) else S('乘', w, a))
    if rule == 'age_at_time':
        if len(exprs) != 1:
            return [S('未讀', '', '年齡所求不是單項')]
        return [S('問題', exprs[0])]
    total, off = (lit(c.get('total')), lit(c.get('offset') or '0'))
    if total is None or off is None or (not exprs):
        return [S('未讀', '', '年齡總和不是字面數')]
    left = exprs[0] if len(exprs) == 1 else S('加', *exprs)
    if off not in ('0',):
        left = S('加', left, off)
    return [S('方程', left, total)]

def h_dict(rel, ctx):
    out = []
    for f in rel.get('facts') or []:
        r, fd = (f.get('relation'), f.get('fields') or {})
        p = provenance(ctx, f.get('source'))
        owner, u = (fd.get('owner'), fd.get('u'))
        if r == 'initial' and lit(fd.get('n')):
            ctx.owner(owner)
            ss = [S('擁有', owner, u or '—', lit(fd['n']), '起')]
        elif r == 'compare' and lit(fd.get('n')):
            d = lit(fd['n']) if fd.get('direction') == 'more' else neg(lit(fd['n']))
            ctx.owner(owner)
            ss = [S('比較差', owner, fd.get('ref'), u or '—', d)]
        elif r == 'multiple' and factor_word(fd.get('factor')):
            ctx.owner(owner)
            ss = [S('比較倍', owner, fd.get('ref'), u or '—', factor_word(fd['factor']))]
        elif r == 'cash_initial' and lit(fd.get('n')):
            ctx.owner(owner)
            ss = [S('擁有', owner, 'dollar', lit(fd['n']), '起')]
        elif r == 'cash_fraction' and factor_word(fd.get('part')):
            who = ctx.owners[0] if fd.get('owner') in ('she', 'he', 'they') and len(ctx.owners) == 1 else owner
            ss = [S('變化', who, 'dollar', S('負', S('比例份', '現在', '？', factor_word(fd['part']))), '—')]
        elif r == 'salary_initial' and lit(fd.get('n')):
            ctx.owner(owner)
            ss = [S('擁有', owner, 'salary', lit(fd['n']), '起')]
        elif r == 'salary_raise' and factor_word(fd.get('pct')):
            who = ctx.owners[0] if len(ctx.owners) == 1 else owner
            ss = [S('變化', who, 'salary', S('比例份', '現在', '？', factor_word(fd['pct'])), '—')]
        else:
            ss = [S('未讀', f.get('source') or '', f'dict 事實 {r}')]
        for s in ss:
            s.update(p)
            s['卡'] = f'dict:{r}'
        out += ss
    q = rel.get('query') or {}
    fd = q.get('fields') or {}
    owners = fd.get('owners')
    if fd.get('owner') and fd.get('ref') and (fd.get('direction') in ('more', 'less')):
        a, b = (fd['owner'], fd['ref']) if fd['direction'] == 'more' else (fd['ref'], fd['owner'])
        qs = S('問題', S('比較差', a, b, fd.get('u') or '—', '？'))
    elif fd.get('owner') or fd.get('owner1'):
        o = fd.get('owner') or fd.get('owner1')
        if o in ('she', 'he') and len(ctx.owners) == 1:
            o = ctx.owners[0]
        qs = S('問題', S('擁有', o, fd.get('u') or '—', '？', '現在'))
    elif owners:
        names = ctx.owners if owners in ('they', 'them') else [w.strip() for w in re.split(',| and ', owners) if w.strip()]
        qs = S('問題', S('部分整體', '？', names, fd.get('u') or '—'))
    else:
        qs = S('未讀', q.get('source') or '', 'dict 問題欄位不明')
    qs.update(provenance(ctx, q.get('source')))
    qs['卡'] = 'dict:query'
    return out + [qs]

def h_目標(c, fm, ctx):
    v = lit(F(c, fm, '值'))
    if v is None:
        return [S('未讀', '', '目標不是字面數')]
    return [S('目標', F(c, fm, '主體') or '—', F(c, fm, '物') or '—', v)]

def h_進度(c, fm, ctx):
    v = lit(F(c, fm, '值'))
    if v is None:
        return [S('未讀', '', '進度不是字面數')]
    return [S('進度', F(c, fm, '主體') or '—', F(c, fm, '物') or '—', v)]

def h_還差問題(c, fm, ctx):
    view = c.get('view')
    if view != 'shortfall':
        return [S('未讀', '', f'目標問法 {view}')]
    return [S('問題', S('還差', F(c, fm, '主體') or '—', F(c, fm, '物') or '—'))]

def h_購買(c, fm, ctx):
    buyer, item = (F(c, fm, '買方'), F(c, fm, '物'))
    n, p = (lit(F(c, fm, '數量')), lit(F(c, fm, '單價')))
    if n is None or p is None:
        return [S('未讀', '', '購買的數量或單價不是字面數')]
    ctx.owner(buyer)
    return [S('購買', buyer or '—', item or '—', n, p)]

def h_錢問題(c, fm, ctx):
    view = c.get('view')
    if view == 'remaining_balance':
        return [S('問題', S('擁有', F(c, fm, '主體'), 'dollar', '？', '現在'))]
    if view in ('total_spent', 'spent', 'total_cost'):
        return [S('問題', S('擁有', F(c, fm, '主體'), '花費', '？', '現在'))]
    return [S('未讀', '', f'錢的問法 {view}')]

def h_錢問題_池(c, fm, ctx):
    if c.get('mode') != 'balance':
        return [S('未讀', '', f"比例池問法 {c.get('mode')}")]
    return [S('問題', S('擁有', c.get('owner') or '—', c.get('pool_unit') or 'dollar', '？', '現在'))]

def h_庫存移動(c, fm, ctx):
    if c.get('phase') not in (None, 'actual'):
        return [S('未讀', '', f"庫存移動 phase={c.get('phase')}")]
    v = lit(c.get('amount'))
    if v is None:
        return [S('未讀', '', '移動量不是字面數')]
    g, r = (c.get('from_owner'), c.get('to_owner'))
    if g:
        ctx.movers = getattr(ctx, 'movers', []) + [g]
    return [S('移轉', g or '外', r or '外', c.get('item') or '—', v, '—')]

def h_檢視問題(c, fm, ctx):
    view = (c.get('view') or '').lower()
    op = (c.get('operation') or '').lower()
    unit = c.get('unit')
    sel = c.get('selected')
    if c.get('relation') == 'container_query':
        L = [S('擁有', f'lot{k}', '內容', '？', '現在') for k in c.get('left') or []]
        R = [S('擁有', f'lot{k}', '內容', '？', '現在') for k in c.get('right') or []]
        if op == 'difference' and len(L) == 1 and (len(R) == 1):
            a, b = (L[0], R[0]) if c.get('direction') != 'less' else (R[0], L[0])
            return [S('問題', S('比較差', a, b, '—', '？'))]
        if L and (not R):
            return [S('問題', S('部分整體', '？', L, '—'))] if len(L) > 1 else [S('問題', L[0])]
        return [S('未讀', '', f'容器問法 {op}')]
    main = list(dict.fromkeys(getattr(ctx, 'movers', [])))
    who = main[0] if len(main) == 1 else '—'
    if view in ('current', 'remaining_count', 'remaining_stock') and (not sel):
        return [S('問題', S('擁有', who, unit or '—', '？', '現在'))]
    if view == 'start' and (not sel):
        return [S('問題', S('擁有', who, unit or '—', '？', '起'))]
    if view == 'enumerated_total':
        mem = getattr(ctx, 'members', [])
        if mem and unit not in {m for _, m in mem}:
            return [S('問題', S('部分整體', '？', [S('擁有', l, m, '？', '現在') for l, m in mem], '—'))]
        return [S('問題', S('部分整體', '？', '全部', unit or '—'))]
    if sel and view in ('difference', 'total'):
        refs = []
        for grp in sel:
            if len(grp) == 2 and all((isinstance(x, str) for x in grp)):
                grp = [grp]
            if len(grp) != 1:
                return [S('未讀', '', '選取多項')]
            o, i = grp[0]
            refs.append(S('價值', o, i))
        if view == 'difference' and len(refs) == 2:
            return [S('問題', S('比較差', refs[0], refs[1], '—', '？'))]
        if view == 'total':
            return [S('問題', S('部分整體', '？', refs, '—'))]
    return [S('未讀', '', f'問法 {view}')]

def h_比例取出(c, fm, ctx):
    item, basis = (c.get('item'), c.get('basis'))
    f, removed = (lit(c.get('fraction')), lit(c.get('removed')))
    if f is not None and basis in ('initial', 'remaining', 'current'):
        base = '起' if basis == 'initial' else '現在'
        return [S('變化', '—', item, S('負', S('比例份', base, '？', f)), '—')]
    if basis == 'absolute' and removed is not None:
        return [S('變化', '—', item, neg(removed), '—')]
    return [S('未讀', '', f'取出 basis={basis}')]

def h_比例池(c, fm, ctx):
    f, fixed = (lit(c.get('fraction') or '0'), lit(c.get('fixed') or '0'))
    basis, owner, unit = (c.get('basis'), c.get('owner'), c.get('pool_unit') or 'dollar')
    if f is None or fixed is None or basis not in ('original', 'current'):
        return [S('未讀', '', f'比例池 basis={basis}')]
    part = S('比例份', '起' if basis == 'original' else '現在', '？', f)
    amt = part if fixed in ('0',) else S('加', part, fixed)
    if f in ('0',):
        amt = fixed
    d = S('負', amt) if c.get('direction') == 'out' else amt
    return [S('變化', owner or '—', unit, d, c.get('step') and f"第{c['step']}步" or '—')]

def h_樣本(c, fm, ctx):
    n, m = (lit(c.get('count')), lit(c.get('measurement')))
    if n is None or m is None:
        return [S('未讀', '', '樣本不是字面數')]
    ctx.samples.append((n, m))
    return [S('數量', m, c.get('unit') or '—', f'樣本{len(ctx.samples)}×{n}')]

def h_樣本問題(c, fm, ctx):
    if c.get('operation') != 'missing_sample':
        return [S('未讀', '', f"樣本問法 {c.get('operation')}")]
    size, mean = (lit(str(c.get('sample_size'))), lit(c.get('target_mean')))
    if mean is None:
        ns = re.findall('\\d+(?:\\.\\d+)?', str(c.get('target_mean') or ''))
        mean = ns[0] if len(ns) == 1 else None
    if size is None or mean is None or (not ctx.samples):
        return [S('未讀', '', '平均目標不是字面數')]
    terms = [m if n == '1' else S('乘', n, m) for n, m in ctx.samples]
    from fractions import Fraction
    have = sum((Fraction(n) for n, _ in ctx.samples))
    miss = Fraction(size) - have
    if miss != 1:
        return [S('未讀', '', '缺的樣本不是 1 個')]
    return [S('方程', S('加', *terms, '？缺的樣本'), S('乘', mean, size)), S('問題', S('數量', '？', c.get('unit') or '—', '—'))]

def h_群體總數(c, fm, ctx):
    v = lit(c.get('amount'))
    if v is None:
        return [S('未讀', '', '群體總數不是字面數')]
    ctx.whole = '全體'
    return [S('擁有', '全體', c.get('unit') or '—', v, '起')]

def _path(attrs):
    attrs = [a for a in attrs or [] if a]
    return '/'.join(attrs) if attrs else '全體'

def h_子群(c, fm, ctx):
    basis, name = (c.get('basis'), c.get('restriction'))
    parent = [p[0] if isinstance(p, list) else p for p in c.get('parent') or []]
    base, me = (_path(parent), _path(parent + [name]))
    if basis == 'fraction_of_subgroup' and lit(c.get('share')):
        return [S('比例份', base, me, lit(c['share']))]
    if basis == 'explicit_remainder':
        ex = [_path(parent + (e if isinstance(e, list) else [e])) for e in c.get('excludes') or []]
        return [S('部分整體', base, ex + [me], '—')]
    return [S('未讀', '', f'子群 basis={basis}')]

def h_子群問題(c, fm, ctx):
    req, exc = (c.get('required_attributes'), c.get('excluded_attribute'))
    if req and exc:
        return [S('問題', S('比較差', _path(req), _path(req + [exc]), '—', '？'))]
    sel = c.get('selected') or []
    names = [_path(x if isinstance(x, list) else [x]) for x in sel]
    if len(names) == 1:
        return [S('問題', S('擁有', names[0], '—', '？', '現在'))]
    return [S('問題', S('部分整體', '？', names, '—'))]

def h_比例分項(c, fm, ctx):
    subj, unit, dest = (c.get('subject'), c.get('unit'), c.get('destination'))
    whole = S('擁有', subj, unit, '？', '起')
    f, basis = (lit(c.get('fraction')), c.get('basis'))
    out = []
    if basis == 'original' and f is not None:
        out = [S('比例份', whole, dest, f)]
    elif basis == 'remaining' and f is None:
        out = [S('部分整體', whole, list(ctx.parts) + ['？' + dest], '—')]
    elif basis == 'remaining' and f is not None:
        rest = S('減', whole, *ctx.parts) if ctx.parts else whole
        out = [S('比例份', rest, dest, f)]
    else:
        out = [S('未讀', '', f'比例分項 basis={basis}')]
    ctx.parts.append(dest)
    ctx.whole = whole if f is not None else None
    return out

def h_計數批(c, fm, ctx):
    v = lit(c.get('count'))
    ctx.lot += 1
    ctx.last_lot = (f'批{ctx.lot}', c.get('unit'))
    if v is None:
        return [S('未讀', '', '批數不是字面數')]
    return [S('擁有', f'批{ctx.lot}', c.get('unit') or '—', v, '起')]

def h_成員數(c, fm, ctx):
    if not ctx.last_lot:
        return [S('未讀', '', '成員數前面沒有批')]
    lot = ctx.last_lot[0]
    a = lit(c.get('amount'))
    if a is None:
        return [S('未讀', '', '成員數不是字面數')]
    ctx.members = getattr(ctx, 'members', [])
    if c.get('basis') == 'per_member':
        ctx.members.append((lot, c.get('member')))
        return [S('每組', lot, c.get('member'), a)]
    if c.get('basis') == 'lot_total':
        ctx.members.append((lot, c.get('member')))
        return [S('擁有', lot, c.get('member'), a, '起')]
    return [S('未讀', '', f"成員數 basis={c.get('basis')}")]

def h_容器批(c, fm, ctx):
    k, n, per = (c.get('key'), lit(str(c.get('containers'))), lit(str(c.get('members_per_container'))))
    if n is None or per is None:
        return [S('未讀', '', '容器批不是字面數')]
    lot = f'lot{k}'
    return [S('擁有', lot, c.get('container') or '容器', n, '起'), S('每組', lot, '內容', per)]

def h_賣出(c, fm, ctx):
    n, r = (lit(c.get('quantity')), lit(c.get('rate')))
    if n is None or r is None:
        return [S('未讀', '', '賣出數或單價不是字面數')]
    return [S('擁有', c.get('actor'), c.get('item'), n, '起'), S('單價', f"{c.get('actor')}:{c.get('item')}", r, c.get('denominator') or 'each')]

def h_合計比較(c, fm, ctx):
    L, R, off = (c.get('left') or [], c.get('right') or [], lit(c.get('offset') or '0'))
    if not L or off is None:
        return [S('未讀', '', '合計比較欄位不明')]
    if c.get('money_unit') == 'cent' and off != '0':
        off = S('換算', off, 'cent', 'dollar')
    left = L[0] if len(L) == 1 else S('加', *L)
    rs = list(R) + ([] if off == '0' and R else [off])
    right = rs[0] if len(rs) == 1 else S('加', *rs)
    return [S('方程', left, right)]

def h_總量(c, fm, ctx):
    v, subs = (lit(c.get('value')), c.get('subjects') or [])
    if v is None or not subs:
        return [S('未讀', '', '總量不是字面數')]
    return [S('部分整體', v, subs, '—')]

def h_仿射(c, fm, ctx):
    e = c.get('reference')
    from fractions import Fraction
    for o in c.get('operations') or []:
        q = lit(o.get('value'))
        op = o.get('operation')
        if q is None:
            return [S('未讀', '', '仿射量不是字面數')]
        if op == '乘':
            e = S('比較倍', '？', e, '—', q)
        elif op == '除':
            e = S('比較倍', '？', e, '—', str(1 / Fraction(q)))
        elif op == '加':
            e = S('比較差', '？', e, '—', q)
        elif op == '減':
            e = S('比較差', '？', e, '—', neg(q))
        else:
            return [S('未讀', '', f'仿射運算 {op}')]
    if not isinstance(e, dict):
        return [S('未讀', '', '仿射沒有運算')]
    e['參數'][0] = c.get('subject')
    return [e]

def h_每件價格(c, fm, ctx):
    n, p = (lit(c.get('quantity')), lit(c.get('price')))
    if n is None or p is None:
        return [S('未讀', '', '每件價格不是字面數')]
    ctx.bought = True
    return [S('購買', '買方', c.get('item') or '—', n, p)]

def h_狀態(c, fm, ctx):
    v = lit(c.get('quantity'))
    if v is None or c.get('state') not in (0, '0'):
        return [S('未讀', '', '狀態不是起始字面數')]
    ctx.state = c.get('unit')
    return [S('擁有', '狀態', c.get('unit') or '—', v, '起')]

def h_百分比變化(c, fm, ctx):
    p, op = (lit(c.get('percent')), c.get('operator'))
    if p is None or op not in ('加', '減') or c.get('reference_state') != c.get('from_state'):
        return [S('未讀', '', '百分比變化欄位不明')]
    from fractions import Fraction
    part = S('比例份', '現在', '？', str(Fraction(p) / 100))
    return [S('變化', '狀態', c.get('unit') or '—', part if op == '加' else S('負', part), '—')]

def h_狀態問題(c, fm, ctx):
    last = ctx.q[ctx.sents[-1][0]:].lower() if ctx.sents else ''
    if re.search('reduc|decreas|increas|discount|more|less|differ|change|save', last):
        return [S('未讀', '', '所求不是現在的狀態量（問的是差）')]
    if getattr(ctx, 'state', None):
        return [S('問題', S('擁有', '狀態', ctx.state, '？', '現在'))]
    return h_問題單位(c, {'單位': 'unit'}, ctx)

def h_觀測庫存(c, fm, ctx):
    v = lit(c.get('quantity'))
    if v is None:
        return [S('未讀', '', '觀測庫存不是字面數')]
    return [S('擁有', c.get('owner') or '—', c.get('item') or '—', v, '現在')]

def h_價格觀察(c, fm, ctx):
    v = lit(c.get('value'))
    if v is None:
        return [S('未讀', '', '價格不是字面數')]
    ctx.stages = getattr(ctx, 'stages', {})
    ctx.stages[c.get('stage_index')] = c.get('stage')
    return [S('擁有', f"{c.get('item')}@{c.get('stage')}", 'dollar', v, '起')]

def h_價格調整(c, fm, ctx):
    f, op = (lit(c.get('fraction')), c.get('operation'))
    st = getattr(ctx, 'stages', {})
    if f is None or op not in ('keep', 'discount', 'markup') or c.get('stage') not in st:
        return [S('未讀', '', f'價格調整 {op}')]
    lab = c.get('basis_label') or st.get(c.get('basis_stage')) or ('original' if c.get('basis_stage') in (0, '0') else c.get('basis'))
    base = f"{c.get('item')}@{lab}"
    tgt = f"{c.get('item')}@{st[c['stage']]}"
    from fractions import Fraction
    k = {'keep': Fraction(f), 'discount': 1 - Fraction(f), 'markup': 1 + Fraction(f)}[op]
    return [S('比較倍', tgt, base, 'dollar', str(k))]

def h_價格問題(c, fm, ctx):
    if c.get('view') not in ('original',):
        return [S('未讀', '', f"價格問法 {c.get('view')}")]
    return [S('問題', S('擁有', f"{c.get('item')}@original", 'dollar', '？', '現在'))]

def h_單位率(c, fm, ctx):
    nu, de = (lit(F(c, fm, '分子值') or '1'), lit(F(c, fm, '分母值') or '1'))
    if nu is None or de is None:
        return [S('未讀', '', '速率不是字面數')]
    from fractions import Fraction
    v = str(Fraction(nu) / Fraction(de))
    return [S('速率', F(c, fm, '主體') or '—', F(c, fm, '分子單位') or '—', v, F(c, fm, '分母單位') or '—')]

def h_數量(c, fm, ctx):
    v = lit(F(c, fm, '值'))
    if v is None:
        return [S('未讀', '', '數量不是字面數')]
    return [S('數量', v, F(c, fm, '單位') or '—', '—')]

def h_外層批量(c, fm, ctx):
    v = lit(c.get('count'))
    if v is None:
        return [S('未讀', '', '外層批量不是字面數')]
    return [S('數量', v, c.get('unit') or '—', '—')]

def h_每組關係(c, fm, ctx):
    v = lit(c.get('per_group'))
    if v is None:
        return [S('未讀', '', '每組量不是字面數')]
    return [S('速率', '—', c.get('unit') or '—', v, c.get('container') or '—')]

def h_面額(c, fm, ctx):
    v = lit(c.get('face_value_cents'))
    if v is None or not c.get('slot'):
        return [S('未讀', '', '面額不是字面數')]
    ctx.slots = getattr(ctx, 'slots', []) + [c['slot']]
    return [S('單價', c['slot'], S('換算', v, 'cent', 'dollar'), 'coin')]

def h_面額問題(c, fm, ctx):
    owners, view = (c.get('owners') or [], c.get('view'))
    slots = getattr(ctx, 'slots', [])

    def money(o):
        xs = [S('價值', s, '—') for s in slots if s.split('/')[0] == o]
        return None if not xs else xs[0] if len(xs) == 1 else S('加', *xs)
    ms = [money(o) for o in owners]
    if not ms or any((m is None for m in ms)):
        return [S('未讀', '', '面額問題找不到硬幣')]
    if view == 'value_difference' and len(ms) == 2:
        return [S('問題', S('比較差', ms[0], ms[1], '—', '？'))]
    if view in ('face_value', 'total_value', 'value'):
        return [S('問題', ms[0] if len(ms) == 1 else S('加', *ms))]
    return [S('未讀', '', f'面額問法 {view}')]

def h_路段(c, fm, ctx):
    p, per, secs = (lit(c.get('pace_amount')), lit(c.get('pace_period_seconds')), lit(c.get('active_seconds')))
    if c.get('given_measure') == 'distance' and None not in (p, per, lit(c.get('value'))):
        slot = c.get('slot') or c.get('actor')
        ctx.legtimes = getattr(ctx, 'legtimes', []) + [slot]
        return [S('擁有', slot, 'hour', S('乘', S('除', lit(c['value']), p), S('除', per, '3600')), '起')]
    if c.get('given_measure') != 'active_time' or None in (p, per, secs):
        return [S('未讀', '', '路段不是速度×時間')]
    ctx.legs = getattr(ctx, 'legs', []) + [(c.get('slot') or c.get('actor'), c.get('pace_unit') or 'mile')]
    return [S('擁有', c.get('slot') or c.get('actor'), c.get('pace_unit') or 'mile', S('乘', p, S('除', secs, per)), '起')]

def h_路程總長(c, fm, ctx):
    v = lit(c.get('value'))
    if v is None:
        return [S('未讀', '', '全程不是字面數')]
    ctx.route_total = c.get('unit') or 'mile'
    return [S('擁有', '全程', c.get('unit') or 'mile', v, '起')]

def h_路程問題(c, fm, ctx):
    sel = c.get('selected_leg_slots') or []
    lt = [s for s in getattr(ctx, 'legtimes', []) if s in sel]
    if c.get('view') == 'active' and lt and (len(lt) == len(sel)) and ((c.get('unit') or '') == 'hour'):
        refs = [S('擁有', s, 'hour', '？', '現在') for s in lt]
        return [S('問題', refs[0] if len(refs) == 1 else S('加', *refs))]
    legs = [(s, u) for s, u in getattr(ctx, 'legs', []) if s in sel]
    if not legs:
        return [S('未讀', '', '路程問題找不到路段')]
    refs = [S('擁有', s, u, '？', '現在') for s, u in legs]
    if c.get('view') == 'remaining_distance' and getattr(ctx, 'route_total', None):
        return [S('問題', S('減', S('擁有', '全程', ctx.route_total, '？', '現在'), *refs))]
    if c.get('view') in ('total_distance', 'traveled_distance'):
        return [S('問題', refs[0] if len(refs) == 1 else S('加', *refs))]
    return [S('未讀', '', f"路程問法 {c.get('view')}")]

def h_矩形(c, fm, ctx):
    sides = [lit(x) for x in c.get('sides') or []]
    n = lit(c.get('count') or '1')
    if len(sides) != 2 or None in sides or n != '1' or (len(set(c.get('side_units') or [])) > 1):
        return [S('未讀', '', '矩形面積欄位不明')]
    ctx.areas = getattr(ctx, 'areas', [])
    name = f"{c.get('region') or '區域'}#{len(ctx.areas) + 1}"
    ctx.areas.append((name, c.get('area_unit') or '—'))
    return [S('面積', name, sides, c.get('area_unit') or '—')]

def h_扣除標記(c, fm, ctx):
    ctx.deduct = True
    return []

def h_期初(c, fm, ctx):
    v = lit(c.get('quantity'))
    if v is None:
        return [S('未讀', '', '期初不是字面數')]
    ctx.owner(c.get('owner'))
    return [S('擁有', c.get('owner') or '—', c.get('unit') or '—', v, '起')]

def h_轉帳(c, fm, ctx):
    k = c.get('id')
    unit = c.get('unit') or '—'
    name = f'轉帳{k}'
    out = []
    b = c.get('basis')
    if lit(c.get('literal')):
        out.append(S('擁有', name, unit, lit(c['literal']), '起'))
    elif isinstance(b, dict) and b.get('kind') == 'transfer' and lit(c.get('multiplier') or '1') and lit(c.get('offset') or '0'):
        m, o = (lit(c.get('multiplier') or '1'), lit(c.get('offset') or '0'))
        base = f"轉帳{b.get('event')}"
        out.append(S('比較差', name, S('比較倍', '？', base, unit, m), unit, o) if o != '0' else S('比較倍', name, base, unit, m))
    else:
        return [S('未讀', '', '轉帳量不明')]
    out.append(S('移轉', c.get('giver') or '外', c.get('receiver') or '外', unit, S('擁有', name, unit, '？', '起')))
    return out

def h_結餘問題(c, fm, ctx):
    if c.get('kind') != 'balance':
        return [S('未讀', '', f"問法 {c.get('kind')}")]
    return [S('問題', S('擁有', c.get('owner') or '—', c.get('unit') or '—', '？', '現在'))]

def h_標價(c, fm, ctx):
    v = lit(c.get('price_cents'))
    if v is None:
        return [S('未讀', '', '標價不是字面數')]
    return [S('擁有', f"{c.get('item')}@單價", 'dollar', S('換算', v, 'cent', 'dollar'), '起')]

def h_購買數(c, fm, ctx):
    v = lit(c.get('count'))
    if v is None:
        return [S('未讀', '', '購買數不是字面數')]
    return [S('擁有', c.get('owner') or '—', c.get('item') or '—', v, '起')]

def h_價格調整_總(c, fm, ctx):
    if 'discount_fraction' not in c and 'reduction_cents' not in c:
        return h_價格調整(c, fm, ctx)
    f, r = (lit(c.get('discount_fraction')), lit(c.get('reduction_cents')))
    tgt = c.get('target')
    ctx.receipt_adj = (c.get('basis'), f, r, tgt)
    from fractions import Fraction
    if c.get('basis') == 'per_item' and isinstance(tgt, str):
        base = f'{tgt}@單價'
        if f is not None:
            return [S('比較倍', f'{tgt}@折後', base, 'dollar', str(1 - Fraction(f)))]
        if r is not None:
            return [S('比較差', f'{tgt}@折後', base, 'dollar', S('負', S('換算', r, 'cent', 'dollar')))]
    if c.get('basis') == 'receipt_subtotal' and f is not None:
        return [S('比較倍', '收據@折後', '收據@小計', 'dollar', str(1 - Fraction(f)))]
    return [S('未讀', '', f"收據折扣 basis={c.get('basis')}")]

def h_收據問題(c, fm, ctx):
    adj = getattr(ctx, 'receipt_adj', None)
    if c.get('measure') != 'amount_paid' or adj is None:
        return [S('未讀', '', f"收據問法 {c.get('policy')}")]
    basis, f, r, tgt = adj
    owner, item = (c.get('owner'), c.get('item'))
    if basis == 'per_item':
        return [S('問題', S('乘', S('擁有', owner, item, '？', '現在'), S('擁有', f'{item}@折後', 'dollar', '？', '現在')))]
    items = tgt if isinstance(tgt, list) else [tgt]
    sub = [S('乘', S('擁有', owner, i, '？', '現在'), S('擁有', f'{i}@單價', 'dollar', '？', '現在')) for i in items]
    return [S('方程', S('擁有', '收據@小計', 'dollar', '？', '起'), sub[0] if len(sub) == 1 else S('加', *sub)), S('問題', S('擁有', '收據@折後', 'dollar', '？', '現在'))]

def h_分類全集(c, fm, ctx):
    v = lit(c.get('amount'))
    if v is None:
        return [S('未讀', '', '全集不是字面數')]
    ctx.cats = []
    return [S('擁有', '全集', c.get('unit') or '—', v, '起')]

def h_互斥集合(c, fm, ctx):
    cats = getattr(ctx, 'cats', None)
    if cats is None:
        return [S('未讀', '', '互斥集合前面沒有全集')]
    lab, basis, r = (c.get('label'), c.get('basis'), lit(c.get('ratio')))
    out = []
    if basis == 'original' and r is not None:
        out = [S('比例份', '全集', lab, r)]
    elif basis == 'remaining' and r is None:
        out = [S('部分整體', '全集', cats + [lab], '—')]
    else:
        out = [S('未讀', '', f'互斥集合 basis={basis}')]
    cats.append(lab)
    return out

def h_分類問題(c, fm, ctx):
    cats = getattr(ctx, 'cats', []) or []
    got = []
    for cat in c.get('categories') or []:
        if not isinstance(cat, list) or len(cat) != 2:
            return [S('未讀', '', '分類格式不明')]
        a, b = cat
        if a != b:
            return [S('未讀', '', '分類範圍不是單一值')]
        hit = [x for x in cats if re.fullmatch(f'read {a}', x or '')]
        if len(hit) != 1:
            return [S('未讀', '', '分類對不到標籤')]
        got.append(hit[0])
    if not got:
        return [S('未讀', '', '分類問題沒有類別')]
    return [S('問題', S('擁有', got[0], '—', '？', '現在') if len(got) == 1 else S('部分整體', '？', got, '—'))]
NEG_EVENT = {'borrow', 'remove', 'sell', 'give', 'lose', 'eat', 'use', 'spend', 'take', 'sold', 'lend', 'donate'}
POS_EVENT = {'add', 'buy', 'receive', 'get', 'return', 'gain', 'find', 'collect', 'bake', 'make'}

def _sign(ev):
    ev = (ev or '').lower()
    return -1 if ev in NEG_EVENT else 1 if ev in POS_EVENT else 0

def h_期初量(c, fm, ctx):
    v = lit(c.get('expression'))
    if v is None:
        return [S('未讀', '', '期初量不是字面數')]
    ctx.stock = (c.get('owner') or '—', c.get('unit') or '—')
    return [S('擁有', ctx.stock[0], ctx.stock[1], v, '起')]

def h_已知移動(c, fm, ctx):
    v, sg, st = (lit(c.get('amount')), _sign(c.get('event')), getattr(ctx, 'stock', None))
    if v is None or not sg or (not st):
        return [S('未讀', '', f"移動 {c.get('event')}")]
    return [S('變化', st[0], st[1], v if sg > 0 else neg(v), '—')]

def h_未知移動(c, fm, ctx):
    sg, st = (_sign(c.get('event')), getattr(ctx, 'stock', None))
    if not sg or not st or c.get('amount') is not None:
        return [S('未讀', '', f"未知移動 {c.get('event')}")]
    name = f"？{c.get('event')}的量"
    ctx.unknown_moves = getattr(ctx, 'unknown_moves', []) + [c.get('event')]
    return [S('變化', st[0], st[1], name if sg > 0 else S('負', name), '—')]

def h_期末量(c, fm, ctx):
    v, st = (lit(c.get('expression')), getattr(ctx, 'stock', None))
    if v is None or not st or c.get('observation') != 'absolute':
        return [S('未讀', '', '期末量不是字面數')]
    return [S('擁有', st[0], st[1], v, '現在')]

def h_樣本問題_總(c, fm, ctx):
    if c.get('operation') == 'mean_without_final':
        size, mean = (lit(str(c.get('sample_size'))), lit(c.get('observed_mean')))
        if size is None or mean is None or (not ctx.samples):
            return [S('未讀', '', '平均不是字面數')]
        from fractions import Fraction
        have = sum((Fraction(n) for n, _ in ctx.samples))
        rest = Fraction(size) - have
        terms = [m if n == '1' else S('乘', n, m) for n, m in ctx.samples]
        return [S('方程', S('加', '？其餘總和', *terms), S('乘', mean, size)), S('問題', S('除', S('擁有', '其餘總和', '—', '？', '現在'), str(rest)))]
    return h_樣本問題(c, fm, ctx)

def h_計時產出(c, fm, ctx):
    v, n, d = (lit(c.get('rate_value')), lit(c.get('rate_count') or '1'), lit(c.get('duration')))
    if None in (v, n, d) or lit(c.get('output_factor') or '1') != '1':
        return [S('未讀', '', '計時產出不是字面數')]
    from fractions import Fraction
    o = c.get('owner') or '—'
    return [S('速率', o, c.get('item') or '—', str(Fraction(v) / Fraction(n)), c.get('rate_clock') or '—'), S('時段', o, c.get('action') or '—', d, c.get('duration_unit') or '—')]

def h_產出差(c, fm, ctx):
    if c.get('direction') not in ('more', 'less') or not c.get('left') or (not c.get('right')):
        return [S('未讀', '', '產出差欄位不明')]
    a, b = (c['left'], c['right']) if c['direction'] == 'more' else (c['right'], c['left'])
    u = c.get('unit') or '—'
    return [S('問題', S('比較差', S('產出', a, u), S('產出', b, u), '—', '？'))]

def h_製品數量(c, fm, ctx):
    v = lit(c.get('count'))
    if v is None or c.get('phase') not in ('actual', None):
        return [S('未讀', '', '製品數量不是實際字面數')]
    ctx.products = getattr(ctx, 'products', [])
    name = f'製品#{len(ctx.products) + 1}'
    ctx.products.append((name, c.get('product')))
    return [S('擁有', name, c.get('product') or '—', v, '起')]

def h_每批耗材(c, fm, ctx):
    a, b = (lit(c.get('amount')), lit(c.get('batch') or '1'))
    if a is None or b is None:
        return [S('未讀', '', '耗材不是字面數')]
    from fractions import Fraction
    ctx.material = c.get('unit') or c.get('material')
    return [S('單價', c.get('product') or '—', str(Fraction(a) / Fraction(b)), ctx.material)]

def h_階段流(c, fm, ctx):
    d, basis, rate, amt = (c.get('direction'), c.get('basis'), lit(c.get('rate')), lit(c.get('amount')))
    unit = c.get('unit') or '—'
    if d not in ('added', 'removed'):
        return [S('未讀', '', f'階段流方向 {d}')]
    out = []
    if not getattr(ctx, 'flow_started', False):
        if d != 'added' or c.get('stage') not in (1, '1'):
            return [S('未讀', '', '階段流沒有起始')]
        ctx.flow_started = True
        ctx.flow_unit = unit
        out.append(S('擁有', '—', unit, '0', '起'))
    if rate is not None and basis in ('original stock', 'remaining stock'):
        x = S('比例份', '原有' if basis == 'original stock' else '現在', '？', rate)
        out.append(S('變化', '—', unit, S('負', x) if d == 'removed' else x, '—'))
    elif amt is not None and rate is None:
        out.append(S('變化', '—', unit, amt if d == 'added' else neg(amt), '—'))
    else:
        return [S('未讀', '', f'階段流量 basis={basis}')]
    return out

def h_階段流問題(c, fm, ctx):
    if c.get('selection') != 'balance' or not getattr(ctx, 'flow_started', False):
        return [S('未讀', '', f"階段流問法 {c.get('selection')}")]
    return [S('問題', S('擁有', '—', ctx.flow_unit, '？', '現在'))]
QUERY_SHAPE = ('view', 'operation', 'mode', 'target', 'selected', 'roles', 'operands', 'left', 'right')

def h_todo(c, fm, ctx):
    k = c.get('relation') or c.get('rule') or c.get('type')
    if isinstance(k, str) and (k.endswith('query') or k.startswith('requested')) and c.get('unit') and (not any((c.get(f) not in (None, '', [], '1') for f in QUERY_SHAPE))):
        return [S('問題', S('數量', '？', c['unit'], '—'))]
    hint = [c.get(f) for f in ('owner', 'subject', 'actor', 'buyer', 'account', 'item', 'unit', 'role') if isinstance(c.get(f), str)]
    return [S('未讀', c.get('raw_source') or c.get('source') or '', f'未支援的卡：{k}')]
HANDLERS = {k[2:]: v for k, v in dict(globals()).items() if k.startswith('h_') and callable(v)}

def kind_of(c):
    if isinstance(c, str):
        return '<字串>'
    r = c.get('relation')
    if r is not None and (not (c.get('type') == 'query' and r == 'expense')):
        return r
    if c.get('rule'):
        return 'rule:' + c['rule']
    if c.get('type'):
        return 'type:' + c['type']
    return 'None'

def to_spiral(relations, question, style=None, query=None):
    ctx = Ctx(question)
    if isinstance(relations, dict):
        out = h_dict(relations, ctx)
    else:
        out = []
        for idx, c in enumerate(relations or []):
            if isinstance(c, str):
                continue
            k = kind_of(c)
            ent = MAP.get(k) or {'處理': 'todo'}
            fn = HANDLERS.get(ent.get('處理'), h_todo)
            ss = fn(c, ent.get('欄位') or {}, ctx)
            p = provenance(ctx, c.get('source') or c.get('raw_source'))
            for s in ss:
                if s['概念'] == '未讀' and (not s['參數'][0]):
                    s['參數'][0] = p['原文'] or ''
                s.update(p)
                s['卡'] = k
                s['卡序'] = idx
            out += ss
    if query and query.get('unit') and (not any((s['概念'] == '問題' for s in out))):
        qs = S('問題', S('數量', '？', str(query['unit']).lower(), '—'))
        qs.update(provenance(ctx, query.get('source') if query.get('source') != question else None))
        qs['卡'] = 'state_table.query'
        out.append(qs)
    if style:
        return render(out, style)
    return out

def _first_field(spec):
    return None if spec is None or spec.startswith('=') else spec.split('|')[0]

def _val_back(v, card):
    if isinstance(v, dict) and v.get('概念') == '換算' and (v['參數'][1:] == ['cent', 'dollar']):
        card['money_unit'], card['currency'] = ('cent', 'dollar')
        return v['參數'][0]
    if isinstance(v, (dict, list)):
        raise ValueError('值不是字面')
    return None if v in ('—', None) else v

def restore_card(kind, sents):
    ent = MAP.get(kind) or {}
    h, fm = (ent.get('處理'), ent.get('欄位') or {})
    card = {'relation': kind} if not kind.startswith(('rule:', 'type:')) else {kind.split(':')[0]: kind.split(':', 1)[1]}
    if h == '問題單位':
        units = {x['參數'][0]['參數'][1] for x in sents if x['概念'] == '問題' and isinstance(x['參數'][0], dict) and (x['參數'][0]['概念'] == '數量')}
        if len(units) != 1 or any((x['概念'] not in ('問題', '輸出格式') for x in sents)):
            raise ValueError('所求卡不只單位')
        card['unit'] = units.pop()
        return card
    if len(sents) != 1:
        raise ValueError('一卡多句')
    s = sents[0]
    c, a = (s['概念'], s['參數'])
    if h == '名稱問題' and c == '問題' and isinstance(a[0], dict):
        q = a[0]
        if q['概念'] == '擁有':
            card.update(roles=[q['參數'][0]], mode='single')
        elif q['概念'] == '部分整體' and isinstance(q['參數'][1], list):
            card.update(roles=q['參數'][1], mode='total')
        elif q['概念'] == '比較差':
            card.update(roles=[q['參數'][0], q['參數'][1]], mode='difference')
        else:
            raise ValueError('名稱問題形狀')
        return card

    def put(param, value):
        f = _first_field(fm.get(param))
        if f:
            card[f] = value
    if h == '擁有' and c == '擁有':
        put('主體', None if a[0] == '—' else a[0])
        put('物', None if a[1] == '—' else a[1])
        put('值', _val_back(a[2], card))
    elif h == '線性比較' and c in ('比較差', '比較倍'):
        card['role'] = a[0]
        if c == '比較倍':
            card.update(reference=a[1], coefficient=a[3], offset='0')
        elif isinstance(a[1], dict):
            card.update(reference=a[1]['參數'][1], coefficient=a[1]['參數'][3], offset=_val_back(a[3], card))
        else:
            card.update(reference=a[1], coefficient='1', offset=_val_back(a[3], card))
    elif h == '購買' and c == '購買':
        for p, v in zip(('買方', '物', '數量', '單價'), a):
            put(p, v)
    elif h == '單位率' and c == '速率':
        card.update(numerator_unit=a[1], numerator=a[2], denominator_unit=a[3], denominator='1')
    elif h == '數量' and c == '數量':
        card.update(quantity=a[0], unit=a[1])
    elif h in ('目標', '進度') and c == h:
        put('主體', a[0])
        put('物', a[1])
        put('值', a[2])
    else:
        raise ValueError(f'不能還原：{h}/{c}')
    return card

def restore_stats(relations, sentences):
    by = {}
    for s in sentences:
        if '卡序' in s:
            by.setdefault(s['卡序'], []).append(s)
    n = same = 0
    for idx, c in enumerate(relations if isinstance(relations, list) else []):
        if isinstance(c, str) or idx not in by:
            continue
        try:
            card = restore_card(kind_of(c), by[idx])
        except (ValueError, KeyError, IndexError):
            continue
        n += 1
        same += all((_eqv(c.get(k), v) for k, v in card.items() if k not in ('relation', 'rule', 'type')))
    return (n, same)

def _eqv(a, b):
    from fractions import Fraction
    if a == b or (a in (None, '', '—') and b in (None, '', '—')):
        return True
    try:
        return Fraction(lit(str(a)) or str(a)) == Fraction(lit(str(b)) or str(b))
    except (ValueError, ZeroDivisionError):
        return str(a or '').lower() == str(b or '').lower()

def restore_cards(relations, sentences):
    by = {}
    for s in sentences:
        if '卡序' in s:
            by.setdefault(s['卡序'], []).append(s)
    out = []
    for idx, c in enumerate(relations):
        if isinstance(c, str):
            continue
        k = kind_of(c)
        if idx not in by:
            out.append(c)
            continue
        try:
            card = restore_card(k, by[idx])
        except (ValueError, KeyError, IndexError):
            return None
        if c.get('source'):
            card['source'] = c['source']
        out.append(card)
    return out
import importlib.util as _ilu
import sys as _sys

def _parser():
    if '資訊句_解析' not in _sys.modules:
        spec = _ilu.spec_from_file_location('資訊句_解析', HERE / '解析.py')
        mod = _ilu.module_from_spec(spec)
        _sys.modules['資訊句_解析'] = mod
        spec.loader.exec_module(mod)
    return _sys.modules['資訊句_解析']

def render(sentences, style='中'):
    return _parser().render(sentences, style)

def parse(text):
    return _parser().parse(text)
