# -*- coding: utf-8 -*-
import collections, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', HERE):
    sys.path.insert(0, str(p))
import 逐句多路 as M
import 場景句 as S
import 混合入口 as H
import 考v2_程式讀題 as X2
from 實驗_第四步 import judge
from 實驗_場景句 import 重播, 差

def 考卷列(名, 半=None):
    if 名 == 'C':
        exam = json.loads((HERE / '考卷v3_保留C.json').read_text(encoding='utf-8'))
        keep = {x['原'] for x in exam['題']}
    else:
        keep = set(json.loads((HERE / '考卷v2_AB切分.json').read_text(encoding='utf-8'))[半])
        exam = json.loads((HERE / '考卷v2.json').read_text(encoding='utf-8'))
    return [(x['id'], x['改寫'], x['標答']) for x in exam['題'] if x['原'] in keep]

def main():
    t0 = time.time()
    M.說法正規化強制 = True
    M.場景句強制 = True
    H.逐句多路強制 = True
    res = {'作者': 'Claude 分身-#355價錢合計', '日期': time.strftime('%Y-%m-%d')}
    A = {}
    for mode in () if '快' in sys.argv else ('嚴', '中', '收斂', '寬'):
        r = {}
        for on in (False, True):
            S.價格並列強制 = on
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
        S.價格並列強制 = on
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
    sets['考卷v2A改寫'] = 考卷列('v2', 'A')
    if '保留' in sys.argv:
        sets['考卷v2B改寫'] = 考卷列('v2', 'B')
        sets['保留C改寫'] = 考卷列('C')
    for nm, L in sets.items():
        r = {}
        for on in (False, True):
            S.價格並列強制 = on
            r[on] = {}
            for pid, q, g in L:
                a = X2.主線(q) if nm.endswith('改寫') else M.讀(q)
                r[on][pid] = {'判': judge(a['status'], a['value'], g), 'value': a['value'], '標答': g, '路由': a.get('路由')}
        res[nm] = 差(r[False], r[True])
        print(nm, {k: v for k, v in res[nm].items() if k != '改變'}, round(time.time() - t0), flush=True)
    M.說法正規化強制 = None
    M.場景句強制 = None
    S.價格並列強制 = None
    H.逐句多路強制 = None
    (HERE / 'result_價格並列.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
