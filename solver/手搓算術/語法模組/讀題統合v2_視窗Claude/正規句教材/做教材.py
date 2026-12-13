# -*- coding: utf-8 -*-
import sys, os, json, re, collections
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句')]
import 解析 as J
from 分層 import 轉換層 as C, 說正規句 as S

def 讀檔(名):
    p = os.path.join(GM, '正版卡', 名)
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if os.path.exists(p) else []
題文 = {}
for 名 in ('批次1_題目.jsonl', '批次2_題目.jsonl'):
    for d in 讀檔(名):
        題文[d['題號']] = d.get('question') or ' '.join(d.get('sentences', []))
調過 = set(re.findall('"(train-\\d+)"', open(os.path.join(HERE, '..', '正規句試跑', '試跑.py'), encoding='utf-8').read()))
要考 = {d['題號'] for d in 讀檔('批次1_題目.jsonl')} - 調過
統 = {w: collections.Counter() for w in ('列式', '事件')}
收 = {'列式': {}, '事件': {}}
張 = 0
for 檔 in ('正版卡_共用.jsonl', '批次1_寫手A.jsonl', '批次2_寫手A.jsonl', '批次1_寫手B.jsonl'):
    for x in 讀檔(檔):
        k = x['題號']
        if not k.startswith('train-'):
            continue
        try:
            ps = J.parse(x['卡'])
            r0 = C.答(ps, 開=C.全功能)
        except Exception:
            continue
        if r0['status'] != 'ok':
            continue
        張 += 1
        q = 題文.get(k) or ' '.join(dict.fromkeys((s.get('原文') for s in sorted(ps, key=lambda s: s.get('句號') or 0) if s.get('原文'))))
        for w in ('列式', '事件'):
            if k in 收[w]:
                continue
            r = S.說得通(ps, w, 原答=r0['value'])
            if '答' in r:
                收[w][k] = {'題號': k, '題目': q, '題目完整': k in 題文, '改寫': ' '.join(r['句']), '答': r['答'], '卡來源': 檔, '寫卡人': x.get('寫卡人'), '可當範例': k not in 要考}
                統[w]['通'] += 1
            else:
                統[w][r['說不出'].split('：')[0][:18]] += 1
for w in 收:
    with open(os.path.join(HERE, f'教材_{w}.jsonl'), 'w', encoding='utf-8') as f:
        for v in 收[w].values():
            f.write(json.dumps(v, ensure_ascii=False) + '\n')
    print(w, '收', len(收[w]), '題（可當範例', sum((1 for v in 收[w].values() if v['可當範例'])), '）｜', dict(統[w]))
print('程式算得出的卡', 張, '張')
json.dump({'作者': '視窗Claude（程式）', '程式算得出的卡': 張, '統計': {w: dict(統[w]) for w in 統}, '收': {w: len(收[w]) for w in 收}}, open(os.path.join(HERE, 'result_做教材.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
