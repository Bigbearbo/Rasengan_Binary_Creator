# -*- coding: utf-8 -*-
import collections, importlib, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 中樞 as H
import 混合入口_守門 as G

def _走(x, out, depth=0):
    if depth > 6:
        return
    if isinstance(x, dict):
        if ('raw_source' in x or 'source' in x) and any((k in x for k in ('amount', 'value', 'count', 'expression', 'relation', 'kind', 'type'))):
            out.append(x)
        for v in x.values():
            _走(v, out, depth + 1)
    elif isinstance(x, (list, tuple)):
        for v in x:
            _走(v, out, depth + 1)

def main():
    前 = int(sys.argv[sys.argv.index('--前') + 1]) if '--前' in sys.argv else 300
    dev, _ = H.資料(None)
    qs, seen = ([], set())
    for p in dev:
        if p['整題'] not in seen:
            seen.add(p['整題'])
            qs.append((p['題'], p['整題']))
    qs = qs[:前]
    根 = G.預設規則根
    fams = sorted((d.name for d in 根.iterdir() if d.is_dir() and d.name.startswith('wave') and (d / 'candidate.py').exists()))
    t0 = time.time()
    G._載入(None)
    命中 = collections.Counter()
    有證據 = collections.Counter()
    題有 = collections.Counter()
    例 = {}
    句有證據 = 0
    句總 = 0
    with G._換入():
        sys.path.insert(0, str(根))
        mods = {}
        for f in fams:
            try:
                mods[f] = importlib.import_module(f + '.candidate')
            except Exception:
                pass
        for k, q in qs:
            import 共用前處理 as P
            sents = P.sentences(q)
            src_sent = set()
            any_hit = False
            for f, m in mods.items():
                fn = getattr(m, 'parse', None)
                if fn is None:
                    continue
                try:
                    r = fn(q)
                except Exception:
                    continue
                if not r or (isinstance(r, dict) and ('refusal' in r or r.get('status') in ('refused', 'unsupported'))):
                    continue
                命中[f] += 1
                any_hit = True
                ev = []
                _走(r, ev)
                if ev:
                    有證據[f] += 1
                    for e in ev:
                        s0 = str(e.get('raw_source') or e.get('source') or '').strip().lower().rstrip('.')
                        for n, s in enumerate(sents, 1):
                            if s0 and s0 in s.lower():
                                src_sent.add(n)
                    if f not in 例:
                        例[f] = {'題': k, '證據例': {kk: vv for kk, vv in ev[0].items() if not isinstance(vv, (dict, list))}}
            if any_hit:
                題有['至少一個 wave 有回'] += 1
            句總 += len(sents) - 1
            句有證據 += len(src_sent)
    out = {'題數': len(qs), 'wave 數': len(fams), '載入成功': len(mods), '秒': round(time.time() - t0, 1), '題有': dict(題有), '非問句句數': 句總, '有 wave 證據對得回的句數': 句有證據, '命中前30': 命中.most_common(30), '有證據前30': 有證據.most_common(30), '例': 例}
    (HERE / '探W109波.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('例',)}, ensure_ascii=False)[:2500])
if __name__ == '__main__':
    main()
