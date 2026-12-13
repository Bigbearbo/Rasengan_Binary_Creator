# -*- coding: utf-8 -*-
import ast
import collections
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
INFO = MOD / '資訊句'
TREE = MOD.parent / '規則樹'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(INFO))
sys.path.insert(0, str(TREE))
import 收割 as H
import 解析 as P
import 程式腦 as B
import 資訊句輸出 as O
WHO = 'Claude子代理（讀法收割v2）'
DEV = Path('__internal__/視窗AI(APP)用\\TRAIN未解_開發題_W70_20261125.jsonl')
ANS = Path('__internal__/視窗AI(APP)用\\TRAIN未解_答案_離線驗收用_W70_20261125.jsonl')
V5G = INFO / '探索模式全量_判分_W70全量_v5_B10語意守門_20261126.json'
V5L = INFO / '探索模式全量_探索_W70全量_v5_B10語意守門_20261126.json'
V7 = INFO / 'v7重讀_正式_20261126.json'
KB_DEMOTE = MOD / '知識庫' / '降級表.json'
OUT_FULL = HERE / '收割v2_模板_20261126.json'
HAND = Path('__internal__/視窗AI(APP)用\\HANDOFF_讀法收割v2_給規則讀題_20261126.json')
HAND_MD = HAND.with_suffix('.md')
ZH = P.ZH

def frac(x):
    return H.frac(x)

def load():
    qs = {}
    for x in DEV.read_text(encoding='utf-8').split('\n'):
        if x.strip():
            r = json.loads(x)
            qs[r['id']] = r['question']
    gold = {}
    for x in ANS.read_text(encoding='utf-8').split('\n'):
        if x.strip():
            r = json.loads(x)
            gold[r['id']] = frac(r.get('answer', r.get('gold')))
    v5g = json.loads(V5G.read_text(encoding='utf-8'))['題']
    v5l = {t['id']: t for t in json.loads(V5L.read_text(encoding='utf-8'))['題']}
    probs = {}
    stat = collections.Counter()
    for i, g in v5g.items():
        if g.get('正式') != '對':
            continue
        stat['v5正式對'] += 1
        L = (v5l.get(i) or {}).get('lines') or []
        probs[i] = {'id': i, '來源': 'v5正式', 'lines': L}
    for t in json.loads(V7.read_text(encoding='utf-8'))['題']:
        if t['final']['status'] != 'ok':
            continue
        if frac(t['final'].get('value')) != gold.get(t['id']):
            continue
        stat['v7重讀對'] += 1
        a = t['A'] if isinstance(t['A'], dict) else ast.literal_eval(t['A'])
        probs[t['id']] = {'id': t['id'], '來源': 'v7重讀', 'lines': a.get('lines') or []}
    ok = {}
    for i, p in probs.items():
        if not i.startswith('train-') or i not in qs:
            stat['非開發題排除'] += 1
            continue
        try:
            out = B.solve(P.parse(p['lines']))
            v = frac(out.get('value')) if out.get('status') == 'ok' else None
        except Exception:
            v = None
        if v is None or v != gold.get(i):
            stat['重算不符排除'] += 1
            continue
        p['q'] = qs[i]
        p['值'] = str(v)
        ok[i] = p
    stat['已驗證題數'] = len(ok)
    return (ok, stat)

def unitset():
    us = set()
    kb = json.loads((MOD / '知識庫' / '換算.json').read_text(encoding='utf-8'))
    for e in kb['換算']:
        for w in e.get('詞', []):
            if re.fullmatch('[a-z]+', w or ''):
                us.add(H.lem(w))
        un = (e.get('換算') or {}).get('單位')
        if un and re.fullmatch('[a-z]+', un):
            us.add(H.lem(un))
    us |= {'dollar', 'cent', 'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'mile', 'meter', 'foot', 'inch', 'pound', 'ounce', 'gallon', 'liter'}
    return us

def align(p, US):
    pl = H.parse_lines(p['lines'])
    by = collections.OrderedDict()
    for x in pl:
        by.setdefault((x['號'], x['原句']), []).append(x)
    names, objs = (set(), set())
    for (n, src), ps in by.items():
        for k, t in enumerate(H.toks(src)):
            if t['w'][:1].isupper() and k > 0 and (t['pos'] in ('其他', 'n')):
                names.add(t['l'])
        for x in ps:
            for a in H.atoms(x['資訊句'])[1]:
                if re.fullmatch('[a-z][a-z ]*', a) and a not in H.RESERVED:
                    objs.add(a)
    for k, t in enumerate(H.toks(p['q'] or '')):
        if t['w'][:1].isupper() and k > 0:
            names.add(t['l'])
    for (n, src), ps in by.items():
        T0 = H.toks(src)
        if T0 and T0[0]['w'][:1].isupper() and (T0[0]['w'].lower() in objs) and (T0[0]['pos'] in ('其他', 'n')):
            names.add(T0[0]['w'].lower())
    objs -= names
    res = []
    for (n, src), ps in by.items():
        real = [x for x in ps if not x['資訊句'].startswith(('unread(', 'skip', '未讀（'))]
        ent = {'號': n, '原句': src, '是問句': any((x['資訊句'].startswith('ask(') for x in ps)), '模板': [], '有未讀': len(real) < len(ps)}
        if real:
            try:
                eng, infos, mp, (T, per, used_all) = H.build(real, US, names, objs)
            except Exception:
                ent['對齊失敗'] = True
                res.append(ent)
                continue
            for inf, used, x in zip(infos, used_all, real):
                if inf.startswith('ask(') or not used:
                    ce, ci = H.coarse(eng, [inf])
                    sub = src
                else:
                    cl = H.clause(T, per, used)
                    ce, ci = H.coarse(cl, [inf])
                    sub = ' '.join((T[k]['w'] for k in range(len(T)) if H.cl_span[0] <= k <= H.cl_span[1]))
                if not ce:
                    continue
                ent['模板'].append((ce, ci, sub, x['資訊句']))
        res.append(ent)
    return res
WRX = re.compile('[a-z0-9$%]+')

def words(s):
    return set(WRX.findall(s.lower()))

def rule_read(p, sents):
    try:
        r = O.read(p['q'])
    except Exception as e:
        return ({s['號']: False for s in sents}, f'例外 {type(e).__name__}')
    if r['拒答'] and (not r['資訊句']):
        return ({s['號']: False for s in sents}, r['拒答'])
    clauses = collections.OrderedDict()
    for s in r['資訊句']:
        k = s['句號']
        c = clauses.setdefault(k, {'原文': s['原文'], '讀懂': True})
        if s['概念'] == '未讀':
            c['讀懂'] = False
    nq = len(clauses)
    qnum = max(clauses) if clauses else 0
    status = {}
    facts = [s for s in sents if not s['是問句']]
    qs = [s for s in sents if s['是問句']]
    got = collections.defaultdict(list)
    for k, c in clauses.items():
        if r['拒答'] is None and k == qnum:
            continue
        w = words(c['原文'])
        best = max(facts, key=lambda s: len(w & words(s['原句'])) / (len(w) or 1), default=None)
        if best is not None:
            got[best['號']].append(c['讀懂'])
    for s in facts:
        status[s['號']] = bool(got.get(s['號'])) and all(got[s['號']])
    for s in qs:
        status[s['號']] = r['拒答'] is None
    del nq
    return (status, r['拒答'])

def D(pat, info=None):
    return (re.compile(pat, re.I) if pat else None, re.compile(info) if info else None)
DEMOTE = [(1, D('\\b(full|whole|all of)\\b', 'ref\\(')), (2, D('\\bof (it|them|〈代〉)\\b|〈數\\d+〉 of 〈代〉')), (3, D('\\b(credit|owe|debt|loan|borrow)\\b')), (4, D('\\bprofit\\b')), (5, D('\\b(rest|remaining|remainder|other|others)\\b')), (6, D('\\baverage\\b')), (7, D('(% |percent )?(off|discount)\\b')), (8, D('\\b(equally|evenly|split)\\b', None)), (9, D('\\b(share|divide)\\b.*\\b(between|among)\\b')), (10, D('\\b(pair|couple|dozen|score|twice|thrice|double|triple|half|quarter|every other)\\b')), (11, D('\\b(for|every|per) 〈數\\d+〉 (〈單位\\d+〉|〈物\\d+〉)|\\bper half\\b')), (12, D(None, 'have\\([^()]*\\?, (start|〈時點〉)\\)')), (14, D('\\bif\\b.*\\b(will|would)\\b', None)), (15, D('\\b(more|fewer|less) than (twice|〈數\\d+〉 time|three time|half)\\b')), (16, D('\\b(year old|age|ago|older|younger)\\b')), (17, D('\\b(to and from|back and forth|round trip)\\b')), (19, D('\\bletter\\b')), (20, D('\\bcost 〈數\\d+〉 each\\b|\\b〈數\\d+〉 each\\b')), (21, D('\\b(workday|weekday|weekend)\\b')), (23, D('\\bcombine\\b')), (24, D('〈數\\d+〉/〈數\\d+〉 of\\b|〈數\\d+〉% of\\b', 'subset\\(')), (25, D('\\bwheel\\b')), (26, D('\\b(last|this|next) (month|week|year)\\b')), (27, D('\\b(goal|make up|target)\\b')), (28, D('\\bgrow\\b')), (29, D('\\bparent\\b')), (30, D('\\b(overcharge|reimburse|refund)\\b')), (31, D('〈數\\d+〉% (less|more|fewer)\\b'))]
SHAPE_DEMOTE = [(8, re.compile('^(ask\\()?split\\(')), (6, re.compile('div\\(add\\(.*count\\(')), (17, re.compile('roundtrip\\(')), (19, re.compile('letters\\(')), (14, re.compile('(^|\\()if\\(')), (16, re.compile('age\\(|, year, '))]
OWN_VERBS = {'have', 'own', 'get', 'receive', 'buy', 'collect', 'pick', 'earn', 'make', 'bake', 'catch', 'gather', 'find', 'win', 'grow', 'harvest', 'save', 'keep', 'hold', 'contain', 'be', 'there', 'purchase', 'plant', 'take', 'carry', 'bring', 'store', 'possess', 'acquire', 'obtain', 'gain', 'start', 'begin'}
ACT_VERBS = {'eat', 'drink', 'spend', 'donate', 'read', 'draw', 'hit', 'score', 'run', 'walk', 'sell', 'use', 'write', 'swim', 'drive', 'bike', 'ride', 'jog', 'hike', 'travel', 'cook', 'paint', 'watch', 'play', 'work', 'sleep', 'pay', 'hand', 'give', 'contribute', 'share', 'send', 'lose', 'break', 'throw', 'shoot', 'type', 'sing', 'answer', 'solve', 'complete', 'finish', 'consume', 'burn', 'lift', 'jump', 'climb', 'cut', 'sew', 'knit', 'fold', 'wash', 'clean', 'mow', 'deliver', 'serve', 'spend', 'study', 'practice', 'charge', 'invite'}

def main_concept(info):
    heads = H.CONCEPT_RE.findall(re.sub('"[^"]*"', '', info))
    if not heads:
        return (None, None)
    if heads[0] == 'ask' and len(heads) > 1:
        return ('ask', heads[1])
    return (heads[0], None)

def classify(eng, info, verbs):
    hits = []
    m = re.search('〈詞:([^〉]+)〉', eng)
    alts = m.group(1).split('|') if m else []
    eng0 = re.sub('〈詞:[^〉]+〉', '〈詞〉', eng)

    def es(pe):
        return pe.search(eng0) or (alts and all((pe.search(eng.replace(m.group(0), a)) for a in alts)))
    for n, (pe, pi) in DEMOTE:
        if (pe is None or es(pe)) and (pi is None or pi.search(info)):
            if pe is None and pi is None:
                continue
            hits.append(n)
    for n, rx in SHAPE_DEMOTE:
        if rx.search(info) and n not in hits:
            hits.append(n)
    h, sub = main_concept(info)
    head = sub if h == 'ask' else h
    if hits:
        return ('降級表', hits, f"降級表 #{'／#'.join(map(str, hits))}")
    if head is None or head not in ZH:
        return ('新候選', None, f'資訊句主概念「{head}」不在基本概念表')
    if re.match('^(ask\\()?have\\(〈時\\d+〉', info):
        return ('新候選', None, '時段量：時間（Monday／每天）當主體寫成 have，實際是「那段時間做了多少」')
    if re.match('^(ask\\()?have\\((total|all)\\b', info):
        return ('新候選', None, '合計當主體：have(total, 物, N)，實際是部分整體的整體已知')
    if head == 'have' and verbs:
        act = sorted((v for v in verbs if v in ACT_VERBS))
        own = sorted((v for v in verbs if v not in ACT_VERBS))
        if act and (not own):
            return ('新候選', None, f"動作量：動詞 {'/'.join(act)} 被寫成 have（擁有），實際是「做了多少」")
        if act:
            return ('基本概念', [ZH[head]], f"擁有（混了動作動詞 {'/'.join(act)}，規則讀題要分開）")
    zh = ZH[head]
    return ('基本概念', ['問題·' + zh if h == 'ask' else zh], '問題（' + zh + '）' if h == 'ask' else zh)

def template_verbs(eng):
    m = re.search('〈詞:([^〉]+)〉', eng)
    if m:
        return set(m.group(1).split('|'))
    ws = [w for w in eng.split() if '〈' not in w and re.fullmatch('[a-z]+', w)]
    return {w for w in ws if w in OWN_VERBS or w in ACT_VERBS}
PRON = H.PRON
DET = H.DET
NAMEBAD = {'there', 'the', 'a', 'an', 'each', 'every', 'how', 'if', 'what', 'one', 'it', 'this', 'that', 'his', 'her', 'their', 'in', 'on', 'at', 'after', 'before', 'when', 'some', 'all'} | PRON
BOUNDS = H.BOUND | {'.', '?', '!'}
OBJBAD = {'in', 'on', 'of', 'to', 'for', 'with', 'at', 'from', 'than', 'as', 'by', 'into', 'per', 'each', 'every', 'more', 'fewer', 'less', 'about', 'over', 'under', 'left', 'total', 'away', 'out', 'up', 'off', 'time', 'many', 'much', 'be', 'have', 'do', 'will', 'would', 'can', 'could'}

def norm_tokens(sentence):
    out = []
    money = False
    for k, t in enumerate(H.toks(sentence)):
        w, l = (t['w'], t['l'])
        if t['val'] is not None:
            out.append(('數', w, t['val'], money))
            money = False
            continue
        if w in ('$',):
            money = True
            continue
        money = False
        if w[:1].isupper() and t['pos'] in ('其他', 'n') and (l not in NAMEBAD) and (k > 0 or True):
            out.append(('名', w.lower(), None))
            continue
        if l in DET:
            continue
        if l in PRON:
            out.append(('代', l, None))
            continue
        out.append(('詞', l, None))
    return out
SLOT = re.compile('^〈(數|人|物|單位|時)(\\d+)(·頭)?〉(%?)$')

def tpl_tokens(eng):
    parts = re.split('(〈[^〉]*〉)', eng)
    eng = ''.join((p if p.startswith('〈') else p.replace(',', ' , ').replace('?', ' ? ').replace('.', ' . ') for p in parts))
    ws = eng.split()
    out = []
    for w in ws:
        m = SLOT.match(w)
        if m:
            out.append(('槽', m.group(1), m.group(2)))
            if m.group(4):
                out.append(('字', ['%', 'percent']))
        elif w.startswith('〈詞:'):
            alts = w[3:w.index('〉')].split('|')
            tail = w[w.index('〉') + 1:]
            punct = {a[-1] for a in alts if a and a[-1] in '?.,'}
            alts = sorted({a.rstrip('?.,') for a in alts})
            out.append(('字', alts))
            if punct and len(punct) == 1:
                out.append(('字', [punct.pop()]))
            if tail:
                out.append(('字', [tail]))
        elif w == '〈代〉':
            out.append(('代',))
        elif w.startswith('〈'):
            out.append(('任',))
        else:
            out.append(('字', [w]))
    return out
LAST_SPAN = [0, 0]

def match(tt, st, US):
    starts = [0] + [k + 1 for k, x in enumerate(st) if x[1] in BOUNDS]

    def ok_end(j):
        return j == len(st) or st[j][1] in BOUNDS

    def rec(i, j, b):
        if i == len(tt):
            if ok_end(j):
                LAST_SPAN[1] = j
                return b
            return None
        t = tt[i]
        if t[0] == '字':
            if j < len(st) and st[j][1] in t[1]:
                return rec(i + 1, j + 1, b)
            return None
        if t[0] == '代':
            if j < len(st) and st[j][0] == '代':
                return rec(i + 1, j + 1, b)
            return None
        if t[0] == '任':
            if j < len(st):
                return rec(i + 1, j + 1, b)
            return None
        kind, n = (t[1], t[2])
        key = kind + n
        if kind == '數':
            if j < len(st) and st[j][0] == '數':
                return rec(i + 1, j + 1, {**b, key: st[j][2], '_錢': b.get('_錢', False) or st[j][3]})
            return None
        if kind == '人':
            if j < len(st) and st[j][0] == '名':
                return rec(i + 1, j + 1, {**b, key: st[j][1]})
            return None
        if kind in ('單位', '時'):
            if j < len(st) and st[j][0] == '詞' and (kind == '時' or st[j][1] in US):
                return rec(i + 1, j + 1, {**b, key: st[j][1]})
            return None
        for L in (1, 2, 3):
            seg = st[j:j + L]
            if len(seg) < L or any((x[0] not in ('詞', '名') or x[1] in BOUNDS or x[1] in OBJBAD for x in seg)):
                break
            r = rec(i + 1, j + L, {**b, key: ' '.join((x[1] for x in seg))})
            if r is not None:
                return r
        return None
    for s0 in starts:
        r = rec(0, s0, {})
        if r is not None:
            LAST_SPAN[0] = s0
            return r
    return None

def mt(tt, st, US, ci):
    b = match(tt, st, US)
    if b is None:
        return None
    if 'usd' in ci and (not b.get('_錢')):
        return None
    return {k: v for k, v in b.items() if not k.startswith('_')}
NUMRX = re.compile('(?<![\\w〈])-?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w〉])')

def canon(info):
    s = re.sub('"[^"]*"', '〈標籤〉', info.strip().rstrip('.').lower())
    s = NUMRX.sub(lambda m: str(Fraction(m.group(0))), s)
    if not s.startswith('ask('):
        s = re.sub(', (start|-|now)\\)$', ', 〈時點〉)', s)
    return re.sub('\\s+', '', s)

def fill(ci, b):
    s = ci
    for k, v in b.items():
        val = str(v) if not isinstance(v, Fraction) else str(v.numerator) if v.denominator == 1 else str(v)
        s = s.replace('〈' + k + '〉', val)
        s = s.replace('〈' + k + '·頭〉', str(v).split()[-1])
    return s

def same_info(pred, actual):
    a, p = (canon(actual), canon(pred))
    rx = '^' + re.escape(p).replace(re.escape('〈前文人〉'), '[^,()\\[\\]]+').replace(re.escape('〈前文物〉'), '[^,()\\[\\]]+').replace(re.escape('〈標籤〉'), '.*?').replace(re.escape('〈時點〉'), '(start|-|now|〈時點〉)') + '$'
    return re.match(rx, a) is not None

def surface_of(st_val, sentence, kind):
    return None

def main():
    probs, stat = load()
    print(json.dumps(stat, ensure_ascii=False))
    US = unitset()
    pdata = {}
    for i, p in sorted(probs.items(), key=lambda kv: int(kv[0].split('-')[1])):
        sents = align(p, US)
        rr, why = rule_read(p, sents)
        pdata[i] = {'sents': sents, 'rule': rr, 'rule拒答': why, 'q': p['q'], '來源': p['來源']}
    stat['對齊句數'] = sum((len(d['sents']) for d in pdata.values()))
    stat['規則樹整題讀懂'] = sum((1 for d in pdata.values() if all(d['rule'].values())))
    stat['規則樹讀懂句'] = sum((sum(d['rule'].values()) for d in pdata.values()))
    groups = collections.defaultdict(lambda: {'次數': 0, '題號': [], '範例': [], '概念': collections.Counter()})
    for i, d in pdata.items():
        for s in d['sents']:
            for ce, ci, sub, raw in s['模板']:
                G = groups[ce, ci]
                G['次數'] += 1
                G['題號'].append(i)
                G['概念'][main_concept(ci)[0] or '?'] += 1
                if len(G['範例']) < 6 and i not in {e['題號'] for e in G['範例']}:
                    G['範例'].append({'題號': i, '原句': s['原句'], '子句': sub, '資訊句': raw})
    cout = []
    for (ce, ci), G in groups.items():
        top = G['概念'].most_common()
        cout.append({'子句模板': ce, '資訊句模板': ci, '主概念': top[0][0] if top else None, '次數': G['次數'], '題數': len(set(G['題號'])), '來源題號': sorted(set(G['題號']), key=lambda s: int(s.split('-')[1])), '範例': G['範例']})
    cout.sort(key=lambda d: (-d['題數'], -d['次數'], d['子句模板']))
    merged = H.merge_words(cout)
    owner = {}
    finals = []
    for m in merged:
        fid = len(finals)
        finals.append({'子句模板': m['子句模板'], '資訊句模板': m['資訊句模板'], '合併自': m['合併自'], '範例': m['範例']})
        for c in m['合併自']:
            owner[c, m['資訊句模板']] = fid
    for c in cout:
        k = (c['子句模板'], c['資訊句模板'])
        if k in owner:
            continue
        owner[k] = len(finals)
        finals.append({'子句模板': c['子句模板'], '資訊句模板': c['資訊句模板'], '合併自': [c['子句模板']], '範例': c['範例']})
    stat['子句模板數（合併前）'] = len(cout)
    stat['模板數（詞類合併後）'] = len(finals)
    cover = collections.defaultdict(set)
    only = collections.defaultdict(set)
    one_sent = collections.defaultdict(set)
    sent_tpls_all = {}
    for i, d in pdata.items():
        need = set()
        blocked = False
        unread_sents = 0
        for s in d['sents']:
            ts = {owner[ce, ci] for ce, ci, _, _ in s['模板']}
            sent_tpls_all[i, s['號']] = ts
            for t in ts:
                cover[t].add(i)
            if not d['rule'].get(s['號'], False):
                unread_sents += 1
                if not ts or s.get('有未讀') or s.get('對齊失敗'):
                    blocked = True
                need |= ts
        if not blocked and len(need) == 1:
            t = next(iter(need))
            only[t].add(i)
            if unread_sents == 1:
                one_sent[t].add(i)
    for k, f in enumerate(finals):
        f['_fid'] = k
        f['涵蓋題號'] = sorted(cover[k], key=lambda s: int(s.split('-')[1]))
        f['涵蓋題數'] = len(cover[k])
        f['只差這條題號'] = sorted(only[k], key=lambda s: int(s.split('-')[1]))
        f['只差這條題數'] = len(only[k])
        f['次數'] = sum((1 for (i, n), ts in sent_tpls_all.items() if k in ts))
        verbs = template_verbs(f['子句模板'])
        cls, ent, why = classify(f['子句模板'], f['資訊句模板'], verbs)
        f['歸屬類'], f['歸屬'], f['歸屬說明'] = (cls, ent, why)
    finals.sort(key=lambda f: (-f['涵蓋題數'], -f['只差這條題數'], -f['次數'], f['子句模板']))
    for r, f in enumerate(finals, 1):
        f['名次'] = r
    all_sents = [(i, s) for i, d in pdata.items() for s in d['sents']]
    tok_cache = {}

    def T(sen):
        if sen not in tok_cache:
            tok_cache[sen] = norm_tokens(sen)
        return tok_cache[sen]
    for f in finals[:50]:
        f['反例檢查'] = check(f, all_sents, T, US)
        c = f['反例檢查']
        f['狀態'] = '可用（限詞：' + '|'.join(c['限詞可用']) + '）' if c.get('限詞才通過') else '可用' if c['通過'] else '草稿'
    for f in finals[50:]:
        f['狀態'] = '未檢查'
    matchers = []
    for f in finals[:50]:
        if not f['狀態'].startswith('可用'):
            continue
        tt = tpl_tokens(f['子句模板'])
        c = f['反例檢查']
        if c.get('限詞才通過'):
            k = next((k for k, t in enumerate(tt) if t[0] == '字' and len(t[1]) > 1))
            tt = tt[:k] + [('字', c['限詞可用'])] + tt[k + 1:]
        matchers.append((f['名次'], tt, f['資訊句模板']))
    rep_all = rep_any = fired = wrong = 0
    prob_ok = 0
    rep_ex = []
    for i, d in pdata.items():
        allok = True
        for s in d['sents']:
            preds = []
            for r, tt, ci in matchers:
                b = mt(tt, T(s['原句']), US, ci)
                if b is not None:
                    preds.append((r, fill(ci, b)))
            raws = [raw for _, _, _, raw in s['模板']]
            if preds:
                fired += 1
                if not any((same_info(p, raw) for _, p in preds for raw in raws)):
                    wrong += 1
            hit = [raw for raw in raws if any((same_info(p, raw) for _, p in preds))]
            if hit:
                rep_any += 1
            full = bool(raws) and len(hit) == len(raws) and (not s.get('有未讀'))
            if full:
                rep_all += 1
                if len(rep_ex) < 5 and len(raws) == 1:
                    rep_ex.append({'題號': i, '原句': s['原句'], '程式讀出': preds[0][1], '模板名次': preds[0][0], 'DeepSeek': raws[0]})
            if not (full or d['rule'].get(s['號'], False)):
                allok = False
        prob_ok += allok
    stat['比對器重放（可用模板）'] = {'可用模板數': len(matchers), '句數': stat['對齊句數'], '命中句': fired, '命中但跟 DeepSeek 都不同': wrong, '至少一行重現': rep_any, '整句重現': rep_all, '整題（每句＝整句重現或規則樹讀懂）': prob_ok, '例': rep_ex}
    good_fid = {f['_fid'] for f in finals if f['狀態'].startswith('可用')}
    need_of = {}
    for i, d in pdata.items():
        need, blocked = (set(), False)
        for s in d['sents']:
            if d['rule'].get(s['號'], False):
                continue
            ts = sent_tpls_all[i, s['號']]
            if not ts or s.get('有未讀') or s.get('對齊失敗'):
                blocked = True
            need |= ts
        need_of[i] = (need, blocked)
    only2 = collections.defaultdict(set)
    full_good = set()
    for i, (need, blocked) in need_of.items():
        if blocked:
            continue
        rest = need - good_fid
        if not rest:
            full_good.add(i)
        elif len(rest) == 1:
            only2[next(iter(rest))].add(i)
    for f in finals:
        f['只差這條題數（規則樹＋可用模板）'] = len(only2[f['_fid']])
        f['只差這條題號（規則樹＋可用模板）'] = sorted(only2[f['_fid']], key=lambda s: int(s.split('-')[1]))
    curve = {}
    for N in (10, 30, 50, 100, 200, 500, 1000, len(finals)):
        top = {f['_fid'] for f in finals[:N]}
        curve[str(N)] = sum((1 for i, (need, blocked) in need_of.items() if not blocked and need <= top))
    stat['整題可由模板讀完（前N名模板＋規則樹）'] = curve
    stat['整題可由可用模板讀完'] = len(full_good)
    stat['整題被擋（某句 DeepSeek 有 unread 行或對不齊）'] = sum((1 for n, b in need_of.values() if b))
    cstat = collections.Counter((f['歸屬類'] for f in finals))
    wstat = collections.Counter()
    for f in finals:
        wstat[f['歸屬類']] += f['次數']
    dem = collections.Counter()
    for f in finals:
        if f['歸屬類'] == '降級表':
            for n in f['歸屬']:
                dem[n] += f['涵蓋題數']
    newc = collections.defaultdict(lambda: {'模板數': 0, '題': set(), '例': []})
    for f in finals:
        if f['歸屬類'] == '新候選':
            key = f['歸屬說明'] if f['歸屬說明'].startswith('資訊句主概念') else f['歸屬說明'].split('：')[0]
            N = newc[key]
            N['模板數'] += 1
            N['題'] |= set(f['涵蓋題號'])
            if len(N['例']) < 3:
                N['例'].append({'模板': f['子句模板'], '資訊句模板': f['資訊句模板'], '例句': f['範例'][0]['子句'] if f['範例'] else ''})
    newlist = sorted(({'候選': k, '模板數': v['模板數'], '涵蓋題數': len(v['題']), '例': v['例']} for k, v in newc.items()), key=lambda x: -x['涵蓋題數'])
    stat['歸屬（模板數）'] = dict(cstat)
    stat['歸屬（句次）'] = dict(wstat)
    stat['降級表各條涵蓋題數'] = {str(k): v for k, v in sorted(dem.items())}
    top50 = finals[:50]
    stat['前50反例通過'] = sum((1 for f in top50 if f['狀態'].startswith('可用')))
    stat['前50限詞才通過'] = sum((1 for f in top50 if f['狀態'].startswith('可用（限詞')))
    by_only = sorted(finals, key=lambda f: (-f['只差這條題數（規則樹＋可用模板）'], -f['涵蓋題數']))[:30]
    stat['只差這條（純規則樹替身）有題的模板數'] = sum((1 for f in finals if f['只差這條題數']))
    stat['只差這條（純規則樹替身）題數'] = len(set().union(*[set(f['只差這條題號']) for f in finals]))
    stat['只差這條（規則樹＋可用模板）題數'] = len(set().union(*[set(f['只差這條題號（規則樹＋可用模板）']) for f in finals]))
    meta = {'作者': WHO, '建立': '2026-11-26', '依據': '', '資料': 'v5 正式答對＋v7 重讀答對，每題程式腦重算＝標答；GSM8K train 開發題 W70（不含 107 保留指紋／固定 300／盲測／test）', '統計': dict(stat), '新候選基本動作': newlist, '規則樹替身': '規則樹\\資訊句輸出.read(題目)；規則樹子句以詞重疊對回 DeepSeek 句號，句內每個子句讀懂才算這句讀懂；問句＝問句葉子認得', '只差這條定義': '規則樹沒讀懂的句子（含問句）全部只用到這一條模板，而且那些句子 DeepSeek 沒有 unread 行', '反例檢查定義': {'自身重現': '比對器在自己的例句上命中，且填出的資訊句＝DeepSeek 原資訊句（〈前文人／物〉當萬用）', '換人／換物／換數': '把例句裡被槽抓到的人名／物名／數字換掉，仍命中且輸出跟著變', '拿掉關鍵詞': '把模板的字面詞（含〈詞:…〉）逐一從例句刪掉，都要不命中', '精確率': '全語料（1,3xx 題所有句子）比對器命中的句子裡，輸出＝該句某行 DeepSeek 資訊句的比例，≥0.8', '通過': '自身重現≥1、換人換物換數全過、拿掉關鍵詞全失效（模板至少有 1 個字面詞）、精確率≥0.8'}}
    OUT_FULL.write_text(json.dumps({'_meta': meta, '依只差排序前30': [f['名次'] for f in by_only], '模板': finals}, ensure_ascii=False, indent=1), encoding='utf-8')
    handoff(meta, finals, by_only, pdata)
    print(json.dumps(stat, ensure_ascii=False, indent=1))
    for f in finals[:20]:
        print(f['名次'], f['涵蓋題數'], f['只差這條題數'], f['狀態'], f['歸屬說明'], '|', f['子句模板'], '=>', f['資訊句模板'])
    print('新候選', json.dumps(newlist[:8], ensure_ascii=False)[:1500])

def replace_word(sen, old, new):
    return re.sub('(?<![A-Za-z])' + re.escape(old) + '(?![A-Za-z])', new, sen, count=1, flags=re.I)

def check(f, all_sents, T, US):
    tt = tpl_tokens(f['子句模板'])
    ci = f['資訊句模板']
    res = {'自身重現': 0, '例句數': 0, '換人': None, '換物': None, '換數': None, '拿掉關鍵詞': None, '精確率': None, '命中句數': 0, '問題': []}
    good = []
    for e in f['範例']:
        res['例句數'] += 1
        b = mt(tt, T(e['原句']), US, ci)
        if b is not None and same_info(fill(ci, b), e['資訊句']):
            res['自身重現'] += 1
            good.append((e, b))
    lits = [t for t in tt if t[0] == '字' and t[1] not in (['%', 'percent'],) and (t[1] != [','])]
    swaps = {'換人': [], '換物': [], '換數': [], '拿掉關鍵詞': []}
    for e, b in good[:3]:
        sen = e['原句']
        for k, v in b.items():
            kind = re.match('\\D+', k).group(0)
            if kind == '人':
                s2 = replace_word(sen, v, 'Zorvan')
                new = 'zorvan'
                lab = '換人'
            elif kind == '物':
                head = v.split()[-1]
                m = re.search('(?<![A-Za-z])(' + re.escape(head) + ')(s|es)?(?![A-Za-z])', sen, re.I)
                if not m:
                    continue
                plural = bool(m.group(2))
                s2 = sen[:m.start()] + ('widgets' if plural else 'widget') + sen[m.end():]
                new = ' '.join(v.split()[:-1] + ['widget'])
                lab = '換物'
            elif kind == '數':
                num = v
                txt = None
                for m in re.finditer('\\d+(?:,\\d{3})*(?:\\.\\d+)?', sen):
                    if frac(m.group(0)) == num:
                        txt = m
                        break
                if txt is None:
                    continue
                nv = num + 7
                s2 = sen[:txt.start()] + (str(nv.numerator) if nv.denominator == 1 else str(float(nv))) + sen[txt.end():]
                new = nv
                lab = '換數'
            else:
                continue
            b2 = mt(tt, T(s2), US, ci)
            want = fill(ci, {**b, k: new})
            ok = b2 is not None and same_info(fill(ci, b2), want)
            swaps[lab].append(ok)
            if not ok and len(res['問題']) < 4:
                res['問題'].append(f'{lab}壞：{s2[:90]}')
        st = T(sen)
        match(tt, st, US)
        lo, hi = LAST_SPAN
        for t in lits:
            idx = next((j for j in range(lo, hi) if st[j][1] in t[1]), None)
            if idx is None:
                continue
            st2 = st[:idx] + st[idx + 1:]
            b3 = mt(tt, st2, US, ci)
            ok = b3 is None
            swaps['拿掉關鍵詞'].append(ok)
            if not ok and len(res['問題']) < 4:
                res['問題'].append(f"拿掉「{(t[1][0] if len(t[1]) == 1 else '／'.join(t[1][:3]))}」仍命中")
    for k, v in swaps.items():
        res[k] = None if not v else round(sum(v) / len(v), 3)
    hit = right = 0
    for i, s in all_sents:
        b = mt(tt, T(s['原句']), US, ci)
        if b is None:
            continue
        hit += 1
        if any((same_info(fill(ci, b), raw) for _, _, _, raw in s['模板'])):
            right += 1
    res['命中句數'] = hit
    res['精確率'] = round(right / hit, 3) if hit else None
    alt_i = next((k for k, t in enumerate(tt) if t[0] == '字' and len(t[1]) > 1), None)
    if alt_i is not None:
        per = {}
        for a in tt[alt_i][1]:
            t2 = tt[:alt_i] + [('字', [a])] + tt[alt_i + 1:]
            h = r_ = 0
            for i, s in all_sents:
                b = mt(t2, T(s['原句']), US, ci)
                if b is None:
                    continue
                h += 1
                if any((same_info(fill(ci, b), raw) for _, _, _, raw in s['模板'])):
                    r_ += 1
            per[a] = [r_, h]
        res['逐詞精確率'] = {a: f'{r}/{h}' for a, (r, h) in per.items()}
        keep = sorted((a for a, (r, h) in per.items() if h >= 2 and r / h >= 0.8))
        drop = sorted((a for a, (r, h) in per.items() if h and (h < 2 or r / h < 0.8)))
        res['限詞可用'] = keep
        res['限詞剔除'] = drop
        kr = sum((per[a][0] for a in keep))
        kh = sum((per[a][1] for a in keep))
        res['限詞精確率'] = round(kr / kh, 3) if kh else None
    reasons = []
    if res['自身重現'] == 0:
        reasons.append('比對器在自己例句上重現不出 DeepSeek 資訊句')
    for k in ('換人', '換物', '換數'):
        if res[k] is not None and res[k] < 1:
            reasons.append(f'{k}會壞')
    if not lits:
        reasons.append('模板沒有字面詞（只有槽），拿掉關鍵詞測不了→太寬')
    elif res['拿掉關鍵詞'] is not None and res['拿掉關鍵詞'] < 1:
        reasons.append('拿掉關鍵詞仍命中')
    limited = False
    if res['精確率'] is not None and res['精確率'] < 0.8:
        if res.get('限詞可用') and res.get('限詞精確率', 0) >= 0.8 and (len(res['限詞可用']) >= 1):
            limited = True
        else:
            reasons.append(f"精確率 {res['精確率']} < 0.8")
    res['通過'] = not reasons
    res['限詞才通過'] = limited and (not reasons)
    res['沒過原因'] = reasons
    return res

def esc(s):
    return str(s).replace('|', '／')

def handoff(meta, finals, by_only, pdata):

    def pack(f):
        return {'名次': f['名次'], '模板': f['子句模板'], '資訊句模板': f['資訊句模板'], '合併自': f['合併自'][:8], '歸屬類': f['歸屬類'], '歸屬': f['歸屬'], '歸屬說明': f['歸屬說明'], '涵蓋題數': f['涵蓋題數'], '只差這條題數（純規則樹）': f['只差這條題數'], '只差這條題數（規則樹＋可用模板）': f['只差這條題數（規則樹＋可用模板）'], '只差這條題號（規則樹＋可用模板）': f['只差這條題號（規則樹＋可用模板）'], '句次': f['次數'], '例句': [{'題號': e['題號'], '原句': e['原句'], '子句': e['子句'], '資訊句': e['資訊句']} for e in f['範例'][:3]], '涵蓋題號': f['涵蓋題號'], '只差這條題號': f['只差這條題號'], '狀態': f['狀態'], '反例結果': f.get('反例檢查')}
    keep = [f for f in finals if f['涵蓋題數'] >= 2 or f['只差這條題數'] >= 1 or f['只差這條題數（規則樹＋可用模板）'] >= 1]
    H_ = {'_meta': {**meta, '給': '電腦Codex（規則讀題）', '用法': '依名次從可用的開始接；每條附比對器規格（模板 token：字面詞＝原形、〈數i〉數字、〈人i〉大寫專名、〈物i〉1～3 詞、〈單位i〉知識庫單位、〈詞:a|b〉擇一、〈代〉代名詞；子句邊界錨定，冠詞／所有格先去掉）與填空後的資訊句模板；〈時點〉＝事實句 start／-／now 依句時態，〈前文人／物〉＝指回前文（代名詞解析）。參考實作：語法模組\\讀法收割\\收割v2.py 的 norm_tokens／match／fill。', '收錄': f'涵蓋≥2 題或只差這條≥1 題的模板 {len(keep)} 條（全部 {len(finals)} 條在 語法模組\\讀法收割\\收割v2_模板_20261126.json）'}, '依只差排序前30名次': [f['名次'] for f in by_only], '模板': [pack(f) for f in keep]}
    HAND.write_text(json.dumps(H_, ensure_ascii=False, indent=1), encoding='utf-8')
    st = meta['統計']
    L = [f'# 讀法收割 v2 交接包（給電腦Codex：規則讀題）', '', f'寫：{WHO} 2026-11-26。依據：', f'機器讀的檔：`HANDOFF_讀法收割v2_給規則讀題_20261126.json`（{len(keep)} 條）；全部模板在 `語法模組\\讀法收割\\收割v2_模板_20261126.json`。', '', f"已驗證 {st['已驗證題數']} 題、對齊 {st['對齊句數']} 句、模板 {st['模板數（詞類合併後）']} 條。", '', '## 前 50 名（依涵蓋題數）', '', '只差①＝替身只用規則樹；只差②＝替身用規則樹＋已過反例檢查的模板。', '', '| # | 涵蓋 | 只差① | 只差② | 狀態 | 歸屬 | 模板 | 資訊句 |', '|---|---|---|---|---|---|---|---|']
    for f in finals[:50]:
        L.append(f"| {f['名次']} | {f['涵蓋題數']} | {f['只差這條題數']} | {f['只差這條題數（規則樹＋可用模板）']} | {esc(f['狀態'])} | {esc(f['歸屬說明'])} | `{esc(f['子句模板'])}` | `{esc(f['資訊句模板'])}` |")
    L += ['', '## 依「只差②」排序前 15', '', '| # | 只差② | 涵蓋 | 狀態 | 模板 | 資訊句 |', '|---|---|---|---|---|---|']
    for f in by_only[:15]:
        L.append(f"| {f['名次']} | {f['只差這條題數（規則樹＋可用模板）']} | {f['涵蓋題數']} | {esc(f['狀態'])} | `{esc(f['子句模板'])}` | `{esc(f['資訊句模板'])}` |")
    L += ['', '## 新候選基本動作', '']
    for n in meta['新候選基本動作'][:12]:
        L.append(f"- **{n['候選']}**：{n['模板數']} 條模板、{n['涵蓋題數']} 題；例 `{n['例'][0]['模板']}` → `{n['例'][0]['資訊句模板']}`")
    L += ['', '## 比對器規格', '', meta and H_['_meta']['用法']]
    HAND_MD.write_text('\n'.join(L) + '\n', encoding='utf-8')
if __name__ == '__main__':
    main()
