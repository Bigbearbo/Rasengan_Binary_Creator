# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (str(HERE), str(MOD), '__internal__/ai-call'):
    if p not in sys.path:
        sys.path.insert(0, p)
import 填表讀題 as T
import 填表_Qwen as QW
import 填表_取題30 as V1
import 取題
D = T.OUTD
REP = D / '取題30v2_回覆.jsonl'
OUT = D / 'result_取題30v2.json'
MINI = V1.MINI
新變形 = {'新1': ('Nora read 18 pages on Monday. On Tuesday she read 5 more than twice as many pages as on Monday. How many pages did she read on Tuesday?', '41'), '新2': ('A shop sold 40 mugs. It sold 6 fewer than half as many plates as mugs. How many plates did it sell?', '14'), '新3': ('Leo has 15 stickers. Maya has 3 less than four times as many stickers as Leo. How many stickers do they have altogether?', '72'), '新4': ('There are 24 cars in the lot. The number of bikes is 2 more than one-fourth of the number of cars. How many bikes are there?', '8'), '新5': ('Ivy picked 30 apples. Sam picked 10 less than two-thirds of what Ivy picked. How many apples did Sam pick?', '10'), '新6': ("Grandpa is 72 years old. Dad is 6 years older than half of Grandpa's age. How old is Dad?", '42')}
_ID = re.compile('\\b([SQ]\\d*[a-z]?\\w*)\\b', re.I)

def _設定():
    T.數字表v2 = True
    T.列可引用編號 = True
    T._TAB.clear()

def _題們():
    items = V1._題們()
    items += [(f'{k}~新變形', v[0]) for k, v in 新變形.items()]
    return items

def 查表(t, rows):
    clause = [c['id'] for c in t['子句']]
    ok_row = lambda r: r == 'Q' or re.fullmatch('Q[a-z]\\w*', r) or any((r == c or (r.startswith(c) and r[len(c):].isalpha()) for c in clause))
    have = {x['id'].upper() for x in rows}
    qs = []
    allowed = ', '.join(clause + ['Q'])
    for x in rows:
        rid, cells = (x['id'], x['cells'])
        if not ok_row(rid):
            qs.append({'列': rid, '格': 'id', '問': f"row id {rid} is not a clause. Use only these ids: {allowed} (or add a letter for a second fact of the same clause, e.g. {(clause[0] if clause else 'S1')}x)."})
            continue
        who = cells[0] if cells else ''
        act = (cells[1] if len(cells) > 1 else '').strip().lower()
        rel = cells[5] if len(cells) > 5 else ''
        if act not in ('', '-', '_') and act not in T.ACTIONS and (act not in T.ACT_ALIAS):
            qs.append({'列': rid, '格': 'action', '問': f"action '{act}' is not in the menu ({', '.join(T.ACTIONS)}); pick the closest one."})
        for cell, name in ((who, 'who'), (rel, 'relation')):
            for m in _ID.finditer(cell or ''):
                ref = m.group(1)
                if not re.fullmatch('(S\\d+[a-z]?\\w*|Q[a-z]?\\w*)', ref, re.I) or (re.fullmatch('Q', ref, re.I) and name == 'who'):
                    continue
                if ref.upper() == rid.upper():
                    qs.append({'列': rid, '格': name, '問': f'row {rid} cites itself ({ref}); a row must cite a DIFFERENT row.'})
                elif ref.upper() not in have:
                    qs.append({'列': rid, '格': name, '問': f"{ref} is not a row in your table; cite only rows you filled ({', '.join(sorted(have))})."})
    return qs

def cmd_讀():
    import importlib.util
    import 免費AI池 as pool
    spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    _設定()
    done = _載(REP)
    todo = [(k, q) for k, q in _題們() if k not in done]
    print('待讀', len(todo), flush=True)

    def ask(p):
        for _ in range(3):
            try:
                time.sleep(random.uniform(3.0, 5.0))
                o = pool.ask('nvidia', p, model=MINI, max_tokens=1500, timeout=240, no_think=True)
                return re.sub('<think>.*?</think>', '', o or '', flags=re.S).strip()
            except Exception as e:
                print('  nim 重試：', type(e).__name__, str(e)[:80], flush=True)
                time.sleep(random.uniform(10, 30))
        return None
    for i, (k, q) in enumerate(todo, 1):
        ok, *_ = pm.check(q)
        if not ok:
            print('隱私篩擋：', k)
            continue
        t = T.出表(q)
        o = ask(QW.prompt1(t))
        rec = {'key': k, 'reply': o, '重填': None, '退回': []}
        if o:
            qs = 查表(t, T.解析表(o))
            if qs:
                rec['退回'] = qs
                o2 = ask(QW.prompt2(t, o, qs[:4]))
                rec['重填'] = o2
        with open(REP, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(f"{i}/{len(todo)} {k} {('ok' if o else '沒回')}{(' 退回重填' if rec['退回'] else '')}", flush=True)

def _載(p):
    out = {}
    if p.exists():
        for line in p.read_text(encoding='utf-8').splitlines():
            if line.strip():
                x = json.loads(line)
                out[x['key']] = x
    return out

def cmd_判():
    import 填表第2輪 as P2
    import 讀法修補 as Mx
    S = Mx.setup()
    _設定()
    rep = _載(REP)
    items = _題們()
    res = {}
    for k, q in items:
        x = rep.get(k)
        t = T.出表(q)
        a = (x or {}).get('重填') or (x or {}).get('reply')
        rows = T.解析表(a) if a else []
        if x is None or not a:
            r = {'status': '沒回'}
        elif not rows:
            r = {'status': '格式錯'}
        else:
            r = T.跑(t, rows, 覆蓋線=False)
            r['裸數字格'] = sum((1 for y in rows if len(y['cells']) > 2 and re.search('\\d', y['cells'][2]) and (not re.fullmatch('N\\d+', y['cells'][2].strip()))))
            r['重填後仍有表錯'] = len(查表(t, rows))
        res[k] = r | {'回覆': a or '', '退回': (x or {}).get('退回', []), '表': T.表文字(t)}
    gold = {k: 取題.取(k, 標答=True)['標答'] for k, _ in items if '~' not in k}
    gold |= {f'{k}~變形': v[1] for k, v in V1.變形.items()}
    gold |= {f'{k}~新變形': v[1] for k, v in 新變形.items()}
    c, why, m = ({'原題': Counter(), '變形': Counter(), '新變形': Counter()}, Counter(), Counter())
    for k, r in res.items():
        grp = '新變形' if k.endswith('~新變形') else '變形' if '~' in k else '原題'
        if r['status'] == '沒回':
            j = '沒回'
        elif r['status'] != 'ok':
            j = '拒'
        else:
            j = '對' if S.judge(r['value'], gold[k]) == '對' else '錯'
        r['判'], r['標答'] = (j, gold[k])
        c[grp][j] += 1
        if j in ('拒', '錯') and r['status'] not in ('沒回', '格式錯'):
            層, 類 = P2.分類(r)
            r['錯因'] = f'{層}／{類}' if j == '拒' else '答錯（編得出、值不對）'
            why[r['錯因']] += 1
        elif r['status'] == '格式錯':
            r['錯因'] = '格式錯（沒有表格列）'
            why[r['錯因']] += 1
        m['裸數字格'] += r.get('裸數字格', 0)
        m['退回重填'] += bool(r.get('退回'))
        m['重填後仍有表錯'] += bool(r.get('重填後仍有表錯'))
        m['用到複合關係'] += bool(re.search('(?im)\\|\\s*N\\d+\\s+(more|less|fewer) than (N\\d+ times|part )', r.get('回覆', '')))
    v1 = json.loads((D / 'result_取題30.json').read_text(encoding='utf-8'))
    d = {'作者': 'Claude子代理-#352填表第二輪', '時間': time.strftime('%Y-%m-%d %H:%M'), '讀者': f'NIM {MINI}（關思考）', '抽題': f'取題.開發題() 種子 {V1.種子} 前 {V1.題數}（同第一輪）', '統計': {k: dict(v) for k, v in c.items()}, '第一輪統計': v1['統計'], '錯因': dict(why.most_common()), '第一輪錯因': v1['錯因'], '指標': dict(m), '逐題': res}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('統計', '第一輪統計', '錯因', '第一輪錯因', '指標')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判, '題': lambda: print('\n'.join((f'{k}\t{q}' for k, q in _題們())))}[sys.argv[1]]()
