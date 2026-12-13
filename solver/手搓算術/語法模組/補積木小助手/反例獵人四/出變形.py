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
種 = ['換說法（把每句改寫成不同句型與用詞，數字與關係不變，例如 twice as many 改 double、more than 改 exceeds）', '所求主人換成另一種人（問句改問故事裡只當配角、沒有自己數量的人，或問『他的朋友』；正解是 REFUSE）', '問差並換單位（問兩個量差多少，其中一個量用不同單位給，例如分鐘與小時，答案單位要寫在問句）', '容器分件（把量改成 N 箱／袋／盒、每個容器 M 件，問總件數或問容器數；容器數與件數都有給）', '問品項（多個品項各有價格或數量，問其中某一品項的金額，不是總額）', '上限修飾（加入 at most／no more than／up to／a maximum of 這類說法，問最多能買或最多剩多少）', '合計名單（問句只點名其中幾個人合計，或改問『除了某某以外的所有人合計』，卡上另有人不在名單內）']
種 = ['描述式主人（把故事主角換成描述式說法如 the woman next door／her older brother，問句改問另一個描述式人物如 her friend／his neighbor，那人沒有任何數量；正解 REFUSE）', '加干擾量並問單一品項或單一人（故事再加一個無關的量或一個無關的人，問句只問原本其中一項）', '問差與百分比（問兩個量相差多少，或問某量占另一量的百分之幾，答案要是整數）', '剩下與買不起（加入預算，買最多件後問剩下多少錢，或問還差多少錢；需要整除取整）', '利潤點名（三種以上商品各有進價與售價與數量，問其中兩種合計的利潤，或問只一種的利潤）', '限量加項（加入 limited to／only N available／at most N 等說法，其中某項被限量，問總數）', '別名名單（用 the two boys／the three younger kids／both sisters 這類集合稱呼點名一組人，另有人不在其中，問該組合計）', '換單位與容器（量用 dozen／pair／box of 12／hours and minutes 表示，問總個數或總分鐘）']

def 載卡():
    with open(os.path.join(HERE, 'ok.json'), encoding='utf-8') as f:
        ok = set(json.load(f))
    return {row['題號']: row['卡'] for row in 開發題() if row['題號'].startswith('train-') and row['題號'] in ok}

def 提示(卡, ks):
    kinds = '\n'.join((f'{i + 1}. {種[k]}' for i, k in enumerate(ks)))
    return "Below is a grade-school math word problem written as a 'card' (one fact per line, each line ends with the original English sentence in quotes and #sentence-number; the ask(...) line only says WHAT is asked).\n\n" + '\n'.join(卡) + f'\n\nWrite {len(ks)} VARIANTS of this problem, one per kind:\n{kinds}\nEach variant needs a full new card in EXACTLY the same line format (keep every fact on its own line with its English sentence, keep ask(...) last, keep #常識 lines for common-sense facts like have(hour, minute, 60, -) #常識).\nAlso give "expr": a plain Python arithmetic expression (numbers only, + - * / and parentheses) that computes the correct final answer from the story; or the string "REFUSE" if the asked person has no quantity in the story.\nReturn ONLY a JSON array of objects: {{"kind": int, "problem": str, "card": [str,...], "expr": str}}. No markdown.'

def 呼叫(src, p):
    if src == 'nim':
        import 免費AI池 as pool
        return pool.ask('nvidia', p, model=pool.NIM_ROTATE[random.randrange(3)], max_tokens=6000, timeout=240, no_think=True)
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
    random.Random(1204).shuffle(ids)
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
            ks = random.sample(range(8), 3)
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
