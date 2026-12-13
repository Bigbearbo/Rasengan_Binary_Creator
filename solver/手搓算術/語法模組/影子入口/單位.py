# -*- coding: utf-8 -*-
import argparse, itertools, json, sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 移轉 as M
DEFAULT_ENTRY = '__internal__/gsm8k-g1m3-wave68-20261125'

def gm_factor(gm, a, b):
    try:
        ctx = gm.units.UnitContext()
        r = gm.units.convert(1, a, b, ctx)
        v = r.get('value')
        return (Fraction(v) if v is not None else None, None)
    except Exception as e:
        return (None, f'{type(e).__name__}: {str(e)[:80]}')

def audit(entry, out):
    gm = M.load_gm()
    M.load_entry(entry)
    import quantity_state as Q, time_units as T
    groups = {}
    for name, (dim, scale) in Q.UNITS.items():
        groups.setdefault(dim, {})[name] = Fraction(scale)
    groups['time(seconds)'] = {k: Fraction(v) for k, v in T.SECONDS.items()}
    rep = {'入口': entry, '比對': 0, '一致': 0, '數值不同': [], '共用模組換不了': [], '各組單位': {}}
    for dim, units in groups.items():
        rep['各組單位'][dim] = sorted(units)
        for a, b in itertools.permutations(sorted(units), 2):
            want = units[a] / units[b]
            got, why = gm_factor(gm, a, b)
            rep['比對'] += 1
            if got is None:
                rep['共用模組換不了'].append({'組': dim, '從': a, '到': b, '正式': str(want), '原因': why})
            elif got != want:
                rep['數值不同'].append({'組': dim, '從': a, '到': b, '正式': str(want), '共用': str(got)})
            else:
                rep['一致'] += 1
    open(out, 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1))
    print(f"比對 {rep['比對']} 組換算：一致 {rep['一致']}、數值不同 {len(rep['數值不同'])}、共用模組換不了 {len(rep['共用模組換不了'])}")
    for x in rep['數值不同'][:12]:
        print('  數值不同：', x)
    miss = sorted({(x['組'], x['從']) for x in rep['共用模組換不了']})
    print('  共用模組換不了的單位（組, 單位）：', miss[:40])

def _walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)
WORD_RX = None

def units_in(text, table):
    import re
    out = []
    for m in re.finditer('[A-Za-z]+(?:\\s+[A-Za-z]+)?', text):
        for w in (m.group(0), m.group(0).split()[0]):
            u = table.lookup(w)
            if u is not None:
                out.append((w.lower(), u.dim, m.start()))
                break
    return out

def corpora(entry, out):
    import re
    gm = M.load_gm()
    p = M.load_entry(entry)
    import real_set_audit as R, evaluate as E
    sys.path.insert(0, str(M.GM_DIR / '單位'))
    import 表 as UT
    table = UT.fixed_table()
    bank = p.SHARED / '題集'
    sources = {'GSM8K-train': E.TRAIN, 'SVAMP': bank / 'SVAMP/SVAMP.json', 'ASDiv': bank / 'ASDiv/ASDiv.xml', 'MAWPS': bank / 'MAWPS/calc-mawps_original-splits.jsonl'}
    rep = {'入口': entry, '庫': {}}
    for name, path in sources.items():
        st = {'題數': 0, '原版答出': 0, '用到換算': 0, '倍率一致': 0, '倍率不同': [], '共用換不了': [], '原版拒答': 0, '可能救回候選': 0, '候選': []}
        for cid, q, gold in R.rows(name, path):
            st['題數'] += 1
            try:
                base = p.translate(q, domain='gsm')
            except Exception:
                continue
            if base.get('en'):
                st['原版答出'] += 1
                for r in _walk(base.get('relations')):
                    if r.get('relation') == 'unit_conversion' and r.get('unit_from') and r.get('unit_to'):
                        st['用到換算'] += 1
                        got, why = gm_factor(gm, r['unit_from'], r['unit_to'])
                        want = Fraction(str(r.get('multiplier')))
                        if got is None:
                            st['共用換不了'].append({'id': cid, '從': r['unit_from'], '到': r['unit_to'], '正式': str(want), '原因': why})
                        elif got != want:
                            st['倍率不同'].append({'id': cid, '從': r['unit_from'], '到': r['unit_to'], '正式': str(want), '共用': str(got), '原句': r.get('source')})
                        else:
                            st['倍率一致'] += 1
                continue
            st['原版拒答'] += 1
            us = units_in(q, table)
            dims = {}
            for w, d, pos in us:
                dims.setdefault(d, {}).setdefault(table.lookup(w).canon, []).append(pos)
            multi = {d: v for d, v in dims.items() if len(v) >= 2}
            if not multi:
                continue
            st['可能救回候選'] += 1
            if len(st['候選']) < 60:
                cl = (base.get('analysis') or {}).get('clauses') or []
                st['候選'].append({'id': cid, 'q': q, 'gold': str(gold), '同維度多單位': {d: {k: v for k, v in x.items()} for d, x in multi.items()}, '拒答子句': [(c.get('source'), c.get('status')) for c in cl][:8]})
        rep['庫'][name] = st
        print(f"{name}：{st['題數']} 題｜原版答出 {st['原版答出']}，用到換算 {st['用到換算']}（一致 {st['倍率一致']}、不同 {len(st['倍率不同'])}、共用換不了 {len(st['共用換不了'])}）｜原版拒答 {st['原版拒答']}，可能救回候選 {st['可能救回候選']}", flush=True)
    open(out, 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1, default=str))

def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd')
    ap.add_argument('--入口', default=DEFAULT_ENTRY)
    ap.add_argument('--出', default=None)
    a = ap.parse_args(argv)
    if a.cmd == '對帳':
        audit(a.入口, a.出 or str(HERE / '收據-單位-換算表對帳.json'))
    elif a.cmd == '四庫':
        corpora(a.入口, a.出 or str(HERE / '收據-單位-四庫.json'))
if __name__ == '__main__':
    main(sys.argv[1:])
