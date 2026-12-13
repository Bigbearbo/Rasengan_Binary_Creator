# -*- coding: utf-8 -*-
import json
import os
import sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
os.chdir(MOD)
if '--關' in sys.argv:
    os.environ['具名量後備'] = '0'
import 事件框架 as E
例 = [('正·具名量', 'Mary sloshes 15 gallons of water this week. How many gallons did Mary slosh this week?', 15), ('正·換數字', 'Mary sloshed 22 gallons of water this week. How many gallons did Mary slosh this week?', 22), ('正·合計', 'Tom whittled 4 spoons on Monday. He whittled 6 spoons on Tuesday. How many spoons did Tom whittle altogether?', 10), ('正·換說法', 'On Monday Tom whittled 7 spoons. On Tuesday Tom whittled 5 spoons. How many spoons did Tom whittle in total?', 12), ('反·所求用不到', 'Mary has 20 apples. Mary sloshes 15 gallons of water this week. How many apples does Mary have?', None), ('反·槽位不同', 'Tom whittled 4 spoons on Monday. He whittled 6 spoons on Tuesday. How many spoons did Tom whittle on Wednesday?', None), ('反·兩值不合計', 'Tom whittled 4 spoons on Monday. He whittled 6 spoons on Tuesday. How many spoons did Tom whittle?', None), ('反·別人', 'Mary sloshes 15 gallons this week. Jane sloshes 9 gallons this week. How many gallons did Mary slosh this week?', None), ('正·升級(概念表 give＋back)', 'Anna has 64 stickers. Ben has 27 stickers. Anna gives 12 stickers to Ben, and Ben gives 5 stickers back to Anna. How many more stickers does Anna have than Ben now?', 23), ('正·升級 換數字', 'Anna has 50 stickers. Ben has 20 stickers. Anna gives 10 stickers to Ben, and Ben gives 4 stickers back to Anna. How many stickers does Ben have now?', 26), ('正·升級(概念表 remove／add 被動)', 'A shelf contained 84 books. During the morning, 19 books were removed, and in the afternoon, 7 books were added. How many books are on the shelf now?', 72), ('正·升級 換說法', 'A box held 40 crayons. 12 crayons were removed from the box. Later, 5 crayons were added to the box. How many crayons are in the box now?', 33), ('反·升級查不到(misplace：WordNet 上位 put 查不到概念)', 'Lily has 30 marbles. She misplaced 4 marbles. How many marbles does Lily have now?', None), ('正·升級(borrow 分檔＋return 被動，主人＝唯一持有者 library)', 'A library had 150 books before 35 books were borrowed and 12 books were returned. How many books are in the library now?', 127), ('正·升級 換數字', 'A library had 90 books before 20 books were borrowed and 5 books were returned. How many books does the library have now?', 75), ('反·兩個持有者（主人不唯一）', 'A library had 150 books. Tom has 6 books. 35 books were borrowed. How many books are in the library now?', None), ('正·升級(lose 變化)', 'Ken has 40 coins. He lost 15 coins at the park. How many coins does Ken have?', 25)]

def 跑(題們, v=False):
    過 = 0
    for 類, q, 期 in 題們:
        d = E.讀(q)
        a = d['答']
        ok = a is None and 期 is None or (a is not None and 期 is not None and (F(a) == F(期)))
        過 += ok
        print('過' if ok else '✗', 類, '期', 期, '得', a, '|', d.get('拒因', ''))
        if v or not ok:
            for e in d.get('事件們') or ():
                if e.get('事件') and e['事件'].get('具名'):
                    print('     ', e['事件']['具名'], '→', {k: v2 for k, v2 in e['事件'].items() if k != '具名'})
                elif e.get('事件') and e['事件'].get('型') == '具名量':
                    print('     ', e['事件']['名'])
    return 過
v = '-v' in sys.argv
n = 跑(例, v)
print(f'具名量例：過 {n}／{len(例)}')
事件題 = [(d['id'], d['question'], d['answer']) for d in map(json.loads, open(HERE / 'GPT事件題_1208b.jsonl', encoding='utf-8')) if d]
n2 = 跑([('事件題 ' + h, q, g) for h, q, g in 事件題])
print(f'GPT 事件題：過 {n2}／{len(事件題)}')
外 = {d['題號']: d for d in map(json.loads, open(HERE / 'GPT外部回歸_1208.jsonl', encoding='utf-8')) if d}
for h in ('ext1208-31', 'ext1208-42', 'ext1208-45', 'ext1208-49', 'ext1208-52'):
    d = E.讀(外[h]['題目'])
    print('外部', h, '標', 外[h]['標答'], '得', d['答'], '|', d.get('拒因', ''))
