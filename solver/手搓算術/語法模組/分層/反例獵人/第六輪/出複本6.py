# -*- coding: utf-8 -*-
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '__internal__/語法模組')
import 取題
抽 = json.load(open(os.path.join(HERE, '抽樣.json'), encoding='utf-8'))
with open(os.path.join(HERE, '複本卡_6.jsonl'), 'w', encoding='utf-8') as f, open(os.path.join(HERE, '複本卡_6鼠.jsonl'), 'w', encoding='utf-8') as g:
    for i, k in enumerate(抽['抽'], 1):
        x = 取題.取(k)
        老 = 取題.取(k, 版='老實')
        dd = [y for y in 取題.開發題(標答=True) if y['題號'] == k][0] if False else None
        期 = None
        for y in 取題.開發題(標答=True):
            if y['題號'] == k:
                期 = y['標答']
                break
        base = {'題號': f'變形-獵1203c-{i:03d}', '期望': str(期), '原題': k, '種': '複本', '型': 抽['池'][k]['型'], '題': x['題目']}
        f.write(json.dumps(dict(base, 卡=老['卡']), ensure_ascii=False) + '\n')
        g.write(json.dumps(dict(base, 卡=x['卡']), ensure_ascii=False) + '\n')
print('複本', len(抽['抽']))
