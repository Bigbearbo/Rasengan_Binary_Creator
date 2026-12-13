# -*- coding: utf-8 -*-
import json, os, sys, re, collections
from fractions import Fraction as F
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 識字幹 as G, 因果模擬 as CS

def n(x):
    try:
        return F(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None
題 = []
for l in open('GPT開發題.jsonl', encoding='utf-8'):
    if l.strip():
        d = json.loads(l)
        q = re.sub('\\s+', ' ', d['題目']).strip()
        if re.search('\\$|%|/|\\__internal__/b(?:each|every|per|times|twice|half|percent|average|equally|dollars?|cents?)\\b', q):
            continue
        題.append((d['題號'], re.split('(?<=[.?!]) (?=[A-Z$\\d])', q), n(d['標答'])))

def 量():
    對 = set()
    錯 = []
    for i, 句, g in 題:
        try:
            r = G.寫(句)
        except Exception:
            r = None
        if not r:
            continue
        try:
            R = CS.模擬(r[0])
            v = R[0].get('值') if R and R[0].get('判') == '答' else None
        except Exception:
            v = None
        if v is None:
            continue
        對.add(i) if n(v) == g else 錯.append(i)
    return (對, 錯)
基, 錯0 = 量()
print('字表原樣：對', len(基), '錯', 錯0, '（候選題', len(題), '）')
候 = [(w, '進') for w in 'folded folds spotted spots drew draws painted paints planted plants stitched knitted knits wrote writes built builds sewed sews caught catches recorded carved glued'.split()] + [(w, '出') for w in 'popped burst spilled wilted melted tore ripped erased deleted crumpled dropped cracked threw tossed'.split()]
累 = set(基)
for w, k in 候:
    G._表[w] = k
    對, 錯 = 量()
    print(f'  加 {w}＝{k}：對 {len(對)}（+{len(對 - 累)}）錯 {錯}')
    if 錯:
        del G._表[w]
        print('    → 這個字拿掉')
    else:
        累 = 對
print('加完：對', len(累))
