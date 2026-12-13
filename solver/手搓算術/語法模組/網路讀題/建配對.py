# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import pickle
import re
import time
from collections import Counter
import 共用 as C
OUT = C.HERE / '真題配對.json'
順序 = [('v7', 'A'), ('v7', 'B'), ('v5', 'A'), ('v5', 'B'), ('視窗DeepSeek', 'A')]

def rows_lines(rows):
    out = []
    for r in rows or []:
        b = (r.get('行') or '').strip()
        if r.get('守門') or not b or b == 'skip':
            continue
        out.append((int(r['n']), b))
    return out

def main():
    t0 = time.time()
    S = C.env()['S']
    PR = pickle.loads(S.PKL.read_bytes())
    ext = C.外部167()
    外部原題 = {v['題號'] for v in ext.values() if v['批'] != '變形'} | {v['原題'] for v in ext.values() if v['批'] == '變形'}
    import 校正卡 as K
    已驗 = {}
    for g in K.載入().values():
        if g['狀態'] == '已驗':
            已驗.setdefault(g['題號'], g)
    cand = {}
    skip = Counter()
    for pid, P in PR.items():
        if not C.可用(pid, P['q']):
            skip['範圍守門'] += 1
            continue
        if pid in 外部原題:
            skip['外部167'] += 1
            continue
        xs = []
        if pid in 已驗:
            r = K.取卡(pid, 底版='v7')
            if r['套用'] and r['lines']:
                xs.append(('校正卡已驗', [(int(n), b) for n, b in r['lines'] if b.strip() != 'skip']))
        for src, rd in 順序:
            x = (P['源'].get(src) or {}).get(rd)
            if x and x.get('status') == 'ok':
                ls = rows_lines(x.get('rows'))
                if ls:
                    xs.append((f'{src}{rd}', ls))
        if xs:
            cand[pid] = (P, xs)
    print(f'候選題 {len(cand)}，略過 {dict(skip)}，{time.time() - t0:.0f}s', flush=True)
    G = C.gold()
    題, 判 = ({}, Counter())
    for k, (pid, (P, xs)) in enumerate(cand.items(), 1):
        sents = P['句']
        for src, ls in xs:
            st, v, why = C.評(sents, ls)
            j = C.judge(st, v, G[pid])
            判[src, j] += 1
            if j == '對':
                by = {}
                for n, b in ls:
                    by.setdefault(n, []).append(b)
                題[pid] = {'切': C.切(pid), '源': src, '句': sents, '行': by, '值': v}
                break
        if k % 300 == 0:
            print(f'  {k}/{len(cand)} 收 {len(題)} {time.time() - t0:.0f}s', flush=True)
    配對 = []
    for pid, d in 題.items():
        for n in range(1, len(d['句']) + 1):
            ls = d['行'].get(n, [])
            配對.append({'pid': pid, 'n': n, '切': d['切'], 'in': C.輸入(d['句'], n), 'out': ' ; '.join(ls) if ls else 'skip'})
    概念 = Counter()
    for p in 配對:
        for b in C.拆行(p['out']):
            m = re.match('\\s*([a-z_]+)\\(', b)
            概念[m.group(1) if m else '?'] += 1
    stat = {'作者': C.WHO, '題': len(題), '依源': dict(Counter((d['源'] for d in 題.values()))), '依切_題': dict(Counter((d['切'] for d in 題.values()))), '配對': len(配對), '依切_配對': dict(Counter((p['切'] for p in 配對))), 'skip句': sum((p['out'] == 'skip' for p in 配對)), '概念分布（行）': dict(概念.most_common()), '重評判分': {f'{a}/{b}': n for (a, b), n in sorted(判.items())}, '略過': dict(skip), '秒': round(time.time() - t0)}
    OUT.write_text(json.dumps({'統計': stat, '題': 題, '配對': 配對}, ensure_ascii=False, indent=0), encoding='utf-8')
    print(json.dumps(stat, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
