# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 吸收 as A
H = A.H
WHO = 'Claude子代理（吸收DeepSeek v2：問句＝未知數）'
OUT = HERE / '問句未知數結果_20261127.json'
RULES_OUT = HERE / '問句規則_20261127.json'
MIN_OCC, MIN_AGREE = (3, 0.9)
QSTART = {'how', 'what', 'which', 'who', 'calculate', 'find', 'determine', 'compute'}
AUX = {'do', 'be', 'have', 'will', 'would', 'can', 'could', 'must', 'should', 'shall', 'may', 'might', 'need'}
TITLES = {'mr', 'mrs', 'ms', 'dr', 'miss', 'mr.', 'mrs.', 'ms.', 'dr.'}
PRON1 = {'he', 'she', 'him', 'her', 'his', 'i', 'me', 'my'}
PRONG = {'they', 'them', 'their', 'we', 'us', 'our', 'you', 'your', 'it', 'its'}
TOTALW = {'total', 'altogether', 'combined', 'together', 'all', 'overall', 'both', 'sum', 'entire', 'whole'}
NOWW = {'left', 'now', 'remain', 'remaining', 'after', 'end', 'finally', 'still', 'rest', 'leftover'}
STARTW = {'originally', 'initially', 'begin', 'beginning', 'start', 'first', 'before', 'original'}
MONEYV = {'spend', 'pay', 'earn', 'make', 'save', 'cost', 'charge', 'raise', 'collect', 'owe', 'lose', 'profit', 'receive', 'get', 'need', 'budget', 'donate', 'tip', 'invest', 'sell'}
MONEYN = {'money', 'dollar', 'cost', 'price', 'profit', 'revenue', 'income', 'amount', 'bill', 'fee', 'salary', 'wage', 'earnings', 'change', 'budget', 'cent', 'usd', 'tip', 'pay', 'payment', 'saving', 'value', 'worth'}
TIMEU = ['second', 'minute', 'hour', 'day', 'week', 'month', 'year']
WEIGHTU = ['pound', 'ounce', 'kilogram', 'gram', 'ton', 'kg']
DISTU = ['mile', 'kilometer', 'meter', 'km', 'foot', 'feet', 'yard', 'inch', 'centimeter']
NPSTOP = {'after', 'before', 'during', 'when', 'while', 'so', 'this', 'these', 'those', 'over', 'into', 'about', 'between', 'among', 'under', 'up', 'out', 'off', 'until', 'since', 'or', 'but', 'than', 'because', 'through', 'without', 'within', 'around'}
NPSTOP |= {'today', 'yesterday', 'tomorrow', 'tonight', 'left', 'now', 'altogether', 'together', 'combined', 'already'}
COMPAR = {'older': TIMEU, 'younger': TIMEU, 'taller': DISTU, 'shorter': DISTU, 'longer': DISTU, 'farther': DISTU, 'further': DISTU, 'heavier': WEIGHTU, 'lighter': WEIGHTU}
MONEYN |= {'saving', 'savings', 'credit', 'debt', 'expense', 'rent', 'allowance', 'refund', 'loss'}
DISTU += ['cm', 'mm', 'm', 'ft']
FILLERN = {'number', 'amount', 'kind', 'type', 'piece', 'total', 'sum', 'quantity', 'value', 'lot'}

def tl(s):
    s = s.replace('’', "'").replace('‘', "'")
    s = re.sub("\\b([Ww]hat|[Hh]ow|[Ww]ho)'s\\b", '\\1 is', s)
    return H.toks(s)

def q_span(T):
    idx = [k for k, t in enumerate(T) if t['l'] in QSTART and (t['l'] != 'what' or k + 1 < len(T))]
    if not idx:
        return None
    hows = [k for k in idx if T[k]['l'] == 'how']
    return hows[-1] if hows else idx[0]

def np_at(T, i, stop=()):
    words = []
    j = i
    while j < len(T) and T[j]['pos'] in ('n', '其他') and (T[j]['l'] not in AUX | {'of', 'than', 'in', 'on', 'at', 'for', 'to', 'from', 'with', 'by', '?', ',', 'and', 'if', 'that', 'more', 'less', 'fewer', 'there', 'per', 'each', 'as'} | NPSTOP | set(stop)) and (T[j]['val'] is None) and (T[j]['l'] not in PRON1 | PRONG):
        if T[j]['l'] in ('the', 'a', 'an') and words:
            break
        if T[j]['l'] not in ('the', 'a', 'an') and T[j]['l'] not in TOTALW and (T[j]['w'] not in ("'s", "'")):
            words.append(T[j]['l'])
        j += 1
    words = [w for w in words if w not in ('the', 'a', 'an')]
    if j + 1 < len(T) and T[j]['l'] == 'of' and (not words or words[-1] in FILLERN):
        w2, j2 = np_at(T, j + 1 + (1 if j + 1 < len(T) and T[j + 1]['l'] in ('the', 'a', 'an', 'his', 'her', 'their') else 0))
        if w2:
            return (w2, j2)
    return (' '.join(words), j)

def last_person(prior_T):
    who = None
    for T in prior_T:
        k = 0
        while k < len(T):
            if is_name(T, k) and (not (k > 0 and is_name(T, k - 1))):
                who, k2 = name_at(T, k)
                k = max(k2, k + 1)
                continue
            k += 1
    return who.removesuffix("'s") if who else who

def name_at(T, j):
    if j < len(T) and T[j]['l'] in TITLES:
        j += 1
        if j < len(T) and T[j]['w'] == '.':
            j += 1
    if j < len(T) and is_name(T, j):
        nm = [T[j]['w'].lower()]
        k = j + 1
        while k < len(T) and T[k]['w'][:1].isupper() and (T[k]['val'] is None) and (nm[-1][-2:] != "'s"):
            nm.append(T[k]['w'].lower())
            k += 1
        if nm[-1].endswith("'s") and k < len(T):
            ws = []
            while k < len(T) and len(ws) < 3 and (T[k]['val'] is None) and (T[k]['pos'] != '符號') and (T[k]['l'] not in AUX | NPSTOP | {'to', 'of', 'in', 'on', 'at', 'for', 'and', 'than', 'with', 'by'}):
                ws.append(T[k]['l'])
                k += 1
            if ws:
                return (nm[0].removesuffix("'s") + "'s " + ' '.join(ws), k)
        return (' '.join(nm), k)
    return (None, j)

def is_name(T, j):
    t = T[j]
    lw = t['w'].lower()
    return bool(t['w'][:1].isupper() and t['val'] is None and (t['pos'] != '符號') and (lw not in A.NAMEBAD) and (lw not in A.TIMEW) and (lw not in QSTART) and (lw not in TITLES) and (lw not in ('i', 'if', 'when')) and (j > 0 or t['pos'] == 'n'))

def last_plural(prior_T):
    for T in reversed(prior_T):
        for t in reversed(T):
            if t['pos'] == 'n' and t['w'].lower().endswith('s') and (t['l'] != t['w'].lower()) and (t['l'] not in TIMEU):
                return t['l']
    return None
OWNPOS = {'have': (0, 1), 'change': (0, 1), 'times': (0, 2), 'differ': (0, 2), 'partof': None}

def owners_of(base, X):
    out = []
    for ln in base:
        m = A.LINE_RE.match(ln.strip())
        if not m:
            continue
        h, args = A.top_args(A.pieces(m.group(1)))
        pos = OWNPOS.get(h)
        if not pos or len(args) <= pos[1]:
            continue
        o, it = ((args[pos[0]] or '').strip().lower(), (args[pos[1]] or '').strip().lower())
        if not o or o in ('-', '?') or A.frac(o) is not None or ('(' in o):
            continue
        if A.B.same_unit(it, X) and o not in out:
            out.append(o)
    return out

def all_owners(base):
    out = []
    for ln in base:
        m = A.LINE_RE.match(ln.strip())
        if not m:
            continue
        h, args = A.top_args(A.pieces(m.group(1)))
        if args and args[0] and (h not in ('rate', 'price', 'ask')):
            o = args[0].strip().lower()
            if o not in out:
                out.append(o)
    return out

def resolve_owner(P, base):
    if not P:
        return P
    ow = all_owners(base)
    if P in ow:
        return P
    cands = []
    if "'s " in P:
        x, y = P.split("'s ", 1)
        cands += [y, f'{x} {y}', x, f"{x}'s {y}"]
    ws = P.split()
    cands += [ws[-1], ' '.join((w for w in ws if w.rstrip('.') not in TITLES))]
    for c in cands:
        if c in ow:
            return c
    return cands[0] if "'s " in P else P

def unit_in(text_T, pool):
    c = collections.Counter((t['l'] for T in text_T for t in T if t['l'] in pool))
    return c.most_common(1)[0][0] if c else None

def read_frame(sent, prior):
    T = tl(sent)
    k = q_span(T)
    if k is None:
        return (None, '無問詞')
    Q = T[k:]
    PT = [tl(s) for s in prior] + [T[:k]]
    sk = skeleton(Q)
    L = [t['l'] for t in Q]
    f = {'種': None, '主體': None, '對象': None, '物': None, '時點': 'now', '合計': bool(set(L) & TOTALW) or 'in all' in ' '.join(L), '前': k, '問段': ' '.join((t['w'] for t in Q))}
    if set(L) & STARTW and (not set(L) & NOWW):
        f['時點'] = 'start'
    i = 1
    w0 = L[0]
    if w0 == 'how' and len(L) > 1:
        w1 = L[1]
        if w1 in ('many', 'much'):
            i = 2
            if i < len(L) and L[i] in ('more', 'less', 'fewer', 'extra', 'additional'):
                f['差'] = L[i]
                i += 1
            if i < len(L) and L[i] in COMPAR:
                f['差'] = L[i]
                i += 1
                f['物'] = None
                item, j = (None, i)
                cu = COMPAR[L[i - 1]]
                item = unit_in([Q], cu) or unit_in(PT, cu) or ('year' if cu is TIMEU else None)
                if not item:
                    return (None, sk)
            else:
                item, j = np_at(Q, i)
            if not item and w1 == 'many' and (i < len(L)) and (L[i] in AUX):
                item = last_plural(PT)
                if not item:
                    return (None, sk)
                f['省略物'] = True
            if not item and w1 == 'much':
                item = None
                vv = next((t['l'] for t in Q[i:] if t['pos'] == 'v'), None)
                if vv in ('weigh',):
                    item = unit_in([Q], WEIGHTU) or unit_in(PT, WEIGHTU)
                elif vv not in MONEYV and (not any((t['l'] in MONEYN for t in Q))):
                    return (None, sk)
            f['物'] = item or None
            i = j
            if item and item.split()[-1] in ('money', 'dollar', 'cent') or (f['物'] is None and w1 == 'much'):
                f['錢'] = True
            f['種'] = '數量'
        elif w1 in ('long', 'old', 'far', 'fast', 'tall', 'big', 'heavy', 'often', 'deep', 'high', 'wide'):
            f['種'] = {'long': '時段', 'old': '年齡', 'far': '距離', 'tall': '距離', 'deep': '距離', 'high': '距離', 'wide': '距離', 'heavy': '重量'}.get(w1, '數量')
            if w1 == 'long':
                vs = {t['l'] for t in Q[2:] if t['pos'] == 'v'}
                if len(L) > 3 and L[2] == 'be' and (L[3] not in ('it',)) and (not vs & {'take', 'last', 'spend', 'need'}) and (not unit_in([Q], TIMEU)) and unit_in(PT, DISTU):
                    f['種'] = '距離'
            i = 2
        else:
            return (None, sk)
    elif w0 in ('what', 'which', 'calculate', 'find', 'determine', 'compute'):
        j = 1
        while j < len(L) and (L[j] in AUX or L[j] in ('the', 'a', 'an', 'combine', 'combined', 'average', 'his', 'her', 'their', 'is') or L[j] in TOTALW):
            j += 1
        item, j2 = np_at(Q, j)
        if not item:
            return (None, sk)
        f['種'] = '數量'
        f['物'] = item
        if item.split()[-1] in MONEYN:
            f['錢'] = True
        if j2 + 1 < len(L) and L[j2] in ('of', 'for'):
            nm, _ = name_at(Q, j2 + 1)
            if nm:
                f['主體'] = nm
            else:
                it2, _ = np_at(Q, j2 + 1)
                if it2 and item.split()[-1] in FILLERN | MONEYN:
                    f['物'] = it2 if item.split()[-1] in FILLERN else item
        i = j2
    else:
        return (None, sk)
    j = i
    while j < len(L) and L[j] in AUX:
        j += 1
    sub_ok = j > i
    if not sub_ok and i + 1 < len(L) and (L[i] in PRON1 | PRONG or name_at(Q, i)[0]):
        _, e = name_at(Q, i)
        e = e if e > i else i + 1
        if e < len(L) and (L[e] in AUX or Q[e]['pos'] == 'v'):
            sub_ok = True
    if sub_ok and j < len(L):
        if L[j] == 'there':
            f['存在'] = True
            j += 1
        else:
            nm, j2 = name_at(Q, j)
            if nm and nm.endswith("'s") and (j2 < len(L)) and (Q[j2]['pos'] == 'n'):
                it, j2 = np_at(Q, j2)
                nm = it or nm.removesuffix("'s")
            if not nm and L[j] in ('his', 'her', 'their', 'my') and (j + 1 < len(L)) and (Q[j + 1]['pos'] == 'n'):
                it, j2 = np_at(Q, j + 1)
                nm = it or None
            if nm:
                f['主體'] = nm
                j = j2
                if j + 1 < len(L) and L[j] == 'and':
                    k2 = j + 1 + (1 if L[j + 1] in ('his', 'her', 'their', 'the', 'my') else 0)
                    nm2, j3 = name_at(Q, k2)
                    if not nm2 and k2 < len(L) and (Q[k2]['pos'] == 'n'):
                        nm2, j3 = np_at(Q, k2)
                    if nm2:
                        f['團列'] = [nm, nm2.removesuffix("'s")]
                        j = j3
            elif L[j] in PRON1:
                f['主體'] = last_person(PT)
                f['代'] = L[j]
                j += 1
            elif L[j] in PRONG:
                f['團'] = L[j]
                j += 1
            elif L[j] in ('the', 'a', 'an', 'each', 'every') or Q[j]['pos'] == 'n':
                it, j2 = np_at(Q, j + (1 if L[j] in ('the', 'a', 'an') else 0))
                if L[j] in ('each', 'every'):
                    f['每'] = it
                elif it and it not in TOTALW:
                    f['主體名詞'] = it
                j = j2
    for t in Q[j:]:
        if t['pos'] == 'v':
            f['動'] = t['l']
            break
    if j < len(L) and L[j] in ('in', 'on', 'at') and (j > i) and (L[j - 1] == 'be'):
        f['存在'] = True
    if f.get('團') == 'it' and f.get('動') in ('take', 'cost'):
        a = L.index(f['動'], j) + 1 if f['動'] in L[j:] else len(L)
        if a < len(L):
            nm, a2 = name_at(Q, a)
            if nm and nm.endswith("'s") and (a2 < len(L)) and (Q[a2]['pos'] == 'n'):
                nm = np_at(Q, a2)[0] or nm.removesuffix("'s")
            if nm:
                f['主體'] = nm
            elif L[a] in PRON1:
                f['主體'] = last_person(PT)
            if f.get('主體'):
                f.pop('團')
    if not f.get('主體') and f.get('存在'):
        for a in range(j, len(L) - 1):
            if L[a] in ('in', 'on', 'at'):
                b = a + 1 + (1 if L[a + 1] in ('the', 'a', 'an', 'his', 'her', 'their') else 0)
                nm, b2 = name_at(Q, b)
                if nm and nm.endswith("'s") and (b2 < len(L)) and (Q[b2]['pos'] == 'n'):
                    it = np_at(Q, b2)[0] or nm.removesuffix("'s")
                elif nm:
                    it = nm
                else:
                    it = np_at(Q, b)[0]
                if it and it not in TOTALW:
                    f['主體名詞'] = it
                break
    if f.get('動') in MONEYV and (f['物'] is None or f.get('錢')):
        f['錢'] = True
    tk = None
    if 'than' in L:
        tk = L.index('than') + 1
    elif 'compare' in L and L.index('compare') + 1 < len(L) and (L[L.index('compare') + 1] in ('to', 'with')):
        tk = L.index('compare') + 2
    if tk is not None:
        a = tk
        nm, _ = name_at(Q, a)
        if nm:
            f['對象'] = nm
        elif a < len(L) and L[a] in PRON1:
            f['對象'] = last_person(PT)
        else:
            it, _ = np_at(Q, a + (1 if a < len(L) and L[a] in ('the',) else 0))
            f['對象'] = it or None
    if f['種'] == '時段':
        f['物'] = unit_in([Q], TIMEU) or unit_in(PT, TIMEU)
    elif f['種'] == '距離':
        f['物'] = unit_in([Q], DISTU) or unit_in(PT, DISTU)
    elif f['種'] == '年齡':
        f['物'] = 'year'
    elif f['種'] == '重量':
        f['物'] = unit_in([Q], WEIGHTU) or unit_in(PT, WEIGHTU)
    hw = f['物'].split()[-1] if f['物'] else None
    if hw in ('time',):
        f['物'] = unit_in([Q], TIMEU) or unit_in(PT, TIMEU)
    elif hw in ('weight',):
        f['物'] = unit_in([Q], WEIGHTU) or unit_in(PT, WEIGHTU)
    elif hw in ('height', 'length', 'distance', 'difference') and f['物'] not in ('age difference',):
        f['物'] = unit_in([Q], DISTU) or unit_in(PT, DISTU)
    elif hw in ('experience', 'age'):
        f['物'] = unit_in([Q], TIMEU) or 'year'
    elif f['物'] in ('year old',):
        f['物'] = 'year'
        f['種'] = '年齡'
    if f['種'] == '年齡':
        for a in range(len(Q) - 1):
            if Q[a]['val'] is not None and L[a + 1] == 'year':
                tail = L[a + 2:a + 4]
                if 'ago' in tail:
                    f['位移'] = -Q[a]['val']
                elif 'from' in tail or (a > 0 and L[a - 1] in ('in', 'after')):
                    f['位移'] = Q[a]['val']
    sus = []
    if any((t['val'] is not None for t in Q)) and '位移' not in f:
        sus.append('問段帶數')
    if set(L) & {'per', 'average', 'every', 'each'} and (not f.get('每')):
        sus.append('每／平均')
    if f.get('差') and (not f.get('對象')):
        sus.append('more沒對象')
    f['疑'] = sus
    if f.get('錢'):
        f['物'] = 'usd' if not f['物'] or f['物'].split()[-1] in MONEYN | {'money', 'dollar'} else f['物']
    if f['物'] and f['物'].split()[-1] in ('cent',):
        f['物'] = 'cent'
    if not f['物']:
        return (None, sk)
    return (f, sk)

def skeleton(Q):
    out = []
    for k, t in enumerate(Q):
        l = t['l']
        if t['val'] is not None:
            e = '〈數〉'
        elif is_name(Q, k) or (k > 0 and out and (out[-1] == '〈人〉') and t['w'][:1].isupper()):
            e = '〈人〉'
        elif l in PRON1:
            e = '〈代〉'
        elif l in PRONG:
            e = '〈團〉'
        elif t['pos'] == 'n' and l not in TOTALW and (l not in NOWW) and (l not in STARTW) and (l not in MONEYN) and (l not in TIMEU) and (l not in DISTU):
            e = '〈物〉'
        elif l in ('the', 'a', 'an'):
            continue
        else:
            e = l
        if out and out[-1] == e and (e in ('〈物〉', '〈人〉')):
            continue
        out.append(e)
    return ' '.join(out)
KINDS = ['擁有', '擁有起', '差', '數量', '錢擁有', '團擁有', '團合計', '缺額', '每', '年齡', '前人擁有']

def coarse(sk):
    keep = {'how', 'many', 'much', 'more', 'less', 'fewer', 'than', 'do', 'be', 'have', 'will', 'would', 'can', 'could', 'must', 'should', 'need', 'to', 'of', 'in', 'on', 'for', 'at', 'each', 'every', 'per', 'all', 'total', 'left', 'now', 'there', 'and', 'what', 'which', 'it', 'altogether', 'combined', 'together', 'average', 'after', 'before', 'from', 'with', 'by', '?', ',', '.', 'money', 'year', 'old', 'long', 'far', 'compare', 'ago'}
    return ' '.join((e if e.startswith('〈') or e in keep or e in TIMEU or (e in DISTU) or (e in MONEYN) else '〈動〉' for e in sk.split()))

def q(s):
    return '"' + s.replace('"', "'") + '"'

def sig(f):
    X = f['物'] or ''
    cls = 'usd' if X in ('usd', 'cent') else '時' if X in TIMEU else '長' if X in DISTU else '重' if X in WEIGHTU else '物'
    fl = [k for k in ('合計', '團', '存在', '錢', '代', '省略物', '差', '每', '團列') if f.get(k)]
    if f.get('時點') == 'start':
        fl.append('起')
    if f.get('對象'):
        fl.append('對象')
    who = '主' if f.get('主體') else '名' if f.get('主體名詞') else '無'
    return f"框:{f['種']}|{cls}|{who}|{'+'.join(fl)}|{'+'.join(f['疑'])}"

def targets(f, base=()):
    X, P, desc = (f['物'], f.get('主體') or f.get('主體名詞'), q(f['問段']))
    P = resolve_owner(P, base)
    f = dict(f, 對象=resolve_owner(f.get('對象'), base), 團列=[resolve_owner(x, base) for x in f.get('團列') or []] or None)
    out = []
    ow = [o for o in owners_of(base, X) if o not in TOTALW]
    grp = f.get('團') or not P or (f.get('合計') and (P or '').lower() not in ow)
    if grp and (not f.get('團列')) and (not f.get('差')):
        if len(ow) >= 2:
            out.append(('團合計', f"partof(?, [{', '.join(ow)}], {X})"))
        elif len(ow) == 1 and ow[0] != (P or '').lower():
            out.append(('團擁有', f"have({ow[0]}, {X}, ?, {f['時點']})"))
    if f['種'] == '年齡' and P:
        sh = f.get('位移')
        if sh:
            out.append(('年齡', f"age({P}, {('+' if sh > 0 else '-')}{A.fstr(abs(sh))})"))
    if f.get('差') and f.get('對象') and P:
        out.append(('差', f"differ({P}, {f['對象']}, {X}, ?)"))
    if f.get('差') and (not f.get('對象')) and P:
        out.append(('缺額', f'shortfall({P}, {X})'))
    if f.get('團列'):
        out.append(('團合計', f"partof(?, [{', '.join(f['團列'])}], {X})"))
    if f.get('每'):
        out.append(('每', f"each({f['每']}, {X}, ?)"))
    if P:
        out.append(('擁有', f"have({P}, {X}, ?, {f['時點']})"))
    out.append(('數量', f'quantity(?, {X}, {desc})'))
    if P and f['時點'] == 'now':
        out.append(('擁有起', f'have({P}, {X}, ?, start)'))
    if f.get('錢') and P and (X != 'usd'):
        out.append(('錢擁有', f'have({P}, usd, ?, now)'))
    if f.get('團') or (f.get('合計') and (not P)):
        lp = f.get('前人')
        if lp:
            out.append(('前人擁有', f'have({lp}, {X}, ?, now)'))
    if f['合計'] and P and (not f.get('團列')):
        out.sort(key=lambda kv: {'團合計': 0, '年齡': 0, '差': 0, '數量': 1, '擁有': 2}.get(kv[0], 3))
    return out

def ask_line(tgt, sent, n):
    return f'ask({tgt}). "{sent}" #{n}'

def ds_fact_lines(d, qn):
    return [ln for ln in d['lines'] if not ln.startswith('ask(')]

def try_solve(lines):
    return A.solve_cached(lines)

def build_v1(tr, D):
    freq = collections.Counter()
    for pid in tr:
        for s in D[pid]['句']:
            T = A.norm(s, D[pid]['名'])
            for t in set((x['key'] for x in T)) | set((x['vk'] for x in T if x['vk'])):
                freq[t] += 1
    rules = A.build_rules(tr, D)
    A.precision(rules, tr, D, freq)
    for k, r in enumerate(rules):
        r.id = f'S344-{k:04d}'
        r.swap = A.counter_tests(r) if r.hits and r.right / r.hits >= A.MIN_PREC else None
        r.ok = bool(r.hits >= A.MIN_OCC and r.right / r.hits >= A.MIN_PREC and (r.swap is not None) and all((v is None or v == 1 for v in r.swap.values())))
    good = [r for r in rules if r.ok]
    good.sort(key=lambda r: (-r.right, r.level))
    for k, r in enumerate(good, 1):
        r.id = f'S344-{k:03d}'
    sk_hit = sk_ok = 0
    for pid, n, s, ci, ct, L, ctx in A.clause_iter(tr, D):
        if A.skip_like(ct):
            sk_hit += 1
            sk_ok += len(L) == 0 or A.equivalent(D[pid], n, L, [])
    return (good, A.Index(good, freq), sk_ok / max(sk_hit, 1) >= A.MIN_PREC)

def qindex(d):
    for ln in d['lines']:
        if ln.startswith('ask('):
            return int(ln.rsplit('#', 1)[1])
    return len(d['句'])

def main():
    t0 = time.time()
    A.US = A.unitset()
    raw = json.loads(A.DATA.read_text(encoding='utf-8'))['題']
    gold = {}
    for x in A.ANS.read_text(encoding='utf-8').splitlines():
        if x.strip():
            r = json.loads(x)
            gold[r['id']] = A.frac(r.get('answer', r.get('gold')))
    D = {}
    for pid, d in raw.items():
        D[pid] = {'id': pid, '句': d['句'], '行': A.parse_problem_lines(d['lines']), 'lines': d['lines'], '名': A.problem_names(d['句']), '標答': gold[pid]}
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = A.split_ids(ids)
    print(f'題 {len(ids)}：學 {len(tr)}／驗 {len(te)}', flush=True)
    F = {}
    for pid in ids:
        d = D[pid]
        n = qindex(d)
        s = d['句'][n - 1]
        f, sk = read_frame(s, d['句'][:n - 1])
        if f is not None:
            f['前人'] = last_person([tl(x) for x in d['句'][:n - 1]] + [tl(s)[:f['前']]])
        F[pid] = (n, s, f, sk)

    def eval_ds(pid, kinds_only=None):
        n, s, f, sk = F[pid]
        d = D[pid]
        res = {}
        if f is None:
            return res
        base = ds_fact_lines(d, n)
        for kind, tgt in targets(f, base):
            if kinds_only and kind not in kinds_only:
                continue
            v, why = try_solve(base + [ask_line(tgt, s, n)])
            res[kind] = (tgt, None if v is None else A.fstr(v), why, v is not None and v == d['標答'])
        return res
    learn = {}
    for c, pid in enumerate(tr):
        learn[pid] = eval_ds(pid)
        if c % 200 == 0:
            print(f'  學 {c}/{len(tr)} {time.time() - t0:.0f}s', flush=True)
    qrules = []
    LEVELS = (('細', lambda pid: F[pid][3]), ('粗', lambda pid: coarse(F[pid][3])), ('框', lambda pid: sig(F[pid][2])))
    for lev, keyf in LEVELS:
        bysk = collections.defaultdict(list)
        for pid in tr:
            if F[pid][2] is not None:
                bysk[keyf(pid)].append(pid)
        for sk, pids in bysk.items():
            if len(pids) < MIN_OCC:
                continue
            best = None
            for kind in KINDS:
                okn = sum((1 for p in pids if learn[p].get(kind, (0, 0, 0, False))[3]))
                ans = sum((1 for p in pids if kind in learn[p] and learn[p][kind][1] is not None))
                if okn and (best is None or (okn, -ans) > (best[1], -best[2])):
                    best = (kind, okn, ans)
            if best and best[1] >= MIN_OCC and (best[1] / best[2] >= MIN_AGREE):
                ex = []
                for p in pids:
                    t_ = learn[p].get(best[0])
                    if t_ and t_[3] and (len(ex) < 3):
                        ex.append({'題號': p, '問句': F[p][1], '未知數定義': t_[0], '值': t_[1]})
                qrules.append({'骨架層級': lev, '骨架': sk, '定義種': best[0], '出現': len(pids), '有答': best[2], '答對': best[1], '一致率（有答中答對）': round(best[1] / best[2], 3), '例': ex})
    qrules.sort(key=lambda r: ('細粗框'.index(r['骨架層級']), -r['答對']))
    for k, r in enumerate(qrules, 1):
        r['id'] = f'S344-Q{k:02d}'
    QR = {(r['骨架層級'], r['骨架']): r for r in qrules}
    print(f"問句規則 {len(qrules)} 條（{dict(collections.Counter((r['骨架層級'] for r in qrules)))}） {time.time() - t0:.0f}s", flush=True)

    def rule_of(pid):
        for lev, keyf in LEVELS:
            r = QR.get((lev, keyf(pid)))
            if r:
                return r
        return None

    def choose(pid, fallback, strict=False, base=None):
        n, s, f, sk = F[pid]
        if f is None:
            return []
        ts = targets(f, ds_fact_lines(D[pid], n) if base is None else base)
        r = rule_of(pid)
        if r:
            ts = [kv for kv in ts if kv[0] == r['定義種']] + [kv for kv in ts if kv[0] != r['定義種']]
        elif strict or f['疑']:
            return []
        return ts if fallback else ts[:1]
    good, idx, skip_on = build_v1(tr, D)
    print(f"v1 骨架 {len(good)} 條；通用跳過 {('收' if skip_on else '不收')} {time.time() - t0:.0f}s", flush=True)
    LAY = {'句型', '知識', '組合'}
    PURE = {}

    def pure_base(pid, mixed):
        key = (pid, mixed)
        if key in PURE:
            return PURE[key]
        d = D[pid]
        n, s, f, sk = F[pid]
        sents = list(d['句'][:n - 1])
        if not mixed and f is not None:
            pre_part = ' '.join((t['w'] for t in tl(s)[:f['前']])).strip(' ,')
            if pre_part and any((A.is_bad(t) for t in A.norm(pre_part, d['名']))):
                sents.append(pre_part)
        lines, per, gaps = A.read_problem(sents, d['名'], idx, skip_on, LAY)
        if len(sents) == n:
            lines = [re.sub('"[^"]*" #%d$' % n, f'"{s}" #{n}', ln) for ln in lines]
        if mixed:
            lines = lines + [ln for ln in d['lines'] if not ln.startswith('ask(') and ln.rstrip().endswith(f'#{n}')]
        PURE[key] = (lines, gaps)
        return PURE[key]

    def run(pid, mode, fallback, strict=False):
        d = D[pid]
        n, s, f, sk = F[pid]
        if mode == 'DS':
            base, gaps = (ds_fact_lines(d, n), 0)
        else:
            base, gaps = pure_base(pid, mode == '混')
        ts = choose(pid, fallback, strict, base)
        if not ts:
            return {'判': '拒', '理由': '問句讀不出' if f is None else '疑點：' + '、'.join(f['疑']) if f['疑'] else '沒有學到的規則', '骨架': sk}
        if gaps:
            return {'判': '拒', '理由': f'陳述缺 {gaps} 句', '定義': ts[0][1]}
        why0 = None
        for kind, tgt in ts:
            v, why = try_solve(base + [ask_line(tgt, s, n)])
            if v is not None:
                return {'判': '對' if v == d['標答'] else '錯', '值': A.fstr(v), '標答': A.fstr(d['標答']), '定義': tgt, '種': kind, '規則': (rule_of(pid) or {}).get('id')}
            why0 = why0 or why
        return {'判': '拒', '理由': why0, '定義': ts[0][1]}
    res = {'作者': WHO, '日期': '2026-11-27', '學': len(tr), '驗': len(te), '問句規則數': len(qrules), '程式腦': A.hashlib.sha1((A.INFO / '程式腦.py').read_bytes()).hexdigest()[:8], 'v1骨架': len(good)}
    MODEN = {'DS': '陳述DeepSeek＋問句新讀', '純': '純程式', '混': '混合（v1讀陳述＋問句句的事實用DeepSeek＋問句新讀）'}
    for part, pids in (('學', tr), ('驗', te)):
        rd = sum((1 for p in pids if F[p][2] is not None))
        res[f'{part}_問句讀出（框）'] = f'{rd}/{len(pids)}'
        res[f'{part}_問句讀出（交出未知數，預設）'] = f'{sum((1 for p in pids if choose(p, False)))}/{len(pids)}'
        res[f'{part}_問句讀出（交出未知數，嚴格）'] = f'{sum((1 for p in pids if choose(p, False, True)))}/{len(pids)}'
        for mode in ('DS', '純', '混'):
            for strict in (False, True):
                for fb in (False, True):
                    c = collections.Counter()
                    per = {}
                    for p in pids:
                        r = run(p, mode, fb, strict)
                        c[r['判']] += 1
                        per[p] = r
                    key = f"{part}_{MODEN[mode]}_{('嚴格' if strict else '預設')}_{('拒答換下一個' if fb else '單一定義')}"
                    res[key] = dict(c)
                    if not fb and mode != '混':
                        res.setdefault('逐題', {})[key] = per
                    print(key, dict(c), f'{time.time() - t0:.0f}s', flush=True)
    miss = collections.Counter((F[p][3] for p in te if F[p][2] is None))
    res['驗收讀不出骨架前20'] = miss.most_common(20)
    res['驗收讀出種類'] = dict(collections.Counter((choose(p, False)[0][0] for p in te if choose(p, False))))
    ex = []
    per = res['逐題']['驗_陳述DeepSeek＋問句新讀_預設_單一定義']
    for p in te:
        r = per[p]
        if r['判'] == '對' and len(ex) < 6:
            n, s, f, sk = F[p]
            dsask = next((ln for ln in D[p]['lines'] if ln.startswith('ask(')))
            ex.append({'題號': p, '問句': s, '骨架': sk, '未知數定義': r['定義'], '規則': r.get('規則'), 'DeepSeek原ask': dsask.split(' "')[0], '值': r['值'], '標答': r['標答']})
    res['例'] = ex
    res['錯例'] = [{'題號': p, **per[p], '問句': F[p][1]} for p in te if per[p]['判'] == '錯'][:10]
    res['秒'] = round(time.time() - t0)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    RULES_OUT.write_text(json.dumps({'_meta': {'作者': WHO, '日期': '2026-11-27', '說明': __doc__, '過關': f'學習集骨架出現≥{MIN_OCC}、同一種未知數定義算出標答 ≥{MIN_AGREE:.0%}'}, '規則': qrules}, ensure_ascii=False, indent=1), encoding='utf-8')
    vs = collections.defaultdict(collections.Counter)
    for p, r in res['逐題']['驗_陳述DeepSeek＋問句新讀_嚴格_單一定義'].items():
        if r.get('規則'):
            vs[r['規則']][r['判']] += 1
    register(qrules, vs)
    print(json.dumps({k: v for k, v in res.items() if k not in ('逐題', '例', '錯例', '驗收讀不出骨架前20')}, ensure_ascii=False, indent=1))
    print(f'{time.time() - t0:.0f}s')

def register(qrules, vstat):
    reg = A.KB / '規則登記.json'
    doc = json.loads(reg.read_text(encoding='utf-8'))
    keep = [r for r in doc['規則'] if not str(r.get('id', '')).startswith('S344-Q')]
    new = []
    for r in qrules:
        v = vstat.get(r['id'], {})
        new.append({'id': r['id'], '類型': '句型', '內容': {'種類': '問句→未知數', '骨架層級': r['骨架層級'], '骨架': r['骨架'], '未知數定義種': r['定義種'], '說明': '問句只指出未知數 x 是哪個量（誰／什麼／哪個時點），不帶算法；算法交程式腦（）', '比對': '吸收讀題\\問句未知數.py read_frame＋targets（細→粗→框）'}, '來源': '自動補', '版本': 1, '開關': '開', '依賴': [], '狀態': '未審', '統計': {'學習集出現': r['出現'], '學習集有答': r['有答'], '學習集答對': r['答對'], '一致率（有答中答對）': r['一致率（有答中答對）'], '驗收（陳述DeepSeek＋嚴格）': dict(v), '量測': f'11-27｜{WHO}｜問句未知數.py（學 80%＝1,263 題，驗 20%＝314 題，同 v1 切法）'}, '審查卡': {'觸發線索': r['骨架'], '反線索': '框有疑點（問段帶數、每／平均、more 沒對象）且沒有學到的規則 → 拒', '例': r['例']}})
    doc['規則'] = keep + new
    doc['_meta']['S344-Q'] = f'11-27｜{WHO}｜問句＝未知數 {len(new)} 條（類型＝句型）'
    reg.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'規則登記：S344-Q {len(new)} 條（其他 {len(keep)} 條不動）', flush=True)
if __name__ == '__main__':
    main()
