# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import random
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
TABLE = HERE / '方向句型表.json'
方向未登記拒 = False
方向查 = False
IRR = {'give': ('gave', 'given'), 'send': ('sent', 'sent'), 'pay': ('paid', 'paid'), 'lend': ('lent', 'lent'), 'sell': ('sold', 'sold'), 'get': ('got', 'gotten'), 'buy': ('bought', 'bought'), 'take': ('took', 'taken'), 'win': ('won', 'won'), 'steal': ('stole', 'stolen'), 'lose': ('lost', 'lost'), 'bring': ('brought', 'brought'), 'throw': ('threw', 'thrown'), 'feed': ('fed', 'fed'), 'leave': ('left', 'left'), 'spend': ('spent', 'spent'), 'teach': ('taught', 'taught'), 'hand': ('handed', 'handed'), 'mail': ('mailed', 'mailed'), 'pass': ('passed', 'passed'), 'toss': ('tossed', 'tossed'), 'offer': ('offered', 'offered'), 'deliver': ('delivered', 'delivered'), 'grab': ('grabbed', 'grabbed'), 'ship': ('shipped', 'shipped'), 'split': ('split', 'split'), 'put': ('put', 'put'), 'drop': ('dropped', 'dropped')}
_NUMW = 'a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|half|some|all|several|another|the rest|a third|a quarter|a dozen|dozens|double|twice|triple|\\w+ of'
_量頭 = f'(?:\\$\\s?\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?|(?:{_NUMW})\\b)'
PRON = {'he', 'she', 'they', 'him', 'her', 'them', 'it', 'i', 'we', 'you', 'me', 'us'}
_DET = 'the|his|her|their|my|our|its|your|a|an|each|every|one'
_量禁 = re.compile(f'^(?:{_NUMW})$|^\\$?\\d', re.I)
_虛 = '(?!(?:out|away|back|over|up|off|down|for|to|from|with|at|on|in|of|by|it)\\b)'
_人 = f"(?!{_量頭}){_虛}(?:(?:{_DET}) (?:{_虛}[a-z][\\w'’-]* ){{0,2}})?{_虛}[A-Za-z][\\w'’-]*"
MONEY = {'usd', 'dollar', 'cent', 'money', '$', 'buck'}
_BE = '(?:is|are|was|were|has been|have been|had been|will be|gets|got|get)'

def forms(v):
    v = v.lower()
    past, pp = IRR.get(v, (None, None))
    if past is None:
        past = v + 'd' if v.endswith('e') else v[:-1] + 'ied' if re.search('[^aeiou]y$', v) else v + 'ed'
        pp = past
    s3 = v[:-1] + 'ies' if re.search('[^aeiou]y$', v) else v + 'es' if re.search('(s|sh|ch|x|z|o)$', v) else v + 's'
    ing = (v[:-1] if v.endswith('e') and (not v.endswith('ee')) else v) + 'ing'
    return {v, s3, past, pp, ing}
_暫 = [None]

def load():
    if _暫[0] is not None:
        return _暫[0]
    return json.loads(TABLE.read_text(encoding='utf-8'))
_RX = {}

def 編規則(說法, 動詞):
    key = (說法, 動詞)
    if key in _RX:
        return _RX[key]
    toks = 說法.split()
    vf = forms(動詞) if 動詞 and 動詞 != '-' else set()
    parts = []
    for i, w in enumerate(toks):
        if w in ('〈給〉', '〈收〉'):
            parts.append(f"(?P<{('給' if w == '〈給〉' else '收')}>{_人})")
        elif w == '〈量〉':
            last = i == len(toks) - 1
            parts.append(f'(?P<量>{_量頭}[^.;!?]*)' if last else f'(?P<量>{_量頭}[^.;!?]*?)')
        elif w.lower() in ('is', 'are', 'was', 'were'):
            parts.append(_BE)
        elif w.lower() in vf or (vf and any((w.lower() == f for f in forms(w.lower().rstrip('s')) if f in vf))):
            parts.append('(?:\\w+ly )?(?:' + '|'.join(sorted(map(re.escape, vf | {w.lower()}), key=len, reverse=True)) + ')')
        else:
            parts.append(re.escape(w))
    rx = re.compile('(?<![\\w$])' + '\\s+'.join(parts) + '(?![\\w])', re.I)
    _RX[key] = rx
    return rx

def 比對(句, 表=None):
    表 = 表 or load()
    out = []
    for row in 表['句型']:
        rx = 編規則(row['說法'], row['動詞'])
        for m in rx.finditer(句):
            g = m.groupdict()
            if g.get('量') is None or not re.match(_量頭, g['量'], re.I):
                continue
            if any((g.get(k) and _量禁.match(g[k].split()[0]) for k in ('給', '收'))):
                continue
            out.append({'說法': row['說法'], '給': g.get('給'), '收': g.get('收'), '量': g['量'].strip(), '方向': row['方向'], '位': m.span(), '錢反': '錢 移轉(收→給)' in row['方向']})
    out.sort(key=lambda x: -(x['位'][1] - x['位'][0]))
    keep = []
    for x in out:
        if not any((x['位'][0] >= k['位'][0] and x['位'][1] <= k['位'][1] and (x['位'] != k['位'] or x['說法'] != k['說法']) for k in keep)):
            keep.append(x)
    return keep

def _norm(s):
    s = (s or '').lower().strip()
    s = re.sub(f'^(?:{_DET}) ', '', s)
    return s

def _同(a, b):
    a, b = (_norm(a), _norm(b))
    if not a or not b or a in ('-', '_') or (b in ('-', '_')):
        return False
    if a == b:
        return True
    wa, wb = (a.split(), b.split())
    return wa[-1] == wb[-1] or wa[-1].rstrip('s') == wb[-1].rstrip('s')

def _解代名(slot, t, cid, 另一方=None):
    if not slot:
        return None
    w = _norm(slot)
    names = t['候選']['who']
    for n in names:
        if re.search(f'\\b{re.escape(n)}\\b', w):
            return n
    if w.split()[-1] in PRON:
        if w in ('they', 'them', 'we', 'us'):
            return None
        前文 = []
        for c in t['子句']:
            前文.append(c['text'])
            if c['id'] == cid:
                break
        txt = ' '.join(前文).lower()
        seen = sorted(((m.start(), n) for n in names for m in re.finditer(f'\\b{re.escape(n)}\\b', txt)), reverse=True)
        for _, n in seen:
            if not 另一方 or not _同(n, 另一方):
                return n
        return None
    return w
親 = set('mom dad mother father sister brother friend grandma grandpa grandmother grandfather aunt uncle cousin teacher neighbor son daughter wife husband boss parent kid child'.split())

def _是人(w, t):
    w = _norm(w)
    if w in t['候選']['who'] or (' ' not in w and (w in 親 or w.rstrip('s') in 親)):
        return True
    return ' ' not in w and bool(re.search(f'(?<![.!?]\\s)(?<!^)\\b{re.escape(w.capitalize())}\\b', t['q']))

def 鎖方向(t, 表=None):
    表 = 表 or load()
    for c in t['子句']:
        hits = 比對(c['text'], 表)
        if not hits or not hits[0]['收'] or hits[0]['錢反']:
            continue
        h = hits[0]
        g = _解代名(h['給'], t, c['id'])
        r = _解代名(h['收'], t, c['id'], 另一方=g)
        if h['給'] and _norm(h['給']).split()[-1] in PRON and r:
            g = _解代名(h['給'], t, c['id'], 另一方=r)
        if not g or not r or _同(g, r) or (not (_是人(g, t) and _是人(r, t))):
            continue
        c['鎖']['who'] = g
        c['鎖']['action'] = 'gives'
        c['鎖']['relation'] = f'given to {r}'
        c['方向'] = h['說法']

def _子句(t, rid):
    ids = sorted((c['id'] for c in t['子句']), key=len, reverse=True)
    return next((c for c in ids if rid == c or (rid.startswith(c) and rid[len(c):].isalpha() and (not rid[len(c):len(c) + 1].isdigit()))), None)

def _rows(rows):
    import 填表讀題 as T
    return T._列格(rows)

def 查方向(t, rows, 表=None):
    表 = 表 or load()
    L = _rows(rows)
    R = dict(L)
    texts = {c['id']: c['text'] for c in t['子句']}
    退回, 未登記 = ([], [])

    def who(d, depth=0):
        w = d['who'].strip()
        if re.fullmatch('S\\d+\\w*', w) and w in R and (depth < 5):
            return who(R[w], depth + 1)
        return w.lower()
    for rid, d in L:
        cid = _子句(t, rid)
        if not cid or cid not in texts:
            continue
        rel = d['relation'].strip().lower()
        m = re.fullmatch('given to (.+)', rel)
        moving = d['action'] in ('gives', 'gets', 'loses', 'earns', 'spends', 'sells')
        if not m and (not moving):
            continue
        hits = 比對(texts[cid], 表)
        if not hits:
            if m:
                未登記.append({'列': rid, '句': texts[cid]})
            continue
        h = hits[0]
        g = _解代名(h['給'], t, cid)
        r = _解代名(h['收'], t, cid, 另一方=g) if h['收'] else None
        if h['給'] and _norm(h['給']).split()[-1] in PRON and r:
            g = _解代名(h['給'], t, cid, 另一方=r)
        if not (g and r and _是人(g, t) and _是人(r, t)):
            continue
        錢 = _norm(d['what']) in MONEY or d['what'].strip() == '$'
        if h['錢反'] and 錢:
            g, r = (r, g)
        rw = who(d)
        if m:
            to = m.group(1).strip()
            if re.fullmatch('s\\d+\\w*', to) and to.capitalize() in R:
                to = who(R[to.capitalize()])
            if g and r and _同(rw, r) and _同(to, g):
                退回.append({'列': rid, '格': 'who', '問': f"direction is reversed. In `{texts[cid]}` the {d['what']} go FROM {g} TO {r}. Write who = {g}, action gives, relation `given to {r}` (the giver is who; the receiver is in `given to`)."})
        elif g and r:
            if d['action'] in ('gets', 'earns') and _同(rw, g) and (not _同(rw, r)):
                退回.append({'列': rid, '格': 'action', '問': f"direction is reversed. In `{texts[cid]}` {g} hands the {d['what']} over to {r}, so {g} loses them (action gives, relation `given to {r}`); {r} is the one who gets them."})
            elif d['action'] in ('loses', 'spends', 'sells') and _同(rw, r) and (not _同(rw, g)):
                退回.append({'列': rid, '格': 'action', '問': f"direction is reversed. In `{texts[cid]}` {r} RECEIVES the {d['what']} from {g}, so for {r} the action is gets; {g} is the one who gives them (who = {g}, action gives, relation `given to {r}`)."})
    return (退回, 未登記)
_名池 = ['Rosa', 'Victor', 'Hana', 'Omar', 'Lena', 'Pedro', 'Ivy', 'Marco', 'Nora', 'Felix', 'Tara', 'Hugo']

def _翻(rows, rid):
    out = []
    for x in rows:
        if x['id'] == rid:
            c = list(x['cells']) + ['-'] * 6
            m = re.fullmatch('given to (.+)', c[5].strip(), re.I)
            if m:
                c[0], c[5] = (m.group(1).strip(), f'given to {c[0].strip()}')
            x = {**x, 'cells': c[:6]}
        out.append(x)
    return out

def 抽說法(句, 給, 收):
    import 填表讀題 as T
    d = T.nlp()(句)
    root = next((x for x in d if x.dep_ == 'ROOT'), None)
    if root is None or root.pos_ not in ('VERB', 'AUX'):
        return None
    if root.pos_ == 'AUX':
        return None

    def 找(name):
        n = (name or '').lower()
        for x in d:
            if x.text.lower() == n or (n and x.text.lower() == n.split()[-1]):
                return x
        return None
    gt, rt = (找(給), 找(收))
    qn = next((x for x in d if x.like_num or x.text.startswith('$') or x.text.lower() in ('half', 'some', 'all')), None)
    if gt is None or rt is None or qn is None:
        return None
    head = qn.head if qn.dep_ in ('nummod', 'quantmod', 'det', 'compound') and qn.head.pos_ in ('NOUN', 'PROPN', 'SYM') else qn
    if head.i < qn.i:
        head = qn
    lo = min((x.i for x in head.subtree if x.i >= qn.i - 1 and (x.i >= qn.i or x.text == '$')))
    hi = head.i
    span = {}
    for x in (gt, rt):
        s = min((y.i for y in x.subtree if y.i <= x.i))
        span[x.i] = (s, x.i)
    slots = [(span[gt.i], '〈給〉'), (span[rt.i], '〈收〉'), ((lo, hi), '〈量〉')]
    slots.sort()
    for (a, b), (c, _) in zip([s for s, _ in slots], [s for s, _ in slots[1:]]):
        if b >= c:
            return None
    start, end = (min(slots[0][0][0], root.i), max(slots[-1][0][1], root.i))
    toks = []
    i = start
    while i <= end:
        sl = next((lab for (a, b), lab in slots if a == i), None)
        if sl:
            toks.append(sl)
            i = next((b for (a, b), lab in slots if a == i)) + 1
            continue
        x = d[i]
        if x.pos_ == 'ADV' and x.text.lower() not in ('away', 'back', 'over', 'out', 'up', 'off', 'down'):
            i += 1
            continue
        if x.is_punct:
            i += 1
            continue
        toks.append(x.text)
        i += 1
    說法 = ' '.join(toks)
    if 說法.count('〈') != 3:
        return None
    物 = T.lemma_phrase(head.text) if head is not qn else 'usd' if qn.text.startswith('$') else 'thing'
    return {'說法': 說法, '動詞': root.lemma_.lower(), '物': 物, '錢': qn.text.startswith('$') or 物 in MONEY}

def _填(說法, 給, 收, n, 物, 錢):
    量 = f'${n}' if 錢 else f'{n} {(物 if n == 1 else _複(物))}'
    s = 說法.replace('〈給〉', 給).replace('〈收〉', 收).replace('〈量〉', 量)
    s = re.sub('\\b(is|are|was|were)\\b', lambda m: m.group(1), s)
    return s[0].upper() + s[1:] + '.'

def _複(w):
    return w[:-1] + 'ies' if re.search('[^aeiou]y$', w) else w + 'es' if re.search('(s|sh|ch|x)$', w) else w + 's'

def _驗一題(句, A, B, 給, 收, 物, 錢, 問誰, rng):
    import 填表讀題 as T
    a = rng.randint(30, 90)
    n = int(re.search('\\d+', 句).group())
    unit = 'usd' if 錢 else 物
    show = (lambda k: f'${k}') if 錢 else lambda k: f'{k} {_複(物)}'
    q = f"{問誰} has {show(a)}. {句} How {('much money' if 錢 else 'many ' + _複(物))} does {問誰} have now?"
    gold = a + (n if 問誰 == 收 else -n)
    舊, T.方向鎖 = (T.方向鎖, True)
    try:
        T._TAB.pop((q, True), None)
        t = T.出表(q)
    finally:
        T.方向鎖 = 舊
    hits = 比對(t['子句'][1]['text'] if len(t['子句']) > 1 else 句)
    if not hits:
        return (False, {'題': q, '因': '比對不到'})
    h = hits[0]
    g, r = (h['給'], h['收'])
    if h['錢反'] and 錢:
        g, r = (r, g)
    if not (g and r and _同(g, 給) and _同(r, 收)):
        return (False, {'題': q, '因': f'讀成 {g}→{r}，應 {給}→{收}'})
    ns = {x['子句']: x['id'] for x in t['數字']}
    cids = [c['id'] for c in t['子句']]
    if len(cids) != 2:
        return (False, {'題': q, '因': f'子句數 {len(cids)}'})
    rows_txt = '\n'.join([f"{cids[0]} | {問誰} | has | {ns.get(cids[0], '?')} | {unit} | start | -", f"{cids[1]} | {g} | gives | {ns.get(cids[1], '?')} | {unit} | - | given to {r}", f'Q | {問誰} | has | ? | {unit} | now | -'])
    out = T.跑(t, T.解析表(rows_txt), 覆蓋線=False)
    ok = out['status'] == 'ok' and out.get('value') is not None and (abs(float(out['value']) - gold) < 1e-06)
    return (ok, {'題': q, '標答': gold, '值': out.get('value'), 'status': out['status'], '表': rows_txt, '因': None if ok else out.get('拒答原因') or f"值 {out.get('value')}"})

def 驗(新, 表=None, seed=0):
    表 = 表 or load()
    if not any((r['說法'] == 新['說法'] and r['動詞'] == 新['動詞'] for r in 表['句型'])):
        表2 = {**表, '句型': 表['句型'] + [{'說法': 新['說法'], '動詞': 新['動詞'], '方向': '移轉(給→收)', '介系詞': '-', '例': '', '來源': '驗中'}]}
        _暫[0] = 表2
        try:
            return 驗(新, 表2, seed)
        finally:
            _暫[0] = None
    rng = random.Random(seed)
    名 = rng.sample(_名池, 4)
    物, 錢 = (新['物'], 新['錢'])
    件 = []
    for k, (A, B, 問) in enumerate([(名[0], 名[1], 0), (名[2], 名[3], 1)]):
        n = rng.randint(2, 9) + 10 * k
        s = _填(新['說法'], A, B, n, 物, 錢)
        ok, det = _驗一題(s, A, B, A, B, 物, 錢, (A, B)[問], rng)
        件.append({'種': f'變形{k + 1}', '對': ok, **det})
    先給 = 新['說法'].index('〈給〉') < 新['說法'].index('〈收〉')
    對手 = [r for r in 表['句型'] if '〈收〉' in r['說法'] and '錢' not in r['方向'] and ((r['說法'].index('〈給〉') < r['說法'].index('〈收〉')) != 先給) and (r['說法'] != 新['說法'])]
    if 對手:
        r = 對手[rng.randrange(len(對手))]
        A, B = (名[1], 名[2])
        給, 收 = (B, A) if 先給 else (A, B)
        n = rng.randint(3, 12)
        s = _填(r['說法'], 給, 收, n, 物, False) if not 錢 else _填(r['說法'], 給, 收, n, 'coin', False)
        s = s.replace(給, '__G__').replace(收, '__R__').replace('__G__', 給).replace('__R__', 收)
        ok, det = _驗一題(s, A, B, 給, 收, 物 if not 錢 else 'coin', False, A, rng)
        件.append({'種': '反例', '說法': r['說法'], '對': ok, **det})
    else:
        件.append({'種': '反例', '對': False, '因': '找不到相反順序的說法'})
    return (all((x['對'] for x in 件)), 件)

def 登記(新, 來源, 表=None, 寫=True):
    表 = 表 or load()
    if any((r['說法'] == 新['說法'] and r['動詞'] == 新['動詞'] for r in 表['句型'])):
        return (False, [{'因': '已在表'}])
    ok, 件 = 驗(新, 表)
    表['登記'] = [x for x in 表.get('登記', []) if not (x['說法'] == 新['說法'] and x['動詞'] == 新['動詞'])]
    rec = {'說法': 新['說法'], '動詞': 新['動詞'], '來源': 來源, '狀態': '通過' if ok else '未過', '驗': [{k: x.get(k) for k in ('種', '對', '題', '因', '標答', '值')} for x in 件]}
    表.setdefault('登記', []).append(rec)
    if ok:
        先給 = 新['說法'].index('〈給〉') < 新['說法'].index('〈收〉')
        m = re.search('\\b(to|from|by|with|back to|back from)\\b', 新['說法'])
        表['句型'].append({'說法': 新['說法'], '方向': '移轉(給→收)' + ('；錢 移轉(收→給)' if 新['動詞'] in ('sell', 'buy') else ''), '動詞': 新['動詞'], '介系詞': m.group(1) if m else '-', '例': _填(新['說法'], 'Amy', 'Ben', 5, 新['物'], 新['錢']), '來源': 來源})
    if 寫:
        TABLE.write_text(json.dumps(表, ensure_ascii=False, indent=1), encoding='utf-8')
    _RX.clear()
    return (ok, 件)

def 學(t, rows, 標答, 來源, judge, 表=None, 寫=True):
    import 填表讀題 as T
    表 = 表 or load()
    退, 未 = 查方向(t, rows, 表)
    texts = {c['id']: c['text'] for c in t['子句']}
    cand = {x['列'] for x in 未} | {x['列'] for x in 退}
    out = []
    t0 = T.出表(t['q'], 鎖開=False)
    for rid in sorted(cand):

        def val(rs):
            try:
                r = T.跑(t0, rs, 覆蓋線=False)
                return r.get('value') if r['status'] == 'ok' else None
            except Exception:
                return None
        v0, v1 = (val(rows), val(_翻(rows, rid)))
        原對 = v0 is not None and judge(v0, 標答) == '對'
        翻對 = v1 is not None and judge(v1, 標答) == '對'
        if 原對 == 翻對:
            out.append({'列': rid, '因': f'照填 {v0}／翻過來 {v1} 分不出真方向'})
            continue
        d = dict(_rows(rows))[rid]
        m = re.fullmatch('given to (.+)', d['relation'].strip(), re.I)
        g, r = (d['who'], m.group(1)) if 原對 else (m.group(1), d['who'])
        cid = _子句(t, rid)
        句 = texts[cid]

        def 原字(name):
            if re.search(f'\\b{re.escape(name)}\\b', 句, re.I):
                return name
            for p in ('him', 'her', 'them', 'he', 'she', 'they'):
                if re.search(f'\\b{p}\\b', 句, re.I) and _解代名(p, t, cid) and _同(_解代名(p, t, cid), name):
                    return p
            return None
        G, Rr = (原字(g), 原字(r))
        新 = 抽說法(句, G, Rr) if G and Rr else None
        if not 新:
            out.append({'列': rid, '句': 句, '因': f'抽不出說法（給 {G}，收 {Rr}）'})
            continue
        ok, 件 = 登記(新, 來源, 表, 寫)
        out.append({'列': rid, '句': 句, '真方向': f'{g}→{r}', '說法': 新['說法'], '通過': ok, '驗': [(x.get('種'), x.get('對'), x.get('因')) for x in 件]})
    return out

def _測():
    表 = load()
    bad = 0
    for r in 表['句型']:
        hits = 比對(r['例'], 表)
        h = hits[0] if hits else None
        if not h or (h['收'] is None and '〈收〉' in r['說法']):
            print('例句讀不到：', r['說法'], '|', r['例'], hits[:1])
            bad += 1
    print(f"例句 {len(表['句型']) - bad}/{len(表['句型'])} 讀得到")
    n_ok = 0
    跑的 = [r for r in 表['句型'] if '〈收〉' in r['說法'] and '錢' not in r['方向']]
    for i, r in enumerate(跑的):
        新 = {'說法': r['說法'], '動詞': r['動詞'], '物': 'apple', '錢': False}
        ok, 件 = 驗(新, 表, seed=i)
        n_ok += ok
        if not ok:
            print('驗不過：', r['說法'], [(x['種'], x.get('因') or x.get('值'), x.get('標答')) for x in 件 if not x['對']])
    print(f'變形＋反例 {n_ok}/{len(跑的)} 行全對')
    import 填表讀題 as T
    舊 = T.方向鎖
    T.方向鎖 = True
    T._TAB.clear()
    q = 'Hilda has 20 stickers. Hilda is handed 7 stickers by Carlos. How many stickers does Hilda have now?'
    t = T.出表(q)
    rows = T.解析表('S1 | Hilda | has | N1 | sticker | start | -\nS2 | Hilda | gives | N2 | sticker | - | given to Carlos\nQ | Hilda | has | ? | sticker | now | -')
    print('學 自測 查方向（讀反／未登記）：', 查方向(t, rows))
    out = 學(t, rows, '27', '自測', lambda v, g: '對' if v is not None and float(v) == float(g) else '錯', 寫=False)
    print('學 自測：', json.dumps(out, ensure_ascii=False))
    T.方向鎖 = 舊

def _掃(N=None):
    sys.path.insert(0, str(HERE.parent))
    import 取題
    表 = load()
    verbs = set()
    for r in 表['句型']:
        verbs |= forms(r['動詞'])
    hit = miss = 0
    ex = []
    trans = re.compile('\\b(gave|gives|give|given|received|receives|sent|sends|handed|hands|paid|pays|lent|lends|donated|donates|borrowed|borrows|returned|returns|shared|shares)\\b', re.I)
    for k, d in enumerate(取題.開發題()):
        if N and k >= N:
            break
        for s in d.get('句子') or 題文正規.切句(d['題目'], '舊'):
            if not trans.search(s) or '?' in s:
                continue
            if 比對(s, 表):
                hit += 1
            else:
                miss += 1
                if len(ex) < 25:
                    ex.append(s)
    print(f'有給／收動詞的句子：命中 {hit}、沒命中 {miss}（命中率 {hit / max(1, hit + miss):.1%}）')
    for s in ex:
        print('  沒命中：', s)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.path.insert(0, str(HERE))
    sys.modules['方向句型'] = sys.modules['__main__']
    a = sys.argv[1:]
    if a[0] == '測':
        _測()
    elif a[0] == '掃':
        _掃(int(a[1]) if len(a) > 1 else None)
    elif a[0] == '句':
        print(json.dumps(比對(a[1]), ensure_ascii=False, indent=1))
