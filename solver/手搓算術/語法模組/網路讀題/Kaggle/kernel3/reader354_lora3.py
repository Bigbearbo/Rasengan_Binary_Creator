# -*- coding: utf-8 -*-
import glob
import json
import math
import os
import random
import subprocess
import sys
import time
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'peft'], check=False)
subprocess.run([sys.executable, '-m', 'pip', 'uninstall', '-y', '-q', 'torchao'], check=False)
import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
T0 = time.time()
BASE = 'Qwen/Qwen2.5-0.5B-Instruct'
STEPS, BS, LR = (2400, 16, 0.0002)
os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')
OUT = '/kaggle/working'
src = os.path.dirname(glob.glob('/kaggle/input/**/train.jsonl', recursive=True)[0])
log = {'base': BASE, 'steps': STEPS, 'bs': BS, 'lr': LR, 'gpu': torch.cuda.get_device_name(0), 'n_gpu': torch.cuda.device_count()}
print(log, flush=True)

def rd(f):
    return [json.loads(x) for x in open(os.path.join(src, f), encoding='utf-8') if x.strip()]
train, val, ev = (rd('train.jsonl'), rd('val.jsonl'), rd('eval.jsonl'))
rw = glob.glob('/kaggle/input/**/eval_rewrite.jsonl', recursive=True)
if rw:
    ev += [json.loads(x) for x in open(rw[0], encoding='utf-8') if x.strip()]
tok = AutoTokenizer.from_pretrained(BASE, padding_side='left')
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.float32).cuda()
model.gradient_checkpointing_enable()
model.enable_input_require_grads()
cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type='CAUSAL_LM', target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'])
model = get_peft_model(model, cfg)
model.print_trainable_parameters()

def enc(r):
    p = tok(r['prompt'], add_special_tokens=False).input_ids[-384:]
    c = tok(r['completion'], add_special_tokens=False).input_ids[:192] + [tok.eos_token_id]
    return (p, c)
data = [enc(r) for r in train]
params = [p for p in model.parameters() if p.requires_grad]
opt = torch.optim.AdamW(params, lr=LR, weight_decay=0.0)
scaler = torch.cuda.amp.GradScaler()
rng = random.Random(354)
model.train()
losses = []
for s in range(STEPS):
    batch = rng.sample(data, BS)
    L = max((len(p) + len(c) for p, c in batch))
    ids = torch.full((BS, L), tok.pad_token_id)
    lab = torch.full((BS, L), -100)
    att = torch.zeros((BS, L), dtype=torch.long)
    for i, (p, c) in enumerate(batch):
        x = p + c
        ids[i, :len(x)] = torch.tensor(x)
        lab[i, len(p):len(x)] = torch.tensor(c)
        att[i, :len(x)] = 1
    lr = LR * min(1, (s + 1) / 30) * 0.5 * (1 + math.cos(math.pi * s / STEPS))
    for g in opt.param_groups:
        g['lr'] = lr
    with torch.autocast('cuda', dtype=torch.float16):
        loss = model(input_ids=ids.cuda(), attention_mask=att.cuda(), labels=lab.cuda()).loss
    scaler.scale(loss).backward()
    scaler.unscale_(opt)
    torch.nn.utils.clip_grad_norm_(params, 1.0)
    scaler.step(opt)
    scaler.update()
    opt.zero_grad(set_to_none=True)
    losses.append(float(loss))
    if (s + 1) % 50 == 0:
        print(f'step {s + 1} loss {sum(losses[-50:]) / 50:.4f} {time.time() - T0:.0f}s', flush=True)
log['train_secs'] = round(time.time() - T0)
log['loss_last100'] = sum(losses[-100:]) / 100
model.save_pretrained(f'{OUT}/adapter')
model.eval()
model.gradient_checkpointing_disable()
model.config.use_cache = True

@torch.no_grad()
def gen(prompts, sample=False, bs=16):
    outs, confs = ([], [])
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    res = [None] * len(prompts)
    for k in range(0, len(order), bs):
        idx = order[k:k + bs]
        e = tok([prompts[i] for i in idx], return_tensors='pt', padding=True, add_special_tokens=False).to('cuda')
        with torch.autocast('cuda', dtype=torch.float16):
            o = model.generate(**e, max_new_tokens=160, do_sample=sample, temperature=0.7 if sample else None, top_p=0.95 if sample else None, pad_token_id=tok.pad_token_id, output_scores=True, return_dict_in_generate=True)
        seq = o.sequences[:, e['input_ids'].shape[1]:]
        tlp = torch.stack([torch.log_softmax(sc.float(), -1).gather(-1, seq[:, t:t + 1]).squeeze(-1) for t, sc in enumerate(o.scores)], 1)
        del o
        for j, i in enumerate(idx):
            ids = seq[j].tolist()
            n = next((t for t, x in enumerate(ids) if x in (tok.eos_token_id, tok.pad_token_id)), len(ids))
            m = tlp[j, :max(1, n)]
            res[i] = (tok.decode(ids[:n], skip_special_tokens=True).strip(), float(m.mean()), float(m.min()))
    return res
torch.manual_seed(354)
vp = gen([r['prompt'] for r in val])
ok = sum((p[0] == r['completion'].strip() for p, r in zip(vp, val)))
vr = [(p, r) for p, r in zip(vp, val) if r['pid'].startswith('train-')]
vg = [(p, r) for p, r in zip(vp, val) if r['pid'].startswith('gen-')]
vg1 = [(p, r) for p, r in zip(vp, val) if r['pid'].startswith('gen1-')]
log['val'] = {'全部': [ok, len(val)], '真題': [sum((p[0] == r['completion'].strip() for p, r in vr)), len(vr)], '真題非skip': [sum((p[0] == r['completion'].strip() for p, r in vr if r['completion'].strip() != 'skip')), sum((r['completion'].strip() != 'skip' for _, r in vr))], '產題': [sum((p[0] == r['completion'].strip() for p, r in vg)), len(vg)], '產題v1': [sum((p[0] == r['completion'].strip() for p, r in vg1)), len(vg1)]}
print('val', log['val'], f'{time.time() - T0:.0f}s', flush=True)
with open(f'{OUT}/val_pred.jsonl', 'w', encoding='utf-8') as f:
    for p, r in zip(vp, val):
        f.write(json.dumps({'pid': r['pid'], 'n': r['n'], 'pred': p[0], 'gold': r['completion'].strip(), 'conf': p[1]}, ensure_ascii=False) + '\n')
g1 = gen([r['prompt'] for r in ev])
g2 = gen([r['prompt'] for r in ev], sample=True)
with open(f'{OUT}/eval_pred.jsonl', 'w', encoding='utf-8') as f:
    for r, a, b in zip(ev, g1, g2):
        f.write(json.dumps({'set': r['set'], 'key': r['key'], 'n': r['n'], 'greedy': a[0], 'conf': a[1], 'conf_min': a[2], 'sample': b[0]}, ensure_ascii=False) + '\n')
log['total_secs'] = round(time.time() - T0)
json.dump(log, open(f'{OUT}/log.json', 'w'), ensure_ascii=False, indent=1)
print('done', log, flush=True)
