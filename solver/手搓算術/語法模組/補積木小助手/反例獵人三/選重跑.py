# -*- coding: utf-8 -*-
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OK = ['018', '027', '028', '036', '047', '053', '059', '069', '076', '082', '083', '086', '090', '096', '114', '130', '134', '149', '155', '161', '167']
ids = {'變形-獵1202d-' + k for k in OK}
n = 0
with open(os.path.join(HERE, '候選卡_重跑.jsonl'), 'w', encoding='utf-8') as f:
    for l in open(os.path.join(HERE, '候選卡_d1.jsonl'), encoding='utf-8'):
        x = json.loads(l)
        if x['題號'] in ids:
            f.write(l)
            n += 1
print(n)
