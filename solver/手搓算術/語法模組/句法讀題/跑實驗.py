# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / '資訊句'))
import 概念填充 as F
import 讀題_LLM as R
import 程式腦
R.use_prompt('v3')

def needs_read(c):
    return bool(c.get('數量')) or bool(c.get('問句'))

def run_problem(e, mode, qwen):
    ctx = F.Ctx()
    lines_by_n = {}
    clauses = []
    for c in e['子句']:
        if not needs_read(c):
            F.track(c, ctx)
            continue
        t0 = time.time()
        if mode == 'A':
            con = F.choose_rule(c, ctx)
        else:
            con = qwen.get(f"{e['id']}|{c['n']}|{c['k']}", {}).get('概念', 'unread')
        lines = F.fill(con, c, ctx)
        if not lines and con != 'skip':
            src = c['原文'].replace('"', "'")
            lines_by_n.setdefault(c['n'], []).append(f'unread("{src}", 子句填不出 {con})')
        elif not lines and c.get('數量'):
            src = c['原文'].replace('"', "'")
            lines_by_n.setdefault(c['n'], []).append(f'unread("{src}", 有數但選 skip)')
        clauses.append({'n': c['n'], 'k': c['k'], '子句': c['子句'], '原形': c['原形'], '概念': con, '資訊句': lines, '秒': time.time() - t0})
        lines_by_n.setdefault(c['n'], []).extend(lines)
    has_ask = any((l.startswith('ask(') for ls in lines_by_n.values() for l in ls))
    reply = '\n'.join((f'#{n}: {l}' for n in sorted(lines_by_n) for l in lines_by_n[n]))
    sents = e['句']
    objs, rows = R.build(sents, reply)
    bad_lines = {r['行'] for r in rows if r.get('守門')}
    for cl in clauses:
        cl['讀懂'] = bool(cl['資訊句']) and (not any((l in bad_lines for l in cl['資訊句'])))
    try:
        r = 程式腦.solve(objs)
    except Exception as ex:
        r = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': f'例外：{type(ex).__name__}: {ex}'}
    if r['status'] == 'ok':
        miss = R.unused_literals(sents, objs, r['prefix'])
        if miss:
            r = dict(r, status='refused', value=None, 拒答原因=f"有字面數沒用到：{', '.join(map(str, miss[:3]))}")
        else:
            uf = R.unused_fact(objs, r['value'])
            if uf:
                r = dict(r, status='refused', value=None, 拒答原因=f'有資訊句沒用到：{uf}')
            elif Fraction(r['value']).denominator != 1:
                r = dict(r, status='refused', value=None, 拒答原因=f"非整數答案：{r['value']}")
    if not has_ask and r['status'] != 'ok':
        r = dict(r, 拒答原因='沒有問句（ask 沒填出）；' + str(r.get('拒答原因')))
    return {'id': e['id'], 'q': e['q'], '句': sents, '子句': clauses, 'lines': R.解析.render(objs, '英'), 'status': r['status'], 'value': r.get('value'), 'prefix': r.get('prefix'), '拒答原因': r.get('拒答原因'), '方程': r.get('方程')}

def main():
    roles, mode, dst = (Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
    qwen = {}
    if '--qwen' in sys.argv:
        qd = json.loads(Path(sys.argv[sys.argv.index('--qwen') + 1]).read_text(encoding='utf-8'))
        qwen = {f"{x['id']}|{x['n']}|{x['k']}": x for x in qd['選擇']}
    data = json.loads(roles.read_text(encoding='utf-8'))
    t0 = time.time()
    res = [run_problem(e, mode, qwen) for e in data['題']]
    meta = {'模式': mode, '角色檔': roles.name, '題數': len(res), '秒': round(time.time() - t0, 1), 'ok': sum((r['status'] == 'ok' for r in res))}
    dst.write_text(json.dumps({'meta': meta, '題': res}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(meta, ensure_ascii=False))
if __name__ == '__main__':
    main()
