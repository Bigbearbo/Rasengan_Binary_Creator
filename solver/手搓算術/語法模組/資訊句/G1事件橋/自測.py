# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import G1事件橋 as 橋
rt = 橋.載入(*sys.argv[1:3])
base = ['have(tom, cupcake, 25, start). "a" #1', 'have(zed, cupcake, 7, start). "b" #1', 'transfer(tom, mary, cupcake, 5, -). "c" #2', 'transfer(tom, ann, cupcake, mul(1/2, have(tom, cupcake, ?, now)), -). "d" #3', 'change(zed, cupcake, -3, -). "e" #4']
ok = True
for q, exp in [('have(mary, cupcake, ?, now)', '5'), ('have(ann, cupcake, ?, now)', '10'), ('have(tom, cupcake, ?, now)', '10'), ('have(zed, cupcake, ?, now)', '4'), ('add(have(tom, cupcake, ?, now), have(zed, cupcake, ?, now))', '14'), ('have(tom, cupcake, ?, start)', '25')]:
    r = 橋.答(base + [f'ask({q}). "q" #5'], rt)
    ok &= r['status'] == 'ok' and r['value'] == exp
    print(exp, r)
over = 橋.答(['have(tom, cupcake, 2, start). "a" #1', 'transfer(tom, mary, cupcake, 5, -). "c" #2', 'ask(have(tom, cupcake, ?, now)). "q" #3'], rt)
ok &= over['status'] == '拒' and 'NEGATIVE' in over['reason']
ok &= 橋.合判(None, ['答案為負：-12'], {'status': 'ok', 'value': '13'})['status'] == '拒'
ok &= 橋.合判(None, ['LLM 失敗：x'], {'status': 'ok', 'value': '13'})['來源'] == 'G1事件橋'
ok &= 橋.合判('12', [], {'status': 'ok', 'value': '13'})['status'] == '拒'
print('OK' if ok else 'FAIL')
