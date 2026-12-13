# -*- coding: utf-8 -*-
import sys, os, json, glob, re, collections
from fractions import Fraction as F
G = os.path.expanduser('~/mnt/Agent共用/專案/手搓算術/語法模組')
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
from 分層 import 轉換層 as C, 方言 as D, 拆所求 as S
官 = {}
for i, l in enumerate(open(G + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8')):
    官[f'train-{i}'] = json.loads(l)['answer'].split('####')[-1].strip().replace(',', '')
out = []
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    n = int(re.search('批次(\\d+)_', f).group(1))
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        if not k.startswith('train-'):
            continue
        卡 = x['卡']
        有參 = any((str(y).lstrip().startswith(('參考算法', 'ref_algo', 'reference')) for y in 卡))
        try:
            新, 參, 狀 = S.拆卡(list(卡))
        except Exception as e:
            新, 參, 狀 = (list(卡), None, '拆炸')

        def 跑(行):
            try:
                ps = D.讀卡(行)
                r = C.答(ps, 開=C.全功能, 行守門=C.層守門(ps))
            except Exception as e:
                r = {'status': '炸', 'reason': repr(e)[:50]}
            if r['status'] != 'ok':
                return ('拒', str(r.get('reason'))[:40])
            try:
                return ('對' if F(r['value']) == F(官[k]) else '錯', '')
            except Exception:
                return ('錯', '')
        a = 跑(list(卡))
        b = 跑(新)
        事 = sum((1 for y in 新 if re.match('\\s*(change|give|buy|sell|eat|spend|lose|take|transfer|pay|use|add|remove|receive|get|make|pick|donate|save|earn)\\w*\\(', str(y))))
        out.append({'題號': k, '批': n, '原樣': a[0], '原樣因': a[1], '只問': b[0], '只問因': b[1], '拆': 狀, '事件行': 事, '行數': len(新)})
json.dump(out, open('/tmp/g1w/只問結果.json', 'w', encoding='utf-8'), ensure_ascii=False)
c = collections.Counter
print('全部', len(out), '原樣', dict(c((o['原樣'] for o in out))), '只問', dict(c((o['只問'] for o in out))))
for 段, f in (('批次1-15', lambda o: o['批'] <= 15), ('批次16以後', lambda o: o['批'] >= 16)):
    L = [o for o in out if f(o)]
    print(段, len(L), '拆', dict(c((o['拆'] for o in L))), '原樣', dict(c((o['原樣'] for o in L))), '只問', dict(c((o['只問'] for o in L))))
for 有 in (0, 1):
    L = [o for o in out if (o['事件行'] > 0) == bool(有)]
    print('有事件行' if 有 else '沒事件行', len(L), '只問', dict(c((o['只問'] for o in L))))
print('只問拒因', c((re.sub('[：（].*', '', o['只問因']) for o in out if o['只問'] == '拒')).most_common(8))
