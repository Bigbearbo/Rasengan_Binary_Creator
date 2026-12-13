# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ZeroGPU')
import 填表讀題 as T
import 填表第2輪 as P2
import 填表_Qwen as QW
import 填表_選擇題 as C
D = T.OUTD
OUT = D / 'result_改錯.json'
R3 = D / 'qwen_改錯輪_回覆.jsonl'
讀者 = {'GPT': None, 'Qwen': D / 'qwen_第1輪_回覆.jsonl', 'OpenRouter': D / 'openrouter_第1輪_回覆.jsonl', 'groq': D / 'groq_第1輪_回覆.jsonl'}
三類 = ('action 不在選單', 'relation 不在選單', '子句 id 不存在')

def _rep(name):
    if name == 'GPT':
        return T.解析回覆(C.GPT_REPLY.read_text(encoding='utf-8'))
    return QW._load(讀者[name])

def 跑全(side, rep):
    out = {}
    for k, info in side['題'].items():
        a = rep.get(k)
        rows = T.解析表(a) if a else []
        if not rows:
            out[k] = {'status': '沒回' if a is None else '格式錯', '回覆': a or ''}
            continue
        out[k] = T.跑(T.出表(info['q']), rows, 覆蓋線=False) | {'回覆': '\n'.join((x['原'] for x in rows))}
    return out

def cmd_重判():
    side = C._side()
    T.動作正規化開 = True
    runs = {}
    for name in 讀者:
        rep = _rep(name)
        T.關係正規化開 = False
        a = 跑全(side, rep)
        T.關係正規化開 = True
        b = 跑全(side, rep)
        runs[name] = (a, b)
    S, gold, s351 = C._gold()
    res = {}
    for name, (a, b) in runs.items():
        C._評(side, a, S, gold, s351)
        C._評(side, b, S, gold, s351)
        diff = [f"{k}：{a[k]['判']}→{b[k]['判']}" for k in a if a[k]['判'] != b[k]['判']]
        noid = sum((1 for r in b.values() if any(('does not exist; valid rows' in e['問'] for e in r.get('錯') or []))))
        res[name] = {'修正前': C._tab(side, a), '修正後': C._tab(side, b), '變化': diff, '舊對變錯或拒': [x for x in diff if '：對→' in x], '子句id不存在的題（聚焦錯誤）': noid}
    d = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    d['四家重判（現行入口：期間守門＋同義詞開）'] = res
    d['Qwen首輪_修正後'] = runs['Qwen'][1]
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(res, ensure_ascii=False)[:3000])
短選單 = 'action (pick one): has, gets, loses, gives, sells, costs, spends, earns, takes, needs\nrelation (pick one form): - | same as S# | N# times S# | N# more than S# | N# less than S# | per UNIT | per S# | part N# of S# | part N#/N# of S# | sum of S#, S# | diff of S#, S# | product of S#, S# | left of S# after S# | convert | given to WHO | split S# among N# | find S#\nrow ids: only the clause ids shown (S1, S2a…), Q, or a clause id plus a letter for a helper row (S2x).'

def prompt3(t, prev, errs):
    es = '\n'.join((f"- {e['列']} {e['格']}: {e['問']}" for e in errs[:6]))
    return QW._head() + '\n## Your problem\n' + T.表文字(t) + '\n\nYour previous table:\n' + prev.strip() + '\n\nThe program could not compile it:\n' + es + '\n\nAllowed values:\n' + 短選單 + '\n\nFix the table (you may change any row). Reply with the full corrected table only.\n\nFilled:\n'

def _選題(side):
    d = json.loads(OUT.read_text(encoding='utf-8'))
    base = d['Qwen首輪_修正後']
    pick = {}
    for k, r in base.items():
        if r.get('判') != '拒' or not r.get('錯'):
            continue
        errs = [e for e in r['錯'] if any((c in P2.分類({'status': '編不出', '錯': [e]})[1] for c in 三類))]
        if errs:
            pick[k] = (r, errs)
    return pick

def cmd_改錯():
    side = C._side()
    pick = _選題(side)
    items = [(k, prompt3(T.出表(side['題'][k]['q']), r['回覆'], errs)) for k, (r, errs) in pick.items()]
    print('題數', len(items))
    used = QW._ask(items, R3)
    d = json.loads(OUT.read_text(encoding='utf-8'))
    d['改錯輪GPU秒'] = round(used, 1)
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')

def cmd_判改錯():
    side = C._side()
    pick = _選題(side)
    rep = QW._load(R3)
    sub = {'題': {k: side['題'][k] for k in pick}}
    res = 跑全(sub, {k: rep.get(k) for k in pick})
    S, gold, s351 = C._gold()
    C._評(sub, res, S, gold, s351)
    d = json.loads(OUT.read_text(encoding='utf-8'))
    base = d['Qwen首輪_修正後']
    same = sum((1 for k in res if res[k].get('回覆', '').strip() == base[k]['回覆'].strip()))
    still = Counter()
    for k, r in res.items():
        for e in r.get('錯') or []:
            c = P2.分類({'status': '編不出', '錯': [e]})[1]
            if any((x in c for x in 三類)):
                still[c.split('（')[0]] += 1
                break
    d['改錯輪'] = {'說明': 'Qwen 首輪（修正後入口）被拒、錯誤屬三類的題：附錯誤訊息＋短選單，Qwen 改整張表 1 輪。', '題數': len(pick), '沒回': sum((1 for k in pick if k not in rep)), '統計': C._tab(sub, res), '救': sorted((k for k, r in res.items() if r['判'] == '對')), '新錯': sorted((k for k, r in res.items() if r['判'] == '錯')), '表原封不動': f'{same}/{len(res)}', '三類錯還在的題': dict(still), '對照（上次 A12 只問 1 格）': '156 題：救 0、新錯 1、95 題原表不動'}
    d['改錯輪逐題'] = res
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(d['改錯輪'], ensure_ascii=False))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'重判': cmd_重判, '改錯': cmd_改錯, '判改錯': cmd_判改錯}[sys.argv[1]]()
