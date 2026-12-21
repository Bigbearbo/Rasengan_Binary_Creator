# -*- coding: utf-8 -*-
import os
import re
import sys
根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, 根)
os.chdir(根)
import 指揮前置

def 讀題(檔):
    t = open(檔, encoding='utf-8').read()
    t = re.sub('^[^\\n]*】gpt題\\s*', '', t)
    return [(q.strip(), a) for q, a in re.findall('(?ms)^(.+?)\\nAnswer:\\s*(\\S*)', t)]

def 跑(檔, 濾='', 印號=False):
    計 = {'對': 0, '錯': 0, '拒': 0}
    for i, (q, a) in enumerate(讀題(檔), 1):
        if 濾 and (not re.search(濾, q)):
            continue
        r = 指揮前置.事實表答(q)
        答 = r.get('答') if isinstance(r, dict) else None
        try:
            判 = '拒' if 答 is None else '對' if abs(float(答) - float(a.replace(',', ''))) < 1e-06 else '錯'
        except Exception:
            判 = '錯'
        計[判] += 1
        if 判 != '對':
            print((f'Q{i} ' if 印號 else '') + f"{判} {答} 標 {a} | {q[:150]} | {str(r.get('因') if isinstance(r, dict) else r)[:140]}")
    print(計)
    return 計
if __name__ == '__main__':
    參 = [x for x in sys.argv[1:] if x != '--號']
    跑(參[0], 參[1] if len(參) > 1 else '', '--號' in sys.argv)
