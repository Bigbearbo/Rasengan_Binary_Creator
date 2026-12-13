# -*- coding: utf-8 -*-
import argparse
import json
import math
import random
import re
import sys
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/團隊系統')
import 槽位 as S
ap = argparse.ArgumentParser()
ap.add_argument('--n', default='500')
ap.add_argument('--輪', type=int, default=60)
ap.add_argument('--臂', default='A,B,C,Cp,D')
ap.add_argument('--訓練索引', type=int, default=8)
ap.add_argument('--執行緒', type=int, default=4)
ap.add_argument('--seed', type=int, default=354)
ap.add_argument('--who', default='讀題器v10')
ap.add_argument('--出', default=str(HERE / '小樣本輸出'))
args, _rest = ap.parse_known_args()
args.n = 10 ** 9 if args.n in ('全池', 'all') else int(args.n)
指標臂 = ('B', 'E', 'E提示')
螺旋臂 = ('C', 'E', 'E提示')
E臂 = ('E', 'E提示')
from 排程守門 import 守門
守門(args.who, f'#354 v10 小樣本四臂 CPU n={args.n}', mb=900, 分=40, 重=False)
import torch
import torch.nn as nn
import torch.nn.functional as F
torch.set_num_threads(args.執行緒)
torch.manual_seed(args.seed)
random.seed(args.seed)
OUT = Path(args.出)
OUT.mkdir(exist_ok=True)
D = 128
池, 評, 全, n池 = S.取資料(seed=args.seed, n_train=10 ** 9)
表 = S.載碼表()
for r in 池 + 評:
    r['inp'] = S.輸入(r['prompt'])

def 類最多(inp):
    from collections import Counter
    c = Counter((k[0] for k in inp['表']))
    return max(c.values()) if c else 0
訓 = [r for r in 池 if 類最多(r['inp']) <= 7 and (not r['inp']['不夠'])][:args.n]
訓練外 = sum((1 for r in 池 if 類最多(r['inp']) > 7 or r['inp']['不夠']))
實際索引 = {'訓練': set(), '未見': set(), '升階高位': set()}
print(f'train {len(訓)}（池 {n池}，每類 >7 代號另記 {訓練外}）eval {len(評)}', flush=True)
詞表 = {'<pad>': 0, '<unk>': 1, '<P>': 2, '<O>': 3, '<N>': 4}
for k in 'PON':
    for i in range(1, 32):
        詞表[f'<{k}{i}>'] = len(詞表)
for r in 訓:
    for w in r['inp']['low']:
        詞表.setdefault(w, len(詞表))
桶 = 2048
索引位 = 4

def 子詞(w):
    w2 = f'^{w}$'
    return [hash(('p', w2[:4])) % 桶, hash(('s', w2[-4:])) % 桶, hash(('s2', w2[-3:])) % 桶, hash(('sh', re.sub('[a-z]+', 'a', re.sub('\\d+', '0', w)))) % 桶]

class 不夠(Exception):
    pass

def 階上限():
    return 2 ** 索引位 - 1

def 碼位(c, 截斷=False):
    if not c:
        return [0] * (2 + 索引位)
    k = {'P': (0, 1), 'O': (1, 0), 'N': (1, 1)}[c[0]]
    n = int(re.sub('\\D', '', c))
    if n > 階上限() and (not 截斷):
        raise 不夠(c)
    i = n - 1
    return list(k) + [i >> b & 1 for b in range(索引位 - 1, -1, -1)]

def 輸入張量(inp, 臂, 重排=None):
    ids, sub, seg, cb = ([], [], [], [])
    for w, c, g in zip(inp['low'], inp['碼'], inp['段']):
        c2 = (重排.get(c, c) if 重排 else c) if c else c
        if 臂 in ('C', 'D', 'E', 'E提示') and c:
            ids.append(詞表['<' + c[0] + '>'])
            sub.append([0, 0, 0, 0])
            cb.append(碼位(c2))
        elif 臂 == 'Cp' and c:
            ids.append(詞表[f'<{c2}>'])
            sub.append([0, 0, 0, 0])
            cb.append([0] * (2 + 索引位))
        else:
            ids.append(詞表.get(w, 1))
            sub.append(子詞(w))
            cb.append([0] * (2 + 索引位))
        seg.append(g)
    return (ids, sub, seg, cb)

class 編碼器(nn.Module):

    def __init__(s):
        super().__init__()
        s.w = nn.Embedding(len(詞表) + 8, D)
        s.sub = nn.Embedding(桶, D)
        s.seg = nn.Embedding(2, D)
        s.pos = nn.Embedding(S.最長輸入 + 8, D)
        s.cb = nn.Linear(2 + 索引位, D)
        s.hv = nn.Embedding(3, D, padding_idx=0)
        s.hr = nn.Embedding(3, D, padding_idx=0)
        s.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(D, 4, 256, 0.1, batch_first=True), 2)

    def forward(s, ids, sub, seg, cb, pad, hint=None):
        L = ids.shape[1]
        x = s.w(ids) + s.sub(sub).sum(2) + s.seg(seg) + s.pos(torch.arange(L))[None] + s.cb(cb)
        if hint is not None:
            x = x + s.hv(hint[..., 0]) + s.hr(hint[..., 1])
        return s.enc(x, src_key_padding_mask=pad)

def 批輸入(rows, 臂, 重排們=None):
    T = [輸入張量(r['inp'], 臂, 重排們[i] if 重排們 else None) for i, r in enumerate(rows)]
    L = max((len(t[0]) for t in T))
    ids = torch.zeros(len(T), L, dtype=torch.long)
    sub = torch.zeros(len(T), L, 4, dtype=torch.long)
    seg = torch.zeros(len(T), L, dtype=torch.long)
    cb = torch.zeros(len(T), L, 2 + 索引位)
    pad = torch.ones(len(T), L, dtype=torch.bool)
    hint = torch.zeros(len(T), L, 2, dtype=torch.long)
    for i, (a, b, c, d) in enumerate(T):
        n = len(a)
        ids[i, :n] = torch.tensor(a)
        sub[i, :n] = torch.tensor(b)
        seg[i, :n] = torch.tensor(c)
        cb[i, :n] = torch.tensor(d, dtype=torch.float)
        pad[i, :n] = False
        if 臂 == 'E提示':
            hint[i, :n] = torch.tensor(S.提示(rows[i]['inp']))
    return (ids, sub, seg, cb, pad, hint)

def 因果(n):
    return torch.triu(torch.ones(n, n, dtype=torch.bool), 1)

def 卡切(lines):
    t = []
    for l in lines:
        t += re.findall("\\d+(?:\\.\\d+)?(?:/\\d+)?|[a-z]+(?:'[a-z]+)?|[^\\sa-z\\d]", l.lower()) + ['<nl>']
    return t + ['<eos>']

def 卡合(toks):
    lines, cur = ([], [])
    for t in toks:
        if t in ('<eos>',):
            break
        if t == '<nl>':
            lines.append(cur)
            cur = []
        else:
            cur.append(t)
    out = []
    for c in lines:
        s = ' '.join(c)
        s = re.sub('\\s*\\(\\s*', '(', s)
        s = re.sub('\\s*\\)', ')', s)
        s = re.sub('\\s*,\\s*', ', ', s)
        s = re.sub('\\s*/\\s*', '/', s)
        s = re.sub("\\s*'\\s*", "'", s)
        s = re.sub('\\s*\\.\\s*(?=\\d)', '.', s)
        out.append(s)
    return out

class 臂A(nn.Module):

    def __init__(s, 出表):
        super().__init__()
        s.出表 = 出表
        s.enc = 編碼器()
        s.emb = nn.Embedding(len(出表), D)
        s.pos = nn.Embedding(128, D)
        s.dec = nn.TransformerDecoder(nn.TransformerDecoderLayer(D, 4, 256, 0.1, batch_first=True), 2)
        s.out = nn.Linear(D, len(出表))

    def 解碼(s, mem, pad, y):
        n = y.shape[1]
        h = s.dec(s.emb(y) + s.pos(torch.arange(n))[None], mem, tgt_mask=因果(n), memory_key_padding_mask=pad)
        return s.out(h)

def 訓A(訓):
    出表 = {'<pad>': 0, '<bos>': 1, '<unk>': 2}
    for r in 訓:
        for t in 卡切(r['gold']):
            出表.setdefault(t, len(出表))
    m = 臂A(出表)
    seqs = [[1] + [出表.get(t, 2) for t in 卡切(r['gold'])][:120] for r in 訓]

    def 步(idx):
        rows = [訓[i] for i in idx]
        mem_in = 批輸入(rows, 'A')
        L = max((len(seqs[i]) for i in idx))
        y = torch.zeros(len(idx), L, dtype=torch.long)
        for k, i in enumerate(idx):
            y[k, :len(seqs[i])] = torch.tensor(seqs[i])
        mem = m.enc(*mem_in)
        lo = m.解碼(mem, mem_in[4], y[:, :-1])
        return F.cross_entropy(lo.reshape(-1, lo.shape[-1]), y[:, 1:].reshape(-1), ignore_index=0)
    訓練(m, 步, len(訓))
    return m

def 推A(m, rows):
    inv = {v: k for k, v in m.出表.items()}
    out = []
    m.eval()
    with torch.no_grad():
        for r in rows:
            mi = 批輸入([r], 'A')
            mem = m.enc(*mi)
            y = [1]
            for _ in range(100):
                lo = m.解碼(mem, mi[4], torch.tensor([y]))[0, -1]
                t = int(lo.argmax())
                y.append(t)
                if inv[t] == '<eos>':
                    break
            out.append(卡合([inv[t] for t in y[1:]]))
    return out
頭們 = list(表['頭'])
原們 = list(表['原'])
代號們 = [f'{k}{i}' for k in 'PON' for i in range(1, S.代號上限 + 1)]

def 類別表(臂):
    c = ['句號'] + [('詞', h) for h in 頭們] + [('原', a) for a in 原們] + [('指', '原'), ('指', '單')]
    c += [('數',)] if 臂 in 指標臂 else [('碼', x) for x in 代號們]
    return c

def 類鍵(a):
    if a[0] == '句號':
        return '句號'
    if a[0] == '指':
        return ('指', a[3])
    if a[0] == '數':
        return ('數',)
    return (a[0], a[1])

def 位元(k):
    頁 = [0] * 4
    碼 = 0
    元 = 0
    cb = [0] * (2 + 索引位)
    片 = 0
    if k == '句號':
        頁[0] = 1
        碼 = 表['句號']
    elif k[0] == '詞':
        頁[1] = 1
        碼 = 表['頭'][k[1]]
        元 = int(k[1].split('/')[1])
    elif k[0] == '原':
        頁[2] = 1
        碼 = 表['原'][k[1]]
    elif k[0] == '碼':
        頁[3] = 1
        cb = 碼位(k[1])
    elif k[0] == '數':
        頁[3] = 1
        cb = [1, 1] + [0] * 索引位
    else:
        頁[3] = 1
        片 = int(k[1] == '單')
    return 頁 + [碼 >> b & 1 for b in range(6, -1, -1)] + [元 >> b & 1 for b in (2, 1, 0)] + cb + [片]

def 角位元(角):
    if 角[0] == '行首':
        return [1] + [0] * 13
    碼 = 表['頭'][角[0]]
    元 = int(角[0].split('/')[1])
    k = 角[1]
    return [0] + [碼 >> b & 1 for b in range(6, -1, -1)] + [元 >> b & 1 for b in (2, 1, 0)] + [k >> b & 1 for b in (2, 1, 0)]
角表 = {('行首', 0): 0}
for h in 頭們:
    for k in range(int(h.split('/')[1])):
        角表[h, k] = len(角表)

def 合法(臂, 角, inp, 類):
    m = torch.zeros(len(類), dtype=torch.bool)
    for i, k in enumerate(類):
        if 角[0] == '行首':
            ok = k == '句號' or (k[0] == '詞' and k[1] != 'neg/1') or k == ('原', '未讀')
        elif 角[0].startswith('ask/'):
            ok = k != '句號' and k[0] == '詞' and (not k[1].startswith(('ask/', 'neg/')))
        elif 角[0] == 'neg/1':
            ok = k != '句號' and k[0] in ('數', '碼', '原') and (k[0] != '碼' or (k[1].startswith('N') and k[1] in inp['表']))
        else:
            ok = k != '句號' and (k[0] in ('原', '指', '數', '碼') or k == ('詞', 'neg/1'))
            if k != '句號' and k[0] == '碼':
                ok = k[1] in inp['表']
        m[i] = ok
    return m

class 臂BC(nn.Module):

    def __init__(s, 臂):
        super().__init__()
        s.臂 = 臂
        s.類 = 類別表(臂)
        s.類號 = {k: i for i, k in enumerate(s.類)}
        s.螺 = 臂 in 螺旋臂
        s.enc = 編碼器()
        s.pos = nn.Embedding(128, D)
        s.dec = nn.TransformerDecoder(nn.TransformerDecoderLayer(D, 4, 256, 0.1, batch_first=True), 2)
        if 臂 in E臂:
            s.標 = nn.Linear(D, 行數 * 格數 * 3)
            s.lam = nn.Parameter(torch.ones(2))
        if s.螺:
            s.類位 = torch.tensor([位元(k) + ([int(k == ('數',))] if 臂 in E臂 else []) for k in s.類], dtype=torch.float)
            s.位網 = nn.Sequential(nn.Linear(s.類位.shape[1], D), nn.GELU(), nn.Linear(D, D))
            s.cb = s.enc.cb
            s.角網 = nn.Sequential(nn.Linear(14, D), nn.GELU(), nn.Linear(D, D))
        else:
            s.類emb = nn.Embedding(len(s.類), D)
            s.角emb = nn.Embedding(len(角表), D)
            s.out = nn.Linear(D, len(s.類))
        s.q1 = nn.Linear(D, D)
        s.q2 = nn.Linear(2 * D, D)
        s.bos = nn.Parameter(torch.zeros(D))

    def 類向量(s):
        f = lambda P: s.位網(P) + s.cb(P[:, 14:16 + 索引位])
        n = getattr(s, '舊數', None)
        if n is None:
            return f(s.類位)
        return torch.cat([f(s.類位[:n]), f(s.類位[n:])])

    def 分數(s, h):
        V = s.類向量()
        n = getattr(s, '舊數', None)
        if n is None:
            return h @ V.T
        return torch.cat([h @ V[:n].T, h @ V[n:].T], -1)

    def 步向量(s, mem, prev, pi, pj, 角):
        B, n = prev.shape
        g = lambda p: torch.where((p >= 0)[..., None], torch.gather(mem, 1, p.clamp(min=0)[..., None].expand(-1, -1, D)), 0.0)
        if s.螺:
            V = s.類向量()
            x = torch.where((prev >= 0)[..., None], V[prev.clamp(min=0)], s.bos)
            x = x + s.角網(角)
        else:
            x = torch.where((prev >= 0)[..., None], s.類emb(prev.clamp(min=0)), s.bos)
            x = x + s.角emb(角)
        return x + g(pi) + g(pj) + s.pos(torch.arange(n))[None]

    def forward(s, mem, pad, prev, pi, pj, 角):
        n = prev.shape[1]
        h = s.dec(s.步向量(mem, prev, pi, pj, 角), mem, tgt_mask=因果(n), memory_key_padding_mask=pad)
        if s.螺:
            return (h, s.分數(h))
        return (h, s.out(h))

    def 標p(s, mem):
        B, L, _ = mem.shape
        return s.標(mem).view(B, L, 行數 * 格數, 3).log_softmax(-1)

    def 偏(s, lp, ch):
        B, T = ch.shape
        x = lp.permute(0, 2, 1, 3)[torch.arange(B)[:, None], ch.clamp(min=0)]
        ok = (ch >= 0)[..., None]
        b1 = torch.where(ok, s.lam[0] * x[..., 1], 0.0)
        b2 = torch.where(ok, s.lam[1] * torch.logsumexp(x[..., 1:], -1), 0.0)
        return (b1, b2)

    def 指分(s, h, mem, pad, st=None, 偏=None):
        a = torch.einsum('bnd,bld->bnl', s.q1(h), mem).masked_fill(pad[:, None], -1000000000.0)
        if st is not None:
            ms = torch.gather(mem, 1, st.clamp(min=0)[..., None].expand(-1, -1, D))
            a = torch.einsum('bnd,bld->bnl', s.q2(torch.cat([h, ms], -1)), mem).masked_fill(pad[:, None], -1000000000.0)
        if 偏 is not None:
            a = a + 偏
        return a

def 序列(r, 臂, 重排=None):
    動, 缺 = S.編(r['gold'], r['inp'], 表, 'B' if 臂 in 指標臂 else 'C')
    if 重排:
        動 = [('碼', 重排.get(a[1], a[1])) if a[0] == '碼' else a for a in 動]
    return (動, S.角色們(動))

def 隨機重排(inp, rng):
    m = {}
    for k in 'PON':
        old = sorted({c for c in inp['表'] if c[0] == k}, key=lambda c: int(c[1:]))
        assert len(old) <= args.訓練索引, f'教材該先濾掉：{k} 類 {len(old)} 個代號'
        new = rng.sample(range(1, args.訓練索引 + 1), len(old))
        m.update({o: f'{k}{n}' for o, n in zip(old, new)})
        實際索引['訓練'].update(new)
    return m

def 張量化(m, rows, 動們, 角們, 重排們):
    臂 = m.臂
    B = len(rows)
    L = max((len(a) for a in 動們))
    prev = torch.full((B, L), -1, dtype=torch.long)
    pi = prev.clone()
    pj = prev.clone()
    tgt = torch.full((B, L), -100, dtype=torch.long)
    ti = tgt.clone()
    tj = tgt.clone()
    角 = torch.zeros(B, L, dtype=torch.long) if not m.螺 else torch.zeros(B, L, 14)
    ch = torch.full((B, L), -1, dtype=torch.long)
    mask = torch.zeros(B, L, len(m.類), dtype=torch.bool)
    for b, (r, 動, 角s) in enumerate(zip(rows, 動們, 角們)):
        inp = r['inp']
        if 重排們 and 重排們[b]:
            inp = dict(inp, 表={重排們[b].get(c, c): v for c, v in inp['表'].items()})
        for t, (a, g) in enumerate(zip(動, 角s)):
            k = m.類號.get(類鍵(a))
            tgt[b, t] = k if k is not None else -100
            if a[0] in ('指', '數'):
                ti[b, t] = a[1]
                if a[0] == '指':
                    tj[b, t] = a[2]
            if t + 1 < L:
                prev[b, t + 1] = k if k is not None else 0
                if a[0] in ('指', '數'):
                    pi[b, t + 1] = a[1]
                    pj[b, t + 1] = a[2] if a[0] == '指' else -1
            角[b, t] = 角表[g] if not m.螺 else torch.tensor(角位元(g), dtype=torch.float)
            mask[b, t] = 合法(臂, g, inp, m.類)
            if m.training and k is not None and (a[0] != '句號') and (not mask[b, t, k]):
                不合法計[0] += 1
                mask[b, t, k] = True
        if 臂 in E臂:
            ch[b, :len(動)] = torch.tensor(S.通道們(動, 角s))
    return (prev, pi, pj, 角, tgt, ti, tj, mask, ch)
不合法計 = [0]

def 訓BC(訓, 臂):
    m = 臂BC(臂)
    rng = random.Random(args.seed)

    def 步(idx):
        rows = [訓[i] for i in idx]
        重 = [隨機重排(r['inp'], rng) if 臂 in ('C', 'Cp') + E臂 else None for r in rows]
        seq = [序列(r, 臂, q) for r, q in zip(rows, 重)]
        mi = 批輸入(rows, 臂, 重 if 臂 in ('C', 'Cp') + E臂 else None)
        mem = m.enc(*mi)
        prev, pi, pj, 角, tgt, ti, tj, mask, ch = 張量化(m, rows, [s[0] for s in seq], [s[1] for s in seq], 重)
        h, lo = m(mem, mi[4], prev, pi, pj, 角)
        lo = lo.masked_fill(~mask, -1000000000.0)
        loss = F.cross_entropy(lo.reshape(-1, lo.shape[-1]), tgt.reshape(-1), ignore_index=-100)
        b1 = b2 = None
        if 臂 in E臂:
            lp = m.標p(mem)
            b1, b2 = m.偏(lp, ch)
            tg = torch.full((len(rows), mem.shape[1], 行數 * 格數), -100, dtype=torch.long)
            for b, (r, s_) in enumerate(zip(rows, seq)):
                L0 = len(r['inp']['low'])
                tg[b, :L0] = torch.tensor(S.標目標(s_[0], s_[1], L0))
            loss = loss + F.nll_loss(lp.reshape(-1, 3), tg.reshape(-1), ignore_index=-100)
        if (ti >= 0).any():
            a1 = m.指分(h, mem, mi[4], None, b1)
            loss = loss + F.cross_entropy(a1.reshape(-1, a1.shape[-1]), ti.reshape(-1), ignore_index=-100)
            if (tj >= 0).any():
                a2 = m.指分(h, mem, mi[4], ti, b2)
                loss = loss + F.cross_entropy(a2.reshape(-1, a2.shape[-1]), tj.reshape(-1), ignore_index=-100)
        return loss
    訓練(m, 步, len(訓))
    return m

def 推BC(m, r, inp=None, 輸入重排=None):
    inp = inp or r['inp']
    rr = dict(r, inp=inp)
    mi = 批輸入([rr], m.臂, [輸入重排] if 輸入重排 else None)
    mem = m.enc(*mi)
    if 輸入重排:
        inp = dict(inp, 表={輸入重排.get(c, c): v for c, v in inp['表'].items()})
    動, 堆 = ([], [])
    數位 = [i for i, w in enumerate(inp['low']) if S.數值(w)]
    for _ in range(40):
        角s = S.角色們(動 + [('句號',)])
        prev, pi, pj, 角, _, _, _, _, ch = 張量化(m, [rr], [動 + [('句號',)]], [角s], None)
        h, lo = m(mem, mi[4], prev, pi, pj, 角)
        g = 角s[-1]
        mask = 合法(m.臂, g, inp, m.類)
        k = m.類[int(lo[0, -1].masked_fill(~mask, -1000000000.0).argmax())]
        if k == '句號':
            動.append(('句號',))
            break
        b1 = b2 = None
        if m.臂 in E臂:
            b1, b2 = m.偏(m.標p(mem), ch)
        if k[0] == '指':
            a1 = m.指分(h, mem, mi[4], None, b1)[0, -1]
            i = int(a1.argmax())
            a2 = m.指分(h, mem, mi[4], torch.full((1, h.shape[1]), i), b2)[0, -1]
            ok = torch.full_like(a2, -1000000000.0)
            ok[i:min(len(inp['low']), i + 6)] = 0
            j = int((a2 + ok).argmax())
            動.append(('指', i, j, k[1]))
        elif k[0] == '數':
            a1 = m.指分(h, mem, mi[4], None, b1)[0, -1]
            ok = torch.full_like(a1, -1000000000.0)
            if 數位:
                ok[數位] = 0
            動.append(('數', int((a1 + ok).argmax())))
        else:
            動.append(k)
        if len([a for a in 動 if a[0] == '詞' and S.角色們(動)[動.index(a)] == ('行首', 0)]) > 6:
            break
    return 動

def 教師逐格(m, rows):
    from collections import Counter
    對, 總 = (Counter(), Counter())
    m.eval()
    with torch.no_grad():
        for r in rows:
            動, 角s = 序列(r, m.臂)
            mi = 批輸入([r], m.臂)
            mem = m.enc(*mi)
            prev, pi, pj, 角, tgt, ti, tj, mask, _ = 張量化(m, [r], [動], [角s], None)
            h, lo = m(mem, mi[4], prev, pi, pj, 角)
            pr = lo.masked_fill(~mask, -1000000000.0).argmax(-1)[0]
            p1 = m.指分(h, mem, mi[4])[0].argmax(-1)
            p2 = m.指分(h, mem, mi[4], ti)[0].argmax(-1)
            for t, (a, g) in enumerate(zip(動, 角s)):
                組 = 格組(a, g)
                ok = int(pr[t]) == int(tgt[0, t])
                if a[0] in ('指', '數'):
                    ok = ok and int(p1[t]) == a[1] and (a[0] == '數' or int(p2[t]) == a[2])
                對[組] += ok
                總[組] += 1
    return {k: {'格數': 總[k], '錯率%': round(100 * (1 - 對[k] / 總[k]), 1)} for k in sorted(總)}

def 格組(a, g):
    if a[0] == '句號':
        return '句號'
    if g[0] == '行首' or g[0].startswith('ask/'):
        return '謂詞'
    if a == ('詞', 'neg/1') or g[0] == 'neg/1':
        return '數'
    名 = g[0].split('/')[0]
    角名 = S.角色名[名][g[1]] if g[1] < len(S.角色名[名]) else '其他'
    return {'主體': '人物', '給方': '人物', '收方': '人物', '物': '人物', '值': '數', '時點': '時點'}.get(角名, '其他')
行數 = 3
格數 = 4

def 行類表():
    hs = [h for h in 頭們 if not h.startswith(('ask/', 'neg/'))]
    return ['無'] + hs + ['ask:' + h for h in hs]
行類 = 行類表()
填類 = ['取原', '取單', '取負'] + 原們

def D標(r, inp):
    L = len(inp['low'])
    lc = [0] * 行數
    fc = [[-100] * 格數 for _ in range(行數)]
    tg = [[0] * (行數 * 格數) for _ in range(L)]
    if len(r['gold']) > 行數:
        return None
    for k, l in enumerate(r['gold']):
        t = S.樹(l)
        ask = False
        if t[0] == 'ask':
            ask, t = (True, t[1][0])
        h = f'{t[0]}/{len(t[1])}'
        key = 'ask:' + h if ask else h
        if key not in 行類 or len(t[1]) > 格數:
            return None
        lc[k] = 行類.index(key)
        for i, a in enumerate(t[1]):
            if a in S.原子固定:
                fc[k][i] = 填類.index(a)
                continue
            if re.fullmatch('-\\d+(?:\\.\\d+)?(?:/\\d+)?', a) and S.找數(inp, a[1:]) is not None:
                p = S.找數(inp, a[1:])
                fc[k][i] = 2
                tg[p][k * 格數 + i] = 1
                continue
            if S.是數(a):
                p = S.找數(inp, a)
                if p is not None:
                    fc[k][i] = 0
                    tg[p][k * 格數 + i] = 1
                    continue
            else:
                sp = S.找span(inp, a)
                if sp:
                    fc[k][i] = 0 if sp[2] == '原' else 1
                    tg[sp[0]][k * 格數 + i] = 1
                    for j in range(sp[0] + 1, sp[1] + 1):
                        tg[j][k * 格數 + i] = 2
                    continue
            if a in 表['原']:
                fc[k][i] = 填類.index(a)
                continue
            return None
    return (lc, fc, tg)

class 臂D(nn.Module):

    def __init__(s):
        super().__init__()
        s.臂 = 'D'
        s.enc = 編碼器()
        s.q = nn.Parameter(torch.randn(行數, D) * 0.1)
        s.att = nn.MultiheadAttention(D, 4, batch_first=True)
        s.行 = nn.Linear(D, len(行類))
        s.格 = nn.Embedding(格數, D)
        s.填 = nn.Linear(D, len(填類))
        s.標 = nn.Linear(D, 行數 * 格數 * 3)

    def forward(s, mi):
        mem = s.enc(*mi)
        B, L, _ = mem.shape
        hq, _ = s.att(s.q[None].expand(B, -1, -1), mem, mem, key_padding_mask=mi[4])
        行 = s.行(hq)
        填 = s.填(hq[:, :, None] + s.格.weight[None, None])
        標 = s.標(mem).view(B, L, 行數 * 格數, 3)
        return (行, 填, 標)

def 訓D(訓):
    m = 臂D()
    rng = random.Random(args.seed)
    可 = [r for r in 訓 if D標(r, r['inp']) is not None]
    print(f'  臂 D 可表示 {len(可)}/{len(訓)}', flush=True)

    def 步(idx):
        rows = [可[i] for i in idx]
        重 = [隨機重排(r['inp'], rng) for r in rows]
        mi = 批輸入(rows, 'C', 重)
        行, 填, 標 = m(mi)
        B, L = mi[0].shape
        lc = torch.zeros(B, 行數, dtype=torch.long)
        fc = torch.full((B, 行數, 格數), -100, dtype=torch.long)
        tg = torch.full((B, L, 行數 * 格數), -100, dtype=torch.long)
        for b, r in enumerate(rows):
            a, f, t = D標(r, r['inp'])
            lc[b] = torch.tensor(a)
            fc[b] = torch.tensor(f)
            tg[b, :len(t)] = torch.tensor(t)
        return F.cross_entropy(行.reshape(-1, 行.shape[-1]), lc.reshape(-1)) + F.cross_entropy(填.reshape(-1, 填.shape[-1]), fc.reshape(-1), ignore_index=-100) + F.cross_entropy(標.reshape(-1, 3), tg.reshape(-1), ignore_index=-100)
    訓練(m, 步, len(可), 列=可)
    return m

def 推D(m, r, inp=None, 輸入重排=None):
    inp = inp or r['inp']
    mi = 批輸入([dict(r, inp=inp)], 'C', [輸入重排] if 輸入重排 else None)
    行, 填, 標 = m(mi)
    P = 標[0].softmax(-1)
    L = P.shape[0]
    out = []
    for k in range(行數):
        c = 行類[int(行[0, k].argmax())]
        if c == '無':
            continue
        ask = c.startswith('ask:')
        h = c[4:] if ask else c
        名, n = h.split('/')
        args_ = []
        for i in range(int(n)):
            f = 填類[int(填[0, k, i].argmax())]
            if f in ('取原', '取單', '取負'):
                st = int(P[:, k * 格數 + i, 1].argmax())
                j = st
                while j + 1 < L and j - st < 5 and (P[j + 1, k * 格數 + i, 2] > 0.5):
                    j += 1
                v = S.數值(inp['low'][st]) if st == j else None
                s_ = v if v else S.span字(inp, st, j, '單' if f == '取單' else '原')
                args_.append('-' + s_ if f == '取負' else s_)
            else:
                args_.append(f)
        l = f"{名}({', '.join(args_)})"
        out.append(f'ask({l})' if ask else l)
    return out

def 訓練(m, 步, n, 列=None):
    opt = torch.optim.AdamW(m.parameters(), lr=0.002, weight_decay=0.01)
    bs = 32
    步數 = args.輪 * math.ceil(n / bs)
    s = 0
    t0 = time.time()
    m.train()
    for ep in range(args.輪):
        ix = list(range(n))
        random.shuffle(ix)
        tot = 0.0
        for k in range(0, n, bs):
            lr = 0.002 * min(1, (s + 1) / 50) * 0.5 * (1 + math.cos(math.pi * s / 步數))
            for g in opt.param_groups:
                g['lr'] = lr
            loss = 步(ix[k:k + bs])
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(m.parameters(), 1.0)
            opt.step()
            tot += float(loss)
            s += 1
        if ep % 10 == 9 or ep == args.輪 - 1:
            print(f'  ep {ep + 1} loss {tot / math.ceil(n / bs):.3f} {time.time() - t0:.0f}s', flush=True)
    m.eval()

def 兩人(inp):
    名 = []
    for c, w, g in zip(inp['碼'], inp['low'], inp['段']):
        if g and c.startswith('P') and (c not in 名):
            名.append(c)
    return 名[:2]

def 換名輸入(inp, p1, p2):
    a, b = (inp['表'][p1], inp['表'][p2])
    toks, 起迄, text = ([], [], '')
    for w in inp['toks']:
        lw = w.lower()
        nw = w if lw not in (a, b) else (b if lw == a else a).capitalize()
        if text:
            text += ' '
        起迄.append((len(text), len(text) + len(nw)))
        text += nw
        toks.append(nw)
    碼 = [{p1: p2, p2: p1}.get(c, c) for c in inp['碼']]
    return dict(inp, toks=toks, low=[t.lower() for t in toks], 起迄=起迄, text=text, 碼=碼)

def 換名行(lines, a, b):
    out = []
    for l in lines:
        out.append(re.sub(f'\\b({re.escape(a)}|{re.escape(b)})\\b', lambda mo: b if mo.group(0) == a else a, l))
    return sorted(out)

def 寫pred(名, rows, preds):
    assert len(rows) == len(preds), f'寫pred {名}：題句 {len(rows)} ≠ 讀出 {len(preds)}（zip 會靜默截斷）'
    mf = OUT / '預期題句.json'
    try:
        m = json.loads(mf.read_text(encoding='utf-8'))
    except Exception:
        m = {}
    m[名] = [[r['set'], r['pid'], r['n']] for r in rows]
    mf.write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8')
    with open(OUT / f'pred_{名}.jsonl', 'w', encoding='utf-8') as f:
        for r, p in zip(rows, preds, strict=True):
            f.write(json.dumps({'set': r['set'], 'pid': r['pid'], 'n': r['n'], 'kind': r['kind'], 'pred': '\n'.join(p)}, ensure_ascii=False) + '\n')

def 移索引(inp, 起, 記=None, 止=None):
    止 = 止 or 階上限()
    m = {}
    for k in 'PON':
        old = sorted({c for c in inp['表'] if c[0] == k}, key=lambda c: int(c[1:]))
        if 起 + len(old) - 1 > 止:
            return None
        m.update({o: f'{k}{起 + i}' for i, o in enumerate(old)})
    if 記:
        實際索引[記].update((int(v[1:]) for v in m.values()))
    return m

def 讀重排(m, r, 重):
    if m.臂 == 'D':
        return 推D(m, r, None, 重)
    inv = {v: k for k, v in 重.items()}
    if m.臂 in E臂:
        return S.解(推BC(m, r, None, 重), r['inp'])
    動 = [('碼', inv.get(a[1], a[1])) if a[0] == '碼' else a for a in 推BC(m, r, None, 重)]
    return S.解(動, r['inp'])

def 升階驗(m, 舊讀):
    global 索引位, 代號們
    舊類 = list(m.類)
    舊V = m.類向量().detach().clone()
    舊代號 = [f'{k}{i}' for k in 'PON' for i in range(1, 16)]
    舊入 = {c: m.enc.cb(torch.tensor(碼位(c), dtype=torch.float)).detach().clone() for c in 舊代號}
    樣 = 評[:40]

    def 遮罩集(r):
        mk = 合法('C', ('have/4', 0), r['inp'], m.類)
        return {m.類[i] for i in range(len(m.類)) if mk[i]}
    舊遮 = [遮罩集(r) for r in 樣]
    邊 = {}

    def 試(c, 截斷=False):
        try:
            return ''.join(map(str, 碼位(c, 截斷)))
        except 不夠:
            return '不夠'
    邊['4位'] = {c: 試(c) for c in ('P15', 'P16', 'P17', 'N1')}
    邊['4位寫死（截斷）時 N17＝N1'] = 試('N17', True) == 試('N1')
    索引位 = 5
    代號們 = [f'{k}{i}' for k in 'PON' for i in range(1, 32)]
    g = torch.Generator().manual_seed(354)

    class 加欄(nn.Module):

        def __init__(s, lin, at):
            super().__init__()
            s.old, s.at = (lin, at)
            s.w = nn.Parameter(torch.randn(lin.out_features, generator=g) * float(lin.weight.std()))

        def forward(s, x):
            return s.old(torch.cat([x[..., :s.at], x[..., s.at + 1:]], -1)) + x[..., s.at:s.at + 1] * s.w

    def 插欄(lin, at):
        return 加欄(lin, at)
    m.位網[0] = 插欄(m.位網[0], 16)
    m.enc.cb = 插欄(m.enc.cb, 2)
    m.cb = m.enc.cb
    m.類 = 舊類 + [k for k in 類別表('C') if k not in 舊類]
    m.類號 = {k: i for i, k in enumerate(m.類)}
    m.舊數 = len(舊類)
    m.類位 = torch.tensor([位元(k) for k in m.類], dtype=torch.float)
    新V = m.類向量().detach()
    出差 = max((float((新V[m.類號[k]] - 舊V[i]).abs().max()) for i, k in enumerate(舊類)))
    入差 = max((float((m.enc.cb(torch.tensor(碼位(c), dtype=torch.float)) - v).abs().max()) for c, v in 舊入.items()))
    遮同 = sum((遮罩集(r) == s for r, s in zip(樣, 舊遮)))
    邊['5位'] = {c: 試(c) for c in ('P15', 'P16', 'P17', 'N1', 'N17', 'P32')}
    邊['5位 N17≠N1'] = 邊['5位']['N17'] != 邊['5位']['N1']
    新讀 = [S.解(推BC(m, r), r['inp']) for r in 評]
    同 = sum((a == b for a, b in zip(新讀, 舊讀)))
    高報 = {}
    for 起 in (16, 17):
        rows, outs = ([], [])
        for r in 評:
            重 = 移索引(r['inp'], 起, 記='升階高位', 止=31)
            if 重:
                rows.append(r)
                outs.append(讀重排(m, r, 重))
        寫pred(f'C_升階{起}起', rows, outs)
        高報[f'{起}起'] = {'句數': len(rows), 'pred': f'pred_C_升階{起}起.jsonl'}
    索引位 = 4
    代號們 = [f'{k}{i}' for k in 'PON' for i in range(1, S.代號上限 + 1)]
    return {'邊界': 邊, '輸入投影（舊代號）最大差': 入差, '輸出投影（舊詞向量）最大差': 出差, '法定代號遮罩相同': f'{遮同}/{len(樣)}', '舊讀出逐句相同': f'{同}/{len(評)}', '高位代號讀出（新概念，另報；判_v10 判）': 高報, '說明': '新高位的權重隨機、沒訓練；舊代號那一位是 0 → 舊向量不受影響。沒有訓練新概念小網，這組數字只量「沒訓練的新位」'}

def main():
    結果 = {'n_train': len(訓), 'n_池': n池, 'n_eval': len(評), '輪': args.輪, '訓練索引': f'1..{args.訓練索引}', '臂': {}}
    超 = [r for r in 評 if len(r['gold']) > 行數 or any((len(S.樹(l)[1][0][1] if S.樹(l)[0] == 'ask' else S.樹(l)[1]) > 格數 for l in r['gold']))]
    結果['臂D版面外（3 行×4 格放不下）'] = {'eval': len(超), 'train': sum((len(r['gold']) > 行數 for r in 訓))}
    for 臂 in args.臂.split(','):
        t0 = time.time()
        print(f'== 臂 {臂}', flush=True)
        m = 訓A(訓) if 臂 == 'A' else 訓D(訓) if 臂 == 'D' else 訓BC(訓, 臂)
        R = 結果['臂'][臂] = {'參數': sum((p.numel() for p in m.parameters())), '訓練秒': round(time.time() - t0)}
        with torch.no_grad():
            if 臂 == 'A':
                preds = 推A(m, 評)
            elif 臂 == 'D':
                preds = [推D(m, r) for r in 評]
            else:
                動們 = [推BC(m, r) for r in 評]
                preds = [S.解(a, r['inp']) for a, r in zip(動們, 評)]
                if 臂 not in E臂:
                    R['教師逐格_eval'] = 教師逐格(m, 評)
                    R['教師逐格_train'] = 教師逐格(m, 訓[:200])
            一致 = 總 = 0
            例 = []
            全例 = []
            from collections import Counter as _C
            計數 = _C({k: 0 for k in ('pairs', 'raw_agreement', 'both_empty', 'one_empty', 'both_emitted', 'both_emitted_agree', 'name_sensitive_gold', 'name_sensitive_both_exact', 'both_exact_all')})
            for r, p in zip(評, preds):
                pp = 兩人(r['inp'])
                if len(pp) < 2:
                    continue
                inp2 = 換名輸入(r['inp'], *pp)
                if 臂 == 'A':
                    q = 推A(m, [dict(r, inp=inp2)])[0]
                elif 臂 in 指標臂:
                    q = S.解(推BC(m, r, inp2), inp2)
                else:
                    重 = {pp[0]: pp[1], pp[1]: pp[0]}
                    q = 推D(m, r, inp2) if 臂 == 'D' else S.解(推BC(m, r, None, 重), r['inp'])
                a, b = (r['inp']['表'][pp[0]], r['inp']['表'][pp[1]])
                ok = sorted(q) == 換名行(p, a, b)
                一致 += ok
                總 += 1
                go = sorted(r['gold'])
                gs = 換名行(go, a, b)
                ps = sorted(p)
                qs = sorted(q)
                兩出 = bool(ps and qs)
                敏 = go != gs
                計數['pairs'] += 1
                計數['raw_agreement'] += ok
                計數['both_empty'] += not (ps or qs)
                計數['one_empty'] += bool(ps) != bool(qs)
                計數['both_emitted'] += 兩出
                計數['both_emitted_agree'] += 兩出 and ok
                計數['name_sensitive_gold'] += 敏
                計數['name_sensitive_both_exact'] += 敏 and ps == go and (qs == gs)
                計數['both_exact_all'] += ps == go and qs == gs
                全例.append({'set': r['set'], 'pid': r['pid'], 'n': r['n'], '句': S.拆題(r['prompt'])[1], '金': go, '換名金': gs, '原讀': p, '對調後讀': q, '一致': ok, '名字敏感': 敏})
                if len(例) < 3:
                    例.append({'句': S.拆題(r['prompt'])[1], '原讀': p, '對調後讀': q, '一致': ok})
            R['對調'] = {'句數': 總, '一致%': round(100 * 一致 / max(1, 總), 1), '例': 例, '換名計數': dict(計數)}
            (OUT / f'換名例_{臂}.json').write_text(json.dumps(全例, ensure_ascii=False, indent=1), encoding='utf-8')
            if 臂 in ('C', 'Cp', 'D') + E臂:
                rows, 未 = ([], [])
                for r in 評:
                    重 = 移索引(r['inp'], 9, 記='未見')
                    if 重:
                        rows.append(r)
                        未.append(讀重排(m, r, 重))
                寫pred(f'{臂}_未見', rows, 未)
                R['未見代號'] = {'pred': f'pred_{臂}_未見.jsonl', '判的句數': len(rows), '某類代號超過 7 個、放不進 9..15（另記不判）': len(評) - len(rows)}
        寫pred(臂, 評, preds)
        if 臂 == 'C':
            with torch.no_grad():
                R['升階驗'] = 升階驗(m, preds)
        print(json.dumps({k: v for k, v in R.items() if k != '對調'}, ensure_ascii=False), R['對調']['一致%'], flush=True)
        結果['實際索引'] = {k: sorted(v) for k, v in 實際索引.items()}
        結果['金標落在遮罩外（格數，累計）'] = 不合法計[0]
        (OUT / '小樣本結果.json').write_text(json.dumps(結果, ensure_ascii=False, indent=1), encoding='utf-8')
    索 = 結果['實際索引'] = {k: sorted(v) for k, v in 實際索引.items()}
    結果['索引檢查'] = {'訓練全在 1..8': all((1 <= i <= args.訓練索引 for i in 索['訓練'])), '未見全在 9..15': all((9 <= i <= 15 for i in 索['未見'])), '訓練與未見不重疊': not set(索['訓練']) & set(索['未見'])}
    print('索引檢查', 結果['索引檢查'], flush=True)
    (OUT / '小樣本結果.json').write_text(json.dumps(結果, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
