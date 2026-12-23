# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def 主():
    出口, sys.stdout = (sys.stdout, sys.stderr)
    import 串接
    for 行 in sys.stdin:
        if not 行.strip():
            continue
        try:
            r = 串接.解(json.loads(行)['題'])
            說 = (r['新'] or (None, ''))[1] if r['誰答'] != '舊' else r['舊'][1]
            出 = {'答': r['答'], '誰答': r['誰答'], '說明': 說}
        except Exception as e:
            出 = {'答': None, '誰答': None, '說明': '', '例外': f'{type(e).__name__}：{e}'[:300]}
        出口.write(json.dumps(出, ensure_ascii=False) + '\n')
        出口.flush()
if __name__ == '__main__':
    主()
