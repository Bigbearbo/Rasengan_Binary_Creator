# -*- coding: utf-8 -*-
import json, os, re, sys, time, random, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '__internal__/ai-call')
spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
_p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(_p)
check = _p.check
種 = ['換說法（同樣的數量關係，換一種說法：gave<->received from、more than<->less than 互換主詞等；換人名、換物、換數字，答案要是正整數）', '反轉關係（把已知與所求對調，例如原本問結果，改問起始量／單價／份數；用新人名新數字，答案要是正整數）']

def 種子():
    out = []
    for l in open(os.path.join(HERE, '變形卡_6.jsonl'), encoding='utf-8'):
        x = json.loads(l)
        if x['種'] != '名物+數':
            continue
        卡 = [c for c in x['卡'] if not c.startswith('參考算法')]
        if not 卡 or not 卡[-1].startswith('ask('):
            continue
        out.append(dict(x, 卡=卡))
    return out

def 提示(x):
    return 'Below is a grade-school math problem written as a \'card\' (one fact per line: predicate(args). "English sentence" #n; the ask(...) line only says WHAT is asked, with ? marking the unknown).\n\n' + '\n'.join(x['卡']) + '\n\nWrite 2 VARIANTS, one per kind:\n' + '\n'.join((f'{i + 1}. {s}' for i, s in enumerate(種))) + '\nEach variant needs a full new card in EXACTLY the same line format and predicate vocabulary as above (each fact on its own line with its English sentence and #n, ask(...) last).\nAlso give "expr": a plain Python arithmetic expression (numbers and + - * / and parentheses only) that computes the correct final answer.\nReturn ONLY a JSON array of objects: {"kind": int, "problem": str, "card": [str,...], "expr": str}. No markdown.'

def 呼叫(src, p):
    import 免費AI池 as pool
    if src == 'nim':
        return pool.ask('nvidia', p, model=pool.NIM_ROTATE[random.randrange(3)], max_tokens=6000, timeout=240, no_think=True)
    if src == 'groq':
        return pool.ask('groq', p, model='openai/gpt-oss-20b', max_tokens=5000, timeout=120)
    raise ValueError(src)

def main():
    src, a, b = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    S = 種子()
    random.Random(66).shuffle(S)
    S = S[a:b]
    out = os.path.join(HERE, '變形原題6.jsonl')
    n = 0
    for x in S:
        ok, p2, why = check(提示(x))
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
                    k = min(max(int(y.get('kind', i + 1)) - 1, 0), 1)
                    f.write(json.dumps({'來源': src, '原題': x['原題'], '種': ['換說法', '反轉'][k], '型': x['型'], '題': y.get('problem'), '卡': y['card'], 'expr': str(y['expr'])}, ensure_ascii=False) + '\n')
                    n += 1
    print(src, '收', n, flush=True)
main()
