# -*- coding: utf-8 -*-
import sys, io, contextlib, importlib.util, os
sp = importlib.util.spec_from_file_location('類題', sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '類題.py'))
T = importlib.util.module_from_spec(sp)
sp.loader.exec_module(T)

class 假:

    def __init__(s, 花, 價):
        s.花, s.價 = (花, 價)

    def 解一題(s, q):
        a = s.花 if 'spend' in q and 'sees' in q else s.價 if 'total price' in q else 15
        if a == '拋':
            raise ValueError('x')
        return {'答': a}
型 = {'名': '買', '題': 'Tom buys {y} {物}. Each one costs {z} dollars. How much does Tom spend?', '答': 'y*z', 'y': '數字=5', 'z': '數字=3', '物': '一般=pens', '像1': 'Tom sees {y} {物}. Each one costs {z} dollars. How much does Tom spend? => 拒', '像2': 'Tom sees {y} {物}. Each one costs {z} dollars. What is the total price? => y*z'}
敗 = 0
for 花, 價, 要, 會 in ((None, 15, '對 16、答錯 0、當掉 0、漏答 0', True), (None, None, '對 8、答錯 0、當掉 0、漏答 8', True), (15, 15, '對 8、答錯 8、當掉 0、漏答 0', False), ('拋', 15, '對 8、答錯 0、當掉 8、漏答 0', False)):
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        r = T.量(假(花, 價), 型, 5)
    好 = 要 in o.getvalue() and (r[1] > 0) == 會
    敗 += not 好
    print('過' if 好 else '敗', 花, 價, 要)
print('敗', 敗)
sys.exit(敗 > 0)
