# -*- coding: utf-8 -*-
import sys, re
from pathlib import Path
sys.dont_write_bytecode = True
sys.argv, 題號 = (sys.argv[:1] + ['--少'], sys.argv[1:])
G = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(G), str(G / '資訊句'), str(Path(__file__).resolve().parent)]
import io, contextlib
with contextlib.redirect_stderr(io.StringIO()):
    import 找反推 as A
from 分層 import 方程反推 as E
ids = 題號 or [k for k, r in A.逐.items() if k in A.卡 and r['判'] == '拒' and any(('equation(' in str(l) for l in A.卡[k]))]
ok = 0
for k in ids:
    ls, _, 狀 = A.S.拆卡(list(A.卡[k]))
    try:
        r = E.展開(ls)
        ok += 1
        print('✓', k, '標', A.逐.get(k, {}).get('標'), 狀, '；'.join((f"{x['量']}={x['值']}" for x in r['紀錄'])))
        if 題號:
            for l in r['全']:
                print('    ', re.sub('\\s*".*', '', str(l))[:150])
    except E.拒 as e:
        print('✗', k, 狀, str(e)[:100])
print('展開成功', ok, '/', len(ids))
