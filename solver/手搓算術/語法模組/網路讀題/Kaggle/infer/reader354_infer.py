# -*- coding: utf-8 -*-
import glob
import json
import os
import subprocess
import sys
import time
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'peft'], check=False)
subprocess.run([sys.executable, '-m', 'pip', 'uninstall', '-y', '-q', 'torchao'], check=False)
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer
T0 = time.time()
BASE = 'Qwen/Qwen2.5-0.5B-Instruct'
OUT = '/kaggle/working'
src = os.path.dirname(glob.glob('/kaggle/input/**/eval_rewrite.jsonl', recursive=True)[0])
ev = [json.loads(x) for x in open(os.path.join(src, 'eval_rewrite.jsonl'), encoding='utf-8') if x.strip()]
tok = AutoTokenizer.from_pretrained(BASE, padding_side='left')
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.float32).cuda()
model = PeftModel.from_pretrained(model, src)
model.eval()

@torch.no_grad()
def gen(prompts, sample=False, bs=32):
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
g1 = gen([r['prompt'] for r in ev])
g2 = gen([r['prompt'] for r in ev], sample=True)
with open(f'{OUT}/eval_pred.jsonl', 'w', encoding='utf-8') as f:
    for r, a, b in zip(ev, g1, g2):
        f.write(json.dumps({'set': r['set'], 'key': r['key'], 'n': r['n'], 'greedy': a[0], 'conf': a[1], 'conf_min': a[2], 'sample': b[0]}, ensure_ascii=False) + '\n')
log = {'base': BASE, 'adapter': 'v1 (reader354-lora)', '句': len(ev), 'total_secs': round(time.time() - T0), 'gpu': torch.cuda.get_device_name(0)}
json.dump(log, open(f'{OUT}/log.json', 'w'), ensure_ascii=False, indent=1)
print('done', log, flush=True)
