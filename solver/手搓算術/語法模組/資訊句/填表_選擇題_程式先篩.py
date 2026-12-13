# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 填表讀題 as T
import 填表_選擇題 as C
import 填表第2輪 as P2
OUT = T.OUTD / 'result_選擇題_程式先篩.json'
型別檢查 = False

def 開():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('選擇題_程式先篩', 1)))
    except Exception:
        return True

def _num(v):
    try:
        return Fraction(str(v))
    except (ValueError, ZeroDivisionError):
        return None

def _要整數(t):
    q = t['q']
    return bool(re.search('\\bhow many\\b', t['Q'], re.I)) and (not re.search('\\$|\\bcents?\\b|\\bdollars?\\b|\\d\\.\\d', q, re.I))

def _g1值(t):
    try:
        import 填表_G1影子 as G1
        cs = G1.算候選({'_': t['q']})['_']
        vals = {_num(c['value']) for c in cs if c.get('status') == 'ok' and _num(c.get('value')) is not None}
        return vals.pop() if len(vals) == 1 else None
    except Exception:
        return None

def 篩(t, rows_text, rid, key, opt, g1=None):
    if opt == 'other':
        return (False, 'other 不給選', None)
    if 型別檢查 and rid == 'Q' and (key == 'relation'):
        from 填表_引導閱讀 import 型別
        if not 型別(t['Q'], opt):
            return (False, '所求型別不合（each／share 要除，left 要減）', None)
    new = C._set(rows_text, rid, key, opt)
    r = T.跑(t, T.解析表(new), 覆蓋線=False, G1影子=False)
    if r['status'] != 'ok':
        return (False, f"程式腦{r['status']}：{str(r.get('拒答原因'))[:80]}", r)
    v = _num(r.get('value'))
    if v is None or v <= 0:
        return (False, f"值不合理：{r.get('value')}", r)
    if _要整數(t) and v.denominator != 1:
        return (False, f"問 how many 卻不是整數：{r.get('value')}", r)
    if g1 is not None and v != g1:
        return (False, f'和 G1 影子唯一候選 {g1} 不一致', r)
    return (True, '通過', r | {'回覆': new})

def 篩選項(t, rows_text, rid, key, opts):
    g1 = _g1值(t)
    out = []
    for o in opts:
        ok, why, r = 篩(t, rows_text, rid, key, o, g1)
        out.append({'選項': o, '留': ok, '原因': why, '值': (r or {}).get('value')})
    return (out, g1)

def cmd_離線():
    side = C._side()
    d = json.loads(C.OUT.read_text(encoding='utf-8'))
    base = d['Qwen首輪_同義詞層後']
    logs = [json.loads(x) for x in C.LOG.read_text(encoding='utf-8').splitlines() if x.strip()]
    r1 = {x['題']: x for x in logs if x['輪'] == 1}
    stored = d['選擇題']['最後狀態']
    S, gold, s351 = C._gold()
    per, dist = ({}, Counter())
    before, after, stored_j = ({}, {}, {})
    for k, x in r1.items():
        t = T.出表(side['題'][k]['q'])
        rows_text = base[k]['回覆']
        rid, key = x['格'].split('.')
        res, g1 = 篩選項(t, rows_text, rid, key, x['選項'])
        keep = [z for z in res if z['留']]
        dist[len(keep)] += 1
        ch = x['選']
        if ch in (None, 'other'):
            b = {'status': 'refused', 'value': None}
        else:
            new = C._set(rows_text, rid, key, ch)
            b = T.跑(t, T.解析表(new), 覆蓋線=False, G1影子=False)
        before[k] = b
        if not keep:
            a, how = ({'status': 'refused', 'value': None}, '剩 0 → 拒')
        elif len(keep) == 1:
            z = keep[0]
            a, how = ({'status': 'ok', 'value': z['值']}, '剩 1 → 直接用')
        elif ch in [z['選項'] for z in keep]:
            z = next((z for z in keep if z['選項'] == ch))
            a, how = ({'status': 'ok', 'value': z['值']}, '剩 ≥2 → Qwen 原選在其中')
        else:
            a, how = ({'status': 'refused', 'value': None}, '剩 ≥2 → Qwen 原選被篩掉，要重問（離線當拒）')
        after[k] = a
        jb = P2._judge(b, side['題'][k], gold, S, s351)
        ja = P2._judge(a, side['題'][k], gold, S, s351)
        js = stored.get(k, {}).get('判') or P2._judge({'status': stored[k]['status'], 'value': stored[k]['value']}, side['題'][k], gold, S, s351)
        stored_j[k] = js
        per[k] = {'格': x['格'], 'Qwen選': ch, 'G1值': None if g1 is None else str(g1), '選項': res, '剩': len(keep), '篩後做法': how, '篩前判': jb, '篩後判': ja, '原紀錄（含第2、3輪）': js}
    grp = lambda k: '改數' if side['題'][k]['批'] == '變形' else '原題'
    tab = lambda m: {g: dict(Counter((v[m] for k, v in per.items() if grp(k) == g))) for g in ('原題', '改數')}
    old_wrong = [k for k, j in stored_j.items() if j == '錯']
    out = {'說明': __doc__.split('\n\n')[1].strip(), '題數': len(per), '原紀錄（3 輪，result_選擇題.json）': tab('原紀錄（含第2、3輪）'), '篩前（第 1 輪 Qwen 原選，現行程式重算）': tab('篩前判'), '篩後': tab('篩後判'), '剩幾個選項': {str(n): c for n, c in sorted(dist.items())}, '篩後做法': dict(Counter((v['篩後做法'] for v in per.values()))), '原 34 錯': {'題數': len(old_wrong), '第1輪 Qwen 選的選項被篩掉': sorted((k for k in old_wrong if per[k]['Qwen選'] not in [z['選項'] for z in per[k]['選項'] if z['留']])), '篩後判': dict(Counter((per[k]['篩後判'] for k in old_wrong)))}, '原 1 救': {k: per[k]['篩後判'] for k, j in stored_j.items() if j == '對'}, '篩後救': sorted((k for k, v in per.items() if v['篩後判'] == '對')), '篩後錯': sorted((k for k, v in per.items() if v['篩後判'] == '錯')), '剩 1 直接用而對': sorted((k for k, v in per.items() if v['篩後做法'] == '剩 1 → 直接用' and v['篩後判'] == '對')), '逐題': per}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('逐題', '說明')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'離線': cmd_離線}[sys.argv[1]]()
