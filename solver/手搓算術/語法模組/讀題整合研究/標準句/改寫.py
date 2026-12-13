# -*- coding: utf-8 -*-
import hashlib, json, random, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/三方討論')
import 免費AI池 as pool
import 隱私篩
表 = (HERE / '標準句表_提示.txt').read_text(encoding='utf-8')
CACHE = HERE / '改寫_快取.jsonl'
OR_MODEL = 'nvidia/nemotron-3-ultra-550b-a55b:free'
PROMPT = 'You rewrite ONE sentence of a grade-school math word problem into short STANDARD sentences, so a simple parser can read them.\n\n{table}\n\nRules (strict):\n- Use ONLY the sentence patterns in the table above. Give each output sentence the pattern number it uses.\n- Copy EVERY number from the original sentence exactly (same digits, or the same number word like "three", "half", "twice", "dozen"). Do NOT compute, do NOT add, subtract, multiply or merge numbers. Do NOT introduce any number that is not in the original sentence ("a" / "an" / "each" may stand for one).\n- Replace pronouns (he, she, they, it, her, his) with the real name or noun from the context. Keep the same nouns and units.\n- Keep the same meaning. Do not answer the problem. Do not add facts.\n- One fact per sentence, 1 to 4 sentences. If the sentence cannot be expressed with the table patterns without computing or guessing, return UNKNOWN.\nReturn ONLY JSON: {{"rewrite": [{{"p": <pattern number>, "s": "<sentence>"}}, ...]}}  or  {{"rewrite": "UNKNOWN"}}\n\nContext (previous sentences of the same problem):\n{ctx}\n\nOriginal sentence:\n{sent}'

def 提示(前文, 原句):
    ctx = ' '.join(前文)[-400:] if 前文 else '(none)'
    return PROMPT.format(table=表, ctx=ctx, sent=原句)

def 解析(txt):
    txt = re.sub('<think>.*?</think>', '', txt or '', flags=re.S)
    m = re.search('\\{.*\\}', txt, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
    except Exception:
        return None
    r = d.get('rewrite')
    if isinstance(r, str):
        return 'UNKNOWN' if r.strip().upper().startswith('UNKNOWN') else None
    if isinstance(r, list):
        out = []
        for x in r:
            if isinstance(x, dict) and x.get('s'):
                out.append({'p': x.get('p'), 's': str(x['s']).strip()})
            elif isinstance(x, str):
                out.append({'p': None, 's': x.strip()})
        return out or None
    return None

def _groq(prompt):
    return pool.ask('groq', prompt, max_tokens=900, timeout=60)

def _openrouter(prompt):
    sys.path.insert(0, '__internal__/openrouter-worker')
    import worker
    rec, _ = worker.run({'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 1500, 'model': OR_MODEL, 'data_classification': 'public_or_synthetic'})
    if not rec.get('success'):
        raise RuntimeError(str(rec.get('error'))[:200])
    ch = (rec.get('response') or {}).get('choices') or [{}]
    return (ch[0].get('message') or {}).get('content') or ''
bench = {}

def 叫(prompt):
    for 家 in ('nvidia', 'groq', 'openrouter'):
        if bench.get(家, 0) > time.time():
            continue
        try:
            if 家 == 'nvidia':
                m = random.choice(['nvidia/nemotron-3.5-lightning-30b-a3b', 'z-ai/glm-5.3-flash'])
                return (家, pool.ask('nvidia', prompt, model=m, max_tokens=900, timeout=40, no_think=True))
            if 家 == 'groq':
                return (家, _groq(prompt))
            return (家, _openrouter(prompt))
        except Exception as e:
            bench[家] = time.time() + (30 if 家 == 'nvidia' else 180)
            print(f'   [{家} 失敗 {str(e)[:80]}，停叫 3 分鐘]', flush=True)
    time.sleep(20)
    raise RuntimeError('三家都在停叫')

def 鍵(版, 前文, 原句):
    return hashlib.sha1(f"{版}|{' '.join(前文)}|{原句}".encode('utf-8')).hexdigest()[:16]

def main():
    a = sys.argv[1:]
    樣本 = next((x.split('=', 1)[1] for x in a if x.startswith('--樣本=')))
    出 = next((x.split('=', 1)[1] for x in a if x.startswith('--出=')))
    版 = next((x.split('=', 1)[1] for x in a if x.startswith('--版=')), 'v1')
    前 = next((int(x.split('=', 1)[1]) for x in a if x.startswith('--前=')), None)
    rows = [json.loads(l) for l in open(HERE / 樣本, encoding='utf-8')]
    從 = next((int(x.split('=', 1)[1]) for x in a if x.startswith('--從=')), 0)
    if 前:
        rows = rows[:前]
    rows = rows[從:]
    快 = {}
    if CACHE.exists():
        for l in open(CACHE, encoding='utf-8'):
            r = json.loads(l)
            if not r.get('原文'):
                continue
            快[r['鍵']] = r
    res = []
    n_call = 0
    t0 = time.time()
    for i, r in enumerate(rows, 1):
        k = 鍵(版, r['前文'], r['原句'])
        rec = 快.get(k)
        if rec is None:
            p = 提示(r['前文'], r['原句'])
            ok, _, why = 隱私篩.check(' '.join(r['前文']) + '\n' + r['原句'])
            if not ok:
                rec = {'鍵': k, '家': None, '原文': None, '擋': '隱私篩：' + str(why)}
            else:
                rec = {'鍵': k}
                for 試 in range(6):
                    try:
                        家, txt = 叫(p)
                    except Exception as e:
                        rec['錯誤'] = str(e)[:100]
                        continue
                    rec.update({'家': 家, '原文': txt})
                    rec.pop('錯誤', None)
                    if 解析(txt) is not None:
                        break
                n_call += 1
            快[k] = rec
            with open(CACHE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        out = dict(r)
        out.pop('全句', None) if False else None
        out['改寫'] = 解析(rec.get('原文')) if rec.get('原文') else None
        out['家'] = rec.get('家')
        out['擋'] = rec.get('擋') or rec.get('錯誤')
        res.append(out)
        if i % 10 == 0:
            print(f'  {i}/{len(rows)} 呼叫 {n_call} 次 {time.time() - t0:.0f}s', flush=True)
    (HERE / 出).write_text('\n'.join((json.dumps(x, ensure_ascii=False) for x in res)), encoding='utf-8')
    print('完成', len(res), '呼叫', n_call, '次')
if __name__ == '__main__':
    main()
