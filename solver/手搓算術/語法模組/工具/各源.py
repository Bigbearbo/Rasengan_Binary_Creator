# -*- coding: utf-8 -*-
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.chdir(os.path.dirname(HERE))

def main(argv):
    題們 = [l.strip() for l in open(argv[1], encoding='utf-8') if l.strip()] if argv[:1] == ['--檔'] else argv
    import 指揮前置 as Z
    import 每句出事實 as M
    for q in 題們:
        r = Z.事實表答(q)
        print(r.get('判'), r.get('答'), (r.get('因') or '')[:200], r.get('來源'), '｜', q[:90])
        print('   末路', Z.末路)
        for s in Z.末各源:
            print('   源', str(s)[:300])
        b, 因 = M.讀(q)
        print('   每句出事實.讀:', 因 if 因 else b.事實)
if __name__ == '__main__':
    main(sys.argv[1:])
