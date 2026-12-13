# -*- coding: utf-8 -*-
import argparse, json, re, sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 移轉 as M
DEFAULT_ENTRY = M.DEFAULT_ENTRY

def _num(s):
    s = str(s).strip().replace(',', '')
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def _factor(text):
    t = str(text).lower().strip()
    words = {'twice': 2, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'half': Fraction(1, 2), 'double': 2, 'triple': 3}
    m = re.match('([\\d.]+|\\w+)\\s*(?:times)?', t)
    if not m:
        return None
    return _num(m.group(1)) if _num(m.group(1)) is not None else words.get(m.group(1))

def facts_of(base):
    rel = (base or {}).get('relations')
    known, rels, people, items = ({}, [], set(), set())
    if isinstance(rel, list):
        q = None
        for r in rel:
            t = r.get('type')
            if t == 'holding':
                v = _num(r.get('value'))
                if r.get('source') and any((x.get('type') == 'comparison' and x.get('source') == r.get('source') for x in rel)):
                    continue
                if v is None:
                    return None
                known[r['owner']] = v
                people.add(r['owner'])
                items.add(r.get('item'))
            elif t == 'comparison':
                op, qv = (r.get('operator'), _num(r.get('quantity')))
                if qv is None or op not in ('加', '減', '乘'):
                    return None
                kind = 'mul' if op == '乘' else 'add'
                if op == '減':
                    rels.append((r['reference'], r['owner'], 'add', qv))
                else:
                    rels.append((r['owner'], r['reference'], kind, qv))
                people |= {r['owner'], r['reference']}
                items.add(r.get('item'))
            elif t == 'query':
                ops = r.get('operands') or []
                if r.get('operation') != 'holding' or len(ops) != 1:
                    return None
                q = ops[0][0]
            else:
                return None
        return (known, rels, q, items) if q and rels else None
    if isinstance(rel, dict) and rel.get('facts'):
        for f in rel['facts']:
            r, fl = (f.get('relation'), f.get('fields') or {})
            o = fl.get('owner')
            if r == 'initial':
                v = _num(fl.get('n'))
                if v is None or not o:
                    return None
                known[o] = v
                people.add(o)
                items.add(fl.get('u'))
            elif r == 'compare':
                qv, ref, d = (_num(fl.get('n')), fl.get('ref'), fl.get('direction'))
                if qv is None or not ref or d not in ('more', 'fewer'):
                    return None
                rels.append((o, ref, 'add', qv) if d == 'more' else (ref, o, 'add', qv))
                people |= {o, ref}
                items.add(fl.get('u'))
            elif r == 'multiple':
                k, ref = (_factor(fl.get('factor')), fl.get('ref'))
                if k is None or not ref:
                    return None
                rels.append((o, ref, 'mul', k))
                people |= {o, ref}
                items.add(fl.get('u'))
            else:
                return None
        qrel = rel.get('query') or {}
        qf = qrel.get('fields') or {}
        qs = str(qrel.get('source') or '').lower()
        if qf.get('ref') or re.search('\\bmore\\b.*\\bthan\\b|\\bfewer\\b|\\bless\\b.*\\bthan\\b|\\bdifference\\b|\\btimes as\\b', qs):
            return None
        if qf.get('owner'):
            q = qf['owner']
        elif str(qf.get('owners', '')).lower() in ('they', 'both'):
            q = 'total'
        else:
            return None
        return (known, rels, q, items) if rels else None
    return None

def solve_people(known, rels, gm):
    vals = {p: (v, str(v)) for p, v in known.items()}
    for _ in range(len(rels) + 1):
        progress = False
        for tgt, src, kind, q in rels:
            if tgt in vals and src in vals:
                chk = vals[src][0] + q if kind == 'add' else vals[src][0] * q
                if chk != vals[tgt][0]:
                    raise gm.Refusal('comparison_conflict', f'{tgt} vs {src}', gm.INCONSISTENT)
                continue
            if src in vals:
                r = gm.comparison.relate(kind, {'source': vals[src][0], 'quantity': q}, 'target', prefixes={'source': vals[src][1]})
                vals[tgt] = (r['value'], r['prefix'])
                progress = True
            elif tgt in vals:
                r = gm.comparison.relate(kind, {'target': vals[tgt][0], 'quantity': q}, 'source', prefixes={'target': vals[tgt][1]})
                vals[src] = (r['value'], r['prefix'])
                progress = True
        if not progress:
            break
    return vals

def shadow(question, base, gm):
    try:
        got = facts_of(base)
        if not got:
            return {'接手': False, '原因': '不是可整理的持有＋比較關係'}
        known, rels, q, items = got
        if len({i for i in items if i}) > 1:
            return {'接手': False, '原因': '牽涉不只一種物品'}
        vals = solve_people(known, rels, gm)
        people = {p for r in rels for p in r[:2]} | set(known)
        if q == 'total':
            if any((p not in vals for p in people)):
                return {'接手': False, '原因': '有人的量解不出來'}
            order = sorted(people)
            pre = vals[order[0]][1]
            for p in order[1:]:
                pre = f'加 {pre} {vals[p][1]}'
            return {'接手': True, 'kind': 'answer', 'en': pre, 'value': str(sum((vals[p][0] for p in order)))}
        if q not in vals:
            return {'接手': False, '原因': f'{q} 的量解不出來'}
        return {'接手': True, 'kind': 'answer', 'en': vals[q][1], 'value': str(vals[q][0])}
    except Exception as e:
        if type(e).__name__ == 'Refusal':
            return {'接手': True, 'kind': 'reject', '原因': str(e)}
        return {'接手': False, '原因': f'影子內部例外：{type(e).__name__} {e}'[:200]}

def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd')
    ap.add_argument('q', nargs='?')
    ap.add_argument('--入口', default=DEFAULT_ENTRY)
    ap.add_argument('--出', default=str(HERE / '收據-比較-四庫全量.json'))
    a = ap.parse_args(argv)
    if a.cmd == '試':
        gm, p = (M.load_gm(), M.load_entry(a.入口))
        b = p.translate(a.q, domain='gsm')
        print('原版', b.get('en'))
        print('影子', shadow(a.q, b, gm))
        return
    M.shadow = shadow
    M.full(a.入口, a.出)
if __name__ == '__main__':
    main(sys.argv[1:])
