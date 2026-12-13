# -*- coding: utf-8 -*-
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
排除 = {'變形-獵1202e1-036', '變形-獵1202e1-044', '變形-獵1202e1-073', '變形-獵1202e1-074', '變形-獵1202e1-043'}
out = []
for b in sys.argv[2:]:
    d = json.load(open(os.path.join(HERE, f'主鏈結果_{b}.json'), encoding='utf-8'))
    ks = [c for c in d['結果'] if '拆不了' not in c]
    逐 = d['結果'][ks[-1]]['逐題（不含批次2）']
    for l in open(os.path.join(HERE, f'候選卡_{b}.jsonl'), encoding='utf-8'):
        x = json.loads(l)
        v = 逐.get(x['題號']) or {}
        if v.get('判') == '錯' and x['題號'] not in 排除:
            out.append(l)
open(os.path.join(HERE, sys.argv[1]), 'w', encoding='utf-8').writelines(out)
print(len(out))
