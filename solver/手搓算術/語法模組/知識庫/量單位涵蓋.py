# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(HERE))
import 建基礎詞 as B
from nltk.corpus import wordnet as wn
NUM = '(?:\\d[\\d,]*(?:\\.\\d+)?|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|half|several|few)'
PAT = re.compile('(?<![A-Za-z])' + NUM + "[\\s-]+([A-Za-z]+(?:'s)?)", re.I)
TIME_PERIOD = {'week', 'month', 'year', 'decade', 'century', 'fortnight', 'weekend', 'weekday', 'semester', 'millennium', 'quarter', 'season', 'night', 'morning', 'afternoon', 'evening', 'lifetime', 'term'}
QUANT = {'dozen', 'pair', 'couple', 'score', 'gross', 'ream', 'quire', 'brace', 'trio', 'duo', 'quartet', 'deck', 'half'}
NOISE = {'in', 'as', 'a', 'an', 'are', 'at', 't', 's', 'b', 'r', 'v', 'h', 'm', 'l', 'g', 'p', 'words', 'word', 'birthday', 'last', 'today', 'real', 'sent', 'key', 'bell', 'cola', 'emu', 'barn', 'gray', 'nail', 'candle', 'cd', 'head', 'digit', 'line', 'section', 'sector', 'point', 'standard', 'grade', 'weight', 'date', 'nut', 'mark', 'link', 'cable', 'shovel', 'tesla', 'mole', 'finger', 'palm', 'bath', 'block', 'case', 'bar', 'bit', 'unit', 'advantage', 'span', 'cord', 'moon', 'maturity', 'night', 'morning', 'afternoon', 'evening', 'season', 'term', 'lifetime', 'few', 'several', 'of', 'and', 'the', 'more', 'times', 'time', 'other', 'same', 'half', 'total', 'piece', 'bs', 'chain', 'pole', 'hand', 'key', 'x'}
FIXED_COUNT = ('邊數', '腳數', '輪數', '面數', '腕數', '鐘面')
ROOTS = None

def lemma(w):
    w = w.lower().removesuffix("'s")
    irr = {'feet': 'foot', 'inches': 'inch', 'pennies': 'penny', 'centuries': 'century', 'lbs': 'lb', 'hrs': 'hr', 'mins': 'min', 'secs': 'sec', 'yds': 'yd', 'kilos': 'kilo', 'quarters': 'quarter', 'dice': 'die', 'geese': 'goose'}
    if w in irr:
        return irr[w]
    m = wn.morphy(w, 'n')
    if m == w and w.endswith('s') and (len(w) > 3) and wn.synsets(w[:-1], 'n'):
        return w[:-1]
    if m:
        return m
    return w[:-1] if w.endswith('s') and len(w) > 3 else w

def wn_unit(w):
    global ROOTS
    if ROOTS is None:
        ROOTS = ({wn.synset(x) for x in ('unit_of_measurement.n.01', 'monetary_unit.n.01', 'time_unit.n.01')}, wn.synset('containerful.n.01'))
    unit = cont = False
    for s in wn.synsets(w, 'n'):
        for path in s.hypernym_paths():
            ps = set(path)
            if ROOTS[0] & ps:
                if ROOTS[1] in ps:
                    cont = True
                else:
                    unit = True
    return (unit, cont)

def kb_words(conv_path):
    d = json.loads(Path(conv_path).read_text(encoding='utf-8'))
    out = {}
    for e in d['換算']:
        if str(e.get('語境', '')).startswith(FIXED_COUNT):
            continue
        for w in e.get('詞', []):
            for part in re.split('[／/]', w):
                part = part.strip().lower()
                if part:
                    out.setdefault(lemma(part) if ' ' not in part else part, e['id'])
    return out

def table_words():
    out = set()
    for p in (MOD.parent / '轉換庫' / '轉換表.json', MOD / '單位' / '補充表.json'):
        d = json.loads(p.read_text(encoding='utf-8'))
        out |= {lemma(w) for w in d['單位英文']}
    return out

def count():
    c = Counter()
    for _, q in B.rows():
        q = q.replace('’', "'")
        for m in PAT.finditer(q):
            c[lemma(m.group(1))] += 1
    return c

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--before', default=None, help='舊版 換算.json（量前後對照）')
    a = ap.parse_args()
    now = kb_words(HERE / '換算.json')
    old = kb_words(a.before) if a.before else {k: v for k, v in now.items() if v <= 40}
    tab = table_words()
    c = count()
    lex = {}
    for w, n in c.items():
        if w in NOISE or (len(w) < 2 and w not in ('¢',)):
            continue
        unit, cont = wn_unit(w)
        if w in now or w in tab or w in TIME_PERIOD or (w in QUANT) or (unit and (not cont)):
            lex[w] = n
    total = sum(lex.values())

    def cov(kb):
        hit = {w: n for w, n in lex.items() if w in kb or w in tab}
        return (sum(hit.values()), hit)
    nb, hb = cov(old)
    na, ha = cov(now)
    rows = []
    for w, n in sorted(lex.items(), key=lambda x: -x[1]):
        src = '單位表' if w in tab else f'換算#{now[w]}' if w in now else None
        rows.append({'詞': w, '詞次': n, '涵蓋': src, '全背前已涵蓋': w in hb})
    miss = [r for r in rows if not r['涵蓋']]
    res = {'說明': __doc__.split('\n')[0], '建立': 'Claude子代理（知識庫全背）2026-11-25', '分母': {'單位詞種': len(lex), '單位詞次': total}, '全背前': {'涵蓋詞次': nb, '涵蓋率': round(nb / total, 4), '涵蓋詞種': len(hb)}, '全背後': {'涵蓋詞次': na, '涵蓋率': round(na / total, 4), '涵蓋詞種': len(ha)}, '還沒涵蓋前20': [(r['詞'], r['詞次']) for r in miss[:20]], '逐詞': rows}
    (HERE / '四庫單位統計.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: res[k] for k in ('分母', '全背前', '全背後', '還沒涵蓋前20')}, ensure_ascii=False))
if __name__ == '__main__':
    main()
