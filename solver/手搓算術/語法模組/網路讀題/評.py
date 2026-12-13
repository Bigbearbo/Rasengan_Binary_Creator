# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import sys
from collections import Counter
import 共用 as C

def main(groups):
    ext = json.loads((C.HERE / '外部167.json').read_text(encoding='utf-8'))
    gen = {t['id']: t for t in json.loads((C.HERE / '產題.json').read_text(encoding='utf-8'))['題']}
    rt = json.loads((C.HERE / '真題配對.json').read_text(encoding='utf-8'))['題']
    for g in groups:
        d = json.loads((C.HERE / f'讀法_{g}.json').read_text(encoding='utf-8'))
        res = {}
        for name, probs in d['讀'].items():
            for key, outs in probs.items():
                sents = ext[key]['句'] if name == '外部167' else gen[key]['句'] if name == '產題test' else rt[key]['句']
                ls = [(n, b) for n, o in outs for b in C.拆行(o)]
                st, v, why = C.評(sents, ls)
                res[name, key] = (st, v, why, outs)
        G = C.gold()
        tal = {'真題test切': Counter(), '外部原題150': Counter(), '外部變形17': Counter(), '產題test': Counter()}
        per = {}
        for (name, key), (st, v, why, outs) in res.items():
            if name == '外部167':
                e = ext[key]
                gold = e['標答'] if e['批'] == '變形' else G[key]
                bucket = '外部變形17' if e['批'] == '變形' else '外部原題150'
            elif name == '產題test':
                gold, bucket = (gen[key]['答'], '產題test')
            else:
                gold, bucket = (G[key], '真題test切')
            j = C.judge(st, v, gold)
            tal[bucket][j] += 1
            if name == '外部167':
                per[key] = {'判': j, '值': v, '拒因': why, '讀法': outs}
        doc = {'作者': C.WHO, '組': g, **{k: d[k] for k in ('訓練對', '參數', '步', '秒', '選的epoch', 'val真題逐句', 'val產題逐句')}, '整題（對錯拒）': {k: dict(v) for k, v in tal.items()}, '外部逐題': per}
        (C.HERE / f'結果_{g}.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
        print(g, json.dumps({k: doc[k] for k in ('val真題逐句', 'val產題逐句', '整題（對錯拒）')}, ensure_ascii=False), flush=True)
if __name__ == '__main__':
    main(sys.argv[1:] or ['真', '產', '混'])
