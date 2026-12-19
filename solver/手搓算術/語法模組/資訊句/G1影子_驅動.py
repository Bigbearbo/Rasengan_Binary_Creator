# -*- coding: utf-8 -*-
import copy
import json
import sys
import tempfile
import zipfile
from pathlib import Path
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規

def _chain(pack, top, d):
    prev = pack / f'parent_A{top}.zip'
    for v in range(top, 43, -1):
        dest = d / f'a{v}'
        dest.mkdir()
        zipfile.ZipFile(prev).extractall(dest)
        prev = dest / f'parent_A{v - 1}.zip'

def _anchors(x, out=None):
    out = [] if out is None else out
    if isinstance(x, dict):
        if isinstance(x.get('quote'), str) and isinstance(x.get('span'), list) and (len(x['span']) == 2):
            out.append({'quote': x['quote'], 'span': x['span']})
        for v in x.values():
            _anchors(v, out)
    elif isinstance(x, list):
        for v in x:
            _anchors(v, out)
    return out

def main_mode(pack, items):
    out = {}
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        _chain(pack, 59, d)
        sys.path[:0] = [str(pack)] + [str(d / f'a{v}') for v in (59, 58, 57, 56, 55, 54, 53, 52, 51, 50, 49, 44)]
        import re
        import replay44, adapter44, reader49, reader50, replay51, reader52, rate53, rate54, lex55
        import group56, group57, group58, repack59, partition60
        old = d / 'old'
        old.mkdir()
        rules, builder, admission, ext, solver, rp = replay44.load_old(old)
        import parent_cards
        adapter44.install(solver, rp, parent_cards)
        from build_w92 import P
        reader49.install(solver, rp)
        lex55.install(solver, rp)
        group56.install(solver, rp)
        repack59.install(solver, rp, P)
        partition60.install_native(builder)
        base_validate = solver.validate_packet

        def wrapped(p):
            if p['goal']['quote'].endswith('.') and ', calculate the ' in p['goal']['quote']:
                q = copy.deepcopy(p)
                g = q['goal']
                a = q['question'].index(', calculate the ', g['span'][0]) + 2
                g['quote'] = q['question'][a:]
                g['span'] = [a, len(q['question'])]
                return base_validate(q)
            return base_validate(p)
        lex = solver.lexeme_value

        def run(p, wrap):
            solver.validate_packet = wrapped if wrap else base_validate
            try:
                return ext.solve(p, rules, lambda n, p: builder.validate(admission.SPEC[n], p), builder)
            finally:
                solver.validate_packet = base_validate

        def two(c):
            return c[:2] if c else None

        def sents(t, it):
            return it.get('sentences') or 題文正規.切句(t, '舊前瞻大寫')

        def g5x(mod, t, it):
            s = sents(t, it)
            cards, gaps = mod.read(t, s)
            p = mod.assemble(t, s, cards, gaps, P, lex) if cards else None
            return [('cards', p)] if p else []
        readers = (('A49', True, lambda s: reader49.repair(s, P, lex) or reader49.transfer(s, P, lex)), ('A50', True, lambda s: reader50.read(s, P, lex)), ('A51', False, lambda s: replay51.repair(s, P, lex)), ('A52', False, lambda s: reader52.read(s, P, lex)), ('A53', False, lambda s: two(rate53.read(s, P, lex, True))), ('A54', False, lambda s: two(rate54.read(s, P, lex, True))))
        multi = (('A56', lambda t, it: group56.read(t, P, lex) or []), ('A57', lambda t, it: g5x(group57, t, it)), ('A58', lambda t, it: g5x(group58, t, it)))
        own = (('A59', lambda t, it: repack59.solve(t, sents(t, it), P, lex, lambda p: run(p, False))), ('A60', lambda t, it: partition60.solve(t, P, solver, builder, lambda p: run(p, False), sents(t, it))))
        for it in items:
            t = it['text']
            cands = []
            todo = []
            for ver, wrap, fn in readers:
                try:
                    c = fn(t)
                except Exception as e:
                    cands.append({'版': ver, 'kind': None, 'status': '例外', 'value': None, 'reason': repr(e)[:200]})
                    continue
                if c:
                    todo.append((ver, wrap, c[0], c[1]))
            for ver, fn in multi:
                try:
                    todo += [(ver, False, k, p) for k, p in fn(t, it)]
                except Exception as e:
                    cands.append({'版': ver, 'kind': None, 'status': '例外', 'value': None, 'reason': repr(e)[:200]})
            for ver, fn in own:
                try:
                    z = fn(t, it)
                    if 'packet' in z:
                        st = 'ok' if z.get('status') == 'candidate' else z.get('status')
                        cands.append({'版': ver, 'kind': z.get('kind', ver.lower()), 'status': st, 'value': z.get('value'), 'reason': z.get('reason') or (z.get('runtime') or {}).get('reason'), 'packet': z['packet']})
                except Exception as e:
                    cands.append({'版': ver, 'kind': None, 'status': '例外', 'value': None, 'reason': repr(e)[:200]})
            for ver, wrap, k, p in todo:
                try:
                    r = run(p, wrap)
                except Exception as e:
                    r = {'status': '例外', 'reason': repr(e)[:200]}
                cands.append({'版': ver, 'kind': k, 'status': r.get('status'), 'value': r.get('value'), 'reason': r.get('reason'), 'packet': p})
            out[it['id']] = cands
    return out

def buy_mode(pack, items):
    out = {}
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        _chain(pack, 66, d)
        sys.path[:0] = [str(pack)] + [str(d / f'a{v}') for v in (66, 65, 64, 63, 62, 61, 44)]
        import replay44, adapter44
        import purchase61, demand62, budget63, ledger64, order65, supply66, market67
        from fractions import Fraction

        def a61_flip(t):
            p = purchase61.read(t)
            if not p:
                return None
            sols = [purchase61.optimize(g['demand'], g['offers'], 'exact' if g['mode'] == 'cover' else 'cover') for g in p['groups']]
            if p['alternative']:
                f = [s['cost_cents'] for s in sols if s]
                return str(Fraction(min(f) + p['fixed_cents'], 100)) if f else None
            if any((s is None for s in sols)):
                return None
            return str(Fraction(sum((s['cost_cents'] for s in sols)) + p['fixed_cents'], 100))
        old = d / 'old'
        old.mkdir()
        rules, core, admission, ext, solver, rp = replay44.load_old(old)
        import parent_cards
        adapter44.install(solver, rp, parent_cards)
        mods = (('A61', purchase61), ('A62', demand62), ('A63', budget63), ('A64', ledger64), ('A65', order65), ('A66', supply66), ('A67', market67))
        for it in items:
            t = it['text']
            cands = []
            for ver, mod in mods:
                try:
                    z = mod.solve(t, solver, core)
                except Exception as e:
                    cands.append({'版': ver, 'kind': None, 'status': '例外', 'value': None, 'reason': repr(e)[:200]})
                    continue
                st = z.get('status')
                if st == 'uncovered':
                    continue
                anc = _anchors({k: v for k, v in z.items() if k in ('reading', 'facts')})
                base = {'版': ver, 'kind': z.get('kind') or (z.get('reading') if isinstance(z.get('reading'), str) else None), 'reason': z.get('reason'), '錨': anc}
                if st == 'candidate':
                    cands.append(base | {'status': 'ok', 'value': str(z.get('value'))})
                    if ver == 'A61':
                        try:
                            alt = a61_flip(t)
                        except Exception:
                            alt = None
                        if alt is not None and Fraction(alt) != Fraction(str(z.get('value'))):
                            cands.append(base | {'status': 'ok', 'value': alt, 'kind': '買足／可多買另一讀'})
                    for b in z.get('branches') or []:
                        if b.get('net_only_cycles') is not None and str(b['net_only_cycles']) != str(z.get('value')):
                            cands.append(base | {'status': 'ok', 'value': str(b['net_only_cycles']), 'kind': 'net_only_cycles'})
                elif st == 'ambiguous':
                    for b in z.get('branches') or []:
                        if b.get('value') is not None:
                            cands.append(base | {'status': 'ok', 'value': str(b['value']), 'kind': b.get('mode')})
                else:
                    cands.append(base | {'status': st, 'value': None})
            out[it['id']] = cands
    return out

def a73_mode(pack, items):
    out = {}
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        a44 = d / 'a44'
        a44.mkdir()
        zipfile.ZipFile(pack / 'old_engine.zip').extractall(a44)
        sys.path[:0] = [str(pack), str(a44)]
        import replay44, adapter44, roles73
        old = d / 'old'
        old.mkdir()
        rules, builder, admission, ext, solver, rp = replay44.load_old(old)
        import parent_cards
        adapter44.install(solver, rp, parent_cards)
        from build_w92 import P

        def run(p):
            return ext.solve(p, rules, lambda n, p: builder.validate(admission.SPEC[n], p), builder)
        for it in items:
            cands = []
            try:
                ps = roles73.packets(it['text'], P, solver.lexeme_value) or []
            except Exception as e:
                ps = []
                cands.append({'版': 'A73', 'kind': None, 'status': '例外', 'value': None, 'reason': repr(e)[:200]})
            for m, p in ps:
                try:
                    r = run(p)
                except Exception as e:
                    r = {'status': '例外', 'reason': repr(e)[:200]}
                cands.append({'版': 'A73', 'kind': m, 'status': r.get('status'), 'value': r.get('value'), 'reason': r.get('reason'), 'packet': p})
            out[it['id']] = cands
    return out

def a74_mode(pack, items):
    out = {}
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        eng = d / 'engine'
        eng.mkdir()
        zipfile.ZipFile(pack / 'old_engine.zip').extractall(eng)
        sys.path[:0] = [str(pack), str(eng)]
        import replay44, adapter44, source74, compile74
        base = d / 'runtime'
        base.mkdir()
        rules, builder, admission, ext, solver, rp = replay44.load_old(base)
        import parent_cards
        adapter44.install(solver, rp, parent_cards)
        from build_w92 import P
        compile74.install_lexical(solver, parent_cards)
        for it in items:
            cands = []
            try:
                r = source74.read(it['text'])
                if r.get('status') == 'candidate':
                    p = compile74.build(r['ir'], P, solver.lexeme_value)
                    z = ext.solve(p, rules, lambda n, q: builder.validate(admission.SPEC[n], q), builder)
                    cands.append({'版': 'A74', 'kind': 'ir', 'status': z.get('status'), 'value': z.get('value'), 'reason': z.get('reason'), 'packet': p})
            except Exception as e:
                cands.append({'版': 'A74', 'kind': None, 'status': '例外', 'value': None, 'reason': repr(e)[:200]})
            out[it['id']] = cands
    return out

def a75_mode(pack, items):
    out = {}
    sys.path.insert(0, str(pack))
    import replay75
    with replay75.runtime() as ctx:
        for it in items:
            cands = []
            try:
                r = replay75.propose(it['text'], ctx, only75=True)
                if r.get('status') == 'computed_candidate':
                    z = r['result']
                    cands.append({'版': 'A75', 'kind': 'group_subset', 'status': z.get('status'), 'value': z.get('value'), 'reason': z.get('reason'), 'packet': r['packet']})
            except Exception as e:
                cands.append({'版': 'A75', 'kind': None, 'status': '例外', 'value': None, 'reason': repr(e)[:200]})
            out[it['id']] = cands
    return out
if __name__ == '__main__':
    mode, pack, inp, outp = sys.argv[1:5]
    items = json.loads(Path(inp).read_text(encoding='utf-8'))
    res = {'主': main_mode, '採購': buy_mode, 'A73': a73_mode, 'A74': a74_mode, 'A75': a75_mode}[mode](Path(pack), items)
    Path(outp).write_text(json.dumps(res, ensure_ascii=False), encoding='utf-8')
