# -*- coding: utf-8 -*-
import json, os, re, sys, time, collections
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(MOD)]
import 詞形通用 as G
出 = MOD / '知識庫' / '詞形庫.json'
門檻比例 = 0.1
_動形 = ('原形', '現在三單', '過去', '過去分詞', '進行')
_名形 = ('單', '複')
_限定 = {'a', 'an', 'the', 'his', 'her', 'their', 'my', 'your', 'our', 'its', 'each', 'every', 'this', 'that', 'these', 'those', 'some', 'many', 'few', 'several', 'of', 'per'}

def _wn():
    try:
        from nltk.corpus import wordnet as wn
        wn.synsets('dog')
        return wn
    except Exception:
        return None

def 常用度(wn, l, p):
    if wn is None:
        return None
    計 = {}
    for q, wp in (('v', wn.VERB), ('n', wn.NOUN), ('a', wn.ADJ)):
        計[q] = sum((x.count() for s in wn.synsets(l, wp) for x in s.lemmas() if x.name().lower() == l))
    總 = sum(計.values())
    return None if 總 == 0 else 計.get(p, 0) / 總

def 常用動(wn, l, 門=20):
    return wn is not None and sum((x.count() for s in wn.synsets(l, wn.VERB) for x in s.lemmas() if x.name().lower() == l)) >= 門

def 建(題集們=('隨機開發', '開發', '外池')):
    import 引擎
    文們 = []
    for 名 in 題集們:
        if 名 in ('驗收半', '隨機驗收'):
            raise SystemExit('不碰驗收半／隨機驗收')
        文們 += [q for _號, q, _g, _s in 引擎.題集(名)]
    見 = collections.defaultdict(lambda: {'見': 0, '見形': collections.Counter(), '形名': collections.Counter(), '名證': 0})
    for q in 文們:
        try:
            recs = G.讀句(q)
        except Exception:
            continue
        for i, r in enumerate(recs):
            p, l, w = (r.get('詞性'), (r.get('原形') or '').lower(), (r.get('原字') or '').lower())
            if p not in ('v', 'n') or not re.fullmatch('[a-z][a-z\\-]*', l) or (not re.fullmatch("[a-z][a-z\\-']*", w)):
                continue
            x = 見[l, p]
            x['見'] += 1
            x['見形'][w] += 1
            前 = recs[i - 1] if i else None
            if p == 'n' and 前 is not None and (前.get('詞性') == '數' or (前.get('原字') or '').lower() in _限定):
                x['名證'] += 1
            形 = r.get('形') if p == 'v' else '複' if r.get('數') == '複' or w != l else '單'
            if 形:
                x['形名'][形] += 1
    wn = _wn()
    詞, 反, 濾 = ({}, collections.defaultdict(list), {})
    for (l, p), x in sorted(見.items()):
        度 = 常用度(wn, l, p)
        if p == 'n' and 度 is not None and (度 < 門檻比例) and (x['名證'] < 2) and 常用動(wn, l):
            for w in x['見形']:
                濾[f'{w}|{p}'] = f"WordNet {p} 占 {度:.0%}（<{門檻比例:.0%}），見 {x['見']} 次、前有限定詞／數字 {x['名證']} 次"
            continue
        if 度 is None and x['見'] < 2:
            continue
        形 = {f: G.生(l, p, f) for f in (_動形 if p == 'v' else _名形)}
        詞.setdefault(l, {})[p] = {'見': x['見'], '見形': dict(x['見形']), '形': 形, '常用度': None if 度 is None else round(度, 3)}
        for f, w in 形.items():
            if [p, l, f] not in 反[w]:
                反[w].append([p, l, f])
    濾 = {k: v for k, v in 濾.items() if not any((e[0] == k.split('|')[1] for e in 反.get(k.split('|')[0], [])))}
    d = {'_meta': {'說明': '訂正吸收四任 12-09 #390：看過的詞（v／n）的全部變化型；濾掉＝常被誤讀的詞性（WordNet 占比 <10%，或沒次數且只見 1 次）', '題集': list(題集們), '題數': len(文們), '建': time.strftime('%Y-%m-%d %H:%M'), '門檻比例': 門檻比例, 'WordNet': wn is not None, '詞數': len(詞), '濾掉數': len(濾)}, '詞': 詞, '反查': dict(反), '濾掉': 濾}
    json.dump(d, open(出, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    return d
if __name__ == '__main__':
    集 = ('隨機開發', '開發', '外池')
    if '--題集' in sys.argv:
        集 = tuple(sys.argv[sys.argv.index('--題集') + 1].split(','))
    d = 建(集)
    m = d['_meta']
    print(f"詞形庫：{m['題數']} 題 → {m['詞數']} 個原形、濾掉 {m['濾掉數']} 個「字|詞性」 → {出}")
    for k in ('buy|n', 'make|n', 'buys|n', 'makes|n'):
        print(' ', k, d['濾掉'].get(k, '（沒濾／沒見過）'))
