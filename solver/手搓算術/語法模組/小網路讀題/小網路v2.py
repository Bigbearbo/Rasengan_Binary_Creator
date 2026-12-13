# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import random
import sys
import time
from pathlib import Path
import torch
import torch.nn as nn
import torch.nn.functional as Fn
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 小網路 as N1
DEV = N1.DEV
WOUT = N1.WOUT

def load():
    d = json.loads((HERE / '資料v2.json').read_text(encoding='utf-8'))
    return (d['meta'], d['題'])

class Net2(N1.Net):

    def __init__(self, nw, fv, nslot, nc, ns, nt, **kw):
        super().__init__(nw, fv, nslot, nc, ns, **kw)
        d = self.hc.in_features
        self.ht = nn.Linear(d, nt)

    def forward(self, B, pad):
        h = 0
        for k, e in self.emb.items():
            if k in self.drop_feat:
                continue
            h = h + e(B[k])
        T = B['w'].shape[1]
        h = h + self.pos(torch.arange(T, device=h.device).clamp(max=self.pos.num_embeddings - 1))[None]
        z = self.enc(h, src_key_padding_mask=~pad)
        inc = (B['inc'] == 2) & pad
        sc = (torch.tanh(self.att(z)) @ self.q).masked_fill(~inc, -1000000000.0)
        a = torch.softmax(sc, -1)
        pooled = (a[..., None] * z).sum(1)
        return (self.hc(pooled), self.hsign(pooled), self.hs(z), a, self.ht(pooled))

def encode(ex, wv, fv, sv, meta):
    x, y = N1.encode(ex, wv, fv, sv, meta)
    s = ex[2]
    y['t'] = meta['目標'].index(s['目標']) if s.get('目標') else -100
    return (x, y)

def batchify(items):
    B, pad, Y = N1.batchify(items)
    Y['t'] = torch.tensor([y['t'] for _, y in items], device=DEV)
    return (B, pad, Y)

def run(net, chunk, wv, fv, sv, meta):
    items = [encode(e, wv, fv, sv, meta) for e in chunk]
    B, pad, Y = batchify(items)
    out = net(B, pad)
    return (out, Y)

def evaluate(net, exs, wv, fv, sv, meta, keep=False, v1=False):
    net.eval()
    C, S, T = (meta['概念'], meta['槽'], meta['目標'])
    C1 = meta.get('v1概念')
    r = dict(n=0, c=0, n_content=0, c_content=0, tok=0, tok_ok=0, nz=0, nz_ok=0, cl=0, cl_ok=0, qn=0, q_ok=0, qn_all=0, q_isask=0)
    preds = []
    with torch.no_grad():
        for i in range(0, len(exs), 128):
            chunk = exs[i:i + 128]
            items = [N1.encode((e[0], e[1], {**e[2], '概念': 'none'}), wv, fv, sv, {**meta, '概念': C1}) if v1 else encode(e, wv, fv, sv, meta) for e in chunk]
            B, pad, _ = N1.batchify(items) if v1 else batchify(items)
            out = net(B, pad)
            lc, lsg, ls, a = out[:4]
            lt = out[4] if not v1 else None
            pc = torch.softmax(lc, -1)
            ps = ls.argmax(-1)
            for j, (p, row, s) in enumerate(chunk):
                n = len(row['tok'])
                ci = int(pc[j].argmax())
                if v1:
                    c1 = C1[ci]
                    con, tgt = ('ask', c1[4:]) if c1.startswith('ask:') else (c1, None)
                else:
                    con = C[ci]
                    tgt = T[int(lt[j].argmax())] if con == 'ask' else None
                g = s['概念']
                r['n'] += 1
                r['c'] += con == g
                sp = [S[int(ps[j, t])] for t in range(n)]
                if g not in ('none', 'unread'):
                    r['n_content'] += 1
                    r['c_content'] += con == g
                    if not s['巢狀']:
                        ok_all = True
                        for t in range(n):
                            gg, qq = (s['槽'][t], sp[t])
                            r['tok'] += 1
                            r['tok_ok'] += gg == qq
                            if gg != '無' or qq != '無':
                                r['nz'] += 1
                                r['nz_ok'] += gg == qq
                            ok_all &= gg == qq
                        r['cl'] += 1
                        r['cl_ok'] += ok_all
                if g == 'ask' and s.get('目標'):
                    r['qn'] += 1
                    r['q_ok'] += con == 'ask' and tgt == s['目標']
                if keep:
                    preds.append({'id': p['id'], 'n': s['n'], 'k': s['k'], '概念': con, '目標': tgt, '信心': round(float(pc[j].max()), 4), '符號': int(lsg[j].argmax()), '槽': sp, '金概念': g, '金目標': s.get('目標'), '金槽': s['槽']})
    m = {'概念準確率': r['c'] / max(1, r['n']), '概念準確率_有內容子句': r['c_content'] / max(1, r['n_content']), '槽位逐token': r['tok_ok'] / max(1, r['tok']), '槽位非無token': r['nz_ok'] / max(1, r['nz']), '槽位整句全對': r['cl_ok'] / max(1, r['cl']), '問句目標準確率': r['q_ok'] / max(1, r['qn']), '子句數': r['n'], '有內容子句': r['n_content'], '整句評分子句': r['cl'], '白名單問句子句': r['qn']}
    return (m, preds)

def train_stage(net, tr, va, wv, fv, sv, meta, epochs, lr=0.001, log=None):
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=0.01)
    best, best_state, bad = (-1, None, 0)
    C = meta['概念']
    for ep in range(epochs):
        net.train()
        random.shuffle(tr)
        tot = 0
        for i in range(0, len(tr), 32):
            (lc, lsg, ls, _, lt), Y = run(net, tr[i:i + 32], wv, fv, sv, meta)
            loss = Fn.cross_entropy(lc, Y['c'])
            is_change = Y['c'] == C.index('change')
            if is_change.any():
                loss = loss + 0.5 * Fn.cross_entropy(lsg[is_change], Y['sign'][is_change])
            content = ~((Y['c'] == C.index('none')) | (Y['c'] == C.index('unread')))
            if content.any():
                loss = loss + Fn.cross_entropy(ls[content].reshape(-1, ls.shape[-1]), Y['s'][content].reshape(-1), ignore_index=-100)
            if (Y['t'] >= 0).any():
                loss = loss + Fn.cross_entropy(lt, Y['t'], ignore_index=-100)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            tot += float(loss)
        m, _ = evaluate(net, va, wv, fv, sv, meta)
        score = m['概念準確率'] + m['槽位非無token'] + 0.5 * m['問句目標準確率']
        if log is not None:
            log.append({'ep': ep, 'loss': round(tot, 2), **{k: round(v, 4) if isinstance(v, float) else v for k, v in m.items()}})
        if score > best:
            best, bad = (score, 0)
            best_state = {k: v.detach().clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= 6:
                break
    net.load_state_dict(best_state)
    return net

def v1_on(ev_v2, meta2):
    d1 = json.loads((HERE / '資料.json').read_text(encoding='utf-8'))
    p1 = d1['題']
    seen1 = {p['id'] for p in p1 if p['切'] != '驗收'}
    fv1, sv1 = N1.build_feat_vocabs(p1)
    ck = torch.load(WOUT / '權重_階5.pt', map_location=DEV)
    wv = N1.Vocab([])
    wv.itos = ck['wv']
    wv.stoi = {s: i for i, s in enumerate(wv.itos)}
    wv.vocabset = N1.stage_vocab(p1)[-1][1]
    net = N1.Net(len(wv), fv1, len(sv1), len(d1['meta']['概念']), len(d1['meta']['槽'])).to(DEV)
    net.load_state_dict(ck['state'])
    exs = [e for e in ev_v2 if e[0]['id'] not in seen1]
    meta = {**meta2, 'v1概念': d1['meta']['概念']}
    m, _ = evaluate(net, exs, wv, fv1, sv1, meta, v1=True)
    return (m, {e[0]['id'] for e in exs})

def main():
    random.seed(1126)
    torch.manual_seed(1126)
    meta, probs = load()
    stages = N1.stage_vocab(probs)
    fv, sv = N1.build_feat_vocabs(probs)
    tr, va, ev = (N1.examples(probs, '訓練'), N1.examples(probs, '調參'), N1.examples(probs, '驗收'))
    WOUT.mkdir(parents=True, exist_ok=True)
    rep = {'樣本': {'訓練': len(tr), '調參': len(va), '驗收': len(ev)}, '階段': []}
    net, wv_prev, t0 = (None, None, time.time())
    for si, (name, vs) in enumerate(stages):
        wv = N1.make_wv(probs, vs)
        if net is None:
            net = Net2(len(wv), fv, len(sv), len(meta['概念']), len(meta['槽']), len(meta['目標'])).to(DEV)
        else:
            N1.grow_embedding(net, wv_prev, wv)
        log = []
        net = train_stage(net, list(tr), va, wv, fv, sv, meta, epochs=40 if si == 0 else 25, log=log)
        m_ev, preds = evaluate(net, ev, wv, fv, sv, meta, keep=True)
        nparam = sum((p.numel() for p in net.parameters()))
        rep['階段'].append({'階': name, '詞表詞數': len(vs), '網路詞向量數': len(wv), '參數': nparam, '驗收': m_ev, '訓練輪數': len(log), '累計秒': round(time.time() - t0, 1)})
        print(name, nparam, {k: round(v, 3) for k, v in m_ev.items() if isinstance(v, float)}, flush=True)
        torch.save({'state': net.state_dict(), 'wv': wv.itos, '階': si + 1}, WOUT / f'v2_階{si + 1}.pt')
        wv_prev = wv
    (HERE / '預測v2_驗收.json').write_text(json.dumps(preds, ensure_ascii=False), encoding='utf-8')
    m1, ids = v1_on(ev, meta)
    ev_same = [e for e in ev if e[0]['id'] in ids]
    m2, _ = evaluate(net, ev_same, wv, fv, sv, meta)
    rep['同批比較（v2 驗收中 v1 沒看過的題）'] = {'題數': len(ids), 'v1階5': m1, 'v2階5': m2}
    print('同批 v1', {k: round(v, 3) for k, v in m1.items() if isinstance(v, float)})
    print('同批 v2', {k: round(v, 3) for k, v in m2.items() if isinstance(v, float)})
    rep['GPU最大MB'] = round(torch.cuda.max_memory_allocated() / 2 ** 20) if DEV == 'cuda' else 0
    (HERE / '階段成績v2.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
