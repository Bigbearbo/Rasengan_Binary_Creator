# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MOD / '資訊句'))
import 前端 as FE
import 讀題_LLM as R
import 程式腦
R.use_prompt('v3')
NEGW = {'fewer', 'less', 'younger', 'shorter', 'cheaper', 'lighter', 'smaller', 'lower', 'slower'}
DROP = {'the', 'a', 'an', 'of', 'his', 'her', 'their', 'its', 'my', 'our', 'your', 'this', 'that', 'these', 'those', 'each', 'every', 'per', 'some', 'many', 'much', 'more', 'how', 'what', 'which', 'all', 'total', 'in'}

def groups(toks, slots, k, role):

    def collect(only_k):
        out, cur = ([], [])
        for i, (t, s) in enumerate(zip(toks, slots)):
            if s == role and (not only_k or t['子句'] == k):
                cur.append(i)
            elif cur:
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
        return out
    return collect(True) or collect(False)

def ent_text(toks, idx, ctx):
    ws = []
    for i in idx:
        t = toks[i]
        if t['原字'] == '$' or t['原形'] in ('dollar', 'money', 'buck'):
            return 'usd'
        if t['原形'] in FE.PRON:
            return ctx.get('last_person') or '-'
        if t['原形'] in DROP or t['原字'] in (',', '.', '?', "'s", '’s'):
            continue
        w = t['原字'].lower() if _is_person(t) else t['原形']
        w = w.replace("'s", '').replace('’s', '')
        ws.append(w)
    return ' '.join(ws) if ws else None

def num_text(toks, idx):
    for i in idx:
        t = toks[i]
        if t['值'] is not None:
            v = Fraction(t['值'])
            if i + 1 < len(toks) and (toks[i + 1]['原字'] == '%' or toks[i + 1]['原形'] == 'percent'):
                return f"{t['值']}/100" if v.denominator == 1 else str(v / 100)
            return t['值'] if '/' not in t['值'] else t['值']
    return None

def line_one(con, sign, toks, slots, k, ctx, window=None):
    g = lambda r: groups(toks, slots, k, r)
    E = lambda r, j=0: ent_text(toks, g(r)[j], ctx) if len(g(r)) > j else None
    V = lambda r, j=0: num_text(toks, g(r)[j]) if len(g(r)) > j else None
    subj, obj, unit, base = (E('主體'), E('物'), E('單位'), E('基準'))
    val = V('值')
    neg_cl = any((t['原形'] in NEGW and t['子句'] == k and (window is None or window[0] <= i < window[1]) for i, t in enumerate(toks)))
    if con.startswith('ask:'):
        c = con[4:]
        if not (obj or unit):
            hm = [i for i, t in enumerate(toks) if t['原形'] in ('many', 'much') and i > 0 and (toks[i - 1]['原形'] == 'how')]
            if hm:
                nx = [i for i in range(hm[0] + 1, len(toks)) if (toks[i]['槽'] or '').startswith(('〈物', '〈單位'))]
                if nx:
                    obj = ent_text(toks, [nx[0]], ctx)
            if not (obj or unit) and ctx.get('accounts'):
                obj = ctx['accounts'][-1][1]
        if subj is None and obj and (c == 'have'):
            ss = {a for a, o in ctx.get('accounts', []) if o == obj}
            if len(ss) == 1:
                subj = ss.pop()
        if c == 'have':
            tp = 'start' if any((t['原形'] in ('first', 'originally', 'initially', 'begin', 'beginning') for t in toks)) else 'now'
            return f"ask(have({subj or '-'}, {obj or unit or '-'}, ?, {tp}))" if obj or unit else None
        if c == 'partof':
            parts = [ent_text(toks, x, ctx) for x in g('基準')]
            parts = [p for p in parts if p]
            if len(parts) < 2 and subj:
                parts = [subj] + parts
            return f"ask(partof(?, [{', '.join(parts)}], {obj or unit}))" if len(parts) >= 2 and (obj or unit) else None
        if c == 'differ':
            return f"ask(differ({subj}, {base}, {obj or unit or '-'}, ?))" if subj and base else None
        if c == 'quantity':
            return f'ask(quantity(?, {unit or obj}, {obj or unit}))' if unit or obj else None
        return None
    if val is None and con not in ('partof',):
        return None
    if con == 'have':
        tp = 'now' if any((t['原形'] in ('left', 'remain', 'remaining', 'now') and t['子句'] == k for t in toks)) else 'start'
        return f"have({subj or '-'}, {obj or unit}, {val}, {tp})" if obj or unit else None
    if con == 'change':
        v = f'neg({val})' if sign else val
        return f"change({subj or ctx.get('last_person') or '-'}, {obj or unit}, {v}, -)" if obj or unit else None
    if con == 'transfer':
        subj = subj or ctx.get('last_person')
        return f'transfer({subj}, {base}, {obj or unit}, {val}, -)' if subj and base and (obj or unit) else None
    if con == 'differ':
        v = f'-{val}' if neg_cl and (not str(val).startswith('-')) else val
        return f"differ({subj}, {base}, {obj or unit or '-'}, {v})" if subj and base else None
    if con == 'times':
        return f"times({subj}, {base}, {obj or unit or '-'}, {val})" if subj and base else None
    if con == 'rate':
        return f"rate({subj or '-'}, {obj or ('usd' if any((t['原字'] == '$' for t in toks)) else None)}, {val}, {unit or base})" if (obj or any((t['原字'] == '$' for t in toks))) and (unit or base) else None
    if con == 'price':
        return f'price({obj}, {val}, {unit or obj})' if obj else None
    if con == 'partof':
        parts = [p for p in (ent_text(toks, x, ctx) for x in g('基準')) if p]
        return f"partof({subj or '-'}, [{', '.join(parts)}], {obj or unit})" if len(parts) >= 2 and (obj or unit) else None
    if con == 'quantity':
        return f'quantity({val}, {unit or obj}, {obj or unit})' if unit or obj else None
    if con == 'share':
        return f"share({subj or '-'}, {obj or unit}, {val})" if obj or unit else None
    if con in ('buy', 'sell'):
        pv = V('基準') or V('值', 1)
        if not (obj and pv):
            return None
        who = subj or ctx.get('last_person') or '-'
        return f'buy({who}, {obj}, {val}, price({obj}, {pv}, {obj}))' if con == 'buy' else f'sell({who}, {obj}, {val}, {pv})'
    if con == 'cost':
        return f"cost({subj or ctx.get('last_person') or '-'}, {obj or '-'}, {val})"
    if con == 'duration':
        return f"duration({subj or ctx.get('last_person') or '-'}, {obj or 'activity'}, {val}, {unit})" if unit else None
    if con == 'each':
        return f"each({subj or '-'}, {obj or unit}, {val})" if obj or unit else None
    return None
MULTI = {'have', 'change', 'transfer', 'rate', 'price', 'cost', 'differ', 'times', 'each', 'share', 'quantity'}

def line_for(con, sign, toks, slots, k, ctx):
    vg = groups(toks, slots, k, '值')
    if con.startswith('ask:') or con not in MULTI or len(vg) <= 1:
        l = line_one(con, sign, toks, slots, k, ctx)
        return [l] if l else []
    out = []
    others = {r: groups(toks, slots, k, r) for r in ('主體', '物', '單位', '基準')}
    for j, v in enumerate(vg):
        loc = ['無'] * len(slots)
        for i in v:
            loc[i] = '值'
        nxt_v = vg[j + 1][0] if j + 1 < len(vg) else 10 ** 9
        for r, gs in others.items():
            if not gs:
                continue
            if r == '主體':
                before = [x for x in gs if x[-1] < v[0]]
                pick = before[-1] if before else gs[0]
            else:
                after = [x for x in gs if v[-1] < x[0] < nxt_v]
                before = [x for x in gs if x[-1] < v[0]]
                pick = after[0] if after else before[-1] if before else gs[0]
            for i in pick:
                loc[i] = r
        l = line_one(con, sign, toks, loc, k, ctx, window=(v[0], nxt_v))
        if l:
            out.append(l)
    return out

def _is_person(t):
    s = t.get('槽') or ''
    return s.startswith('〈人')
FE.SLOTTYPE_IS_PERSON = _is_person

def _nums_in(line):
    out = set()
    for m in re.findall('(?<![a-z])-?\\d+(?:\\.\\d+)?(?:/\\d+)?', line):
        try:
            out.add(abs(Fraction(m)))
        except Exception:
            pass
    return out

def assemble(P, pick):
    ctx = {'accounts': []}
    lines_by_n = collections.OrderedDict()
    trace = []
    for row in P['列']:
        toks = row['tok']
        n = row['n']
        for k in range(max(1, row['子句數'])):
            got = pick(n, k)
            if got is None:
                continue
            con, sign, slots = got
            src = ' '.join((t['原字'] for t in toks if t['子句'] == k)).replace('"', "'")
            if con == 'none':
                lines = []
            elif con == 'unread':
                lines = [f'unread("{src}", 小網路判 unread)']
            else:
                lines = line_for(con, sign, toks, slots, k, ctx) or [f'unread("{src}", 小網路讀不出 {con})']
            for l in lines:
                m = re.match('(have|change|transfer)\\(([^,()]+), ([^,()]+)(?:, ([^,()]+))?', l)
                if m:
                    ctx['accounts'].append((m.group(2), m.group(3) if m.group(1) != 'transfer' else m.group(4)))
            lines_by_n.setdefault(n, []).extend(lines)
            trace.append({'n': n, 'k': k, '概念': con, '行': lines})
        used = set()
        for l in lines_by_n.get(n, []):
            used |= _nums_in(l)
        miss = []
        for i, t in enumerate(toks):
            if t['值'] is None or t['槽'] != '〈數〉' or t['原形'] == 'one':
                continue
            v = Fraction(t['值'])
            pct = i + 1 < len(toks) and toks[i + 1]['原字'] == '%'
            if v not in used and (not (pct and v / 100 in used)):
                miss.append(t['原字'])
        if miss and (not any((l.startswith('unread(') for l in lines_by_n.get(n, [])))):
            s_ = row['原句'].replace('"', "'")
            lines_by_n.setdefault(n, []).append(f'''unread("{s_}", 數 {'、'.join(miss)} 沒有讀進資訊句)''')
        for t in toks:
            if _is_person(t):
                ctx['last_person'] = t['原字'].lower().replace("'s", '').replace('’s', '')
    reply = chr(10).join((f'#{n}: {l}' for n, ls in lines_by_n.items() for l in ls))
    return (reply, trace)
VALUE_WORDS = {'twice', 'half', 'double', 'triple', 'thrice', 'doubled', 'tripled'}

def solve(P, reply):
    sents = P['句']
    objs, rows = R.build(sents, reply)
    try:
        r = 程式腦.solve(objs)
    except Exception as ex:
        r = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': f'例外：{type(ex).__name__}: {ex}'}
    if r['status'] == 'ok':
        pre = set()
        for m in re.findall('-?[0-9]+(?:[.][0-9]+)?(?:/[0-9]+)?', str(r.get('prefix') or '')):
            pre.add(abs(Fraction(m)))
        lost = []
        for row in P['列']:
            if row['原句'].rstrip().endswith('?') and (not any((t['原形'] in ('if',) for t in row['tok']))):
                continue
            for i, t in enumerate(row['tok']):
                if t['值'] is None or t['原形'] == 'one' or (t['槽'] != '〈數〉' and t['原形'] not in VALUE_WORDS):
                    continue
                v = abs(Fraction(t['值']))
                if v not in pre and v / 100 not in pre and (v != 1):
                    lost.append(t['原字'])
        if lost:
            r = dict(r, status='refused', value=None, 拒答原因=f"題中的數沒用到：{', '.join(lost[:3])}")
        elif Fraction(str(r['value'])) < 0:
            r = dict(r, status='refused', value=None, 拒答原因=f"負數答案：{r['value']}")
    if r['status'] == 'ok':
        miss = R.unused_literals(sents, objs, r['prefix'])
        if miss:
            r = dict(r, status='refused', value=None, 拒答原因=f"有字面數沒用到：{', '.join(map(str, miss[:3]))}")
        else:
            uf = R.unused_fact(objs, r['value'])
            if uf:
                r = dict(r, status='refused', value=None, 拒答原因=f'有資訊句沒用到：{uf}')
            elif Fraction(r['value']).denominator != 1:
                r = dict(r, status='refused', value=None, 拒答原因=f"非整數答案：{r['value']}")
    try:
        lines = R.解析.render(objs, '英')
    except Exception:
        lines = []
    return {'status': r['status'], 'value': r.get('value'), 'prefix': r.get('prefix'), '拒答原因': r.get('拒答原因'), '資訊句': lines}

def judge(res, gold):
    if res['status'] != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(res['value'])) == Fraction(str(gold)) else '錯'
    except Exception:
        return '錯'

def main():
    stage = int(sys.argv[sys.argv.index('--階') + 1]) if '--階' in sys.argv else 5
    d = json.loads((HERE / '資料.json').read_text(encoding='utf-8'))
    C = d['meta']['概念']
    pr = json.loads((HERE / f'預測_階{stage}.json').read_text(encoding='utf-8'))
    netp = {(x['id'], x['n'], x['k']): x for sp in ('驗收', '調參') for x in pr[sp]}
    qp = {}
    qf = HERE / '小千問選擇.json'
    if qf.exists():
        qp = {(x['id'], x['n'], x['k']): x for x in json.loads(qf.read_text(encoding='utf-8'))['選擇']}
    probs = {p['id']: p for p in d['題']}
    gold_c = {(p['id'], s['n'], s['k']): s['概念'] for p in d['題'] for s in p['樣本']}
    gold_s = {(p['id'], s['n'], s['k']): (s['符號'], s['槽']) for p in d['題'] for s in p['樣本']}

    def hybrid_c(key, th):
        q = qp.get(key, {}).get('概念')
        x = netp[key]
        if q is None:
            return x['概念']
        if x['概念'] != q and x['信心'] >= th:
            return x['概念']
        return q
    th_curve = []
    best_th = None
    if qp:
        va_keys = [k for k in netp if probs[k[0]]['切'] == '調參' and k in qp]
        for th in [0.0, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99, 1.01]:
            acc = sum((hybrid_c(k, th) == gold_c[k] for k in va_keys)) / max(1, len(va_keys))
            th_curve.append({'門檻': th, '調參概念準確率': round(acc, 4)})
        best_th = max(th_curve, key=lambda r: (r['調參概念準確率'], -r['門檻']))['門檻']
    methods = {'網路': lambda key: netp[key]['概念'] if key in netp else 'none', '金概念': lambda key: gold_c[key], '金概念金槽（組句上限）': lambda key: gold_c[key]}
    if qp:
        methods['小千問'] = lambda key: qp[key]['概念'] if key in qp else netp[key]['概念']
        methods['混合'] = lambda key: hybrid_c(key, best_th)
    ev_ids = [p['id'] for p in d['題'] if p['切'] == '驗收']
    out = {'階': stage, '混合門檻': best_th, '門檻曲線_調參': th_curve, '方法': {}, '題': {}}
    for mname, fc in methods.items():
        tally = collections.Counter()
        cacc = collections.Counter()
        for pid in ev_ids:
            P = probs[pid]

            def pick(n, k, P=P, mname=mname, fc=fc):
                key = (P['id'], n, k)
                if mname.startswith('金概念金槽'):
                    return (fc(key),) + gold_s[key] if key in gold_s else None
                if key not in netp:
                    return None
                return (fc(key), netp[key]['符號'], netp[key]['槽'])
            for s in P['樣本']:
                key = (pid, s['n'], s['k'])
                c = fc(key)
                cacc['n'] += 1
                cacc['ok'] += c == s['概念']
                if s['概念'] not in ('none', 'unread'):
                    cacc['n2'] += 1
                    cacc['ok2'] += c == s['概念']
            reply, trace = assemble(P, pick)
            res = solve(P, reply)
            j = judge(res, P['gold'])
            tally[j] += 1
            out['題'].setdefault(pid, {})[mname] = {'判': j, '值': str(res['value']), '拒答原因': res['拒答原因'], 'reply': reply, '前綴': res['prefix'], '標答': P['gold']}
        out['方法'][mname] = {'對': tally['對'], '錯': tally['錯'], '拒': tally['拒'], '概念準確率': round(cacc['ok'] / max(1, cacc['n']), 4), '概念準確率_有內容子句': round(cacc['ok2'] / max(1, cacc['n2']), 4)}
        print(mname, out['方法'][mname], flush=True)
    (HERE / f'結果_整題_階{stage}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
