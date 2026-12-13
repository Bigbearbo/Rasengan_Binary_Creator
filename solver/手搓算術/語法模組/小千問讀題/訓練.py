# -*- coding: utf-8 -*-
import argparse
import copy
import json
import math
import random
import time
import torch
from peft import LoraConfig, get_peft_model
import 共用 as C

def encode(tk, x, ver):
    rest = tk(C.rest_text(x['句']), add_special_tokens=False).input_ids
    out = tk(x[ver], add_special_tokens=False).input_ids + [tk.convert_tokens_to_ids('<|im_end|>')]
    return (rest, out)

def loss_of(m, plen, pkv, rest, out):
    ids = torch.tensor([rest + out], device='cuda')
    cache = copy.deepcopy(pkv)
    L = ids.shape[1]
    T = len(out)
    o = m(input_ids=ids, past_key_values=cache, use_cache=True, cache_position=torch.arange(plen, plen + L, device='cuda'), logits_to_keep=T + 1)
    logits = o.logits[0, :-1].float()
    tgt = ids[0, L - T:]
    return torch.nn.functional.cross_entropy(logits, tgt)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--版', default='原樣')
    ap.add_argument('--epochs', type=int, default=3)
    ap.add_argument('--lr', type=float, default=0.0002)
    ap.add_argument('--accum', type=int, default=8)
    ap.add_argument('--r', type=int, default=16)
    ap.add_argument('--resume', default=None, help='從某輪 LoRA 權重接著訓（例 …\\原樣\\ep1）')
    ap.add_argument('--start-epoch', type=int, default=1, help='續訓從第幾輪開始（學習率排程照原 --epochs 總步數接續）')
    ap.add_argument('--rewarm', type=int, default=10, help='續訓時 AdamW 動量沒存，前幾步重新暖身')
    args = ap.parse_args()
    d = C.load_data()
    system = d['_meta']['system']
    tr = [x for x in d['題'] if x['切'] == '訓練']
    va = [x for x in d['題'] if x['切'] == '驗收'][:60]
    if args.resume:
        tk, m = C.load(adapter=args.resume, train=True)
    else:
        tk, m = C.load()
        cfg = LoraConfig(r=args.r, lora_alpha=2 * args.r, lora_dropout=0.05, task_type='CAUSAL_LM', target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'])
        m = get_peft_model(m, cfg)
    m.print_trainable_parameters()
    plen, pkv = C.prefix_cache(tk, m, system)
    enc_tr = [encode(tk, x, args.版) for x in tr]
    enc_va = [encode(tk, x, args.版) for x in va]
    params = [p for p in m.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    per_ep = math.ceil(len(enc_tr) / args.accum)
    total = args.epochs * per_ep
    off = (args.start_epoch - 1) * per_ep

    def lr_f(s):
        g = s + off
        warm = min(1.0, (g + 1) / 20) if off == 0 else min(1.0, (s + 1) / max(1, args.rewarm))
        return warm * 0.5 * (1 + math.cos(math.pi * min(g, total) / total))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_f)
    scaler = torch.amp.GradScaler('cuda')
    out_dir = C.WOUT / args.版
    out_dir.mkdir(parents=True, exist_ok=True)
    log = []

    def val_loss():
        m.eval()
        with torch.no_grad():
            v = sum((float(loss_of(m, plen, pkv, r, o)) for r, o in enc_va)) / len(enc_va)
        m.train()
        return v
    v0 = val_loss()
    print(f'epoch{args.start_epoch - 1} val', round(v0, 4), flush=True)
    log.append({'epoch': args.start_epoch - 1, 'val': v0})
    best = None
    t0 = time.time()
    m.train()
    for ep in range(args.start_epoch, args.epochs + 1):
        order = list(range(len(enc_tr)))
        random.Random(1126 + ep).shuffle(order)
        run, n = (0.0, 0)
        for k, i in enumerate(order):
            r, o = enc_tr[i]
            loss = loss_of(m, plen, pkv, r, o) / args.accum
            scaler.scale(loss).backward()
            run += float(loss) * args.accum
            n += 1
            if (k + 1) % args.accum == 0 or k == len(order) - 1:
                scaler.unscale_(opt)
                torch.nn.utils.clip_grad_norm_(params, 1.0)
                scaler.step(opt)
                scaler.update()
                opt.zero_grad(set_to_none=True)
                sched.step()
            if (k + 1) % 200 == 0:
                print(f'ep{ep} {k + 1}/{len(order)} train {run / n:.4f} {time.time() - t0:.0f}s mem {torch.cuda.max_memory_allocated() / 2 ** 20:.0f}MB', flush=True)
                run, n = (0.0, 0)
        v = val_loss()
        print(f'epoch{ep} val {v:.4f} {time.time() - t0:.0f}s', flush=True)
        log.append({'epoch': ep, 'val': v, 'sec': time.time() - t0, 'lr': opt.param_groups[0]['lr']})
        m.save_pretrained(str(out_dir / f'ep{ep}'))
        if best is None or v < best[1]:
            best = (ep, v)
    meta = {'版': args.版, 'log': log, 'best': best, '訓練題': len(enc_tr), 'args': vars(args), '峰值MB': torch.cuda.max_memory_allocated() / 2 ** 20, '前綴token': plen}
    (out_dir / ('訓練紀錄_續訓.json' if args.resume else '訓練紀錄.json')).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(meta, ensure_ascii=False))
if __name__ == '__main__':
    main()
