# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import math
import random
import time
from collections import Counter
from pathlib import Path
import torch
import torch.nn as nn
import 共用 as C
WDIR = Path('__internal__/網路讀題')
TOKF = C.HERE / 'bpe.json'
SLOT = False
MAXI, MAXO = (160, 160)
PAD, BOS, EOS = (0, 1, 2)
DEV = 'cpu'

def 資料():
    real = json.loads((C.HERE / '真題配對.json').read_text(encoding='utf-8'))['配對']
    gen = json.loads((C.HERE / '產題.json').read_text(encoding='utf-8'))['題']
    gp = []
    for t in gen:
        for n in range(1, len(t['句']) + 1):
            ls = t['行'].get(str(n), [])
            gp.append({'pid': t['id'], 'n': n, '切': t['切'], 'in': C.輸入(t['句'], n), 'out': ' ; '.join(ls) if ls else 'skip'})
    return (real, gen, gp)

def tokenizer(texts):
    from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers
    f = C.HERE / 'bpe_槽.json' if SLOT else TOKF
    if f.exists():
        return Tokenizer.from_file(str(f))
    tk = Tokenizer(models.BPE())
    tk.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tk.decoder = decoders.ByteLevel()
    tr = trainers.BpeTrainer(vocab_size=3000, special_tokens=['<pad>', '<s>', '</s>'] + (C.SLOTS if SLOT else []), initial_alphabet=pre_tokenizers.ByteLevel.alphabet())
    tk.train_from_iterator(texts, tr)
    tk.save(str(f))
    return tk

class Net(nn.Module):

    def __init__(self, V, d=256, h=4, L=3, ff=768, drop=0.1):
        super().__init__()
        self.emb = nn.Embedding(V, d, padding_idx=PAD)
        self.pos = nn.Embedding(512, d)
        self.tf = nn.Transformer(d, h, L, L, ff, drop, batch_first=True, norm_first=True)
        self.out = nn.Linear(d, V)
        self.d = d

    def _e(self, x):
        p = torch.arange(x.size(1), device=x.device)
        return self.emb(x) * math.sqrt(self.d) + self.pos(p)[None]

    def encode(self, src):
        m = src == PAD
        return (self.tf.encoder(self._e(src), src_key_padding_mask=m), m)

    def decode(self, mem, m, tgt):
        T = tgt.size(1)
        cm = torch.triu(torch.full((T, T), float('-inf'), device=tgt.device), 1)
        y = self.tf.decoder(self._e(tgt), mem, tgt_mask=cm, tgt_key_padding_mask=tgt == PAD, memory_key_padding_mask=m)
        return self.out(y)

    def forward(self, src, tgt):
        mem, m = self.encode(src)
        return self.decode(mem, m, tgt)

    @torch.no_grad()
    def greedy(self, src, maxlen=MAXO):
        mem, m = self.encode(src)
        B = src.size(0)
        y = torch.full((B, 1), BOS, dtype=torch.long, device=src.device)
        done = torch.zeros(B, dtype=torch.bool, device=src.device)
        for _ in range(maxlen):
            nxt = self.decode(mem, m, y)[:, -1].argmax(-1)
            nxt[done] = PAD
            y = torch.cat([y, nxt[:, None]], 1)
            done |= nxt == EOS
            if done.all():
                break
        return y[:, 1:]

def enc(tk, s, n):
    return tk.encode(s).ids[:n]

def pad(xs):
    L = max((len(x) for x in xs))
    return torch.tensor([x + [PAD] * (L - len(x)) for x in xs], dtype=torch.long, device=DEV)

def batches(items, bs, shuffle):
    idx = list(range(len(items)))
    if shuffle:
        random.shuffle(idx)
    else:
        idx.sort(key=lambda i: len(items[i][0]))
    for i in range(0, len(idx), bs):
        yield [items[j] for j in idx[i:i + bs]]

def decode_all(net, tk, ins, bs=64):
    net.eval()
    maps = [None] * len(ins)
    if SLOT:
        d = [C.去詞(s) for s in ins]
        ins = [t[0] for t in d]
        maps = [t[2] for t in d]
    xs = [(enc(tk, s, MAXI), k) for k, s in enumerate(ins)]
    out = [None] * len(ins)
    for b in batches(xs, bs, False):
        y = net.greedy(pad([x for x, _ in b]))
        for (x, k), row in zip(b, y.tolist()):
            ids = []
            for t in row:
                if t in (EOS, PAD):
                    break
                ids.append(t)
            out[k] = tk.decode(ids, skip_special_tokens=False).strip()
            if SLOT:
                out[k] = C.還原(out[k], maps[k])
    return out

def gpu溫度():
    import subprocess
    try:
        return int(subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True, timeout=10).stdout.strip().splitlines()[0])
    except Exception:
        return None

def 降溫():
    if DEV != 'cuda':
        return 0
    t = gpu溫度()
    if t is None or t <= 85:
        return 0
    s = time.time()
    print(f'GPU {t} 度 暫停降溫', flush=True)
    while (gpu溫度() or 0) >= 75:
        time.sleep(10)
    print(f'降溫完 {time.time() - s:.0f}s', flush=True)
    return time.time() - s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--組', choices=['真', '產', '混'], required=True)
    ap.add_argument('--分鐘', type=float, default=12)
    ap.add_argument('--epochs', type=int, default=200)
    ap.add_argument('--bs', type=int, default=32)
    ap.add_argument('--執行緒', type=int, default=8)
    ap.add_argument('--產題test', type=int, default=150)
    ap.add_argument('--槽位', action='store_true')
    ap.add_argument('--裝置', default='auto', help='auto／cpu／cuda（CPU 實測太慢：60 秒不到 1 輪，改用 GTX 1650）')
    a = ap.parse_args()
    global DEV
    DEV = ('cuda' if torch.cuda.is_available() else 'cpu') if a.裝置 == 'auto' else a.裝置
    torch.set_num_threads(a.執行緒)
    random.seed(354)
    torch.manual_seed(354)
    t0 = time.time()
    global SLOT
    SLOT = a.槽位
    real, gen, gp = 資料()
    tag = '槽' if SLOT else ''
    if SLOT:

        def dl(p):
            a_, b_, _ = C.去詞(p['in'], p['out'])
            return dict(p, din=a_, dout=b_)
        real = [dl(p) for p in real]
        gp = [dl(p) for p in gp]
    I = 'din' if SLOT else 'in'
    O = 'dout' if SLOT else 'out'
    tk = tokenizer([p[I] for p in real + gp if p['切'] == 'train'] + [p[O] for p in real + gp if p['切'] == 'train'])
    V = tk.get_vocab_size()
    tr = {'真': [p for p in real if p['切'] == 'train'], '產': [p for p in gp if p['切'] == 'train']}
    tr['混'] = tr['真'] + tr['產']
    train = [(enc(tk, p[I], MAXI), [BOS] + enc(tk, p[O], MAXO - 2) + [EOS]) for p in tr[a.組]]
    vr = [p for p in real if p['切'] == 'val']
    vg = [p for p in gp if p['切'] == 'val'][:300]
    net = Net(V).to(DEV)
    nparam = sum((p.numel() for p in net.parameters()))
    opt = torch.optim.AdamW(net.parameters(), lr=0.0005, weight_decay=0.01)
    lossf = nn.CrossEntropyLoss(ignore_index=PAD, label_smoothing=0.05)
    print(f'裝置 {DEV} 組 {a.組} 訓練對 {len(train)} 詞表 {V} 參數 {nparam} {time.time() - t0:.0f}s', flush=True)
    step, log, best = (0, [], (-1, None))
    deadline = t0 + a.分鐘 * 60
    warm = 400
    for ep in range(a.epochs):
        net.train()
        tot, nb = (0.0, 0)
        for b in batches(train, a.bs, True):
            src = pad([x for x, _ in b])
            tgt = pad([y for _, y in b])
            for g in opt.param_groups:
                g['lr'] = 0.0005 * min(1, (step + 1) / warm)
            logits = net(src, tgt[:, :-1])
            loss = lossf(logits.reshape(-1, V), tgt[:, 1:].reshape(-1))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            step += 1
            tot += loss.item()
            nb += 1
            if time.time() > deadline:
                break
        deadline += 降溫()
        o = decode_all(net, tk, [p['in'] for p in vr[:200]])
        em_r = sum((x == p['out'] for x, p in zip(o, vr[:200]))) / 200
        o2 = decode_all(net, tk, [p['in'] for p in vg[:100]])
        em_g = sum((x == p['out'] for x, p in zip(o2, vg[:100]))) / 100
        em = em_r + em_g
        log.append({'ep': ep + 1, 'loss': round(tot / max(1, nb), 4), 'val真前200一致': round(em_r, 4), 'val產前100一致': round(em_g, 4), '秒': round(time.time() - t0)})
        print(log[-1], flush=True)
        if em > best[0]:
            best = (em, {k: v.clone() for k, v in net.state_dict().items()})
        if time.time() > deadline:
            break
    net.load_state_dict(best[1])
    WDIR.mkdir(parents=True, exist_ok=True)
    torch.save(net.state_dict(), WDIR / f'網路讀題_{a.組}{tag}.pt')

    def em(ps):
        o = decode_all(net, tk, [p['in'] for p in ps])
        ok = sum((x == p['out'] for x, p in zip(o, ps)))
        nonskip = [(x, p) for x, p in zip(o, ps) if p['out'] != 'skip']
        return {'句': len(ps), '完全一致': ok, '率': round(ok / max(1, len(ps)), 4), '非skip句率': round(sum((x == p['out'] for x, p in nonskip)) / max(1, len(nonskip)), 4)}
    m_vr = em(vr)
    m_vg = em(vg)
    rt = json.loads((C.HERE / '真題配對.json').read_text(encoding='utf-8'))['題']
    ext = json.loads((C.HERE / '外部167.json').read_text(encoding='utf-8'))
    gt = [t for t in gen if t['切'] == 'test'][:a.產題test]
    sets = {'真題test切': [(pid, d['句']) for pid, d in rt.items() if d['切'] == 'test'], '外部167': [(k, v['句']) for k, v in ext.items()], '產題test': [(t['id'], t['句']) for t in gt]}
    讀 = {}
    for name, probs in sets.items():
        ins, where = ([], [])
        for key, sents in probs:
            for n in range(1, len(sents) + 1):
                ins.append(C.輸入(sents, n))
                where.append((key, n))
        outs = decode_all(net, tk, ins)
        讀[name] = {}
        for (key, n), o in zip(where, outs):
            讀[name].setdefault(key, []).append([n, o])
        print(f'解碼 {name} {len(ins)} 句 {time.time() - t0:.0f}s', flush=True)
    doc = {'作者': C.WHO, '組': a.組 + tag, '裝置': DEV, '訓練對': len(train), '參數': nparam, '詞表': V, '步': step, '秒': round(time.time() - t0), '選的epoch': max(log, key=lambda r: r['val真前200一致'] + r.get('val產前100一致', 0))['ep'], 'log': log, 'val真題逐句': m_vr, 'val產題逐句': m_vg, '讀': 讀}
    (C.HERE / f'讀法_{a.組}{tag}.json').write_text(json.dumps(doc, ensure_ascii=False, indent=0), encoding='utf-8')
    print(json.dumps({k: doc[k] for k in ('組', '訓練對', '參數', '步', '秒', '選的epoch', 'val真題逐句', 'val產題逐句')}, ensure_ascii=False))
if __name__ == '__main__':
    main()
