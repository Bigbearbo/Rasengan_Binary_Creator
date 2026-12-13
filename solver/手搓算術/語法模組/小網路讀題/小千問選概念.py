# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import sys
import time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '句法讀題'))
import 小千問選 as Q
FACT = {'have': 'someone or something has / there are an amount (a state)', 'change': "an owner's own amount goes up or down (eats, loses, finds, gets, makes, uses)", 'transfer': 'one person gives an amount to another person', 'buy': 'buying a number of items at a price', 'sell': 'selling a number of items at a price', 'cost': 'spending an amount of money on something', 'rate': 'an amount per unit (per hour, a day, each box holds 6)', 'price': 'one item costs an amount of money', 'duration': 'doing an activity for a length of time', 'times': 'k times as many / as much as another (twice, half as many)', 'differ': 'N more / fewer / less than another', 'share': 'a fraction or percent of a whole (40% of her income)', 'each': 'each one of a group gets / gives an amount', 'partof': 'a whole made of several named parts', 'quantity': 'a bare amount with no owner', 'none': 'no math fact in this clause'}
ASK = {'ask:have': 'how many / how much does one owner have (left, now)', 'ask:partof': 'the total of several owners or kinds together (altogether, in total, combined)', 'ask:differ': 'how many more / fewer one has than another', 'ask:quantity': 'an amount reached through rates or earnings (how much did she earn, how many in 5 hours)', 'none': 'none of these fits'}

def prompt(tok, sent, clause, is_q):
    opts = ASK if is_q else FACT
    lines = '\n'.join((f"{k.replace('ask:', '')}: {v}" for k, v in opts.items()))
    task = 'This is the question of a math word problem. Which concept does the question ask for?' if is_q else 'Which concept describes the math fact in the clause of a math word problem?'
    msg = f'{task}\nConcepts:\n{lines}\n\nSentence: {sent}\nClause: {clause}\nAnswer with exactly one concept word from the list.'
    text = tok.apply_chat_template([{'role': 'user', 'content': msg}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    return (text, list(opts))

def main():
    d = json.loads((HERE / '資料.json').read_text(encoding='utf-8'))
    tok = AutoTokenizer.from_pretrained(Q.MODEL, local_files_only=True)
    m = AutoModelForCausalLM.from_pretrained(Q.MODEL, dtype=torch.float16, device_map={'': 0}, local_files_only=True)
    m.eval()
    print('pid', os.getpid(), '載入完成', flush=True)
    out = []
    t0 = time.time()
    nq = 0
    for p in d['題']:
        if p['切'] not in ('調參', '驗收'):
            continue
        rows = {r['n']: r for r in p['列']}
        for s in p['樣本']:
            row = rows[s['n']]
            ct = [t for t in row['tok'] if t['子句'] == s['k']]
            has_num = any((t['槽'] == '〈數〉' or t['值'] is not None for t in ct))
            is_q = row['原句'].rstrip().endswith('?') and any((t['原形'] in ('how', 'what', 'which') for t in ct))
            rec = {'id': p['id'], '切': p['切'], 'n': s['n'], 'k': s['k'], '金概念': s['概念']}
            if not has_num and (not is_q):
                rec.update(概念='none', 來源='前端（沒數、不是問句）')
            else:
                clause = ' '.join((t['原字'] for t in ct))
                t1 = time.time()
                text, opts = prompt(tok, row['原句'], clause, is_q)
                con, sc = Q.choose(tok, m, text, [o.replace('ask:', '') for o in opts])
                con = 'ask:' + con if is_q and con != 'none' else con
                rec.update(概念=con, 分數=sc, 秒=round(time.time() - t1, 3), 來源='小千問')
                nq += 1
            out.append(rec)
        if len(out) % 100 < 6:
            print(len(out), nq, round(time.time() - t0, 1), flush=True)
    meta = {'模型': 'Qwen3-0.6B（__internal__/Qwen3-0.6B，fp16，GPU）', '子句數': len(out), '送小千問': nq, '總秒': round(time.time() - t0, 1), 'GPU最大MB': round(torch.cuda.max_memory_allocated() / 2 ** 20)}
    (HERE / '小千問選擇.json').write_text(json.dumps({'meta': meta, '選擇': out}, ensure_ascii=False, indent=0), encoding='utf-8')
    print(json.dumps(meta, ensure_ascii=False))
if __name__ == '__main__':
    main()
