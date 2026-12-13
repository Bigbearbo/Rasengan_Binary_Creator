# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺口推薦v2 as G
V5F = HERE / '探索模式全量_正式_W70全量_v5_B10語意守門_20261126.json'
V7F = HERE / 'v7重讀_正式_20261126.json'

def _block_net(R):

    class _Dead:
        last = {}

        def __call__(self, *a, **k):
            raise RuntimeError('上限：離線重放不叫 API')

    class _M:
        chat = _Dead()
    R.ds = _M()

def replay(R, X, V7G, ids, qs, prompt):
    R.use_prompt(prompt)
    R.ABLATE = True
    orig = R.read_once_ext

    def read_once_ext(pid, variant, sents, *a, **k):
        r = orig(pid, variant, sents, *a, **k)
        if r['status'] == 'ok':
            g = X.語意守門(sents, r['objs']) + V7G.守門(sents, r.get('lines') or [])
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
        return r
    R.read_once_ext = read_once_ext
    out = {}
    try:
        for pid in ids:
            r = R.read_problem(pid, qs[pid])
            out[pid] = {'final': r['final']['status'], '值': r['final'].get('value'), '拒答原因': r['final'].get('拒答原因'), 'A': r['A'].get('lines') or [], 'B': r['B'].get('lines') or [], '前綴': r['A'].get('prefix'), '句': r['句']}
    finally:
        R.read_once_ext = orig
    return out

def judge(v, g):
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--腦', default='工作區')
    ap.add_argument('--存', default=None)
    a = ap.parse_args()
    G.load_brain(a.腦)
    R, X = (G.R, G.X)
    _block_net(R)
    import 讀題_提示v7 as V7
    import v7守門 as V7G
    import importlib
    importlib.reload(V7G)
    V7.install(R)
    import 探索模式_全量 as F
    qs = dict(F.all_problems())
    v5 = {t['id']: t for t in json.loads(V5F.read_text(encoding='utf-8'))['題']}
    v7 = {t['id']: t for t in json.loads(V7F.read_text(encoding='utf-8'))['題']}
    ids5 = [i for i in v5 if i not in set(R.V5_EXAMPLE_IDS) and i in qs]
    ids7 = [i for i in v7 if i in qs]
    res = {'v5': replay(R, X, V7G, ids5, qs, 'v5'), 'v7': replay(R, X, V7G, ids7, qs, 'v7')}
    gold = X.load_gold()
    S = {'作者': 'Claude子代理（v7錯答守門）', '程式腦': G.brain_id(a.腦)}
    for src, formal in (('v5', v5), ('v7', v7)):
        c = Counter()
        diff = []
        for pid, r in res[src].items():
            j = judge(r['值'], gold[pid]) if r['final'] == 'ok' else '拒'
            r['判'] = j
            c[j] += 1
            f = formal[pid]['final']
            fj = judge(f.get('value'), gold[pid]) if f['status'] == 'ok' else '拒'
            if fj != j:
                diff.append((pid, fj, j))
        S[src] = {'對': c['對'], '錯': c['錯'], '拒': c['拒'], '跟正式不同': len(diff), '不同明細': Counter((f'{x}→{y}' for _, x, y in diff)), '不同題': diff[:60], '錯題': sorted((p for p, r in res[src].items() if r['判'] == '錯'))}
    print(json.dumps(S, ensure_ascii=False, indent=1, default=str))
    if a.存:
        (HERE / f'錯答守門重放_{a.存}.json').write_text(json.dumps({'統計': S, '題': res}, ensure_ascii=False, indent=0, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
