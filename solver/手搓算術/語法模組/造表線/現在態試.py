# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z
P = [('Nessa had 56 wooden buttons in a jar. She moved 21 buttons from the jar to a sewing box. How many buttons were still in the jar?', 35), ('Maren had 46 wooden beads. She gave 17 beads to a friend and received 9 beads from her aunt. How many wooden beads does Maren have now?', 38), ('Maren had 58 seed packets. She gave 17 to her neighbor, and then her aunt gave her 24 more. How many seed packets does Maren have now?', 65), ('Lisa had 12 stickers. She gave 5 stickers to Tom and then bought 3 more. How many stickers does Lisa have now?', 10), ('A family bought 2 adult tickets and 3 child. Later they bought 1 more. How many tickets did they buy in all?', 6), ('A family bought 2 adult tickets. Later they bought 1 more adult ticket. How many adult tickets did they buy in all?', 3), ('Ann gave Tom 5 apples. Ben gave Tom 2 more. How many apples did Ben give Tom?', 2), ('Ann gave Tom 5 apples. Ben gave Tom 2 more. How many apples does Tom have?', 7), ('Ann had 9 apples. She gave Tom 5 apples. How many apples did Ann give Tom?', 5), ('Tom had 4 apples. Ann gave Tom 5 apples. Ben gave Tom 2 more. How many apples does Tom have now?', 11), ('Sam had 9 cards. His dad gave him 6 cards. How many cards does Sam have?', 15), ("Sam had 9 cards. He gave 4 to Leo. Leo's dad gave him 6 cards. How many cards does Leo have?", 10), ('Ann bought 5 apples. Ben bought 2 more. How many apples did Ben buy?', 7), ('Tom has 5 red pens. Ann bought 3 pens. How many red pens does Tom have?', 5), ('Tom has 5 red pens and 4 blue pens. He lost 2 pens. How many red pens does Tom have?', None), ('Tom has 5 red pens. He lost 2 pens. How many red pens does Tom have?', 3), ("Ann has 5 pens. Her brother Tom has 3 pens. Ann's mother gave him 2 pens. How many pens does Tom have?", 5), ('Lisa had 12 stickers. She went to the store and bought 3. How many stickers does Lisa have now?', 15), ('Tom has 3 dogs. They ate 6 bones. How many bones did the dogs eat?', 6), ("Kezi had 58 glass pebbles in a jar. She gave 17 to Dax, and then he gave her 12 different pebbles that she put in the jar. How many pebbles are in Kezi's jar now?", 53), ('Tom had 9 pens. He gave 4 to Ann. She gave him 2 pens. How many pens does Tom have?', 7), ('Ann had 9 pens. She gave 4 to Tom. She bought 3 pens. How many pens does Ann have?', 8), ('Bo drew 14 maps, Sela drew 22, and Inez drew 17. Oz brought 11 maps that he had drawn at home. How many maps did the four children draw altogether?', 64), ('Bo drew 14 maps. Sela drew 22. He likes the maps. How many maps did they draw altogether?', 36)]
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
