# -*- coding: utf-8 -*-
import json
import random
import re
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD / '資訊句'))
sys.path.insert(0, str(MOD / '讀法收割'))
import 收割v2 as V
import 讀題_LLM as R
import 讀題_查說明 as Q
程式腦 = R.程式腦
OUT = HERE / '資料.json'
SEED = 1126
ARITH = ('add', 'sub', 'mul', 'div', 'convert', 'neg')
SYSTEM = Q.INTRO['A'] + '\n\nConcept catalog (name, then a one-line summary):\n' + Q.CATALOG + '\n\n' + Q.CORE

def norm(q):
    return re.sub('[^a-z0-9]+', ' ', q.lower()).strip()

def to_reply(lines, sents):
    out = []
    for L in lines:
        m = re.search('\\s#(\\d+)$', L)
        n = int(m.group(1))
        head = L[:m.start()]
        suf = ' ' + R.解析._quote(sents[n - 1], True) if 1 <= n <= len(sents) else None
        if suf and head.endswith(suf):
            body = head[:-len(suf)]
        else:
            k = head.rfind('. "')
            body = head[:k + 1] if k >= 0 else head
        out.append(f'#{n}: {body.strip()}')
    return '\n'.join(out)

def solve_reply(sents, reply):
    objs, rows = R.build(sents, reply)
    try:
        r = 程式腦.solve(objs)
    except Exception:
        return None
    return Fraction(r['value']) if r.get('status') == 'ok' else None

def walk_have(s):
    return re.findall('have\\(([^,()]+),\\s*([^,()]+),\\s*\\?', s)

def target_only(sents, reply, gold):
    lines = reply.split('\n')
    idx = [i for i, x in enumerate(lines) if re.match('#\\d+: ask\\((%s)\\(' % '|'.join(ARITH), x)]
    if not idx:
        return (reply, None)
    i = idx[0]
    n = re.match('#(\\d+):', lines[i]).group(1)
    body = lines[i].split(': ', 1)[1]
    hv = walk_have(body)
    items = list(dict.fromkeys((it.strip() for _, it in hv)))
    owners = list(dict.fromkeys((o.strip() for o, _ in hv)))
    qtext = sents[int(n) - 1].replace('"', "'")
    cands = []
    if hv and len(items) == 1 and (len(owners) >= 2) and body.startswith('ask(add('):
        cands.append(f"ask(partof(?, [{', '.join(owners)}], {items[0]})).")
    for it in items:
        cands.append(f'ask(have(all, {it}, ?, now)).')
        cands.append(f'ask(quantity(?, {it}, "{qtext}")).')
    for o, it in hv:
        cands.append(f'ask(have({o.strip()}, {it.strip()}, ?, now)).')
    for c in dict.fromkeys(cands):
        new = lines[:i] + [f'#{n}: {c}'] + lines[i + 1:]
        r = '\n'.join(new)
        if solve_reply(sents, r) == gold:
            return (r, c)
    return (reply, '換不成')

def main():
    ok, st = V.load()
    probs, bad = ([], 0)
    stat = {'已驗證': len(ok), 'ask算式': 0, '換成目標': 0, '換不成': 0}
    for pid, p in sorted(ok.items(), key=lambda kv: int(kv[0].split('-')[1])):
        sents = R.sentences(p['q'])
        reply = to_reply(p['lines'], sents)
        gold = Fraction(p['值'])
        if solve_reply(sents, reply) != gold:
            bad += 1
            continue
        tr, how = target_only(sents, reply, gold)
        if how is not None:
            stat['ask算式'] += 1
            stat['換不成' if how == '換不成' else '換成目標'] += 1
        probs.append({'id': pid, 'q': p['q'], '句': sents, '來源': p['來源'], '原樣': reply, '只寫目標': tr, '換法': how, 'norm': norm(p['q'])})
    stat['build重算不符排除'] = bad
    groups = {}
    for x in probs:
        groups.setdefault(x['norm'], []).append(x['id'])
    keys = sorted(groups)
    random.Random(SEED).shuffle(keys)
    nval = round(len(keys) * 0.2)
    val = {i for k in keys[:nval] for i in groups[k]}
    for x in probs:
        x['切'] = '驗收' if x['id'] in val else '訓練'
        del x['norm']
    stat['訓練'] = sum((x['切'] == '訓練' for x in probs))
    stat['驗收'] = sum((x['切'] == '驗收' for x in probs))
    OUT.write_text(json.dumps({'_meta': {'寫': 'Claude子代理（小千問LoRA讀題）2026-11-26', 'system': SYSTEM, '統計': stat, '種子': SEED}, '題': probs}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(stat, ensure_ascii=False), len(SYSTEM))
if __name__ == '__main__':
    main()
