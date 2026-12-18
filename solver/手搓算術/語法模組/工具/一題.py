# -*- coding: utf-8 -*-
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

def main(argv):
    看表 = '--表' in argv
    argv = [a for a in argv if a != '--表']
    if argv[:1] == ['--檔']:
        題們 = [l.strip() for l in open(argv[1], encoding='utf-8') if l.strip()]
    else:
        題們 = argv
    import 指揮前置 as Z
    for q in 題們:
        r = Z.事實表答(q)
        print(f"{r.get('判')} {r.get('答')} ｜{str(r.get('因'))[:160]}｜{r.get('來源')}｜{q[:90]}")
        if 看表 and r.get('表'):
            print(r['表'])
if __name__ == '__main__':
    main(sys.argv[1:])
