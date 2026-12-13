# -*- coding: utf-8 -*-
import json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
RES = MOD / '讀題整合研究'
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', RES):
    sys.path.insert(0, str(p))
import 逐句多路 as M
import 混合入口 as H
import 考v2_程式讀題 as X2
from 實驗_第四步 import judge
from 實驗_場景句 import 差
from 實驗_價格並列 import 考卷列
NAMES = ('補缺_遺失累計_開', '補缺_成本反推_開', '補缺_多所求_開')

def 切(on):
    n = 0
    for m in list(sys.modules.values()):
        d = getattr(m, '補缺強制', None)
        if isinstance(d, dict):
            for k in NAMES:
                d[k] = on
            n += 1
    return n

def main():
    t0 = time.time()
    M.說法正規化強制 = True
    M.場景句強制 = True
    H.逐句多路強制 = True
    X2.主線('Tom has 3 apples. How many apples does Tom have?')
    res = {'作者': 'Claude 分身-#355程式腦模擬補缺', '日期': time.strftime('%Y-%m-%d'), '開關': NAMES}
    sv = json.loads((RES / 'W109關係普查_全量.json').read_text(encoding='utf-8'))['逐題']
    offi = {}
    for i, x in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        offi[f'train-{i}'] = json.loads(x)
    sets = {'950': [(p, offi[p]['question'], offi[p]['answer'].split('####')[-1].strip().replace(',', '')) for p, v in sv.items() if v['證書'] != 'closed_source']}
    K, _ = M._K()
    D = K.load()
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, _ = K.split_ids(ids)
    sets['考卷'] = [(x['id'], x['q'], x['標答']) for x in json.loads((RES / '考卷.json').read_text(encoding='utf-8'))]
    sets['1577驗'] = [(p, D[p]['q'], D[p]['標答']) for p in ids if p not in set(tr)]
    sets['1577學'] = [(p, D[p]['q'], D[p]['標答']) for p in tr]
    sets['考卷v2A改寫'] = 考卷列('v2', 'A')
    for nm, L in sets.items():
        r = {}
        for on in (False, True):
            print('切', on, '模組數', 切(on), flush=True)
            r[on] = {}
            for pid, q, g in L:
                a = X2.主線(q) if nm in ('950',) or nm.endswith('改寫') else M.讀(q)
                r[on][pid] = {'判': judge(a['status'], a['value'], g), 'value': a['value'], '標答': g, '路由': a.get('路由')}
        res[nm] = 差(r[False], r[True])
        print(nm, {k: v for k, v in res[nm].items() if k != '改變'}, round(time.time() - t0), flush=True)
    for m in list(sys.modules.values()):
        d = getattr(m, '補缺強制', None)
        if isinstance(d, dict):
            d.clear()
    (HERE / '主線回歸.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
