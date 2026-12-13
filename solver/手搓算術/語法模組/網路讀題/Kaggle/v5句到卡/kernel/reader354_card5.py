# -*- coding: utf-8 -*-
import glob
import json
import math
import os
import random
import re
import subprocess
import sys
import threading
import time
import traceback
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'transformers>=4.56,<5', 'peft>=0.17,<0.19'], check=False)
subprocess.run([sys.executable, '-m', 'pip', 'uninstall', '-y', '-q', 'torchao'], check=False)
os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')
import torch
from peft import LoraConfig, PeftModel, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
T0 = time.time()
LOAD_LOCK = threading.Lock()
OUT = os.environ.get('K_OUT', '/kaggle/working')
SMOKE = int(os.environ.get('K_SMOKE', '0'))
INP = os.environ.get('K_IN', '/kaggle/input')
src = os.path.dirname(glob.glob(INP + '/**/neg.jsonl', recursive=True)[0])
v4a = [os.path.dirname(p) for p in glob.glob(INP + '/**/adapter_config.json', recursive=True)]

def rd(f):
    return [json.loads(x) for x in open(os.path.join(src, f), encoding='utf-8') if x.strip()]
base, neg, ev = (rd('train.jsonl'), rd('neg.jsonl'), rd('eval.jsonl'))
var10 = [r for r in ev if r['set'] == 'var10']
if SMOKE:
    ev = ev[:6]
EPOCHS = 3
V4BASE = 'Qwen/Qwen2.5-1.5B-Instruct'
JOBS = [('15B', 'Qwen/Qwen2.5-1.5B-Instruct', 0, 8), ('05B', 'Qwen/Qwen2.5-0.5B-Instruct', 1, 8)]
n_gpu = torch.cuda.device_count()
if SMOKE or n_gpu < 2:
    JOBS = [('05B', 'Qwen/Qwen2.5-0.5B-Instruct', 0, 2)]
log = {'n_base': len(base), 'n_neg': len(neg), 'n_eval': len(ev), 'epochs': EPOCHS, 'n_gpu': n_gpu, 'v4_adapter': v4a, 'gpu': [torch.cuda.get_device_name(i) for i in range(n_gpu)], 'jobs': {}, 'stage0': {}}
print(log, flush=True)
卡數 = '(?<![\\w./])\\d+(?![\\w.]|/\\d)'
句數 = '(?<![\\d.])\\d+(?:,\\d{3})*(?!\\d|\\.\\d)'
字數 = {w: str(i) for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
字數.update(thirty='30', forty='40', fifty='50', sixty='60', seventy='70', eighty='80', ninety='90', hundred='100', thousand='1000', dozen='12', triple='3', thrice='3', quarter='4', third='3')

def 句(p):
    return p.split('\nSentence: ', 1)[1].split('\nCards:')[0]

def 外來(行, s, 金=''):
    有 = {x.replace(',', '') for x in re.findall(句數, s)} | {字數[w] for w in re.findall('[a-z]+', s.lower()) if w in 字數}
    有 |= set(re.findall(卡數, 金))
    return sorted({x for l in 行 for x in re.findall(卡數, l) if x not in 有 and int(x) > 2})

def gen(model, tok, dev, prompts, gbs=16):
    res = [None] * len(prompts)
    idx_all = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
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
    return res

def tok_of(b):
    tok = AutoTokenizer.from_pretrained(b, padding_side='left')
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    return tok
S0 = {}

def stage0(g, rows, part):
    L = log['stage0'][f'part_{part}'] = {'gpu': g, 'n': len(rows)}
    try:
        t0 = time.time()
        torch.cuda.set_device(g)
        dev = f'cuda:{g}'
        tok = tok_of(V4BASE)
        with LOAD_LOCK:
            m = AutoModelForCausalLM.from_pretrained(V4BASE, torch_dtype=torch.float16).to(dev)
            m = PeftModel.from_pretrained(m, v4a[0]).eval()
        S0[part] = gen(m, tok, dev, [r['prompt'] for r in rows])
        del m
        torch.cuda.empty_cache()
        L['secs'] = round(time.time() - t0)
    except Exception:
        L['error'] = traceback.format_exc()[-2000:]
        print(f"[stage0 {part}] ERROR {L['error']}", flush=True)
pk = [r for r in base if r['src'] == '正版卡']
if SMOKE:
    pk = pk[:8]
flag = set()
if v4a:
    half = len(pk) // 2
    parts = [(0, pk[:half] + var10, 'a'), (1 if n_gpu > 1 else 0, pk[half:], 'b')]
    if n_gpu < 2:
        for p in parts:
            stage0(*p)
    else:
        th = [threading.Thread(target=stage0, args=p) for p in parts]
        [t.start() for t in th]
        [t.join() for t in th]
    if 'a' in S0 and 'b' in S0:
        v4v10 = S0['a'][half:]
        preds = S0['a'][:half] + S0['b']
        with open(f'{OUT}/pred_v4_var10.jsonl', 'w', encoding='utf-8') as f:
            for r, p in zip(var10, v4v10):
                f.write(json.dumps({'set': 'var10', 'pid': r['pid'], 'n': r['n'], 'kind': r['kind'], 'pred': p}, ensure_ascii=False) + '\n')
        with open(f'{OUT}/v4_train_flag.jsonl', 'w', encoding='utf-8') as f:
            for r, p in zip(pk, preds):
                fx = 外來(p.splitlines(), 句(r['prompt']), r['completion'])
                if fx:
                    flag.add(r['key'])
                f.write(json.dumps({'key': r['key'], 'pid': r['pid'], 'n': r['n'], 'pred': p, '外來': fx, '完全相同': p.strip() == r['completion'].strip()}, ensure_ascii=False) + '\n')
        log['stage0']['train完全相同'] = sum((p.strip() == r['completion'].strip() for r, p in zip(pk, preds)))
torch.cuda.empty_cache()
log['stage0']['v4外來數句'] = len(flag)
rng = random.Random(354)
negby = {}
for r in neg:
    negby.setdefault(r['key'], []).append(r)
train = [{'prompt': r['prompt'], 'completion': r['completion']} for r in base]
加 = {'外來原句': 0, '外來負例': 0, '隨機負例': 0}
for r in pk:
    if r['key'] in flag:
        train.append({'prompt': r['prompt'], 'completion': r['completion']})
        加['外來原句'] += 1
        for x in negby.get(r['key'], []):
            train.append({'prompt': x['prompt'], 'completion': x['completion']})
            加['外來負例'] += 1
其餘 = [k for k in negby if k not in flag]
rng.shuffle(其餘)
for k in 其餘[:800 if flag else 1500]:
    x = negby[k][0]
    train.append({'prompt': x['prompt'], 'completion': x['completion']})
    加['隨機負例'] += 1
log['train'] = len(train)
log['加'] = 加
print('stage0', json.dumps(log['stage0'], ensure_ascii=False)[:1500], 'train', len(train), 加, flush=True)

def run(tag, b, g, bs):
    L = log['jobs'][tag] = {'base': b, 'gpu': g, 'bs': bs}
    try:
        torch.cuda.set_device(g)
        dev = f'cuda:{g}'
        t0 = time.time()
        steps = 3 if SMOKE else math.ceil(EPOCHS * len(train) / bs)
        lr0 = 0.0002
        L.update(steps=steps, lr=lr0)
        tok = tok_of(b)
        with LOAD_LOCK:
            model = AutoModelForCausalLM.from_pretrained(b, torch_dtype=torch.float32).to(dev)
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
        res = gen(model, tok, dev, [r['prompt'] for r in ev])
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
print('done', json.dumps(log, ensure_ascii=False)[:3000], flush=True)
