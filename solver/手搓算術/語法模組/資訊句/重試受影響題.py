# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺口推薦v2 as G
DEFAULT_SNAP = HERE / '缺口快照_3b9dd3a2.json'

def pick(P, sig, prefix=False):
    if sig == '全部':
        return [k for k, r in P.items() if r['final'] != 'ok']
    out = []
    for k, r in P.items():
        if r['final'] == 'ok':
            continue
        ss = [s['簽名'] for s in r.get('簽名') or []]
        if any((s.startswith(sig) if prefix else s == sig for s in ss)):
            out.append(k)
    return out

def rerun(keys):
    keys = set(keys)
    res = {}
    for src, pid, sents, reads in G.sources(('v5', 'ds')):
        key = f'{src}|{pid}'
        if key not in keys:
            continue
        final, bad, out = G.run_problem(src, pid, sents, reads)
        rec = {'final': final['status'], '值': final.get('value'), '句': sents}
        if bad is not None:
            if src != 'v5':
                bad['原ask'] = G.ORIG_ASK.get(pid, [])
            rec['新簽名'] = list(G.signatures(bad, sents).keys())
            rec['拒答原因'] = bad.get('拒答原因')
        rec['資訊句'] = (out[0]['資訊句'] if out else [])[:30]
        res[key] = rec
    return res

def judge(v, g):
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def one(sig, P, snap, brain, prefix=False, regress=False, quiet=False, gold=None):
    keys = pick(P, sig, prefix)
    okk = [k for k, r in P.items() if r['final'] == 'ok'] if regress else []
    res = rerun(keys + okk)
    gold = gold or G.R.load_gold('未解')
    T = Counter()
    rows, wrong = ([], [])
    for k in keys:
        r = res.get(k)
        if r is None:
            T['未重跑'] += 1
            continue
        pid = k.split('|')[1]
        j = judge(r['值'], gold.get(pid)) if r['final'] == 'ok' else '拒'
        T[{'對': '新對', '錯': '新錯', '拒': '仍拒'}[j]] += 1
        row = {'鍵': k, '判': j, '值': r['值'], '新簽名': r.get('新簽名'), '拒答原因': (r.get('拒答原因') or '')[:200]}
        if j == '錯':
            row.update({'標答': gold.get(pid), '原文': ' '.join(r['句'])[:400], '資訊句': r['資訊句'][:12]})
            wrong.append(row)
        rows.append(row)
    reg = Counter()
    reg_rows = []
    for k in okk:
        r = res.get(k)
        pid = k.split('|')[1]
        before = judge(P[k]['值'], gold.get(pid))
        after = judge(r['值'], gold.get(pid)) if r and r['final'] == 'ok' else '拒'
        reg[f'{before}→{after}'] += 1
        if before != after:
            reg_rows.append({'鍵': k, '前': before, '後': after, '值': r and r['值'], '新簽名': r and r.get('新簽名')})
    shift = Counter((s for row in rows if row['判'] == '拒' for s in (row['新簽名'] or [])[:1]))
    out = {'作者': G.WHO, '簽名': sig, '前綴': prefix, '快照': Path(snap).name, '快照程式腦': json.loads(Path(snap).read_text(encoding='utf-8'))['程式腦'], '程式腦': G.brain_id(brain), '受影響題': len(keys), '結果': dict(T), '新對題': [r['鍵'] for r in rows if r['判'] == '對'], '新錯': wrong, '仍拒的新簽名': shift.most_common(15), '逐題': rows}
    if regress:
        out['原本答的題'] = {'數': len(okk), '變化': dict(reg), '有變的': reg_rows}
    safe = re.sub('[\\\\/:*?\\"<>|\\s]+', '_', sig)[:40]
    p = HERE / f"重試結果_{out['程式腦']}_{safe}.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    if not quiet:
        print(f"簽名「{sig}」：受影響 {len(keys)} 題 → {dict(T)}（程式腦 {out['程式腦']}；快照 {Path(snap).name}）")
        for w in wrong:
            print(f"  新錯 {w['鍵']} 值={w['值']} 標答={w['標答']}")
        if regress:
            print(f'  原本答的 {len(okk)} 題：{dict(reg)}')
        print(f'  → {p.name}')
    return out

def cut(rid, keys, gold, base=None):
    base = dict(base or {})
    G.B.rule_force({**base, rid: False})
    r0 = rerun(keys)
    G.B.rule_force({**base, rid: True})
    r1 = rerun(keys)
    G.B.rule_force(base)
    T = Counter()
    ch = []
    for k in keys:
        pid = k.split('|')[1]
        a, b = (r0.get(k), r1.get(k))
        if a is None or b is None:
            continue
        ja = judge(a['值'], gold.get(pid)) if a['final'] == 'ok' else '拒'
        jb = judge(b['值'], gold.get(pid)) if b['final'] == 'ok' else '拒'
        if ja == jb and a['值'] == b['值']:
            continue
        lab = {('拒', '對'): '救題', ('拒', '錯'): '新錯', ('對', '錯'): '改壞', ('對', '拒'): '改壞', ('錯', '對'): '修正', ('錯', '拒'): '錯變拒', ('錯', '錯'): '錯換錯', ('對', '對'): '對換對'}.get((ja, jb), f'{ja}→{jb}')
        T[lab] += 1
        ch.append({'鍵': k, '前': ja, '後': jb, '前值': a['值'], '後值': b['值'], '標答': gold.get(pid), '類': lab, '原文': ' '.join(b['句'])[:400], '資訊句': b['資訊句'][:12]})
    st = {'受影響': len(keys), '有變': len(ch), '救題': T['救題'], '新錯': T['新錯'], '改壞': T['改壞'], '修正': T['修正'], '其他': {k: v for k, v in T.items() if k not in ('救題', '新錯', '改壞', '修正')}}
    st['淨效益'] = st['救題'] + st['修正'] - st['新錯'] - st['改壞']
    return {'統計': st, '逐題變化': ch}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('簽名', help='缺口簽名（照 缺口清單_最新.md）；「全部」＝所有拒答題；「清單前」＝清單前 N 類各跑一次')
    ap.add_argument('--快照', default=str(DEFAULT_SNAP))
    ap.add_argument('--腦', default='HEAD')
    ap.add_argument('--前綴', action='store_true')
    ap.add_argument('--查退步', action='store_true')
    ap.add_argument('--前', type=int, default=20)
    ap.add_argument('--只切', default=None, help='#340：規則登記表的規則 id；同批題只切這一條（關→開）前後對照')
    a = ap.parse_args()
    G.load_brain(a.腦)
    P = json.loads(Path(a.快照).read_text(encoding='utf-8'))['題']
    if a.只切:
        keys = pick(P, a.簽名, a.前綴) + ([k for k, r in P.items() if r['final'] == 'ok'] if a.查退步 else [])
        o = cut(a.只切, keys, G.R.load_gold('未解'))
        safe = re.sub('[\\\\/:*?\\"<>|\\s]+', '_', a.簽名)[:30]
        p = HERE / f'重試結果_{G.brain_id(a.腦)}_只切{a.只切}_{safe}.json'
        p.write_text(json.dumps({'作者': 'Claude子代理（#340 自補規則 v0）', '規則': a.只切, '簽名': a.簽名, **o}, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f"只切 {a.只切}（{a.簽名}，{len(keys)} 題）：{o['統計']}\n  → {p.name}")
        return
    if a.簽名 != '清單前':
        one(a.簽名, P, a.快照, a.腦, a.前綴, a.查退步)
        return
    L = json.loads((HERE / '缺口清單_最新.json').read_text(encoding='utf-8'))['類'][:a.前]
    gold = G.R.load_gold('未解')
    summ = []
    for e in L:
        o = one(e['簽名'], P, a.快照, a.腦, quiet=True, gold=gold)
        summ.append({'名次': e['名次'], '簽名': e['簽名'], '受影響': o['受影響題'], **o['結果']})
        print(f"  {e['名次']:>2} {e['簽名'][:40]:<40} {o['受影響題']:>4} {o['結果']}")
    (HERE / f'重試結果_{G.brain_id(a.腦)}_清單前{a.前}.json').write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
