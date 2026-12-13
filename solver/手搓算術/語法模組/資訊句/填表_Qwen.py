# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ZeroGPU')
import 填表讀題 as T
import 填表第2輪 as P2
D = T.OUTD
R1 = D / 'qwen_第1輪_回覆.jsonl'
R2 = D / 'qwen_第2輪_回覆.jsonl'
OUT = D / 'result_qwen.json'
MAXTOK = 360
批 = 24

def _head():
    ex = []
    for q, fill, ans in T.例題:
        ex.append('### Example\n' + T.表文字(T.出表(q)) + '\nFilled:\n' + fill + '\n')
    rules = T.說明.split('## Reply format')[0]
    return rules + '## Reply format\nReply with ONLY the table rows (one row per line, `ID | who | action | number | what | when | relation`), ending with the Q row. No explanations.\n\n## Two filled examples\n' + '\n'.join(ex)

def prompt1(t):
    return _head() + '\n## Your problem\n' + T.表文字(t) + '\n\nFilled:\n'

def prompt2(t, prev, qs):
    ask = '\n'.join((f"- {q['列']} {q['格']}: {q['問']}" for q in qs))
    return _head() + '\n## Your problem\n' + T.表文字(t) + '\n\nYour previous table:\n' + prev.strip() + '\n\nThe program asks ONE thing:\n' + ask + '\nReply with the full corrected table (change only what the question needs; keep every other row).\n\nFilled:\n'

def _load(p):
    out = {}
    if p.exists():
        for line in p.read_text(encoding='utf-8').splitlines():
            if line.strip():
                x = json.loads(line)
                out[x['key']] = x['reply']
    return out

def _ask(items, path):
    import zerogpu
    chk = zerogpu._privacy()
    done = _load(path)
    todo = [(k, p) for k, p in items if k not in done]
    side = json.loads(T.SIDE.read_text(encoding='utf-8'))
    todo = [(k, p) for k, p in todo if chk(side['題'][k]['q'])[0]]
    t0 = time.time()
    u0 = zerogpu._today_used()['今天秒數']
    for s in range(0, len(todo), 批):
        part = todo[s:s + 批]
        try:
            outs, _ = zerogpu.ask_batch([p for _, p in part], MAXTOK, privacy=False)
        except Exception as e:
            print('停：', str(e)[:200], flush=True)
            break
        with open(path, 'a', encoding='utf-8') as f:
            for (k, _), o in zip(part, outs):
                if o is not None:
                    f.write(json.dumps({'key': k, 'reply': o}, ensure_ascii=False) + '\n')
        print(f"{s + len(part)}/{len(todo)} {time.time() - t0:.0f}s 用量 {zerogpu._today_used()['今天秒數']}", flush=True)
    return zerogpu._today_used()['今天秒數'] - u0

def _setup():
    T.數字表v2 = True
    T._TAB.clear()
    return json.loads(T.SIDE.read_text(encoding='utf-8'))

def cmd_讀1():
    side = _setup()
    used = _ask([(k, prompt1(T.出表(v['q']))) for k, v in side['題'].items()], R1)
    _note('第1輪GPU秒', used)

def _note(k, v):
    d = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    d.setdefault('用量', {})[k] = round(d.get('用量', {}).get(k, 0) + v, 1)
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')

def _run(side, rep):
    res = {}
    for k, info in side['題'].items():
        a = rep.get(k)
        rows = T.解析表(a) if a else []
        if not rows:
            res[k] = {'status': '沒回' if a is None else '格式錯', '回覆': a or ''}
            continue
        r = T.跑(T.出表(info['q']), rows, 覆蓋線=False)
        import re
        r['裸數字格'] = sum((1 for x in rows if len(x['cells']) > 2 and re.search('\\d', x['cells'][2]) and (not re.fullmatch('N\\d+', x['cells'][2].strip()))))
        r['格數不足列'] = sum((1 for x in rows if len(x['cells']) < 6))
        r['沒Q列'] = not any((x['id'] == 'Q' for x in rows))
        res[k] = r | {'回覆': '\n'.join((x['原'] for x in rows))}
    return res

def _judge_all(side, res):
    import 讀法修補 as Mx
    S = Mx.setup()
    side351 = T._載351()
    gold = S.X.load_gold()
    c = {'原題': Counter(), '變形': Counter()}
    m = Counter()
    for k, r in res.items():
        if r['status'] == '格式錯':
            j = '拒'
        else:
            j = P2._judge(r, side['題'][k], gold, S, side351)
        r['判'] = j
        c['變形' if side['題'][k]['批'] == '變形' else '原題'][j] += 1
        m['格式錯（沒有表格列）'] += r['status'] == '格式錯'
        m['編不出'] += r['status'] == '編不出'
        m['有編譯錯'] += bool(r.get('錯'))
        m['裸數字格'] += r.get('裸數字格', 0)
        m['格數不足列'] += r.get('格數不足列', 0)
        m['沒Q列'] += bool(r.get('沒Q列'))
    return ({k: dict(v) for k, v in c.items()}, dict(m))

def cmd_判1():
    side = _setup()
    res = _run(side, _load(R1))
    tab, met = _judge_all(side, res)
    d = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    gpt = json.loads(P2.CACHE.read_text(encoding='utf-8'))
    both = Counter(((gpt[k].get('判'), res[k]['判']) for k in res if k in gpt))
    d.update({'作者': T.WHO, '說明': 'Qwen3-8B（ZeroGPU，enable_thinking=False，greedy）照 #352 題包提示填表；現行編譯器（v2 數字表＋第 2 輪修正）判分。GPT 對照＝同一批的 GPT 首輪回覆用同一版編譯器重編。', '第1輪': {'統計': tab, '指標': met, 'GPT首輪重編同版對照': '原題 27/6/117、變形 6/0/11', 'GPT判×Qwen判': {f'{a}×{b}': n for (a, b), n in both.items()}}, '第1輪逐題': res})
    d['原因表_第1輪'] = P2.原因表(res)
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({'統計': tab, '指標': met, 'GPT×Qwen': d['第1輪']['GPT判×Qwen判']}, ensure_ascii=False))

def _plan2(side):
    d = json.loads(OUT.read_text(encoding='utf-8'))
    res = d['第1輪逐題']
    cx = P2._codex()
    plan = {}
    for k, r in res.items():
        if r.get('判') != '拒' or r['status'] in ('沒回', '格式錯'):
            continue
        if k in cx:
            qs = [{'列': 'Q', '格': 'meaning', '問': cx[k]['問'] + f''' (source: "{cx[k]['clue']}")'''}]
        else:
            qs = P2.A12(r)
        if qs:
            plan[k] = qs
    return (res, plan)

def cmd_讀2():
    side = _setup()
    res, plan = _plan2(side)
    items = [(k, prompt2(T.出表(side['題'][k]['q']), res[k]['回覆'], qs)) for k, qs in plan.items()]
    used = _ask(items, R2)
    _note('第2輪GPU秒', used)

def cmd_判2():
    side = _setup()
    res1, plan = _plan2(side)
    rep = _load(R2)
    sub = {'題': {k: side['題'][k] for k in plan}}
    res2 = _run(sub, {k: rep.get(k) for k in plan})
    tab, met = _judge_all(sub, res2)
    救 = sorted((k for k, r in res2.items() if r['判'] == '對'))
    新錯 = sorted((k for k, r in res2.items() if r['判'] == '錯'))
    rel = sum((P2._相關(q, res1[k]) for k, qs in plan.items() for q in qs))
    d = json.loads(OUT.read_text(encoding='utf-8'))
    d['第2輪'] = {'說明': '第 1 輪被拒（有表格）的題，A12 所求排序問 1 格（Codex 14 題用定點問法），Qwen 看自己的舊表重填。', '題數': len(plan), '統計': tab, '指標': met, '救': 救, '新錯': 新錯, '問的格在所求範圍': f'{rel}/{len(plan)}', '舊對變錯': '不適用（只重問被拒的題）'}
    d['第2輪逐題'] = res2
    d['原因表_第2輪'] = P2.原因表(res2)
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(d['第2輪'], ensure_ascii=False))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀1': cmd_讀1, '判1': cmd_判1, '讀2': cmd_讀2, '判2': cmd_判2}[sys.argv[1]]()
