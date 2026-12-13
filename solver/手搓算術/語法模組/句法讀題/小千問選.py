# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import sys
import time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
MODEL = '__internal__/Qwen3-0.6B'
FACT = {'have': 'someone or something has / there are an amount (a state)', 'change': "an owner's own amount goes up or down (eats, loses, finds, gets, makes, uses)", 'transfer': 'one person gives an amount to another person', 'buy': 'buying a number of items at a price', 'sell': 'selling a number of items at a price', 'rate': 'an amount per unit (per hour, a day, each box holds 6)', 'price': 'one item costs an amount of money', 'duration': 'doing an activity for a length of time', 'times': 'k times as many / as much as another (twice, half as many)', 'differ': 'N more / fewer / less than another', 'pergroup': 'N items in each group or container', 'quantity': 'a bare amount with no owner', 'unread': 'none of these fits'}
ASK = {'have': 'how many / how much does one owner have (left, now)', 'partof': 'the total of several owners or kinds together (altogether, in total, combined)', 'differ': 'how many more / fewer one has than another', 'quantity': 'an amount reached through rates or earnings (how much did she earn, how many in 5 hours)', 'unread': 'none of these fits'}

def prompt(tok, sent, clause, is_q):
    opts = ASK if is_q else FACT
    lines = '\n'.join((f'{k}: {v}' for k, v in opts.items()))
    task = 'This is the question of a math word problem. Which concept does the question ask for?' if is_q else 'Which concept describes the math fact in the clause of a math word problem?'
    msg = f'{task}\nConcepts:\n{lines}\n\nSentence: {sent}\nClause: {clause}\nAnswer with exactly one concept word from the list.'
    text = tok.apply_chat_template([{'role': 'user', 'content': msg}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    return (text, list(opts))

@torch.no_grad()
def choose(tok, m, text, opts):
    import copy
    p_ids = torch.tensor([tok(text, add_special_tokens=False)['input_ids']], device=m.device)
    out = m(input_ids=p_ids, use_cache=True, logits_to_keep=1)
    first = torch.log_softmax(out.logits[0, -1].float(), -1)
    scores = []
    for o in opts:
        o_ids = tok(o, add_special_tokens=False)['input_ids']
        s = first[o_ids[0]].item()
        if len(o_ids) > 1:
            pkv = copy.deepcopy(out.past_key_values)
            r = m(input_ids=torch.tensor([o_ids[:-1]], device=m.device), past_key_values=pkv, use_cache=True)
            lp = torch.log_softmax(r.logits[0].float(), -1)
            s += sum((lp[j, o_ids[j + 1]].item() for j in range(len(o_ids) - 1)))
        scores.append(s)
    best = max(range(len(opts)), key=lambda i: scores[i])
    return (opts[best], {o: round(s, 3) for o, s in zip(opts, scores)})

@torch.no_grad()
def choose_batch_old(tok, m, text, opts):
    p_ids = tok(text, add_special_tokens=False)['input_ids']
    seqs, spans = ([], [])
    for o in opts:
        o_ids = tok(o, add_special_tokens=False)['input_ids']
        seqs.append(p_ids + o_ids)
        spans.append((len(p_ids), len(p_ids) + len(o_ids)))
    L = max((len(s) for s in seqs))
    pad = tok.pad_token_id if tok.pad_token_id is not None else 0
    ids = torch.full((len(seqs), L), pad, dtype=torch.long)
    att = torch.zeros((len(seqs), L), dtype=torch.long)
    for i, s in enumerate(seqs):
        ids[i, :len(s)] = torch.tensor(s)
        att[i, :len(s)] = 1
    ids, att = (ids.to(m.device), att.to(m.device))
    hid = m.model(input_ids=ids, attention_mask=att).last_hidden_state
    scores = []
    for i, (a, b) in enumerate(spans):
        h = hid[i, a - 1:b - 1]
        lp = torch.log_softmax(m.lm_head(h).float(), -1)
        scores.append(sum((lp[j, ids[i, a + j]].item() for j in range(b - a))))
    best = max(range(len(opts)), key=lambda i: scores[i])
    return (opts[best], {o: round(s, 3) for o, s in zip(opts, scores)})

def main():
    dst = Path(sys.argv[1])
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    m = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, device_map={'': 0}, local_files_only=True)
    m.eval()
    print('pid', os.getpid(), '載入完成', flush=True)
    out = []
    t0 = time.time()
    for path in sys.argv[2:]:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        for e in data['題']:
            for c in e['子句']:
                if not (c.get('數量') or c.get('問句')):
                    continue
                t1 = time.time()
                text, opts = prompt(tok, c['原文'], c['子句'], bool(c.get('問句')))
                con, sc = choose(tok, m, text, opts)
                out.append({'id': e['id'], 'n': c['n'], 'k': c['k'], '子句': c['子句'], '問句': bool(c.get('問句')), '概念': con, '分數': sc, '秒': round(time.time() - t1, 3)})
        print(path, len(out), round(time.time() - t0, 1), flush=True)
    meta = {'模型': 'Qwen3-0.6B（__internal__/Qwen3-0.6B，fp16，GPU）', '子句數': len(out), '總秒': round(time.time() - t0, 1), '每子句秒': round((time.time() - t0) / max(1, len(out)), 3), 'GPU最大MB': round(torch.cuda.max_memory_allocated() / 2 ** 20)}
    dst.write_text(json.dumps({'meta': meta, '選擇': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(meta, ensure_ascii=False))
if __name__ == '__main__':
    main()
