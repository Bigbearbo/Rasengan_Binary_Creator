# -*- coding: utf-8 -*-
import collections
import os
import sys
模 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
類們 = {'零食': 'candies', '水果': 'apples', '點心': 'cookies', '讀物': 'books', '文具': 'pens', '玩具': 'marbles', '動物': 'ducks', '植物': 'flowers', '衣服': 'shirts', '票證': 'tickets', '收藏': 'stamps', '用具': 'spoons'}
量們 = {'公升果汁': ('pitcher', 'liters', 'juice'), '加侖水': ('tank', 'gallons', 'water'), '杯麵粉': ('jar', 'cups', 'flour'), '公斤米': ('bag', 'kilograms', 'rice'), '磅糖': ('box', 'pounds', 'sugar'), '公尺繩': ('roll', 'meters', 'ribbon')}
句們 = {'給人': ('Ken has 40 {x}. He gives 12 {x} to Mia. How many {x} does Ken have now?', 28), '買進': ('Ken has 40 {x}. He buys 12 more {x}. How many {x} does Ken have now?', 52), '弄丟': ('Ken has 40 {x}. He loses 12. How many {x} are left?', 28), '盒裡拿': ('A box has 40 {x}. Ken takes out 12 {x}. How many {x} are left in the box?', 28), '兩人': ('Ken has 40 {x}. Mia has 12 {x}. How many {x} do they have altogether?', 52), '多幾個': ('Ken has 40 {x}. Mia has 12 more {x} than Ken. How many {x} does Mia have?', 52), '差幾個': ('Ken has 40 {x}. Mia has 12 {x}. How many more {x} does Ken have than Mia?', 28), '幾倍': ('Ken has 12 {x}. Mia has three times as many {x} as Ken. How many {x} does Mia have?', 36), '一半': ('Ken has 40 {x}. He gives away half of the {x}. How many {x} does Ken have left?', 20), '全部給': ('Ken has 40 {x}. He gives away 100% of the {x}. How many {x} does Ken have left?', 0), '每袋': ('There are 3 bags. Each bag has 20 {x}. How many {x} are there in all?', 60), '買幾袋再加': ('Ken has 40 {x}. He buys 2 bags of {x}. Each bag has 30 {x}. How many {x} does Ken have now?', 100), '收到幾袋再少': ('Ken has 40 {x}. He gets 2 boxes of {x}. Each box has 30 {x}. Then he gives away 10 {x}. How many {x} does Ken have now?', 90), '平分': ('Ken shares 40 {x} equally among 5 friends. How many {x} does each friend get?', 8), '裝袋': ('Ken packs 40 {x} into bags of 8. How many bags does Ken need?', 5), '花多少': ('Ken buys 5 {x}. Each one costs 3 dollars. How much does Ken spend in dollars?', 15), '兩天': ('Ken sold 12 {x} on Monday and 20 {x} on Tuesday. How many {x} did he sell in all?', 32), '本來有': ('Ken gave 12 {x} to Mia. Now he has 28 {x}. How many {x} did Ken have at first?', 40), '兩天各有': ('There were 40 {x} on the table on Monday and 12 {x} on Friday. How many {x} were on the table on Friday?', 12), '假如多幾個': ('If Ken had 12 more {x}, he would have 40 {x}. How many {x} does Ken have?', 28), '假如多了沒說幾個': ('If Ken had more {x}, he would have 40 {x}. How many {x} does Ken have?', '拒'), '兩天比多少': ('On Monday, 48 {x} were sold, and on Tuesday, 15 fewer {x} were sold than on Monday. How many {x} were sold on both days combined?', 81), '兩天一共': ('A shop sold 90 {x} in May and June combined. If it sold 35 {x} in May, how many {x} did it sell in June?', 55), '問一開始': ('A number of {x} were in a box. 12 {x} were taken out and 5 more were put in, leaving 30 {x} in the box. How many {x} were in the box originally?', 37), '一進一出': ('A box held 40 {x}. Workers took out 12 {x} and put in 5 more. How many {x} are in the box now?', 33), '進了幾個沒說': ('A box held 40 {x}. Workers took out 12 {x} and put in some more. How many {x} are in the box now?', '拒'), '換天少幾個': ('Ken sold 40 {x} on Monday and 12 fewer {x} on Tuesday. How many {x} did he sell on Tuesday?', 28), '大家分': ('4 friends share 40 {x}. How many {x} does each friend get?', 10), '缺幾個人分': ('Ken shares 40 {x} with his friends. How many {x} does each friend get?', '拒'), '缺每袋': ('Ken has 40 {x}. He buys 2 bags of {x}. How many {x} does Ken have now?', '拒'), '缺每袋一共': ('Ken buys 3 bags of {x}. How many {x} does Ken buy?', '拒'), '缺各幾個': ('Ken has 40 {x} and keys. How many {x} does Ken have?', '拒'), '各幾個': ('Ken has 40 {x} and keys. He has 12 keys. How many {x} does Ken have?', 28), '缺各幾個三種': ('Ken has 40 {x}, keys, and bells. How many {x} does Ken have?', '拒'), '送一半': ('Ken buys 4 boxes of 6 {x}. He gives away half of them. How many {x} does Ken have left?', 12), '能買幾個': ('Ken has 38 dollars. Each of the {x} costs 6 dollars. How many {x} can Ken buy?', 6), '能買幾個一個': ('Ken has 38 dollars. The {x} cost 6 dollars each. What is the greatest number of {x} he can buy?', 6), '缺能買幾個': ('Ken has 38 dollars. How many {x} can Ken buy?', '拒'), '用掉幾個': ('Ken has 38 {x}. Each box needs 6 {x}. How many boxes can Ken make?', 6), '用剩的': ('Ken has 38 {x}. Each box needs 6 {x}. How many {x} will not be used?', 2), '抽一個': ('A box has 3 red {x} and 5 blue {x}. Ken picks one without looking. What is the probability that it is red?', '3/8'), '缺抽一個': ('A box has 3 red {x}. Ken picks one without looking. What is the probability that it is blue?', '拒'), '照比分': ('A box holds 40 {x} split between red and blue in a 3:5 ratio. How many of the {x} are red?', 15), '照比分人': ('Forty {x} are shared between Mia and Leo in the ratio 3:5. How many {x} does Leo receive?', 25), '缺照比分': ('A box holds {x} split between red and blue in a 3:5 ratio. How many of the {x} are red?', '拒'), '和差': ('Two boxes hold 40 {x} in all, with the red box holding 6 more {x} than the blue box. How many {x} are in the red box?', 23), '缺和差': ('Two boxes hold {x}, with the red box holding 6 more {x} than the blue box. How many {x} are in the red box?', '拒'), '缺本來': ('Ken gives 12 {x} to Mia. How many {x} does Ken have now?', '拒'), '缺差幾個': ('Ken has 40 {x}. Mia has more {x} than Ken. How many {x} does Mia have?', '拒')}
量句 = {**{f'別人{名}': ('A {c} has 40 {u} of {s}. Leo ' + 動 + ' 12 {u}. How many {u} of {s} are left?', 28) for 名, 動 in (('用', 'uses'), ('拿走', 'takes'), ('倒掉', 'pours out'), ('弄灑', 'spills'), ('賣', 'sells'))}, '別人用說全': ('A {c} has 40 {u} of {s}. Leo uses 12 {u} of {s}. How many {u} of {s} are left?', 28), '別人用分數': ('A {c} has 3/4 {u} of {s}. Leo uses 1/4 {u}. How many {u} of {s} are left?', '1/2'), '自己用': ('Leo has 40 {u} of {s}. He uses 12 {u}. How many {u} of {s} does he have left?', 28), '再加': ('A {c} has 40 {u} of {s}. Leo adds 12 {u}. How many {u} of {s} are in the {c} now?', 52), '用別人的': ('A {c} has 40 {u} of {s}. Leo has 20 {u} of {s}. Leo gives Mia 12 {u} of his {s}. How many {u} of {s} are in the {c}?', 40)}

def 出題(只: str='') -> list:
    出 = [(名, 類, 句.format(x=x), 該) for 名, (句, 該) in 句們.items() if 只 in 名 for 類, x in 類們.items()]
    return 出 + [(名, 類, 句.format(c=c, u=u[:-1] if '/' in 句 else u, s=s).replace(f'How many {u[:-1]} ', f'How many {u} '), 該) for 名, (句, 該) in 量句.items() if 只 in 名 for 類, (c, u, s) in 量們.items()]

def 判(答, 該) -> str:
    from 工具.對答案 import 同
    if 答 is None:
        return '對' if 該 == '拒' else '不答'
    return '對' if 該 != '拒' and 同(答, 該) else '錯'

def main(參) -> int:
    只 = 參[參.index('--型') + 1] if '--型' in 參 else ''
    題們 = 出題(只)
    if '--題' in 參:
        with open(參[參.index('--題') + 1], 'w', encoding='utf-8', newline='\n') as f:
            f.writelines((f'{該}|{題}\n' for _, _, 題, 該 in 題們))
        print(f'出 {len(題們)} 題')
        return 0
    sys.path.insert(0, 模)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 指揮
    果 = collections.defaultdict(list)
    for 型, 類, 題, 該 in 題們:
        答 = 指揮.解一題(題).get('答')
        果[型].append((判(答, 該), 類, 答, 該))
    總 = collections.Counter((x[0] for 列 in 果.values() for x in 列))
    for 型, 列 in 果.items():
        壞 = [f"{類} {('不答' if 態 == '不答' else 答)}" for 態, 類, 答, _ in 列 if 態 != '對']
        if 壞:
            print(f"{型}（該 {列[0][3]}）{('全部都不對' if len(壞) == len(列) else '★只有這幾類')}：" + '、'.join(壞))
    print(f"換類別 {len(題們)} 題：對 {總['對']}、錯 {總['錯']}、不答 {總['不答']}")
    return 總['錯']
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(1 if main(sys.argv[1:]) else 0)
