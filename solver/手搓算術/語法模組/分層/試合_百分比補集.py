# -*- coding: utf-8 -*-
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('詞類帳寫', '0')
題們 = [('問其餘', 'There are 250 people at a party. 40% of them are men. How many women are at the party?', '150'), ('問其餘·生字', 'There are 250 wugs in a pen. 40% of them are blue. How many wugs are not blue?', '150'), ('問部分', 'A class has 40 students. 25% of the students are boys. How many boys are in the class?', '10'), ('問其餘·rest', 'A farm has 80 animals. 30% of the animals are cows and the rest are pigs. How many pigs are on the farm?', '56'), ('反推整體', 'In a club, 60% of the members are female and 28 are male. How many members are in the club?', '70'), ('反推部分', 'In a club, 60% of the members are female and 28 are male. How many female members are in the club?', '42'), ('反推整體·對錯', 'Sam got 75% of the questions right and 6 questions wrong. How many questions were on the test?', '24'), ('兩層', '60% of the employees are women and the rest are men. Of the men, 75% have a college degree and 8 do not. How many women work there?', '48'), ('反例·基準沒給', '40% of the students are boys. How many girls are there?', '拒'), ('反例·百分比超過', 'A class has 40 students. 120% of them are boys. How many girls are in the class?', '拒')]

def 主():
    import 引擎
    import 指揮前置 as 指
    from fractions import Fraction as F
    計 = {'舊': {'對': 0, '錯': 0, '拒': 0}, '事': {'對': 0, '錯': 0, '拒': 0}}
    for 法, q, 標 in 題們:
        try:
            r = 引擎.解(q)
            舊 = str(r.get('答')) if r.get('欄') == '主' and r.get('答') is not None else '拒'
        except Exception as e:
            舊 = f'例外 {type(e).__name__}'
        a = 指.事實表答(q)
        事 = str(a['答']) if a['判'] == '答' else '拒'
        for 臂, v in (('舊', 舊), ('事', 事)):
            if v == '拒' or v.startswith('例外'):
                計[臂]['拒' if 標 != '拒' else '對'] += 1
            else:
                try:
                    ok = 標 != '拒' and F(v.split()[0]) == F(標)
                except Exception:
                    ok = False
                計[臂]['對' if ok else '錯'] += 1
        print(f"{法:10} 標 {標:>4} ｜舊 {舊:>6} ｜事 {事:>6} ｜{(a.get('因') or '')[:50]}")
    print('舊路線（同名族開）：', 計['舊'])
    print('事實表（不走樣板）：', 計['事'])
if __name__ == '__main__':
    主()
