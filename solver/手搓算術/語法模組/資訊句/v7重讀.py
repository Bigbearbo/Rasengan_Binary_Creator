# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import concurrent.futures as cf
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import random
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 探索模式_全量 as F
import 探索模式 as X
WHO = 'Claude子代理（v7重讀）'
V5F = HERE / '探索模式全量_正式_W70全量_v5_B10語意守門_20261126.json'
PACK = HERE.parent / '知識庫' / '使用者拆題' / '待拆_候選24題.json'
W105 = HERE / '探索模式全量_W105已答題號_20261126.json'
V5G = HERE / '探索模式全量_判分_W70全量_v5_B10語意守門_20261126.json'
OUT = HERE / 'v7重讀_正式_20261126.json'
STAT = HERE / 'v7重讀_統計_20261126.json'
SEED, N_SAMPLE = (1126, 300)
import v7守門 as V7G
USE_V7_GUARD = '--不加新守門' not in sys.argv
if not USE_V7_GUARD:
    sys.argv.remove('--不加新守門')
    OUT = HERE / 'v7重讀_正式_無新守門_20261126.json'
    STAT = HERE / 'v7重讀_統計_無新守門_20261126.json'

def load_v5():
    return {t['id']: t for t in json.loads(V5F.read_text(encoding='utf-8'))['題']}

def pack_ids():
    return [r[1] for r in json.loads(PACK.read_text(encoding='utf-8'))]

def target_ids():
    import 讀題_LLM as R
    v5 = load_v5()
    excl = set(R.V5_EXAMPLE_IDS)
    return sorted((i for i, t in v5.items() if t['final']['status'] != 'ok' and i not in excl), key=F.nid)

def sample_ids():
    pk = set(pack_ids())
    pool = [i for i in target_ids() if i not in pk]
    return sorted(random.Random(SEED).sample(pool, N_SAMPLE), key=F.nid)

def phase(name):
    tg = target_ids()
    pk = [i for i in pack_ids() if i in set(tg)]
    if name == '抽樣':
        return sorted(set(sample_ids()) | set(pk), key=F.nid)
    return tg

def run(ids, cap, workers):
    import 讀題_LLM as R
    import 讀題_提示v7 as V7
    V7.install(R)
    R.use_prompt('v7')
    R.WHO = WHO
    R.REPAIR_WHO = WHO
    R.ABLATE = True
    F.parallel_ds(R)
    spent = [0.0]
    lk = threading.Lock()
    real = R.ds.chat

    class _C:

        @property
        def last(self):
            return real.last

        def __call__(self, *a, **k):
            with lk:
                if spent[0] >= cap:
                    raise RuntimeError(f'本批到上限 ${cap}（已花 ${spent[0]:.4f}）')
            text, cost, model = real(*a, **k)
            with lk:
                spent[0] += cost or 0
            return (text, cost, model)
    R.ds.chat = _C()
    orig = R.read_once_ext

    def read_once_ext(pid, variant, sents, *a, **k):
        r = orig(pid, variant, sents, *a, **k)
        if r['status'] == 'ok':
            g = X.語意守門(sents, r['objs']) + (V7G.守門(sents, r.get('lines') or []) if USE_V7_GUARD else [])
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
        return r
    R.read_once_ext = read_once_ext
    qs = dict(F.all_problems())
    done = {}
    if OUT.exists():
        done = {t['id']: t for t in json.loads(OUT.read_text(encoding='utf-8'))['題']}
    todo = [i for i in ids if i not in done]
    print(f'v7 重讀：{len(todo)} 題要跑（已有 {len(done)}），上限 ${cap}', flush=True)
    stop = threading.Event()

    def one(pid):
        if stop.is_set():
            return None
        r = R.read_problem(pid, qs[pid])
        if '上限' in str(r['final'].get('拒答原因')):
            stop.set()
            return None
        return {'id': pid, 'final': r['final'], 'fresh': not (r['A']['cached'] and r['B']['cached']), 'A': {'status': r['A']['status'], 'value': r['A'].get('value'), '拒答原因': r['A']['拒答原因'], 'prefix': r['A'].get('prefix'), 'lines': r['A'].get('lines'), '自修': r['A'].get('自修')}, 'B': {'status': r['B']['status'], 'value': r['B'].get('value'), '拒答原因': r['B']['拒答原因'], 'lines': r['B'].get('lines')}, 'token入': sum((r[v]['rec'].get('in') or 0 for v in 'AB')), 'token出': sum((r[v]['rec'].get('out') or 0 for v in 'AB')), 'cost': sum((r[v]['rec'].get('cost') or 0 for v in 'AB'))}

    def save():
        lst = sorted(done.values(), key=lambda t: F.nid(t['id']))
        OUT.write_text(json.dumps({'模式': 'v7 正式（read_problem 預設：自修開、早停開）＋語意守門', '題': lst}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    t0 = time.time()
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(one, i) for i in todo]
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                t = f.result()
            except Exception as e:
                print('例外', type(e).__name__, e, flush=True)
                continue
            if t is None:
                continue
            done[t['id']] = t
            if spent[0] >= cap:
                stop.set()
            if k % 100 == 0:
                print(f'  {k}/{len(todo)}  {time.time() - t0:.0f}s  本批 ${spent[0]:.4f}', flush=True)
                save()
    save()
    import 算力帳
    n = 0
    for t in done.values():
        if t.get('fresh') and (not t.get('記帳')):
            算力帳.add({'任務': 'v7 重讀（正式讀題 A＋B）', '執行者': 'DeepSeek', '模型': 'deepseek-v4.1-flash', '美元': t['cost'], '通過': None, '結果': t['final']['status'], '驗證': '程式', '工單': 'v7重讀', 'token入': t['token入'], 'token出': t['token出'], '題': t['id'], '來源': WHO})
            t['記帳'] = True
            n += 1
    save()
    print(f'完成：{len(done)} 題，本批花 ${spent[0]:.4f}（含自修），記帳 {n} 筆，{time.time() - t0:.0f}s', flush=True)
USER_RULES = [(1, 'the full X 指回', lambda q, L: re.search('\\b(the full|the whole|all of the)\\b', q, re.I) and 'ref(' in L), (2, 'N of it', lambda q, L: re.search('\\bof (it|them)\\b', q, re.I) and 'change(' in L), (3, '信用／欠款', lambda q, L: re.search('\\bdebt\\b', L)), (6, 'average', lambda q, L: re.search('\\baverage\\b', q, re.I) and re.search('div\\(add\\(.*count\\(\\[', L)), (7, 'N% off', lambda q, L: re.search('% off|percent off|discount', q, re.I) and 'share(now' in L), (8, '均分 split', lambda q, L: 'split(' in L), (9, 'share between', lambda q, L: re.search('\\b(share|shared|divide|divided|split)\\b.*\\b(between|among)\\b', q, re.I) and 'partof(' in L), (11, '每 N 單位＝一組', lambda q, L: re.search('\\bfor every \\d|every \\d+ (pound|ounce|day|hour)', q, re.I) and re.search('div\\(have\\(', L)), (12, '之前／後來／現在', lambda q, L: re.search('have\\([^()]*\\?, start\\)', L) and re.search('have\\([^()]*, \\d[\\d./]*, now\\)', L)), (13, 'remainder 當下份', lambda q, L: re.search('\\b(remainder|remaining|the rest|what is left|what was left)\\b', q, re.I) and len(re.findall('share\\(now', L)) >= 2), (14, '假設＝等式 if(...)', lambda q, L: re.search('(^|[(\\s])if\\(', L)), (15, 'N fewer/more than k times', lambda q, L: re.search('differ\\([^,]+, times\\(\\?', L)), (16, '年齡＝時點量＋位移', lambda q, L: re.search('have\\([^()]*, year, [^()]*\\)', L) and 'equation(' in L), (17, '往返 roundtrip', lambda q, L: 'roundtrip(' in L), (18, 'and then 時序', lambda q, L: re.search('\\band then\\b', q, re.I) and re.search('mul\\(\\d+, have\\([^()]*start\\)\\)', L) and ('share(now' in L)), (19, 'letters()', lambda q, L: 'letters(' in L)]

def j(status, value, g):
    if status != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(value)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def judge(name):
    ids = phase(name)
    res = {t['id']: t for t in json.loads(OUT.read_text(encoding='utf-8'))['題']}
    ran = [i for i in ids if i in res]
    qs = dict(F.all_problems())
    gold = X.load_gold()
    pk = set(pack_ids())
    rows = {i: j(res[i]['final']['status'], res[i]['final'].get('value'), gold[i]) for i in ran}
    main = [i for i in ran if i not in pk]
    pack = [i for i in ran if i in pk]

    def cnt(sub):
        c = Counter((rows[i] for i in sub))
        a = c['對'] + c['錯']
        return {'題數': len(sub), '對': c['對'], '錯': c['錯'], '拒': c['拒'], '錯率_作答': round(c['錯'] / a, 4) if a else None}
    S = {'階段': name, '應跑': len(ids), '已跑': len(ran), '主集（扣拆題包）': cnt(main), '使用者拆題包': cnt(pack)}
    S['拆題包逐題'] = {i: [rows[i], res[i]['final'].get('value'), gold[i], res[i]['final'].get('拒答原因')] for i in pack}
    S['新錯'] = [{'id': i, '原句': qs[i], '資訊句': res[i]['A'].get('lines'), '前綴': res[i]['A'].get('prefix'), '值': res[i]['final'].get('value'), '標答': gold[i]} for i in ran if rows[i] == '錯']
    use_all, use_ok = (Counter(), Counter())
    ex = {}
    for i in ran:
        L = '\n'.join(res[i]['A'].get('lines') or [])
        for rid, nm, f in USER_RULES:
            if f(qs[i], L):
                use_all[f'{rid} {nm}'] += 1
                if rows[i] == '對':
                    use_ok[f'{rid} {nm}'] += 1
                    ex.setdefault(f'{rid} {nm}', []).append(i)
    S['使用者規則_讀A用到'] = dict(use_all.most_common())
    S['使用者規則_答對題用到'] = dict(use_ok.most_common())
    S['使用者規則_答對例'] = {k: v[:5] for k, v in ex.items()}
    S['拒答原因前10'] = Counter((re.split('[：:（(「]', re.sub('^(兩次都拒|讀題[AB])：', '', str(res[i]['final'].get('拒答原因'))))[0][:24] for i in main if rows[i] == '拒')).most_common(10)
    if name == '全部':
        base = json.loads(W105.read_text(encoding='utf-8'))
        base_ok = sum((1 for v in base.values() if v == 'correct'))
        base_bad = sum((1 for v in base.values() if v != 'correct'))
        allc = cnt(ran)
        v5g = json.loads(V5G.read_text(encoding='utf-8'))['題']
        v5_ok = [i for i, g in v5g.items() if g['正式'] == '對' and base.get(i) != 'correct']
        v5_bad = [i for i, g in v5g.items() if g['正式'] == '錯' and i not in base]
        new_ok = [i for i in ran if rows[i] == '對' and base.get(i) != 'correct']
        new_bad = [i for i in ran if rows[i] == '錯' and i not in base]
        S['整體'] = {'v7 重讀 對／錯／拒': [allc['對'], allc['錯'], allc['拒']], 'v7 淨增對（扣 W105 已答對）': len(new_ok), 'v7 新錯（W105 沒答）': len(new_bad), 'W105已答': len(base), 'W105對': base_ok, 'W105錯': base_bad, 'v5 正式淨增對（扣 W105）': len(v5_ok), 'v5 正式淨增錯（扣 W105）': len(v5_bad), '只 W105＋v5 估計': [base_ok + len(v5_ok), base_bad + len(v5_bad)], '合併 W105＋v5＋v7 估計對': base_ok + len(v5_ok) + len(new_ok), '合併 W105＋v5＋v7 估計錯': base_bad + len(v5_bad) + len(new_bad), '對率_7473': round((base_ok + len(v5_ok) + len(new_ok)) / 7473, 4)}
    p = STAT if name == '全部' else HERE / 'v7重讀_統計_抽樣_20261126.json'
    p.write_text(json.dumps(S, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in S.items() if k != '新錯'}, ensure_ascii=False, indent=1, default=str))
    print('新錯', len(S['新錯']), [x['id'] for x in S['新錯']])

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('跑')
    p.add_argument('--階段', choices=['抽樣', '全部'], required=True)
    p.add_argument('--上限', type=float, default=1.2)
    p.add_argument('--workers', type=int, default=6)
    p = sub.add_parser('判分')
    p.add_argument('--階段', choices=['抽樣', '全部'], required=True)
    p = sub.add_parser('題數')
    a = ap.parse_args()
    if a.cmd == '題數':
        print('目標', len(target_ids()), '拆題包在目標內', len(set(pack_ids()) & set(target_ids())), '抽樣', len(phase('抽樣')))
        return
    if a.cmd == '跑':
        return run(phase(a.階段), a.上限, min(a.workers, 8))
    judge(a.階段)
if __name__ == '__main__':
    main()
