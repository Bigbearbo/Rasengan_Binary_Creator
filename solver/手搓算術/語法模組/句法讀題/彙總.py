# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
INFO = HERE.parent / '資訊句'
sys.path.insert(0, str(INFO))
C_FILES = {'中央24': INFO / '讀題_LLM_結果_中央24_v3_B7.json', '探索200': INFO / '探索模式_正式_結果_W70_1000_20261125.json'}
CACHE = INFO / '讀題_LLM_快取.jsonl'

def frac(x):
    try:
        return Fraction(str(x).replace(',', '').strip())
    except (ValueError, ZeroDivisionError, TypeError):
        return None

def sent_lines(lines):
    out = {}
    for l in lines or []:
        m = re.search('#(\\d+)\\s*$', l)
        if not m:
            continue
        n = int(m.group(1))
        w = re.match('\\s*([a-z]+)\\(', l)
        w = w.group(1) if w else '?'
        if w == 'ask':
            w2 = re.match('\\s*ask\\(\\s*([a-z]+)', l)
            w = 'ask:' + (w2.group(1) if w2 else '?')
        out.setdefault(n, []).append(w)
    return out

def sent_read_rate(sents, lines):
    by = sent_lines(lines)
    need = [i for i, s in enumerate(sents, 1) if re.search('\\d', s) or s.rstrip().endswith('?')]
    ok = [i for i in need if by.get(i) and 'unread' not in by[i]]
    return (len(ok), len(need))

def main():
    import 讀題_LLM as R
    gold_uns = R.load_gold('未解')
    c24 = {t['id']: t for t in json.loads(C_FILES['中央24'].read_text(encoding='utf-8'))['題']}
    exp = {t['id']: t for t in json.loads(C_FILES['探索200'].read_text(encoding='utf-8'))['題']}
    qw = json.loads((HERE / '小千問選擇.json').read_text(encoding='utf-8'))
    qsel = {f"{x['id']}|{x['n']}|{x['k']}": x for x in qw['選擇']}
    ds_sec = {}
    for line in CACHE.read_text(encoding='utf-8').split('\n'):
        if line.strip():
            r = json.loads(line)
            if r.get('variant') == 'A' and r.get('sec') is not None:
                ds_sec[r['id']] = r['sec']
    summ = {}
    agree = Counter()
    for name in ('中央24', '探索200'):
        A = json.loads((HERE / f'結果_{name}_A.json').read_text(encoding='utf-8'))['題']
        B = json.loads((HERE / f'結果_{name}_B.json').read_text(encoding='utf-8'))['題']
        Cmap = c24 if name == '中央24' else exp
        gold = {k: v['gold'] for k, v in c24.items()} if name == '中央24' else gold_uns
        res = {}
        for tag, rows in (('A', A), ('B', B)):
            t = Counter()
            sr = [0, 0]
            cl = [0, 0]
            right, wrong = ([], [])
            for e in rows:
                g = frac(gold.get(e['id']))
                if e['status'] == 'ok':
                    ok = g is not None and frac(e['value']) == g
                    t['對' if ok else '錯'] += 1
                    (right if ok else wrong).append(e['id'])
                else:
                    t['拒'] += 1
                a, b = sent_read_rate(e['句'], e['lines'])
                sr[0] += a
                sr[1] += b
                cl[0] += sum((c['讀懂'] for c in e['子句']))
                cl[1] += len(e['子句'])
            res[tag] = {'對錯拒': dict(t), '對': right, '錯': wrong, '句讀懂': sr, '子句讀懂': cl}
        t = Counter()
        sr = [0, 0]
        right, wrong = ([], [])
        secs = []
        for e in A:
            c = Cmap[e['id']]
            fin = c['final']
            g = frac(gold.get(e['id']))
            if fin['status'] == 'ok':
                ok = g is not None and frac(fin['value']) == g
                t['對' if ok else '錯'] += 1
                (right if ok else wrong).append(e['id'])
            else:
                t['拒'] += 1
            a, b = sent_read_rate(e['句'], c['A'].get('lines'))
            sr[0] += a
            sr[1] += b
            if e['id'] in ds_sec:
                secs.append(ds_sec[e['id']] / max(1, len(e['句'])))
            cby = sent_lines(c['A'].get('lines'))
            ab = {f"{x['n']}|{x['k']}": x['概念'] for x in e['子句']}
            for x in e['子句']:
                q = qsel.get(f"{e['id']}|{x['n']}|{x['k']}")
                if not q:
                    continue
                bcon = q['概念']
                acon = x['概念']
                cset = cby.get(x['n'], [])
                cset2 = {w.split(':')[-1] for w in cset if (w.startswith('ask:') if q['問句'] else not w.startswith('ask:'))}
                agree['總'] += 1
                agree['同A'] += bcon == acon
                agree['同C'] += bcon in cset2
                agree['同A或C'] += bcon == acon or bcon in cset2
                agree['A同C'] += acon in cset2
                agree['C有概念'] += bool(cset2 - {'unread'})
                agree['B選unread'] += bcon == 'unread'
        res['C'] = {'對錯拒': dict(t), '對': right, '錯': wrong, '句讀懂': sr, '每句秒': round(sum(secs) / len(secs), 3) if secs else None, '有秒題數': len(secs)}
        summ[name] = res
    summ['小千問一致'] = dict(agree)
    summ['小千問'] = qw['meta']
    pool = [x for x in qw['選擇']]
    pick = random.Random(2127).sample(pool, 30)
    summ['人工判樣本'] = [{'id': x['id'], 'n': x['n'], 'k': x['k'], '子句': x['子句'], '問句': x['問句'], '小千問': x['概念']} for x in pick]
    (HERE / '彙總.json').write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding='utf-8')
    for name in ('中央24', '探索200'):
        for tag in 'ABC':
            r = summ[name][tag]
            print(name, tag, r['對錯拒'], '句讀懂', r['句讀懂'], '子句讀懂', r.get('子句讀懂'), '錯', r['錯'], '每句秒', r.get('每句秒'))
    print(summ['小千問一致'], summ['小千問'])
if __name__ == '__main__':
    main()
