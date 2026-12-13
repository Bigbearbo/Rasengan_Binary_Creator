# -*- coding: utf-8 -*-
import argparse, contextlib, json, pickle, random, sys, time
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ZeroGPU')
import 缺一塊全掃 as S
import zerogpu
REPLY = HERE / 'ZeroGPU讀題對照_回覆.jsonl'
RES = Path('__internal__/對照_result.json')
SEED = 20261127
MAXTOK = 700
REPLIES = {}

class _QW:

    @staticmethod
    def chat(messages, model='flash', max_tokens=1500, who=None, reasoning=None, **k):
        prompt = '\n\n'.join((m['content'] for m in messages))
        t = REPLIES.get(prompt)
        if not t or not t.strip():
            raise RuntimeError('無回覆')
        return (t.strip(), 0.0, 'qwen')

def setup():
    S.setup()
    R = S.R
    R.ds = _QW()
    R._ds_lock = contextlib.nullcontext()
    R.CACHE = HERE / 'ZeroGPU讀題對照_快取.jsonl'
    R._cache = None
    R.use_prompt('v7')
    S._wrap_guards()
    R._未用資訊.set(S.MODE)
    return R

def prompt_of(R, P):
    msgs = [{'role': 'system', 'content': R.PROMPTS['A']}, {'role': 'user', 'content': R.user_msg(P['句'])}]
    return '\n\n'.join((m['content'] for m in msgs))

def pick(R, PR, n):
    import 範圍守門
    ids = [p for p, P in PR.items() if 'v7' in P['源'] and R._真讀過(P['源']['v7']['A']) and 範圍守門.可用(p, P['q'])]
    ids.sort(key=lambda s: int(s.split('-')[-1]))
    random.Random(SEED).shuffle(ids)
    return ids[:n]

def load_replies():
    if REPLY.exists():
        for line in REPLY.read_text(encoding='utf-8').split('\n'):
            if line.strip():
                r = json.loads(line)
                REPLIES[r['prompt']] = r['reply']

def cmd_read(a):
    R = setup()
    PR = pickle.loads(S.PKL.read_bytes())
    ids = pick(R, PR, a.題數)
    print(f'候選題 {len(ids)}', flush=True)
    load_replies()
    chk = zerogpu._privacy()
    todo = []
    for p in ids:
        pr = prompt_of(R, PR[p])
        if pr in REPLIES:
            continue
        if not chk(PR[p]['q'])[0]:
            continue
        todo.append(pr)
    t0 = time.time()
    for s in range(0, len(todo), a.批):
        part = todo[s:s + a.批]
        try:
            outs, _ = zerogpu.ask_batch(part, MAXTOK, chunk=a.包, privacy=False)
        except Exception as e:
            print('停：', str(e)[:200], flush=True)
            break
        with open(REPLY, 'a', encoding='utf-8') as f:
            for pr, o in zip(part, outs):
                if o is not None:
                    REPLIES[pr] = o
                    f.write(json.dumps({'prompt': pr, 'reply': o}, ensure_ascii=False) + '\n')
        print(f'{s + len(part)}/{len(todo)} {time.time() - t0:.0f}s 有回覆{sum((o is not None for o in outs))}/{len(part)}', flush=True)

def cmd_judge(a):
    R = setup()
    PR = pickle.loads(S.PKL.read_bytes())
    ids = pick(R, PR, a.題數)
    load_replies()
    gold = S.X.load_gold()
    cnt = Counter()
    ex = None
    for p in ids:
        P = PR[p]
        pr = prompt_of(R, P)
        if pr not in REPLIES:
            cnt['未讀(額度或隱私篩)'] += 1
            continue
        try:
            r = R.read_once_ext(p, 'A', P['句'])
            q = S.slim(r)
        except RecursionError:
            q = {'status': 'refused', 'value': None, 'lines': []}
            cnt['解析遞迴例外'] += 1
        jq = S.judge(q['value'], gold[p]) if q['status'] == 'ok' else '拒'
        d = P['源']['v7']['A']
        jd = S.judge(d['value'], gold[p]) if d['status'] == 'ok' else '拒'
        cnt['n'] += 1
        cnt['Qwen' + jq] += 1
        cnt['DS' + jd] += 1
        if jq == '對' and jd == '對':
            cnt['兩者都對'] += 1
        elif jq == '對':
            cnt['只Qwen對'] += 1
        elif jd == '對':
            cnt['只DS對'] += 1
        if ex is None and jq == '對':
            ex = {'題號': p, '題目': P['q'][:300], 'Qwen資訊句': q['lines'], '程式腦答': q['value'], '標答': gold[p], '判': jq}
    log = [json.loads(l) for l in zerogpu.LOG and open(zerogpu.LOG, encoding='utf-8').read().split('\n') if l.strip()]
    out = {'統計': dict(cnt), '例': ex, '今日用量': json.load(open(zerogpu.SUM, encoding='utf-8')), 'seed': SEED, 'max_new_tokens': MAXTOK, 'log呼叫數': len(log)}
    RES.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, default=str))
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    for nm in ('讀', '判'):
        x = sp.add_parser(nm)
        x.add_argument('--題數', type=int, default=600)
        x.add_argument('--批', type=int, default=40)
        x.add_argument('--包', type=int, default=8)
    a = ap.parse_args()
    cmd_read(a) if a.cmd == '讀' else cmd_judge(a)
