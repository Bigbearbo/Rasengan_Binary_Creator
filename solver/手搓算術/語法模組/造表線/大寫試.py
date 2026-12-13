# -*- coding: utf-8 -*-
import os, sys
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, sys.argv[1])
os.chdir(sys.argv[1])
import 造表2 as Z2
題 = [('Tom has $100. He buys a new iPhone that costs $60. How much money does Tom have left?', 40), ('Sam has $50. He buys an Uno Giant Family Card that costs $12. How much money does Sam have left?', 38), ('Ann buys 3 Lego Star Wars sets for $20 each. How much does Ann spend?', 60), ('Jake has 10 Pokemon cards. He buys 5 more Pokemon cards. How many Pokemon cards does Jake have?', 15), ('Liz had 8 Barbie dolls. She gave 3 Barbie dolls to Amy. How many Barbie dolls does Liz have left?', 5), ('Mark buys 4 March calendars for $5 each. How much did Mark pay in total?', 20), ('Tom has 5 apples. Mary has 3 apples. How many apples do they have in total?', 8), ('Tom has 5 apples. Mary has 3 apples. Mary gives 3 apples to Tom. How many apples does Tom have?', 8), ('Ben has 9 marbles. Ana has 4 marbles. Ben gives 3 marbles to Ana. How many marbles does Ana have?', 7), ('Mary had 12 cookies. She ate 5 cookies. How many cookies does Mary have left?', 7), ('Tom has $100. Mary has $50. Tom buys a new Nintendo Switch that costs $30. Mary gives $20 to Tom. How much money does Tom have?', 90), ('Tom has 9 Pokemon cards. Mary has 6 Pokemon cards. Tom gives 4 Pokemon cards to Mary. How many Pokemon cards does Mary have?', 10), ('Lily has 20 stickers. In March, Lily buys 5 stickers. How many stickers does Lily have?', 25), ('Ben buys 2 Uno Giant Family Cards. Each Uno Giant Family Card costs $12. How much did Ben spend?', 24), ('Tom buys 3 Hot Wheels cars. A Hot Wheels car costs $4. How much did Tom pay in total?', 12)]
if __name__ == '__main__':
    n = 0
    for q, a in 題:
        try:
            v, t = Z2.解(q)
        except Exception as e:
            v, t = (None, 'EXC ' + repr(e)[:60])
        ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
        n += ok
        print('對' if ok else '錯', v, a, '|', q[:78], '|', t.split('\n')[0][:60] if v is None else '')
    print(n, '/', len(題))
