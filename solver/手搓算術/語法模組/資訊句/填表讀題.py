# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (HERE, MOD / '句法讀題'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
WHO = 'Claude子代理（#352 填表讀題）'
OUTD = HERE / '填表讀題'
GPT_DIR = Path('__internal__/視窗AI(APP)用')
GPT_STEM = '20261127_給視窗GPT_352填表_題目'
SIDE = OUTD / '352_GPT匯出.json'
每份上限 = 400000
if str(MOD) not in sys.path:
    sys.path.append(str(MOD))
import 共用前處理 as P
import 題文正規
WNUM = P.數字詞表(大=P.大數_舊['填表'], 量詞=P.量詞_舊['填表'])
MULTW = {**P.倍數詞(('twice', 'double', 'doubled', 'triple', 'tripled', 'thrice', 'quadruple'), 字串=True), **P.分數詞(('half', 'quarter'))}
FRACW = P.分數詞(('third', 'fourth', 'fifth', 'sixth', 'eighth', 'tenth'))
TIMEU = {'second': 1, 'minute': 60, 'hour': 3600, 'day': 86400, 'week': 604800}
GROUPS = {'time': set(TIMEU) | {'month', 'year'}, 'money': {'usd', 'cent'}, 'length': {'inch', 'foot', 'yard', 'mile', 'centimeter', 'meter', 'kilometer'}, 'weight': {'ounce', 'pound', 'gram', 'kilogram', 'ton'}, 'volume': {'cup', 'pint', 'quart', 'gallon', 'liter', 'milliliter'}}
TIMEWORD = set('monday tuesday wednesday thursday friday saturday sunday today yesterday tomorrow tonight morning afternoon evening night weekend week month year'.split())
PRON = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'his', 'their', 'its', 'i', 'we', 'you'}
ACTIONS = ['has', 'gets', 'loses', 'gives', 'sells', 'costs', 'spends', 'earns', 'takes', 'needs']
ACT_ALIAS = {'have': 'has', 'had': 'has', 'is': 'has', 'are': 'has', 'get': 'gets', 'buys': 'gets', 'buy': 'gets', 'bought': 'gets', 'receives': 'gets', 'makes': 'gets', 'lose': 'loses', 'uses': 'loses', 'eats': 'loses', 'give': 'gives', 'gave': 'gives', 'sell': 'sells', 'sold': 'sells', 'cost': 'costs', 'spend': 'spends', 'spent': 'spends', 'pays': 'spends', 'earn': 'earns', 'take': 'takes', 'need': 'needs', 'wants': 'needs'}
RELMENU = ['-', 'same as S#', 'N# times S#', 'N# more than S#', 'N# less than S#', 'per UNIT', 'per S#', 'part N# of S#', 'part N#/N# of S#', 'sum of S#, S#, ...', 'diff of S#, S#', 'product of S#, S#, ...', 'left of S# after S#, ...', 'convert', 'given to WHO', 'split S# among N#', 'split S# among S#', 'find S#', 'N# more than N# times S#', 'N# less than N# times S#', 'N# more than part N# of S#', 'N# less than part N# of S#']
列可引用編號 = False
部分花費走帳 = False
跨句錨定 = False
第三輪選單 = False
問總量守門 = False
第四輪選單 = False
名詞原形 = False
第五輪退回 = False
方向鎖 = False
第五輪選單 = False
第七輪選單 = False
第八輪計數重述 = False
第八輪恆零 = False
第九輪錨定 = False
第九輪式帳 = False
集合屬於選單 = False
第十輪分名 = True
第十輪分帳 = True
第十一輪換單位 = True
第十一輪表意 = True
第十二輪表意 = True
第十三輪係數雙填 = True
第十三輪問支出 = True
第十三輪花費錨定 = True
第十四輪合成數詞 = True
第十四輪價格吸收 = True
第十四輪表意 = True
第十四輪泛稱時間 = True
第十五輪清單重複帳 = True
第十五輪問句數 = True
第十六輪表意 = True
第十五輪各人 = True
集合屬於選單說明 = '    `belongs to S#` (this row\'s things are part of the group counted in row S#: "40 animals ... 15 of them are cows" → cows row: number N(15), what cow, relation `belongs to S1`)\n'
_算式詞 = re.compile('\\b(?:times|less than|fewer than|more than|plus|minus|divided by|part of|sum of|total of|diff of|product of)\\b| [-+*/] ')
第五輪選單說明 = '    `diff of S#, S#, S#, ...` / `diff of S#, sum of S#, S#, ...` (first row minus ALL the others: "needs 33 boxes, sold 12, 5 and 4")\n'
_英數 = {str(i): w for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}
第三輪選單說明 = '    `N# times sum of S#, S#, ...` / `N# times diff of S#, S#` ("triple that combined amount") |\n    `N# UNIT each` (each counted thing is worth N# UNIT: "made 2-point shots four times" → number N(four), what shot, relation `N(2) point each`) |\n    `S# for N#` (a per-row applied for N# periods: "6 packs per hour … for 15 hours") |\n    `average of S#, S#, ...`\n'
第四輪選單說明 = '    `N# more than sum of S#, S#, ...` / `N# less than sum of S#, S#, ...` ("2 more shells than Ed found in all") |\n    `N# times Q` / `N# more than N# times Q` / `N# less than N# times Q` (this row is compared with the ASKED amount; put this row\'s KNOWN value N# in number, and leave Q\'s relation `-`)\n'
_NLP = None

def nlp():
    global _NLP
    if _NLP is None:
        import 解壓 as Z
        _NLP = Z.nlp()
    return _NLP
_LEM = {}

def lemma_phrase(w):
    w = re.sub('\\s+', ' ', str(w or '').strip().lower())
    w = re.sub('^(the|a|an|his|her|their|its|my|our|your|each|every)\\s+', '', w)
    if not w or w in ('-', '?'):
        return w
    if w in _LEM:
        return _LEM[w]
    parts = w.split(' ')
    last = parts[-1]
    if last in ('$', 'dollar', 'dollars', 'usd'):
        out = 'usd'
    elif last in ('cents', 'cent', '¢'):
        out = 'cent'
    elif last in ('%', 'percent'):
        out = 'percent'
    elif last in ('feet',):
        out = ' '.join(parts[:-1] + ['foot'])
    else:
        try:
            if 名詞原形:
                lm = nlp()(f'the {last}')[1].lemma_.lower()
            else:
                lm = nlp()(last)[0].lemma_.lower()
        except Exception:
            lm = last
        out = ' '.join(parts[:-1] + [lm if lm.isalpha() else last])
    _LEM[w] = out
    return out

def group_of(u):
    for g, s in GROUPS.items():
        if u in s:
            return g
    return None
QW = re.compile('\\b(how|what|which|who|whom|when|where|find|calculate|determine|compute)\\b', re.I)

def sentences(q):
    return 題文正規.切句(q, '縮寫合併')

def is_q(s):
    return s.rstrip().endswith('?') or bool(re.match('^(how|what|find|calculate|determine)\\b', s.strip(), re.I))

def split_question(s):
    for m in QW.finditer(s):
        i = m.start()
        pre = s[:i].rstrip()
        if pre.endswith(',') and len(pre) > 3:
            return (pre.rstrip(',').strip() + '.', s[i:].strip())
    return ('', s)
MULTW2 = P.倍數詞(('doubles', 'doubling', 'triples', 'tripling', 'quadrupled', 'quadruples', 'quadrupling'), 字串=True)
FRACW2 = {w: P.分母[w] for w in 'half halves third thirds fourth fourths fifth fifths sixth sixths seventh sevenths eighth eighths ninth ninths tenth tenths quarter quarters'.split()}
SCALEW = {w: P.大數[w] for w in ('thousand', 'million', 'billion')}
ATTU = {'a': 'ampere', 'kg': 'kilogram', 'ml': 'milliliter', 'mph': 'mph', 'km': 'kilometer', 'oz': 'ounce', 'cm': 'centimeter', 'mm': 'millimeter', 'lb': 'pound', 'lbs': 'pound', 'g': 'gram', 'ft': 'foot', 'in': 'inch'}
數字表v2 = True

def _numval2(toks, i):
    t = toks[i]
    w = t.text.lower().replace(',', '').rstrip('.')
    nxt = lambda k: toks[k].text.lower() if k < len(toks) else ''
    m = re.fullmatch('(\\d+)\\s*:\\s*(\\d+)', w)
    if m:
        return [(m.group(1), 'ratio', None, set()), (m.group(2), 'ratio', None, set())]
    m = re.fullmatch('(\\d+(?:\\.\\d+)?)([a-z]+)', w)
    if m and m.group(2) in ATTU and (not re.fullmatch('\\d+(st|nd|rd|th)', w)):
        return [(m.group(1), None, ATTU[m.group(2)], set())]
    m = re.fullmatch('(\\d+/\\d+)(?:rds?|ths?|nds?|sts?)', w)
    if m:
        return [(m.group(1), 'fraction', None, set())]
    if re.fullmatch('\\.\\d+', w):
        return [('0' + w, None, None, set())]
    if w in MULTW2:
        return [(MULTW2[w], 'times', None, set())]
    if 第十四輪合成數詞 and w in WNUM and (WNUM[w] in (20, 30, 40, 50, 60, 70, 80, 90)):
        j = i + 1
        if nxt(j) == '-':
            j += 1
        if nxt(j) in WNUM and 1 <= WNUM[nxt(j)] <= 9:
            return [(str(WNUM[w] + WNUM[nxt(j)]), None, '_next', set(range(i + 1, j + 1)))]
    if w in WNUM and w not in ('hundred', 'thousand', 'dozen'):
        j = i + 1
        if nxt(j) == '-':
            j += 1
        if nxt(j) in FRACW2 and WNUM[w] < 20:
            return [(f'{WNUM[w]}/{FRACW2[nxt(j)]}', 'fraction', None, set(range(i + 1, j + 1)))]
    if re.fullmatch('\\d+(\\.\\d+)?', w) and nxt(i + 1) in SCALEW:
        v = Fraction(w) * SCALEW[nxt(i + 1)]
        return [(str(v.numerator) if v.denominator == 1 else str(float(v)), 'scale', '_next', {i + 1})]
    return None

def _numval(tok, prev, nxt):
    w = tok.text.lower().replace(',', '')
    if re.fullmatch('\\d+(\\.\\d+)?', w):
        return (w, None)
    if re.fullmatch('\\d+/\\d+', w):
        return (w, 'fraction')
    if w in MULTW:
        if w == 'quarter' and prev not in ('a', 'one', 'three'):
            return (None, None)
        return (MULTW[w], 'times' if w not in ('half', 'quarter') else 'fraction')
    if w in FRACW and prev in ('a', 'one', 'two', 'three'):
        return (FRACW[w], 'fraction')
    if w in WNUM:
        if w in ('hundred', 'thousand') and prev and re.fullmatch('\\d+|' + '|'.join(WNUM), prev):
            return (None, None)
        if w == 'one' and nxt in ('of', 'another', 'day', '') and (nxt != ''):
            if nxt in ('of', 'another'):
                return (None, None)
        return (str(WNUM[w]), None)
    return (None, None)

def _unit_after(toks, t, kind):
    prev = toks[t.i - 1].text.lower() if t.i > 0 else ''
    nxt = toks[t.i + 1].text.lower() if t.i + 1 < len(toks) else ''
    if prev == '$':
        return ('usd', kind)
    if nxt in ('%', 'percent'):
        return ('percent', 'percent')
    if kind == 'times' or t.text.lower() in ('half',):
        return (None, kind)
    h = None
    if t.dep_ == 'nummod' and t.head.pos_ in ('NOUN', 'PROPN') and (t.head.i > t.i):
        h = t.head
    elif t.i + 1 < len(toks) and toks[t.i + 1].pos_ == 'NOUN':
        h = toks[t.i + 1]
        while h.i + 1 < len(toks) and toks[h.i + 1].dep_ == 'compound' and (toks[h.i + 1].pos_ == 'NOUN'):
            h = toks[h.i + 1]
    if h is None:
        return (None, kind)
    comp = [c.text for c in h.lefts if c.dep_ in ('compound', 'amod') and c.i > t.i and (c.text.lower() not in MODSTOP)]
    unit = lemma_phrase(' '.join(comp + [h.text]))
    if unit in ('time',) and nxt.startswith('time'):
        return (None, 'times')
    if unit in ('dozen',):
        return (None, kind)
    return (unit, kind)

def _scan_numbers(units, v2):
    out = []
    for cid, n, text in units:
        toks = list(nlp()(text))
        words = [x.text for x in toks]
        eaten = set()
        for t in toks:
            if t.i in eaten:
                continue
            prev = toks[t.i - 1].text.lower() if t.i > 0 else ''
            nxt = toks[t.i + 1].text.lower() if t.i + 1 < len(toks) else ''
            got = _numval2(toks, t.i) if v2 else None
            if got is None:
                v, kind = _numval(t, prev, nxt)
                if v is None:
                    continue
                unit, kind = _unit_after(toks, t, kind)
                got = [(v, kind, unit, set())]
            else:
                fixed = []
                for v, kind, unit, eat in got:
                    eaten |= eat
                    if unit == '_next':
                        unit, kind = _unit_after(toks, toks[max(eat)], kind)
                    elif unit is None and kind not in ('times', 'fraction', 'ratio'):
                        unit, kind = _unit_after(toks, t, kind)
                    fixed.append((v, kind, unit, eat))
                got = fixed
            ctx = ' '.join(words[max(0, t.i - 3):t.i]) + ' [' + t.text + '] ' + ' '.join(words[t.i + 1:t.i + 4])
            if prev == '$':
                ctx = ctx.replace('$ [', '[$')
            for k, (v, kind, unit, eat) in enumerate(got):
                out.append({'位': (cid, t.i, k), '吃位': [(cid, j, 0) for j in sorted(eat)], '句': n, '子句': cid, '字': t.text, '值': v, '單位': unit, '種': kind or 'count', '上下文': ctx.strip()})
    return out

def 語境(x):
    w, ctx = (x['字'], x['上下文'].lower())
    if x['種'] == 'ratio':
        if re.search("\\b(at|by|until|from|am|pm|o'clock|clock)\\b", ctx):
            return 'maybe a clock time, not a ratio'
        return 'ratio part (or a clock time)'
    if re.fullmatch('\\d+(\\.\\d+)?[A-Za-z]+\\.?', w):
        if re.search('\\b(room|apartment|apt|seat|gate|unit|flat|suite|bus|route|row|locker|no)\\b', ctx):
            return 'maybe a label/id (not math)'
        return f"amount in {x['單位']} (or a label/id)"
    if w.startswith('.'):
        return 'money amount' if x['單位'] == 'usd' else 'decimal'
    return {'fraction': 'fraction', 'times': 'multiplier', 'scale': 'large number (scale word joined)'}.get(x['種'], '')

def number_table(units):
    old = _scan_numbers(units, False)
    for k, x in enumerate(old, 1):
        x['id'] = f'N{k}'
    if not 數字表v2:
        return [{k: v for k, v in x.items() if k not in ('位', '吃位')} for x in old]
    oid = {x['位']: x['id'] for x in old}
    oval = {x['位']: x['值'] for x in old}
    new = _scan_numbers(units, True)
    nxt_id = len(old) + 1
    out = []
    for x in new:
        if x['位'] in oid:
            x['id'] = oid[x['位']]
            if oval[x['位']] != x['值']:
                x['語境'] = 語境(x)
        else:
            x['id'] = f'N{nxt_id}'
            nxt_id += 1
            x['語境'] = 語境(x)
        alias = [oid[q] for q in x['吃位'] if q in oid]
        if alias:
            x['別名'] = alias
        out.append({k: v for k, v in x.items() if k not in ('位', '吃位')})
    return out
MODSTOP = {'more', 'less', 'fewer', 'other', 'many', 'much', 'same', 'additional', 'extra', 'another', 'whole', 'total', 'remaining', 'few', 'some', 'all', 'each', 'every', 'full', 'new', 'only', 'own', 'different', 'several'}
NOTNAME = {'the', 'if', 'each', 'every', 'a', 'an', 'there', 'this', 'that', 'these', 'those', 'how', 'what', 'when', 'she', 'he', 'they', 'it', 'his', 'her', 'their', 'mr', 'mrs', 'ms', 'dr', 'in', 'on', 'at', 'after', 'before', 'then'}

def _is_name(t, low_all):
    w = t.text
    if not w[:1].isupper() or w.lower() in TIMEWORD or w.lower() in NOTNAME or (not w.isalpha()):
        return False
    if t.pos_ == 'PROPN':
        return True
    return t.pos_ == 'NOUN' and t.i == 0 and (w.lower() not in low_all)
_TAB = {}

def 出表(q, 鎖開=True):
    key = (q, 鎖開)
    if key in _TAB:
        return _TAB[key]
    import 解壓 as Z
    sents = sentences(q)
    qn = next((k for k in range(len(sents), 0, -1) if is_q(sents[k - 1])), None)
    if qn is None:
        qn = len(sents) if sents and QW.search(sents[-1]) else len(sents) + 1
    qtext = ''
    clauses = []
    for n, s in enumerate(sents, 1):
        if n == qn:
            pre, qq = split_question(s)
            if pre:
                clauses.append({'id': f'S{n}', '句': n, 'text': pre})
            qtext = qq
            continue
        try:
            atoms = [a['text'] for a in Z.解壓(s)]
        except Exception:
            atoms = [s]
        if len(atoms) == 1:
            clauses.append({'id': f'S{n}', '句': n, 'text': s})
        else:
            for k, a in enumerate(atoms):
                clauses.append({'id': f"S{n}{'abcdefghijklmnop'[k]}", '句': n, 'text': a})
    units = [(c['id'], c['句'], c['text']) for c in clauses] + ([('Q', qn, qtext)] if qtext else [])
    nums = number_table(units)
    people, things, unitw, timew = ([], [], [], ['start', 'now'])
    low_all = set(re.findall('\\b[a-z]+\\b', q))
    for cid, n, text in units:
        d = nlp()(text)
        for t in d:
            w = t.text
            if _is_name(t, low_all) and w.lower() not in people:
                people.append(w.lower())
            elif t.pos_ == 'NOUN':
                lm = lemma_phrase(' '.join([c.text for c in t.lefts if c.dep_ == 'compound'] + [w]))
                if lm in TIMEWORD or lm in TIMEU:
                    (timew if lm in TIMEWORD else unitw).append(lm)
                elif group_of(lm):
                    unitw.append(lm)
                elif t.dep_ != 'compound':
                    things.append(lm)
    for x in nums:
        u = x['單位']
        if u and (group_of(u) or u == 'percent'):
            unitw.append(u)
        elif u:
            things.append(u)
    uniq = lambda xs: list(dict.fromkeys((x for x in xs if x)))
    things = [x for x in things if x not in people and x != 'percent']
    cand = {'who': uniq(people), 'things': uniq(things), 'units': uniq(unitw), 'time': uniq(timew)}
    for c in clauses:
        c['鎖'] = {}
        ns = [x for x in nums if x['子句'] == c['id']]
        c['無數字'] = not ns
        if not 鎖開:
            continue
        d = nlp()(c['text'])
        root = next((t for t in d if t.dep_ == 'ROOT'), None)
        subj = next((t for t in (root.children if root is not None else []) if t.dep_ in ('nsubj', 'nsubjpass')), None)
        名序 = [t for t in d if t.text.lower() in cand['who']]
        if subj is not None and subj.text.lower() in cand['who'] and (not any((ch.dep_ == 'conj' for ch in subj.children))) and (not 第三輪選單 or not 名序 or 名序[0].i == subj.i):
            c['鎖']['who'] = subj.text.lower()
        low = ' ' + c['text'].lower() + ' '
        compar = re.search('\\b(than|times|as (many|much)|twice|half|percent|%|of (his|her|their|the|them|it)|more|less|fewer|each|per|every|left|remaining|rest)\\b', low)
        if len(ns) == 1 and ns[0]['種'] == 'count' and (not compar):
            c['鎖']['number'] = ns[0]['id']
    t = {'q': q, 'sents': sents, 'qn': qn, '子句': clauses, 'Q': qtext, '數字': nums, '候選': cand}
    if 方向鎖 and 鎖開:
        import 方向句型
        方向句型.鎖方向(t)
    _TAB[key] = t
    return t

def 表文字(t, key=None):
    L = []
    if key:
        L.append(f'## {key}')
    L.append('Problem: ' + t['q'])
    L.append('Clauses (one row each; an S-id can be used as who or inside relation):')
    for c in t['子句']:
        L.append(f"  {c['id']}: {c['text']}" + ('   [no number]' if c['無數字'] else ''))
    L.append(f"  Q: {t['Q']}")
    L.append('Numbers (number cells and relations may use ONLY these ids):')
    for x in t['數字']:
        u = f" {x['單位']}" if x['單位'] else ''
        show = x['值'] + u + ('' if x['字'].lower() == x['值'] else f" ('{x['字']}')")
        L.append(f'''  {x['id']} = {show}   ({x['子句']}: "{x['上下文']}")''')
        if x.get('語境'):
            L[-1] += f"   <{x['語境']}>"
    cd = t['候選']
    L.append('Names: who: ' + (', '.join(cd['who']) or '-') + ' | things: ' + (', '.join(cd['things']) or '-') + ' | units: ' + (', '.join(cd['units']) or '-') + ' | when: ' + ', '.join(cd['time']))
    L.append('Rows to fill (who | action | number | what | when | relation):')
    for c in t['子句']:
        lk = c['鎖']
        cells = ['{' + lk[k] + '}' if k in lk else '_' for k in ('who', 'action', 'number', 'what', 'when', 'relation')]
        L.append(f"  {c['id']} | " + ' | '.join(cells))
    L.append('  Q | _ | _ | ? | _ | _ | _')
    if 列可引用編號:
        ids = [c['id'] for c in t['子句']]
        L.append('Row ids you may use: ' + ', '.join(ids) + ', Q (a second fact of the same clause: add a letter, e.g. ' + (ids[0] + 'x' if ids else 'S1x') + '). In who / relation you may cite ONLY these ids, and a row never cites itself.')
    return '\n'.join(L)
ROW_RE = re.compile('^\\s*(S\\d+[a-z]?[a-z0-9]*|Q[a-z0-9]*)\\s*\\|(.*)$')

def 解析表(text):
    rows = []
    for line in text.splitlines():
        line = line.strip().strip('`').strip()
        m = ROW_RE.match(line)
        if not m:
            continue
        cells = [c.strip().strip('{}').strip() for c in m.group(2).split('|')]
        rows.append({'id': m.group(1), 'cells': cells, '原': line})
    return rows
動作正規化開 = True
關係正規化開 = True
ACT_NORM = {}
for _a, _ws in {'has': 'is are be weigh wear keep fit contain hold own count become start like decide save split convert calculate realize double triple quadruple can_fit', 'gets': 'buy make score win produce bring add grow fill create gain dig_up plant receive collect pick find catch bake increase harvest gather purchase order rent download', 'loses': 'eat use cut break throw burn leave return drink lose drop spill waste consume remove decrease', 'gives': 'donate share serve provide put send lend hand distribute deliver feed', 'spends': 'pay spend commission tip', 'takes': 'work walk go travel play practice train visit drive clean paint do arrive help transport direct run swim ride read study sleep watch wait jog hike bike fly sit stay', 'needs': 'want want_to_buy require plan wish hope', 'earns': 'charge_for earn'}.items():
    for _w in _ws.split():
        ACT_NORM[_w.replace('_', ' ')] = _a

def 動作正規化(a, row):
    if a in ('-', '_', ''):
        return 'has' if row['number'] not in ('-', '_', '') or row['relation'] not in ('-', '_', '') else a
    w = a.split()
    cand = [' '.join(w)]
    first = w[0]
    for suf, rep in (('ies', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ed', 'e'), ('d', ''), ('ing', '')):
        if first.endswith(suf) and len(first) > len(suf) + 1:
            cand.append(first[:-len(suf)] + rep)
    cand.append(first)
    for c in cand:
        if c in ACT_NORM:
            return ACT_NORM[c]
    return a

class 編譯錯(Exception):

    def __init__(self, rid, cell, msg):
        super().__init__(f'{rid} {cell}: {msg}')
        self.rid, self.cell, self.msg = (rid, cell, msg)

def _unit_t(u):
    g = group_of(u)
    return (g, u) if g else ('cnt', u)

class Ref:

    def __init__(self, expr, unit, kind, who=None, item=None, row=None):
        self.expr, self.unit, self.kind, self.who, self.item, self.row = (expr, unit, kind, who, item, row)
        self.nums = []

def _wn(x, nums):
    x.nums = list(nums or [])
    return x

def _ushow(u):
    if u[0] == 'per':
        return f'{u[1][1]} per {u[2]}'
    return u[1]

def _lit(v, item, rid):
    return f'quantity({v}, {item}, "{rid.lower()}")'

def _fmt_frac(v):
    if '/' in v:
        a, b = v.split('/')
        return f'{a}/{b}'
    return v
_問最後 = re.compile('\\b(final|finally|left|remain\\w*|now|in the end|end up|ends up|at the end|still)\\b', re.I)
_增減 = {'gets': 'was added', 'earns': 'was earned', 'loses': 'was lost', 'spends': 'was spent', 'sells': 'was sold', 'gives': 'was given away'}

def 問總量退回(t, R, relL):
    m = re.fullmatch('(?:same as|find) ((?:s\\d+[a-z]?\\w*))', (relL or '').strip().lower())
    if not m or not _問最後.search(t.get('Q') or ''):
        return None
    sid = m.group(1).capitalize()
    r = R.get(sid)
    if not r:
        return None
    act = ACT_ALIAS.get((r.get('action') or '').strip().lower(), (r.get('action') or '').strip().lower())
    if act not in _增減 or 'given to' in (r.get('relation') or '').lower():
        return None
    what = (r.get('what') or '').strip() or 'THING'
    how = f'`{sid}x | - | has | ? | {what} | - | sum of <row with the amount before>, {sid}`' if act in ('gets', 'earns') else f'`{sid}x | - | has | ? | {what} | - | left of <row with the amount before> after {sid}`'
    return f'the question asks for the amount at the end, but {sid} is only the amount that {_增減[act]} (a change, not a total). Add a row for the amount after {sid}, e.g. {how}, and write Q as `same as {sid}x`.'

def 查總量(t, rows):
    R, q = ({}, None)
    for x in rows:
        c = (list(x['cells']) + ['-'] * 6)[:6]
        d = dict(zip(('who', 'action', 'number', 'what', 'when', 'relation'), c))
        R.setdefault(x['id'], d)
        if x['id'] == 'Q':
            q = d
    msg = 問總量退回(t, R, (q or {}).get('relation', '')) if q else None
    return [{'列': 'Q', '格': 'relation', '問': msg}] if msg else []
_共用詞 = re.compile('\\b(each|every|both|apiece|per|all of them|each of)\\b', re.I)

def 重用數退回(t, rows):
    use = {}
    for x in rows:
        c = list(x['cells']) + ['-'] * 6
        n = c[2].strip()
        act = ACT_ALIAS.get(c[1].strip().lower(), c[1].strip().lower())
        if x['id'] != 'Q' and re.fullmatch('N\\d+', n) and (c[5].strip() in ('', '-', '_')) and (act == 'has') and (x['id'] not in use.get(n, [])):
            use.setdefault(n, []).append(x['id'])
    src = {x['id']: x for x in t['數字']}
    text = {c['id']: c['text'] for c in t['子句']}
    out = []
    for n, rids in use.items():
        if len(rids) < 2 or n not in src:
            continue
        cc = {x['id']: list(x['cells']) + ['-'] * 6 for x in rows}
        if len({lemma_phrase(cc[r][3]) for r in rids}) > 1 or len({cc[r][0].strip().lower() for r in rids}) < len(rids):
            continue
        if _共用詞.search(text.get(src[n].get('子句'), '')):
            continue
        out.append({'列': rids[1], '格': 'number', '問': f"{n} is ONE number in the text, but rows {', '.join(rids)} all use it, so it would be counted {len(rids)} times. If the people share it, use one row with who = all of them (e.g. `ed and jacob`); otherwise cite the first row with `same as {rids[0]}`."})
    return out
_剩下 = re.compile("\\b(remaining|remainder|the rest|rest of|left over|what is left|what was left|what's left)\\b", re.I)
_減列 = ('loses', 'spends', 'gives', 'sells')

def _列格(rows):
    out = []
    for x in rows:
        c = [s.strip() for s in (list(x['cells']) + ['-'] * 6)[:6]]
        if x['id'] != 'Q' and all((s in ('-', '', '_') for s in c[1:])):
            continue
        d = dict(zip(('who', 'action', 'number', 'what', 'when', 'relation'), c))
        a = d['action'].lower()
        d['action'] = ACT_ALIAS.get(a, a)
        out.append((x['id'], d))
    return out

def _是速率(d):
    return d['action'] == 'costs' or bool(re.match('per\\b', d['relation'].lower())) or bool(re.search('\\b(each|apiece)\\b', d['relation'].lower()))

def 查第五輪(t, rows):
    L = _列格(rows)
    if not L:
        return []
    R = dict(((k, d) for k, d in reversed(L)))
    text = {c['id']: c['text'] for c in t['子句']}
    out = []

    def 原句(rid):
        best = max((c for c in text if rid.startswith(c)), key=len, default=None)
        return text.get(best, '')
    q = R.get('Q')
    if q and re.fullmatch('N\\d+', q['number']):
        out.append({'列': 'Q', '格': 'number', '問': f"Q is the ASKED amount, so its number must be ?. {q['number']} is a given fact: put it in its own row (e.g. `{(L[0][0] if L[0][0] != 'Q' else 'S1')}x | WHO | has | {q['number']} | THING | - | -`), and make Q's who / what the thing the question asks about."})
    val = {}
    for k, d in L:
        if re.fullmatch('N\\d+', d['number']):
            val.setdefault(d['number'], k)
    for k, d in L:
        for n in dict.fromkeys(re.findall('\\bN\\d+\\b', d['relation'], re.I)):
            n = n.upper()
            if n in val:
                out.append({'列': k, '格': 'relation', '問': f'{n} is already the number of row {val[n]}; using it again in the relation of {k} counts it twice. ' + (f'Cite the row instead (write {val[n]}, not {n}), or leave {n} out of row {val[n]}.' if val[n] != k else f'In number put the value of THIS row (? if unknown); in relation use the OTHER numbers and rows.')})
                break
    for k, d in L:
        m = re.fullmatch('(?:n\\d+ (?:more|less|fewer) than |n\\d+ times )?(?:sum|total) of (.+)', d['relation'].lower())
        if not m:
            continue
        ids = [x.capitalize() for x in re.findall('\\b(s\\d+[a-z]?\\w*)\\b', m.group(1))]
        pr = [x for x in ids if x in R and _是速率(R[x])]
        ct = [x for x in ids if x in R and (not _是速率(R[x]))]
        if pr and ct:
            out.append({'列': k, '格': 'relation', '問': f"sum of adds prices ({', '.join(pr)}) to counts ({', '.join(ct)}); a price and a count cannot be added. The money for one kind is count × price: add one row per kind, e.g. `{pr[0]}x | WHO | spends | ? | usd | - | product of {ct[0]}, {pr[0]}`, then sum those rows."})
    for k, d in L:
        m = re.fullmatch('(?:sum|total) of (.+)', d['relation'].lower())
        if not m:
            continue
        ids = [x.capitalize() for x in re.findall('\\b(s\\d+[a-z]?\\w*)\\b', m.group(1))]
        dn = [x for x in ids if x in R and R[x]['action'] in _減列 and (not R[x]['relation'].lower().startswith('given to')) and (not _是速率(R[x]))]
        up = [x for x in ids if x in R and R[x]['action'] not in _減列 and (not _是速率(R[x]))]
        if dn and up and (len({R[x]['who'].lower() for x in dn + up}) == 1):
            if d['action'].lower() in _減列 and (not _剩下.search(原句(k))):
                pp = {'spends': 'spent', 'loses': 'lost', 'gives': 'given', 'sells': 'sold'}[d['action'].lower()]
                out.append({'列': k, '格': 'relation', '問': f"{k} asks how much is {pp} in total, so add up only the amounts {pp} ({', '.join(dn)}); {', '.join(up)} is not an amount {pp} (it is a gain or a count). If a count has a price, first make a money row (`… | spends | ? | usd | - | product of COUNT, PRICE`), then `sum of` the money rows."})
                continue
            out.append({'列': k, '格': 'relation', '問': f"sum of adds {', '.join(dn)} (an amount taken away: {R[dn[0]]['action']}) to {', '.join(up)}; what is taken away must be subtracted. Write e.g. `left of {up[0]} after {', '.join(dn)}`, with the gains in a helper row first (`{up[0]}x | ... | sum of {', '.join(up)}`)."})
    order = [k for k, _ in L]
    for i, (k, d) in enumerate(L):
        m = re.fullmatch('part (.+?) of (s\\d+[a-z]?\\w*)', d['relation'].lower())
        if not m or not _剩下.search(原句(k)):
            continue
        b = m.group(2).capitalize()
        bd = R.get(b)
        if not bd or bd['relation'].lower().startswith('left of') or bd['when'].lower() == 'now':
            continue
        earlier = [x for x, y in L[:i] if x != b and (y['action'] in _減列 or y['relation'].lower().startswith('part ')) and (y['who'].lower() == d['who'].lower())]
        if b in order and R[b]['action'] in _減列 and (b not in earlier):
            earlier.append(b)
        brefs = {x.capitalize() for x in re.findall('\\b(s\\d+[a-z]?\\w*)\\b', bd['relation'].lower())}
        if not earlier or (bd['relation'].lower().startswith('diff of') and brefs & set(earlier)):
            continue
        base = next((x for x, y in L[:i] if y['action'] == 'has' and y['who'].lower() == d['who'].lower() and (x not in earlier)), '<row with the amount at first>')
        out.append({'列': k, '格': 'relation', '問': f"the clause of {k} says 'the remaining' / 'the rest', but {b} is not what remains (it is the amount " + ('taken away' if bd['action'] in _減列 or bd['relation'].lower().startswith('part ') else 'at first') + f"). Add a row for what is left first, e.g. `{k}x | {d['who'] or 'WHO'} | has | ? | {d['what'] or 'THING'} | - | left of {base} after {', '.join(earlier)}`, then write {k} as `part {m.group(1).upper()} of {k}x`."})
    if out:
        return out
    if q is None:
        return out
    g = 依賴圖(t, rows)
    cone = set(g['所求列'])
    if q['relation'].lower() in ('-', '', '_'):
        return out
    用到的數 = {R[k]['number'] for k in cone if k in R}
    for k, d in L:
        if k == 'Q' or k in cone or _是速率(d) or (d['number'].lower() in ('not-math', 'not math')):
            continue
        if 第八輪計數重述 and _計數重述(t, d, [R[x] for x in cone | {'Q'} if x in R]):
            continue
        if d['number'] in 用到的數 and (not re.search('\\bN\\d+\\b', d['relation'], re.I)):
            continue
        if re.fullmatch('N\\d+', d['number']) or re.search('\\bN\\d+\\b', d['relation'], re.I):
            out.append({'列': k, '格': 'row', '問': f"row {k} holds a number from the text, but Q (`{q['relation']}`) never uses it, directly or through other rows. If the answer needs it, cite {k} in Q's relation (or in a row Q uses); if it really is not part of the math, write not-math in its number."})
    return out

def _計數重述(t, d, 所求們):
    if d['relation'].lower() not in ('-', '', '_') or not re.fullmatch('N\\d+', d['number']):
        return False
    x = next((y for y in t['數字'] if y['id'] == d['number']), None)
    if not x or group_of(x.get('單位') or '') in ('money', 'time'):
        return False
    try:
        n = float(x['值'])
    except ValueError:
        return False
    if n != int(n) or n < 2:
        return False
    for r in 所求們:
        m = re.fullmatch('(?:average|mean) of (.+)', r['relation'].strip().lower())
        if m and len(dict.fromkeys(re.findall('\\b([sq]\\d*[a-z]?\\w*)\\b', m.group(1)))) == int(n):
            return True
    return False
_增 = ('gets', 'earns')

def 查第六輪(t, rows):
    L = _列格(rows)
    R = dict(L)
    out = []
    q = R.get('Q')
    if q:
        for x in _IDTOK.findall(q['relation']):
            x = x.capitalize() if x[0] in 'sS' else x
            r = R.get(x)
            if x != 'Q' and r and re.search('\\bQ\\b', r['relation']):
                out.append({'列': x, '格': 'relation', '問': f"Q uses {x} and {x} uses Q: that is a circle, nothing gets computed. {x} should say how the KNOWN amount compares with the asked one (`N# times Q`), and Q must not point back to {x}; write Q's relation as `-` (the program solves `{x}`), or rebuild the rows."})
    for rid, d in L:
        m = re.fullmatch('diff of (.+)', d['relation'].strip().lower())
        if not m:
            continue
        ids = [x.capitalize() for x in re.findall('s\\d+[a-z]?\\w*', m.group(1))]
        if len(ids) < 2 or ids[0] not in R:
            continue
        a = R[ids[0]]
        for x in ids[1:]:
            b = R.get(x)
            if b and b['action'] in _增 and (b['who'].lower() == a['who'].lower()) and (lemma_phrase(b['what']) == lemma_phrase(a['what'])) and (not b['relation'].lower().startswith('given to')):
                out.append({'列': rid, '格': 'relation', '問': f"{x} is {b['what']} coming IN to {b['who']} ({b['action']}), but `diff of` subtracts it from {ids[0]}. Money/things that come in are ADDED: use `sum of` for what comes in and `diff of` only for what goes out."})
    return out

def 查第九輪(t, rows):
    L = _列格(rows)
    R = dict(L)
    out = []
    for rid, d in L:
        m = re.fullmatch('(sum|total|product) of (.+)', d['relation'].strip().lower())
        if not m:
            continue
        ids = [x.capitalize() for x in _IDTOK.findall(m.group(2))]
        rs = [(x, R[x]) for x in ids if x in R]
        if m.group(1) in ('sum', 'total'):
            減 = [(x, r) for x, r in rs if r['action'] in _減列]
            for x, r in 減:
                w = lemma_phrase(r['what'])
                st = [y for y, s in rs if s['action'] in ('has', 'gets') and lemma_phrase(s['what']) == w and (s['when'].lower() != 'now') and (y != x)]
                if st:
                    out.append({'列': rid, '格': 'relation', '問': f"`{m.group(1)} of` adds {x} ({r['action']} {r['what']}) to {st[0]} ({r['what']} that were there); what was lost or given away must be subtracted, not added: use `left of {st[0]} after {x}` or `diff of …`"})
                    break
        else:
            cnt = Counter((lemma_phrase(r['what']) for x, r in rs if not _是速率(r)))
            w = next((k for k, v in cnt.items() if v > 1 and k not in ('-', '')), None)
            if w:
                out.append({'列': rid, '格': 'relation', '問': f'`product of` multiplies two or more counts of the same thing ({w}); counts of the same thing are added (`sum of`), and only a price, a rate (per …) or a plain count may multiply them'})
    return out

def 查第七輪(t, rows):
    if 第八輪恆零:
        return 查恆零(t, rows)
    L = _列格(rows)
    R = dict(L)

    def ids_of(s):
        return [x.capitalize() if x[0] in 'sS' else x for x in _IDTOK.findall(s)]
    dep = {k: set(ids_of(d['relation'])) for k, d in L}
    out = []
    for rid, d in L:
        if not re.match('\\s*(diff of|left of)\\b', d['relation'].lower()):
            continue
        ids = [x for x in dict.fromkeys(ids_of(d['relation'])) if x in R and x != rid]
        for a in ids:
            if not re.match('\\s*(sum|total) of\\b', R[a]['relation'].lower()):
                continue
            dup = [b for b in ids if b != a and b in dep.get(a, ())]
            if len(dup) >= 2:
                out.append({'列': rid, '格': 'relation', '問': f"{a} already uses {', '.join(dup)}; listing {', '.join(dup)} again next to {a} counts it twice. Keep only {a}, or rebuild {a}."})
                break
    return out

def 查恆零(t, rows):
    L = _列格(rows)
    R = dict(L)

    def ids_of(s):
        return [x.capitalize() if x[0] in 'sS' else x for x in _IDTOK.findall(s)]
    out = []
    for rid, d in L:
        if not re.match('\\s*(diff of|left of)\\b', d['relation'].lower()):
            continue
        ids = [x for x in dict.fromkeys(ids_of(d['relation'])) if x in R and x != rid]
        for a in ids:
            m = re.fullmatch('\\s*(?:sum|total) of (.+)', R[a]['relation'].lower())
            if not m:
                continue
            加項 = set(ids_of(m.group(1)))
            if len(加項) >= 2 and 加項 <= set(ids) - {a}:
                out.append({'列': rid, '格': 'relation', '問': f"{a} is the sum of {', '.join(sorted(加項))}; subtracting all of them from {a} always gives 0. Keep only {a}, or rebuild {a}."})
                break
    return out
_比較關係 = re.compile('^(?:n\\d+ (?:times|more than|less than|fewer than)|n\\d+ (?:more|less) than (?:n\\d+ times|part n\\d+ of)) (s\\d+[a-z]?\\w*)$')
_重疊 = re.compile('\\bboth\\b', re.I)

def 查第十一輪(t, rows):
    L = _列格(rows)
    if not L:
        return []
    R = dict(((k, d) for k, d in reversed(L)))
    text = {c['id']: c['text'] for c in t['子句']}
    out = []

    def 原句(rid):
        best = max((c for c in text if rid.startswith(c)), key=len, default=None)
        return text.get(best, '')

    def ids_of(s):
        return [x.capitalize() if x[0] in 'sS' else x for x in _IDTOK.findall(s)]

    def 人(d):
        w = d['who'].strip().lower()
        return '' if w in ('-', '', '_') or w in PRON or re.fullmatch('s\\d+\\w*|qx?\\d*', w) else w
    for rid, d in L:
        rel = d['relation'].strip().lower()
        for m in re.finditer('\\b(?:sum|total) of ([^()]+)', rel):
            ids = [x for x in dict.fromkeys(ids_of(m.group(1))) if x in R and x != rid]
            for a in ids:
                ma = _比較關係.match(R[a]['relation'].strip().lower())
                if not ma or not 人(R[a]):
                    continue
                tgt = R.get(ma.group(1).capitalize())
                if tgt is not None and 人(tgt) == 人(R[a]):
                    continue
                for b in ids:
                    db = R[b]
                    if b != a and 人(db) == 人(R[a]) and (db['action'] == R[a]['action']) and (lemma_phrase(db['what']) == lemma_phrase(R[a]['what'])) and (db['when'].lower() == R[a]['when'].lower()) and re.fullmatch('N\\d+', db['number']) and (db['relation'].lower() in ('-', '', '_')):
                        out.append({'列': rid, '格': 'relation', '問': f"{a} and {b} are both {db['who']}'s {db['what']} ({b} gives the number, {a} compares it with {ma.group(1).capitalize()}), so `{m.group(0)}` counts {db['who']} twice. Keep one row per person: if {b} is {db['who']}'s amount, the comparison row is about the OTHER person (e.g. `{ma.group(1).capitalize()} | ... | part ... of {b}`), and add each person once."})
                        break
                if out:
                    break
            if not out:
                parts = {}
                for x in ids:
                    mp = re.fullmatch('part .+? of (s\\d+[a-z]?\\w*)', R[x]['relation'].strip().lower())
                    if mp:
                        parts.setdefault(mp.group(1).capitalize(), []).append(x)
                for w, xs in parts.items():
                    both = [x for x in xs if _重疊.search(原句(x))]
                    if len(xs) >= 2 and both:
                        out.append({'列': rid, '格': 'relation', '問': f"{both[0]} comes from a clause with 'both' (the overlap of the other groups of {w}), but `{m.group(0)}` adds it as one more group. The overlap is already inside each group: either = sum of the groups minus the overlap."})
                        break
            if out:
                return out
        ml = re.fullmatch('left of (s\\d+[a-z]?\\w*) after (.+)', rel)
        if ml:
            after = [x for x in ids_of(ml.group(2)) if x in R and x != rid]
            減 = [x for x in after if R[x]['action'] in _減列 + ('takes',)]
            for x in after if 減 else []:
                dx = R.get(x)
                if dx['action'] == 'has':
                    out.append({'列': rid, '格': 'relation', '問': f"`left of … after` subtracts what went away, but {x} is a group that is just there ({dx['who']} has {dx['what']}), not one that left. List only the rows that leave / are used up (loses, gives, spends, sells) after `after`."})
                    return out
    return out

def _時間位移(x, t):
    句 = (next((c['text'] for c in t['子句'] if c['id'] == x.get('子句')), '') or '') + ' ｜ ' + re.sub('[\\[\\]]', '', x.get('上下文') or '')
    字 = re.escape(str(x.get('字') or x['值']))
    return bool(re.search(f'\\bwhen\\b[^.?!]*\\b{字}\\b|\\bin {字} (?:more )?(?:years?|months?|weeks?|days?)\\b|\\b{字} (?:years?|months?|weeks?|days?) (?:ago|from now|later|earlier)\\b', 句, re.I))

def 查沒進表(t, rows):
    L = _列格(rows)
    if not L:
        return []
    text = {c['id']: c['text'] for c in t['子句']}
    out = []
    用 = set()
    for k, d in L:
        用 |= {n.upper() for n in re.findall('\\bN\\d+\\b', d['number'] + ' ' + d['relation'], re.I)}
    for c in t['子句']:
        n = (c.get('鎖') or {}).get('number')
        if n:
            用.add(n.upper())
    值 = {x['id']: x['值'] for x in t['數字']}
    用值 = {值[n] for n in 用 if n in 值}
    交代 = {c for c in text for k, d in L if d['number'].lower() in ('not-math', 'not math') and k.startswith(c)}
    形容 = {x['id'] for x in t['數字'] if re.search(f"\\b{re.escape(x['字'])}-[a-z]", t['q'], re.I)}
    漏 = [x for x in t['數字'] if (x.get('子句') != 'Q' or 第十五輪問句數) and x['值'] not in 用值 and (x.get('子句') not in 交代) and (x['id'] not in 形容)]
    重複 = Counter((n.upper() for _, d in L for n in re.findall('^\\s*(N\\d+)\\s*$', d['number'], re.I)))
    列數 = {c for n, c in 重複.items() if c >= 2}
    漏 = [x for x in 漏 if not (re.fullmatch('\\d+', str(x['值']).strip()) and any((int(str(x['值']).strip()) in (c, c + 1) for c in 列數)))]
    if 第十五輪問句數:
        項數 = {len(re.findall('\\b[SsQq]\\d+[a-z]*\\b', m.group(1))) for _, d in L for m in re.finditer('\\b(?:sum|total|average|mean|product|diff) of ([^()]+)', d['relation'], re.I)}
        漏 = [x for x in 漏 if not (x.get('子句') == 'Q' and re.fullmatch('\\d+', str(x['值']).strip()) and (int(str(x['值']).strip()) in 項數))]
    if 漏:
        x = 漏[0]
        if 第十五輪問句數 and _時間位移(x, t):
            out.append({'列': x['子句'], '格': 'row', '問': f"{x['id']} ({x['字']}: …{x['上下文']}…) sets a DIFFERENT moment from the facts, and no row uses it. Every amount that grows with time (age, savings…) changes by the time between the two moments; write that change in a relation (e.g. `diff of N#, S# more than S#`), do not reuse the value at the old moment."})
            return out
        out.append({'列': x['子句'], '格': 'row', '問': f"{x['id']} ({x['字']}: …{x['上下文']}…) is in the text but no row uses it. If the answer needs it, add it (number or relation); if it is not part of the math, put it in a row with number not-math."})
    return out
_錢詞 = {'usd', 'cent', 'money', 'dollar', 'cash'}

def _頭(w):
    h = lemma_phrase(w).split(' ')[-1] if lemma_phrase(w) not in ('', '-', '?', '_') else ''
    if h in _錢詞:
        return 'money'
    return group_of(h) or h

def _數(s):
    from fractions import Fraction
    try:
        return Fraction(str(s).strip())
    except (ValueError, ZeroDivisionError):
        return None

def _種(x, R, 深=0):
    d = R.get(x)
    if not d or 深 > 5:
        return ''
    if d['action'] == 'takes':
        return 'time'
    if d['action'] in ('costs', 'spends', 'earns'):
        return 'money'
    rel = d['relation'].lower()
    ids = [y.capitalize() for y in re.findall('\\bs\\d+[a-z]?\\w*', rel)]
    ids = [y for y in ids if y in R and y != x]
    if ids and (not _是速率(d)) and (not re.search('\\b(product|per|divided|quotient|ratio)\\b', rel)):
        return _種(ids[0], R, 深 + 1)
    return _頭(d['what'])

def 查第十二輪(t, rows, lines, 錯列=()):
    L = _列格(rows)
    if not L:
        return []
    R = dict(L)
    out = []
    值 = {x['id']: x['值'] for x in t['數字']}
    行數 = set()
    for ln in lines:
        b = ln[1]
        for m in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?:/\\d+)?', b):
            v = _數(m)
            if v is not None:
                行數.add(v)
    for k, d in L:
        if d['number'].lower() in ('not-math', 'not math') or not 錯列:
            continue
        for n in dict.fromkeys((x.upper() for x in re.findall('\\bN\\d+\\b', d['number'] + ' ' + d['relation'], re.I))):
            v = _數(值.get(n))
            if v is None or v in (0, 1):
                continue
            if not {v, v / 100, v * 100} & 行數:
                out.append({'列': k, '格': 'row', '問': f'row {k} uses {n} ({值[n]}) but the program could not use that row, so {n} is missing from the math. Rewrite row {k} with a simpler relation (one row per amount, who = a person or thing, not a row id).'})
                return out
    for k, d in L:
        rel = d['relation'].strip().lower()
        for m in re.finditer('\\b(sum|total|diff) of ([^()]+)', rel):
            ids = [x.capitalize() for x in re.findall('\\bs\\d+[a-z]?\\w*', m.group(2))]
            hs = [(x, _種(x, R)) for x in ids if x in R and (not _是速率(R[x])) and _種(x, R)]
            if len({h for _, h in hs}) < 2:
                continue
            if m.group(1) in ('sum', 'total'):
                qh = _頭(d['what'])
                if qh and qh in {h for _, h in hs}:
                    別 = next((x for x, h in hs if h != qh))
                    out.append({'列': k, '格': 'relation', '問': f"`{m.group(0)}` adds {R[別]['what']} ({別}) to {d['what']}: these are different things. Use a relation that turns {別} into {d['what']} first (e.g. N# times S#), or leave it out."})
                    return out
            else:
                h0 = hs[0][1]
                if any((h == h0 for _, h in hs[1:])) and any((h != h0 for _, h in hs[1:])):
                    別 = next((x for x, h in hs[1:] if h != h0))
                    out.append({'列': k, '格': 'relation', '問': f"`{m.group(0)}` subtracts {R[別]['what']} ({別}) from {hs[0][0]} ({R[hs[0][0]]['what']}): different things. Use times / per relations to get one kind first."})
                    return out
    q = R.get('Q')
    if q:
        qu = lemma_phrase(q['what']).split(' ')[-1] if q['what'] else ''
        us = {lemma_phrase(d['what']).split(' ')[-1] for k, d in L if k != 'Q' and d['what'] not in ('-', '?', '')}
        if qu and us and (qu not in us):
            if str(MOD) not in sys.path:
                sys.path.insert(0, str(MOD))
            from 分層 import 常識工具 as CT
            for u in us:
                try:
                    r = CT.換算表(u, qu)
                except Exception:
                    r = None
                if r is not None and _數(r) not in (None, 1):
                    out.append({'列': 'Q', '格': 'what', '問': f'the question asks in {qu}, but the rows count {u} ({r} {qu} per {u}). Add a row that converts {u} into {qu}.'})
                    return out
    return out
_最大詞 = re.compile('\\b(heaviest|largest|biggest|highest|most|oldest|tallest|longest|greatest|maximum|fastest)\\b', re.I)
_最小詞 = re.compile('\\b(lightest|smallest|lowest|least|youngest|shortest|fewest|minimum|slowest)\\b', re.I)
_時間詞 = re.compile('\\b(seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\b', re.I)

def _引用(rel):
    return [y.capitalize() for y in re.findall('\\bs\\d+[a-z]?\\w*', (rel or '').lower())]

def 查第十五輪(t, rows):
    if not 第十五輪各人:
        return []
    text = {c['id']: c['text'] for c in t['子句']}
    數 = {x['id']: x for x in t['數字']}
    for k, d in _列格(rows):
        if k == 'Q' or not re.fullmatch('N\\d+', d['number'].strip(), re.I) or d['relation'].strip() not in ('-', '', '_'):
            continue
        人 = [w for w in re.split('\\s*(?:,|\\band\\b|&)\\s*', (d['who'] or '').strip().lower()) if w]
        if len(人) < 2:
            continue
        cid = (數.get(d['number'].strip().upper()) or {}).get('子句')
        if cid not in text:
            continue
        if cid and re.search('\\b(?:both|each|apiece|every one of them)\\b', text[cid], re.I):
            return [{'列': k, '格': 'who', '問': f"{cid} says {d['who']} EACH did {d['number'].upper()} (both / each), so {d['number'].upper()} counts once per person, not once for the group. Write one row for each person (e.g. {k}x), each with {d['number'].upper()}."}]
    return []
_問百分比 = re.compile('\\b(?:percent|percentage)\\b|%', re.I)
_分給詞 = re.compile('\\b(?:equally|evenly|distribut\\w*|split\\w*|divid\\w*|shared?|among|across)\\b', re.I)
_每份問 = re.compile('\\b(?:each|per|every)\\b', re.I)
_週日 = '(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)'
_重複日 = re.compile(f'\\b{_週日}s?\\s+(?:to|through|thru|-|until)\\s+{_週日}s?\\b|\\bweekdays?\\b|\\bevery\\s+(?:day|weekday|night|morning)\\b|\\beach\\s+(?:day|weekday)\\b|\\bdaily\\b', re.I)
_長期間 = re.compile('\\b(?:week|weeks|weekly|month|months|year|years|altogether|in all|in total)\\b', re.I)

def _子句of(k, text):
    for n in range(len(k), 1, -1):
        if k[:n] in text:
            return k[:n]
    return None

def _種16(x, R, 深=0):
    d = R.get(x)
    if d and re.fullmatch('n\\d+\\s+(?:usd|dollars?|cents?)\\s+(?:each|apiece)', d['relation'].strip().lower()):
        return 'money'
    return _種(x, R, 深)

def 查第十六輪(t, rows, lines):
    if not 第十六輪表意:
        return []
    L = _列格(rows)
    if not L:
        return []
    R = dict(L)
    q = R.get('Q')
    if not q:
        return []
    qtxt = t['sents'][t['qn'] - 1] if 0 < t['qn'] <= len(t['sents']) else ''
    ask = next((b for _, b, *_ in lines if b.startswith('ask(')), '')
    qrel = q['relation'].strip().lower()
    seen, todo = (set(), _引用(qrel))
    while todo:
        y = todo.pop()
        if y in seen or y not in R:
            continue
        seen.add(y)
        todo += _引用(R[y]['relation'])
    問比 = _問百分比.search(re.sub('\\d+(?:\\.\\d+)?\\s*(?:%|percent\\b)', ' ', qtxt)) or 'percent' in q['what'].lower()
    if 問比 and 'div(' not in ask and ('percent' not in ask):
        if not any(('percent' in R[y]['what'].lower() or '%' in R[y]['what'] for y in seen)):
            return [{'列': 'Q', '格': 'relation', '問': 'the question asks for a percent, but Q does not divide anything. A percent is part ÷ whole × 100: add a row for the part and a row for the whole, then make Q `part S# of S#` style (S#/S#) as a percent.'}]
    m = re.fullmatch('(sum|total|diff) of (.+)', qrel)
    ids = [y for y in _引用(m.group(2)) if y in R] if m else []
    if m and m.group(1) in ('sum', 'total') and _每份問.search(qtxt):
        text = {c['id']: c['text'] for c in t['子句']}

        def 有分(y, 深=0):
            r = R[y]['relation'].lower()
            return r.startswith('split') or (深 < 5 and any((有分(z, 深 + 1) for z in _引用(r) if z in R and z != y)))
        分 = [y for y in ids if 有分(y)]
        沒分 = [y for y in ids if not 有分(y)]
        if 分 and 沒分:
            for y in 沒分:
                c = _子句of(y, text)
                if c and _分給詞.search(text[c]):
                    return [{'列': y, '格': 'relation', '問': f'''{c} says {R[y]['what']} is shared out too ("{_分給詞.search(text[c]).group(0)}"), but row {y} is the whole amount while {分[0]} is one share. Split {y} the same way before adding.'''}]
    if m and len(ids) >= 2:
        hs = [(y, _種16(y, R)) for y in ids]
        if any((h == 'money' for _, h in hs)) and any((h not in ('money', '') for _, h in hs)) and any((re.search('\\b(?:usd|dollars?|cents?)\\s+(?:each|apiece)\\b', R[y]['relation'].lower()) for y in ids)):
            別 = next((y for y, h in hs if h not in ('money', '')))
            return [{'列': 'Q', '格': 'relation', '問': f"`{m.group(0)}` mixes money with a count of {R[別]['what']} ({別}). Only money rows go in this list; use {別}'s count with `divided by` / `per` to get a price per {R[別]['what']}."}]
    if _長期間.search(qtxt) and 'mul(' not in ask:
        hit = next((c['id'] for c in t['子句'] if c['id'] != 'Q' and _重複日.search(c['text'])), None)
        if hit:
            return [{'列': 'Q', '格': 'relation', '問': f'''{hit} says it happens again and again ("{_重複日.search(next((c['text'] for c in t['子句'] if c['id'] == hit))).group(0)}"), and the question asks about the whole period, but Q never multiplies by how many times it happens.'''}]
    if q['action'] == 'takes' and qrel in ('-', '', '_'):
        tk = {_頭(d['what']) for k, d in L if k != 'Q' and d['action'] == 'takes' and (d['what'] not in ('-', '?', ''))}
        qh = {lemma_phrase(w) for w in re.findall('[a-z]+', qtxt.lower())}
        if len(tk) >= 2 and (re.search("\\b(?:not|without|except|excluding|only)\\b|n't\\b", qtxt, re.I) or len(tk & qh) == 1):
            return [{'列': 'Q', '格': 'relation', '問': f"the takes rows are different things ({', '.join(sorted(tk))}); Q must say which rows it adds: `sum of S#, S#`."}]
    return []

def 查第十四輪(t, rows):
    L = _列格(rows)
    if not L:
        return []
    R = dict(L)
    q = R.get('Q')
    數 = {x['id']: x for x in t['數字']}
    for k, d in L:
        n = d['number'].strip().upper()
        x = 數.get(n)
        if k == 'Q' or not x or d['relation'].strip() not in ('-', '', '_'):
            continue
        if (x.get('單位') == 'percent' or x.get('種') == 'percent') and 'percent' not in d['what'].lower() and ('%' not in d['what']):
            return [{'列': k, '格': 'number', '問': f"{n} ({x['值']}%) is a percent, not an amount of {d['what']}. Put the percent in a relation: `{n} percent of S#` (the row it is a percent of)."}]
    if not q:
        return []
    qw = (q['who'] or '').strip().lower()
    if qw not in ('', '-', '_', '?') and (not re.fullmatch('s\\d+\\w*', qw)) and (q['relation'].strip() not in ('-', '', '_')):
        他的 = [k for k, d in L if k != 'Q' and (d['who'] or '').strip().lower() == qw]
        if 他的:
            seen, todo = (set(), _引用(q['relation']))
            while todo:
                y = todo.pop()
                if y in seen or y not in R:
                    continue
                seen.add(y)
                todo += _引用(R[y]['relation']) + _引用(R[y]['who'])
            if seen and (not any(((R[y]['who'] or '').strip().lower() == qw for y in seen))):
                return [{'列': 'Q', '格': 'relation', '問': f"Q asks about {q['who']}, but its relation never uses {q['who']}'s row ({', '.join(他的)}). Point Q at {q['who']}'s row (e.g. relation `-` or `same as {他的[0]}`)."}]
    m = re.fullmatch('(sum|total|diff) of (.+)', q['relation'].strip().lower())
    if m and (not re.search('\\b(product|per|times|divided|part|percent)\\b', m.group(2))):
        ids = [y for y in _引用(m.group(2)) if y in R]
        種 = {_頭(R[y]['what']) for y in ids}
        qh = _頭(q['what'])
        別列 = {_頭(d['what']) for k, d in L if k != 'Q' and k not in ids}
        有接 = any((d['action'] in ('costs', 'earns') or _是速率(d) for _, d in L))
        if ids and len(種) == 1 and qh and ('' not in 種) and (qh not in 種) and (qh in 別列) and (not 有接) and (qh not in ('money', 'time')) and (next(iter(種)) not in ('money', 'time')):
            h = next(iter(種))
            if not (h.endswith(qh) or qh.endswith(h)):
                return [{'列': 'Q', '格': 'what', '問': f"Q asks for {q['what']}, but `{m.group(0)}` adds up {h}. Add a row that turns {h} into {q['what']} (e.g. `per` or `divided by`), then ask that row."}]
    return []

def 後驗第十四輪(t, rows, compiled, lines, value):
    qtxt = t['sents'][t['qn'] - 1] if 0 < t['qn'] <= len(t['sents']) else ''
    if not (_最大詞.search(qtxt) and _最小詞.search(qtxt)):
        return None
    R = dict(_列格(rows))
    q = R.get('Q')
    m = re.fullmatch('diff of (s\\d+[a-z]?\\w*)[, ]+(s\\d+[a-z]?\\w*)', (q or {}).get('relation', '').strip().lower())
    if not m:
        return None
    a, b = (m.group(1).capitalize(), m.group(2).capitalize())
    if a not in R or b not in R:
        return None
    h = _種(a, R)
    cands = [k for k in R if k != 'Q' and _種(k, R) == h and (k in compiled.refs)]
    if len(cands) < 3:
        return None
    base = [ln for ln in lines if not ln[1].startswith('ask(')]
    零 = f"mul(0, add({', '.join((compiled.refs[k].expr for k in cands))}))"
    vals = {}
    for k in cands:
        try:
            e = M().評(t['sents'], base + [(t['qn'], f'ask(add({compiled.refs[k].expr}, {零})).')])
        except Exception:
            return None
        v = _數(e.get('value')) if e.get('status') == 'ok' else None
        if v is None:
            return None
        vals[k] = v
    if a not in vals or b not in vals:
        return None
    hi, lo = (max(vals[a], vals[b]), min(vals[a], vals[b]))
    if max(vals.values()) > hi or min(vals.values()) < lo:
        return f"第十四輪：問最大和最小之差，但選的 {a}、{b} 不是最大／最小（{', '.join((f'{k}={v}' for k, v in vals.items()))}）"
    return None

def 泛稱時間(t, rows, lines, value):
    R = dict(_列格(rows))
    q = R.get('Q')
    qtxt = t['sents'][t['qn'] - 1] if 0 < t['qn'] <= len(t['sents']) else ''
    if not q or lemma_phrase(q['what']) not in ('time', 'total time', 'amount of time') or _時間詞.search(qtxt):
        return value
    ask = next((b for _, b in lines if b.startswith('ask(')), '')
    cv = re.findall(', (second|minute|hour|day|week|month|year), (second|minute|hour|day|week|month|year)\\)', ask)
    if not cv:
        return value
    best = cv[0][1]
    if str(MOD) not in sys.path:
        sys.path.insert(0, str(MOD))
    from 分層 import 常識工具 as CT
    率 = Fraction(1)
    for a, _ in cv:
        try:
            r = _數(CT.換算表(a, best))
        except Exception:
            r = None
        if r is not None and r > 率:
            率 = r
    v = _數(value)
    if 率 == 1 or v is None:
        return value
    w = v / 率
    return str(w.numerator) if w.denominator == 1 else None

def 查第四輪(t, rows):
    return (查總量(t, rows) if 問總量守門 else []) + (重用數退回(t, rows) if 第四輪選單 else [])
_係數式 = re.compile('\\s*(?:part (N\\d+) of|(N\\d+) times|(N\\d+) (?:more|less|fewer) than|(N\\d+) percent of)\\b', re.I)

def _係數雙填(t, rows):
    ctx = {x['id']: x.get('上下文') or '' for x in t['數字']}
    out = []
    for r in rows:
        c = list(r['cells']) + ['-'] * (6 - len(r['cells']))
        n, m = (c[2].strip().upper(), _係數式.match(c[5]))
        if r['id'] != 'Q' and m and re.fullmatch('N\\d+', n) and (next((g for g in m.groups() if g)).upper() == n) and (not re.search('\\]\\s+an?\\b', ctx.get(n, ''))):
            c[2] = '?'
            r = dict(r, cells=c)
        out.append(r)
    return out

class Compiler:

    def __init__(self, t, rows, 分名=None):
        if 第十三輪係數雙填:
            rows = _係數雙填(t, rows)
        self.t, self.rows = (t, rows)
        self.分名 = 分名 or {}
        self.簽 = {}
        self.N = {x['id']: x for x in t['數字']}
        for x in t['數字']:
            for al in x.get('別名', []):
                self.N.setdefault(al, x)
        self.R = {}
        self.order = []
        self.errors = []
        self.lines = []
        self.refs = {}
        self.busy = set()
        self.states = set()
        self.locked = {c['id']: c['鎖'] for c in t['子句']}
        self.clause_ids = {c['id'] for c in t['子句']}
        self.q_unknown = None

    def _noid(self, rid):
        valid = sorted(self.clause_ids, key=lambda s: (int(re.match('S(\\d+)', s).group(1)), s)) + ['Q']
        ex = (valid[-2] if len(valid) > 1 else 'S1') + 'x'
        return f"{rid} does not exist; valid rows: {', '.join(valid)} (or add a helper row {ex})"

    def _row(self, r):
        cells = list(r['cells']) + ['-'] * 6
        rid = r['id']
        if rid != 'Q' and (not self._known_id(rid)):
            raise 編譯錯(rid, 'id', self._noid(rid))
        keys = ('who', 'action', 'number', 'what', 'when', 'relation')
        row = {k: cells[i] or '-' for i, k in enumerate(keys)}
        for k, v in (self.locked.get(rid) or {}).items():
            row[k] = v
        row['id'] = rid
        row['句'] = self.t['qn'] if rid.startswith('Q') else int(re.match('S(\\d+)', rid).group(1))
        a = row['action'].lower().strip()
        a = ACT_ALIAS.get(a, a)
        if a not in ACTIONS and 動作正規化開:
            a = 動作正規化(a, row)
        if a not in ACTIONS:
            raise 編譯錯(rid, 'action', f"action '{row['action']}' is not in the menu ({', '.join(ACTIONS)})")
        row['action'] = a
        return row

    def _known_id(self, rid):
        if re.fullmatch('Q[a-z]\\w*', rid):
            return True
        if rid in self.clause_ids:
            return True
        m = re.match('(S\\d+)', rid)
        return bool(m) and any((c == m.group(1) or re.match(re.escape(m.group(1)) + '[a-z]', c) for c in self.clause_ids))

    def num(self, rid, cell, v):
        v = v.strip()
        if not re.fullmatch('N\\d+', v):
            raise 編譯錯(rid, cell, f"'{v}' is not a number id; use one of {', '.join(self.N) or '-'} (write ? if unknown)")
        if v not in self.N:
            raise 編譯錯(rid, cell, f'{v} is not in the number table')
        return self.N[v]

    def who(self, row, depth=0):
        w = row['who'].strip()
        if re.fullmatch('S\\d+[a-z]?\\w*|Q[a-z]\\w*', w):
            if w not in self.R or depth > 5:
                raise 編譯錯(row['id'], 'who', f'who points to {w}, which is not a filled row')
            return self.who(self.R[w], depth + 1)
        w = lemma_phrase(w) if w.lower() not in self.t['候選']['who'] else w.lower()
        if w in PRON:
            raise 編譯錯(row['id'], 'who', f"who is a pronoun '{w}'; write the name, or the S-id of the row it refers to")
        return w or '-'

    def item(self, row):
        w = lemma_phrase(row['what'])
        if w in ('', '-', '?'):
            raise 編譯錯(row['id'], 'what', 'what is empty; write the thing or unit counted')
        if w in ('dollar', 'money'):
            w = 'usd'
        return w

    def when(self, row):
        w = row['when'].strip().lower()
        return w if w in ('start', 'now') else None

    def ref(self, sid, by):
        sid = sid.strip()
        if sid not in self.R:
            raise 編譯錯(by, 'relation', f'{sid} is not a filled row' if self._known_id(sid) else self._noid(sid))
        if sid not in self.refs:
            if sid in self.busy:
                raise 編譯錯(by, 'relation', f'{sid} refers back to itself')
            self.comp(self.R[sid])
        x = self.refs[sid]
        if 第五輪退回 and x.kind == 'have' and (by != sid):
            x = self._釘起點(sid, x)
        if 跨句錨定 and x.kind == 'lit' and (by in self.R) and (self.R[by]['句'] != self.R[sid]['句']):
            x = self._錨定(sid, x)
        elif 第九輪錨定 and x.kind == 'lit' and (by != sid):
            x = self._錨定(sid, x)
        return x

    def _釘起點(self, sid, x):
        m = re.fullmatch('have\\(([^,]+), ([^,]+), \\?\\)', x.expr)
        if not m or self.when(self.R[sid]) is not None:
            return x
        W, I = (m.group(1), m.group(2))
        body0 = next((b for _, b, r in self.lines if r == sid and re.fullmatch(f'have\\({re.escape(W)}, {re.escape(I)}, [^,()]+\\)\\.', b)), None)
        if body0 is None:
            return x
        chg = any((r != sid and re.match(f'(change|cost|transfer)\\({re.escape(W)}, ', b) for _, b, r in self.lines)) or any((k != sid and self.R[k]['action'] in ('gets', 'earns', 'loses', 'spends', 'sells', 'gives') and (self.R[k]['who'].strip().lower() == W) for k in self.order))
        if not chg:
            return x
        for i, (sn, b, r) in enumerate(self.lines):
            if b == body0 and r == sid:
                self.lines[i] = (sn, b[:-2] + ', start).', r)
                break
        y = Ref(f'have({W}, {I}, ?, start)', x.unit, 'have', W, I, sid)
        self.refs[sid] = y
        return y

    def _錨定(self, sid, x):
        m = re.fullmatch('quantity\\(([^,]+), (.+), "([^"]+)"\\)', x.expr)
        if not m:
            return x
        v, item, lab = (m.group(1), m.group(2), m.group(3))
        acc = f'have({lab}, {item}, ?)'
        for i, (sn, body, rid) in enumerate(self.lines):
            if rid != sid:
                continue
            nb = re.sub(f', -{re.escape(v)}\\)\\.$', f', neg({acc})).', body)
            nb = re.sub(f'^(change\\([^,]+, [^,]+), {re.escape(v)}\\)\\.$', f'\\1, {acc}).', nb)
            if 第九輪錨定:
                nb = re.sub(f'^(transfer\\([^,]+, [^,]+, [^,]+), {re.escape(v)}\\)\\.$', f'\\1, {acc}).', nb)
            self.lines[i:i + 1] = [(sn, f'equation({acc}, {v}).', rid), (sn, nb, rid)]
            break
        else:
            return x
        y = Ref(acc, x.unit, 'have', lab, item, sid)
        self.refs[sid] = y
        return y

    def _同帳列(self, W, I, rid, 起帳=False):
        錢 = ('usd', 'cent')
        for k in self.order:
            if k == rid or k == 'Q':
                continue
            r = self.R[k]
            try:
                w, i = (self.who(r), self.item(r))
            except 編譯錯:
                continue
            同物 = i == I or (I in 錢 and i in 錢)
            if not 同物:
                continue
            if 起帳:
                if w == W and r['action'] in ('has', 'gets', 'earns'):
                    return True
                continue
            if w == W and r['action'] in ('gets', 'earns', 'loses', 'spends', 'sells', 'gives') and (self.when(r) != 'start'):
                return True
            if re.search(f'\\bgiven to {re.escape(W)}\\b', r['relation'].lower()):
                return True
        return False

    def price_of(self, item):
        for rid in self.order:
            r = self.R[rid]
            if r['action'] == 'costs' and rid in self.refs and (self.refs[rid].kind == 'price') and (self.refs[rid].item == item):
                return self.refs[rid]
        for rid in self.order:
            r = self.R[rid]
            if r['action'] == 'costs':
                try:
                    x = self.ref(rid, rid)
                except 編譯錯:
                    continue
                if x.kind == 'price' and x.item == item:
                    return x
        if 第十輪分名 and item and (' ' not in item):
            ps = [self.refs[rid] for rid in self.order if self.R[rid]['action'] == 'costs' and rid in self.refs and (self.refs[rid].kind == 'price') and ((self.refs[rid].item or '').split(' ')[-1] == item)]
            if len(ps) == 1:
                return ps[0]
        return None

    def rates(self):
        out = []
        for rid in self.order:
            r = self.R[rid]
            if 'per' in r['relation'] or r['action'] in ('costs', 'earns'):
                try:
                    x = self.ref(rid, rid)
                except 編譯錯:
                    continue
                if x.kind in ('rate', 'price'):
                    out.append(x)
        return out

    def like(self, x, target, by):
        try:
            return self.coerce(x, target, by)
        except 編譯錯:
            if x.unit[0] == 'cnt' and _unit_t(target)[0] == 'cnt':
                return _wn(Ref(x.expr, _unit_t(target), 'expr', x.who, target, x.row), x.nums)
            if _unit_t(target)[0] == 'cnt' and x.unit[0] in GROUPS and (not self.price_of(target)):
                return x
            if x.unit[0] == 'cnt' and _unit_t(target)[0] in GROUPS and (not self.price_of(x.unit[1])):
                return _wn(Ref(x.expr, _unit_t(target), 'expr', x.who, target, x.row), x.nums)
            if _unit_t(target)[0] == 'cnt' and x.unit[0] == 'per' and (x.kind == 'price') and (x.unit[1][0] in GROUPS):
                return _wn(Ref(x.expr, x.unit[1], 'expr', x.who, x.item, x.row), x.nums)
            raise

    def coerce(self, x, target, by, depth=0):
        tu = _unit_t(target)
        u = x.unit
        if u == tu or target in ('-', '?'):
            return x
        if depth > 5:
            raise 編譯錯(by, 'what', f'cannot turn {_ushow(u)} into {target}')
        if u[0] == 'per' and u[1][0] == tu[0] and (tu[0] in GROUPS) and (x.kind == 'price'):
            return self.coerce(Ref(x.expr, u[1], 'expr', x.who, x.item, x.row), target, by, depth + 1)
        if u[0] == 'cnt' and tu[0] == 'cnt' and u[1].endswith(' ' + target):
            return Ref(x.expr, tu, x.kind, x.who, x.item, x.row)
        if u[0] == tu[0] and u[0] != 'cnt' and (u[0] != 'per'):
            return Ref(f'convert({x.expr}, {u[1]}, {target})', tu, 'expr')
        if u[0] == 'cnt' and tu[0] == 'money':
            p = self.price_of(u[1])
            if p:
                y = Ref(f'mul({x.expr}, {p.expr})', p.unit[1], 'expr')
                return self.coerce(y, target, by, depth + 1)
        if u[0] == 'money' and tu[0] == 'cnt':
            p = self.price_of(target)
            if p:
                m = self.coerce(x, p.unit[1][1], by, depth + 1)
                return Ref(f'div({m.expr}, {p.expr})', tu, 'expr')
        for rt in self.rates():
            num, den = (rt.unit[1], rt.unit[2])
            den_t = _unit_t(den)
            if den == u[1] or (den_t[0] == u[0] and u[0] in GROUPS):
                base = x if den == u[1] else Ref(f'convert({x.expr}, {u[1]}, {den})', den_t, 'expr')
                y = Ref(f'mul({base.expr}, {rt.expr})', num, 'expr')
                if num == tu or (num[0] == tu[0] and num[0] in GROUPS):
                    return self.coerce(y, target, by, depth + 1)
                try:
                    return self.coerce(y, target, by, depth + 1)
                except 編譯錯:
                    continue
        raise 編譯錯(by, 'what', f'the rows give {_ushow(u)} but this row asks for {target}; no price or rate row links them')

    def frac(self, rid, spec):
        spec = spec.strip()
        m = re.fullmatch('(N\\d+)\\s*/\\s*(N\\d+)', spec)
        if m:
            a, b = (self.num(rid, 'relation', m.group(1)), self.num(rid, 'relation', m.group(2)))
            return (f"div({a['值']}, {b['值']})", [a, b])
        a = self.num(rid, 'relation', spec)
        if a['種'] == 'percent':
            return (f"{a['值']}/100", [a])
        if a['種'] in ('fraction',) or '/' in a['值']:
            return (_fmt_frac(a['值']), [a])
        raise 編譯錯(rid, 'relation', f"{spec} = {a['值']} is not a fraction or percent; use part N#/N# of S#")

    def emit(self, row, body, nums=()):
        sn = row['句']
        srcs = {x['句'] for x in nums}
        if len(srcs) == 1:
            sn = srcs.pop()
        self.lines.append((sn, body, row['id']))

    def comp(self, row):
        rid = row['id']
        if rid in self.refs:
            return self.refs[rid]
        self.busy.add(rid)
        try:
            x = self._comp(row)
        finally:
            self.busy.discard(rid)
        self.refs[rid] = x
        return x

    def _comp(self, row):
        rid, act, rel = (row['id'], row['action'], row['relation'].strip())
        relL = re.sub('\\s+', ' ', rel.lower())
        if 關係正規化開:
            relL = re.sub('\\b(n\\d+)\\s*(?:percent|%) of\\b', 'part \\1 of', relL)
        W = self.who(row)
        Wt = '-' if W in ('-', '') else W
        numcell = row['number'].strip()
        n = None if numcell in ('?', '-', '') else self.num(rid, 'number', numcell)
        if 第四輪選單 and act == 'takes' and (n is not None) and (rid != 'Q') and (group_of(lemma_phrase(n['單位'] or '')) != 'time'):
            act = row['action'] = 'has'
        if rid == 'Q':
            return self._ask(row, W, relL)
        I = self.item(row)
        T = self.when(row)
        if 第三輪選單 and relL in ('per unit', 'per units'):
            raise 編譯錯(rid, 'relation', 'UNIT in `per UNIT` is a placeholder; write the real unit, e.g. `per hour`, `per box`')
        m = re.fullmatch('per ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*)|[a-z][a-z ]*)', relL)
        if act == 'costs' or (m and n is not None):
            if n is None:
                raise 編譯錯(rid, 'number', 'a cost or per-row needs its number (N#)')
            den = I
            if m:
                d = m.group(1)
                den = self.item(self.R[d.capitalize()]) if re.fullmatch('s\\d+\\w*', d) and d.capitalize() in self.R else lemma_phrase(d)
            nu = lemma_phrase(n['單位'] or '')
            if act in ('costs',) or nu in ('usd', 'cent'):
                if nu not in ('usd', 'cent'):
                    nu = 'usd'
                if act == 'costs' and den == I:
                    pass
                elif act == 'costs':
                    I = den
                if nu == 'usd' and act == 'costs':
                    self.emit(row, f"price({I}, {n['值']}, {den}).", [n])
                    return Ref(f'price({I}, ?, {den})', ('per', ('money', 'usd'), den), 'price', item=I, row=rid)
                own = Wt if act != 'costs' else '-'
                self.簽[rid] = ('rate', own, nu, den, Wt)
                own = self.分名.get(rid, own)
                self.emit(row, f"rate({own}, {nu}, {n['值']}, {den}).", [n])
                return Ref(f'rate({own}, {nu}, ?, {den})', ('per', ('money', nu), den), 'price' if act == 'costs' else 'rate', item=den, row=rid)
            num_u = I
            own = '-' if Wt == den or Wt in self.t['候選']['things'] or Wt == '-' else Wt
            self.簽[rid] = ('rate', own, num_u.split(' ')[-1], den, Wt)
            own = self.分名.get(rid, own)
            self.emit(row, f"rate({own}, {num_u}, {n['值']}, {den}).", [n])
            return Ref(f'rate({own}, {num_u}, ?, {den})', ('per', _unit_t(num_u), den), 'rate', item=num_u, row=rid)
        if act == 'takes':
            if n is None and relL in ('-', ''):
                raise 編譯錯(rid, 'number', 'a takes-row needs its number (N#)')
            if n is not None:
                u = lemma_phrase(n['單位'] or '')
                if group_of(u) != 'time':
                    raise 編譯錯(rid, 'number', f"{n['id']} is {n['值']} {u or ''}, not a time length")
                self.簽[rid] = ('duration', Wt, I.split(' ')[-1], u, Wt)
                Wt = self.分名.get(rid, Wt)
                self.emit(row, f"duration({Wt}, {I}, {n['值']}, {u}).", [n])
                return Ref(f'duration({Wt}, {I}, ?, {u})', ('time', u), 'duration', Wt, I, rid)
        if relL not in ('-', ''):
            x = self._rel(row, W, Wt, I, T, n, relL)
            if x.kind != 'expr':
                return x
            first = (Wt, I) not in self.states
            if 第三輪選單 and re.fullmatch(f'have\\({re.escape(Wt)}, {re.escape(I)}, \\?(?:, \\w+)?\\)', x.expr) and (not x.nums):
                return x
            if 第十輪分帳 and act == 'spends' and (I in ('usd', 'cent')) and (not self._同帳列(Wt, I, rid, 起帳=True)):
                if 第十三輪花費錨定 and x.nums and (len({k['句'] for k in x.nums}) == 1):
                    lab = rid.lower()
                    self.emit(row, f'equation(have({lab}, {I}, ?), {x.expr}).', x.nums)
                    return Ref(f'have({lab}, {I}, ?)', _unit_t(I), 'have', lab, I, rid)
                return x
            if act in ('gets', 'earns', 'loses', 'spends', 'sells', 'gives') and (not relL.startswith('given to')) and (Wt != '-') and (not (first and act in ('gets', 'earns', 'sells'))):
                if x.nums:
                    lab = rid.lower()
                    self.emit(row, f'equation(have({lab}, {I}, ?), {x.expr}).', x.nums)
                    x = Ref(f'have({lab}, {I}, ?)', _unit_t(I), 'have', lab, I, rid)
                self.emit(row, f'change({Wt}, {I}, ' + (x.expr if act in ('gets', 'earns') else f'neg({x.expr})') + ').', x.nums)
                return x
            if act in ('has', 'gets', 'earns', 'sells') and x.nums:
                own = Wt if Wt != '-' else rid.lower()
                if (own, I) in self.states:
                    own = rid.lower()
                if (own, I) not in self.states:
                    self.states.add((own, I))
                    self.emit(row, f'equation(have({own}, {I}, ?), {x.expr}).', x.nums)
                    return Ref(f'have({own}, {I}, ?)', _unit_t(I), 'have', own, I, rid)
            if 跨句錨定 and act == 'takes' and x.nums:
                mu = re.search('duration\\([^()]*?, (\\w+)\\)', x.expr)
                tu = x.unit[1] if x.unit[0] == 'time' else mu.group(1) if mu else None
                if tu:
                    lab = rid.lower()
                    self.emit(row, f'equation(have({lab}, {tu}, ?), {x.expr}).', x.nums)
                    return Ref(f'have({lab}, {tu}, ?)', ('time', tu), 'have', lab, tu, rid)
            if 第九輪式帳 and x.nums and (len({k['句'] for k in x.nums}) == 1) and x.unit and (x.unit[0] != 'per'):
                lab = rid.lower()
                if (lab, I) not in self.states:
                    self.states.add((lab, I))
                    self.emit(row, f'equation(have({lab}, {I}, ?), {x.expr}).', x.nums)
                    return Ref(f'have({lab}, {I}, ?)', _unit_t(I), 'have', lab, I, rid)
            return x
        if n is None:
            raise 編譯錯(rid, 'number', 'number is ? but relation is empty; say how it comes from other rows')
        v = n['值']
        if 第三輪選單 and act == 'has' and ((Wt, I) in self.states) and (T != 'now'):
            lab = rid.lower()
            self.states.add((lab, I))
            self.emit(row, f'equation(have({lab}, {I}, ?), {v}).', [n])
            return Ref(f'have({lab}, {I}, ?)', _unit_t(I), 'have', lab, I, rid)
        if 第十輪分帳 and act == 'has' and ((Wt, I) in self.states) and (T == 'now') and (not self._同帳列(Wt, I, rid)):
            lab = rid.lower()
            self.states.add((lab, I))
            self.emit(row, f'equation(have({lab}, {I}, ?), {v}).', [n])
            return Ref(f'have({lab}, {I}, ?)', _unit_t(I), 'have', lab, I, rid)
        if act == 'has' or (act in ('gets', 'earns') and (Wt, I) not in self.states) or (act == 'sells' and (Wt, I) not in self.states):
            self.states.add((Wt, I))
            self.emit(row, f'have({Wt}, {I}, {v}' + (f', {T}' if T else '') + ').', [n])
            return Ref(f'have({Wt}, {I}, ?' + (f', {T}' if T == 'start' else '') + ')', _unit_t(I), 'have', Wt, I, rid)
        if act in ('gets', 'earns'):
            self.emit(row, f'change({Wt}, {I}, {v}).', [n])
            return Ref(_lit(v, I, rid), _unit_t(I), 'lit', Wt, I, rid)
        if act in ('loses', 'sells') or (act == 'gives' and 'given to' not in relL):
            self.emit(row, f'change({Wt}, {I}, -{v}).', [n])
            return Ref(_lit(v, I, rid), _unit_t(I), 'lit', Wt, I, rid)
        if act == 'spends':
            if I in ('usd', 'cent'):
                self.emit(row, f'change({Wt}, usd, -{v}).', [n])
                return Ref(_lit(v, 'usd', rid), ('money', 'usd'), 'lit', Wt, 'usd', rid)
            self.emit(row, f'cost({Wt}, {I}, {v}).', [n])
            return Ref(f'cost({Wt}, {I}, ?)', ('money', 'usd'), 'cost', Wt, I, rid)
        if act == 'needs':
            self.emit(row, f'goal({Wt}, {I}, {v}).', [n])
            return Ref(f'goal({Wt}, {I}, ?)', _unit_t(I), 'goal', Wt, I, rid)
        raise 編譯錯(rid, 'action', f'action {act} with these cells is not supported')

    def _同單位(self, refs):
        us = [r.unit for r in refs]
        if not 第十一輪換單位 or len(refs) < 2 or any((u[0] not in GROUPS for u in us)) or (len({u[0] for u in us}) > 1) or (len({u[1] for u in us}) < 2):
            return ([r.expr for r in refs], None)
        if str(MOD) not in sys.path:
            sys.path.insert(0, str(MOD))
        from 分層 import 常識工具 as CT
        names = list(dict.fromkeys((u[1] for u in us)))
        best = None
        for b in names:
            try:
                if all((a == b or (CT.換算表(a, b) is not None and float(CT.換算表(a, b)) >= 1) for a in names)):
                    best = b
                    break
            except Exception:
                continue
        if best is None:
            return ([r.expr for r in refs], None)
        return ([r.expr if r.unit[1] == best else f'convert({r.expr}, {r.unit[1]}, {best})' for r in refs], (us[0][0], best))

    def _價格吸收(self, refs, I):
        if not 第十四輪價格吸收 or _unit_t(I)[0] != 'money':
            return refs
        物 = {r.unit[1] for r in refs if r.unit[0] == 'cnt'}
        out = []
        for r in refs:
            p = self.price_of(r.item) if r.kind == 'price' and r.item in 物 else None
            if p is not None and p.expr == r.expr:
                continue
            out.append(r)
        return out or refs

    def _清單重複帳(self, refs, rid):
        if not 第十五輪清單重複帳:
            return refs
        out = []
        for r in refs:
            m = re.fullmatch('have\\(([^,]+), ([^,]+), \\?\\)', r.expr) if r.kind == 'have' else None
            if m:
                W, I = (m.group(1), m.group(2))
                進帳 = [y.row for y in refs if y is not r and y.row != r.row and any((rr == y.row and re.match(f'(?:change|cost)\\({re.escape(W)}, {re.escape(I)}, ', b) for _, b, rr in self.lines))]
                if 進帳:
                    pat = f'have\\({re.escape(W)}, {re.escape(I)}, [^,()]+(?:, start)?\\)\\.'
                    i0 = next((i for i, (_, b, rr) in enumerate(self.lines) if rr == r.row and re.fullmatch(pat, b)), None)
                    if i0 is None:
                        raise 編譯錯(rid, 'relation', f"{r.row} is {W}'s total after {', '.join(進帳)} were added to it, so listing {', '.join(進帳)} again counts them twice; list each amount once")
                    sn, b, rr = self.lines[i0]
                    if not b.endswith(', start).'):
                        self.lines[i0] = (sn, b[:-2] + ', start).', rr)
                    r = Ref(f'have({W}, {I}, ?, start)', r.unit, 'have', W, I, r.row)
            out.append(r)
        return out

    def _list(self, rid, s):
        out = []
        for x in [x.strip().lower() for x in re.split('[,\\s]+|\\band\\b', s) if x.strip()]:
            m = re.fullmatch('s(\\d+)[a-z]?\\.\\.s(\\d+)[a-z]?', x)
            if m:
                a, b = (int(m.group(1)), int(m.group(2)))
                out += [k for k in self.order if k.startswith('S') and a <= int(re.match('S(\\d+)', k).group(1)) <= b and (k != rid)]
                continue
            if not re.fullmatch('(?:s\\d+[a-z]?\\w*|q[a-z]\\w*)', x):
                raise 編譯錯(rid, 'relation', f"'{x}' in the list is not a row id")
            out.append(x.capitalize())
        if not out:
            raise 編譯錯(rid, 'relation', 'the list of rows is empty')
        return out

    def _屬於(self, row, I, n, sid):
        rid = row['id']
        if n is None:
            raise 編譯錯(rid, 'number', "`belongs to S#` needs this row's own count in number (N#)")
        if sid not in self.R:
            raise 編譯錯(rid, 'relation', f'{sid} is not a filled row' if self._known_id(sid) else self._noid(sid))
        母 = self.item(self.R[sid])
        if 母 == I:
            raise 編譯錯(rid, 'relation', f'this row and {sid} count the same thing ({I}); `belongs to` is for a smaller group')
        if str(MOD) not in sys.path:
            sys.path.insert(0, str(MOD))
        from 常識 import 集合
        r = 集合.屬於(I, 母)
        if r.get('值') != 1:
            why = 'does not belong to' if r.get('值') == 0 else 'cannot be confirmed to belong to'
            raise 編譯錯(rid, 'relation', f"'{I}' {why} '{母}' ({_ascii(r.get('句'))}); check the row or the S# it points to")
        self.ref(sid, rid)
        lab = rid.lower()
        self.states.add((lab, 母))
        self.emit(row, f"equation(have({lab}, {母}, ?), {n['值']}).", [n])
        return Ref(f'have({lab}, {母}, ?)', _unit_t(母), 'have', lab, 母, rid)

    def _rel(self, row, W, Wt, I, T, n, relL):
        rid, act = (row['id'], row['action'])
        nums = [n] if n else []
        if 集合屬於選單:
            m = re.fullmatch('(?:belongs?|belonging) to ((?:s\\d+[a-z]?\\w*))', relL)
            if m:
                return self._屬於(row, I, n, m.group(1).capitalize())
        if 第四輪選單:
            x = self._rel4(row, W, Wt, I, T, n, relL)
            if x is not None:
                return x
        if 第三輪選單:
            x = self._rel3(row, W, Wt, I, T, n, relL)
            if x is not None:
                return x
        if 第七輪選單 and re.fullmatch('(?:sum|total|diff|product) of .+ (?:less|fewer|more) than .+', relL):
            return self._rel7(row, W, Wt, I, T, n, relL)
        m = re.fullmatch('(n\\d+) (more|less|fewer) than (?:(n\\d+) times|part (.+?) of) ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            c = self.num(rid, 'relation', m.group(1).upper())
            if c['種'] == 'percent':
                raise 編譯錯(rid, 'relation', f'{m.group(1).upper()} is a percent; use `N# more than S#` with a helper row instead')
            bb = self.like(self.ref(m.group(5).capitalize(), rid), I, rid)
            if m.group(3):
                k = self.num(rid, 'relation', m.group(3).upper())
                kv = f"{k['值']}/100" if k['種'] == 'percent' else _fmt_frac(k['值'])
                base, used = (f'mul({kv}, {bb.expr})', [k])
            else:
                f, used = self.frac(rid, m.group(4).upper())
                base = f'mul({f}, {bb.expr})'
            op = 'add' if m.group(2) == 'more' else 'sub'
            return _wn(Ref(f"{op}({base}, {c['值']})", _unit_t(I), 'expr', Wt, I, rid), used + [c])
        m = re.fullmatch('(n\\d+) times ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            k = self.num(rid, 'relation', m.group(1).upper())
            if 第七輪選單 and (act == 'takes' or _unit_t(I)[0] == 'time') and re.search('\\b(speed|fast|faster|slow|slower|rate)\\b', (k.get('單位') or '') + ' ' + (k.get('上下文') or ''), re.I):
                raise 編譯錯(rid, 'relation', f"{m.group(1).upper()} multiplies a SPEED; at {k['值']} times the speed the time is {m.group(2).upper()} split among {m.group(1).upper()}, not {m.group(1).upper()} times it")
            b = self.ref(m.group(2).capitalize(), rid)
            kv = f"{k['值']}/100" if k['種'] == 'percent' else _fmt_frac(k['值'])
            if b.kind == 'have' and b.item == I and (b.who != Wt) and (Wt != '-') and (not (第十輪分帳 and (Wt, I) in self.states)):
                self.states.add((Wt, I))
                self.emit(row, f'times({Wt}, {b.who}, {I}, {kv}).', [k])
                return Ref(f'have({Wt}, {I}, ?)', _unit_t(I), 'have', Wt, I, rid)
            bb = self.like(b, I, rid)
            u2 = bb.unit if 第十一輪換單位 and _unit_t(I)[0] == 'cnt' and (bb.unit[0] in GROUPS) else _unit_t(I)
            return _wn(Ref(f'mul({kv}, {bb.expr})', u2, 'expr', Wt, I, rid), [k])
        m = re.fullmatch('(n\\d+) (more|less|fewer) than ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            k = self.num(rid, 'relation', m.group(1).upper())
            b = self.ref(m.group(3).capitalize(), rid)
            sign = '' if m.group(2) == 'more' else '-'
            if k['種'] == 'percent':
                bb = self.like(b, I, rid)
                op = 'add' if sign == '' else 'sub'
                return _wn(Ref(f"{op}({bb.expr}, mul({k['值']}/100, {bb.expr}))", _unit_t(I), 'expr', Wt, I, rid), [k])
            if b.kind == 'have' and b.item == I and (b.who != Wt) and (Wt != '-') and (not (第十輪分帳 and (Wt, I) in self.states)):
                self.states.add((Wt, I))
                self.emit(row, f"differ({Wt}, {b.who}, {I}, {sign}{k['值']}).", [k])
                return Ref(f'have({Wt}, {I}, ?)', _unit_t(I), 'have', Wt, I, rid)
            bb = self.like(b, I, rid)
            op = 'add' if sign == '' else 'sub'
            return _wn(Ref(f"{op}({bb.expr}, {k['值']})", _unit_t(I), 'expr', Wt, I, rid), [k])
        m = re.fullmatch('same as ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            b = self.ref(m.group(1).capitalize(), rid)
            return self._fact_from(row, Wt, I, T, self.like(b, I, rid))
        m = re.fullmatch('part (.+?) of ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            f, fn = self.frac(rid, m.group(1).upper())
            b = self.ref(m.group(2).capitalize(), rid)
            if act in ('loses', 'spends') and b.who == Wt and (b.kind == 'have') and (not 部分花費走帳):
                self.emit(row, f'change({Wt}, {b.item}, neg(share(now, ?, {f}))).', fn)
                return Ref(f'mul({f}, {b.expr})', b.unit, 'expr', Wt, b.item, rid)
            if act == 'gives':
                raise 編譯錯(rid, 'relation', "for giving part of something write: part N# of S# in relation is not enough; put 'given to WHO' and use a separate row for the part")
            bb = self.like(b, I, rid)
            return _wn(Ref(f'mul({f}, {bb.expr})', _unit_t(I), 'expr', Wt, I, rid), fn)
        m = re.fullmatch('(sum|total|product) of (.+)', relL)
        if m:
            ids = self._list(rid, m.group(2))
            refs = self._清單重複帳([self.ref(x, rid) for x in ids], rid)
            if m.group(1) == 'product':
                e, u = (refs[0].expr, refs[0].unit)
                for y in refs[1:]:
                    e = f'mul({e}, {y.expr})'
                x = Ref(e, _unit_t(I), 'expr', Wt, I, rid)
                return x
            if all((r.kind == 'have' and r.item == I and (not 第十五輪清單重複帳 or r.expr == f'have({r.who}, {I}, ?)') for r in refs)) and len({r.who for r in refs}) == len(refs) and (Wt != '-') and (Wt not in {r.who for r in refs}) and (rid != 'Q'):
                self.states.add((Wt, I))
                self.emit(row, f"partof({Wt}, [{', '.join((r.who for r in refs))}], {I}).")
                return Ref(f'have({Wt}, {I}, ?)', _unit_t(I), 'have', Wt, I, rid)
            refs = self._價格吸收(refs, I)
            cs, u2 = self._同單位([self.like(r, I, rid) for r in refs])
            e = cs[0] if len(cs) == 1 else f"add({', '.join(cs)})"
            return Ref(e, u2 or _unit_t(I), 'expr', Wt, I, rid)
        if 第五輪選單:
            m = re.fullmatch('diff of ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))[, ]+(?:(?:sum|total) of )?(.+)', relL)
            if m and (len(self._list(rid, m.group(2))) > 1 or re.search('\\b(?:sum|total) of\\b', relL)):
                if 第十五輪清單重複帳:
                    a0, *b0 = self._清單重複帳([self.ref(m.group(1).capitalize(), rid)] + [self.ref(x, rid) for x in self._list(rid, m.group(2))], rid)
                    a = self.like(a0, I, rid)
                else:
                    a = self.like(self.ref(m.group(1).capitalize(), rid), I, rid)
                    b0 = [self.ref(x, rid) for x in self._list(rid, m.group(2))]
                bs = [self.like(y, I, rid) for y in self._價格吸收(b0, I)]
                cs, u2 = self._同單位([a] + bs)
                e = cs[1] if len(cs) == 2 else f"add({', '.join(cs[1:])})"
                return Ref(f'sub({cs[0]}, {e})', u2 or _unit_t(I), 'expr', Wt, I, rid)
        m = re.fullmatch('diff of ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))[, ]+((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            a = self.like(self.ref(m.group(1).capitalize(), rid), I, rid)
            b = self.like(self.ref(m.group(2).capitalize(), rid), I, rid)
            cs, u2 = self._同單位([a, b])
            return Ref(f'sub({cs[0]}, {cs[1]})', u2 or _unit_t(I), 'expr', Wt, I, rid)
        m = re.fullmatch('left of ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*)) after (.+)', relL)
        if m:
            a = self.like(self.ref(m.group(1).capitalize(), rid), I, rid)
            if 第三輪選單:
                base_who = self.who(self.R[m.group(1).capitalize()]) if m.group(1).capitalize() in self.R else None
                for sx in self._list(rid, m.group(2)):
                    r2 = self.R.get(sx)
                    g2 = re.fullmatch('given to (.+)', (r2 or {}).get('relation', '').strip().lower())
                    if r2 and r2['action'] == 'gives' and g2 and base_who and (lemma_phrase(g2.group(1)) == base_who):
                        raise 編譯錯(rid, 'relation', f'{sx} is given TO {base_who}, so it adds to {base_who}; do not list it after `left of` (use sum of / diff of instead)')
            bs = [self.like(self.ref(x, rid), I, rid) for x in self._list(rid, m.group(2))]
            cs, u2 = self._同單位([a] + bs)
            e = cs[1] if len(cs) == 2 else f"add({', '.join(cs[1:])})"
            return Ref(f'sub({cs[0]}, {e})', u2 or _unit_t(I), 'expr', Wt, I, rid)
        m = re.fullmatch('split ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*)) among (n\\d+|(?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            a = self.like(self.ref(m.group(1).capitalize(), rid), I, rid)
            g = m.group(2)
            if g.startswith('n'):
                k = self.num(rid, 'relation', g.upper())
                return _wn(Ref(f"div({a.expr}, {k['值']})", _unit_t(I), 'expr', Wt, I, rid), [k])
            b = self.ref(g.capitalize(), rid)
            return Ref(f'div({a.expr}, {b.expr})', _unit_t(I), 'expr', Wt, I, rid)
        m = re.fullmatch('given to (.+)', relL)
        if m:
            to = lemma_phrase(m.group(1)) if m.group(1) not in self.t['候選']['who'] else m.group(1)
            if re.fullmatch('s\\d+\\w*', to) and to.capitalize() in self.R:
                to = self.who(self.R[to.capitalize()])
            if n is None:
                raise 編譯錯(rid, 'number', 'how many are given? put the N# in number')
            self.emit(row, f"transfer({Wt}, {to}, {I}, {n['值']}).", [n])
            return Ref(_lit(n['值'], I, rid), _unit_t(I), 'lit', Wt, I, rid)
        m = re.fullmatch('convert', relL)
        if m:
            if n is None:
                raise 編譯錯(rid, 'number', 'convert needs the N# to convert')
            u = lemma_phrase(n['單位'] or '')
            return Ref(f"convert({n['值']}, {u}, {I})", _unit_t(I), 'expr', Wt, I, rid)
        m = re.fullmatch('find ((?:s\\d+[a-z]?\\w*|q[a-z]\\w*))', relL)
        if m:
            return self.ref(m.group(1).capitalize(), rid)
        if 第七輪選單 and _算式詞.search(relL):
            return self._rel7(row, W, Wt, I, T, n, relL)
        raise 編譯錯(rid, 'relation', f"relation '{row['relation']}' is not in the menu")

    def _rel7(self, row, W, Wt, I, T, n, relL):
        rid = row['id']
        SID = '(?:s\\d+[a-z]?\\w*|q[a-z]\\w*)'
        used = []

        def bad():
            raise 編譯錯(rid, 'relation', f"relation '{row['relation']}' is not in the menu")

        def 物(r):
            return r.item or (r.unit[1] if r.unit[0] != 'per' else None)
        安 = set()

        def 乘守(txts, xs):
            if sum((x[0] not in 安 for x in xs)) > 1:
                raise 編譯錯(rid, 'relation', f"{' times '.join((t.strip().upper() for t in txts))} multiplies two or more amounts; only one may be an amount, the others must be a price, a rate (per …) or a plain count; make a `per` row (e.g. hour per chapter) or use `split … among …`")

        def E(s, tgt, d=0):
            s = s.strip()
            if not s or d > 12:
                bad()
            m = re.fullmatch('(.+?) (less|fewer|more) than (.+)', s)
            if m:
                b = E(m.group(3), tgt, d + 1)
                a = E(m.group(1), tgt or b[1], d + 1)
                return (f"{('add' if m.group(2) == 'more' else 'sub')}({b[0]}, {a[0]})", tgt or b[1])
            m = re.fullmatch('(sum|total|diff|product) of (.+)', s)
            if m:
                parts = [p for p in (x.strip() for x in m.group(2).split(',')) if p]
                dup = [p for p in set(parts) if parts.count(p) > 1]
                if dup:
                    raise 編譯錯(rid, 'relation', f'{dup[0].upper()} is listed twice in `{m.group(1)} of`; a row counts once (for repeats write `N# times {dup[0].upper()}`)')
                if m.group(1) == 'product':
                    xs = [E(p, None, d + 1) for p in parts]
                    乘守(parts, xs)
                    e = xs[0][0]
                    for y in xs[1:]:
                        e = f'mul({e}, {y[0]})'
                    return (e, None)
                if m.group(1) == 'diff' and len(parts) < 2:
                    bad()
                first = E(parts[0], tgt, d + 1)
                t2 = tgt or first[1]
                rest = [E(p, t2, d + 1)[0] for p in parts[1:]]
                if m.group(1) == 'diff':
                    r = rest[0] if len(rest) == 1 else f"add({', '.join(rest)})"
                    return (f'sub({first[0]}, {r})', t2)
                return (first[0] if not rest else f"add({', '.join([first[0]] + rest)})", t2)
            if re.search(' (?:\\+|-|plus|minus) ', s):
                toks = re.split(' (\\+|-|plus|minus) ', s)
                first = E(toks[0], tgt, d + 1)
                t2 = tgt or first[1]
                e = first[0]
                for op, x in zip(toks[1::2], toks[2::2]):
                    e = f"{('add' if op in ('+', 'plus') else 'sub')}({e}, {E(x, t2, d + 1)[0]})"
                return (e, t2)
            m = re.fullmatch('(.+?) (times|divided by|\\*|/) (.+)', s)
            if m:
                a, b = (E(m.group(1), None, d + 1), E(m.group(3), None, d + 1))
                if m.group(2) in ('times', '*'):
                    乘守([m.group(1), m.group(3)], [a, b])
                return (f"{('mul' if m.group(2) in ('times', '*') else 'div')}({a[0]}, {b[0]})", None)
            m = re.fullmatch('part (n\\d+(?:\\s*/\\s*n\\d+)?) of (.+)', s) or re.fullmatch('(n\\d+(?:\\s*/\\s*n\\d+)?) part of (.+)', s)
            if m:
                if row['action'] == 'gives':
                    bad()
                f, fn = self.frac(rid, m.group(1).upper())
                used.extend(fn)
                b = E(m.group(2), tgt, d + 1)
                return (f'mul({f}, {b[0]})', b[1])
            if re.fullmatch('(?:left of|average of|mean of|split) .+', s):
                if s == relL:
                    bad()
                r = self._rel(row, W, Wt, I, T, None, s)
                used.extend(r.nums)
                return (r.expr, I)
            if re.fullmatch('n\\d+', s):
                k = self.num(rid, 'relation', s.upper())
                if tgt and k['種'] == 'percent':
                    raise 編譯錯(rid, 'relation', f'{s.upper()} is a percent; it cannot be added or subtracted as an amount (write `part {s.upper()} of S#` for the part)')
                used.append(k)
                e = f"{k['值']}/100" if k['種'] == 'percent' else _fmt_frac(k['值'])
                安.add(e)
                return (e, None)
            if re.fullmatch(SID, s):
                sid = s.capitalize()
                r = self.ref(sid, rid)
                if r.kind in ('price', 'rate') or r.unit[0] == 'per' or self.R[sid].get('who', '-').strip() in ('-', ''):
                    安.add(r.expr)
                if tgt:
                    nk = self.N.get((self.R[sid].get('number') or '').strip().upper())
                    if nk and nk['種'] == 'percent':
                        raise 編譯錯(rid, 'relation', f'{s.upper()} holds a percent; it cannot be added or subtracted as an amount (write `part N# of S#` for the part)')
                    if r.kind == 'price':
                        raise 編譯錯(rid, 'relation', f'{s.upper()} is the price of ONE {r.item}; multiply it by how many first (`N# times {s.upper()}` or a helper row)')
                    r = self.like(r, tgt, rid)
                used.extend(r.nums)
                return (r.expr, tgt or 物(r))
            bad()
        e, _ = E(relL, I)
        return _wn(Ref(e, _unit_t(I), 'expr', Wt, I, rid), used)

    def _rel3(self, row, W, Wt, I, T, n, relL):
        rid = row['id']
        SID = '(?:s\\d+[a-z]?\\w*|q[a-z]\\w*)'
        m = re.fullmatch('(n\\d+) times ((?:sum|total|diff|product) of .+)', relL)
        if m:
            k = self.num(rid, 'relation', m.group(1).upper())
            kv = f"{k['值']}/100" if k['種'] == 'percent' else _fmt_frac(k['值'])
            inner = self._rel(row, W, Wt, I, T, None, m.group(2))
            return _wn(Ref(f'mul({kv}, {inner.expr})', _unit_t(I), 'expr', Wt, I, rid), [k] + list(inner.nums))
        m = re.fullmatch('(n\\d+) ([a-z][a-z\\-]*(?: [a-z\\-]+)?) (?:each|apiece|per [a-z][a-z ]*)', relL)
        if m:
            if n is None:
                raise 編譯錯(rid, 'number', 'an `N# UNIT each` row needs its own count N# in number')
            k = self.num(rid, 'relation', m.group(1).upper())
            U = lemma_phrase(m.group(2))
            own = Wt if Wt != '-' else '-'
            it = I
            w0 = _英數.get(str(k['值']))
            if w0 and U in I.split() and (I.split()[0] not in _英數.values()):
                it = f'{w0} {I}'
            if (own, it) in self.states:
                w = _英數.get(str(k['值']))
                it = f'{w} {I}' if w else f'{I} {rid.lower()}'
            self.states.add((own, it))
            self.emit(row, f"have({own}, {it}, {n['值']}).", [n])
            self.emit(row, f"rate(-, {U}, {k['值']}, {it}).", [k])
            return Ref(f'mul(have({own}, {it}, ?), rate(-, {U}, ?, {it}))', _unit_t(U), 'each', Wt, U, rid)
        m = re.fullmatch(f'({SID}) for (n\\d+)', relL)
        if m:
            b = self.ref(m.group(1).capitalize(), rid)
            k = self.num(rid, 'relation', m.group(2).upper())
            if b.unit[0] != 'per':
                raise 編譯錯(rid, 'relation', f'{m.group(1).upper()} is not a per-row (rate or price); `S# for N#` needs one')
            ku = lemma_phrase(k['單位'] or '')
            span = f"convert({k['值']}, {ku}, {b.unit[2]})" if ku and ku != b.unit[2] and (group_of(ku) == group_of(b.unit[2]) == 'time') else str(k['值'])
            return _wn(Ref(f'mul({b.expr}, {span})', b.unit[1], 'expr', Wt, b.unit[1][1], rid), [k])
        m = re.fullmatch('(?:average|mean) of (.+)', relL)
        if m:
            ids = self._list(rid, m.group(1))
            cs = [self.like(self.ref(x, rid), I, rid).expr for x in ids]
            cnt = next((x for x in self.t['數字'] if str(x['值']) == str(len(cs))), None)
            e = f"div(add({', '.join(cs)}), {len(cs)})" if len(cs) > 1 else cs[0]
            return _wn(Ref(e, _unit_t(I), 'expr', Wt, I, rid), [cnt] if cnt else [])
        return None

    def _rel4(self, row, W, Wt, I, T, n, relL):
        rid = row['id']
        m = re.fullmatch('(?:n\\d+ (?:more|less|fewer) than )?n\\d+ times (s\\d+[a-z]?\\w*)', relL)
        if m and m.group(1).capitalize() in self.R and (Wt != '-'):
            b = self.R[m.group(1).capitalize()]
            try:
                same = self.who(b) == Wt and lemma_phrase(b['what']) == lemma_phrase(row['what']) and (self.when(b) == T)
            except 編譯錯:
                same = False
            if same and row['action'] == b['action'] == 'has':
                raise 編譯錯(rid, 'relation', f"{rid} compares {Wt}'s {row['what']} with {m.group(1).upper()}, which is also {Wt}'s {row['what']}; compare with the OTHER one (if the other one is the asked amount, write `N# times Q` and put {Wt}'s known N# in number)")
        m = re.fullmatch('(n\\d+) (more|less|fewer) than ((?:sum|total) of .+)', relL)
        if m:
            c = self.num(rid, 'relation', m.group(1).upper())
            if c['種'] == 'percent':
                raise 編譯錯(rid, 'relation', f'{m.group(1).upper()} is a percent; use a helper row for the sum, then `{m.group(1).upper()} more than S#x`')
            inner = self._rel(row, W, Wt, I, T, None, m.group(3))
            op = 'add' if m.group(2) == 'more' else 'sub'
            return _wn(Ref(f"{op}({inner.expr}, {c['值']})", _unit_t(I), 'expr', Wt, I, rid), list(inner.nums) + [c])
        m = re.fullmatch('(?:(n\\d+) (more|less|fewer) than )?(n\\d+) times q', relL)
        if m:
            if rid.startswith('Q'):
                raise 編譯錯(rid, 'relation', 'Q cannot cite itself; write Q as `-` and put the comparison on the row it describes')
            if n is None:
                raise 編譯錯(rid, 'number', 'this row is compared with the asked amount (Q), so put the KNOWN value of THIS row in number (the N# that tells how much this row is, even if it is in another clause)')
            q = self.R.get('Q')
            if not q:
                raise 編譯錯(rid, 'relation', 'the Q row is missing')
            qI = self.item(q)
            base = f'have(q, {qI}, ?)'
            self.q_unknown = Ref(base, _unit_t(qI), 'have', 'q', qI, 'Q')
            k = self.num(rid, 'relation', m.group(3).upper())
            kv = f"{k['值']}/100" if k['種'] == 'percent' else _fmt_frac(k['值'])
            e, used = (f'mul({kv}, {base})', [k])
            if m.group(1):
                c = self.num(rid, 'relation', m.group(1).upper())
                e = f"{('add' if m.group(2) == 'more' else 'sub')}({e}, {c['值']})"
                used.append(c)
            lab = rid.lower()
            self.emit(row, f'equation(have({lab}, {I}, ?), {e}).', used)
            self.emit(row, f"have({lab}, {I}, {n['值']}).", [n])
            self.states.add((lab, I))
            return Ref(f'have({lab}, {I}, ?)', _unit_t(I), 'have', lab, I, rid)
        return None

    def _fact_from(self, row, Wt, I, T, x):
        return Ref(x.expr, _unit_t(I), 'expr', Wt, I, row['id'])

    def _ask(self, row, W, relL):
        rid, act = ('Q', row['action'])
        Wt = '-' if W in ('-', '') else W
        I = self.item(row)
        if relL in ('-', ''):
            if self.q_unknown is not None and self.q_unknown.item == I:
                return self.q_unknown
            if act == 'takes':
                durs = [self.refs[k] for k in self.order if k in self.refs and self.refs[k].kind == 'duration' and (self.refs[k].who == Wt or Wt == '-')]
                if not durs:
                    raise 編譯錯('Q', 'relation', 'no takes-row for this who; say sum of S#…')
                cs = [self.coerce(d, I, 'Q').expr for d in durs]
                return Ref(cs[0] if len(cs) == 1 else f"add({', '.join(cs)})", _unit_t(I), 'expr')
            if act == 'needs':
                return Ref(f'shortfall({Wt}, {I})', _unit_t(I), 'expr')
            if act == 'earns' and any((self.refs.get(k) and self.refs[k].kind == 'rate' for k in self.order)):
                return Ref(f'output({Wt}, {I})', _unit_t(I), 'expr')
            if 第十三輪問支出 and act in _減列:
                dn = [k for k in self.order if k != 'Q' and self.R[k]['action'] == act and (self.R[k]['who'].lower() == W.lower() or Wt == '-')]
                raise 編譯錯('Q', 'relation', f"Q asks how much is {act} in total (not what is left): write `sum of {', '.join(dn) or 'S#, S#'}` with the rows that {act}; for what is left use action has, when now.")
            T = self.when(row) or 'now'
            return Ref(f'have({Wt}, {I}, ?, {T})', _unit_t(I), 'expr')
        if 問總量守門:
            msg = 問總量退回(self.t, self.R, relL)
            if msg:
                raise 編譯錯('Q', 'relation', msg)
        r0 = self._rel(row, W, Wt, I, None, None, relL)
        x = self.like(r0, I, 'Q')
        if r0.nums and any((k['句'] != self.t['qn'] for k in r0.nums)):
            self.emit(row, f'equation(have(q, {I}, ?), {x.expr}).', r0.nums)
            return Ref(f'have(q, {I}, ?)', _unit_t(I), 'have', 'q', I, 'Q')
        return x

    def run(self):
        seen = set()
        for r in self.rows:
            if r['id'] != 'Q' and all((c.strip() in ('-', '', '_') for c in r['cells'][1:])):
                continue
            if r['id'] != 'Q' and len(r['cells']) > 2 and (r['cells'][2].strip().lower() in ('not-math', 'not math')):
                continue
            try:
                row = self._row(r)
            except 編譯錯 as e:
                self.errors.append(e)
                continue
            rid = row['id']
            if rid in seen:
                k = 2
                while f'{rid}x{k}' in seen:
                    k += 1
                rid = row['id'] = f'{rid}x{k}'
            seen.add(rid)
            if all((row[k] in ('-', '', '_') for k in ('number', 'relation'))) and rid != 'Q' and (row['action'] not in ('costs',)):
                continue
            self.R[rid] = row
            self.order.append(rid)
        if 第四輪選單:
            for e in 重用數退回(self.t, self.rows):
                self.errors.append(編譯錯(e['列'], e['格'], e['問']))
                if e['列'] in self.R:
                    del self.R[e['列']]
                    self.order.remove(e['列'])
        if 第五輪退回:
            qs = 查第五輪(self.t, self.rows)
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                return self
        if 第九輪錨定:
            qs = 查第九輪(self.t, self.rows)
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                return self
        if 第十一輪表意:
            qs = 查第十一輪(self.t, self.rows)
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                return self
        for rid in self.order:
            if rid == 'Q':
                continue
            try:
                self.comp(self.R[rid])
            except 編譯錯 as e:
                self.errors.append(e)
        if 'Q' not in self.R:
            self.errors.append(編譯錯('Q', 'row', 'the Q row is missing'))
            return self
        try:
            x = self.comp(self.R['Q'])
            self.lines.append((self.t['qn'], f'ask({x.expr}).', 'Q'))
        except 編譯錯 as e:
            self.errors.append(e)
        if 第十一輪表意 and (not self.errors):
            qs = 查沒進表(self.t, self.rows)
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                self.lines = []
        if 第十二輪表意 and any((b.startswith('ask(') for _, b, _ in self.lines)):
            qs = 查第十二輪(self.t, self.rows, self.lines, {e.rid for e in self.errors})
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                self.lines = []
        if 第十四輪表意 and any((b.startswith('ask(') for _, b, _ in self.lines)):
            qs = 查第十四輪(self.t, self.rows)
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                self.lines = []
        if 第十五輪各人 and any((b.startswith('ask(') for _, b, _ in self.lines)):
            qs = 查第十五輪(self.t, self.rows)
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                self.lines = []
        if 第十六輪表意 and any((b.startswith('ask(') for _, b, _ in self.lines)):
            qs = 查第十六輪(self.t, self.rows, self.lines)
            if qs:
                self.errors += [編譯錯(e['列'], e['格'], e['問']) for e in qs]
                self.lines = []
        return self
_IDTOK = re.compile('\\b([SQ]\\d*[a-z]?\\w*)\\b', re.I)

def 依賴圖(t, rows):
    locked = {c['id']: c['鎖'] for c in t['子句']}
    R = {}
    for r in rows:
        cells = (list(r['cells']) + ['-'] * 6)[:6]
        d = dict(zip(('who', 'action', 'number', 'what', 'when', 'relation'), cells))
        d.update(locked.get(r['id'], {}))
        R.setdefault(r['id'], d)
    ids = {k.lower(): k for k in R}
    dep = {}
    for k, d in R.items():
        refs = [ids[m.lower()] for m in _IDTOK.findall(d['relation'] + ' ' + d['who']) if m.lower() in ids and m.lower() != k.lower()]
        dep[k] = list(dict.fromkeys(refs))
    q = R.get('Q')
    cone, todo = (set(), ['Q'] if q else [])
    if q and q['relation'].strip() in ('-', '', '_'):
        qw, qi = (q['who'].strip().lower(), lemma_phrase(q['what']))
        for k, d in R.items():
            if k == 'Q':
                continue
            if (d['who'].strip().lower() == qw or qw in ('-', '')) and (lemma_phrase(d['what']) == qi or q['action'].strip().lower() == 'takes' == d['action'].strip().lower()):
                todo.append(k)
    dist = {x: 0 if x == 'Q' else 1 for x in todo}
    while todo:
        x = todo.pop(0)
        if x in cone:
            continue
        cone.add(x)
        for y in dep.get(x, []):
            if y not in dist:
                dist[y] = dist[x] + 1
            todo.append(y)
    return {'依賴': dep, '所求列': sorted(cone - {'Q'}), '距離': {k: v for k, v in dist.items() if k in cone}}

def 編譯(t, rows):
    return _編譯結果(_編(t, rows))

def _編(t, rows):
    c = Compiler(t, rows).run()
    if not 第十輪分名:
        return c
    群 = {}
    for rid, (k, own, head, den, raw) in c.簽.items():
        群.setdefault((k, own, head, den), []).append((rid, raw))
    人 = set(t['候選']['who'])
    分名 = {}
    for _, ms in 群.items():
        if len(ms) < 2:
            continue
        raws = [r for _, r in ms]
        用人 = all((r in 人 for r in raws)) and len(set(raws)) == len(raws)
        for rid, raw in ms:
            分名[rid] = raw if 用人 else rid.lower()
    return Compiler(t, rows, 分名=分名).run() if 分名 else c

def _編譯結果(c):
    errs = list({(e.rid, e.cell, e.msg): {'列': e.rid, '格': e.cell, '問': e.msg} for e in c.errors}.values())
    return {'lines': [(n, b) for n, b, _ in c.lines], '行列': [rid for _, _, rid in c.lines], '錯': errs}
_M = None

def M():
    global _M
    if _M is None:
        import 讀法修補 as _m
        _m.setup()
        _M = _m
    return _M

def 覆蓋(t, rows, 行列):
    used_rows = set(行列) - {'Q'}
    cells = ' '.join((' '.join(r['cells']) for r in rows))
    used_n = set(re.findall('\\bN\\d+\\b', cells))
    notmath = {r['id'] for r in rows if len(r['cells']) > 2 and r['cells'][2].strip().lower() in ('not-math', 'not math')}
    qrow = next((r for r in rows if r['id'] == 'Q'), None)
    qwords = set()
    if qrow:
        qc = list(qrow['cells']) + ['-'] * 6
        for c in (qc[0], qc[3]):
            w = lemma_phrase(c)
            if w and w not in ('-', '?', 'usd', 'minute', 'hour', 'day', 'week', 'month', 'year', 'cent'):
                qwords |= {w, w.split(' ')[-1]}
    out = []
    for c in t['子句']:
        cid = c['id']
        sn = re.match('S(\\d+)', cid).group(1)
        own = [r for r in used_rows | notmath if r == cid or r.startswith(cid) or (re.fullmatch(f'S{sn}[a-z]?x\\w*|S{sn}x\\w*', r) and r.startswith(f'S{sn}'))]
        nums = [x['id'] for x in t['數字'] if x['子句'] == cid]
        if own or any((n in used_n for n in nums)):
            continue
        low = ' ' + c['text'].lower() + ' '
        hit = [w for w in qwords if re.search(f'\\b{re.escape(w)}s?\\b', low)]
        if nums or hit:
            out.append({'子句': cid, '數字': nums, '提到所求': hit, 'text': c['text']})
    return out

def 期間覆蓋線開():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('填表期間覆蓋線', 1)))
    except Exception:
        return True

def 覆蓋線開():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('填表覆蓋線', 0)))
    except Exception:
        return False

def 跑(t, rows, 修補=True, 覆蓋線=None, 期間覆蓋線=None, G1影子=None):
    out = _跑主(t, rows, 修補, 覆蓋線, 期間覆蓋線)
    import 填表_G1影子 as G1
    if G1.開() if G1影子 is None else G1影子:
        out = G1.套用(t, out)
    return out

def _跑主(t, rows, 修補=True, 覆蓋線=None, 期間覆蓋線=None):
    compiled = _編(t, rows)
    cmp_ = _編譯結果(compiled)
    out = {'lines': cmp_['lines'], '錯': cmp_['錯'], '行列': cmp_['行列'], '依賴圖': 依賴圖(t, rows)}
    if cmp_['錯'] and (not any((b.startswith('ask(') for _, b in cmp_['lines']))):
        out.update(status='編不出', value=None, 拒答原因='編譯錯：' + '；'.join((f"{e['列']}.{e['格']}" for e in cmp_['錯'])))
        out['聚焦'] = cmp_['錯']
        return out
    sents = t['sents']
    if 修補:
        import 回饋修正 as F
        F.setup()
        e, brows, fix = F._評全(sents, cmp_['lines'])
    else:
        e = M().評(sents, cmp_['lines'])
        brows = []
    out.update(status=e['status'], value=e.get('value'), 拒答原因=e.get('拒答原因'))
    if e['status'] == 'ok' and 第十四輪泛稱時間:
        nv = 泛稱時間(t, rows, cmp_['lines'], e.get('value'))
        if nv is None:
            out.update(status='refused', value=None, 擋前值=e.get('value'), 拒答原因='第十四輪：問 time 沒說單位、換不成整數')
            e = {'status': 'refused', '拒答原因': out['拒答原因']}
        elif nv != e.get('value'):
            out.update(value=nv, 換單位前值=e.get('value'))
            e = dict(e, value=nv)
    if e['status'] == 'ok' and 第十四輪表意:
        why = 後驗第十四輪(t, rows, compiled, cmp_['lines'], e.get('value'))
        if why:
            out.update(status='refused', value=None, 擋前值=e.get('value'), 拒答原因=why)
            e = {'status': 'refused', '拒答原因': why}
            cmp_['錯'] = cmp_['錯'] + [{'列': 'Q', '格': 'relation', '問': 'the question asks for the largest minus the smallest, but the two rows in `diff of` are not the largest and the smallest; pick the right rows.'}]
    v = _數(e.get('value')) if e['status'] == 'ok' and 第十二輪表意 else None
    if v is not None and v < 0:
        out.update(status='refused', value=None, 擋前值=e.get('value'), 拒答原因='第十二輪：答案是負數')
        e = {'status': 'refused', '拒答原因': out['拒答原因']}
        cmp_['錯'] = cmp_['錯'] + [{'列': 'Q', '格': 'relation', '問': f"the answer came out negative ({out['擋前值']}); an amount cannot be below 0, so some `less than` / `diff of` is the wrong way round. Check which row is subtracted from which."}]
    cov = 覆蓋(t, rows, cmp_['行列'])
    out['覆蓋擋'] = cov
    if cov and e['status'] == 'ok' and (覆蓋線開() if 覆蓋線 is None else 覆蓋線):
        out.update(status='refused', value=None, 拒答原因='覆蓋線：' + '、'.join((c['子句'] for c in cov)) + ' 沒被任何列用到', 擋前值=e.get('value'))
        e = {'status': 'refused', '拒答原因': out['拒答原因']}
        cmp_['錯'] = cmp_['錯'] + [{'列': c['子句'], '格': 'row', '問': f'''clause {c['子句']} ("{c['text']}") is not used by any row''' + (f"; its numbers {', '.join(c['數字'])} are unused" if c['數字'] else '') + '. Fill a row for it, or mark its number not-math if it is not part of the math.'} for c in cov]
    if 期間覆蓋線 is None:
        期間覆蓋線 = 期間覆蓋線開()
    if 期間覆蓋線 and e['status'] == 'ok':
        from 填表期間覆蓋 import 期間缺口
        gaps = 期間缺口(t, compiled)
        if gaps:
            out.update(status='refused', value=None, 擋前值=e.get('value'), 拒答原因='期間覆蓋線：' + '、'.join((gap['期間'] for gap in gaps)), 期間覆蓋擋=gaps, 聚焦=gaps)
            return out
    if e['status'] != 'ok':
        qs = list(cmp_['錯'])
        for i, br in enumerate(brows or []):
            g = br.get('守門') if isinstance(br, dict) else None
            if g and i < len(cmp_['行列']):
                qs.append({'列': cmp_['行列'][i], '格': 'row', '問': f'the program rejected this row ({_ascii(g)}); check its cells'})
        if not qs:
            qs.append({'列': 'Q', '格': 'relation', '問': f"the program could not answer ({_ascii(e.get('拒答原因'))}); check which rows the Q relation uses"})
        out['聚焦'] = qs
    return out

def _ascii(x):
    s = str(x or '')
    s2 = re.sub('[^\\x00-\\x7f]+', ' ', s).strip(' ：:；;')
    return s2 if len(s2) >= 3 else 'reason given in Chinese: ' + s[:40]
說明 = '# 給視窗GPT：#352 填表讀題（Claude 主持，你當讀者）\n\nYou read math word problems by FILLING A TABLE, not by writing formulas. The program already split each problem into\nclauses (S1, S2a, …; Q = the question) and numbered every number in the text (N1, N2, …). A separate program turns your\ntable into its own fact language and does all the math, unit conversions and chaining.\n\n## Each row has 6 cells after its id\n    S2 | who | action | number | what | when | relation\n- who: a name from Names, or a thing (bird, station), or `-` (nobody / a bare amount), or an S-id = "the same who as that row"\n  (use this instead of he/she/they).\n- action (menu only): has, gets, loses, gives, sells, costs, spends, earns, takes, needs\n    has = owns / is (an amount at a time) | gets = gains, buys, receives, makes | loses = eats, uses, drops |\n    gives = hands over (with relation `given to WHO`) | sells = sold count | costs = price of one thing |\n    spends = pays money (what = the thing bought, or usd) | earns = money in (with `per UNIT` for a wage) |\n    takes = a time length (what = the activity) | needs = goal amount\n- number: ONLY an N-id from the number table, or `?` (unknown / comes from relation), or `-`. Never write a digit. If a number is not part of the math (a clock time, a label like 40A), write `not-math` in that row\'s number cell.\n- what: the thing counted (singular: apple, candy bar, usd, minute). For takes: the activity (travel, break).\n- when: start, now, or `-`.\n- relation (menu only; S# = another row, N# = a number id):\n    `-` | `same as S#` | `N# times S#` (also "half as many", "25% as many") | `N# more than S#` | `N# less than S#`\n    (N# may be a percent: "80% more than") | `per UNIT` (12 beetles per bird) |\n    `per S#` | `part N# of S#` (N# is a fraction/percent/half) | `part N#/N# of S#` | `sum of S#, S#, ...` |\n    `diff of S#, S#` (first minus second) | `product of S#, S#, ...` | `left of S# after S#, ...` | `convert` |\n    `given to WHO` | `split S# among N#` or `split S# among S#` (shared equally; the second S# is a row that counts the groups) | `find S#` (Q only: the answer is row S#) |\n    `N# more than N# times S#` / `N# less than N# times S#` ("7 more than three times as many as S1") |\n    `N# more than part N# of S#` / `N# less than part N# of S#` ("4 more than one-third of S1", "2 less than half of S1")\n- The Q row has number `?`. Its what is the unit the question asks for (usd, minute, egg); the program converts units.\n  Q relation says how the answer comes from rows (sum of / diff of / left of / same as / find …), or `-` when the\n  question simply asks what who has now.\n- Cells in {braces} are locked by the program: copy them as they are.\n- A clause with two facts: add another row with the same id plus a letter (S1x). A row with no number may be left `-`.\n\n## Reply format (strict)\nFor every problem key K write exactly:\n```\n### K 填表\nS1 | who | action | number | what | when | relation\n...\nQ | who | action | ? | what | when | relation\n```\nOnly table rows under each header, no explanations, no other text. Put the whole reply in one .md file named\n' + GPT_STEM.replace('題目', '回覆') + '.md (or _回覆_1of2 … per part).\n\n## Two filled examples (not in the problem list)\n'
例題 = [('Marvin and Tina were selling candy bars to help fund their class trip.  The candy bars cost $2 each.  Marvin sold 35 candy bars total.  Tina sold three times the number of candy bars as Marvin.  How much more money did Tina make for the class trip selling candy bars compared to Marvin?', 'S2 | - | costs | N1 | candy bar | - | -\nS3 | Marvin | sells | N2 | candy bar | - | -\nS4 | Tina | sells | ? | candy bar | - | N3 times S3\nQ | Tina | earns | ? | usd | - | diff of S4, S3', '140'), ('Samantha bought a crate of 30 eggs for $5. If she decides to sell each egg for 20 cents, how many eggs will she have left by the time she recovers her capital from the sales?', 'S1 | Samantha | has | N1 | egg | start | -\nS1x | Samantha | spends | N2 | egg | - | -\nS2 | - | costs | N3 | egg | - | -\nS2x | S1 | sells | ? | egg | - | same as S1x\nQ | Samantha | has | ? | egg | now | left of S1 after S2x', '5')]

def _載351():
    side = json.loads((HERE / '讀法修補' / '回饋修正' / '351_GPT匯出.json').read_text(encoding='utf-8'))
    return side

def _題目():
    import pickle
    M()
    S = M().S
    PR = pickle.loads(S.PKL.read_bytes())
    side = _載351()
    ex_ids = {'train-110', 'train-4612', 'train-21'}
    uniq = {}
    for key, info in side['題'].items():
        p = info['題號']
        if p in uniq or p in ex_ids:
            continue
        uniq[p] = {'題號': p, '批': info['批'], 'lines': info['lines'], 'q': PR[p]['q']}
    ids = sorted(uniq, key=lambda s: int(s.split('-')[-1]))
    random.Random(352).shuffle(ids)
    out = {p: uniq[p] for p in sorted(ids[:150], key=lambda s: int(s.split('-')[-1]))}
    for vid, v in side['變形'].items():
        out[vid] = {'題號': vid, '批': '變形', '原題': v['原題'], 'q': v['q'], 'lines': None}
    return out

def 匯出():
    OUTD.mkdir(parents=True, exist_ok=True)
    items = _題目()
    secs, side = ([], {'題': {}})
    for key, it in items.items():
        t = 出表(it['q'])
        secs.append(表文字(t, key) + '\n')
        side['題'][key] = {k: v for k, v in it.items()} | {'字數': len(表文字(t, key))}
    ex = []
    for q, fill, ans in 例題:
        t = 出表(q)
        ex.append('### Example\n```\n' + 表文字(t) + '\n```\nFilled:\n```\n' + fill + '\n```\n(the program computes ' + ans + ')\n')
    head = 說明 + '\n'.join(ex) + '\n## Problems\n\n'
    parts, cur = ([], head)
    for s in secs:
        if len((cur + s).encode('utf-8')) > 每份上限 and cur != head:
            parts.append(cur)
            cur = head + s
        else:
            cur += s
    parts.append(cur)
    names = []
    for i, txt in enumerate(parts, 1):
        nm = GPT_DIR / (f'{GPT_STEM}.md' if len(parts) == 1 else f'{GPT_STEM}_{i}of{len(parts)}.md')
        nm.write_text(txt, encoding='utf-8')
        names.append((nm.name, len(txt.encode('utf-8'))))
    side['檔'] = names
    SIDE.write_text(json.dumps(side, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    st = Counter()
    for key, it in items.items():
        t = 出表(it['q'])
        st['題'] += 1
        st['子句'] += len(t['子句'])
        st['被拆的句'] += len({c['句'] for c in t['子句'] if re.fullmatch('S\\d+[a-z]', c['id'])})
        st['數字'] += len(t['數字'])
        st['字詞數字（twice／half／three…）'] += sum((1 for x in t['數字'] if not re.match('[\\d$]', x['字'])))
        st['沒數字的子句'] += sum((1 for c in t['子句'] if c['無數字']))
        st['鎖 who'] += sum((1 for c in t['子句'] if 'who' in c['鎖']))
        st['鎖 number'] += sum((1 for c in t['子句'] if 'number' in c['鎖']))
        st['問句沒找到'] += not t['Q']
    v7 = Counter()
    for key, it in items.items():
        if not it.get('lines'):
            continue
        t = 出表(it['q'])
        x = _原讀法指標(t['sents'], [tuple(l) for l in it['lines']])
        v7['題'] += 1
        v7['行'] += x['行']
        v7['解析失敗行'] += x['解析失敗行']
        v7['數字無出處題'] += x['數字無出處']
    res = {'作者': WHO, '日期': '2026-11-27', '單': '#352 填表讀題 v0', '依據': '', '題包': names, '題數': {'原題（#351 的 430 題抽 150，seed 352）': sum((1 for x in items.values() if x['批'] != '變形')), 'R6 救回 7 題的換數字變形': sum((1 for x in items.values() if x['批'] == '變形'))}, '出表統計': dict(st), '原讀法指標（同 150 題的 v7 等讀法）': dict(v7) | {'解析失敗行比例': round(v7['解析失敗行'] / max(v7['行'], 1), 4), '數字無出處題比例': round(v7['數字無出處題'] / max(v7['題'], 1), 4), '對錯拒': '全部拒（#351 選題條件：原讀法＋預設修補仍被拒）'}, '填表的設計保證': {'數字無出處': 'number／relation 只收 N#，數字的句號由程式帶 → 結構上不會跨句搬數；模型寫裸數字＝該格回聚焦問題', '單位': '數字表帶單位；convert、價格（物↔錢）、速率鏈（jaguar→snake→bird→beetle）由程式插', '子句當對象': 'relation 用 S# 引用別列的量；who 填 S# ＝同那列的主詞（代替 he／she）'}, 'GPT判分': '等視窗GPT 回覆後跑 --匯入GPT（寫 result_gpt.json，並出第 2 輪聚焦題包）'}
    (OUTD / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({'題數': len(side['題']), '檔': names, '出表': dict(st), '原讀法': res['原讀法指標（同 150 題的 v7 等讀法）']}, ensure_ascii=False))
    return side
_HDR = re.compile('^#{2,4}\\s+(\\S+)\\s+填表\\s*$')

def 解析回覆(text):
    out, key = ({}, None)
    for line in text.splitlines():
        m = _HDR.match(line.strip())
        if m:
            key = m.group(1)
            out.setdefault(key, '')
            continue
        if key is not None:
            out[key] += line + '\n'
    return out

def _原讀法指標(sents, lines):
    m = M()
    bad = sum((1 for _, b in lines if not b.startswith('ask(') and m.讀行(b) is None))
    reply = '\n'.join((f'#{n}: {b}' for n, b in lines))
    try:
        _, rows = m.R.build(sents, reply)
    except RecursionError:
        rows = []
    nosrc = any(('數字無出處' in str(r.get('守門') or '') for r in rows if isinstance(r, dict)))
    return {'行': len(lines), '解析失敗行': bad, '數字無出處': nosrc}

def 匯入(paths):
    M()
    S = M().S
    side = json.loads(SIDE.read_text(encoding='utf-8'))
    text = '\n'.join((Path(p).read_text(encoding='utf-8') for p in paths))
    rep = 解析回覆(text)
    frozen = {}
    for key, info in side['題'].items():
        t = 出表(info['q'])
        ans = rep.get(key)
        if not ans or not 解析表(ans):
            frozen[key] = {'status': '沒回'}
            continue
        rows = 解析表(ans)
        r = 跑(t, rows)
        bare = sum((1 for x in rows for c in x['cells'][2:3] if re.search('\\d', c) and (not re.fullmatch('N\\d+', c.strip()))))
        badrow = sum((1 for x in rows if len(x['cells']) < 6))
        frozen[key] = r | {'回覆': ans, '列數': len(rows), '裸數字格': bare, '格數不足列': badrow}
    gold = S.X.load_gold()
    tab, tab_v7 = (Counter(), Counter())
    by = {'原題': Counter(), '變形': Counter()}
    met = Counter()
    ex = None
    for key, r in frozen.items():
        info = side['題'][key]
        g = info.get('標答') if info['批'] == '變形' else gold.get(info['題號'])
        if info['批'] == '變形' and g is None:
            g = _載351()['變形'][key]['標答']
        j = '沒回' if r['status'] == '沒回' else '對' if r['status'] == 'ok' and S.judge(r['value'], g) == '對' else '錯' if r['status'] == 'ok' else '拒'
        r['判'] = j
        tab[j] += 1
        by['變形' if info['批'] == '變形' else '原題'][j] += 1
        if r['status'] != '沒回':
            met['回了'] += 1
            met['列'] += r['列數']
            met['裸數字格'] += r['裸數字格']
            met['格數不足列'] += r['格數不足列']
            met['編不出'] += r['status'] == '編不出'
            met['有編譯錯'] += bool(r['錯'])
        if ex is None and j == '對' and (info['批'] != '變形'):
            ex = {'題號': key, '題': info['q'], '表': 表文字(出表(info['q'])), 'GPT填': r['回覆'], '編出的資訊句': r['lines'], '程式腦答': r['value'], '標答': g, '判': j}
    v7 = Counter()
    for key, info in side['題'].items():
        if info['批'] == '變形' or not info.get('lines'):
            continue
        t = 出表(info['q'])
        x = _原讀法指標(t['sents'], [tuple(l) for l in info['lines']])
        v7['題'] += 1
        v7['行'] += x['行']
        v7['解析失敗行'] += x['解析失敗行']
        v7['數字無出處題'] += x['數字無出處']
    out = {'作者': WHO, '說明': '視窗GPT 當讀者填表；程式編譯成資訊句 → build／守門／程式腦（同 #351 _評全），凍結後判分。原讀法＝同題 #351 批的 v7（等）讀法，那批全部是原讀法被拒的題（所以原讀法對＝0）。', '統計': dict(tab), '分批': {k: dict(v) for k, v in by.items()}, '填表指標': dict(met), '原讀法指標': dict(v7) | {'對錯拒': '全部拒（選題條件）'}, '例': ex, '逐題': frozen}
    (OUTD / 'result_gpt.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    第2輪(side, frozen)
    print(json.dumps({k: v for k, v in out.items() if k != '逐題'}, ensure_ascii=False, default=str)[:3000])
    return out

def 第2輪(side, frozen):
    secs = []
    for key, r in frozen.items():
        if r.get('status') in ('ok', '沒回') or not r.get('聚焦'):
            continue
        t = 出表(side['題'][key]['q'])
        qs = '\n'.join((f"- {q['列']} {q['格']}: {q['問']}" for q in r['聚焦']))
        secs.append(f"## {key}\n{表文字(t)}\nYour last table:\n```\n{r['回覆'].strip()}\n```\nThe program asks:\n{qs}\nReply with the full corrected table under ### " + key + ' 填表 (change only the cells asked about).\n')
    if not secs:
        return
    nm = GPT_DIR / (GPT_STEM.replace('題目', '第2輪聚焦_題目') + '.md')
    nm.write_text(說明.split('## Two filled examples')[0] + '\n## Problems (round 2)\n\n' + '\n'.join(secs), encoding='utf-8')
    print('第2輪', nm.name, len(secs))
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--表')
    ap.add_argument('--匯出GPT', action='store_true')
    ap.add_argument('--匯入GPT', nargs='+')
    a = ap.parse_args()
    if a.表:
        print(表文字(出表(a.表)))
    elif a.匯出GPT:
        匯出()
    elif a.匯入GPT:
        匯入(a.匯入GPT)
