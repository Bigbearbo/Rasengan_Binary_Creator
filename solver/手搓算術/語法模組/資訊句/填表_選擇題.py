# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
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
import 填表_Qwen as QW
D = T.OUTD
OUT = D / 'result_選擇題.json'
LOG = D / '選擇題_回覆.jsonl'
GPT_REPLY = Path('__internal__/視窗AI(APP)用\\20261127_給視窗GPT_352填表_回覆.md')
STEM = '20261128_給視窗GPT_352選擇題_題目'
MAXTOK = 6
KEYS = ('who', 'action', 'number', 'what', 'when', 'relation')
LET = 'ABCDEF'

def _side():
    T.數字表v2 = True
    T._TAB.clear()
    return json.loads(T.SIDE.read_text(encoding='utf-8'))

def _gold():
    import 讀法修補 as Mx
    S = Mx.setup()
    return (S, S.X.load_gold(), T._載351())

def _評(side, res, S, gold, s351):
    for k, r in res.items():
        r['判'] = '拒' if r['status'] == '格式錯' else P2._judge(r, side['題'][k], gold, S, s351)
    return res

def _tab(side, res):
    c = {'原題': Counter(), '變形': Counter()}
    for k, r in res.items():
        c['變形' if side['題'][k]['批'] == '變形' else '原題'][r['判']] += 1
    return {k: dict(v) for k, v in c.items()}

def cmd_重編():
    side = _side()
    gpt = T.解析回覆(GPT_REPLY.read_text(encoding='utf-8'))
    qw = QW._load(QW.R1)
    out = {}
    runs = {}
    for name, rep in (('GPT', gpt), ('Qwen', qw)):
        for on in (False, True):
            T.動作正規化開 = on
            runs[name, on] = QW._run(side, rep)
    T.動作正規化開 = True
    S, gold, s351 = _gold()
    for name in ('GPT', 'Qwen'):
        a, b = (_評(side, runs[name, False], S, gold, s351), _評(side, runs[name, True], S, gold, s351))
        diff = [f"{k}：{a[k]['判']}→{b[k]['判']}" for k in a if a[k]['判'] != b[k]['判']]
        out[name] = {'沒同義詞層': _tab(side, a), '有同義詞層': _tab(side, b), '變化': diff, '編不出': [sum((r['status'] == '編不出' for r in x.values())) for x in (a, b)], '舊對變錯或拒': [d for d in diff if d.split('：')[1].startswith('對→')]}
    d = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    d['同義詞層重編'] = out
    d['Qwen首輪_同義詞層後'] = runs['Qwen', True]
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False)[:3000])

def _rows_map(text):
    rows = T.解析表(text)
    return rows

def _cell(rows, rid, key):
    for r in rows:
        if r['id'] == rid:
            c = (list(r['cells']) + ['-'] * 6)[:6]
            return c[KEYS.index(key)]
    return None

def _set(rows_text, rid, key, val):
    m = re.fullmatch('(.+?) (of|times) sum of (.+)', val) if key == 'relation' else None
    if m:
        h = f'{rid}h'
        what = _cell(T.解析表(rows_text), rid, 'what') or '-'
        lines = rows_text.strip().splitlines()
        k = next((i for i, l in enumerate(lines) if re.match(f'\\s*{re.escape(rid)}\\s*\\|', l)), len(lines))
        lines.insert(k, f'{h} | - | has | ? | {what} | - | sum of {m.group(3)}')
        rows_text = '\n'.join(lines)
        val = f'{m.group(1)} {m.group(2)} {h}'
    rows = T.解析表(rows_text)
    out, hit = ([], False)
    for r in rows:
        c = (list(r['cells']) + ['-'] * 6)[:6]
        if r['id'] == rid:
            c[KEYS.index(key)] = val
            hit = True
        out.append(f"{r['id']} | " + ' | '.join(c))
    if not hit:
        c = ['-'] * 6
        c[KEYS.index(key)] = val
        out.insert(len(out) - 1 if out and out[-1].startswith('Q') else len(out), f'{rid} | ' + ' | '.join(c))
    return '\n'.join(out)

def 選項(t, rows_text, rid, key):
    rows = T.解析表(rows_text)
    ids = [r['id'] for r in rows if r['id'] != 'Q' and r['id'] != rid and any((c.strip() not in ('-', '_', '') for c in r['cells'][1:]))]
    cur = _cell(rows, rid, key) or '-'
    sn = t['qn'] if rid.startswith('Q') else int(re.match('S(\\d+)', rid).group(1)) if re.match('S\\d+', rid) else None
    nums_here = [x['id'] for x in t['數字'] if x['句'] == sn] or [x['id'] for x in t['數字']]
    opts = []
    if key == 'action':
        verb = ''
        cl = next((c['text'] for c in t['子句'] if c['id'] == rid), '')
        for w in re.findall('[a-z]+', cl.lower()):
            if w in T.ACT_NORM or w in T.ACT_ALIAS:
                verb = T.ACT_NORM.get(w) or T.ACT_ALIAS.get(w)
                break
        base = [verb] if verb in T.ACTIONS else []
        opts = base + [a for a in ('has', 'gets', 'loses', 'costs', 'takes', 'earns', 'spends', 'gives', 'sells', 'needs') if a not in base]
    elif key == 'number':
        opts = nums_here + ['?']
    elif key == 'who':
        opts = t['候選']['who'] + ['-'] + ids[:2]
    elif key == 'what':
        opts = t['候選']['things'] + t['候選']['units']
    elif key == 'when':
        opts = ['start', 'now', '-']
    elif key == 'relation':
        prev = [i for i in ids if i < rid or rid.startswith('Q')][-3:] or ids[:3]
        nu = [n for n in nums_here if not re.search(f'\\b{n}\\b', rows_text)] or nums_here
        if rid.startswith('Q'):
            same = [i for i in ids]
            opts = [f"sum of {', '.join(same)}"] if len(same) > 1 else []
            if len(same) >= 2:
                opts += [f'diff of {same[-1]}, {same[0]}', f"left of {same[0]} after {', '.join(same[1:])}"]
                opts += [f"product of {', '.join(same[-2:])}"]
            opts += [f'find {same[-1]}'] if same else []
            opts += ['-']
        else:
            for b in prev[::-1]:
                for n in nu[:1]:
                    opts += [f'{n} times {b}', f'{n} more than {b}', f'{n} less than {b}', f'part {n} of {b}']
                opts += [f'same as {b}']
            if len(prev) >= 2:
                for n in nu[:1]:
                    opts.insert(4, f'part {n} of sum of {prev[-2]}, {prev[-1]}')
                    opts.insert(1, f'{n} times sum of {prev[-2]}, {prev[-1]}')
                opts += [f"sum of {', '.join(prev)}"]
            opts += ['-']
    seen, out = (set(), [])
    for o in opts:
        if o and o != cur and (o not in seen):
            seen.add(o)
            out.append(o)
        if len(out) == 5:
            break
    return out + ['other']

def _target(r):
    qs = P2.A12(r)
    if not qs:
        return None
    q = qs[0]
    key = q['格'] if q['格'] in KEYS else 'relation'
    rid = q['列']
    return (rid, key, q['問'])

def 題目(t, rows_text, rid, key, why, opts=None):
    rows = T.解析表(rows_text)
    known = []
    for r in rows:
        if r['id'] == rid:
            c = (list(r['cells']) + ['-'] * 6)[:6]
            known = [f'known {rid}.{k} {v}.' for k, v in zip(KEYS, c) if k != key and v not in ('-', '_', '')]
    opts = opts or 選項(t, rows_text, rid, key)
    nums = '\n'.join((f'''{x['id']} = {x['值']}{(' ' + x['單位'] if x['單位'] else '')} ({x['子句']}: "{x['上下文']}")''' for x in t['數字']))
    txt = 'Problem: ' + t['q'] + '\nClauses:\n' + '\n'.join((f"{c['id']}: {c['text']}" for c in t['子句'])) + f"\nQ: {t['Q']}\nNumbers:\n{nums}\nCurrent table:\n{rows_text.strip()}\n\nversion 3.\nquestion {rid}.{key}.\nreason {T._ascii(why)[:140]}.\n" + '\n'.join(known) + '\n' + '\n'.join((f'option {LET[i]} {o}.' for i, o in enumerate(opts))) + '\nAnswer with ONE letter only.\nAnswer:'
    return (txt, opts)

def _letter(reply, opts):
    m = re.search('\\b([A-F])\\b', (reply or '').strip().upper()[:12])
    if not m:
        return None
    i = LET.index(m.group(1))
    return opts[i] if i < len(opts) else None

def _ask(prompts, maxtok=None):
    import zerogpu
    maxtok = maxtok or MAXTOK
    if zerogpu._today_used()['今天秒數'] >= zerogpu.BUDGET:
        return (None, 0)
    u0 = zerogpu._today_used()['今天秒數']
    outs = [None] * len(prompts)
    for s in range(0, len(prompts), 24):
        try:
            o, _ = zerogpu.ask_batch(prompts[s:s + 24], maxtok, privacy=False)
        except Exception as e:
            print('停：', str(e)[:150], flush=True)
            break
        outs[s:s + 24] = o
        print(f"  {s + 24}/{len(prompts)} 用量 {zerogpu._today_used()['今天秒數']}", flush=True)
    return (outs, zerogpu._today_used()['今天秒數'] - u0)

def _參數(name, default):
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get(name, default)))
    except Exception:
        return bool(default)

def cmd_問(輪數=3):
    import 填表_選擇題_程式先篩 as F
    先篩 = _參數('選擇題_程式先篩', 1)
    剩一直接用 = _參數('選擇題_剩一直接用', 0)
    side = _side()
    d = json.loads(OUT.read_text(encoding='utf-8'))
    base = d['Qwen首輪_同義詞層後']
    cur = {k: r['回覆'] for k, r in base.items() if r['status'] not in ('ok', '沒回', '格式錯')}
    state = {k: {'status': base[k]['status'], 'r': base[k]} for k in cur}
    logs, used = ([], 0.0)
    pending = []
    for rnd in range(1, 輪數 + 1):
        todo, meta = ([], [])
        for k in list(cur):
            if state[k]['status'] == 'ok' or state[k].get('停'):
                continue
            tg = _target(state[k]['r'])
            if not tg:
                state[k]['停'] = '沒有可問的格'
                continue
            rid, key, why = tg
            t = T.出表(side['題'][k]['q'])
            p, opts = 題目(t, cur[k], rid, key, why)
            if 先篩:
                res, _ = F.篩選項(t, cur[k], rid, key, [o for o in opts if o != 'other'])
                keep = [z['選項'] for z in res if z['留']]
                if not keep:
                    state[k]['停'] = '程式先篩：0 個選項通過'
                    continue
                if len(keep) == 1 and 剩一直接用:
                    cur[k] = _set(cur[k], rid, key, keep[0])
                    r = T.跑(t, T.解析表(cur[k]), 覆蓋線=False)
                    state[k] = {'status': r['status'], 'r': r | {'回覆': cur[k]}, '輪': rnd, '直接用': keep[0]}
                    continue
                p, opts = 題目(t, cur[k], rid, key, why, keep + ['other'])
            todo.append(p)
            meta.append((k, rid, key, opts, p))
        if not todo:
            break
        outs, u = _ask(todo)
        used += u
        if outs is None:
            pending = meta
            break
        for (k, rid, key, opts, p), o in zip(meta, outs):
            if o is None:
                pending.append((k, rid, key, opts, p))
                continue
            ch = _letter(o, opts)
            logs.append({'輪': rnd, '題': k, '格': f'{rid}.{key}', '選項': opts, '回': o, '選': ch})
            if ch is None or ch == 'other':
                state[k]['停'] = 'other／看不懂'
                continue
            cur[k] = _set(cur[k], rid, key, ch)
            r = T.跑(T.出表(side['題'][k]['q']), T.解析表(cur[k]), 覆蓋線=False)
            state[k] = {'status': r['status'], 'r': r | {'回覆': cur[k]}, '輪': rnd}
        if any((o is None for o in outs)):
            break
        print(f"第 {rnd} 輪：問 {len(todo)}，ok {sum((s['status'] == 'ok' for s in state.values()))}", flush=True)
    with open(LOG, 'w', encoding='utf-8') as f:
        for x in logs:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
    d['選擇題'] = {'輪數上限': 輪數, 'GPU秒': round(used, 1), '最後狀態': {k: {'status': s['status'], 'value': s['r'].get('value'), '輪': s.get('輪'), '停': s.get('停'), '表': cur[k]} for k, s in state.items()}, '未問（預算用完）': [m[0] for m in pending]}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    if pending:
        _gpt_pack(side, pending)
    print('GPU', used, '未問', len(pending))

def _gpt_pack(side, pending):
    secs = [f'## {k}\n```\n{p}\n```\n' for k, rid, key, opts, p in pending]
    head = "# 給視窗GPT：#352 選擇題（A11 式，只回字母）\n\nEach problem shows the program's question about ONE cell (version 3 format: question, known cells, options A–F). Reply exactly:\n```\n### K\nX\n```\nwhere X is one letter. No explanations. Save as " + STEM.replace('題目', '回覆') + '.md\n\n'
    nm = T.GPT_DIR / f'{STEM}.md'
    nm.write_text(head + '\n'.join(secs), encoding='utf-8')
    d = json.loads(OUT.read_text(encoding='utf-8'))
    d['GPT題包'] = {'檔': nm.name, '題': [{'題': k, '格': f'{rid}.{key}', '選項': opts} for k, rid, key, opts, _ in pending]}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('GPT 題包', nm.name, len(secs))

def cmd_判():
    side = _side()
    d = json.loads(OUT.read_text(encoding='utf-8'))
    S, gold, s351 = _gold()
    st = d['選擇題']['最後狀態']
    c, by = (Counter(), Counter())
    救, 新錯 = ([], [])
    for k, s in st.items():
        r = {'status': s['status'], 'value': s['value']}
        j = P2._judge(r, side['題'][k], gold, S, s351)
        s['判'] = j
        c[j] += 1
        if j == '對':
            救.append((k, s['輪']))
            by[s['輪']] += 1
        if j == '錯':
            新錯.append((k, s['輪']))
    logs = [json.loads(x) for x in LOG.read_text(encoding='utf-8').splitlines() if x.strip()] if LOG.exists() else []
    per = Counter((x['輪'] for x in logs))
    oth = Counter((x['輪'] for x in logs if x['選'] in (None, 'other')))
    d['選擇題判分'] = {'題數': len(st), '統計': dict(c), '救': 救, '新錯': 新錯, '各輪救': dict(by), '各輪問題數': dict(per), '各輪回 other／看不懂': dict(oth), '舊對變錯': '不適用（只問首輪被拒的題）'}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(d['選擇題判分'], ensure_ascii=False))
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd')
    ap.add_argument('--輪數', type=int, default=3)
    a = ap.parse_args()
    if a.cmd == '重編':
        cmd_重編()
    elif a.cmd == '問':
        cmd_問(a.輪數)
    elif a.cmd == '判':
        cmd_判()
