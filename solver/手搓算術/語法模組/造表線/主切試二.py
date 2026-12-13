# -*- coding: utf-8 -*-
import os, sys
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, sys.argv[1])
os.chdir(sys.argv[1])
import 造表2 as Z2
題 = [('The music store has 5 CDs. The sports store has 3 CDs. How many CDs does the sports store have?', None), ('The red shop has 8 pens. The blue shop has 6 pens. How many pens does the red shop have?', None), ('The red shop has 8 pens. The blue shop has 6 pens. How many pens does the green shop have?', None), ('Tom plays Warhammer 40k for 2 hours. Tom plays Warhammer 40k for 3 hours. How many hours does Tom play?', None), ('Ann flew a Boeing 747 for 3 hours. Ann flew a Boeing 747 for 4 hours. How many hours did Ann fly?', None), ('Ann visits 7-Eleven 4 times. Ann visits 7-Eleven 3 times. How many times does Ann visit?', None), ('On Sunday the first machine makes 5 toys. On Monday the first machine makes 4 toys. How many toys does the first machine make?', 9), ('On Tuesday Tom eats 3 apples. On Wednesday Tom eats 2 apples. How many apples does Tom eat?', 5), ('The first day it rained 3 inches. The second day it rained 4 inches. How many inches did it rain?', 7), ('The florist uses 3 ribbons. The florist uses 4 ribbons. How many ribbons does the florist use?', 7), ('The uses of ribbon vary. Tom has 3 ribbons. How many ribbons does Tom have?', 3)]
if __name__ == '__main__':
    n = 0
    for q, a in 題:
        try:
            v, t = Z2.解(q)
        except Exception as e:
            v, t = (None, 'EXC ' + repr(e)[:60])
        ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
        n += ok
        print('對' if ok else '錯', v, a, '|', q[:84], '|', t.split('\n')[0][:50] if v is None else '')
    print(n, '/', len(題))
    格題 = [('Tom buys 3 Warhammer 40k books.', ['3']), ('Ann flew a Boeing 747 for 3 hours.', ['3']), ('Ann visits 7-Eleven 4 times.', ['4']), ('Sam owns 5 Boeing 747 planes.', ['5']), ('Tom gave Mary 5 apples.', ['5'])]
    m = 0
    for s, 期 in 格題:
        _主, _v, _vz, 格們, _殘 = Z2.取格(s)
        值 = [g['值'] for g in 格們 or [] if g['類'] == '量']
        ok = 值 == 期
        m += ok
        print('對' if ok else '錯', '格值', 值, '期', 期, '|', s)
    print('格值', m, '/', len(格題))
