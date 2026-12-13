# -*- coding: utf-8 -*-
import glob
import json
import math
import os
import random
import subprocess
import sys
import threading
import time
import traceback
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'peft'], check=False)
subprocess.run([sys.executable, '-m', 'pip', 'uninstall', '-y', '-q', 'torchao'], check=False)
os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')
import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
T0 = time.time()
OUT = os.environ.get('K_OUT', '/kaggle/working')
SMOKE = int(os.environ.get('K_SMOKE', '0'))
src = os.path.dirname(glob.glob(os.environ.get('K_IN', '/kaggle/input') + '/**/train.jsonl', recursive=True)[0])

def rd(f):
    return [json.loads(x) for x in open(os.path.join(src, f), encoding='utf-8') if x.strip()]
train, ev = (rd('train.jsonl'), rd('eval.jsonl'))
if SMOKE:
    ev = ev[:6]
EPOCHS = 4
JOBS = [('15B', 'Qwen/Qwen2.5-1.5B-Instruct', 0, 8), ('05B', 'Qwen/Qwen2.5-0.5B-Instruct', 1, 16)]
n_gpu = torch.cuda.device_count()
if SMOKE or n_gpu < 2:
    JOBS = [('05B', 'Qwen/Qwen2.5-0.5B-Instruct', 0, 2)]
log = {'n_train': len(train), 'n_eval': len(ev), 'epochs': EPOCHS, 'n_gpu': n_gpu, 'gpu': [torch.cuda.get_device_name(i) for i in range(n_gpu)], 'jobs': {}}
print(log, flush=True)

def run(tag, base, g, bs):
    L = log['jobs'][tag] = {'base': base, 'gpu': g, 'bs': bs}
    try:
        torch.cuda.set_device(g)
        dev = f'cuda:{g}'
        t0 = time.time()
        steps = 3 if SMOKE else math.ceil(EPOCHS * len(train) / bs)
        lr0 = 0.0002
        L.update(steps=steps, lr=lr0)
        tok = AutoTokenizer.from_pretrained(base, padding_side='left')
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        model = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.float32).to(dev)
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()
        cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type='CAUSAL_LM', target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'])
        model = get_peft_model(model, cfg)

        def enc(r):
            p = tok(r['prompt'], add_special_tokens=False).input_ids[-448:]
            c = tok(r['completion'], add_special_tokens=False).input_ids[:256] + [tok.eos_token_id]
            return (p, c)
        data = [enc(r) for r in train]
        params = [p for p in model.parameters() if p.requires_grad]
        opt = torch.optim.AdamW(params, lr=lr0, weight_decay=0.0)
        scaler = torch.amp.GradScaler('cuda')
        rng = random.Random(354)
        order = []
        model.train()
        losses = []
        for s in range(steps):
            if len(order) < bs:
                ix = list(range(len(data)))
                rng.shuffle(ix)
                order += ix
            batch = [data[i] for i in order[:bs]]
            order = order[bs:]
            ML = max((len(p) + len(c) for p, c in batch))
            ids = torch.full((bs, ML), tok.pad_token_id)
            lab = torch.full((bs, ML), -100)
            att = torch.zeros((bs, ML), dtype=torch.long)
            for i, (p, c) in enumerate(batch):
                x = p + c
                ids[i, :len(x)] = torch.tensor(x)
                lab[i, len(p):len(x)] = torch.tensor(c)
                att[i, :len(x)] = 1
            lr = lr0 * min(1, (s + 1) / 30) * 0.5 * (1 + math.cos(math.pi * s / steps))
            for gr in opt.param_groups:
                gr['lr'] = lr
            with torch.autocast('cuda', dtype=torch.float16):
                loss = model(input_ids=ids.to(dev), attention_mask=att.to(dev), labels=lab.to(dev)).loss
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            scaler.step(opt)
            scaler.update()
            opt.zero_grad(set_to_none=True)
            losses.append(float(loss))
            if (s + 1) % 50 == 0 or SMOKE:
                print(f'[{tag}] step {s + 1}/{steps} loss {sum(losses[-50:]) / len(losses[-50:]):.4f} {time.time() - t0:.0f}s', flush=True)
        L['train_secs'] = round(time.time() - t0)
        L['loss_last100'] = sum(losses[-100:]) / len(losses[-100:])
        model.save_pretrained(f'{OUT}/adapter_{tag}')
        model.eval()
        model.gradient_checkpointing_disable()
        model.config.use_cache = True
        prompts = [r['prompt'] for r in ev]
        res = [None] * len(prompts)
        idx_all = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
        gbs = 16
        with torch.no_grad():
            for k in range(0, len(idx_all), gbs):
                idx = idx_all[k:k + gbs]
                e = tok([prompts[i] for i in idx], return_tensors='pt', padding=True, add_special_tokens=False).to(dev)
                with torch.autocast('cuda', dtype=torch.float16):
                    o = model.generate(**e, max_new_tokens=256, do_sample=False, pad_token_id=tok.pad_token_id)
                seq = o[:, e['input_ids'].shape[1]:]
                for j, i in enumerate(idx):
                    t = seq[j].tolist()
                    n = next((q for q, x in enumerate(t) if x in (tok.eos_token_id, tok.pad_token_id)), len(t))
                    res[i] = tok.decode(t[:n], skip_special_tokens=True).strip()
        with open(f'{OUT}/pred_{tag}.jsonl', 'w', encoding='utf-8') as f:
            for r, p in zip(ev, res):
                f.write(json.dumps({'set': r['set'], 'pid': r['pid'], 'n': r['n'], 'kind': r.get('kind', ''), 'pred': p}, ensure_ascii=False) + '\n')
        L['total_secs'] = round(time.time() - t0)
        print(f'[{tag}] done {L}', flush=True)
    except Exception:
        L['error'] = traceback.format_exc()[-2000:]
        print(f"[{tag}] ERROR {L['error']}", flush=True)
th = [threading.Thread(target=run, args=j) for j in JOBS]
for t in th:
    t.start()
for t in th:
    t.join()
log['total_secs'] = round(time.time() - T0)
json.dump(log, open(f'{OUT}/log.json', 'w'), ensure_ascii=False, indent=1)
print('done', json.dumps(log, ensure_ascii=False), flush=True)
