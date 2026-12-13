# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    sys.path.insert(0, str(_p))
sys.stdout.reconfigure(encoding='utf-8')
名, q = (sys.argv[1], sys.argv[2])
if 名 == '想':
    import 思考迴圈 as T
    x = T.想(q)
    print(x['答'], x['拒因'], x['工具'])
    for s in x['步']:
        print('   ', s)
elif 名 == '引擎':
    import 引擎
    r = 引擎.解(q)
    print(r.get('欄'), r.get('答'), r.get('路'), str(r.get('拒因'))[:200])
else:
    import 思考迴圈_方程 as 方
    print(getattr(方, 名)(q))
