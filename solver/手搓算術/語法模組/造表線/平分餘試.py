# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('Bram picked 72 plums. He used 18 for a pie, then divided all the remaining plums equally among 6 bowls. How many plums did he put in each bowl?', 9), ('Lars made 83 sesame crackers. He served 23 and divided the rest equally among 5 tins. How many crackers did he put in each tin?', 12), ('Luma gets 45 small flags from one closet and 27 from another. She divides all the flags equally among 9 parade groups. How many flags does each group get?', 8), ('A café baked 104 cheese scones. It sold 44 in the morning and 12 at noon. The staff packed the remaining scones equally into 6 bags. How many scones went into each bag?', 8), ('Of the 73 bookmarks owned by Dax, 17 were donated to the library. The rest were packed in equal numbers into 8 envelopes. How many bookmarks were packed into each envelope?', 7), ("There are 26 pinecones in Anya's basket and 37 in Jori's. If the pinecones from both baskets are split evenly among 9 craft tables, how many pinecones will be on each table?", 7), ('Tom has 50 cards. He gives 8 cards to Ann. He shares the rest equally among 6 friends. How many cards does each friend get?', 7), ('Tom has 50 cards. He gives 9 cards to Ann. He shares the rest equally among 6 friends. How many cards does each friend get?', None), ('Tom has 50 cards and 12 coins. He gives 8 cards to Ann. He shares the rest equally among 6 friends. How many cards does each friend get?', None), ('Tom has 50 cards. He gives 8 cards to Ann. He shares the rest equally among 6 friends. How many cards does Ann have?', 8), ('Tom has 50 cards. He gives 8 cards to Ann. He shares the rest equally among 6 friends. How many cards does each box get?', None), ('Tom has 50 cards. He shares the rest among 6 friends. How many cards does each friend get?', None), ('Tom has 48 cards. He shares the rest equally among 6 friends. Then each friend loses 2 cards. How many cards does each friend have?', None), ('Bram has 72 plums. He uses 18 plums for each pie. He makes 3 pies. How many plums does Bram have left?', 18), ('Bram uses 18 plums for each pie. He makes 3 pies. How many plums does Bram use?', 54), ('Bram has 72 plums. He uses 18 plums for a pie. How many pies can he make?', 4), ('Bram picked 72 plums. He used 18 plums for a pie. How many plums does Bram have left?', 54), ('A kitchen has 120 dinner rolls. Staff put out 35 for lunch and 25 for dinner. They pack all the remaining rolls equally into 6 bags. How many rolls go in each bag?', 10), ('Zadie had 134 paper lanterns in her shop at opening. She sold 48 in the morning and 37 in the afternoon, then put 29 newly delivered lanterns on the shelf. How many lanterns does she have in the shop now?', None)]
c = {'對': 0, '棄': 0, '錯': 0}
for q, 金 in 題:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    if v is None:
        c['棄'] += 1
        記 = '棄' if 金 is not None else '該拒而拒'
    elif 金 is not None and F(v) == F(金):
        c['對'] += 1
        記 = '對'
    else:
        c['錯'] += 1
        記 = '錯'
    if 記 in ('錯', '棄') or '-v' in sys.argv:
        print(記, v, 金, '|', q[:120])
print(c)
