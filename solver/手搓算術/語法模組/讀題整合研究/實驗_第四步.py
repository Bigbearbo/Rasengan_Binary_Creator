# -*- coding: utf-8 -*-
import collections, json, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題'):
    sys.path.insert(0, str(p))
import 逐句多路 as M
import 混合入口 as H
import 混合入口_守門 as G

def judge(st, v, g):
    if st != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def main():
    t0 = time.time()
    K, R = M._K()
    D = K.load()
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, _ = K.split_ids(ids)
    learn = set(tr)
    res = {'作者': 'Claude子代理-程式讀題整合研究', '日期': '2026-11-28'}
    rep = {}
    for tag, on in (('關', False), ('開', True)):
        H.逐句多路強制 = on
        M.新關係開 = True
        G.REPLAY_OUT = HERE / f'重播955_{tag}.json'
        G.重播()
        rep[tag] = json.loads(G.REPLAY_OUT.read_text(encoding='utf-8'))['題']
        print(tag, 'done', round(time.time() - t0), flush=True)
    H.逐句多路強制 = None
    import 探索模式 as X
    probs = {json.loads(x)['id']: json.loads(x)['question'] for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()}
    off, on = (rep['關'], rep['開'])
    M.新關係開 = False
    v0 = {}
    for i in off:
        if off[i]['路由'] == '規則先答':
            v0[i] = off[i]['grade']
            continue
        r = M.讀(probs[i])
        if r['status'] == 'ok' and (not G.現金基準守門(probs[i])):
            v0[i] = judge('ok', r['value'], off[i]['gold'])
        else:
            v0[i] = off[i]['grade']
    M.新關係開 = True
    g = {'correct': '對', 'wrong': '錯', 'refused': '拒'}
    A = {}
    for nm, row in (('關', {i: g[off[i]['grade']] for i in off}), ('v0', {i: g.get(v0[i], v0[i]) for i in off}), ('開', {i: g[on[i]['grade']] for i in on})):
        A[nm] = dict(collections.Counter(row.values()))
        A[nm + '_交叉'] = dict(collections.Counter((f"{g[off[i]['grade']]}→{row[i]}" for i in off if g[off[i]['grade']] != row[i])))
    A['開_路由'] = dict(collections.Counter((on[i]['路由'] for i in on)))
    A['開_變化'] = [{'題': i, '關': g[off[i]['grade']], '開': g[on[i]['grade']], '路由': on[i]['路由'], '值': on[i]['value'], '標答': on[i]['gold'], '在1577學': i in learn} for i in on if off[i]['grade'] != on[i]['grade']]
    A['逐句多路作答'] = [{'題': i, '判': g[on[i]['grade']], '值': on[i]['value'], '標答': on[i]['gold'], '在1577學': i in learn} for i in on if on[i]['路由'].startswith('逐句多路')]
    A['和1577學重疊題數'] = sum((i in learn for i in on))
    A['逐句多路例外'] = H.逐句多路例外[:10]
    res['955重播'] = A
    print(json.dumps({k: v for k, v in A.items() if not isinstance(v, list)}, ensure_ascii=False), flush=True)
    sv = json.loads((HERE / 'W109關係普查_全量.json').read_text(encoding='utf-8'))['逐題']
    offi = {}
    for i, x in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        offi[f'train-{i}'] = json.loads(x)
    L = [(p, offi[p]['question'], offi[p]['answer'].split('####')[-1].strip().replace(',', '')) for p, v in sv.items() if v['證書'] != 'closed_source']
    res['W109有表未證書'] = 比(L, learn)
    print(json.dumps(res['W109有表未證書']['計數'], ensure_ascii=False), round(time.time() - t0), flush=True)
    res['考卷'] = 比([(x['id'], x['q'], x['標答']) for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))], learn)
    res['1577驗'] = 比([(p, D[p]['q'], D[p]['標答']) for p in ids if p not in learn], learn)
    for k in ('考卷', '1577驗'):
        print(k, json.dumps(res[k]['計數'], ensure_ascii=False), flush=True)
    (HERE / 'result_第四步.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')

def 比(L, learn):
    c, rows = (collections.Counter(), [])
    for pid, q, gd in L:
        M.新關係開 = False
        r0 = M.讀(q)
        M.新關係開 = True
        r1 = M.讀(q)
        j0, j1 = (judge(r0['status'], r0['value'], gd), judge(r1['status'], r1['value'], gd))
        part = '學' if pid in learn else '外'
        c[f'v0:{j0}'] += 1
        c[f'新:{j1}'] += 1
        c[f'新({part}):{j1}'] += 1
        if j0 != j1:
            c[f'{j0}→{j1}'] += 1
            rows.append({'題': pid, 'v0': j0, '新': j1, '值': r1['value'], '標答': gd, '拒因': r1['拒因'], '在1577學': pid in learn, '逐句': [{'句號': x['句號'], '判': x['判'], '路': x['路']} for x in r1['逐句']]})
        for x in r1['逐句']:
            for k in x['路']:
                c['句有路:' + k] += 1
        c['拒因:' + str(r1['拒因'])[:14]] += j1 == '拒'
        if j1 == '錯':
            rows.append({'題': pid, '新仍錯': True, '值': r1['value'], '標答': gd, 'lines': r1['lines']})
    return {'題': len(L), '計數': dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:60]), '變化': rows}
if __name__ == '__main__':
    main()
