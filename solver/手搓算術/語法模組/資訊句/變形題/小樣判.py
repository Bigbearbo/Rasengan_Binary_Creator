# -*- coding: utf-8 -*-
import sys, json, collections
sys.path.insert(0, '..')
import 變形題工廠 as F
S = F.S
S.setup()
gold = S.X.load_gold()
rows = {json.loads(l)['id']: json.loads(l) for l in open(F.JL, encoding='utf-8')}
G = json.load(open(F.GP, encoding='utf-8'))

def jd(d, ans):
    if d is None or d.get('err'):
        return '未讀'
    if d['status'] != 'ok':
        return '拒'
    return S.judge(d['value'], ans)
pids = sorted({k[2:] for k in G})
cnt = {t: collections.Counter() for t in 'oab'}
pair = {t: collections.Counter() for t in 'ab'}
ex = []
for p in pids:
    g = str(gold[p]).replace(',', '')
    jo = jd(G.get('o-' + p), g)
    cnt['o'][jo] += 1
    for t in 'ab':
        r = rows[p + '-' + t]
        j = jd(G.get(t + '-' + p), r['答'])
        cnt[t][j] += 1
        if jo == '對':
            pair[t][j] += 1
            if j != '對':
                ex.append({'id': p + '-' + t, '判': j, '原句': r['原q'], '新句': r['q'], '標答': r['答'], '新值': (G.get(t + '-' + p) or {}).get('value'), '新拒因': (G.get(t + '-' + p) or {}).get('拒答原因'), '原讀法': G['o-' + p]['lines'], '新讀法': G[t + '-' + p]['lines']})
demo = None
for p in pids:
    r = rows[p + '-a']
    d = G.get('a-' + p)
    if d and d['status'] == 'ok' and (S.judge(d['value'], r['答']) == '對') and (G['o-' + p]['status'] == 'ok'):
        demo = {'id': p + '-a', '原題': r['原q'], '變形題': r['q'], '數字對應': r['數字對應'], '新讀法': d['lines'], '程式腦答': d['value'], '標答': r['答'], '判': '對'}
        break
out = {'題數': len(pids), '原題讀對': dict(cnt['o']), 'a': dict(cnt['a']), 'b': dict(cnt['b']), '配對_原題對的': {t: dict(pair[t]) for t in 'ab'}, '例_原對變不對': ex[:6], '實例': demo}
json.dump(out, open(F.OUTD / 'google小樣判分.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('例_原對變不對', '實例')}, ensure_ascii=False))
print(json.dumps(demo, ensure_ascii=False)[:1500])
for e in ex[:5]:
    print(e['id'], e['判'], e['原句'][:150], '||', e['新句'][:150], e['標答'], e['新值'], e['新拒因'])
