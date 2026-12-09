# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('屬性', 'The kitten weighs 2 pounds. Last month it gained 1 pound. This month it gained 2 pounds. How much does the kitten weigh now?', 5), ('屬性', 'Paula is 50 inches tall. Over the summer she grew 2 inches. How tall is Paula now?', 52), ('屬性', 'A vine grew 8 inches. Now it is 30 inches long. How long was the vine at first?', 22), ('屬性', 'Hugo is 16 years old. His mother is 3 times as old as Hugo. How old is his mother?', 48), ('屬性', 'The table is 30 inches tall. The shelf is twice as tall as the table. The stool is 12 inches shorter than the table. How tall is the stool?', 18), ('事件', 'Nina has 24 stickers. She gives 9 stickers to her brother. Then she buys 6 stickers. How many stickers does Nina have now?', 21), ('事件', 'There are 40 birds on a wire. 15 birds fly away. Then 8 birds land on the wire. How many birds are on the wire?', 33), ('比較', 'Otis has 18 marbles. Pia has 5 more marbles than Otis. How many marbles do they have altogether?', 41), ('比較', 'Quin has 7 red hats and 3 times as many blue hats as red hats. How many hats does Quin have in total?', 28), ('交易', 'Rosa buys 5 notebooks. Each notebook costs $4. She pays with a $50 bill. How much change will Rosa get?', 30), ('交易', 'Seth bought 3 shirts for $12 each and a hat for $9. How much did Seth spend in total?', 45), ('交易', 'Tara sells 20 muffins for $2 each. How much money did Tara make?', 40), ('換算', 'Each crate holds 12 bottles. Uri has 7 crates. How many bottles does Uri have?', 84), ('換算', 'Each necklace needs 15 beads. Vic has 100 beads. How many necklaces can Vic make?', 6)]
n = 棄 = 0
import collections
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    n += ok
    棄 += v is None
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:66], '' if ok else '| ' + t.split(chr(10))[0][:70])
print('對', n, '棄', 棄, '錯', len(題) - n - 棄, '/', len(題), dict(幹))
