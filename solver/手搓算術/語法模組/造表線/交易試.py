# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('John buys 2 shirts. Each shirt costs $15. How much did John spend?', 30), ('Jimmy bought 3 pens for $1 each, 4 notebooks for $3 each and 2 folders for $5 each. How much did Jimmy pay in total?', 25), ('Maria bought 3 pens and 2 notebooks. A pen costs $2. A notebook costs $5. How much did Maria spend in total?', 16), ('Delores has $450. She buys a computer for $400 and a printer for $40. How much money, in dollars, does Delores have left?', 10), ('Tom has $50. He buys 4 books. Each book costs $8. How much money does Tom have left?', 18), ('Gemma ordered 4 pizzas at $10 each. How much did Gemma pay?', 40), ('John buys 2 shirts. Each shirt costs $15. There is a 20% discount. How much did John spend?', 24), ('Ann bought 4 books for $10 each. She has to pay a 10% sales tax. How much did Ann pay in total?', 44), ('Kim bought 2 hats for $12 each. She got a 25% discount. She paid with a $20 bill. How much change did Kim get?', 2), ('Maria bought 3 pens for $2 each and 2 notebooks for $5 each. She paid with a $20 bill. How much change will Maria get back?', 4), ('Lily sells 12 cupcakes for $3 each and 5 pies for $8 each. How much money did Lily make?', 76), ('Ben has 20 toys. He sells 5 toys for $4 each. How much money did Ben earn?', 20), ('Sam bought 3 apples and 2 pears. An apple costs $2. How much did Sam spend?', None), ('Ben has 20 toys. He sells 5 toys for $4 each. How many toys does Ben have left?', None)]
if __name__ == '__main__':
    n = 0
    for q, a in 題:
        v, t = Z2.解(q)
        ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
        n += ok
        print('對' if ok else '錯', v, a, '|', q[:70])
    print(n, '/', len(題))
