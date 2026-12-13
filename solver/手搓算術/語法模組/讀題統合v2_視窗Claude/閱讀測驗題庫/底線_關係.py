# -*- coding: utf-8 -*-
import os, re, json, collections
這 = os.path.dirname(os.path.abspath(__file__))
題 = [json.loads(l) for l in open(os.path.join(這, '題庫_關係.jsonl'), encoding='utf-8') if l.strip()]

def 物(body):
    m = re.match('\\s*(\\w+)\\((.*)\\)\\s*$', body)
    a = [t.strip() for t in m.group(2).split(',')] if m else []
    名 = [t for t in a if not re.fullmatch('\\$?-?[\\d.,/%]+|\\?|-', t)]
    return (m.group(1) if m else '', 名[1] if len(名) > 1 else 名[0] if 名 else '', 名)
c = collections.defaultdict(collections.Counter)
for o in 題:
    if o['型'] == '兩數的關係':
        a, b = o['卡行'].split(' ｜ ')
        (pa, ia, na), (pb, ib, nb) = (物(a), 物(b))
        同 = ia == ib and pa not in ('rate', 'price') and (pb not in ('rate', 'price'))
        猜 = '加' if 同 else '乘'
        問 = (o.get('題問') or '').lower()
        if 同 and re.search('\\b(left|remain|more|fewer|less|difference|change|still|short)\\b', 問):
            猜 = '減'
        c['兩數的關係：單位一樣猜加（問句有 left／more 猜減）、不一樣猜乘'][猜 == o['答']] += 1
    elif o['型'] == '比的方向':
        s = o['句'].lower()
        n = re.search('quantity (\\S+) MORE', o['問']).group(1)
        猜 = '幾分之幾' if '/' in n or n.startswith('0.') or re.search('\\b(half|third|quarter|fraction|percent|%)\\b', s) else '少' if re.search('\\b(fewer|less|younger|shorter|cheaper|slower)\\b', s) else '多' if re.search('\\b(more|older|taller|longer|additional|extra)\\b', s) and (not re.search('\\btimes\\b|twice|double|triple', s)) else '倍'
        c['比的方向：看關鍵字（fewer／more／times／half）'][猜 == o['答']] += 1
    elif o['型'] == '時點':
        s = o['句'].lower()
        猜 = '末' if re.search('\\b(left|remain|remaining|now|end|after|finally|still)\\b', s) else '起'
        c['時點：句子有 left／now／after 猜末，不然猜起'][猜 == o['答']] += 1
    elif o['型'] == '用得到嗎':
        c['用得到嗎：全猜用得到'][o['答'] == '用得到'] += 1
for k, v in c.items():
    print(f'{k}｜{v[True]}／{v[True] + v[False]}＝{v[True] / (v[True] + v[False]):.0%}')
