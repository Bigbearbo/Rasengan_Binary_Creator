# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import base64
import json
import sys
import time
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, '__internal__/ZeroGPU')
import 共用 as C
from 匯出資料 import 指令
SPACE = 'Bigbearbo/reader-lora'
WD = Path('__internal__/網路讀題')

def client():
    from gradio_client import Client
    from huggingface_hub import get_token
    return Client(SPACE, hf_token=get_token())

def _rec(n, secs, ok, err=''):
    import zerogpu
    zerogpu._record(n, secs, ok, err)

def cmd_train(a):
    cl = client()
    rows = [json.loads(x) for x in (HERE / f'資料_{a.組}_train.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    for i in range(0, len(rows), 2000):
        r = cl.predict(json.dumps({'rows': rows[i:i + 2000], 'append': i > 0}, ensure_ascii=False), api_name='/load_data')
        print('load', r, flush=True)
    out = WD / f'lora_{a.組}'
    out.mkdir(parents=True, exist_ok=True)
    ck = out / 'adapter.b64'
    meta_f = out / '進度.json'
    meta = json.loads(meta_f.read_text(encoding='utf-8')) if meta_f.exists() else {'step': 0, 'gpu秒': 0, 'log': []}
    adapter = ck.read_text() if ck.exists() else None
    while meta['step'] < a.總步 and meta['gpu秒'] < a.GPU秒上限:
        t0 = time.time()
        p = {'steps': min(a.每段, a.總步 - meta['step']), 'bs': a.bs, 'lr': a.lr, 'total_steps': a.總步, 'start_step': meta['step'], 'adapter': adapter, 'budget_s': 200}
        r = json.loads(cl.predict(json.dumps(p), api_name='/train_chunk'))
        secs = time.time() - t0
        if 'error' in r:
            _rec(0, secs, False, r['error'])
            print('錯', r['error'], flush=True)
            break
        _rec(r['n'], r['secs'], True)
        adapter = r.pop('adapter')
        ck.write_text(adapter)
        meta['step'] = r['step']
        meta['gpu秒'] += r['secs']
        meta['log'].append(r)
        meta_f.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
        print(r, f"累計 GPU {meta['gpu秒']:.0f}s", flush=True)

def cmd_eval(a):
    cl = client()
    adapter = (WD / f'lora_{a.組}' / 'adapter.b64').read_text()
    rt = json.loads((C.HERE / '真題配對.json').read_text(encoding='utf-8'))['題']
    ext = C.外部167()
    probs = [(k, C.sentences(v['q'])) for k, v in ext.items()] + [(pid, d['句']) for pid, d in rt.items() if d['切'] == 'test']
    ins, where = ([], [])
    for key, sents in probs:
        for n in range(1, len(sents) + 1):
            ins.append(指令 + C.輸入(sents, n) + '\nInfo:')
            where.append((key, n))
    outs = []
    for i in range(0, len(ins), 256):
        t0 = time.time()
        r = json.loads(cl.predict(json.dumps({'prompts': ins[i:i + 256], 'max_new_tokens': 160, 'adapter': adapter}, ensure_ascii=False), api_name='/generate'))
        _rec(len(ins[i:i + 256]), time.time() - t0, not isinstance(r, dict))
        if isinstance(r, dict):
            raise SystemExit(r['error'])
        outs += [x.strip() for x in r]
    lines = {}
    for (key, n), o in zip(where, outs):
        lines.setdefault(key, []).extend(((n, b) for b in C.拆行(o)))
    res = {key: C.評(sents, lines.get(key, [])) for key, sents in probs}
    G = C.gold()
    c = {'外部原題150': Counter(), '外部變形17': Counter(), '真題test切': Counter()}
    for key, (st, v, why) in res.items():
        if key in ext:
            g = ext[key]['標答'] if ext[key]['批'] == '變形' else G[key]
            c['外部變形17' if ext[key]['批'] == '變形' else '外部原題150'][C.judge(st, v, g)] += 1
        else:
            c['真題test切'][C.judge(st, v, G[key])] += 1
    doc = {'作者': C.WHO, '組': a.組, 'Space': SPACE, '整題': {k: dict(v) for k, v in c.items()}, '逐句輸出': {f'{k}#{n}': o for (k, n), o in zip(where, outs)}}
    (HERE / f'結果_LoRA_{a.組}.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(doc['整題'], ensure_ascii=False))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['訓', '評'])
    ap.add_argument('--組', default='混')
    ap.add_argument('--總步', type=int, default=1200)
    ap.add_argument('--每段', type=int, default=150)
    ap.add_argument('--bs', type=int, default=16)
    ap.add_argument('--lr', type=float, default=0.0002)
    ap.add_argument('--GPU秒上限', type=float, default=900)
    a = ap.parse_args()
    {'訓': cmd_train, '評': cmd_eval}[a.cmd](a)
if __name__ == '__main__':
    main()
