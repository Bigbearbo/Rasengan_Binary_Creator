# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z
P = [('Miro has 45 fabric patches. Exactly 2/5 of the patches are striped. How many patches are striped?', 18), ('A garden shop has 140 flowerpots. Exactly 20 percent of them are green. How many flowerpots are not green?', 112), ('Leena has 68 fabric squares. Exactly one-fourth of them are teal. How many teal fabric squares does she have?', 17), ('A music club has 60 songbooks. Exactly 35 percent of them have green covers. How many songbooks have green covers?', 21), ('A box holds 60 kite tails. Exactly 35% of the tails are striped, and the rest are plain. How many plain tails are in the box?', 39), ('The school pottery club made 76 cups. Exactly 25 percent of them were painted yellow. How many cups were not painted yellow?', 57), ('A costume shop has 135 masks on display. Exactly 20 percent of them are painted blue. How many of the masks are blue?', 27), ('Zadie planted 80 bulbs. By Monday, 25% of them had sprouted. How many of the bulbs had not sprouted by Monday?', 60), ('A machine produces 80 toys per hour for 5 hours. The machine produces 400 toys in total. Ten percent of these toys are defective. How many toys are not defective?', 360), ('Marcus had 18 pebbles. He skipped half of them across the lake, but Freddy gave him another 30 pebbles. How many pebbles does Marcus have now?', 39), ('Malik has 88 labels. He paints 25 percent of them blue. How many labels does he paint blue?', 22), ('Rhea has 96 puzzle cards. She puts one fourth of all the cards in an orange folder and one third of all the cards in a gray folder. She leaves the other cards on her desk. How many cards does she leave on her desk?', 40), ('Miro has 45 patches. Exactly 2/5 of the patches are striped. He gives away 5 patches. How many patches are striped?', None), ('Miro has 45 patches. Exactly 2/5 of the patches are striped. How many patches are spotted?', None), ('Miro has 45 patches. Exactly 2/5 of the patches are striped and 1/5 of the patches are dotted. How many patches are dotted?', 9), ('Miro has 45 patches. Exactly 2/5 of the patches are striped. How many patches does Miro have?', 45), ('A machine produces 80 toys per hour for 5 hours. The machine produces 500 toys in total. How many toys does the machine produce?', None), ('Tom had 120 crayons. He gave away 1/3 of the crayons and 20/100 of the crayons. How many crayons are left?', 56), ('Tom had 120 crayons. He gave away 1/3 of the crayons. Then he lost 1/4 of the remaining crayons. How many crayons are left?', 60), ('Lois has 40 books. She gives a fourth of her books to her nephew. From her remaining books, she donates a third of her books to the library. Then she purchases 3 new books from the book store. How many books does Lois have now?', 23), ('Tom had 120 crayons. He gave away 1/3 of them. Then he lost 1/4 of them. How many crayons are left?', None), ('Pat made 68 oat rolls. Pat packed 25 percent of them into picnic boxes. How many rolls did Pat pack into the boxes?', 17), ('Pat made 68 oat rolls. Pat packed 25 percent of them into picnic boxes. How many rolls does Pat have left?', 51), ('The stack currently contains 69 postcards. How many postcards will remain in the stack after she mails 6 apiece to 8 friends?', 21), ('7 jars hold 12 beads apiece. How many beads are in the jars?', 84)]
c = [0, 0, 0]
for q, a in P:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    k = 1 if v is None else 0 if a is not None and F(str(v)) == F(a) else 2
    c[k] += 1
    if k:
        print('錯' if k == 2 else '棄', v, '標', a, '|', q[:120])
print({'對': c[0], '棄': c[1], '錯': c[2]})
