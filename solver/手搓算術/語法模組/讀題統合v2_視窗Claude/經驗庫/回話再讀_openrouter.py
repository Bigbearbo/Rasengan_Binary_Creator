# -*- coding: utf-8 -*-
import sys, json, time, random, zipfile, collections
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 回話再讀 as M
模型 = 'google/gemma-4-31b-it:free'
for i, a in enumerate(sys.argv):
    if a == '--模型':
        模型 = sys.argv[i + 1]
簡 = 模型.split('/')[-1].replace(':free', '')
M.RES = HERE / f'結果_回話_混合_{簡}.json'
_原回饋 = M.P.回饋

def _安全回饋(reason):
    try:
        return _原回饋(reason)
    except Exception:
        return 'The program could not use this reading: ' + str(reason).replace('{', '(').replace('}', ')')
M.P.回饋 = _安全回饋

def 叫2(prompt):
    ok, _, why = M.隱私篩.check(prompt, max_len=14000)
    if not ok:
        print('隱私篩不送', why)
        return None
    for k in range(40):
        try:
            time.sleep(random.uniform(2, 5))
            c, fin, u = M.AD.openrouter(prompt, 模型, 700)
            if c and c.strip():
                return c
            print('空回覆', fin, flush=True)
        except Exception as e:
            msg = str(e)
            print('失敗', msg[:120], flush=True)
            if 'reserve' in msg.lower() or 'daily limit' in msg.lower():
                return None
        time.sleep(90)
    return None

def 跑2():
    probs = {d['id']: d['sentences'] for d in (json.loads(l) for l in zipfile.ZipFile(M.ZIP).open('problems.jsonl'))}
    pack = {r['key']: r['prompt'] for r in M.讀jsonl(M.PACK)}
    第一 = {r['key']: r['answer'] for r in M.讀jsonl(M.R1)}
    done = {}
    for r in M.讀jsonl(M.OUT):
        done[r['key'], r['回合']] = r
    for key, txt in 第一.items():
        pid = key.split('|')[0]
        assert pid.startswith('train-')
        cur = txt
        for k in (1, 2):
            a = M.判(cur)
            if a['status'] == 'ok':
                break
            if (key, k) in done:
                cur = done[key, k]['answer']
                continue
            話 = M.回話(probs[pid], cur, a)
            new = 叫2(M.提示(pack[key], cur, 話))
            if new is None:
                return
            row = {'key': key, '回合': k, 'answer': new, '回話': 話, '模型': 模型}
            with open(M.OUT, 'a', encoding='utf-8') as f:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
            print(key, k, M.判(new)['status'], flush=True)
            cur = new
if __name__ == '__main__':
    M.FB.setup()
    if '--跑' in sys.argv:
        跑2()
    if '--判' in sys.argv:
        M.評()
