# -*- coding: utf-8 -*-
import argparse, json, os, random, re, sys, time, urllib.error, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/openrouter-worker')
sys.path.insert(0, '__internal__/三方討論')
import 隱私篩
停叫秒 = 600

def groq(prompt, model, cap):
    import 免費AI池 as P
    body = {'model': model, 'max_tokens': cap, 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0}
    if model.startswith('qwen/'):
        body['reasoning_effort'] = 'none'
    elif model.startswith('openai/gpt-oss'):
        body['reasoning_effort'] = 'low'
        body['include_reasoning'] = False
    r = urllib.request.Request('https://api.groq.com/openai/v1/chat/completions', data=json.dumps(body).encode(), headers={'Authorization': 'Bearer ' + P.load('groq'), 'Content-Type': 'application/json', 'User-Agent': 'free-pool/1.0'})
    resp = urllib.request.urlopen(r, timeout=90)
    d = json.load(resp)
    u = d.get('usage') or {}
    try:
        with open(os.path.join(os.path.dirname(P.__file__), '免費AI池-用量.jsonl'), 'a', encoding='utf-8') as f:
            f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M:%S'), '服務': 'groq', '模型': model, 'tokens': u.get('total_tokens'), 'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens'), '誰': 'Claude代跑閱讀測驗'}, ensure_ascii=False) + '\n')
        P.write_usage('groq', resp.headers)
    except (OSError, ValueError):
        pass
    c = d['choices'][0]
    return (c['message'].get('content') or '', c.get('finish_reason'), u)

def openrouter(prompt, model, cap):
    import worker
    time.sleep(random.uniform(1.0, 3.0))
    rec, path = worker.run({'messages': [{'role': 'user', 'content': prompt}], 'model': model, 'max_tokens': cap, 'data_classification': 'public_or_synthetic', 'reasoning_enabled': False})
    if not rec.get('success'):
        raise RuntimeError(rec.get('error') or 'openrouter 失敗')
    resp = rec['response']
    c = (resp.get('choices') or [{}])[0]
    return (c.get('message', {}).get('content') or '', c.get('finish_reason'), resp.get('usage'))

def nvidia(prompt, model, cap):
    import 免費AI池 as P
    time.sleep(random.uniform(1.0, 3.0))
    return (P.ask('nvidia', prompt, model=model, max_tokens=cap, timeout=150) or '', None, None)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd')
    ap.add_argument('inp')
    ap.add_argument('out')
    ap.add_argument('--家', required=True, choices=['groq', 'openrouter', 'nvidia'])
    ap.add_argument('--模型', required=True)
    ap.add_argument('--起', type=int, default=0)
    ap.add_argument('--迄', type=int, default=10 ** 9)
    ap.add_argument('--max', type=int, default=None)
    ap.add_argument('--上限', type=int, default=10 ** 9, help='這次最多叫幾次')
    a = ap.parse_args()
    rows = [json.loads(l) for l in Path(a.inp).read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    ids = list(dict.fromkeys((r['id'] for r in rows)))
    pick = set(ids[a.起:a.迄])
    out = Path(a.out)
    raw = out.with_name(out.stem + '_原始.jsonl')
    done = set()
    if out.exists():
        done = {json.loads(l)['key'] for l in out.read_text(encoding='utf-8').splitlines() if l.strip()}
    fn = {'groq': groq, 'openrouter': openrouter, 'nvidia': nvidia}[a.家]
    n = 0
    for r in rows:
        key = r.get('key') or r['id']
        if r['id'] not in pick or key in done:
            continue
        if n >= a.上限:
            break
        ok, text, why = 隱私篩.check(r['prompt'], max_len=12000)
        if not ok or text != r['prompt']:
            print('隱私篩不送', key, why, flush=True)
            continue
        fails = 0
        while True:
            try:
                if a.家 == 'groq':
                    time.sleep(random.uniform(2.5, 5.0))
                t0 = time.time()
                content, fin, usage = fn(r['prompt'], a.模型, a.max or r.get('max_tokens') or 24)
                break
            except Exception as e:
                fails += 1
                msg = str(e)[:300]
                if isinstance(e, urllib.error.HTTPError):
                    try:
                        msg = f'HTTP {e.code} ' + e.read().decode('utf-8', 'replace')[:300]
                    except Exception:
                        pass
                print(f'失敗 {key}（第 {fails} 次）：{msg}', flush=True)
                if fails >= 3 or 'daily limit' in msg.lower() or 'reserve' in msg.lower():
                    print('停止', flush=True)
                    return
                time.sleep(停叫秒)
        n += 1
        ans = re.sub('<think>.*?</think>', '', content, flags=re.S).strip()
        with raw.open('a', encoding='utf-8') as f:
            f.write(json.dumps({'key': key, '家': a.家, '模型': a.模型, 'finish': fin, 'usage': usage, 'content': content, '秒': round(time.time() - t0, 2)}, ensure_ascii=False) + '\n')
        with out.open('a', encoding='utf-8') as f:
            f.write(json.dumps({'key': key, 'answer': ans, '家': a.家, '模型': a.模型}, ensure_ascii=False) + '\n')
        if n % 25 == 0:
            print(f'{a.家} 已叫 {n}', flush=True)
    print(f'{a.家} 完成，這次叫 {n}', flush=True)
if __name__ == '__main__':
    main()
