# -*- coding: utf-8 -*-
import json
import pickle
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
INFO = HERE.parent / '資訊句'
sys.path.insert(0, str(INFO))
import 解析 as P
import 程式腦 as B
ANS = Path('__internal__/視窗AI(APP)用\\TRAIN未解_答案_離線驗收用_W70_20261125.jsonl')
W109 = Path('__internal__/FORMAL-3.json')
OUT = HERE / '資料_1577.json'

def frac(x):
    try:
        return Fraction(str(x).replace(',', '').replace('$', ''))
    except Exception:
        return None

def main():
    gold = {}
    for x in ANS.read_text(encoding='utf-8').splitlines():
        if x.strip():
            r = json.loads(x)
            gold[r['id']] = frac(r.get('answer', r.get('gold')))
    w = json.loads(W109.read_text(encoding='utf-8'))
    w109ok = {k for k, v in w['datasets']['GSM8K-train']['answered'].items() if v.get('status') == 'correct'}
    del w
    PR = pickle.loads((INFO / '缺一塊全掃_掃.pkl').read_bytes())
    res = json.loads((INFO / '缺一塊全掃_結果_20261126.json').read_text(encoding='utf-8'))
    out, stat = ({}, {'基準對': 0, '補救回對': 0, 'W109已對扣除': 0, '重算不符': 0})
    for pid, Pp in PR.items():
        f = Pp['基準']['收斂']
        if f['status'] != 'ok' or frac(f['value']) != gold.get(pid):
            continue
        stat['基準對'] += 1
        if pid in w109ok:
            stat['W109已對扣除'] += 1
            continue
        s = Pp['源'][f['源']]
        cand = [x for x in (s['A'], s.get('B')) if x and x['status'] == 'ok' and (frac(x['value']) == frac(f['value']))]
        out[pid] = {'id': pid, 'q': Pp['q'], '句': Pp['句'], 'lines': cand[0]['lines'], '值': str(f['value']), '來源': f"{f['源']}｜{f.get('放行')}"}
    for row in res['deepseek_例']:
        if row['判'] != '對':
            continue
        pid = row['題號']
        stat['補救回對'] += 1
        if pid in w109ok:
            stat['W109已對扣除'] += 1
            continue
        L = row.get('A資訊句') or row.get('B資訊句')
        Pp = PR[pid]
        out[pid] = {'id': pid, 'q': Pp['q'], '句': Pp['句'], 'lines': L, '值': str(row['值']), '來源': f"缺一塊補｜{row['源']}"}
    del PR
    keep = {}
    for pid, d in out.items():
        try:
            r = B.solve(P.parse(d['lines']))
            v = frac(r.get('value')) if r.get('status') == 'ok' else None
        except Exception:
            v = None
        if v is None or v != gold.get(pid):
            stat['重算不符'] += 1
            d['重算不符'] = True
        keep[pid] = d
    stat['收錄'] = len(keep)
    OUT.write_text(json.dumps({'_meta': {'作者': 'Claude子代理（吸收DeepSeek）', '日期': '2026-11-26', '統計': stat, '說明': __doc__}, '題': keep}, ensure_ascii=False, indent=0), encoding='utf-8')
    print(json.dumps(stat, ensure_ascii=False))
if __name__ == '__main__':
    main()
