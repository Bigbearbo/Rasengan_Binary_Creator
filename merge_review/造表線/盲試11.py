# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('還原', 'Rita bought 12 pencils and gave away 5. How many pencils does Rita have?', 7), ('還原', 'Sam has 8 red marbles and 6 blue. How many marbles does Sam have in total?', 14), ('還原', 'Tia picked 10 pears, Uma 7, and Vic 4. How many pears did they pick in total?', 21), ('還原', 'Wes had 30 stickers. He lost 4, then bought 9. How many stickers does Wes have now?', 35), ('還原', 'Xia has 15 coins. Yan has 5 more than her. How many coins does Yan have?', 20), ('還原', 'Zed collected 25 shells. Amy collected 8 fewer. How many shells did Amy collect?', 17), ('還原', 'Ben baked 24 cookies, ate 3, and gave 6 to his sister. How many cookies does Ben have left?', 15), ('其他', 'Cal is 14 years old. Dot is twice as old as Cal. How old is Dot?', 28), ('其他', 'Eli bought 5 books for $9 each. How much did Eli spend?', 45), ('其他', 'Each box holds 24 crayons. Fay has 3 boxes. How many crayons does Fay have?', 72), ('其他', 'There are 80 apples in a crate. Gus takes 25 apples. Hal takes 10 apples. How many apples are left in the crate?', 45), ('其他', 'Ian reads 15 pages a day. How many pages does Ian read in 6 days?', 90), ('其他', 'Jo has 4 bags with 7 marbles in each bag. How many marbles does Jo have?', 28), ('其他', 'Kim weighs 120 pounds. She gained 8 pounds. How much does Kim weigh now?', 128)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:64], '' if ok else '| ' + t.split(chr(10))[0][:64])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
