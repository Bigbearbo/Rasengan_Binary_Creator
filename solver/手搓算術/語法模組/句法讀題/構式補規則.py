# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ai-call')
import 構式讀題 as K
A = K.A
WHO = K.WHO
OUT = K.OUTD / '第三包'
CACHE = OUT / '模型提案快取.jsonl'
MODELS = ['z-ai/glm-5.3-flash', 'moonshotai/kimi-k3.1-pro']
MAX_CALLS = 600
MIN_SAVE = 5
CALLS = collections.Counter()
import threading
LOCK = threading.Lock()
CONCEPTS = "have(owner, item, value, time)        owner holds value of item; time is start / - / now\nchange(owner, item, signed_value, time) owner's item goes up (+) or down (-)\ntransfer(giver, receiver, item, value, time)\ndiffer(target, base, item, diff)        target = base + diff\ntimes(target, base, item, factor)       target = base * factor\nrate(owner_or_-, unit_top, value, unit_bottom)   value unit_top per one unit_bottom (use - when it is for everyone)\nprice(item, money, per_unit)            one per_unit of item costs money (usd)\ncost(owner, item, money)                owner spent money on item\npartof(whole, [part1, part2, ...], item)\nshare(whole, part, fraction)\nquantity(value, unit, item)\n(empty)                                  the sentence gives no number fact"

def prompt_for(group_key, exs, std_examples):
    L = ['You help a rule-based math word-problem reader. Each sentence is already split into slots.', 'Write ONE general template that turns sentences of this pattern into fact lines.', 'Use only these concepts (fixed argument order):', CONCEPTS, '', 'In the template, write slots as <name>, for example <主>, <物1>, <數1>, <-數1> (negative), <%數1> (number/100).', 'Slot names: 主=subject, 比=the thing after than/as, 物k=noun counted by number k, 數k=number k, 介X=object of preposition X,', '前人=last person mentioned before, 前物=last item mentioned before, 受=direct object.', 'You may also write constants: start, -, now, usd, ?.', 'Do NOT copy words from one sentence. The template must work for every example below.', '', 'Two solved examples of other patterns:', '  "Each crate holds 24 bottles."  slots {主: crate, 物1: bottle, 數1: 24}  ->  rate(-, <物1>, <數1>, <主>)', '  "Pia has 6 fewer marbles than Tomas."  slots {主: pia, 比: tomas, 物1: marble, 數1: 6}  ->  differ(<主>, <比>, <物1>, <-數1>)', '', f'Pattern {group_key} (verb class | markers | subject:number kinds). Examples, with slots and a correct reading:']
    for e in exs:
        L.append(f'''  "{e['text']}"  slots {json.dumps(e['slots'], ensure_ascii=False)}  ->  {' ; '.join(e['gold']) or '(empty)'}''')
    if std_examples:
        L.append('Standard writings already used for similar patterns: ' + ' | '.join(std_examples[:4]))
    L += ['', 'Answer with only the template lines, one per line, or the single word NONE if no general template fits.']
    return '\n'.join(L)

def call(pr, key):
    if CACHE.exists():
        for ln in CACHE.read_text(encoding='utf-8').splitlines():
            r = json.loads(ln)
            if r['鍵'] == key and r['prompt'] == pr:
                CALLS['快取'] += 1
                return r['回']
    if '--只用快取' in sys.argv:
        CALLS['快取沒有（不再問）'] += 1
        return None
    import 免費AI池 as P
    for m in MODELS:
        for attempt in range(3):
            if sum((v for k, v in CALLS.items() if k != '快取')) >= MAX_CALLS:
                return None
            try:
                CALLS[m] += 1
                out = P.ask('nvidia', pr, model=m, max_tokens=3000, timeout=240)
                if not out:
                    CALLS['空回'] += 1
                    break
                with LOCK, CACHE.open('a', encoding='utf-8') as fh:
                    fh.write(json.dumps({'鍵': key, '模型': m, 'prompt': pr, '回': out}, ensure_ascii=False) + '\n')
                return out
            except Exception as e:
                CALLS['失敗'] += 1
                if '429' in repr(e):
                    time.sleep(60)
                    continue
                break
    return None

def parse_tpl(txt):
    if txt is None:
        return None
    lines = [x.strip().strip('`').strip() for x in txt.strip().splitlines() if x.strip()]
    lines = [x for x in lines if not x.startswith(('```', '#', '//'))]
    if not lines or lines[0].upper().startswith('NONE'):
        return None
    if any((x.lower().startswith('(empty)') for x in lines)):
        return ()
    out = []
    for x in lines:
        x = re.sub('^[-*\\d.)\\s]+(?=[a-z])', '', x).rstrip('.;')
        if not re.match('^[a-z]+\\(', x):
            continue
        x = re.sub('<([^<>]+)>', lambda m: '〈' + m.group(1) + '〉', x)
        ps = A.pieces(x)
        heads = [ps[k] for k in range(len(ps) - 1) if ps[k + 1] == '(']
        if any((h not in K_CONCEPTS for h in heads)):
            return None
        out.append(tuple(ps))
    return tuple(sorted(out)) if out else None
K_CONCEPTS = {'have', 'change', 'transfer', 'differ', 'times', 'rate', 'price', 'cost', 'partof', 'share', 'quantity', 'each', 'mul', 'add', 'sub', 'div', 'neg', 'ref', 'goal', 'sell', 'buy', 'duration'}

def setup(prec, labels, D, tr):
    K.MIN_PREC = prec
    F = {p: K.features_problem(D[p], labels[p]) for p in D}
    R = K.train_reader(D, tr, labels, F)
    return (R, F)

def whole(D, P, R):
    c, _, rows = K.whole_eval(D, P, R, keep_rows=True)
    return (c, rows)

def var(V, R, D):
    st, rows = K.var_eval(V, R, {}, D)
    c = collections.Counter()
    for x in rows:
        if x['型'] == 'a' and (not x['數字詞不變']):
            continue
        c[x['判']] += 1
    return (dict(c), st, rows)

def net(c):
    return c.get('對', 0) - c.get('錯', 0)

def atom_gain(D, P, labels, R_old, R_new, sw_old=None, sw_new=None):
    c = collections.Counter()
    ex = []
    for pid in P:
        d = D[pid]
        qn = K.qn_of(d)
        c1, c2 = (K.Ctx(d['名']), K.Ctx(d['名']))
        for n, s in enumerate(d['句'], 1):
            if n == qn:
                continue
            with Toggle(**sw_old or {}):
                f1 = K.特徵(s, c1)
                g1, _ = R_old.read(f1)
            with Toggle(**sw_new or {}):
                f2 = K.特徵(s, c2)
                g2, rk = R_new.read(f2)
            c1.see(f1, g1 or [])
            c2.see(f2, g2 or [])
            if g2 is None or (g1 is not None and K.canon(g1) == K.canon(g2)):
                continue
            L = K.facts(labels[pid].get(n, []))
            ok = K.canon(g2) == K.canon(L) or K.equivalent(d, labels[pid], n, g2)
            c['救' if ok else '錯'] += 1
            if len(ex) < 6:
                ex.append({'題號': pid, '原子句': s, '讀': [A.render(x) for x in g2], '標籤': [A.render(x) for x in L], '判': '救' if ok else '錯', '規則': rk})
    return (dict(c), ex)

class Toggle:

    def __init__(self, **kw):
        self.kw = kw

    def __enter__(self):
        self.old = dict(K.開關)
        K.開關.update(self.kw)

    def __exit__(self, *a):
        K.開關.update(self.old)
TEACH = Path('__internal__/語法候選.jsonl')

def teach_candidates(R, grp, lab, D):
    import 範圍守門 as G
    rows = [json.loads(x) for x in TEACH.read_text(encoding='utf-8').splitlines() if x.strip()]
    rows = [r for r in rows if G.可用(r['id'], None)]
    byp = collections.defaultdict(list)
    for r in rows:
        byp[r['id']].append(r)
    st = collections.Counter()
    out = []
    for pid, rs in byp.items():
        rs.sort(key=lambda r: r['句號'])
        sents = [r['原句'] for r in rs]
        names = A.problem_names(sents)
        ctx = K.Ctx(frozenset(names))
        for r in rs:
            st['句'] += 1
            s = r['原句']
            if K.is_q(s):
                st['問句（不收）'] += 1
                continue
            atoms = K.atomize(s)
            if len(atoms) != 1:
                st['拆成多個原子句（不收）'] += 1
                for a in atoms:
                    f = K.特徵(a, ctx)
                    g, _ = R.read(f)
                    ctx.see(f, g or [])
                continue
            f = K.特徵(atoms[0], ctx)
            g, _ = R.read(f)
            L = [A.pieces(x.rstrip('.')) for x in r['輝達資訊句']]
            ctx.see(f, L)
            if g is not None:
                st['已讀得出（剔掉）'] += 1
                continue
            tpl, bad = K.to_template(L, f)
            if bad:
                st['槽化不了（用了原句沒有的名字或數）'] += 1
                continue
            st['變成候選'] += 1
            k = f['鍵']['類']
            items = grp.get(k, [])
            rec = {'來源': '輝達參考讀', '構式': k, '原句': s, '模板': K.tpl_str(tpl), '讀不出句': len(items), '題': len({x[0] for x in items}), '_tpl': tpl}
            c = collections.Counter()
            for pid2, n, f2 in items:
                j = K.judge_atom(D[pid2], lab[pid2], n, f2, tpl)
                c['填不出' if j is None else '救' if j != '錯' else '錯'] += 1
            rec['套回學習集'] = dict(c)
            rec['候選'] = c['救'] >= MIN_SAVE and c['救'] > c['錯']
            out.append(rec)
    return (out, dict(st))

def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    A.US = A.unitset()
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    lab = {p: DS[p]['行'] for p in ids}
    V = K.load_variants()
    prev = json.loads((K.OUTD / 'result.json').read_text(encoding='utf-8'))
    prec = float(prev['主設定（依學習集整題 對−錯 選）'].split('門檻')[1])
    res = {'作者': WHO, '日期': '2026-11-27', '基礎設定': f'標準寫法｜門檻{prec}（第二包主設定）', '模型': MODELS, '步驟': []}

    def snapshot(R, tag):
        wl, _ = whole(D, tr, R)
        vc, vst, _ = var(V, R, D)
        print(tag, '學', wl, '變形', vc, f'{time.time() - t0:.0f}s', flush=True)
        return (wl, vc)
    R0, _ = setup(prec, lab, D, tr)
    wl0, vc0 = snapshot(R0, '基礎')
    gap1 = {}
    for part, P in (('學', tr), ('驗', te)):
        c = collections.Counter()
        n1 = 0
        for pid in P:
            d = D[pid]
            rp = K.read_problem(d['句'], d['名'], R0, K.qn_of(d))
            if rp['缺口'] == 1:
                n1 += 1
                c[next((x for x in rp['逐句'] if x['讀'] is None))['構式']] += 1
        gap1[part] = {'差1句題數': n1, '構式種數': len(c), '前15': c.most_common(15), '題數≥2的構式': sum((1 for v in c.values() if v >= 2))}
    res['只差1句'] = gap1
    print('只差1句', json.dumps(gap1, ensure_ascii=False)[:600], flush=True)
    cur = {'每人': False, '來源': False}
    R_cur, wl_cur, vc_cur = (R0, wl0, vc0)
    for name in ('每人', '來源'):
        trial = dict(cur, **{name: True})
        with Toggle(**trial):
            R1, _ = setup(prec, lab, D, tr)
            gain, ex = atom_gain(D, tr, lab, R_cur, R1, cur, trial)
            wl1, vc1 = snapshot(R1, name)
        ok = gain.get('救', 0) >= MIN_SAVE and gain.get('救', 0) > gain.get('錯', 0) and (net(wl1) >= net(wl_cur)) and (net(vc1) >= net(vc_cur))
        res['步驟'].append({'規則': name, '原子句（學習集，讀法有變的句）': gain, '例': ex, '學習整題': wl1, '變形題整題': vc1, '收': ok})
        if ok:
            cur, R_cur, wl_cur, vc_cur = (trial, R1, wl1, vc1)
    K.開關.update(cur)
    grp = collections.defaultdict(list)
    for pid in tr:
        d = D[pid]
        qn = K.qn_of(d)
        ctx = K.Ctx(d['名'])
        for n, s in enumerate(d['句'], 1):
            if n == qn:
                continue
            f = K.特徵(s, ctx)
            g, _ = R_cur.read(f)
            ctx.see(f, g or [])
            if g is None:
                grp[f['鍵']['類']].append((pid, n, f))
    groups = [(k, v) for k, v in grp.items() if len(v) >= MIN_SAVE and len({x[0] for x in v}) >= 3]
    groups.sort(key=lambda kv: -len(kv[1]))
    std_by_marks = collections.defaultdict(list)
    for (lv, k), r in R_cur.rules.items():
        if r['tpl']:
            std_by_marks[k.split('|')[1]].append(K.tpl_str(r['tpl']).replace('〈', '<').replace('〉', '>'))
    props = []
    todo = []
    for k, items in groups[:30]:
        exs = []
        for pid, n, f in items[:5]:
            sl = {r: p for r, p, _ in K.roles(f)}
            sl.update({x: v for x, v in f['槽'].items() if re.fullmatch('數\\d+', x)})
            sl.pop('動', None)
            exs.append({'text': f['text'], 'slots': sl, 'gold': [A.render(x) for x in K.facts(lab[pid].get(n, []))]})
        pr = prompt_for(k, exs, sorted(set(std_by_marks.get(k.split('|')[1], [])))[:4])
        todo.append((k, items, pr))
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(8) as ex_:
        answers = list(ex_.map(lambda t: call(t[2], t[0]), todo))
    print('模型回完', dict(CALLS), f'{time.time() - t0:.0f}s', flush=True)
    for (k, items, pr), ans in zip(todo, answers):
        tpl = parse_tpl(ans)
        rec = {'構式': k, '讀不出句': len(items), '題': len({x[0] for x in items}), '模型回': (ans or '')[:400], '模板': K.tpl_str(tpl) if tpl is not None else None}
        if tpl is not None:
            c = collections.Counter()
            for pid, n, f in items:
                j = K.judge_atom(D[pid], lab[pid], n, f, tpl)
                c['填不出' if j is None else '救' if j != '錯' else '錯'] += 1
            rec['套回學習集'] = dict(c)
            rec['候選'] = c['救'] >= MIN_SAVE and c['救'] > c['錯']
            rec['_tpl'] = tpl
        props.append(rec)
        print('提案', k, rec.get('模板'), rec.get('套回學習集'), dict(CALLS), f'{time.time() - t0:.0f}s', flush=True)
    teach, tst = teach_candidates(R_cur, grp, lab, D)
    res['輝達參考讀教材'] = {'統計': tst, '候選': [{k: v for k, v in p.items() if k != '_tpl'} for p in teach]}
    print('教材', tst, [(p['構式'], p['模板'], p['套回學習集']) for p in teach], flush=True)
    for p in teach:
        old = next((q for q in props if q['構式'] == p['構式'] and q.get('候選')), None)
        if p.get('候選') and old and (p['套回學習集']['救'] - p['套回學習集']['錯'] > old['套回學習集']['救'] - old['套回學習集']['錯']):
            old['候選'] = False
            old['被教材取代'] = True
        elif old:
            p['候選'] = False
    props = props + teach
    cands = sorted([p for p in props if p.get('候選')], key=lambda p: -(p['套回學習集']['救'] - p['套回學習集']['錯']))
    R_cur.extra = {}
    accepted = []
    for p in cands:
        R_cur.extra['類', p['構式']] = p['_tpl']
        wl1, vc1 = snapshot(R_cur, '試 ' + p['構式'])
        if net(wl1) >= net(wl_cur) and net(vc1) >= net(vc_cur):
            wl_cur, vc_cur = (wl1, vc1)
            accepted.append(p['構式'])
            p['收'] = True
        else:
            del R_cur.extra['類', p['構式']]
            p['收'] = False
            p['不收原因'] = f'整題退步：學 {wl1} 變形 {vc1}'
    res['模型提案'] = {'呼叫': dict(CALLS), '分組（≥5 句 ≥3 題）': len(groups), '問了': len(props), '看得懂的模板': sum((1 for p in props if p.get('模板') is not None)), '套回過門檻（救≥5、救>錯）': len(cands), '收': len(accepted), '收的構式': accepted}
    (OUT / '模型提案.json').write_text(json.dumps([{k: v for k, v in p.items() if k != '_tpl'} for p in props], ensure_ascii=False, indent=1), encoding='utf-8')
    final = {}
    for tag, R in (('基礎（第二包）', R0), ('第三包', R_cur)):
        with Toggle(**{'每人': False, '來源': False} if tag.startswith('基礎') else cur):
            wv, rows_v = whole(D, te, R)
            wl, rows_l = whole(D, tr, R)
            labs = {p: lab[p] for p in ids}
            ae = K.atom_eval(D, te, R, labs, {p: D[p]['行'] for p in ids})
            orig = {p: r['判'] for p, r in {**rows_l, **rows_v}.items()}
            vst, vrows = K.var_eval(V, R, orig, D)
            _, _, mixed_rows = K.whole_eval(D, te, R, keep_rows=True)
            final[tag] = {'驗_整題純程式': wv, '學_整題純程式': wl, '驗_整題混合': dict(collections.Counter((r['混合判'] for r in mixed_rows.values()))), '驗_原子句': {k: ae[k] for k in ('句', '讀出', '讀出率', '跟標準寫法一致率（同／讀出）', '讀對率（同＋等價）／讀出')}, '變形題': {k: v for k, v in vst.items() if not k.startswith('a型配對：')}}
            if tag == '第三包':
                ex = {}
                for pid, r in rows_v.items():
                    if r['判'] == '對' and any((x['讀'] for x in r['逐句'])) and (rows_v_base.get(pid, {}).get('判') != '對'):
                        ex['原題（驗收集，第三包新救）'] = {'題號': pid, '原題': D[pid]['q'], '逐句': r['逐句'], 'ask': r['ask'], '程式腦答': r['值或理由'], '標答': A.fstr(D[pid]['標答']), '判': '對'}
                        break
                if not ex:
                    for pid, r in rows_v.items():
                        if r['判'] == '對':
                            ex['原題（驗收集）'] = {'題號': pid, '原題': D[pid]['q'], '逐句': r['逐句'], 'ask': r['ask'], '程式腦答': r['值或理由'], '標答': A.fstr(D[pid]['標答']), '判': '對'}
                            break
                vc = [x for x in vrows if x['判'] == '對' and x['型'] == 'a' and x['數字詞不變']] + [x for x in vrows if x['判'] == '對']
                if vc:
                    x = vc[0]
                    ex['變形題'] = {'id': x['id'], '型': x['型'], '變形題': x['q'], '逐句': x['逐句'], 'ask': x['ask'], '程式腦答': x['值或理由'], '標答': x['答'], '判': '對', '原題純程式': x['原題純程式']}
                final['例'] = ex
                final['錯例（驗收集）'] = [{'題號': p, '值': r['值或理由'], 'ask': r['ask'], '逐句': [(y['原子句'], y['讀']) for y in r['逐句']]} for p, r in rows_v.items() if r['判'] == '錯']
                final['錯例（變形題）'] = [{'id': x['id'], '值': x['值或理由'], '答': x['答'], '逐句': [(y['原子句'], y['讀']) for y in x['逐句']]} for x in vrows if x['判'] == '錯'][:8]
            else:
                rows_v_base = rows_v
    res['最後量'] = final
    b, n3 = (final['基礎（第二包）']['驗_整題純程式'], final['第三包']['驗_整題純程式'])
    res['驗收集整題：第三包比基礎'] = {'多對': n3.get('對', 0) - b.get('對', 0), '多錯': n3.get('錯', 0) - b.get('錯', 0)}
    res['開關（收的程式規則）'] = cur
    res['秒'] = round(time.time() - t0)
    (OUT / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    rules = {'_meta': {'作者': WHO, '開關': cur}, '補規則': [{'構式': k[1], '層': k[0], '模板': [list(t) for t in v]} for k, v in R_cur.extra.items()]}
    (OUT / '補規則.json').write_text(json.dumps(rules, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if k not in ('最後量',)}, ensure_ascii=False, indent=1, default=str)[:4000])
    print(json.dumps({k: final[k] for k in final if k not in ('例', '錯例（驗收集）', '錯例（變形題）')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
