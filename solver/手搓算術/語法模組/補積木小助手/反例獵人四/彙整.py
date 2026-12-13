# -*- coding: utf-8 -*-
import json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
卡檔 = sys.argv[1] if len(sys.argv) > 1 else '候選卡_1202.jsonl'
結檔 = sys.argv[2]
卡 = {}
for l in open(os.path.join(HERE, 卡檔), encoding='utf-8'):
    if l.strip():
        x = json.loads(l)
        卡[x['題號']] = x
d = json.load(open(結檔, encoding='utf-8'))
ks = [c for c in d['結果'] if '拆不了' not in c]
最後 = ks[-1]
逐 = d['結果'][最後].get('逐題（不含批次2）', {})

def 首答(k):
    前 = ''
    for c in ks:
        v = d['結果'][c].get('逐題（不含批次2）', {}).get(k) or {}
        if v.get('判') in ('對', '錯'):
            return c[len(前):].lstrip('＋') or c
        前 = c
    return None
cnt = collections.Counter()
for k, x in 卡.items():
    v = 逐.get(k)
    判 = (v or {}).get('判')
    cnt[判] += 1
    if 判 == '錯':
        print('==', k, x['來源'], x['種'], '期望', x['期望'], '主鏈', v.get('值'), '首答欄', 首答(k))
        import re
        s = []
        for c in x['卡']:
            m = re.search('"(.*)" #', c)
            if m and m.group(1) not in s:
                s.append(m.group(1))
        print('   ', ' '.join(s)[:600])
        print('   ASK:', x['卡'][-1][:200])
print(cnt)
