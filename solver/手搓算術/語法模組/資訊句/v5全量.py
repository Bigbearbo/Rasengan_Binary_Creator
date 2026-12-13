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
import 探索模式_全量 as F
import 探索模式 as X
WHO = 'Claude子代理（v5全量）'
F.WHO = WHO
F.CFG['版'] = 'v5'
X.zero_start_adds = lambda objs: ([], [])
FRONT1000 = HERE / '探索模式全量_統計_W70全量_20261125.json'
W95 = HERE / '探索模式全量_W95已答題號_20261126.json'

def set_tag(tag):
    F.TAG = tag
    for k in ('正式', '探索', '判分'):
        F.OUT[k] = HERE / f'探索模式全量_{k}_{tag}.json'

def wire_formal():
    import 讀題_LLM as R
    orig = R.read_once

    def read_once(pid, variant, sents):
        r = orig(pid, variant, sents)
        if r['status'] == 'ok':
            g = X.語意守門(sents, r['objs'])
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
        return r
    R.read_once = read_once

def wire_explore():
    orig_solve = F.explore_solve

    def explore_solve(Rm, B, sents, blocks, n_blocks):
        res = orig_solve(Rm, B, sents, blocks, n_blocks)
        if res.get('status') == 'ok' and res.get('lines'):
            import 解析
            try:
                g = X.語意守門(sents, 解析.parse(res['lines']))
            except Exception:
                g = []
            if g:
                res['守門'] = list(dict.fromkeys(list(res.get('守門') or []) + g))
        return res
    F.explore_solve = explore_solve

def front1000():
    return json.loads(FRONT1000.read_text(encoding='utf-8'))['前1000新題_題號']

def phase_ids(phase):
    import 讀題_LLM as R
    probs = [json.loads(x) for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()]
    ids = [r['id'] for r in probs]
    hashes = {}
    for v in ('v3', 'v4', 'v5'):
        R.use_prompt(v)
        hashes[v] = R.PROMPT_HASH['A']
    R.use_prompt('v5')

    def has(i, v):
        return bool(R.cache_get(f'{i}|A|{hashes[v]}'))
    p1 = [i for i in ids if has(i, 'v5') or not (has(i, 'v3') or has(i, 'v4'))]
    if phase == 1:
        return p1
    s1 = set(p1)
    return [i for i in ids if i not in s1]

def j(status, value, g):
    if status != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(value)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def grade(Fm, Xm, gold, i):
    f, x = (Fm.get(i), Xm.get(i))
    jf = j(f['final']['status'], f['final'].get('value'), gold[i]) if f else '未跑'
    jx = j(x['status'], x.get('value'), gold[i]) if x else '未跑'
    jm = (jx if x['status'] == 'ok' and (not x.get('守門')) else '拒') if x else '未跑'
    return {'正式': jf, '中間': jm, '探索': jx}

def load(path):
    return {t['id']: t for t in json.loads(Path(path).read_text(encoding='utf-8'))['題']}

def replay992(step):
    F.CFG['題號'] = set(front1000())
    set_tag('W70前1000_v5_B10語意守門_20261126')
    if step == '正式':
        wire_formal()
        return F.run_formal(4, True, 0.0001)
    if step == '探索':
        wire_explore()
        return F.run_explore(4, True)
    import 讀題_LLM as R
    ids = sorted((i for i in F.CFG['題號'] if i not in R.V5_EXAMPLE_IDS), key=F.nid)
    gold = X.load_gold()
    old = (load(HERE / '探索模式全量_正式_W70前1000_v5_B10_20261125.json'), load(HERE / '探索模式全量_探索_W70前1000_v5_無起始0_B10_20261125.json'))
    new = (load(F.OUT['正式']), load(F.OUT['探索']))
    ids = [i for i in ids if i in old[0] and i in new[0] and (i in old[1]) and (i in new[1])]
    G0 = {i: grade(*old, gold, i) for i in ids}
    G1 = {i: grade(*new, gold, i) for i in ids}
    out = {'題數': len(ids), '說明': 'v5 快取＋B10，左＝原跑、右＝加語意守門（探索模式.語意守門）'}
    for k in ('正式', '中間', '探索'):
        c0, c1 = (Counter((G0[i][k] for i in ids)), Counter((G1[i][k] for i in ids)))
        out[k] = {'原': [c0['對'], c0['錯'], c0['拒']], '加守門': [c1['對'], c1['錯'], c1['拒']], '對變拒': [i for i in ids if G0[i][k] == '對' and G1[i][k] != '對'], '錯變拒': [i for i in ids if G0[i][k] == '錯' and G1[i][k] != '錯'], '仍錯': [i for i in ids if G1[i][k] == '錯']}
    hits = Counter((g for i in ids for g in new[1][i].get('守門') or [] if g.startswith('語意')))
    out['探索_語意守門觸發'] = dict(hits)
    out['正式_語意守門拒答'] = Counter((str(new[0][i]['final'].get('拒答原因')) for i in ids if '語意' in str(new[0][i]['final'].get('拒答原因')))).most_common()
    p = HERE / 'v5全量_語意守門重放992_20261126.json'
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1))

def judge():
    import 讀題_LLM as R
    probs = [json.loads(x) for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()]
    allids = [r['id'] for r in probs]
    V5F, V5X = (load(F.OUT['正式']), load(F.OUT['探索']))
    olds = [('v3', load(HERE / '探索模式全量_正式_W70全量_20261125.json'), load(HERE / '探索模式全量_探索_W70全量_20261125.json'))]
    gold = X.load_gold()
    excl = set(R.V5_EXAMPLE_IDS)
    ids = [i for i in allids if i not in excl]
    rows = {}
    src = Counter()
    for i in ids:
        if i in V5F and i in V5X:
            g = grade(V5F, V5X, gold, i)
            g['版'] = 'v5'
            x = V5X[i]
        else:
            g, x = (None, None)
            for name, Fo, Xo in olds:
                if i in Fo and i in Xo and (not (Fo[i]['final'].get('拒答原因') or '').startswith('LLM 失敗')):
                    g = grade(Fo, Xo, gold, i)
                    g['版'] = name
                    x = Xo[i]
            if g is None:
                g = {'正式': '未讀', '中間': '未讀', '探索': '未讀', '版': '未讀'}
        src[g['版']] += 1
        g['守門數'] = len((x or {}).get('守門') or [])
        g['守門'] = (x or {}).get('守門') or []
        g['猜'] = (x or {}).get('猜') or []
        g['值'] = (x or {}).get('value')
        g['正式值'] = (V5F.get(i) or {}).get('final', {}).get('value')
        g['gold'] = gold[i]
        rows[i] = g
    S = {'題數（扣提示例子 8 題）': len(ids), '來源版本': dict(src), '例子題': sorted(excl, key=F.nid)}

    def tier(sub, k):
        c = Counter((rows[i][k] for i in sub))
        return {x: c.get(x, 0) for x in ('對', '錯', '拒', '未讀')}
    S['合併_全部'] = {k: tier(ids, k) for k in ('正式', '中間', '探索')}
    v5ids = [i for i in ids if rows[i]['版'] == 'v5']
    S['只看v5讀的'] = {'題數': len(v5ids)} | {k: tier(v5ids, k) for k in ('正式', '中間', '探索')}
    newids = [i for i in v5ids if i not in set(front1000())]
    S['本輪新讀（前1000以外）'] = {'題數': len(newids)} | {k: tier(newids, k) for k in ('正式', '中間', '探索')}
    ans = [i for i in ids if rows[i]['探索'] in ('對', '錯')]
    by = {}
    for i in ans:
        by.setdefault(min(rows[i]['守門數'], 3), Counter())[rows[i]['探索']] += 1
    S['依守門數（探索作答）'] = {k: [v['對'], v['錯'], round(v['對'] / (v['對'] + v['錯']), 3)] for k, v in sorted(by.items())}
    S['正式錯'] = [i for i in ids if rows[i]['正式'] == '錯']
    S['中間錯'] = [i for i in ids if rows[i]['中間'] == '錯']
    S['語意守門_探索觸發'] = Counter((g for i in ids for g in rows[i]['守門'] if g.startswith('語意'))).most_common()
    S['正式拒答原因前10'] = Counter((re.split('[：:（(「]', re.sub('^(兩次都拒|讀題[AB])：', '', str((V5F.get(i) or {}).get('final', {}).get('拒答原因'))))[0][:24] for i in v5ids if rows[i]['正式'] == '拒')).most_common(10)
    w95 = json.loads(W95.read_text(encoding='utf-8'))
    base_ok = sum((1 for v in w95.values() if v == 'correct'))
    base_bad = sum((1 for v in w95.values() if v != 'correct'))
    S['W95'] = {'W95已答': len(w95), 'W95對': base_ok, 'W95錯': base_bad, 'W95已答且在6305裡': len(set(w95) & set(allids)), '其中W95對': sum((1 for i in set(w95) & set(allids) if w95[i] == 'correct'))}
    for k in ('正式', '中間', '探索'):
        new_ok = [i for i in ids if rows[i][k] == '對' and w95.get(i) != 'correct']
        new_bad = [i for i in ids if rows[i][k] == '錯' and i not in w95]
        S['W95'][k] = {'6305中對': S['合併_全部'][k]['對'], '淨增對': len(new_ok), '淨增錯': len(new_bad), '整個train估計對': base_ok + len(new_ok), '整個train估計錯': base_bad + len(new_bad), '對率_7473': round((base_ok + len(new_ok)) / 7473, 4)}
    spent = sum((t.get('cost', 0) for t in V5F.values() if t.get('fresh')))
    S['本輪正式新花費'] = round(spent, 4)
    F.OUT['判分'].write_text(json.dumps({'題': rows}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    p = HERE / f'探索模式全量_統計_{F.TAG}.json'
    p.write_text(json.dumps(S, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in S.items() if k not in ('中間錯',)}, ensure_ascii=False, indent=1, default=str))

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('重放992')
    p.add_argument('步', choices=['正式', '探索', '比較'])
    p = sub.add_parser('正式')
    p.add_argument('--階段', type=int, default=1)
    p.add_argument('--上限', type=float, default=0.9)
    p.add_argument('--workers', type=int, default=4)
    p = sub.add_parser('探索')
    p.add_argument('--workers', type=int, default=4)
    sub.add_parser('判分')
    a = ap.parse_args()
    set_tag('W70全量_v5_B10語意守門_20261126')
    if a.cmd == '重放992':
        return replay992(a.步)
    if a.cmd == '正式':
        wire_formal()
        F.CFG['題號'] = set(phase_ids(a.階段))
        print(f"階段 {a.階段}：{len(F.CFG['題號'])} 題", flush=True)
        F.run_formal(min(a.workers, 4), False, a.上限)
    elif a.cmd == '探索':
        wire_explore()
        F.CFG['題號'] = None
        F.run_explore(min(a.workers, 4), True)
    elif a.cmd == '判分':
        judge()
if __name__ == '__main__':
    main()
