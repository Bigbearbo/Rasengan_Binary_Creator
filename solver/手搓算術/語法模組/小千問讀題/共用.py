# -*- coding: utf-8 -*-
import copy
import json
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
BASE = Path('__internal__/Qwen3-0.6B')
WOUT = Path('__internal__/小千問LoRA讀題')
HERE = Path(__file__).resolve().parent
DATA = HERE / '資料.json'

def load_data():
    return json.loads(DATA.read_text(encoding='utf-8'))

def user_msg(sents):
    return '\n'.join((f'#{i} {s}' for i, s in enumerate(sents, 1))) + '\nAnswer:'

def prefix_text(system):
    return f'<|im_start|>system\n{system}<|im_end|>\n'

def rest_text(sents):
    return f'<|im_start|>user\n{user_msg(sents)}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'

def load(adapter=None, train=False):
    tk = AutoTokenizer.from_pretrained(BASE)
    m = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.float16, device_map='cuda')
    if adapter:
        from peft import PeftModel
        m = PeftModel.from_pretrained(m, str(adapter), is_trainable=train)
    return (tk, m)

@torch.no_grad()
def prefix_cache(tk, m, system):
    ids = tk(prefix_text(system), return_tensors='pt').input_ids.cuda()
    ctx = m.disable_adapter() if hasattr(m, 'disable_adapter') else _null()
    with ctx:
        out = m(input_ids=ids, use_cache=True)
    return (ids.shape[1], out.past_key_values)

class _null:

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

@torch.no_grad()
def generate(tk, m, plen, pkv, sents, temperature=0.0, max_new=420, seed=None):
    cache = copy.deepcopy(pkv)
    ids = tk(rest_text(sents), return_tensors='pt', add_special_tokens=False).input_ids.cuda()
    eos = tk.convert_tokens_to_ids('<|im_end|>')
    g = torch.Generator(device='cuda')
    if seed is not None:
        g.manual_seed(seed)
    out_ids = []
    pos = plen
    cur = ids
    for _ in range(max_new):
        L = cur.shape[1]
        o = m(input_ids=cur, past_key_values=cache, use_cache=True, cache_position=torch.arange(pos, pos + L, device='cuda'), logits_to_keep=1)
        pos += L
        cache = o.past_key_values
        logit = o.logits[0, -1].float()
        if temperature and temperature > 0:
            p = torch.softmax(logit / temperature, -1)
            nxt = int(torch.multinomial(p, 1, generator=g))
        else:
            nxt = int(logit.argmax())
        if nxt == eos:
            break
        out_ids.append(nxt)
        cur = torch.tensor([[nxt]], device='cuda')
    return (tk.decode(out_ids, skip_special_tokens=True).strip(), len(out_ids))
