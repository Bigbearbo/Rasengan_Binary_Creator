# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 構式讀題 as K
A = K.A
WHO = K.WHO
G1 = Path('__internal__/視窗AI(APP)用\\G1_世界核心規格_v2_對照與驗收_20261127.json')

def g1_components():
    try:
        m = json.loads(G1.read_text(encoding='utf-8'))['mapping']
        return {x['en']: x['components'] for x in m}
    except Exception:
        return {}

def heads(ps):
    return [ps[k] for k in range(len(ps) - 1) if ps[k + 1] == '(']

def mk(head, args):
    out = [head, '(']
    for k, a in enumerate(args):
        if k:
            out.append(',')
        out += a
    out.append(')')
    return out

def is_num1(a):
    return len(a) == 1 and A.frac(a[0]) is not None

def n1_neg(ps, f):
    if not ps or ps[0] != 'change':
        return None
    args = K.top_args(ps)
    if len(args) >= 3 and len(args[2]) == 4 and (args[2][0] == 'neg') and (A.frac(args[2][2]) is not None):
        args[2] = [A.fstr(-A.frac(args[2][2]))]
        return mk('change', args)
    return None

def n2_time(ps, f):
    if not ps or ps[0] not in ('have', 'change'):
        return None
    args = K.top_args(ps)
    if len(args) == 3:
        return mk(ps[0], args + [['-']])
    return None

def _is_role(a, f, role):
    if len(a) != 1:
        return False
    kt = K.key(a[0])
    return any((r == role and kt in ks for r, _, ks in K.roles(f)))

def n3_differ(ps, f):
    if not ps or ps[0] != 'differ':
        return None
    args = K.top_args(ps)
    if len(args) == 4 and _is_role(args[0], f, '比') and _is_role(args[1], f, '主') and is_num1(args[3]):
        return mk('differ', [args[1], args[0], args[2], [A.fstr(-A.frac(args[3][0]))]])
    return None

def n4_times(ps, f):
    if not ps or ps[0] != 'times':
        return None
    args = K.top_args(ps)
    if len(args) == 4 and _is_role(args[0], f, '比') and _is_role(args[1], f, '主') and is_num1(args[3]) and A.frac(args[3][0]):
        inv = 1 / A.frac(args[3][0])
        if any((Fraction(v) == inv for k, v in f['槽'].items() if k.startswith('數'))):
            return mk('times', [args[1], args[0], args[2], [A.fstr(inv)]])
    return None

def n5_price(ps, f):
    if not ps or ps[0] != 'rate':
        return None
    args = K.top_args(ps)
    if len(args) == 4 and args[1] == ['usd'] and (len(args[3]) == 1) and (args[0] == ['-'] or args[0] == args[3]):
        return mk('price', [args[3], args[2], args[3]])
    return None

def n6_each(ps, f):
    if not ps or ps[0] != 'each':
        return None
    args = K.top_args(ps)
    if len(args) == 3:
        return mk('rate', [['-'], args[1], args[2], args[0]])
    return None
REWRITES = [('N1 負號', n1_neg, 'change(X, Y, neg(N), t) → change(X, Y, -N, t)'), ('N2 時點補齊', n2_time, 'have(X, Y, N) → have(X, Y, N, -)'), ('N3 比較差方向', n3_differ, 'differ(than後, 主詞, Y, d) → differ(主詞, than後, Y, -d)'), ('N4 比較倍方向', n4_times, 'times(as後, 主詞, Y, k) → times(主詞, as後, Y, 1/k)'), ('N5 單價', n5_price, 'rate(-, usd, P, U) → price(U, P, U)'), ('N6 每個', n6_each, 'each(Z, Y, N) → rate(-, Y, N, Z)')]

def rewrite_atom(L, f):
    used = []
    out = []
    for ps in L:
        cur = list(ps)
        for nm, fn, _ in REWRITES:
            r = fn(cur, f)
            if r is not None and r != cur:
                cur = r
                used.append(nm)
        out.append(cur)
    return (out, used)

def main():
    t0 = time.time()
    A.US = A.unitset()
    D = K.load()
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    trs = set(tr)
    print(f'題 {len(ids)}（學 {len(tr)}／驗 {len(te)}）', flush=True)
    F = {pid: K.features_problem(D[pid]) for pid in ids}
    print(f'特徵 {time.time() - t0:.0f}s', flush=True)
    base_ok = {}
    for pid in ids:
        v, _ = K.solve(D[pid]['句'], D[pid]['行'])
        base_ok[pid] = v is not None and v == D[pid]['標答']
    stat = collections.Counter()
    rw_stat = collections.Counter()
    rw_fail = collections.Counter()
    NEW = {}
    for pid in ids:
        d = D[pid]
        by = {n: list(v) for n, v in d['行'].items()}
        qn = K.qn_of(d)
        for n in sorted(by):
            if n == qn or not by[n]:
                continue
            L2, used = rewrite_atom(by[n], F[pid][n])
            if not used:
                continue
            stat['改寫：要轉'] += 1
            if not base_ok[pid]:
                stat['改寫：基準不對不轉'] += 1
                continue
            b2 = dict(by)
            b2[n] = L2
            v, _ = K.solve(d['句'], b2)
            if v is not None and v == d['標答']:
                by = b2
                stat['改寫：答案不變（收）'] += 1
                for u in used:
                    rw_stat[u] += 1
            else:
                stat['改寫：答案變了（不轉）'] += 1
                for u in used:
                    rw_fail[u] += 1
        NEW[pid] = by
    print('改寫', dict(stat), dict(rw_stat), f'{time.time() - t0:.0f}s', flush=True)
    LV = '類'
    cnt = collections.defaultdict(collections.Counter)
    lit = collections.defaultdict(collections.Counter)
    probs = collections.defaultdict(lambda: collections.defaultdict(set))
    allc = collections.Counter()
    ex_sent = {}
    for pid in ids:
        qn = K.qn_of(D[pid])
        for n, f in F[pid].items():
            if n == qn:
                continue
            k = f['鍵'][LV]
            allc[k] += 1
            if pid not in trs:
                continue
            tpl, bad = K.to_template(NEW[pid].get(n, []), f)
            if bad:
                cnt[k]['〈不可槽化〉'] += 1
                continue
            tk = K.tkey(tpl)
            cnt[k][tk] += 1
            lit[k, tk][tpl] += 1
            probs[k][tk].add(pid)
            ex_sent.setdefault((k, tk), f['text'])
    canon_tpl = {}
    for k, c in cnt.items():
        best = [(tk, m) for tk, m in c.most_common() if tk != '〈不可槽化〉']
        if best and len(probs[k][best[0][0]]) >= K.MIN_PROB:
            tk = best[0][0]
            canon_tpl[k] = lit[k, tk].most_common(1)[0][0]
    print(f'構式 {len(allc)}；定了標準寫法 {len(canon_tpl)} {time.time() - t0:.0f}s', flush=True)
    mstat = collections.Counter()
    by_cons = collections.defaultdict(collections.Counter)
    fails = []
    for pid in ids:
        d = D[pid]
        by = NEW[pid]
        qn = K.qn_of(d)
        for n, f in F[pid].items():
            if n == qn:
                continue
            k = f['鍵'][LV]
            if k not in canon_tpl:
                continue
            L = by.get(n, [])
            tpl, bad, surf = K.to_template(L, f, True)
            if not bad and K.tkey(tpl) == K.tkey(canon_tpl[k]):
                mstat['已是標準'] += 1
                by_cons[k]['已是標準'] += 1
                continue
            mstat['要轉'] += 1
            by_cons[k]['要轉'] += 1
            g = K.fill(canon_tpl[k], f, surface=surf)
            if g is None:
                mstat['填不出（槽缺）'] += 1
                by_cons[k]['填不出'] += 1
                continue
            if not base_ok[pid]:
                mstat['基準不對不轉'] += 1
                continue
            mstat['試轉'] += 1
            b2 = dict(by)
            b2[n] = g
            v, why = K.solve(d['句'], b2)
            if v is not None and v == d['標答']:
                by = b2
                mstat['答案不變（收）'] += 1
                by_cons[k]['收'] += 1
            else:
                mstat['答案變了（不轉）'] += 1
                by_cons[k]['不轉'] += 1
                if len(fails) < 40:
                    fails.append({'題號': pid, '原子句': f['text'], '構式': k, 'DeepSeek': [A.render(x) for x in L], '標準寫法': [A.render(x) for x in g], '程式腦': A.fstr(v) if v is not None else why, '標答': A.fstr(d['標答'])})
        NEW[pid] = by
    print('多數決', dict(mstat), f'{time.time() - t0:.0f}s', flush=True)
    fin = collections.Counter()
    for pid in ids:
        v, _ = K.solve(D[pid]['句'], NEW[pid])
        fin['對' if v is not None and v == D[pid]['標答'] else '不對'] += 1
    base_c = collections.Counter(('對' if base_ok[p] else '不對' for p in ids))
    raw = json.loads(K.DATA.read_text(encoding='utf-8'))['題']
    out = {}
    for pid in ids:
        r = dict(raw[pid])
        r['lines'] = K.render_lines(D[pid]['句'], NEW[pid])
        out[pid] = r
    K.OUTD.mkdir(exist_ok=True)
    (K.OUTD / '資料_標準.json').write_text(json.dumps({'_meta': {'作者': WHO, '日期': '2026-11-27', '說明': '資料_1577_解壓.json 過範圍守門，事實句轉成構式標準寫法（程式腦答案不變才轉）'}, '題': out}, ensure_ascii=False), encoding='utf-8')
    comp = g1_components()
    tot = sum(allc.values())
    rows, acc = ([], 0)
    for k, m in allc.most_common():
        acc += m
        c = cnt.get(k, collections.Counter())
        syn = []
        for tk, v in c.most_common(8):
            if tk == '〈不可槽化〉':
                syn.append({'寫法': '〈不可槽化〉（DeepSeek 用了原句沒有的名字或數）', '次': v})
            elif k in canon_tpl and tk == K.tkey(canon_tpl[k]):
                continue
            else:
                syn.append({'寫法': K.tpl_str(lit[k, tk].most_common(1)[0][0]), '次': v, '例': ex_sent.get((k, tk))})
        ct = canon_tpl.get(k)
        hs = sorted({h for tp in ct or () for h in heads(list(tp))})
        rows.append({'構式': k, '原子句': m, '累計': round(acc / tot, 4), '標準寫法': K.tpl_str(ct) if ct is not None else None, '標準寫法例句': ex_sent.get((k, K.tkey(ct))) if ct is not None else None, '標準寫法題數（學）': len(probs[k][K.tkey(ct)]) if ct is not None else 0, 'G1元件': {h: comp.get(h) for h in hs}, '同義寫法→標準': syn, '轉換': dict(by_cons.get(k, {}))})
        if acc >= 0.8 * tot:
            break
    res = {'作者': WHO, '日期': '2026-11-27', '題': len(ids), '學': len(tr), '驗': len(te), '原子句（事實句）': tot, '構式種類（類層）': len(allc), '前80%構式數': len(rows), '定了標準寫法的構式': len(canon_tpl), '前80%構式中定了標準寫法': sum((1 for r in rows if r['標準寫法'] is not None)), '前80%構式中定了標準寫法的原子句': sum((r['原子句'] for r in rows if r['標準寫法'] is not None)), '同義改寫': {'統計': dict(stat), '各條收': dict(rw_stat), '各條不轉': dict(rw_fail), '規則': [{'名': nm, '寫法': s} for nm, _, s in REWRITES]}, '多數決': dict(mstat), '轉換成功率（收／要轉）': round(mstat['答案不變（收）'] / max(mstat['要轉'], 1), 4), '答案不變率（收／試轉）': round(mstat['答案不變（收）'] / max(mstat['試轉'], 1), 4), '改寫答案不變率（收／基準對的要轉）': round(stat['改寫：答案不變（收）'] / max(stat['改寫：要轉'] - stat['改寫：基準不對不轉'], 1), 4), '整題基準（DeepSeek 原子句讀法）': dict(base_c), '整題轉完': dict(fin), '不轉例': fails[:20], '秒': round(time.time() - t0)}
    (K.OUTD / '正規化結果.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    (HERE / '構式表.json').write_text(json.dumps({'_meta': {'作者': WHO, '日期': '2026-11-27', '說明': '構式＝動詞類｜功能詞標記｜論元形狀（類層）；標準寫法＝學習集多數決（≥3 題）＋同義改寫 N1～N6；〈主〉主詞、〈比〉than／as 的基準、〈物k〉第 k 個數修飾的名詞、〈數k〉第 k 個數、〈介X〉介系詞 X 的受詞、〈前人／前物〉上文', '同義改寫': [{'名': nm, '寫法': s} for nm, _, s in REWRITES]}, '構式': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    write_md(rows, res)
    print(json.dumps({k: v for k, v in res.items() if k != '不轉例'}, ensure_ascii=False, indent=1))
MK_DOC = {'比': 'than＋比較級', '較': '比較級沒有 than', '同': 'as…as', '倍': 'times／twice／half', '每': 'per／each／a＋單位', '$': '錢', '%': '百分比', '之': '分數 of', '剩': 'left／remaining', '再': 'more／another', '各': 'each 當主詞限定', '合': 'total／altogether', '若': 'if／when', '否': '否定', '給': 'to＋人（給／拿）', '換': 'for＋錢'}

def write_md(rows, res):
    L = ['摘要：#348 第二包的構式表：原子句前 80% 的構式（動詞類｜功能詞標記｜論元形狀），每個構式一種標準資訊句寫法與同義寫法。', '', f'# 構式表（{WHO}，2026-11-27）', '', f"事實原子句 {res['原子句（事實句）']} 句、構式（類層）{res['構式種類（類層）']} 種；前 80% 要 {res['前80%構式數']} 種，其中 {res['前80%構式中定了標準寫法']} 種在學習集有 ≥3 題同寫法、定了標準寫法（涵蓋 {res['前80%構式中定了標準寫法的原子句']} 句）。", '', '鍵＝`動詞類|標記|形狀`。動詞類：持（have/own/hold/contain…）、得（buy/get/make/collect…）、失（eat/sell/give/spend…）、價（cost/price/charge）、動（run/read/work…）、要（need/want/plan…）、是（be/weigh…）、變（increase/decrease…）、他（其他）。', '標記：' + '、'.join((f'{k}＝{v}' for k, v in MK_DOC.items())) + '。', '形狀：主詞種（人／物／無）＋數字種（n 數、$ 錢、% 百分、倍 倍數詞、分 分數；0＝沒數）。', '', '槽：〈主〉主詞（代名詞照上文）、〈比〉than／as 後的基準、〈物k〉第 k 個數修飾的名詞、〈數k〉第 k 個數（〈-數k〉負號、〈%數k〉÷100）、〈介X〉介系詞 X 的受詞、〈前人〉〈前物〉上文。', '', '## 同義改寫（跟槽無關）', '']
    for r in res['同義改寫']['規則']:
        L.append(f"- {r['名']}：`{r['寫法']}`（收 {res['同義改寫']['各條收'].get(r['名'], 0)}、答案變了不轉 {res['同義改寫']['各條不轉'].get(r['名'], 0)}）")
    L += ['', '## 構式（依原子句數）', '', '| # | 構式 | 句 | 累計 | 標準寫法 | 例句 | 主要同義寫法（次） |', '|---|---|---|---|---|---|---|']
    for i, r in enumerate(rows, 1):
        syn = '；'.join((f"{s['寫法']}（{s['次']}）" for s in r['同義寫法→標準'][:2]))
        std = f"`{r['標準寫法']}`" if r['標準寫法'] is not None else '（樣本不足）'
        ex = (r['標準寫法例句'] or '')[:60]
        L.append(f"| {i} | `{r['構式']}` | {r['原子句']} | {r['累計']:.0%} | {std} | {ex} | {syn[:160]} |")
    (HERE / '構式表.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
if __name__ == '__main__':
    main()
