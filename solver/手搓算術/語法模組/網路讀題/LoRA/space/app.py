# -*- coding: utf-8 -*-
import base64
import io
import json
import math
import os
import random
import time
import spaces
import torch
import gradio as gr
from peft import LoraConfig, get_peft_model, set_peft_model_state_dict, get_peft_model_state_dict
from safetensors.torch import save as st_save, load as st_load
from transformers import AutoModelForCausalLM, AutoTokenizer
MODEL = os.environ.get('BASE_MODEL', 'Qwen/Qwen2.5-0.5B-Instruct')
tok = AutoTokenizer.from_pretrained(MODEL, padding_side='left')
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
base = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16)
cfg = LoraConfig(r=int(os.environ.get('LORA_R', 16)), lora_alpha=2 * int(os.environ.get('LORA_R', 16)), lora_dropout=0.05, task_type='CAUSAL_LM', target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'])
model = get_peft_model(base, cfg)
model.to('cuda')
STATE = {'data': [], 'step': 0, 'opt': None}

def _enc(row):
    p = tok(row['prompt'], add_special_tokens=False).input_ids
    c = tok(row['completion'], add_special_tokens=False).input_ids + [tok.eos_token_id]
    return (p[-384:], c[:192])

def _adapter_b64():
    sd = {k: v.detach().to('cpu', torch.float32).contiguous() for k, v in get_peft_model_state_dict(model).items()}
    return base64.b64encode(st_save(sd)).decode()

def load_data(payload: str) -> str:
    d = json.loads(payload)
    if not d.get('append'):
        STATE['data'] = []
    STATE['data'] += [_enc(r) for r in d['rows']]
    return json.dumps({'rows': len(STATE['data'])})

@spaces.GPU(duration=240)
def train_chunk(payload: str) -> str:
    try:
        d = json.loads(payload)
        t0 = time.time()
        if d.get('adapter'):
            set_peft_model_state_dict(model, st_load(base64.b64decode(d['adapter'])))
        STATE['step'] = int(d.get('start_step', 0))
        params = [p for p in model.parameters() if p.requires_grad]
        opt = torch.optim.AdamW(params, lr=float(d.get('lr', 0.0002)), weight_decay=0.0)
        total = int(d.get('total_steps', 1000))
        bs = int(d.get('bs', 16))
        rng = random.Random(int(d.get('seed', 354)) + STATE['step'])
        model.train()
        losses = []
        for _ in range(int(d.get('steps', 100))):
            if time.time() - t0 > float(d.get('budget_s', 200)):
                break
            batch = rng.sample(STATE['data'], min(bs, len(STATE['data'])))
            L = max((len(p) + len(c) for p, c in batch))
            ids = torch.full((len(batch), L), tok.pad_token_id)
            lab = torch.full((len(batch), L), -100)
            att = torch.zeros((len(batch), L), dtype=torch.long)
            for i, (p, c) in enumerate(batch):
                x = p + c
                ids[i, :len(x)] = torch.tensor(x)
                lab[i, len(p):len(x)] = torch.tensor(c)
                att[i, :len(x)] = 1
            s = STATE['step']
            lr = float(d.get('lr', 0.0002)) * min(1, (s + 1) / 30) * 0.5 * (1 + math.cos(math.pi * min(s, total) / total))
            for g in opt.param_groups:
                g['lr'] = lr
            out = model(input_ids=ids.cuda(), attention_mask=att.cuda(), labels=lab.cuda())
            out.loss.backward()
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            opt.step()
            opt.zero_grad(set_to_none=True)
            STATE['step'] += 1
            losses.append(float(out.loss))
        return json.dumps({'step': STATE['step'], 'loss': sum(losses) / max(1, len(losses)), 'n': len(losses), 'secs': round(time.time() - t0, 1), 'adapter': _adapter_b64()})
    except Exception as e:
        return json.dumps({'error': str(e)[:300]})

@spaces.GPU(duration=120)
def generate(payload: str) -> str:
    try:
        d = json.loads(payload)
        if d.get('adapter'):
            set_peft_model_state_dict(model, st_load(base64.b64decode(d['adapter'])))
        model.eval()
        res = []
        P = d['prompts']
        for i in range(0, len(P), 32):
            enc = tok(P[i:i + 32], return_tensors='pt', padding=True, add_special_tokens=False).to('cuda')
            with torch.no_grad():
                out = model.generate(**enc, max_new_tokens=int(d.get('max_new_tokens', 160)), do_sample=False, pad_token_id=tok.pad_token_id)
            res += tok.batch_decode(out[:, enc['input_ids'].shape[1]:], skip_special_tokens=True)
        return json.dumps(res, ensure_ascii=False)
    except Exception as e:
        return json.dumps({'error': str(e)[:300]})
with gr.Blocks() as demo:
    i = gr.Textbox()
    o = gr.Textbox()
    gr.Button('load').click(load_data, i, o, api_name='load_data')
    gr.Button('train').click(train_chunk, i, o, api_name='train_chunk')
    gr.Button('gen').click(generate, i, o, api_name='generate')
demo.launch()
