# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 填表_新批100_v14 as V14
N1 = V14.N1
T = N1.T
QW = N1.QW
REP_NIM = N1.D / '新批四100_回覆.jsonl'
REP_QW = N1.D / '新批四100_千問_回覆.jsonl'
OUT_QW = N1.D / 'result_新批四100v14_千問.json'
MAXTOK = 900

def _zg():
    p = '__internal__/ZeroGPU'
    if p not in sys.path:
        sys.path.insert(0, p)
    import zerogpu
    return zerogpu

def _清(o):
    return re.sub('<think>.*?</think>', '', o or '', flags=re.S).strip() or None

def _載(p):
    out = {}
    if p.exists():
        for line in p.read_text(encoding='utf-8').splitlines():
            if line.strip():
                x = json.loads(line)
                out[x['key']] = x
    return out

def cmd_讀(argv):
    a = argparse.ArgumentParser()
    a.add_argument('--題數', type=int, default=100)
    a.add_argument('--包', type=int, default=12)
    a = a.parse_args(argv)
    zg = _zg()
    chk = zg._privacy()
    V14._設定()
    done = set(_載(REP_QW))
    todo = []
    for k, q in V14.題們()[:a.題數]:
        if k in done:
            continue
        if not chk(q)[0]:
            print('隱私篩擋：', k, flush=True)
            continue
        todo.append((k, q, T.出表(q)))
    print('待讀', len(todo), '今日已用秒', zg._today_used()['今天秒數'], '/', zg.BUDGET, flush=True)
    for s in range(0, len(todo), a.包):
        part = todo[s:s + a.包]
        try:
            o1, _ = zg.ask_batch([QW.prompt1(t) for _, _, t in part], MAXTOK, chunk=a.包, privacy=False)
        except Exception as e:
            print('停（首填）：', str(e)[:200], flush=True)
            break
        recs = []
        for (k, q, t), o in zip(part, o1):
            rec = {'key': k, 'reply': _清(o), '重填': None, '退回': [], '讀者': 'Qwen3-8B@ZeroGPU', '提示1': QW.prompt1(t)}
            if rec['reply']:
                qs = N1._退回(t, rec['reply'])
                if qs:
                    rec['退回'] = qs[:4]
            recs.append((rec, t))
        need = [(r, t) for r, t in recs if r['退回']]
        if need:
            try:
                o2, _ = zg.ask_batch([QW.prompt2(t, r['reply'], r['退回']) for r, t in need], MAXTOK, chunk=a.包, privacy=False)
                for (r, _), o in zip(need, o2):
                    r['重填'] = _清(o)
            except Exception as e:
                print('重填停：', str(e)[:200], flush=True)
        with open(REP_QW, 'a', encoding='utf-8') as f:
            for r, _ in recs:
                if r['reply']:
                    f.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
        print(f"{s + len(part)}/{len(todo)} 有回覆 {sum((1 for r, _ in recs if r['reply']))}/{len(part)} 重填 {len(need)}", flush=True)

def _判(rep_path):
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    V14._設定()
    rep = _載(rep_path)
    out = {}
    for k, q in V14.題們():
        x = rep.get(k)
        if not x:
            continue
        t = T.出表(q)
        g = 取題.取(k, 標答=True)['標答']
        首 = N1._判一(t, x.get('reply'), g, S.judge)
        終 = N1._判一(t, x.get('重填') or x.get('reply'), g, S.judge)
        out[k] = {'判': 終['判'], '首填判': 首['判'], '標答': g, 'value': 終.get('value'), 'status': 終['status'], '拒答原因': 終.get('拒答原因'), '回覆': x.get('重填') or x.get('reply'), 'lines': 終.get('lines')}
    return out

def cmd_判(argv):
    r = _判(REP_QW)
    d = {'作者': 'Claude子代理-D線線長第十三任（#352 v14 千問臂）', '題數': len(r), '終稿': dict(Counter((v['判'] for v in r.values()))), '首填': dict(Counter((v['首填判'] for v in r.values()))), '錯': {k: (v['value'], v['標答']) for k, v in r.items() if v['判'] == '錯'}, '逐題': r}
    OUT_QW.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('題數', '終稿', '首填', '錯')}, ensure_ascii=False, indent=1))

def cmd_並排(argv):
    a, b = (_判(REP_NIM), _判(REP_QW))
    ks = sorted(set(a) & set(b))
    print('兩臂都讀過', len(ks), flush=True)
    print('NIM 臂', dict(Counter((a[k]['判'] for k in ks))), '｜千問臂', dict(Counter((b[k]['判'] for k in ks))), flush=True)
    print('轉移（NIM→千問）', dict(Counter((f"{a[k]['判']}→{b[k]['判']}" for k in ks if a[k]['判'] != b[k]['判']))), flush=True)
    print('千問錯：', {k: (b[k]['value'], b[k]['標答']) for k in ks if b[k]['判'] == '錯'}, flush=True)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判, '並排': cmd_並排}[sys.argv[1]](sys.argv[2:])
