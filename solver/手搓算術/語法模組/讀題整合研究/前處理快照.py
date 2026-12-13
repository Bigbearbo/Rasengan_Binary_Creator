# -*- coding: utf-8 -*-
import hashlib
import json
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD / '資訊句', MOD / '句法讀題', MOD / '吸收讀題', MOD / '讀法收割', MOD / '外包' / 'D', MOD / '資訊句' / '自動放積木', MOD):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

def h(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()[:16]

def 語料():
    import 構式讀題 as K
    import 填表讀題 as T
    qs = {x['id']: x['q'] for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))}
    for p, d in K.load().items():
        qs[p] = d['q']
    for k, v in json.loads(T.SIDE.read_text(encoding='utf-8'))['題'].items():
        qs['352:' + k] = v['q']
    return qs

def part_基本():
    import 讀題_LLM as L
    import 拆句 as S
    import 構式讀題 as K
    import 填表讀題 as T
    import 產卡引擎 as D
    import 收割 as H
    import 自動放積木 as AB
    import 解壓 as Z
    qs = 語料()
    out = {'sentences': {}, '表': {}, 'lem': {}}
    for nm, f in (('讀題_LLM', L.sentences), ('拆句', S.sentences), ('構式讀題', K.sentences), ('填表讀題', T.sentences), ('產卡引擎', D.sentences)):
        out['sentences'][nm] = {k: f(q) for k, q in qs.items()}
    out['表'] = {'填表.WNUM': T.WNUM, '填表.MULTW': T.MULTW, '填表.FRACW': T.FRACW, '填表.FRACW2': T.FRACW2, '填表.MULTW2': T.MULTW2, '填表.SCALEW': T.SCALEW, '構式.WNUM': K.WNUM, '構式.SCALE': K.SCALE, '構式.MULT': {k: str(v) for k, v in K.MULT.items()}, '構式.ORDFRAC': K.ORDFRAC, '收割.NUMW': H.NUMW, '產卡.NUMW': D.NUMW, '自動放積木.NUMW': AB.NUMW, '解壓.WORDNUM': sorted(Z.WORDNUM)}
    words = sorted({w.lower() for q in qs.values() for w in re.findall('[A-Za-z]+', q)})
    out['lem']['構式.lem'] = {w: K.lem(w) for w in words}
    out['lem']['收割.lem'] = {w: H.lem(w) for w in words}
    phr = sorted({m.group(0).lower() for q in list(qs.values())[:400] for m in re.finditer('[a-z]+(?: [a-z]+)?', q)})
    out['lem']['填表.lemma_phrase'] = {w: T.lemma_phrase(w) for w in phr}
    return out

def part_構式():
    import 構式讀題 as K
    from fractions import Fraction
    A, Z = (K.A, K.Z)
    A.US = A.unitset()
    Z.省略開 = False
    K.MIN_PREC = 0.7
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    lab = {p: DS[p]['行'] for p in ids}
    F = {p: K.features_problem(D[p], lab[p]) for p in ids}
    R = K.train_reader(D, tr, lab, F)
    out = {'規則': h(R.dump()), '規則數': len(R.rules), '1577': {}, '考卷': {}}
    for pid in ids:
        d = D[pid]
        rp = K.read_problem(d['句'], d['名'], R, K.qn_of(d))
        j, why = K.judge(rp, d['句'], d['標答'])
        out['1577'][pid] = ['學' if pid in set(tr) else '驗', j, str(why), [x['讀'] for x in rp['逐句']]]
    for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8')):
        sents = K.atomize(x['q'])
        rp = K.read_problem(sents, A.problem_names(K.sentences(x['q'])), R)
        j, why = K.judge(rp, sents, Fraction(str(x['標答'])))
        out['考卷'][x['id']] = [x['型'], j, str(why), sents, [y['讀'] for y in rp['逐句']]]
    return out

def part_填表():
    import 填表讀題 as T
    import 填表_改錯 as E
    import 填表_選擇題 as C
    side = C._side()
    out = {'出表': {}, '判': {}}
    for k, v in side['題'].items():
        t = T.出表(v['q'])
        out['出表'][k] = {'子句': [(c['id'], c['text'], c['鎖']) for c in t['子句']], 'Q': t['Q'], '數字': [(n['id'], n['值'], n['單位'], n['種']) for n in t['數字']], '候選': t['候選']}
    runs = {name: E.跑全(side, E._rep(name)) for name in E.讀者}
    S, gold, s351 = C._gold()
    for name, r in runs.items():
        C._評(side, r, S, gold, s351)
        out['判'][name] = {k: [x.get('判'), str(x.get('value')), x.get('status')] for k, x in r.items()}
    return out

def part_積木():
    import 自動放積木 as A
    A.G.load_brain('HEAD')
    return {f'{s}|{p}': [r['status'], str(r.get('value'))] for s, p, se, rd in A.all_sources() for r in [A.G.run_problem(s, p, se, rd)[0]]}
PARTS = {'基本': part_基本, '構式': part_構式, '填表': part_填表, '積木': part_積木}

def 比(a, b):
    A = json.loads(Path(a).read_text(encoding='utf-8'))
    B = json.loads(Path(b).read_text(encoding='utf-8'))
    rep = {}

    def walk(x, y, path, lim=[0]):
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y)):
                if k not in x or k not in y:
                    rep.setdefault(path, []).append(f"{k}: 只在{('後' if k not in x else '前')}")
                elif x[k] != y[k]:
                    if path.count('/') < 2 and isinstance(x[k], dict):
                        walk(x[k], y[k], path + '/' + k)
                    else:
                        rep.setdefault(path, []).append({'鍵': k, '前': x[k], '後': y[k]})
        elif x != y:
            rep.setdefault(path, []).append({'前': x, '後': y})
    for p in sorted(set(A) | set(B)):
        if p in A and p in B:
            walk(A[p], B[p], p)
    print(json.dumps({k: len(v) for k, v in rep.items()}, ensure_ascii=False) if rep else '0 差異')
    return rep
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == '比':
        r = 比(sys.argv[2], sys.argv[3])
        if len(sys.argv) > 4:
            Path(sys.argv[4]).write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
        sys.exit(0)
    want = sys.argv[2:] or list(PARTS)
    res = {}
    for nm in want:
        t0 = time.time()
        res[nm] = PARTS[nm]()
        print(nm, round(time.time() - t0), '秒', flush=True)
    Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, default=str), encoding='utf-8')
