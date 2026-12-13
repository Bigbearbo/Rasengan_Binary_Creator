# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import math
import random
import sys
import time
from pathlib import Path
import torch
import torch.nn as nn
import torch.nn.functional as Fn
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
WOUT = Path('__internal__/小網路讀題')
FEATS = ['詞性', '形', '數', '時態', '極性', '詞類', 'dep']
SMOKE = '--smoke' in sys.argv
DEV = 'cpu' if SMOKE else 'cuda' if torch.cuda.is_available() else 'cpu'

def load():
    d = json.loads((HERE / '資料.json').read_text(encoding='utf-8'))
    return (d['meta'], d['題'])

def stage_vocab(probs):
    kb = json.loads((MOD / '知識庫' / '基礎詞.json').read_text(encoding='utf-8'))['詞']
    fw = json.loads((MOD / '詞分類' / '句首功能詞.json').read_text(encoding='utf-8'))['詞']
    mt = json.loads((MOD / '語形' / '語形表.json').read_text(encoding='utf-8'))['功能詞']
    s1 = {w for w, v in kb.items() if v.get('核心')} | set(fw) | set(mt)
    lv = {w: v.get('等級') for w, v in kb.items()}
    s2 = s1 | {w for w, l in lv.items() if l in (1, 2)}
    s3 = s2 | {w for w, l in lv.items() if l in (3, 4)}
    s4 = s3 | set(kb)
    cnt = {}
    for p in probs:
        if p['切'] != '訓練':
            continue
        for r in p['列']:
            for t in r['tok']:
                cnt[t['原形']] = cnt.get(t['原形'], 0) + 1
    s5 = s4 | {w for w, c in cnt.items() if c >= 2}
    return [('1 核心＋功能詞', s1), ('2 ＋大考1～2級', s2), ('3 ＋大考3～4級', s3), ('4 ＋大考5～6級', s4), ('5 ＋訓練句常見詞', s5)]
SLOTTYPE = lambda s: (s or '').strip('〈〉').rstrip('0123456789') if s else ''

def word_key(t, vocab):
    st = SLOTTYPE(t['槽'])
    if st in ('人', '數', '物'):
        return f'〈{st}〉'
    if t['原形'] in vocab:
        return t['原形']
    if st == '單位':
        return '〈單位〉'
    return f"〈不認得·{t['詞性']}〉"

def slot_idx(t):
    s = t['槽'] or ''
    st = SLOTTYPE(s)
    if st in ('人', '物'):
        try:
            i = int(s.strip('〈〉')[1:])
        except ValueError:
            i = 0
        return f'{st}{min(i, 9)}'
    return st or '-'

class Vocab:

    def __init__(self, items, base=('<pad>', '<unk>')):
        self.itos = list(base) + sorted(set(items) - set(base))
        self.stoi = {s: i for i, s in enumerate(self.itos)}

    def __call__(self, s):
        return self.stoi.get(s, 1)

    def __len__(self):
        return len(self.itos)

def build_feat_vocabs(probs):
    vals = {f: set() for f in FEATS}
    slots = set()
    for p in probs:
        for r in p['列']:
            for t in r['tok']:
                for f in FEATS:
                    vals[f].add(str(t[f]))
                slots.add(slot_idx(t))
    return ({f: Vocab(v) for f, v in vals.items()}, Vocab(slots))

def examples(probs, split):
    out = []
    for p in probs:
        if p['切'] != split:
            continue
        rows = {r['n']: r for r in p['列']}
        for s in p['樣本']:
            out.append((p, rows[s['n']], s))
    return out

def encode(ex, wv, fv, sv, meta):
    C = meta['概念']
    S = meta['槽']
    p, row, s = ex
    toks = row['tok']
    x = {'w': [wv(word_key(t, wv.vocabset)) for t in toks], 'slot': [sv(slot_idx(t)) for t in toks], 'inc': [2 if t['子句'] == s['k'] else 1 for t in toks], 'isq': [2 if t['問'] else 1 for t in toks]}
    for f in FEATS:
        x[f] = [fv[f](str(t[f])) for t in toks]
    y = {'c': C.index(s['概念']), 's': [S.index(l) for l in s['槽']], 'sign': s['符號'], 'mask': [1 if t['子句'] == s['k'] else 0 for t in toks]}
    return (x, y)

def batchify(items):
    L = max((len(x['w']) for x, _ in items))
    B = {}
    for k in items[0][0]:
        B[k] = torch.tensor([x[k] + [0] * (L - len(x[k])) for x, _ in items], device=DEV)
    pad = torch.tensor([[1] * len(x['w']) + [0] * (L - len(x['w'])) for x, _ in items], device=DEV).bool()
    Y = {'c': torch.tensor([y['c'] for _, y in items], device=DEV), 'sign': torch.tensor([y['sign'] for _, y in items], device=DEV), 's': torch.tensor([y['s'] + [-100] * (L - len(y['s'])) for _, y in items], device=DEV), 'mask': torch.tensor([y['mask'] + [0] * (L - len(y['mask'])) for _, y in items], device=DEV).bool()}
    return (B, pad, Y)

class Net(nn.Module):

    def __init__(self, nw, fv, nslot, nc, ns, d=128, L=3, H=4, maxlen=128):
        super().__init__()
        self.emb = nn.ModuleDict({'w': nn.Embedding(nw, d), 'slot': nn.Embedding(nslot, d), 'inc': nn.Embedding(3, d), 'isq': nn.Embedding(3, d)})
        for f, v in fv.items():
            self.emb[f] = nn.Embedding(len(v), d)
        self.pos = nn.Embedding(maxlen, d)
        layer = nn.TransformerEncoderLayer(d, H, 2 * d, dropout=0.1, batch_first=True)
        self.enc = nn.TransformerEncoder(layer, L)
        self.q = nn.Parameter(torch.randn(d) / math.sqrt(d))
        self.att = nn.Linear(d, d)
        self.hc = nn.Linear(d, nc)
        self.hsign = nn.Linear(d, 2)
        self.hs = nn.Linear(d, ns)
        self.drop_feat = set()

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
        return (self.hc(pooled), self.hsign(pooled), self.hs(z), a)

def evaluate(net, exs, wv, fv, sv, meta, keep=False):
    net.eval()
    C, S = (meta['概念'], meta['槽'])
    res = {'n': 0, 'c': 0, 'n_content': 0, 'c_content': 0, 'tok': 0, 'tok_ok': 0, 'nz': 0, 'nz_ok': 0, 'cl': 0, 'cl_ok': 0}
    preds = []
    with torch.no_grad():
        for i in range(0, len(exs), 128):
            chunk = exs[i:i + 128]
            items = [encode(e, wv, fv, sv, meta) for e in chunk]
            B, pad, Y = batchify(items)
            lc, lsg, ls, a = net(B, pad)
            pc = torch.softmax(lc, -1)
            ps = ls.argmax(-1)
            for j, (p, row, s) in enumerate(chunk):
                n = len(row['tok'])
                ci = int(pc[j].argmax())
                gold_c = s['概念']
                res['n'] += 1
                res['c'] += C[ci] == gold_c
                slots_pred = [S[int(ps[j, t])] for t in range(n)]
                if gold_c not in ('none', 'unread'):
                    res['n_content'] += 1
                    res['c_content'] += C[ci] == gold_c
                    ok_all = True
                    for t in range(n):
                        g, q_ = (s['槽'][t], slots_pred[t])
                        res['tok'] += 1
                        res['tok_ok'] += g == q_
                        if g != '無' or q_ != '無':
                            res['nz'] += 1
                            res['nz_ok'] += g == q_
                        ok_all &= g == q_
                    if not s['巢狀']:
                        res['cl'] += 1
                        res['cl_ok'] += ok_all
                if keep:
                    top = torch.topk(pc[j], 3)
                    preds.append({'id': p['id'], 'n': s['n'], 'k': s['k'], '概念': C[ci], '信心': round(float(top.values[0]), 4), '前三': {C[int(k)]: round(float(v), 4) for v, k in zip(top.values, top.indices)}, '機率': [round(float(v), 4) for v in pc[j]], '符號': int(lsg[j].argmax()), '槽': slots_pred, '注意力': [round(float(a[j, t]), 3) for t in range(n)], '金概念': gold_c, '金槽': s['槽']})
    out = {'概念準確率': res['c'] / max(1, res['n']), '概念準確率_有內容子句': res['c_content'] / max(1, res['n_content']), '槽位逐token': res['tok_ok'] / max(1, res['tok']), '槽位非無token': res['nz_ok'] / max(1, res['nz']), '槽位整句全對': res['cl_ok'] / max(1, res['cl']), '子句數': res['n'], '有內容子句': res['n_content'], '整句評分子句': res['cl']}
    return (out, preds)

def train_stage(net, tr, va, wv, fv, sv, meta, epochs, lr=0.001, log=None):
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=0.01)
    best, best_state, bad = (-1, None, 0)
    C = meta['概念']
    w_none = torch.ones(len(C), device=DEV)
    for ep in range(epochs):
        net.train()
        random.shuffle(tr)
        tot = 0
        for i in range(0, len(tr), 32):
            items = [encode(e, wv, fv, sv, meta) for e in tr[i:i + 32]]
            B, pad, Y = batchify(items)
            lc, lsg, ls, _ = net(B, pad)
            loss = Fn.cross_entropy(lc, Y['c'], weight=w_none)
            is_change = Y['c'] == C.index('change')
            if is_change.any():
                loss = loss + 0.5 * Fn.cross_entropy(lsg[is_change], Y['sign'][is_change])
            content = ~((Y['c'] == C.index('none')) | (Y['c'] == C.index('unread')))
            if content.any():
                ys = Y['s'][content]
                loss = loss + Fn.cross_entropy(ls[content].reshape(-1, ls.shape[-1]), ys.reshape(-1), ignore_index=-100)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            tot += float(loss)
        m, _ = evaluate(net, va, wv, fv, sv, meta)
        score = m['概念準確率'] + m['槽位非無token']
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

def grow_embedding(net, old_wv, new_wv):
    old = net.emb['w'].weight.data
    d = old.shape[1]
    W = torch.empty(len(new_wv), d, device=old.device)
    nn.init.normal_(W, std=0.02)
    for i, s in enumerate(new_wv.itos):
        if s in old_wv.stoi:
            W[i] = old[old_wv.stoi[s]]
        else:
            pos = new_wv.pos_of.get(s, 'X')
            u = f'〈不認得·{pos}〉'
            W[i] = old[old_wv.stoi[u]] if u in old_wv.stoi else old[1]
    net.emb['w'] = nn.Embedding.from_pretrained(W, freeze=False)

def make_wv(probs, vocabset):
    keys, pos_of = (set(), {})
    for p in probs:
        for r in p['列']:
            for t in r['tok']:
                k = word_key(t, vocabset)
                keys.add(k)
                pos_of.setdefault(t['原形'], t['詞性'])
                keys.add(f"〈不認得·{t['詞性']}〉")
    keys |= {'〈人〉', '〈物〉', '〈數〉', '〈單位〉'}
    wv = Vocab(keys)
    wv.vocabset = vocabset
    wv.pos_of = pos_of
    return wv

def ablation(net, ev, wv, fv, sv, meta):
    base, _ = evaluate(net, ev, wv, fv, sv, meta)
    out = {}
    for k in list(net.emb.keys()):
        net.drop_feat = {k}
        m, _ = evaluate(net, ev, wv, fv, sv, meta)
        out[k] = {'概念降': round(base['概念準確率'] - m['概念準確率'], 4), '槽位降': round(base['槽位非無token'] - m['槽位非無token'], 4)}
    net.drop_feat = set()
    return out

def main():
    random.seed(1126)
    torch.manual_seed(1126)
    meta, probs = load()
    stages = stage_vocab(probs)
    fv, sv = build_feat_vocabs(probs)
    tr, va, ev = (examples(probs, '訓練'), examples(probs, '調參'), examples(probs, '驗收'))
    if SMOKE:
        tr, va, ev = (tr[:200], va[:60], ev[:60])
    WOUT.mkdir(parents=True, exist_ok=True)
    report = {'樣本': {'訓練': len(tr), '調參': len(va), '驗收': len(ev)}, '階段': []}
    net, wv_prev = (None, None)
    t0 = time.time()
    for si, (name, vs) in enumerate(stages):
        wv = make_wv(probs, vs)
        if net is None:
            net = Net(len(wv), fv, len(sv), len(meta['概念']), len(meta['槽'])).to(DEV)
        else:
            grow_embedding(net, wv_prev, wv)
        log = []
        net = train_stage(net, list(tr), va, wv, fv, sv, meta, epochs=1 if SMOKE else 40 if si == 0 else 25, log=log)
        m_ev, preds = evaluate(net, ev, wv, fv, sv, meta, keep=True)
        m_va, preds_va = evaluate(net, va, wv, fv, sv, meta, keep=True)
        known = sum((1 for p, row, s in ev for t in row['tok'] if not SLOTTYPE(t['槽']) and t['原形'] in vs))
        allw = sum((1 for p, row, s in ev for t in row['tok'] if not SLOTTYPE(t['槽'])))
        nparam = sum((p.numel() for p in net.parameters()))
        rec = {'階': name, '詞表詞數': len(vs), '網路詞向量數': len(wv), '參數': nparam, '驗收句非槽位詞認得比例': round(known / max(1, allw), 4), '驗收': m_ev, '調參': m_va, '訓練紀錄': log, '累計秒': round(time.time() - t0, 1)}
        print(name, len(vs), nparam, {k: round(v, 3) for k, v in m_ev.items() if isinstance(v, float)}, flush=True)
        report['階段'].append(rec)
        (HERE / f'預測_階{si + 1}.json').write_text(json.dumps({'驗收': preds, '調參': preds_va}, ensure_ascii=False), encoding='utf-8')
        torch.save({'state': net.state_dict(), 'wv': wv.itos}, WOUT / f'權重_階{si + 1}.pt')
        wv_prev = wv
    report['特徵重要度_最後一階'] = ablation(net, ev, wv, fv, sv, meta)
    torch.manual_seed(1126)
    wv = make_wv(probs, stages[-1][1])
    net2 = Net(len(wv), fv, len(sv), len(meta['概念']), len(meta['槽'])).to(DEV)
    log = []
    net2 = train_stage(net2, list(tr), va, wv, fv, sv, meta, epochs=1 if SMOKE else 40, log=log)
    m_ev, preds = evaluate(net2, ev, wv, fv, sv, meta, keep=True)
    report['對照_全詞表從頭訓'] = {'驗收': m_ev, '訓練輪數': len(log)}
    print('從頭訓', {k: round(v, 3) for k, v in m_ev.items() if isinstance(v, float)})
    report['GPU最大MB'] = round(torch.cuda.max_memory_allocated() / 2 ** 20) if DEV == 'cuda' else 0
    (HERE / '階段成績.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
