# -*- coding: utf-8 -*-
import glob
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), '分層'))

def main(argv):
    import 事實表量測 as 量
    import 世界事實 as W
    函 = getattr(W, argv[0])
    帳檔 = argv[1] if len(argv) > 1 else max(glob.glob('__internal__/head_*.jsonl'), key=os.path.getmtime)
    帳 = 量.讀帳(帳檔)
    判們 = {k[1]: (v.get('事實表') or {}).get('判') for k, v in 帳.items()}
    n = 對 = 0
    for 尺 in 量.尺表:
        try:
            題們 = 量.尺題(尺)[1]
        except Exception:
            continue
        for d in 題們:
            if not isinstance(d, dict):
                continue
            r = 函(d.get('文') or '')
            if r:
                判 = 判們.get(d.get('號'))
                n += 1
                對 += 判 == '對'
                print(尺, d.get('號'), 判, r[:60], '|', (d.get('文') or '')[-90:])
    print(f'觸發 {n}（帳判對 {對}）｜帳 {帳檔}')
if __name__ == '__main__':
    main(sys.argv[1:])
