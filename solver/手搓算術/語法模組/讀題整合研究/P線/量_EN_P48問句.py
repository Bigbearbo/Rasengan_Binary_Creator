# -*- coding: utf-8 -*-
import sys, json, collections
sys.path.insert(0, 'pk')
sys.path.insert(0, '__internal__/問句量尺')
from p45.compose import R, V, T, read as compose, Schemas
from p43.tree_adapter import ExistingRuleTree
from p46 import references as F
from p47 import query_scope as Q
from p48 import group_alias as A
import 判分 as J
L = V.LexicalTools(live=False)
TOOLS = R.Tools(V.VerbTools(L))
TREE = ExistingRuleTree()
S = Schemas()
qs = {}
for l in open('pk/p23dev/published_dev_questions.jsonl', encoding='utf8'):
    x = json.loads(l)
    qs[x['id']] = x['question']
d = json.load(open('__internal__/result_問句量老實_v1.json', encoding='utf8'))

def p48(t):
    p = T.read(t, TOOLS, TREE)
    g = compose(t, p, TOOLS, S)
    r = F.read(t, p, g)
    q = Q.read(t, p, g, r)
    return A.read(t, p, g, r, q, L)
out = {}
miss = 0
for arm in ('a', 'a補僅改'):
    c = collections.Counter()
    ex = []
    for x in d[arm]['細']:
        i = x['題號']
        if i not in qs:
            miss += 1
            continue
        if i not in out:
            out[i] = p48(qs[i])
        z = out[i]
        cand = []
        for dd in z['descriptions']:
            if dd['query']:
                cand += [c2 for c2 in dd['candidates'] if c2.get('members')]
        std = {'主': x['標準'][0], '物': x['標準'][1], '時': x['標準'][2], '問句': x['問句']}
        r = x['讀']
        base = x['結果']
        c['P48單獨_有候選題'] += bool(cand)
        new = base
        if cand and r:
            m = cand[0]['members']
            new = J.判(std, [' '.join(m), r[1], r[2]])['結果']
        c['補後_' + new] += 1
        c['原_' + base] += 1
        if new != base:
            ex.append((i, base, new, x['問句'][:80], r, x['標準']))
    print(arm, dict(c), '變', len(ex), ex)
print('miss', miss)
nd = [(i, [(dd['source']['text'], dd['status']) for dd in z['descriptions'] if dd['query']]) for i, z in out.items() if any((dd['query'] for dd in z['descriptions']))]
print('questions in 949 with query descriptions', len(nd))
for i, z in out.items():
    for dd in z['descriptions']:
        if dd['query'] and dd['candidates']:
            print(i, dd['source']['text'], [(c['members'], c['match']) for c in dd['candidates']])
