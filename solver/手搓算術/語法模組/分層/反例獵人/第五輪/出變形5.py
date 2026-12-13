# -*- coding: utf-8 -*-
import json, os, re, sys, time, random, importlib.util, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '__internal__/ai-call')
spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
_p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(_p)
check = _p.check
種 = ['換說法與換數字（每句改寫成不同句型與用詞，換人名、換物、換數字，關係不變，答案要是整數）', '反轉關係（原本問末了的量改問起始的量或改問所需的天數／人數／單價，卡上給的與所求對調，答案要是整數）', '邊界（做出一張應該 REFUSE 的題：結果會變負、單位對不上、缺少期初、多出一條無關的擁有、不整除、問的人在卡上沒有數量；或做出一張有多餘干擾但仍可算的題）']

def 載種():
    return json.load(open(os.path.join(HERE, '卡_程式.json'), encoding='utf-8'))

def 提示(x):
    return 'Below is a grade-school math problem written as a \'card\' (one fact per line: predicate(args). "English sentence" #n; the ask(...) line only says WHAT is asked, with ? marking the unknown).\n\n' + '\n'.join(x['卡']) + '\n\nWrite 3 VARIANTS, one per kind:\n' + '\n'.join((f'{i + 1}. {s}' for i, s in enumerate(種))) + '\nEach variant needs a full new card in EXACTLY the same line format (same predicates have/rate/give/take/price/want/need/buy/ask, each fact on its own line with its English sentence, ask(...) last).\nAlso give "expr": a plain Python arithmetic expression (numbers and + - * / and parentheses only) that computes the correct final answer, or the string "REFUSE" if the problem cannot be answered (negative result, units don\'t match, missing starting amount, asked person has no quantity, non-integer answer).\nReturn ONLY a JSON array of objects: {"kind": int, "problem": str, "card": [str,...], "expr": str}. No markdown.'

def 呼叫(src, p):
    if src == 'nim':
        import 免費AI池 as pool
        return pool.ask('nvidia', p, model=pool.NIM_ROTATE[random.randrange(3)], max_tokens=6000, timeout=240, no_think=True)
    if src == 'groq':
        import 免費AI池 as pool
        return pool.ask('groq', p, model='openai/gpt-oss-20b', max_tokens=5000, timeout=120)
    if src == 'or':
        job = {'model': 'nvidia/nemotron-3-ultra-550b-a55b:free', 'max_tokens': 4096, 'data_classification': 'public_or_synthetic', 'messages': [{'role': 'user', 'content': p}]}
        jf = os.path.join(tempfile.gettempdir(), f'orjob5_{os.getpid()}.json')
        json.dump(job, open(jf, 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, '-X', 'utf8', '__internal__/worker.py', jf], capture_output=True, timeout=300)
        o = json.loads(r.stdout.decode('utf-8').strip().splitlines()[-1])
        if not o.get('success'):
            raise RuntimeError(o.get('error'))
        return json.load(open(o['result_path'], encoding='utf-8'))['response']['choices'][0]['message']['content']
    raise ValueError(src)

def main():
    src, a, b = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    S = [x for x in 載種() if '邊界' not in x['種']]
    random.Random(55).shuffle(S)
    S = S[a:b]
    out = os.path.join(HERE, '變形原題5.jsonl')
    n = 0
    for x in S:
        p = 提示(x)
        ok, p2, why = check(p)
        if not ok:
            print('隱私篩擋', x['題號'], why)
            continue
        txt = None
        for 試 in range(2):
            try:
                txt = 呼叫(src, p2)
                break
            except Exception as e:
                print(src, x['題號'], '重試', type(e).__name__, str(e)[:80], flush=True)
                time.sleep(random.uniform(5, 10))
        time.sleep(random.uniform(3, 6))
        if not txt:
            continue
        try:
            arr = json.loads(re.search('\\[.*\\]', txt, re.S).group(0))
        except Exception:
            print('解析失敗', x['題號'])
            continue
        with open(out, 'a', encoding='utf-8') as f:
            for i, y in enumerate(arr):
                if isinstance(y, dict) and y.get('card') and (y.get('expr') is not None):
                    f.write(json.dumps({'來源': src, '原題': x['題號'], '種': x['種'].split('·')[0] + '·' + 種[min(max(int(y.get('kind', i + 1)) - 1, 0), 2)][:4], '題': y.get('problem'), '卡': y['card'], 'expr': str(y['expr'])}, ensure_ascii=False) + '\n')
                    n += 1
    print(src, '收', n, flush=True)
main()
