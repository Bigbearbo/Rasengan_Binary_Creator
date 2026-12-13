# -*- coding: utf-8 -*-
import collections, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', HERE):
    sys.path.insert(0, str(p))
import 逐句多路 as M
import 混合入口 as H
import 混合入口_守門 as G
import 考v2_程式讀題 as X2
from 實驗_第四步 import judge

def 重播(mode):
    import 探索模式 as X
    codex = json.loads(G.CODEX_SHADOW.read_text(encoding='utf-8'))
    stored = json.loads(G.STORED.read_text(encoding='utf-8'))['題']
    probs = {json.loads(x)['id']: json.loads(x)['question'] for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()}
    gold = X.load_gold()
    out = {}
    for r in codex['rows']:
        i = r['id']
        row, q = (stored[i], probs[i])
        replies = iter((a['補']['回覆'] or '' for a in row['混合']['讀']))
        h = H.入口(row['接頭'], 題目=q, 呼叫=lambda *_: next(replies, ''), 放行=mode)
        out[i] = {'判': judge(h['final']['status'], h['final'].get('value'), gold[i]), '路由': h['路由'], 'value': h['final'].get('value'), '標答': gold[i]}
    return out

def 差(a, b):
    return {'關': dict(collections.Counter((x['判'] for x in a.values()))), '開': dict(collections.Counter((x['判'] for x in b.values()))), '對變錯或拒': [i for i in a if a[i]['判'] == '對' and b[i]['判'] != '對'], '新錯': [i for i in a if a[i]['判'] != '錯' and b[i]['判'] == '錯'], '新對': [i for i in a if a[i]['判'] != '對' and b[i]['判'] == '對'], '改變': [{'題': i, '關': a[i]['判'], '開': b[i]['判'], '路由': b[i].get('路由'), '值': b[i].get('value'), '標答': b[i].get('標答')} for i in a if (a[i]['判'], a[i].get('value')) != (b[i]['判'], b[i].get('value'))]}

def main():
    t0 = time.time()
    M.說法正規化強制 = True
    res = {'作者': 'Claude 分身-#355場景句', '日期': time.strftime('%Y-%m-%d')}
    H.逐句多路強制 = True
    A = {}
    for mode in () if '快' in sys.argv else ('嚴', '中', '收斂', '寬'):
        r = {}
        for on in (False, True):
            M.場景句強制 = on
            r[on] = 重播(mode)
        A[mode] = 差(r[False], r[True])
        print('955', mode, {k: v for k, v in A[mode].items() if k != '改變'}, round(time.time() - t0), flush=True)
    res['955重播'] = A
    sv = json.loads((HERE / 'W109關係普查_全量.json').read_text(encoding='utf-8'))['逐題']
    offi = {}
    for i, x in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        offi[f'train-{i}'] = json.loads(x)
    L = [(p, offi[p]['question'], offi[p]['answer'].split('####')[-1].strip().replace(',', '')) for p, v in sv.items() if v['證書'] != 'closed_source']
    r = {}
    for on in (False, True):
        M.場景句強制 = on
        r[on] = {}
        for pid, q, g in L:
            a = X2.主線(q)
            r[on][pid] = {'判': judge(a['status'], a['value'], g), '路由': a['路由'], 'value': a['value'], '標答': g}
    res['W109有表未證書'] = 差(r[False], r[True])
    print('950', {k: v for k, v in res['W109有表未證書'].items() if k != '改變'}, round(time.time() - t0), flush=True)
    K, _ = M._K()
    D = K.load()
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, _ = K.split_ids(ids)
    sets = {'考卷': [(x['id'], x['q'], x['標答']) for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))], '1577驗': [(p, D[p]['q'], D[p]['標答']) for p in ids if p not in set(tr)], '1577學': [(p, D[p]['q'], D[p]['標答']) for p in tr]}
    for nm, L in sets.items():
        r = {}
        for on in (False, True):
            M.場景句強制 = on
            r[on] = {}
            for pid, q, g in L:
                a = M.讀(q)
                r[on][pid] = {'判': judge(a['status'], a['value'], g), 'value': a['value'], '標答': g, '路由': '逐句多路' + ('（說法正規化）' if a.get('說法正規化') and a['status'] == 'ok' else ''), 'lines': a.get('lines')}
        res[nm] = 差(r[False], r[True])
        print(nm, {k: v for k, v in res[nm].items() if k != '改變'}, round(time.time() - t0), flush=True)
    M.說法正規化強制 = None
    M.場景句強制 = None
    H.逐句多路強制 = None
    res['逐句多路例外'] = H.逐句多路例外[:10]
    (HERE / 'result_場景句.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
