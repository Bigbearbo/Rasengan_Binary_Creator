# -*- coding: utf-8 -*-
from __future__ import annotations
import re
FACT_CONCEPTS = ['have', 'change', 'transfer', 'buy', 'sell', 'rate', 'price', 'duration', 'times', 'differ', 'pergroup', 'quantity', 'skip', 'unread']
ASK_CONCEPTS = ['have', 'partof', 'differ', 'quantity', 'unread']
VERB_CONCEPT = {}
for v in ('have', 'own', 'hold', 'contain', 'keep', 'carry', 'store', 'be', 'include', 'consist', 'fit', 'weigh', 'measure'):
    VERB_CONCEPT[v] = 'have'
for v in ('buy', 'purchase', 'order'):
    VERB_CONCEPT[v] = 'buy'
for v in ('sell',):
    VERB_CONCEPT[v] = 'sell'
for v in ('give', 'hand', 'send', 'lend', 'donate', 'pass', 'mail', 'offer', 'share'):
    VERB_CONCEPT[v] = 'transfer'
for v in ('cost', 'charge', 'price'):
    VERB_CONCEPT[v] = 'price'
for v in ('eat', 'lose', 'use', 'spend', 'break', 'drop', 'throw', 'remove', 'burn', 'waste', 'drink', 'take', 'pay', 'cut', 'lend', 'sell', 'give', 'leave', 'consume', 'shed', 'kill', 'destroy', 'pop', 'melt', 'fall', 'get', 'receive', 'find', 'earn', 'collect', 'pick', 'gain', 'win', 'catch', 'make', 'bake', 'save', 'grow', 'add', 'plant', 'borrow', 'bring', 'gather', 'harvest', 'score', 'produce', 'build', 'write', 'draw', 'paint', 'cook', 'knit', 'sew', 'put', 'hire', 'join', 'arrive', 'come', 'increase', 'decrease'):
    VERB_CONCEPT.setdefault(v, 'change')
for v in ('work', 'run', 'walk', 'drive', 'play', 'sleep', 'read', 'study', 'practice', 'swim', 'jog', 'ride', 'bike', 'cycle', 'train', 'travel', 'wait', 'babysit', 'do', 'watch', 'exercise', 'fly', 'sail'):
    VERB_CONCEPT.setdefault(v, 'duration')
NEG_VERBS = {'eat', 'lose', 'use', 'spend', 'break', 'drop', 'throw', 'remove', 'burn', 'waste', 'drink', 'take', 'pay', 'cut', 'lend', 'sell', 'give', 'leave', 'consume', 'shed', 'kill', 'destroy', 'pop', 'melt', 'fall', 'decrease', 'donate', 'hand', 'send', 'pass', 'mail'}
PRON = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'his', 'their', 'its', 'i', 'we', 'you', 'one'}
MONEY_Q = {'money', 'dollar', 'cent', 'much'}
TIMEU = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}

class Ctx:

    def __init__(self):
        self.person = None
        self.item = None
        self.seen = set()
        self.rates = False
        self.sells = False
        self.owners = []

def clean(w):
    if w is None:
        return None
    w = re.sub('[^a-z0-9 \\-]', '', w.lower()).strip()
    w = re.sub('\\s+', ' ', w)
    return w or None

def who(c, ctx):
    s = c.get('主詞')
    if s is None or s in PRON or c.get('主詞代名詞'):
        return ctx.person
    if s in ('there', 'it'):
        return None
    return clean(s)

def money(n):
    return n.get('單位') in ('usd', 'cent')

def item_of(n, c, ctx):
    if money(n):
        return n['單位']
    if n.get('物'):
        return clean(n['物'])
    if c.get('受詞') and c['受詞'] not in ('much', 'many', 'more', 'less', 'it', 'them'):
        return clean(c['受詞'])
    return ctx.item

def plain_numbers(c):
    out = []
    subj = clean(c.get('主詞'))
    many = len(c.get('數量', [])) > 1
    cmpk = (c.get('比較') or {}).get('k')
    for n in c.get('數量', []):
        if n['詞'].lower() in ('twice', 'double', 'triple', 'thrice', 'half', 'times'):
            continue
        if cmpk and n['值'] == cmpk and (n.get('數詞') is False) and (c['比較']['種類'] == 'times') and (n['dep'] in ('quantmod', 'nummod')) and (not n.get('物')):
            continue
        if many and n.get('物') and (clean(n['物']) == subj) and (n['dep'] == 'nummod'):
            continue
        out.append(n)
    return out

def track(c, ctx):
    s = c.get('主詞')
    if s and s not in PRON and (s not in ('there', 'it')) and (not c.get('主詞代名詞')):
        ctx.person = clean(s)

def owner_and_item(c, ctx, n):
    s = who(c, ctx)
    it = item_of(n, c, ctx)
    if s is None and it:
        s = it
    return (s, it)

def note(c, ctx, s, it):
    if s and (not c.get('主詞代名詞')) and (c.get('主詞') not in (None, 'there', 'it')) and (s != it):
        ctx.person = s
    if it:
        ctx.item = it

def choose_rule(c, ctx):
    if c.get('問句'):
        q = c['問句']
        f = q.get('旗標', [])
        if any((w in f for w in ('more', 'less', 'fewer'))) and 'than' in c['子句'].lower():
            return 'differ'
        if any((w in f for w in ('total', 'altogether', 'together', 'in all', 'combined'))):
            return 'partof'
        if any((w in f for w in ('earn', 'make', 'made'))) and ctx.sells:
            return 'quantity'
        if any((w in f for w in ('earn', 'make', 'made'))) and ctx.rates:
            return 'quantity'
        return 'have'
    nums = c.get('數量', [])
    cmp = c.get('比較')
    if cmp and cmp.get('基準'):
        return cmp['種類']
    if not nums:
        return 'skip'
    lem = c.get('原形')
    if c.get('每') and any((not x.get('時間') for x in nums)) and (lem not in ('buy', 'sell')):
        return 'rate'
    if lem in VERB_CONCEPT:
        con = VERB_CONCEPT[lem]
        if con == 'transfer' and (not (c.get('與格') or (c.get('介系詞物') or {}).get('to'))):
            con = 'change'
        if con == 'duration' and (not any((x.get('時間') for x in nums))):
            con = 'change' if lem in NEG_VERBS else 'have'
        if con == 'have' and any((x.get('時間') for x in nums)) and (not any((not x.get('時間') for x in nums))):
            con = 'duration'
        return con
    return 'have'

def fill(con, c, ctx):
    try:
        return _fill(con, c, ctx)
    except Exception:
        return []

def _fill(con, c, ctx):
    if con in ('skip', 'unread'):
        return []
    if c.get('問句'):
        return _ask(con, c, ctx)
    nums = plain_numbers(c)
    out = []
    if con == 'have':
        for n in nums:
            if n.get('百分比') or n.get('時間'):
                continue
            s, it = owner_and_item(c, ctx, n)
            if not s or not it:
                continue
            t = 'now' if (s, it) in ctx.seen else 'start'
            ctx.seen.add((s, it))
            out.append(f"have({s}, {it}, {n['值']}, {t}).")
            note(c, ctx, s, it)
        return out
    if con == 'change':
        neg = c.get('原形') in NEG_VERBS
        for n in nums:
            if n.get('百分比') or n.get('時間'):
                continue
            s, it = owner_and_item(c, ctx, n)
            if not s or not it:
                continue
            ctx.seen.add((s, it))
            out.append(f"change({s}, {it}, {('-' if neg else '')}{n['值']}).")
            note(c, ctx, s, it)
        return out
    if con == 'transfer':
        rcv = clean(c.get('與格') or (c.get('介系詞物') or {}).get('to'))
        if rcv in PRON:
            rcv = None
        g = who(c, ctx)
        if c.get('原形') in ('receive', 'get', 'borrow') and (c.get('介系詞物') or {}).get('from'):
            g, rcv = (clean(c['介系詞物']['from']), who(c, ctx))
        for n in nums:
            if n.get('時間') or n.get('百分比'):
                continue
            it = item_of(n, c, ctx)
            if not (g and rcv and it):
                continue
            out.append(f"transfer({g}, {rcv}, {it}, {n['值']}).")
            ctx.seen.add((g, it))
            ctx.seen.add((rcv, it))
            note(c, ctx, g, it)
        return out
    if con in ('buy', 'sell'):
        cnt = [n for n in nums if not money(n) and (not n.get('時間')) and (not n.get('百分比'))]
        pr = [n for n in nums if money(n)]
        s = who(c, ctx)
        if not s or not cnt:
            return []
        each = [p for p in pr if p.get('每個') or p.get('介系詞') in ('at',)]
        for k, n in enumerate(cnt):
            it = item_of(n, c, ctx)
            if not it:
                continue
            if len(each) == len(cnt):
                p = each[k]['值']
                if con == 'buy':
                    out.append(f"buy({s}, {it}, {n['值']}, price({it}, {p}, {it})).")
                else:
                    out.append(f"sell({s}, {it}, {n['值']}, {p}).")
                    ctx.sells = True
                ctx.seen.add((s, 'usd'))
            elif not pr:
                out.append(f"change({s}, {it}, {('' if con == 'buy' else '-')}{n['值']}).")
            note(c, ctx, s, it)
        if pr and (not each) and (len(pr) == 1) and (con == 'buy'):
            out.append(f"change({s}, usd, -{pr[0]['值']}).")
            ctx.seen.add((s, 'usd'))
        return out
    if con == 'rate':
        per = clean(c.get('每'))
        s = who(c, ctx) or '-'
        for n in nums:
            if n.get('時間') and (not money(n)):
                continue
            it = item_of(n, c, ctx)
            if not (per and it):
                continue
            out.append(f"rate({s}, {it}, {n['值']}, {per}).")
            ctx.rates = True
            note(c, ctx, s, it)
        return out
    if con == 'price':
        it = clean(c.get('主詞')) if c.get('主詞') not in PRON else ctx.item
        pr = [n for n in nums if money(n)]
        if not (it and pr):
            return []
        per = clean(c.get('每')) or it
        return [f"price({it}, {pr[0]['值']}, {per})."]
    if con == 'duration':
        s = who(c, ctx)
        tn = [n for n in nums if n.get('時間')]
        if not (s and tn):
            return []
        for n in tn:
            out.append(f"duration({s}, {clean(c.get('原形'))}, {n['值']}, {clean(n['物'])}).")
        return out
    if con in ('times', 'differ'):
        cmp = c.get('比較') or {}
        base = clean(cmp.get('基準'))
        if base in PRON:
            base = ctx.person
        s = who(c, ctx)
        it = None
        for n in c.get('數量', []):
            if n.get('物'):
                it = clean(n['物'])
        it = it or (clean(c.get('受詞')) if c.get('受詞') not in ('much', 'many', 'more', 'less', None) else None) or ctx.item
        if s is None and it:
            s = it
        if not (s and base and it):
            return []
        if con == 'times':
            k = cmp.get('k')
            if not k:
                return []
            out.append(f'times({s}, {base}, {it}, {k}).')
        else:
            d = [n for n in nums if not n.get('百分比')]
            if len(d) != 1:
                return []
            sign = '-' if cmp.get('k') == '-' else ''
            out.append(f"differ({s}, {base}, {it}, {sign}{d[0]['值']}).")
        ctx.seen.add((s, it))
        note(c, ctx, s, it)
        return out
    if con == 'pergroup':
        m = re.search('\\b(?:in |on )?(?:each|every|per) ([a-z]+)', c['子句'].lower())
        for n in nums:
            it = item_of(n, c, ctx)
            if m and it:
                out.append(f"pergroup({clean(m.group(1))}, {it}, {n['值']}).")
        return out
    if con == 'quantity':
        for n in nums:
            u = clean(n.get('物')) or item_of(n, c, ctx)
            if u:
                out.append(f'''quantity({n['值']}, {u}, "{clean(c['子句'])[:40]}").''')
        return out
    return []

def resolve(s, it, ctx):
    items = {i for _, i in ctx.seen}
    if it and it not in items:
        cand = [i for i in items if i.split()[-1] == it.split()[-1] or it.endswith(' ' + i) or i.endswith(' ' + it)]
        if len(cand) == 1:
            it = cand[0]
    if it is None and len(items) == 1:
        it = next(iter(items))
    owners = {o for o, i in ctx.seen if i == it}
    if s not in owners and len(owners) == 1:
        s = next(iter(owners))
    return (s, it)

def _ask(con, c, ctx):
    q = c['問句']
    it = clean(q.get('物'))
    if it in ('money',) or (q.get('類型') == 'how much' and (it is None or it in MONEY_Q)):
        it = 'usd' if it in (None, 'money') or it in MONEY_Q else it
    it = it or ctx.item
    s = who(c, ctx)
    pre = []
    for n in plain_numbers(c):
        pass
    s, it = resolve(s, it, ctx)
    if con == 'have':
        if not (s and it):
            return []
        return pre + [f'ask(have({s}, {it}, ?, now)).']
    if con == 'partof':
        if not it:
            return []
        return pre + [f'ask(partof(?, all, {it})).']
    if con == 'differ':
        cmp = c.get('比較') or {}
        base = clean(cmp.get('基準'))
        if not (s and base and it):
            return []
        return pre + [f'ask(differ({s}, {base}, {it}, ?)).']
    if con == 'quantity':
        if ctx.sells and s and any((w in q.get('旗標', []) for w in ('earn', 'make', 'made'))):
            return [f'ask(revenue({s})).']
        if not it:
            return []
        return pre + [f'''ask(quantity(?, {it}, "{s or ''} {it}")).''']
    return []
