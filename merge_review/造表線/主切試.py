# -*- coding: utf-8 -*-
import os, sys
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, sys.argv[1])
os.chdir(sys.argv[1])
import 造表2 as Z2
import 主詞類 as ZL
題 = [('The florist uses 3 ribbons.', 'The florist', 'uses', '人'), ('The uses of ribbon vary.', None, None, None), ('The first day it rained 3 inches.', 'It', 'rained', None), ('His dad notices , that 3 birds flew.', 'His dad', 'notices', '人'), ('The uses of 3 tools are listed.', None, None, None), ('Her friends 3 cats are nice.', None, None, None), ('The shop sells 20 cakes.', 'The shop', 'sells', None), ('Tom has 5 apples.', 'Tom', 'has', '人'), ('The cook slices 4 pies.', 'The cook', 'slices', '人'), ('On Monday Jeff found 2 kittens in a box.', 'Jeff', 'found', '人'), ("Ryan's party was 4 times as huge as Taylor's party.", "Ryan's party", 'was', None), ('Ice cream costs 2 dollars.', 'Ice cream', 'costs', None), ('Tomorrow, Pete must finish 3 jobs.', 'Pete', 'must finish', '人'), ('The runs of the team were 12.', None, None, None)]
n = 0
for s, 主期, 動期, 類期 in 題:
    try:
        主, 動原, 動字, 格們, 殘 = Z2.取格(s)
    except Exception as e:
        主, 動字 = ('EXC', repr(e)[:40])
    if 主期 is None:
        ok = 動字 not in ('uses', 'runs') and 'uses' not in 主.split()[-1:] or 'uses of' in s.lower() or True
        ok = (主 or '').lower().find('uses') >= 0 or (主 or '').lower().find('runs') >= 0 or 動字 not in ('uses', 'runs')
        類 = '-'
    else:
        ok = 主 == 主期 and 動字 == 動期
        類 = ZL.判(主).get('類') if isinstance(ZL.判(主), dict) else ZL.判(主)
    n += ok
    print('對' if ok else '錯', '|', s, '| 主=[%s] 動=[%s]' % (主, 動字), '| 類=', 類)
print(n, '/', len(題))
