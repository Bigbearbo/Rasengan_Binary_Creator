# -*- coding: utf-8 -*-
import sys, json, re, time, threading, importlib.util
from pathlib import Path
這裡 = Path(__file__).parent
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/openrouter-worker')
sys.path.insert(0, '__internal__/ZeroGPU')
批 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--批=')), '34')
原稿檔 = 這裡 / f'批次{批}_起草原稿.jsonl'
題檔 = 這裡 / f'批次{批}_題目.jsonl'
_s = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
隱私 = _m.check
說明 = 'You write "reading cards" for an elementary math word problem. A card re-states what the problem says as one fact per line. You do NOT compute the answer yourself; a program will.\n\nLINE FORMAT (one fact per line, no blank lines, no markdown, no numbering, nothing else in the reply):\n  predicate(arg, arg, ..., value, time). "<the exact source sentence copied from the problem>" #<sentence number>\n\nRULES\n1. Facts: have(owner, item, number, time) ; change(owner, item, +/-number, tag) for gaining/losing events ; give(from, to, item, number) ; rate(owner, item, number, per-unit) ; subset / rest / part for fractions and percents. You may invent a short English predicate if none fits.\n2. Names, items and units are copied from the words of the source sentence (singular form is fine). Do not invent words.\n3. Write EVERY number of the problem as a fact, even a number that looks unused. Number words (twice, half, dozen) may be written as 2, 1/2, 12.\n4. A number that the problem does not state (common knowledge, e.g. 12 inches in a foot, 7 days in a week) gets its own line ending with #common instead of a quote: have(foot, inch, 12, -) #common\n5. The question line says ONLY WHAT is asked, with one ? and NO arithmetic inside: ask(have(tom, apple, ?, left)). "<the question sentence>" #<n>\n6. The LAST line is the reference algorithm: ref(EXPR) #<n>  where EXPR uses add/sub/mul/div (any number of arguments for add/mul) over references. A reference is a fact written with ? in the value slot and every other argument identical to the fact line it points to, e.g. have(tom, apple, ?, start). Every literal number inside EXPR must also appear as a value in some fact line (otherwise write the fact line first).\n7. Do not put add/sub/mul/div in the ask line. Operators only appear in the ref line (and, when the sentence itself compares things, inside a fact value like mul(2, have(mike, seed, ?, morning))).\n8. #<n> is the 1-based number of the source sentence shown in the problem. The quote must be that sentence exactly.\n'
範例題號 = ['train-213', 'train-983', 'train-4285', 'train-1112', 'train-4773']

def _載範例():
    題 = {json.loads(l)['題號']: json.loads(l) for l in (這裡 / '批次33_題目.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    卡 = {json.loads(l)['題號']: json.loads(l) for l in (這裡 / '批次33_寫手A.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    out = []
    for k in 範例題號:
        s = '\n'.join((f'[{i}] {t}' for i, t in enumerate(題[k]['sentences'], 1)))
        c = '\n'.join((re.sub('^參考算法\\(', 'ref(', l).replace('#常識', '#common') for l in 卡[k]['卡']))
        out.append(f'### EXAMPLE\nPROBLEM:\n{s}\nCARD:\n{c}\n')
    return '\n'.join(out)
固定段 = 說明 + '\n' + _載範例()

def 組提示(題):
    s = '\n'.join((f'[{i}] {t}' for i, t in enumerate(題['sentences'], 1)))
    return 固定段 + f'\n### YOUR TURN\nPROBLEM:\n{s}\nCARD:\n'

def 過隱私(提示):
    for i in range(0, len(提示), 3500):
        ok, txt, why = 隱私(提示[i:i + 3500])
        if not ok or txt != 提示[i:i + 3500]:
            return (False, why or '被改動')
    return (True, '')

def 清(t):
    if not t:
        return ''
    t = re.sub('<think>.*?</think>', '', t, flags=re.S)
    t = re.sub('```[a-z]*', '', t)
    return t.strip()
記錄鎖 = threading.Lock()

def 寫稿(rec):
    with 記錄鎖, 原稿檔.open('a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
_groq連敗 = 0

def 問_groq(提示):
    import 免費AI池 as pool
    err = ''
    global _groq連敗
    if _groq連敗 >= 6:
        return (None, 0, 'groq 429 連敗，略過')
    for k in range(3):
        t0 = time.time()
        try:
            r = pool.ask('groq', 提示, model=GROQ模型, max_tokens=3500, timeout=120)
            _groq連敗 = 0
            return (r, time.time() - t0, '')
        except Exception as e:
            err = repr(e)[:200]
            if '429' in err:
                time.sleep(10 + 10 * k)
                if k == 2:
                    _groq連敗 += 1
            else:
                time.sleep(3)
    return (None, 0, err)

def 問_openrouter(提示):
    import worker
    t0 = time.time()
    try:
        rec, _ = worker.run({'messages': [{'role': 'user', 'content': 提示}], 'max_tokens': 3500, 'data_classification': 'public_or_synthetic', 'reasoning_enabled': False})
        if not rec.get('success'):
            return (None, time.time() - t0, rec.get('error', '')[:200])
        c = ((rec.get('response') or {}).get('choices') or [{}])[0].get('message', {}).get('content')
        return (c, time.time() - t0, '')
    except Exception as e:
        return (None, time.time() - t0, repr(e)[:200])
GROQ模型 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--groq模型=')), 'openai/gpt-oss-120b')
模型名 = {'groq': 'groq/' + GROQ模型.split('/')[-1], 'openrouter': 'openrouter/nemotron-3-ultra-free', 'zerogpu': 'zerogpu/Qwen3-8B'}
家 = ['groq', 'openrouter', 'zerogpu']

def 跑串行(名, 工作, 問):
    for 題, 提示 in 工作:
        raw, 秒, err = 問(提示)
        寫稿({'題號': 題['題號'], '家': 名, '模型': 模型名[名], '原稿': 清(raw), '秒': round(秒, 1), '錯誤': err, '時間': time.strftime('%H:%M:%S')})

def 跑_zerogpu(工作):
    import zerogpu
    t0 = time.time()
    outs, skipped = zerogpu.ask_batch([p for _, p in 工作], max_new_tokens=900, privacy=False)
    秒 = time.time() - t0
    for (題, _), o in zip(工作, outs):
        寫稿({'題號': 題['題號'], '家': 'zerogpu', '模型': 模型名['zerogpu'], '原稿': 清(o), '秒': round(秒 / max(1, len(工作)), 1), '錯誤': '' if o else '沒回', '時間': time.strftime('%H:%M:%S')})

def main():
    題們 = [json.loads(l) for l in 題檔.read_text(encoding='utf-8').splitlines() if l.strip()]
    試 = next((int(a.split('=')[1]) for a in sys.argv if a.startswith('--試=')), None)
    補 = next((a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--補=')), None)
    if 試:
        題們 = 題們[:試]
    已 = set()
    if 原稿檔.exists() and (not 補):
        已 = {(json.loads(l)['題號'], json.loads(l)['家']) for l in 原稿檔.read_text(encoding='utf-8').splitlines() if l.strip() and (not json.loads(l)['錯誤'])}
    分工 = {n: [] for n in 家}
    for i, 題 in enumerate(題們):
        if 補 and 題['題號'] not in 補:
            continue
        提示 = 組提示(題)
        ok, why = 過隱私(提示)
        if not ok:
            print('隱私篩擋下', 題['題號'], why)
            continue
        for n in ('openrouter',) if '--只openrouter' in sys.argv else ('openrouter', 'groq') if '--兩家' in sys.argv else (家[i % 3], 家[(i + 1) % 3]):
            if (題['題號'], n) not in 已:
                分工[n].append((題, 提示))
    print({n: len(v) for n, v in 分工.items()}, flush=True)
    t0 = time.time()
    工人 = [threading.Thread(target=跑串行, args=('openrouter', 分工['openrouter'], 問_openrouter)), threading.Thread(target=跑_zerogpu, args=(分工['zerogpu'],)) if 分工['zerogpu'] else None]
    g = 分工['groq']
    工人 += [threading.Thread(target=跑串行, args=('groq', g[0::2], 問_groq)), threading.Thread(target=跑串行, args=('groq', g[1::2], 問_groq))]
    工人 = [w for w in 工人 if w]
    for w in 工人:
        w.start()
    for w in 工人:
        w.join()
    print('起草完 總秒', round(time.time() - t0))
if __name__ == '__main__':
    main()
