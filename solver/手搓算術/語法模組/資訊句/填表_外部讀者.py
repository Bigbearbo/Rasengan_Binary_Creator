# -*- coding: utf-8 -*-
from __future__ import annotations
import concurrent.futures as cf
import json
import re
import sys
import threading
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/ZeroGPU')
import 填表讀題 as T
import 填表_Qwen as QW
D = T.OUTD
OUT = D / 'result_外部讀者.json'
MODELS = {'groq': 'openai/gpt-oss-120b', 'openrouter': 'nvidia/nemotron-3-ultra-550b-a55b:free'}
並行 = {'groq': 1, 'openrouter': 1}
間隔 = {'groq': 32, 'openrouter': 0}
_stop = threading.Event()

def path(name):
    return D / f'{name}_第1輪_回覆.jsonl'

def call(name, prompt):
    if name == 'groq':
        import urllib.request
        import 免費AI池 as pool
        body = json.dumps({'model': MODELS['groq'], 'max_tokens': 4000, 'reasoning_effort': 'low', 'messages': [{'role': 'user', 'content': prompt}]}).encode()
        r = urllib.request.Request(pool.base_url('groq') + '/chat/completions', data=body, headers={'Authorization': 'Bearer ' + pool.load('groq'), 'Content-Type': 'application/json', 'User-Agent': 'free-pool/1.0'})
        resp = urllib.request.urlopen(r, timeout=120)
        d = json.load(resp)
        try:
            u = d.get('usage') or {}
            with open(Path(pool.HERE) / '免費AI池-用量.jsonl', 'a', encoding='utf-8') as f:
                f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M:%S'), '服務': 'groq', '模型': MODELS['groq'], 'tokens': u.get('total_tokens'), 'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens')}, ensure_ascii=False) + '\n')
            pool.write_usage('groq', resp.headers)
        except (OSError, ValueError):
            pass
        return d['choices'][0]['message']['content'] or ''
    sys.path.insert(0, '__internal__/openrouter-worker')
    import worker
    rec, _ = worker.run({'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 2500, 'model': MODELS[name], 'data_classification': 'public_or_synthetic'})
    if not rec.get('success'):
        raise RuntimeError(str(rec.get('error'))[:200])
    ch = (rec.get('response') or {}).get('choices') or [{}]
    return (ch[0].get('message') or {}).get('content') or ''

def cmd_讀(name):
    import zerogpu
    chk = zerogpu._privacy()
    side = QW._setup()
    done = QW._load(path(name))
    keys = [k for k in side['題'] if k not in done and chk(side['題'][k]['q'])[0]]
    lock = threading.Lock()
    info = {'停在': None, '原因': None, '成功': 0, '失敗': 0}

    def one(i, k):
        if _stop.is_set():
            return
        time.sleep(間隔[name])
        if _stop.is_set():
            return
        p = QW.prompt1(T.出表(side['題'][k]['q']))
        try:
            t = call(name, p)
        except Exception as e:
            s = str(e)
            with lock:
                info['失敗'] += 1
                if '429' in s or 'limit' in s.lower() or 'quota' in s.lower() or ('reserve' in s.lower()):
                    _stop.set()
                    info['停在'], info['原因'] = (f'第 {i + 1} 題（{k}）', s[:160])
            return
        t = re.sub('<think>.*?</think>', '', t or '', flags=re.S).strip()
        with lock:
            info['成功'] += 1
            with open(path(name), 'a', encoding='utf-8') as f:
                f.write(json.dumps({'key': k, 'reply': t}, ensure_ascii=False) + '\n')
            if info['成功'] % 20 == 0:
                print(name, info['成功'], flush=True)
    t0 = time.time()
    with cf.ThreadPoolExecutor(並行[name]) as ex:
        list(ex.map(lambda a: one(*a), enumerate(keys)))
    info['秒'] = round(time.time() - t0)
    d = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    d.setdefault('呼叫', {})[name] = info | {'模型': MODELS[name], '待讀': len(keys)}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(name, info)

def cmd_判():
    side = QW._setup()
    T.動作正規化開 = False
    d = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    runs = {}
    for name in MODELS:
        rep = QW._load(path(name))
        res = QW._run(side, {k: rep.get(k) for k in side['題']})
        runs[name] = res
        if any(('{' in (v or '') for v in rep.values())):
            runs[name + '（回覆去大括號）'] = QW._run(side, {k: rep[k].replace('{', '').replace('}', '') if rep.get(k) else None for k in side['題']})
    tabs = {}
    for name, res in runs.items():
        tab, met = QW._judge_all(side, res)
        tabs[name] = {'統計': tab, '指標': met, '有回覆': sum((r['status'] != '沒回' for r in res.values()))}
        d[f'{name}逐題'] = res
    import 填表第2輪 as P2
    for name, res in runs.items():
        d[f'原因表_{name}'] = P2.原因表(res)[:12]
    d['並排'] = tabs | {'GPT（同版重編，同義詞層關）': '原題 27/6/117、變形 6/0/11', 'Qwen3-8B（同版，同義詞層關）': '原題 1/10/139、變形 0/0/17'}
    T.動作正規化開 = True
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(d['並排'], ensure_ascii=False))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == '讀':
        cmd_讀(sys.argv[2])
    else:
        cmd_判()
