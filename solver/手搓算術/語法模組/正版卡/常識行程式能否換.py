# -*- coding: utf-8 -*-
import json, re, sys, glob, os
from fractions import Fraction as F
from collections import Counter
這裡 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(這裡))
from 分層 import 轉換層, 產出層, 常識工具
行式 = re.compile('^\\s*\\w+\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,\\s*(-?[\\d./]+)\\s*(?:,[^()]*)?\\)')

def 值(s):
    try:
        return F(s)
    except (ValueError, ZeroDivisionError):
        return None

def 單數(w):
    w = w.strip().lower()
    for a, b in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('ses', 's'), ('s', '')):
        if w.endswith(a) and len(w) > len(a) + 1:
            return w[:-len(a)] + b
    return w

def 程式換(甲, 乙):
    for a, b in ((甲, 乙), (單數(甲), 單數(乙))):
        try:
            return F(轉換層.換算率(a, b))
        except Exception:
            pass
    for w in (甲, 單數(甲)):
        n = 產出層.組大小(w)
        if n is not None:
            return F(n)
    return None
_庫 = json.load(open(os.path.join(os.path.dirname(這裡), '知識庫', '換算.json'), encoding='utf-8'))['換算']
定義常數 = {('percent', 'whole'): 100, ('whole', 'percent'): 100, ('whole', 'part'): 1, ('whole', 'whole'): 1}

def 庫查(甲, 乙, n):
    a, b = (單數(甲), 單數(乙))
    for e in _庫:
        if a not in [單數(w) for w in e.get('詞', [])]:
            continue
        c = e.get('換算', {})
        if '值' in c and 值(c['值']) == n and (單數(c.get('單位', '')) in (b, b + 's', '')):
            return e.get('語境')
        if '比例' in c and 值(c['比例']) in (n, 1 / n if n else None):
            return e.get('語境')
    return None
結果, 計 = ([], Counter())
for f in sorted(glob.glob(os.path.join(這裡, '批次*_寫手A.jsonl'))):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        for s in x['卡']:
            if '常識' not in s.split('"')[-1]:
                continue
            m = 行式.match(s)
            if not m:
                計['格式不是 謂詞(甲, 乙, N)'] += 1
                結果.append({'題號': x['題號'], '行': s, '判': '格式不是 謂詞(甲, 乙, N)'})
                continue
            甲, 乙, n = (m.group(1), m.group(2), 值(m.group(3)))
            p = 常識工具.解析(s)
            工 = 常識工具.查(p[0], p[1], p[3]) if p else None
            if 工 is not None:
                計['工具：' + 工[1].split('：')[0].split('（')[0]] += 0
            r = 工[0] if 工 else 程式換(甲, 乙)
            if r is None and n:
                r2 = 程式換(乙, 甲)
                r = 1 / r2 if r2 else None
            if r is not None and r == n:
                判 = '程式自己會' + (f"（{工[1].split('：')[0]}）" if 工 else '')
            elif 定義常數.get((單數(甲), 單數(乙))) == n:
                判 = '定義常數（百分＝100、整體＝1）'
            elif 庫查(甲, 乙, n) or 庫查(乙, 甲, n):
                判 = '知識庫查得到（要選語境）'
            elif r is not None:
                判 = '程式換得出但數不同'
            else:
                判 = '卡提供'
            計[判] += 1
            結果.append({'題號': x['題號'], '行': s[:160], '甲': 甲, '乙': 乙, '卡值': str(n), '程式值': str(r) if r is not None else None, '判': 判})
計 = Counter({k: v for k, v in 計.items() if v})
print(dict(計), '共', sum(計.values()))
for k in ('卡提供', '程式換得出但數不同'):
    c = Counter(((r['甲'], r['乙']) for r in 結果 if r['判'] == k))
    print(k, '前 15：', c.most_common(15))
if len(sys.argv) > 1:
    open(sys.argv[1], 'w', encoding='utf-8').write(json.dumps({'計': dict(計), '逐行': 結果}, ensure_ascii=False, indent=1))
