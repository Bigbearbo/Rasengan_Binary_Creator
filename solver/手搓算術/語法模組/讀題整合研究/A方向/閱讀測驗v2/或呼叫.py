# -*- coding: utf-8 -*-
import hashlib, json, os, random, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
WORKER = '__internal__/worker.py'
CACHE = HERE / '快取_or.jsonl'
帳 = HERE / '算力帳.jsonl'
import importlib.util as _u
_s = _u.spec_from_file_location('隱私篩', '__internal__/隱私篩.py')
PRIV = _u.module_from_spec(_s)
_s.loader.exec_module(PRIV)

def 指紋(模型, 提示, 上限):
    return hashlib.sha256(json.dumps([模型, hashlib.sha256(提示.encode('utf-8')).hexdigest(), 上限], sort_keys=True).encode()).hexdigest()[:24]

def _讀快取():
    d = {}
    if CACHE.exists():
        for l in CACHE.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                d[x['指紋']] = x
    return d
快 = _讀快取()
只快取 = False

class 額度用完(Exception):
    pass
連限 = {}

def 問(模型, 提示, 上限=600):
    ok, p2, why = PRIV.check(提示)
    if not ok:
        return None
    k = 指紋(模型, p2, 上限)
    if k in 快:
        return 快[k]['回']
    if 只快取:
        return None
    for 次 in range(8):
        out = _一次(模型, p2, 上限)
        err = out.get('error') or ''
        if out.get('success') or not ('Another worker' in err or '429' in err or 'Network' in err):
            break
        time.sleep(random.uniform(5, 15) if 'Another worker' in err else random.uniform(15, 40))
        if '429' in err and 次 >= 1:
            break
    if not out.get('success'):
        if any((s in err for s in ('reserve reached', 'daily limit', 'quota unavailable', 'Free quota'))):
            raise 額度用完(err)
        連限[模型] = 連限.get(模型, 0) + 1 if '429' in err else 0
        if 連限[模型] >= 3:
            raise 額度用完(f'{模型} 連續上游限流，停用')
        return None
    連限[模型] = 0
    t = out.get('_全文') or ''
    列 = {'指紋': k, '模型': 模型, '提示雜湊': hashlib.sha256(p2.encode()).hexdigest()[:16], '上限': 上限, '回': t}
    快[k] = 列
    with CACHE.open('a', encoding='utf-8') as f:
        f.write(json.dumps(列, ensure_ascii=False) + '\n')
    return t

def _一次(模型, p2, 上限):
    job = {'model': 模型, 'messages': [{'role': 'user', 'content': p2}], 'max_tokens': 上限, 'data_classification': 'public_or_synthetic', 'reasoning_enabled': False}
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(job, f, ensure_ascii=False)
        jp = f.name
    t0 = time.time()
    try:
        time.sleep(random.uniform(0.5, 2.0))
        r = subprocess.run([sys.executable, '-B', WORKER, jp], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=180)
        out = json.loads((r.stdout or '').strip().splitlines()[-1]) if r.stdout.strip() else {'success': False, 'error': r.stderr[-200:]}
    except Exception as e:
        out = {'success': False, 'error': type(e).__name__}
    finally:
        try:
            os.unlink(jp)
        except OSError:
            pass
    with 帳.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'模型': 模型, '成功': out.get('success'), '秒': round(time.time() - t0, 1), '錯': (out.get('error') or '')[:120], 'usage': out.get('usage'), '時間': time.strftime('%H:%M:%S')}, ensure_ascii=False) + '\n')
    if out.get('success'):
        t = out.get('answer_preview') or ''
        if out.get('preview_truncated') and out.get('result_path'):
            try:
                rec = json.loads(Path(out['result_path']).read_text(encoding='utf-8'))
                t = rec['response']['choices'][0]['message']['content'] or t
            except Exception:
                pass
        out['_全文'] = t
    return out
