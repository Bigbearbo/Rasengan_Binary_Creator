# -*- coding: utf-8 -*-
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import re
import sys
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 程式腦 as B
import 解析 as P
LOG = HERE / '相依證書_影子紀錄.jsonl'
CASES = HERE / '相依證書_驗收例.json'
FIELDS = ('actor', 'item', 'attribute', 'unit', 'time', 'scope')

class Refusal(ValueError):
    pass

def require(ok, why):
    if not ok:
        raise Refusal(why)

def rat(x):
    require(type(x) in (int, str) and len(str(x)) <= 80, 'invalid exact number')
    return F(x)

def clean(d):
    return {k: v for k, v in d.items() if v}

def add(a, b, k=F(1)):
    c = dict(a)
    for i, v in b.items():
        c[i] = c.get(i, F(0)) + k * v
    return clean(c)

def scale(a, k):
    return clean({i: v * k for i, v in a.items()})

def dumpvec(x):
    return {k: str(v) for k, v in sorted(x.items())}

def fingerprint(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()

def prepare(p):
    require(p.get('schema') == 'sle-dependency/1' and p.get('coverage_verified') is True, 'unverified source coverage')
    require(p.get('query_verified') is True, 'unverified query')
    require(not p.get('unsupported', []), 'non-affine or unresolved relationship')
    nodes = p['nodes']
    require(0 < len(nodes) <= 256, 'node budget')
    identities = []
    for n in nodes.values():
        require(set(n) == set(FIELDS) and all((isinstance(n[k], str) and n[k] for k in FIELDS)), 'incomplete quantity identity')
        identities.append(tuple((n[k] for k in FIELDS)))
    require(len(identities) == len(set(identities)), 'duplicate identity: bind explicitly')

    def vector(v):
        require(isinstance(v, dict) and set(v) <= set(nodes), 'unbound quantity')
        a = clean({k: rat(x) for k, x in v.items()})
        require(a, 'empty quantity relation')
        require(len({nodes[k]['unit'] for k in a}) == 1, 'mixed units require explicit normalization')
        return a
    query = vector(p['query'])
    expected = vector(p['independent_query'])
    require(query == expected, 'independent query conflict')
    rows = {}
    obs = set()
    covered = set()
    obs_sources = set()
    protected = set(p.get('guard_observations', []))
    for o in p['observations']:
        i = o['id']
        require(i not in rows, 'duplicate observation')
        require(o['node'] in nodes and isinstance(o['source'], str) and o['source'], 'unbound observation source')
        require(o['source'] not in obs_sources, 'numeric source used twice without explicit relation')
        obs_sources.add(o['source'])
        rows[i] = ({o['node']: F(1)}, rat(o['value']))
        obs.add(i)
        covered.add(o['source'])
    for r in p['relations']:
        i = r['id']
        require(i not in rows, 'duplicate relation')
        require(r.get('verified') is True and r.get('source'), 'unverified relation')
        require(rat(r.get('rhs', '0')) == 0, 'nonzero relation offset must be a sourced observation node')
        rows[i] = (vector(r['terms']), F(0))
        covered.add(r['source'])
        protected.update(r.get('coefficient_observations', []))
    require(0 < len(rows) <= 512, 'row budget')
    require(protected <= obs, 'unbound guard observation')
    manifest = p['source_manifest']
    require(isinstance(manifest, list) and len(manifest) == len(set(manifest)) and (set(manifest) == covered), 'source coverage mismatch')
    return (rows, obs, protected, query)

class Basis:

    def __init__(self, rows):
        self.rows = rows
        self.basis = {}
        self.conflict = None
        for i, (a, b) in rows.items():
            a = dict(a)
            w = {i: F(1)}
            for pivot, (u, v, uw) in sorted(self.basis.items()):
                k = a.get(pivot, F(0))
                if k:
                    a = add(a, u, -k)
                    b -= k * v
                    w = add(w, uw, -k)
            if not a:
                if b:
                    self.conflict = (w, b)
                    return
                continue
            pivot = min(a)
            k = 1 / a[pivot]
            self.basis[pivot] = (scale(a, k), b * k, scale(w, k))

    def prove(self, target):
        a = dict(target)
        v = F(0)
        weights = {}
        for pivot, (u, b, w) in sorted(self.basis.items()):
            k = a.get(pivot, F(0))
            if k:
                a = add(a, u, -k)
                v += k * b
                weights = add(weights, w, k)
        if a:
            return (None, dumpvec(a))
        return ({'value': str(v), 'weights': dumpvec(weights)}, None)

def _lit(f):
    s = str(abs(f.numerator)) if f.denominator == 1 else f'除 {abs(f.numerator)} {f.denominator}'
    return '負號 ' + s if f < 0 else s

def _balanced(xs):
    if not xs:
        return '0'
    if len(xs) == 1:
        return xs[0]
    m = len(xs) // 2
    return '加 ' + _balanced(xs[:m]) + ' ' + _balanced(xs[m:])

def check_proof(rows, target, proof, execute):
    a = {}
    b = F(0)
    terms = []
    for i, k in proof['weights'].items():
        w = rat(k)
        u, v = rows[i]
        a = add(a, u, w)
        b += w * v
        terms.append(f'乘 {_lit(w)} {_lit(v)}')
    require(a == target and b == F(proof['value']), 'invalid row certificate')
    prefix = _balanced(terms)
    require(execute(prefix) == b, 'original engine disagrees')
    return prefix

def audit(packet, omitted, execute):
    try:
        rows, obs, protected, q = prepare(packet)
        omit = set(omitted)
        require(omit <= obs and len(omit) == len(omitted), 'unknown/duplicate omitted observation')
        full = Basis(rows)
        if full.conflict:
            w, b = full.conflict
            proof = {'value': str(b), 'weights': dumpvec(w)}
            check_proof(rows, {}, proof, execute)
            return {'status': 'contradictory', 'proof': proof, 'omit_allowed': False}
        qp, res = full.prove(q)
        if qp is None:
            return {'status': 'full_query_not_proven', 'residual': res, 'omit_allowed': False}
        full_prefix = check_proof(rows, q, qp, execute)
        if omit & protected:
            return {'status': 'guard_required', 'observations': sorted(omit & protected), 'omit_allowed': False}
        rest = {k: v for k, v in rows.items() if k not in omit}
        sub = Basis(rest)
        proof, res = sub.prove(q)
        if proof is None:
            return {'status': 'query_not_proven_without', 'residual': res, 'omit_allowed': False, 'full_value': qp['value']}
        prefix = check_proof(rest, q, proof, execute)
        require(proof['value'] == qp['value'], 'inconsistent query certificates')
        implied = {}
        not_implied = []
        for i in sorted(omit):
            a, b = rows[i]
            rp, _ = sub.prove(a)
            if rp is None:
                not_implied.append(i)
            else:
                check_proof(rest, a, rp, execute)
                require(F(rp['value']) == b, 'observation conflict')
                implied[i] = rp
        return {'status': 'query_invariant' if not_implied else 'redundant', 'omit_allowed': True, 'value': proof['value'], 'prefix': prefix, 'query_proof': proof, 'full_prefix': full_prefix, 'implied_observations': implied, 'validation_only': not_implied, 'packet_sha256': fingerprint(packet), 'omitted': sorted(omit)}
    except (Refusal, KeyError, ValueError, TypeError, ZeroDivisionError, AttributeError, OverflowError) as e:
        return {'status': 'unproved', 'reason': str(e), 'omit_allowed': False}
ALLOWED = {'擁有', '變化', '移轉', '部分整體', '問題'}

def _n(x):
    v = B.num(x)
    require(v is not None and v.denominator == 1, 'literal integer required')
    return v

def compile_packet(cards, attestation, trace):
    require(attestation.get('coverage_verified') is True and attestation.get('query_verified') is True and (attestation.get('semantics_verified') is True), 'external attestation absent')
    require(not trace['unread'] and (not trace['hyp']) and (not trace['defaults']), 'unread, hypothesis or default unsupported')
    ids = [s.get('句號') for s in cards]
    require(all((type(i) == int for i in ids)) and ids == sorted(set(ids)) and (ids == attestation['sentence_ids']), 'source manifest differs')
    require(all((s['概念'] in ALLOWED and s.get('出處') == '逐字' and s.get('原文') for s in cards)), 'unsupported card or missing source')
    require(sum((s['概念'] == '問題' for s in cards)) == 1 and cards[-1]['概念'] == '問題', 'one final query required')
    require(cards[-1]['原文'].strip().endswith('?'), 'explicit question required')
    require(attestation['source_texts'] == [s['原文'] for s in cards], 'source text changed')
    ledger = trace['ledger']
    nodes = {}
    owners = {}
    for (actor, item), vs in ledger.items():
        require(actor and item and all((v not in owners for v in vs)), 'ambiguous ledger identity')
        for t, v in enumerate(vs):
            owners[v] = (actor, item, t)
            nodes[v] = dict(actor=actor, item=item, attribute='stock', unit=item, time=str(t), scope='actual')
    require(set(trace['label']) == set(nodes), 'non-ledger quantity unsupported')

    def key(actor, item):
        require(isinstance(actor, str) and isinstance(item, str) and (B.num(actor) is None) and (actor not in B.NONE) and (not actor.startswith('？')), 'explicit identity required')
        k = (B.word(actor), B.word(item))
        require(k in ledger, 'native alias or missing identity')
        return k

    def location(v, actor, item):
        return v in owners and owners[v][:2] == key(actor, item)
    independent = {}
    seen = set()
    for x in attestation['query']:
        k = key(x['actor'], x['item'])
        t = x['version']
        require(type(t) == int and 0 <= t < len(ledger[k]), 'bad independent time')
        v = ledger[k][t]
        require(v not in seen, 'duplicate query term')
        seen.add(v)
        w = rat(x['coefficient'])
        require(w in (-1, 1), 'query coefficient outside supported family')
        independent = add(independent, {v: w})
    q = B._linear(trace['query'])
    require(q is not None and q[1] == 0 and q[0] and (set(q[0]) <= set(nodes)), 'nonlinear or literal query unsupported')
    require(q[0] == independent, 'independent query conflict')
    require(len({nodes[v]['unit'] for v in q[0]}) == 1, 'query unit conflict')
    by = defaultdict(list)
    for e in trace['eqs']:
        s = e.get('句')
        require(isinstance(s, dict) and s.get('句號') in ids[:-1], 'unmapped native equation')
        original = cards[ids.index(s['句號'])]
        require(s == original, 'equation source changed')
        by[s['句號']].append(e)
    obs = []
    rels = []
    srcs = []

    def relation(source, terms):
        require(terms and set(terms) <= set(nodes), 'unmapped relation')
        rels.append(dict(id='r' + str(len(rels)), terms=dumpvec(terms), rhs='0', source=source, verified=True))

    def linear(left, right):
        L, R = (B._linear(left), B._linear(right))
        require(L is not None and R is not None, 'nonlinear native equation')
        return (add(L[0], R[0], -1), R[1] - L[1])

    def number_source(s, value):
        raw = s['原文'].rstrip('.?!')
        tokens = re.findall('(?<![\\w.,/%+\\-])[-+]?\\d+(?![\\w.,/%+\\-])', raw)
        require(len(re.findall('\\d+', raw)) == 1 and len(tokens) == 1 and (abs(F(tokens[0])) == abs(value)), 'requires one unambiguous numeric occurrence')
    for s in cards[:-1]:
        i = s['句號']
        a = s['參數']
        c = s['概念']
        src = 'sentence:' + str(i)
        srcs.append(src)
        es = by[i]
        if c == '部分整體':
            require(len(es) == 1 and isinstance(a[1], list) and (len(a[1]) >= 2), 'partition not explicit')
            whole = key(a[0], a[2])
            parts = [key(p, a[2]) for p in a[1]]
            require(len(set(parts)) == len(parts) and whole not in parts, 'partition overlap/duplicate')
            require(not re.search('\\d', s['原文']), 'mixed partition with literals unsupported')
            co, rhs = linear(es[0]['left'], es[0]['right'])
            require(rhs == 0, 'unexpected partition constant')
            roles = {owners[v][:2]: coef for v, coef in co.items()}
            require(len(roles) == len(co) == 1 + len(parts) and roles == {whole: F(1), **{p: F(-1) for p in parts}}, 'partition native roles differ')
            relation(src, co)
            continue
        if c == '擁有':
            require(len(es) == 1, 'observation missing or duplicate')
            actor, item, val = a[:3]
            value = _n(val)
            require(value >= 0, 'negative observed stock')
            k = key(actor, item)
            e = es[0]
            v = e['left']
            require(isinstance(v, str) and location(v, actor, item) and (B.num(e['right']) == value), 'unexpected observation equation')
            t = a[3] if len(a) > 3 else '—'
            require(t in ('起', 'start', '現在', 'now', '末', 'end', '—'), 'unsupported observation time')
            if t in ('起', 'start'):
                require(v == ledger[k][0], 'wrong initial version')
            if t in ('現在', 'now', '末', 'end'):
                require(v == ledger[k][-1], 'nonterminal final observation')
            number_source(s, value)
            obs.append(dict(id='o' + str(i), node=v, value=str(value), source=src))
            continue
        if c == '變化':
            actor, item, val = a[:3]
            value = _n(val)
            targets = [(key(actor, item), 'add')]
            require((a[3] if len(a) > 3 else '—') == '—', 'explicit tagged event unsupported in this candidate')
        else:
            g, r, item, val = a[:4]
            value = _n(val)
            require(value >= 0 and key(g, item) != key(r, item), 'invalid internal transfer')
            targets = [(key(g, item), 'sub'), (key(r, item), 'add')]
            require((a[4] if len(a) > 4 else '—') == '—', 'tagged transfer unsupported')
        number_source(s, value)
        v = 'event_' + str(i)
        nodes[v] = dict(actor='event:' + str(i), item=B.word(item), attribute='delta' if c == '變化' else 'transfer_amount', unit=B.word(item), time='sentence:' + str(i), scope='actual')
        obs.append(dict(id='o' + str(i), node=v, value=str(value), source=src))
        require(len(es) == len(targets), 'missing or duplicate event leg')
        for e, (k, op) in zip(es, targets):
            after = e['left']
            r = e['right']
            vs = ledger[k]
            require(isinstance(after, str) and after in vs and (vs.index(after) > 0), 'event after wrong ledger')
            before = vs[vs.index(after) - 1]
            require(isinstance(r, list) and len(r) == 3 and (r[0] == op) and (r[1] == before) and (B.num(r[2]) == value), 'native event changed shape or amount')
            co, rhs = linear(e['left'], e['right'])
            require(co == {after: F(1), before: F(-1)} and rhs == (value if op == 'add' else -value), 'native affine row differs')
            relation(src, {after: F(1), before: F(-1), v: F(-1 if op == 'add' else 1)})
    return dict(schema='sle-dependency/1', coverage_verified=True, query_verified=True, nodes=nodes, observations=obs, relations=rels, query=dumpvec(q[0]), independent_query=dumpvec(independent), source_manifest=srcs, guard_observations=[], unsupported=[])

def inspect(cards, attestation, omit):
    try:
        normal = B.solve(cards)
        shadow, trace = B.solve_trace(cards)
        sig = lambda r: {k: r.get(k) for k in ('status', 'value', 'prefix', '拒答原因')}
        result = {'native': sig(normal), 'same_native_decision': sig(normal) == sig(shadow)}
        require(result['same_native_decision'], 'native shadow differs or knowledge fallback used')
        require(trace.get('query') is not None, 'native query not available')
        p = compile_packet(cards, attestation, trace)
        r = audit(p, omit, B.engine_value)
        result['audit'] = r
        result['advice'] = r['status']
        result['omission_from_prefix'] = normal['status'] == 'ok' and r.get('omit_allowed', False) and (F(normal['value']) == F(r['value']))
        if r.get('omit_allowed') and normal['status'] == 'ok':
            require(F(normal['value']) == F(r['value']), 'native value and certificate disagree')
        rows, _, _, _ = prepare(p)
        basis = Basis(rows)
        if not basis.conflict:
            for v, x in p['nodes'].items():
                if x['attribute'] != 'stock':
                    continue
                pr, _ = basis.prove({v: F(1)})
                if pr and (F(pr['value']) < 0 or F(pr['value']).denominator != 1):
                    result['advice'] = 'invalid_stock'
                    result['omission_from_prefix'] = False
                    break
        return result
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, ZeroDivisionError, AssertionError) as e:
        res = locals().get('result', {})
        return {'native': res.get('native'), 'same_native_decision': res.get('same_native_decision', False), 'advice': 'unproved', 'reason': str(e), 'omission_from_prefix': False}

def self_attestation(cards):
    _, trace = B.solve_trace(cards)
    q = B._linear(trace.get('query')) if trace.get('query') is not None else None
    owners = {v: (k, t) for k, vs in trace.get('ledger', {}).items() for t, v in enumerate(vs)}
    query = []
    if q is not None:
        for v, w in q[0].items():
            if v in owners:
                (actor, item), t = owners[v]
                query.append({'actor': actor, 'item': item, 'version': t, 'coefficient': str(w)})
    return {'coverage_verified': True, 'query_verified': True, 'semantics_verified': True, 'sentence_ids': [s.get('句號') for s in cards], 'source_texts': [s.get('原文') for s in cards], 'query': query, '種類': '自證影子'}

def certify_omit(cards, i):
    s = cards[i]
    oid = 'o' + str(s.get('句號'))
    att = self_attestation(cards)
    r = inspect(cards, att, [oid])
    ok = bool(r.get('omission_from_prefix'))
    return {'句號': s.get('句號'), '卡': P.render([s], '英')[0].split(' "')[0], '證書': r.get('advice'), '證書說可安全省略': ok, '理由': r.get('reason') or (r.get('audit') or {}).get('reason')}

def triggered(cards, value):
    out = []
    for i, o in enumerate(cards):
        if o.get('概念') in ('未讀', '問題', '輸出格式') or not re.search('\\d', json.dumps(o.get('參數'), ensure_ascii=False)):
            continue
        try:
            r = B.solve(cards[:i] + cards[i + 1:])
        except Exception:
            continue
        if r['status'] == 'ok' and F(r['value']) == F(value):
            out.append(i)
    return out

def shadow_unused(objs, value=None, *, log=True, tag=None, only=None):
    t0 = time.time()
    if value is None:
        r0 = B.solve(objs)
        value = r0.get('value') if r0['status'] == 'ok' else None
    rec = {'時間': time.strftime('%Y-%m-%d %H:%M:%S'), 'tag': tag, '值': value, '觸發': []}
    if value is not None:
        idx = only if only is not None else triggered(objs, value)
        for i in idx:
            try:
                rec['觸發'].append(certify_omit(objs, i))
            except Exception as e:
                rec['觸發'].append({'句號': objs[i].get('句號'), '證書': 'unproved', '證書說可安全省略': False, '理由': f'{type(e).__name__}: {e}'})
    rec['秒'] = round(time.time() - t0, 2)
    if log:
        try:
            with LOG.open('a', encoding='utf-8') as f:
                f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        except OSError:
            pass
    return rec

def selftest():
    data = json.loads(CASES.read_text(encoding='utf-8'))
    ok = 0
    fails = []
    for c in data['例']:
        cards = P.parse(P.render(c['cards'], '中'))
        a = inspect(cards, c['attestation'], c['omit'])
        n = a.get('native') or {}
        good = a.get('advice') == c['expected_advice'] and a.get('omission_from_prefix') == c['expected_allow']
        if c.get('expected_value') is not None:
            good = good and n.get('status') == 'ok' and (F(n['value']) == F(c['expected_value']))
        if c['expected_allow']:
            good = good and F(a['audit']['value']) == F(c['expected_value'])
        ok += good
        if not good:
            fails.append((c['id'], c['expected_advice'], a.get('advice'), n.get('status'), n.get('value'), a.get('reason')))
    return (ok, len(data['例']), fails)

def replay(paths):
    from collections import Counter
    stat = Counter()
    rows = []
    for p in paths:
        d = json.loads(Path(p).read_text(encoding='utf-8'))
        groups = d['題'].values() if isinstance(d['題'], dict) else [d['題']]
        for g in groups:
            for item in g:
                for v in ('A', 'B'):
                    x = item.get(v) or {}
                    if not x.get('lines'):
                        continue
                    try:
                        objs = P.parse(x['lines'])
                        r = B.solve(objs)
                    except Exception:
                        continue
                    if r['status'] != 'ok':
                        continue
                    rec = shadow_unused(objs, r['value'], log=False, tag=f"{Path(p).name}:{item.get('id')}:{v}")
                    if not rec['觸發']:
                        continue
                    stat['觸發題次'] += 1
                    for t in rec['觸發']:
                        stat['證書:' + str(t['證書'])] += 1
                        stat['可安全省略' if t['證書說可安全省略'] else '不可／證不出'] += 1
                    rows.append({'tag': rec['tag'], '判': item.get('判'), '值': r['value'], '觸發': rec['觸發']})
    return (dict(stat), rows)
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else '自測'
    if cmd == '自測':
        ok, n, fails = selftest()
        for f in fails[:20]:
            print('  失敗', f)
        print(f'相依證書自測：{ok}/{n}')
        sys.exit(0 if ok == n else 1)
    if cmd == '重播':
        stat, rows = replay(sys.argv[2:])
        out = HERE / '相依證書_影子重播.json'
        out.write_text(json.dumps({'統計': stat, '題': rows}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(json.dumps(stat, ensure_ascii=False))
