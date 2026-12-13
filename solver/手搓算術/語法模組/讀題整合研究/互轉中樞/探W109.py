# -*- coding: utf-8 -*-
import collections, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 中樞 as H
import 逐句多路 as M
import 共用前處理 as P

def main():
    前 = int(sys.argv[sys.argv.index('--前') + 1]) if '--前' in sys.argv else 200
    dev, _ = H.資料(None)
    qs = []
    for p in dev:
        if p['整題'] not in qs:
            qs.append(p['整題'])
    qs = qs[:前]
    rel, 轉出, 無表, 例 = (collections.Counter(), collections.Counter(), 0, collections.defaultdict(list))
    for q in qs:
        try:
            dec = M._w109(q)
        except Exception:
            無表 += 1
            continue
        facts = (dec.get('state_table') or {}).get('facts') or []
        if not facts:
            無表 += 1
        sents = P.sentences(q)
        for f in facts:
            r = f.get('relation') or f.get('type') or '?'
            rel[r] += 1
            try:
                g = M.轉(f, {'q': q, '單位': {}, '主體': H._主體(q)})
            except Exception:
                g = None
            if g:
                轉出[r] += 1
            elif len(例[r]) < 2:
                例[r].append({k: v for k, v in f.items() if k in ('relation', 'type', 'role', 'reference', 'amount', 'unit', 'owner', 'item', 'coefficient', 'offset', 'direction', 'rate', 'basis', 'raw_source', 'source', 'expression', 'commodity', 'per_parent', 'phase')})
    out = {'題數': len(qs), '無 state_table 題': 無表, 'relation 分布': rel.most_common(), '轉得出': dict(轉出), '轉不出例': dict(例)}
    (HERE / '探W109.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '轉不出例'}, ensure_ascii=False)[:3000])
if __name__ == '__main__':
    main()
