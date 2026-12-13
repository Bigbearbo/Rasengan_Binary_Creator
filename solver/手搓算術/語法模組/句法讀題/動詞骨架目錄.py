# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
import spacy
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, '解壓', '拆句紀錄.json')
G1 = '__internal__/視窗AI(APP)用\\G1_世界核心規格_v2_對照與驗收_20261127.json'
OUT_J = os.path.join(HERE, '解壓', '動詞骨架目錄.json')
OUT_M = os.path.join(HERE, '解壓', '動詞骨架目錄.md')
MARKERS = {'比較': {'more', 'fewer', 'less', 'than', 'times', 'twice', 'half', 'thrice', 'as'}, '每': {'per', 'each', 'every', 'a', 'an'}, '錢': {'$', 'dollars', 'dollar', 'cents', 'cost', 'costs', 'price'}, '給': {'to', 'from'}, '百分': {'%', 'percent'}, '分數': {'third', 'quarter', 'fourth', 'fifth', '/'}, '剩': {'left', 'remaining', 'rest', 'remain'}, '時長': {'hours', 'hour', 'minutes', 'days', 'weeks', 'years', 'months'}}

def _consistency(d, th=0.8):
    tot = sum((sum(c.values()) for c in d.values()))
    ok = sum((sum(c.values()) for c in d.values() if c.most_common(1)[0][1] / sum(c.values()) >= th))
    hit = sum((c.most_common(1)[0][1] for c in d.values()))
    return (round(ok / tot, 3), round(hit / tot, 3), len(d))

def pred(line):
    m = re.match('\\s*([a-z_]+)\\(', line)
    if not m:
        return None
    p = m.group(1)
    if p == 'ask':
        return None
    return p

def main():
    nlp = spacy.load('en_core_web_sm', disable=['ner'])
    rows = json.load(open(LOG, encoding='utf-8'))
    g1 = json.load(open(G1, encoding='utf-8'))
    comp = {m['en']: m.get('components', '') for m in g1['mapping']}
    for m in g1['mapping']:
        for a in m.get('aliases', []) or []:
            comp.setdefault(a, m.get('components', ''))
    verb_pred = collections.defaultdict(collections.Counter)
    mark_pred = collections.defaultdict(collections.Counter)
    vmark_pred = collections.defaultdict(collections.Counter)
    n_atoms = n_lab = 0
    examples = collections.defaultdict(list)
    for r in rows:
        for text, lines in zip(r['原子句'], r['資訊句']):
            n_atoms += 1
            ps = [p for p in (pred(x) for x in lines) if p]
            if not ps:
                continue
            n_lab += 1
            doc = nlp(text)
            root = next((t for t in doc if t.dep_ == 'ROOT'), None)
            v = root.lemma_.lower() if root is not None else '?'
            if root is not None and root.pos_ not in ('VERB', 'AUX'):
                v = f'({root.pos_}){v}'
            key = '+'.join(sorted(set(ps)))
            verb_pred[v][key] += 1
            low = {t.lower_ for t in doc}
            mk = tuple(sorted((n for n, ws in MARKERS.items() if low & ws)))
            mark_pred[mk][key] += 1
            vmark_pred[v, mk][key] += 1
            if len(examples[v, key]) < 2:
                examples[v, key].append({'原子句': text, '資訊句': lines[:3]})
    verbs = sorted(verb_pred.items(), key=lambda kv: -sum(kv[1].values()))
    tot = sum((sum(c.values()) for _, c in verbs))
    cum, table = (0, [])
    for v, c in verbs:
        s = sum(c.values())
        cum += s
        top, topn = c.most_common(1)[0]
        table.append({'動詞': v, '原子句': s, '累計涵蓋': round(cum / tot, 3), '最常概念': top, '最常概念占比': round(topn / s, 3), '概念種數': len(c), 'G1元件': '／'.join(sorted({comp.get(p, '?') for p in top.split('+')})), '分布': dict(c.most_common(6)), '例': examples[v, top]})
    k_at = {k: next((i + 1 for i, t in enumerate(table) if t['累計涵蓋'] >= k), None) for k in (0.5, 0.8, 0.9)}
    pure = sum((t['原子句'] for t in table if t['最常概念占比'] >= 0.8))
    res = {'說明': '原子句主要動詞→資訊句概念（ask 除外）→G1 元件；資料＝#348 v0 拆句紀錄（DeepSeek 讀對的開發題）', '原子句': n_atoms, '有資訊句的原子句': n_lab, '動詞種數': len(table), '涵蓋50%要幾個動詞': k_at[0.5], '涵蓋80%要幾個動詞': k_at[0.8], '涵蓋90%要幾個動詞': k_at[0.9], '動詞八成對到同一概念的原子句占比': round(pure / tot, 3), '預測力（八成一致占比, 多數命中率, 鍵種數）': {'只看動詞': _consistency(verb_pred), '只看功能詞標記': _consistency(mark_pred), '動詞＋標記': _consistency(vmark_pred)}, '標記→概念': {'+'.join(k) or '（無）': dict(c.most_common(4)) for k, c in sorted(mark_pred.items(), key=lambda kv: -sum(kv[1].values()))[:25]}, '目錄': table}
    json.dump(res, open(OUT_J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    L = ['# 動詞骨架目錄（#348 下一包起點；Claude 11-27）', '', f'原子句 {n_atoms}，有資訊句 {n_lab}；動詞 {len(table)} 種。涵蓋 50%／80%／90% 原子句要 {k_at[0.5]}／{k_at[0.8]}／{k_at[0.9]} 個動詞；「動詞八成時候對到同一概念」的原子句占 {pure / tot:.0%}。', '', '| 動詞 | 原子句 | 累計 | 最常概念（占比） | 概念種數 | G1 元件 | 例 |', '|---|---|---|---|---|---|---|']
    for t in table[:40]:
        ex = t['例'][0]['原子句'][:60] if t['例'] else ''
        L.append(f"| {t['動詞']} | {t['原子句']} | {t['累計涵蓋']:.0%} | {t['最常概念']}（{t['最常概念占比']:.0%}） | {t['概念種數']} | {t['G1元件']} | {ex} |")
    open(OUT_M, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print({k: v for k, v in res.items() if k != '目錄'})
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
