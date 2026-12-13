# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import re
import sys
import threading
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
NETDIR = HERE.parent / '小網路讀題'
WEIGHT = Path('__internal__/v2_階5.pt')
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(NETDIR))
_M = None
_lock = threading.Lock()

def 載入():
    global _M
    with _lock:
        if _M is not None:
            return _M
        import torch
        import spacy
        import 小網路 as N1
        import 小網路v2 as N2
        import 讀題_LLM as R
        keep = (R.PROMPTS, R.PROMPT_HASH, R.PROMPT_VERSION)
        import 組句 as G
        R.PROMPTS, R.PROMPT_HASH, R.PROMPT_VERSION = keep
        meta, probs = N2.load()
        fv, sv = N1.build_feat_vocabs(probs)
        ck = torch.load(WEIGHT, map_location=N1.DEV)
        wv = N1.Vocab([])
        wv.itos = ck['wv']
        wv.stoi = {s: i for i, s in enumerate(wv.itos)}
        wv.vocabset = N1.stage_vocab(probs)[-1][1]
        net = N2.Net2(len(wv), fv, len(sv), len(meta['概念']), len(meta['槽']), len(meta['目標'])).to(N1.DEV)
        net.load_state_dict(ck['state'])
        net.eval()
        G.line_one = _line_one_v2(G.line_one, G)
        _M = {'net': net, 'wv': wv, 'fv': fv, 'sv': sv, 'meta': meta, 'nlp': spacy.load('en_core_web_sm'), 'N1': N1, 'N2': N2, 'G': G, 'torch': torch}
        return _M

def _line_one_v2(orig, G):

    def f(con, sign, toks, slots, k, ctx, window=None):
        if con.startswith('ask:') and con[4:] not in ('have', 'partof', 'differ', 'quantity'):
            t = con[4:]
            g = lambda r: G.groups(toks, slots, k, r)
            E = lambda r: G.ent_text(toks, g(r)[0], ctx) if g(r) else None
            subj = E('主體') or ctx.get('last_person')
            obj, unit = (E('物'), E('單位'))
            if t == 'cost':
                return f"ask(cost({subj or '-'}, {obj or '-'}, ?))"
            if t in ('revenue', 'profit'):
                return f'ask({t}({subj}))' if subj else None
            if t in ('worth', 'shortfall', 'lost', 'goal'):
                o = obj or unit or (ctx['accounts'][-1][1] if ctx.get('accounts') else None)
                return f'ask({t}({subj}, {o}))' if subj and o else None
            if t == 'output':
                return f'ask(output({subj}, {unit or obj}))' if subj and (unit or obj) else None
            return None
        return orig(con, sign, toks, slots, k, ctx, window)
    return f

def 前端(sents, pid='影子'):
    M = 載入()
    import 前端 as F
    with _lock:
        old = F.S.sentences
        F.S.sentences = lambda q: list(sents)
        try:
            return F.problem(M['nlp'], pid, ' '.join(sents))
        finally:
            F.S.sentences = old

def 預測(P):
    M = 載入()
    torch, N1, N2 = (M['torch'], M['N1'], M['N2'])
    meta = M['meta']
    C, S, T = (meta['概念'], meta['槽'], meta['目標'])
    exs = []
    for row in P['列']:
        for k in range(max(1, row['子句數'])):
            exs.append((P, row, {'n': row['n'], 'k': k, '概念': 'none', '符號': 0, '槽': ['無'] * len(row['tok']), '目標': None}))
    out = {}
    if not exs:
        return out
    with torch.no_grad():
        items = [N2.encode(e, M['wv'], M['fv'], M['sv'], meta) for e in exs]
        B, pad, _ = N2.batchify(items)
        lc, lsg, ls, a, lt = M['net'](B, pad)
        pc = torch.softmax(lc, -1)
        pt = torch.softmax(lt, -1)
        for j, (_, row, s) in enumerate(exs):
            ci = int(pc[j].argmax())
            con = C[ci]
            tgt = T[int(pt[j].argmax())] if con == 'ask' else None
            out[s['n'], s['k']] = {'概念': con, '目標': tgt, '信心': float(pc[j, ci]), '目標信心': float(pt[j].max()) if tgt else None, '符號': int(lsg[j].argmax()), '槽': [S[int(ls[j, t].argmax())] for t in range(len(row['tok']))]}
    return out

def 回覆(j):
    M = 載入()
    sents = [s['原文'] for s in j['句']]
    P = 前端(sents, j.get('題號', '影子'))
    pr = 預測(P)

    def pick(n, k):
        x = pr.get((n, k))
        if x is None:
            return None
        con = 'ask:' + x['目標'] if x['概念'] == 'ask' and x['目標'] else x['概念']
        if x['概念'] == 'ask' and (not x['目標']):
            con = 'unread'
        return (con, x['符號'], x['槽'])
    reply, trace = M['G'].assemble(P, pick)
    return (reply, trace, P, pr)

def _v1_guard(P, r):
    G = 載入()['G']
    pre = {abs(Fraction(m)) for m in re.findall('-?[0-9]+(?:[.][0-9]+)?(?:/[0-9]+)?', str(r.get('prefix') or ''))}
    lost = []
    for row in P['列']:
        if row['原句'].rstrip().endswith('?') and (not any((t['原形'] == 'if' for t in row['tok']))):
            continue
        for t in row['tok']:
            if t['值'] is None or t['原形'] == 'one' or (t['槽'] != '〈數〉' and t['原形'] not in G.VALUE_WORDS):
                continue
            v = abs(Fraction(t['值']))
            if v not in pre and v / 100 not in pre and (v != 1):
                lost.append(t['原字'])
    if lost:
        return f"小網路守門：題中的數沒用到：{', '.join(lost[:3])}"
    if Fraction(str(r['value'])) < 0:
        return f"小網路守門：負數答案 {r['value']}"
    return None

def 影子(j):
    import 混合入口 as H
    t0 = time.time()
    j = H.補齊(j)
    try:
        reply, trace, P, pr = 回覆(j)
    except Exception as e:
        return {'status': 'refused', 'value': None, '拒答原因': f'小網路例外：{type(e).__name__}: {e}', '秒': time.time() - t0}
    x = H.一讀(j, 'A', 呼叫=lambda system, user: reply)
    why = x['拒答原因']
    st, val = (x['status'], x['value'])
    if st == 'ok':
        g = _v1_guard(P, x)
        if g:
            st, val, why = ('refused', None, g)
    gaps = {s['句號'] for s in j['句'] if s['狀態'] != '讀懂'}
    conf = [v['信心'] for (n, k), v in pr.items() if n in gaps and v['概念'] != 'none']
    return {'status': st, 'value': val, '拒答原因': why, '前綴': x.get('prefix'), '回覆': reply, '補狀態': {str(k): v for k, v in x['補狀態'].items()}, '補句守門': x['補句守門'], '資訊句': [l for l in x['資訊句'] if l['來源'] == 'DeepSeek'], '最低信心': round(min(conf), 4) if conf else None, '子句': trace, '秒': round(time.time() - t0, 3)}
W99 = HERE / '混合讀題_影子_W70前1000_Codex規則W99_20261126.json'
R955 = HERE / '混合讀題_重播955_守門接線_程式腦3b9dd3a2_20261126.json'
OUT = HERE / '小網路補句_影子_W99_20261126.json'

def _sig(line):
    line = re.split('\\s+"', line.strip(), maxsplit=1)[0]
    c = re.match('\\s*(\\w+)', line)
    c = c.group(1) if c else '?'
    if c == 'ask':
        m = re.match('\\s*ask\\(\\s*(\\w+)', line)
        return ('ask', m.group(1) if m else '?')
    nums = sorted((str(abs(Fraction(m))) for m in re.findall('(?<![a-z\\d])-?\\d+(?:\\.\\d+)?(?:/\\d+)?', line)))
    return (c, tuple(nums))

def 影子批(n=None):
    import 探索模式 as X
    d = json.loads(W99.read_text(encoding='utf-8'))['題']
    ids = sorted(d, key=lambda i: int(i.split('-')[1]))[:n]
    s955 = set(json.loads(R955.read_text(encoding='utf-8'))['題']) if R955.exists() else set()
    out = {}
    t0 = time.time()
    for k, i in enumerate(ids, 1):
        out[i] = 影子(d[i]['接頭'])
        if k % 100 == 0:
            print(f'{k}/{len(ids)} {time.time() - t0:.0f}s', flush=True)
    sec = time.time() - t0
    gold = X.load_gold()

    def jd(st, v, g):
        if st != 'ok':
            return '拒'
        try:
            return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
        except Exception:
            return '錯'
    rows = {}
    gap = collections.Counter()
    for i in ids:
        x, sn = (d[i], out[i])
        mix = x['混合']
        reads = mix.get('讀') or []
        ds_lines = collections.defaultdict(list)
        if reads:
            for l in reads[0]['資訊句']:
                if l['來源'] == 'DeepSeek' and (not l['行'].startswith(('unread', '未讀'))):
                    ds_lines[l['句號']].append(_sig(l['行']))
        sn_lines = collections.defaultdict(list)
        for l in sn.get('資訊句') or []:
            if not l['行'].startswith(('unread', '未讀')):
                sn_lines[l['句號']].append(_sig(l['行']))
        ds_ok = x['規則＋補句'] == '對'
        for s in x['接頭'].get('句') or H_rows(x):
            if s['狀態'] == '讀懂':
                continue
            nn_ = s['句號']
            gap['缺口句'] += 1
            st = (sn.get('補狀態') or {}).get(str(nn_))
            filled = st in ('補上', '部分補上') and bool(sn_lines.get(nn_))
            gap['小網路補上'] += filled
            gap[f'小網路補狀態:{st}'] += 1
            if filled and ds_ok:
                gap['可比（DeepSeek 那題答對）'] += 1
                a, b = (sorted(sn_lines[nn_]), sorted(ds_lines.get(nn_, [])))
                if a == b:
                    gap['補對（同 DeepSeek 簽名）'] += 1
                elif set(a) & set(b):
                    gap['部分同'] += 1
                else:
                    gap['補錯（跟 DeepSeek 不同）'] += 1
        calls = len(reads)
        cost = sum((r['補'].get('原花費') or r['補'].get('花費') or 0 for r in reads))
        rows[i] = {'小網路': jd(sn['status'], sn['value'], gold[i]), 'DeepSeek補句': x['規則＋補句'], '小網路值': sn['value'], 'gold': gold[i], '拒答原因': sn['拒答原因'], '最低信心': sn.get('最低信心'), 'DeepSeek呼叫': calls, 'DeepSeek原花費': cost, '在955': i in s955}

    def tally(sel, th=0.0):
        c = collections.Counter()
        for i in sel:
            r = rows[i]
            adopt = r['小網路'] != '拒' and (r['最低信心'] or 0) >= th
            j_ = r['小網路'] if adopt else '拒'
            c[j_] += 1
            if adopt:
                c['省呼叫'] += r['DeepSeek呼叫']
                c['省美元'] += r['DeepSeek原花費']
                c[f"採用時DeepSeek:{r['DeepSeek補句']}"] += 1
        c['全批DeepSeek呼叫'] = sum((rows[i]['DeepSeek呼叫'] for i in sel))
        c['全批DeepSeek原花費'] = sum((rows[i]['DeepSeek原花費'] for i in sel))
        return {k: round(v, 6) if isinstance(v, float) else v for k, v in c.items()}
    S = {'題數': len(rows), '秒': round(sec, 1), '每題秒': round(sec / max(1, len(rows)), 3), '說明': 'W99 真①接頭；DeepSeek 補句結果與花費取自 ' + W99.name + '（已存，不新叫 API）；小網路只記錄不放行。', '缺口句': dict(gap), '992': {f'門檻{th}': tally(rows, th) for th in (0.0, 0.9, 0.95, 0.99)}, '955': {f'門檻{th}': tally([i for i in rows if rows[i]['在955']], th) for th in (0.0, 0.9, 0.95, 0.99)}, '交叉': dict(collections.Counter((f"DS{rows[i]['DeepSeek補句']}→小網路{rows[i]['小網路']}" for i in rows))), '小網路拒答原因前12': collections.Counter((re.split('[：:（(「]', re.sub('^補讀[AB]：', '', str(rows[i]['拒答原因'])))[0][:24] for i in rows if rows[i]['小網路'] == '拒')).most_common(12), '小網路錯題': [i for i in rows if rows[i]['小網路'] == '錯'], '小網路對題': [i for i in rows if rows[i]['小網路'] == '對']}
    OUT.write_text(json.dumps({'統計': S, '題': {i: {**rows[i], '影子': out[i]} for i in rows}}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(S, ensure_ascii=False, indent=1, default=str))
    return S

def H_rows(x):
    import 混合入口 as H
    return H.補齊(x['接頭'])['句']
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '影子批':
        影子批(int(sys.argv[2]) if len(sys.argv) > 2 else None)
