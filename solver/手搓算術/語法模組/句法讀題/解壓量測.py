# -*- coding: utf-8 -*-
import collections
import hashlib
import io
import json
import random
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MOD / '吸收讀題'))
sys.path.insert(0, str(MOD / '資訊句'))
import 解壓 as Z
import 吸收 as A
import 範圍守門 as G
WHO = 'Claude子代理（#348 句法解壓器）'
放尾 = '--不放尾' not in sys.argv
OUTD = HERE / '解壓'
SUF = '' if 放尾 else '_不放尾'
OUTD.mkdir(exist_ok=True)
SRC = MOD / '吸收讀題' / '資料_1577.json'

def line_parts(ln):
    m = A.LINE_RE.match(ln.strip())
    if not m:
        return None
    return (m.group(1), m.group(2), int(m.group(3)))

def align_sentence(atoms, lines, names):
    T = [A.norm(a['text'], names) for a in atoms]
    out = []
    for info, ps in lines:
        if ps is None:
            out.append(0)
            continue
        nums = [a for k, a in enumerate(ps) if A.frac(a) is not None and (not (k + 1 < len(ps) and ps[k + 1] == '('))]
        cov = []
        for k, toks in enumerate(T):
            num, word = A.anchors(toks, ps)
            cov.append((len(num), len(word), k))
        whole = max((c[0] for c in cov)) if cov else 0
        tot = sum((c[0] for c in cov))
        if tot > 0:
            full = [c for c in cov if c[0] == tot]
            if not full:
                return (None, '跨原子')
            if len(full) > 1:
                return (None, '分不出')
            out.append(full[0][2])
            continue
        best = max((c[1] for c in cov))
        if best == 0:
            if len(atoms) == 1:
                out.append(0)
                continue
            return (None, '無錨')
        top = [c for c in cov if c[1] == best]
        if len(top) > 1:
            return (None, '分不出')
        out.append(top[0][2])
        del whole, nums
    return (out, None)

def build(raw):
    stat = collections.Counter()
    kinds = collections.Counter()
    why = collections.Counter()
    newdata = {}
    split_rec = []
    for pid, d in raw.items():
        names = A.problem_names(d['句'])
        byn = collections.defaultdict(list)
        for ln in d['lines']:
            p = line_parts(ln)
            if p is None:
                continue
            info, _, n = p
            ps = None if info.startswith(('skip', 'unread(', '未讀（')) else A.pieces(info)
            byn[n].append((info, ps))
        sents, lines = ([], [])
        for n, s in enumerate(d['句'], 1):
            stat['句'] += 1
            atoms, meta = Z.解壓詳(s, 放尾)
            use = None
            if meta['退回'] is None:
                stat['解壓出'] += 1
                for a in atoms:
                    kinds[a['種類'][0]] += 1
                    if a['time']:
                        kinds['時間標籤'] += 1
                    if a['loc']:
                        kinds['地點標籤'] += 1
                asg, bad = align_sentence(atoms, byn.get(n, []), names)
                if bad:
                    why['對齊：' + bad] += 1
                    stat['對齊不成整句不拆'] += 1
                else:
                    use = (atoms, asg)
                    stat['採用'] += 1
                    if len(atoms) > 1:
                        stat['採用且拆成多句'] += 1
                    stat['原子句'] += len(atoms)
            else:
                why[meta['退回'].split(' ')[0]] += 1
            if use is None:
                sents.append(s)
                k = len(sents)
                for info, ps in byn.get(n, []):
                    lines.append(f'{info} "{s}" #{k}')
                continue
            atoms, asg = use
            base = len(sents)
            for a in atoms:
                sents.append(a['text'])
            for (info, ps), k in zip(byn.get(n, []), asg):
                lines.append(f'''{info} "{atoms[k]['text']}" #{base + k + 1}''')
            split_rec.append({'題號': pid, '句號': n, '原句': s, '原子句': [a['text'] for a in atoms], '種類': [a['種類'][0] for a in atoms], 'time': [a['time'] for a in atoms], 'loc': [a['loc'] for a in atoms], '資訊句': [[A.render(ps) if ps else info for (info, ps), k2 in zip(byn.get(n, []), asg) if k2 == k] for k in range(len(atoms))], '原句資訊句': [A.render(ps) if ps else info for info, ps in byn.get(n, [])], '原名': sorted(names)})
        newdata[pid] = {'id': pid, 'q': d['q'], '句': sents, 'lines': lines, '值': d['值'], '來源': d.get('來源'), '原句數': len(d['句']), '原名': sorted(names)}
    return (newdata, dict(stat), dict(kinds), dict(why), split_rec)

def run_main(data_path, tag):
    A.DATA = data_path
    A.OUT = OUTD / f'對照_{tag}{SUF}.json'
    A.RULES_OUT = OUTD / f'骨架規則_{tag}{SUF}.json'
    buf = io.StringIO()
    t0 = time.time()
    with redirect_stdout(buf):
        A.main()
    (OUTD / f'對照_{tag}{SUF}.log').write_text(buf.getvalue(), encoding='utf-8')
    res = json.loads(A.OUT.read_text(encoding='utf-8'))
    return (res, round(time.time() - t0))

def load_D(path):
    raw = json.loads(Path(path).read_text(encoding='utf-8'))['題']
    gold = {}
    for x in A.ANS.read_text(encoding='utf-8').splitlines():
        if x.strip():
            r = json.loads(x)
            gold[r['id']] = A.frac(r.get('answer', r.get('gold')))
    D = {}
    for pid, d in raw.items():
        D[pid] = {'id': pid, '句': d['句'], '行': A.parse_problem_lines(d['lines']), '值': d['值'], '名': A.problem_names(d['句']), '標答': gold[pid], '原句數': d.get('原句數', len(d['句'])), '對應': d.get('對應')}
    return (raw, D)

def rebuild_rules(D):
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = A.split_ids(ids)
    freq = collections.Counter()
    for pid in tr:
        for s in D[pid]['句']:
            T = A.norm(s, D[pid]['名'])
            for t in set((x['key'] for x in T)) | set((x['vk'] for x in T if x['vk'])):
                freq[t] += 1
    rules = A.build_rules(tr, D)
    A.precision(rules, tr, D, freq)
    for k, r in enumerate(rules):
        r.id = f'S344-{k:04d}'
        r.swap = A.counter_tests(r) if r.hits and r.right / r.hits >= A.MIN_PREC else None
        r.ok = bool(r.hits >= A.MIN_OCC and r.right / r.hits >= A.MIN_PREC and (r.swap is not None) and all((v is None or v == 1 for v in r.swap.values())))
    good = [r for r in rules if r.ok]
    sk_hit = sk_ok = 0
    for pid, n, s, ci, ct, L, ctx in A.clause_iter(tr, D):
        if A.skip_like(ct):
            sk_hit += 1
            sk_ok += len(L) == 0 or A.equivalent(D[pid], n, L, [])
    skip_on = sk_ok / max(sk_hit, 1) >= A.MIN_PREC
    return (tr, te, A.Index(good, freq), skip_on, good)

def skel_stats(tr, D):
    occ = {lv: collections.Counter() for lv in ('細', '粗', '類', '極')}
    n = fail = 0
    for pid, nn, s, ci, ct, L, ctx in A.clause_iter(tr, D):
        n += 1
        r = A.align(ct, L, ctx)
        if r is None:
            fail += 1
            continue
        fine, coarse, cls, verbs, tpl, ult = r
        occ['細'][fine] += 1
        occ['粗'][coarse] += 1
        occ['類'][cls] += 1
        occ['極'][ult] += 1
    out = {'子句塊': n, '對不齊': fail}
    for lv, c in occ.items():
        one = sum((1 for v in c.values() if v == 1))
        out[lv] = {'種類': len(c), '只出現一次': one, '只出現一次比例': round(one / max(len(c), 1), 4), '前10種涵蓋塊數比例': round(sum((v for _, v in c.most_common(10))) / max(sum(c.values()), 1), 4), '≥3次的種類': sum((1 for v in c.values() if v >= 3)), '≥3次涵蓋塊數比例': round(sum((v for v in c.values() if v >= 3)) / max(sum(c.values()), 1), 4)}
    return out

def orig_sentence_cov(te, D, idx, skip_on, orig_lines, sent_map):
    c = collections.Counter()
    for pid in te:
        d = D[pid]
        lines, per, gaps = A.read_problem(d['句'], d['名'], idx, skip_on, {'句型', '知識', '組合'})
        mp = sent_map[pid]
        last = max(mp.values())
        grp = collections.defaultdict(list)
        for x in per:
            grp[mp[x['句號']]].append(x)
        for on, xs in grp.items():
            tag = '敘述句' if on != last else '問句'
            c[tag] += 1
            if any((x['讀'] is None for x in xs)):
                continue
            c[tag + '讀出'] += 1
            got = [ps for x in xs for ps in x['讀']]
            if A.canon_set(got) == A.canon_set(orig_lines[pid].get(on, [])):
                c[tag + '跟DeepSeek同'] += 1
    for tag in ('敘述句', '問句'):
        if c[tag]:
            c[tag + '讀出率'] = round(c[tag + '讀出'] / c[tag], 4)
    return dict(c)
PAIRS = [('並列數量', 105, ['Mia read 45 pages on Monday and 60 on Tuesday.', 'How many pages did Mia read in total?'], ['Mia read 45 pages on Monday.', 'Mia read 60 pages on Tuesday.', 'How many pages did Mia read in total?']), ('關係子句', 10, ['Tom bought 5 apples, which cost $2 each.', 'How much did Tom spend?'], ['Tom bought 5 apples.', 'The apples cost $2 each.', 'How much did Tom spend?']), ('並列數量（與格）', 12, ['Sara has 20 stickers.', 'She gave 5 to Ann and 3 to Ben.', 'How many stickers does Sara have left?'], ['Sara has 20 stickers.', 'She gave 5 to Ann.', 'She gave 3 to Ben.', 'How many stickers does Sara have left?']), ('副詞子句 after', 20, ['After Leo spent $7, he had $13 left.', 'How much money did Leo have at first?'], ['Leo spent $7.', 'He had $13 left.', 'How much money did Leo have at first?']), ('時地＋並列動詞', 8, ['Yesterday, Kim baked 12 cookies at home and ate 4 of them.', 'How many cookies are left?'], ['Kim baked 12 cookies yesterday at home.', 'Kim ate 4 of them.', 'How many cookies are left?']), ('並列受詞＋並列動詞', 16, ['Ben bought 3 pens and 2 notebooks.', 'Each pen costs $2 and each notebook costs $5.', 'How much did Ben spend?'], ['Ben bought 3 pens.', 'Ben bought 2 notebooks.', 'Each pen costs $2.', 'Each notebook costs $5.', 'How much did Ben spend?']), ('分詞構句', 2, ['Using 4 cups of flour, Amy baked 2 cakes.', 'How many cups of flour does one cake need?'], ['Amy used 4 cups of flour.', 'Amy baked 2 cakes.', 'How many cups of flour does one cake need?']), ('關係子句 who', 9, ['Jack, who is 12, is 3 years older than Jill.', 'How old is Jill?'], ['Jack is 12.', 'Jack is 3 years older than Jill.', 'How old is Jill?']), ('分詞 acl', 2, ['A box containing 24 crayons costs $48.', 'How much does one crayon cost?'], ['A box costs $48.', 'The box contains 24 crayons.', 'How much does one crayon cost?']), ('並列動詞（明寫主詞 Leo）', 15, ['Mia read 45 pages on Monday and Leo read 60 on Tuesday.', 'How many more pages did Leo read than Mia?'], ['Mia read 45 pages on Monday.', 'Leo read 60 pages on Tuesday.', 'How many more pages did Leo read than Mia?'])]

def atom_feats(sents):
    out = []
    for s in sents:
        for a in Z.解壓(s):
            w = [x.lower().strip('.,$?') for x in a['text'].split()]
            nums = []
            for k, x in enumerate(w):
                if x and (any((c.isdigit() for c in x)) or x in Z.WORDNUM):
                    u = w[k + 1] if k + 1 < len(w) else ''
                    u = u[:-1] if u.endswith('s') and len(u) > 3 else u
                    nums.append((x, u))
            out.append({'主詞': w[0] if w else '', '數量單位': nums, 'time': a['time'], 'loc': a['loc'], 'order': a.get('order'), 'cond': a.get('cond'), 'text': a['text']})
    return out

def compare_pairs(idx, skip_on):
    rows = []
    for name, gold, comp, exp in PAIRS:
        fc, fe = (atom_feats(comp), atom_feats(exp))
        key = lambda f: [(x['主詞'], tuple(x['數量單位'])) for x in f if x['數量單位']]
        same = key(fc) == key(fe)
        diff = [] if same else [{'壓縮版': [x['text'] for x in fc], '展開版': [x['text'] for x in fe]}]
        judge = {}
        for tag, sents in (('壓縮版', comp), ('展開版', exp)):
            atoms = [a['text'] for s in sents for a in Z.解壓(s)]
            names = frozenset(A.problem_names(sents))
            j = A.judge_problem(atoms, names, A.Fraction(gold), idx, skip_on, {'句型', '知識', '組合'})
            judge[tag] = {'判': j['判'], '讀出句': sum((1 for x in j['句'] if x['讀'] is not None)), '句': len(j['句'])}
        rows.append({'項': name, '角色數量單位時序一致': same, '差異': diff, '整題': judge, '壓縮版原子句': [x['text'] for x in fc]})
    return {'題數': len(rows), '一致': sum((r['角色數量單位時序一致'] for r in rows)), '整題判分相同': sum((r['整題']['壓縮版']['判'] == r['整題']['展開版']['判'] for r in rows)), '逐題': rows}

def main():
    t0 = time.time()
    A.US = A.unitset()
    raw_all = json.loads(SRC.read_text(encoding='utf-8'))
    keep = {p for p, _ in G.過濾([(p, d['q']) for p, d in raw_all['題'].items()])}
    raw = {p: d for p, d in raw_all['題'].items() if p in keep}
    print(f"範圍守門：{len(raw_all['題'])} → {len(raw)}", flush=True)
    base_path = OUTD / '資料_1577_原樣過守門.json'
    base_path.write_text(json.dumps({'_meta': {'作者': WHO, '說明': '資料_1577.json 過 範圍守門.過濾() 後原樣'}, '題': raw}, ensure_ascii=False), encoding='utf-8')
    newdata, stat, kinds, why, split_rec = build(raw)
    print('解壓', stat, kinds, why, f'{time.time() - t0:.0f}s', flush=True)
    sent_map = {}
    for pid, d in raw.items():
        mp, k = ({}, 0)
        recs = {r['句號']: r for r in split_rec if r['題號'] == pid}
        for n in range(1, len(d['句']) + 1):
            m = len(recs[n]['原子句']) if n in recs else 1
            for _ in range(m):
                k += 1
                mp[k] = n
        sent_map[pid] = mp
        assert k == len(newdata[pid]['句']), pid
    dec_path = OUTD / f'資料_1577_解壓{SUF}.json'
    dec_path.write_text(json.dumps({'_meta': {'作者': WHO, '日期': '2026-11-27', '放尾': 放尾, '統計': stat}, '題': newdata}, ensure_ascii=False), encoding='utf-8')
    (OUTD / f'拆句紀錄{SUF}.json').write_text(json.dumps(split_rec, ensure_ascii=False, indent=0), encoding='utf-8')
    orig_pn = A.problem_names
    name_map = {tuple(d['句']): frozenset(d['原名']) for d in newdata.values()}

    def pn(sents):
        k = tuple(sents)
        return name_map[k] if k in name_map else orig_pn(sents)
    res = {'作者': WHO, '日期': '2026-11-27', '放尾': 放尾, '題數（過範圍守門）': len(raw), '解壓統計': stat, '原子句種類': kinds, '退回／不拆原因': why}
    out = {}
    for tag, path, patch in (('原樣', base_path, False), ('解壓後', dec_path, True)):
        A.problem_names = pn if patch else orig_pn
        A._TOKC.clear()
        r, sec = run_main(path, tag)
        _, D = load_D(path)
        tr, te, idx, skip_on, good = rebuild_rules(D)
        if not patch:
            orig_lines = {pid: D[pid]['行'] for pid in D}
            smap = {pid: {k: k for k in range(1, len(D[pid]['句']) + 1)} for pid in D}
        else:
            smap = sent_map
        out[tag] = {'秒': sec, '候選骨架': r['候選骨架'], '過關骨架': r['過關骨架'], '過關分層': r['過關分層'], '通用跳過': {k: r['通用跳過'][k] for k in ('命中', '對', '精確率', '收')}, '骨架統計（學習集）': skel_stats(tr, D), '句子層（吸收.py 口徑；解壓後的「句」＝原子句）': r['句子層']['全部'], '驗收子句（吸收.py 口徑）': r['驗收子句'], '原句層（驗收 20%）': orig_sentence_cov(te, D, idx, skip_on, orig_lines, smap), '整題純程式（全部層）': r['整題']['全部'], '混合（事實程式讀＋問句用DeepSeek）': r.get('混合（事實程式讀＋問句用DeepSeek）'), '驗收題缺幾句': r['驗收題缺幾句'], '過關規則數（重建）': len(good)}
        print(tag, json.dumps(out[tag], ensure_ascii=False), flush=True)
        if patch:
            res['壓縮版vs人工展開版'] = compare_pairs(idx, skip_on)
    A.problem_names = orig_pn
    res['對照'] = out
    rng = random.Random(348)
    multi = [r for r in split_rec if len(r['原子句']) > 1]
    sample = rng.sample(multi, min(40, len(multi)))
    (OUTD / f'抽查40{SUF}.json').write_text(json.dumps(sample, ensure_ascii=False, indent=1), encoding='utf-8')
    res['秒'] = round(time.time() - t0)
    res['程式腦'] = hashlib.sha1((MOD / '資訊句' / '程式腦.py').read_bytes()).hexdigest()[:8]
    (OUTD / f'量測{SUF}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(res, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
