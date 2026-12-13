# -*- coding: utf-8 -*-
import sys, time
sys.path.insert(0, '__internal__/ai-call')
import 免費AI池 as pool
p = 'Rewrite: \'Tom bought 3 pens at $2 each.\' as two short sentences. Reply JSON {"rewrite": [..]}'
for m in pool.NIM_ROTATE:
    t = time.time()
    try:
        r = pool.ask('nvidia', p, model=m, max_tokens=300, timeout=60, no_think=True)
        print(m, round(time.time() - t, 1), r[:80].replace('\n', ' '))
    except Exception as e:
        print(m, round(time.time() - t, 1), 'ERR', str(e)[:80])
