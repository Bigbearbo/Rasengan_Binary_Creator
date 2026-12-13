# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import Counter
import json
from pathlib import Path
import sys
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺口推薦v2 as G
import 錯答守門重放 as W
import 放寬放行重放 as P
OUT = HERE / '計算收斂_重放_20261126.json'
LIB = HERE / '缺口清單_計算收斂錯題庫_20261126.json'
MODE = '句註記'
等級 = ('嚴', '中', '寬', '收斂', '收斂+單讀')

def _lv(lv):
    return ('收斂', True) if lv == '收斂+單讀' else (lv, False)

def replay_single(R, X, V7G, ids, qs, prompt):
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
        for k, pid in enumerate(ids, 1):
            r = R.read_problem(pid, qs[pid], early_stop=False, 放行='嚴', 未用資訊=MODE)
            out[pid] = {v: {'variant': v, 'status': r[v]['status'], 'value': r[v].get('value'), 'prefix': r[v].get('prefix'), '拒答原因': r[v].get('拒答原因'), 'lines': r[v].get('lines') or [], 'objs': r[v].get('objs') or [], 'cost': P._cost(r[v])} for v in 'AB'}
            if k % 1000 == 0:
                print(f'{prompt} {k}/{len(ids)}', flush=True)
    finally:
        R.read_once_ext = orig
    return out

def replay_mixed(R):
    import 混合入口 as H
    import 混合入口_守門 as MG
    import 補缺口
    import 探索模式 as X
    codex = json.loads(MG.CODEX_SHADOW.read_text(encoding='utf-8'))
    ids = [r['id'] for r in codex['rows']]
    stored = json.loads(MG.STORED.read_text(encoding='utf-8'))['題']
    probs = {json.loads(x)['id']: json.loads(x)['question'] for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()}
    sysmap = {}
    for v in 'AB':
        sysmap[R.PROMPTS_V5[v]] = v
        sysmap[補缺口.PROMPTS_FILL[v]] = v
    out = {lv: {} for lv in 等級}
    for lv in 等級:
        放, 單 = _lv(lv)
        R.收斂單讀 = 單
        try:
            for i in ids:
                row = stored[i]
                rep = {a['變體']: a['補'].get('回覆') or '' for a in row['混合']['讀']}

                def call(system, user, rep=rep):
                    v = sysmap[system]
                    if v not in rep:
                        raise RuntimeError('沒有已存回覆')
                    return rep[v]
                h = H.入口(row['接頭'], 題目=probs[i], 呼叫=call, 放行=放, 未用資訊=MODE)
                out[lv][i] = {'final': h['final'], '路由': h['路由'], '讀B': 'B' in [x['變體'] for x in h.get('讀') or []], '讀': {x['變體']: {'status': x['status'], 'value': x.get('value'), '拒答原因': x.get('拒答原因'), '收斂': x.get('收斂'), 'lines': [y['行'] for y in x.get('資訊句') or []]} for x in h.get('讀') or []}}
        finally:
            R.收斂單讀 = False
    return out

def main():
    t0 = time.time()
    G.load_brain('工作區')
    R, X = (G.R, G.X)
    W._block_net(R)
    import 讀題_提示v7 as V7
    import v7守門 as V7G
    V7.install(R)
    import 探索模式_全量 as F
    qs = dict(F.all_problems())
    v5 = {t['id']: t for t in json.loads(W.V5F.read_text(encoding='utf-8'))['題']}
    v7 = {t['id']: t for t in json.loads(W.V7F.read_text(encoding='utf-8'))['題']}
    ids5 = [i for i in v5 if i not in set(R.V5_EXAMPLE_IDS) and i in qs]
    ids7 = [i for i in v7 if i in qs]
    raw = {'v5': replay_single(R, X, V7G, ids5, qs, 'v5'), 'v7': replay_single(R, X, V7G, ids7, qs, 'v7')}
    print(f'單讀重放完 {time.time() - t0:.0f}s', flush=True)
    R.use_prompt('v5')
    mixed = replay_mixed(R)
    print(f'混合重放完 {time.time() - t0:.0f}s', flush=True)
    if len(sys.argv) > 1:
        import pickle
        Path(sys.argv[1]).write_bytes(pickle.dumps({'raw': raw, 'mixed': mixed}))
    res = {}
    for src in ('v5', 'v7'):
        res[src] = {lv: {} for lv in 等級}
        for pid, ab in raw[src].items():
            a, b = (ab['A'], ab['B'])
            for lv in 等級:
                放, 單 = _lv(lv)
                R.收斂單讀 = 單
                try:
                    bb = b if R.要讀B(a, 放) else None
                    use, tag, code = R.放行裁定(a, bb, 放)
                finally:
                    R.收斂單讀 = False
                res[src][lv][pid] = {'status': 'ok' if use else 'refused', 'value': use['value'] if use else None, '放行': tag, '碼': code, '讀B': bb is not None}
    res['955混合'] = {lv: {i: {'status': h['final']['status'], 'value': h['final'].get('value'), '放行': h['final'].get('放行') or ('兩讀同值' if h['final']['status'] == 'ok' else None), '讀B': h['讀B'], '路由': h['路由']} for i, h in mixed[lv].items()} for lv in 等級}
    gold = X.load_gold()
    S = {'作者': 'Claude子代理（計算收斂）', '程式腦': G.brain_id('工作區'), 'api_calls': 0, '未用資訊': MODE}
    庫, 例 = ([], [])
    for src in ('v5', 'v7', '955混合'):
        S[src] = {}
        base = res[src]['中']
        for lv in 等級:
            for pid, f in res[src][lv].items():
                f['判'] = P.judge(f['value'], gold[pid]) if f['status'] == 'ok' else '拒'
        for lv in 等級:
            c = Counter((f['判'] for f in res[src][lv].values()))
            no = sum((1 for p, f in res[src][lv].items() if f['判'] == '對' and base[p]['判'] != '對'))
            nb = sum((1 for p, f in res[src][lv].items() if f['判'] == '錯' and base[p]['判'] != '錯'))
            lost = sum((1 for p, f in res[src][lv].items() if f['判'] != '對' and base[p]['判'] == '對'))
            tags = Counter(((f['放行'], f['判']) for f in res[src][lv].values() if f['status'] == 'ok'))
            extraB = sum((1 for p, f in res[src][lv].items() if f['讀B'] and (not base[p]['讀B'])))
            S[src][lv] = {'對': c['對'], '錯': c['錯'], '拒': c['拒'], '相對中新對': no, '相對中新錯': nb, '對變不對': lost, '放行標籤': {f'{t}/{j}': n for (t, j), n in sorted(tags.items(), key=str)}, '多出B呼叫(相對中)': extraB}
        if src in ('v5', 'v7'):
            dis = Counter()
            for pid, ab in raw[src].items():
                a, b = (ab['A'], ab['B'])
                if a['status'] == b['status'] == 'ok' and P.Fraction(a['value']) != P.Fraction(b['value']):
                    pa, pb = (R.收斂過(a), R.收斂過(b))
                    k = '只一讀過' if pa != pb else '都過' if pa else '都不過'
                    dis[k] += 1
                    if pa != pb:
                        ok, bad = (a, b) if pa else (b, a)
                        dis['只一讀過/' + P.judge(ok['value'], gold[pid])] += 1
                    for x in (a, b):
                        for why in x['收斂']:
                            dis['失敗項:' + why.split('：')[0]] += 1
            S[src]['不一致題'] = dict(dis)
        for lv in ('收斂', '收斂+單讀'):
            for p, f in res[src][lv].items():
                if f['放行'] in ('計算收斂', '計算收斂(單讀)'):
                    if src in ('v5', 'v7'):
                        ab = raw[src][p]
                        reads = {v: {'status': ab[v]['status'], 'value': ab[v]['value'], '拒答原因': ab[v]['拒答原因'], '收斂': ab[v].get('收斂'), '資訊句': ab[v]['lines']} for v in 'AB'}
                    else:
                        reads = {v: {'status': x['status'], 'value': x['value'], '拒答原因': x['拒答原因'], '收斂': x.get('收斂'), '資訊句': x['lines']} for v, x in mixed[lv][p]['讀'].items()}
                    row = {'批': src, '等級': lv, '題號': p, '判': f['判'], '候選': f['value'], '標答': gold[p], '放行': f['放行'], '讀': reads}
                    例.append(row)
                    if f['判'] == '錯' and base[p]['判'] != '錯':
                        fail = sorted({w.split('：')[0] for x in reads.values() for w in x.get('收斂') or []})
                        庫.append({**row, '類': {'簽名': '計算收斂誤選', '層': '讀題放行', '題數': 1, '題鍵': [p]}, '分群標籤': f"計算收斂誤選｜{f['放行']}｜另一讀失敗項:{'、'.join(fail) or '無（另一讀拒）'}"})
    S['錯題庫筆數'] = len(庫)
    S['秒'] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps({'統計': S, '收斂明細': 例}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    LIB.write_text(json.dumps({'作者': 'Claude子代理（計算收斂）', '日期': '2026-11-26', '簽名': '計算收斂誤選', '說明': '放行=收斂（含 收斂+單讀）相對中多出的錯題；可重播：兩讀資訊句＋各讀收斂失敗理由。#334 缺口清單新簽名。', '錯題': 庫}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(S, ensure_ascii=False, indent=1, default=str))
if __name__ == '__main__':
    main()
