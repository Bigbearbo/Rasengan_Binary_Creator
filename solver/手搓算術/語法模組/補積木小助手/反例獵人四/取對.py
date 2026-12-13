# -*- coding: utf-8 -*-
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
f = '__internal__/result_正版卡全部_方言_只問未知_a2二二總開.json'
d = json.load(open(f, encoding='utf-8'))
ks = [c for c in d['結果'] if '拆不了' not in c]
逐 = d['結果'][ks[-1]]['逐題（不含批次2）']
ok = [k for k, v in 逐.items() if v.get('判') == '對' and k.startswith('train-')]
json.dump(ok, open(os.path.join(HERE, 'ok.json'), 'w', encoding='utf-8'))
print(len(逐), len(ok))
