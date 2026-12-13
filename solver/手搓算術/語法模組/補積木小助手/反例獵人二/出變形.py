# -*- coding: utf-8 -*-
import json, os, re, sys, time, random, importlib.util, subprocess, tempfile
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/ZeroGPU')
G = Path('__internal__/語法模組')
sys.path.insert(0, str(G))
from 取題 import 開發題
spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
_p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(_p)
check = _p.check
種 = ['換數字（全部數字換成別的小整數，結果仍是整數）', '換人名並讓所求主人不在事實裡（問的人是故事裡沒給任何量的另一個人，正解是『無法求』）', '換單位（例如把小時改分鐘、天改週，讓所求單位跟事實單位不同，需要換算）', '加一個干擾量（加一句無關的數字事實，不影響答案）', '改問法（改成問差、問總和、問一共花多少、問剩多少或問原本多少，卡的 ask 只寫問什麼）']

def 載卡():
    with open(os.environ['OKJSON'], encoding='utf-8') as f:
        ok = set(json.load(f))
    return {row['題號']: row['卡'] for row in 開發題() if row['題號'].startswith('train-') and row['題號'] in ok}

def 提示(卡, ks):
    kinds = '\n'.join((f'{i + 1}. {種[k]}' for i, k in enumerate(ks)))
    return "Below is a grade-school math word problem written as a 'card' (one fact per line, each line ends with the original English sentence in quotes and #sentence-number; the ask(...) line only says WHAT is asked).\n\n" + '\n'.join(卡) + f'\n\nWrite {len(ks)} VARIANTS of this problem, one per kind:\n{kinds}\nEach variant needs a full new card in EXACTLY the same line format (keep every fact on its own line with its English sentence, keep ask(...) last, keep #常識 lines for common-sense facts like have(hour, minute, 60, -) #常識).\nAlso give "expr": a plain Python arithmetic expression (numbers only, + - * / and parentheses) that computes the correct final answer from the story; or the string "REFUSE" if the asked person has no quantity in the story.\nReturn ONLY a JSON array of objects: {{"kind": int, "problem": str, "card": [str,...], "expr": str}}. No markdown.'

def 呼叫(src, p):
    if src == 'nim':
        import 免費AI池 as pool
        return pool.ask('nvidia', p, model='minimaxai/minimax-m3.1-flash', max_tokens=6000, timeout=240, no_think=True)
    if src == 'groq':
        import 免費AI池 as pool
        return pool.ask('groq', p, model='openai/gpt-oss-20b', max_tokens=5000, timeout=120)
    if src == 'or':
        job = {'model': 'nvidia/nemotron-3-ultra-550b-a55b:free', 'max_tokens': 4096, 'data_classification': 'public_or_synthetic', 'messages': [{'role': 'user', 'content': p}]}
        jf = os.path.join(tempfile.gettempdir(), f'orjob_{os.getpid()}.json')
        json.dump(job, open(jf, 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, '-X', 'utf8', '__internal__/worker.py', jf], capture_output=True, timeout=300)
        o = json.loads(r.stdout.decode('utf-8').strip().splitlines()[-1])
        if not o.get('success'):
            raise RuntimeError(o.get('error'))
        return json.load(open(o['result_path'], encoding='utf-8'))['response']['choices'][0]['message']['content']
    raise ValueError(src)

def 解(t):
    m = re.search('\\[.*\\]', t, re.S)
    return json.loads(m.group(0))

def main():
    src, a, b = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    R = 載卡()
    ids = sorted(R)
    random.Random(1202).shuffle(ids)
    ids = ids[a:b]
    if not ids:
        print(src, '收', 0, flush=True)
        return
    out = os.path.join(HERE, '變形原題.jsonl')
    if src == 'zgpu':
        import zerogpu
        ps, meta = ([], [])
        for t in ids:
            ks = random.sample(range(5), 2)
            ps.append(提示(R[t], ks))
            meta.append((t, ks))
        outs, sk = zerogpu.ask_batch(ps, max_new_tokens=1800)
        res = list(zip(meta, outs))
    else:
        res = []
        for t in ids:
            ks = random.sample(range(5), 3)
            p = 提示(R[t], ks)
            ok, p2, why = check(p)
            if not ok:
                print('隱私篩擋', t, why)
                continue
            for 試 in range(2):
                try:
                    res.append(((t, ks), 呼叫(src, p2)))
                    break
                except Exception as e:
                    print(src, t, '重試', type(e).__name__, str(e)[:80], flush=True)
                    time.sleep(random.uniform(5, 10))
            time.sleep(random.uniform(3, 5))
    n = 0
    for (t, ks), txt in res:
        if not txt:
            continue
        try:
            arr = 解(txt)
        except Exception:
            print('解析失敗', t)
            continue
        with open(out, 'a', encoding='utf-8') as f:
            for i, x in enumerate(arr):
                if isinstance(x, dict) and x.get('card') and (x.get('expr') is not None):
                    f.write(json.dumps({'來源': src, '原題': t, '種': 種[ks[min(i, len(ks) - 1)]][:6], '題': x.get('problem'), '卡': x['card'], 'expr': str(x['expr'])}, ensure_ascii=False) + '\n')
                    n += 1
    print(src, '收', n, flush=True)
main()
