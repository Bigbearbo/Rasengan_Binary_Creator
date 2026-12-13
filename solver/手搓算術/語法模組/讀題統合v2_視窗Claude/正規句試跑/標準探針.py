# -*- coding: utf-8 -*-
import sys
sys.dont_write_bytecode = True
sys.path[:0] = ['.']
from fractions import Fraction as F
from 分層 import 正規句 as N, 轉換層 as C
探 = [(1, 'Tom has 12 apples. How many apples does Tom have?', 12), (2, 'There are 400 students. How many students are there?', 400), (3, 'Tom has 7 apples. Ann has 5 more apples than Tom. How many apples does Ann have?', 12), (4, 'Tom has 7 apples. Ann has 5 fewer apples than Tom. How many apples does Ann have?', 2), (5, 'Tom has 7 apples. Ann has 3 times as many apples as Tom. How many apples does Ann have?', 21), (6, 'Tom has 8 apples. Ann has half as many apples as Tom. How many apples does Ann have?', 4), (6, 'Tom has 8 apples. Ann has twice as many apples as Tom. How many apples do they have in total?', 24), (7, 'Tom has 4 apples. Ann has 2 more apples than twice the number of apples Tom has. How many apples does Ann have?', 10), (8, 'Each box has 6 pencils. Tom has 4 boxes. How many pencils does Tom have?', 24), (9, 'Tom has 12 apples. Tom buys 5 more apples. How many apples does Tom have now?', 17), (10, 'Tom has 12 apples. Tom gives away 5 apples. How many apples are left?', 7), (10, 'Tom has 12 apples. Tom eats 5 apples. How many apples does Tom have now?', 7), (11, 'Tom has $50. Tom spends $20. How much money does Tom have now?', 30), (12, 'Tom spends 15 minutes on math. Tom spends 20 minutes on art. How many minutes does Tom spend in total?', 35), (13, 'Tom is 10 years old. Ann is 3 years older than Tom. How old is Ann?', 13), (13, 'Tom is 10 years old. Ann is twice as old as Tom. How old is Ann?', 20), (14, 'Each bag holds 4 apples. Tom has 12 apples. How many bags does Tom need?', 3), (15, 'Each pen costs $3. Tom buys 4 pens. How much money does Tom spend?', 12), (15, 'Tom earns $12 per hour. Tom works 5 hours. How much money does Tom earn?', 60), (15, 'Tom reads 20 pages per day. Tom reads 3 days. How many pages does Tom read in all?', 60), (16, 'There are 30 students. 12 of the students are boys. The rest are girls. How many girls are there?', 18), (0, 'Tom has 12 apples. Tom gives Ann 5 apples. How many apples does Tom have now?', 7), (0, 'Ann has 3 apples. Tom has 12 apples. Tom gives Ann 5 apples. How many apples does Ann have now?', 8), (0, 'Tom has 40 apples. Tom eats 1/4 of his apples. How many apples are left?', 30), (0, 'Tom has 40 apples. Tom gives away half of the apples. How many apples does Tom have now?', 20)]
import re

def 跑(印=True):
    out = []
    for n, t, g in 探:
        句 = re.findall('[^.?]+(?:\\.(?=\\d)[^.?]+)*[.?]', t)
        句 = [x.strip() for x in 句]
        卡 = N.讀(句)
        未 = [s['參數'][0] for s in 卡 if s['概念'] == '未讀']
        try:
            r = C.答(卡, 開=C.寬, 行守門=C.層守門(卡))
        except Exception as e:
            r = {'status': '炸', 'reason': repr(e)}
        判 = '✅' if r['status'] == 'ok' and F(r['value']) == g else '❌ 錯 ' + str(r.get('value')) if r['status'] == 'ok' else '⚠ ' + ('未讀：' + '｜'.join(未) if 未 else str(r.get('reason')))
        out.append((n, t, 判))
        if 印:
            print(n, 判, '' if 判 == '✅' else '  ← ' + t)
    return out
if __name__ == '__main__':
    跑()
