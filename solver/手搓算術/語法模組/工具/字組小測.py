# -*- coding: utf-8 -*-
import os
import re
import sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, MOD)
os.chdir(MOD)
os.environ.setdefault('四七零', '1')
os.environ.setdefault('拆解層', '1')
os.environ.setdefault('降解重跑_記帳', '0')
os.environ.setdefault('結果沿用', '0')
題們 = [('換動詞', '共用頭動詞', 'Sara collected 6 shells on Monday, 4 shells on Tuesday, and 9 shells on Wednesday. How many shells did Sara collect?', 19), ('換動詞', '共用頭動詞', 'Ben purchased 3 red pens, 5 blue pens, and 2 black pens. How many pens did Ben purchase?', 10), ('換動詞', '共用頭動詞', 'Mia received 7 cards from Ann, 5 cards from Tom, and 8 cards from Sue. How many cards did Mia receive?', 20), ('換動詞', '過去式不規則', 'Tom collected 12 shells while Ann collected 7 shells. How many shells did they collect in total?', 19), ('換單位', '屬性單位', 'Ann is twice as tall as her 40 cm tall cat. How tall is Ann in cm?', 80), ('換單位', '屬性單位', 'Leo is 3 times as tall as his 2 feet tall puppy. How many feet tall is Leo?', 6), ('換單位', '距離單位', 'Amy walks to the park at 3 kilometers per hour. The park is 6 kilometers away. How many hours does it take Amy to walk to the park?', 2), ('換時間', '句首時間介詞', 'In the evening, Mike planted 30 seeds while Ted planted 20 seeds. How many seeds did they plant in the evening?', 50), ('換時間', '句首時間介詞', 'On Monday, Lily read 12 pages and then she read 8 more pages. How many pages did Lily read on Monday?', 20), ('換時間', '句首時間指示', 'Last week, Sam earned 40 dollars but he spent 15 dollars. How many dollars does Sam have left?', 25)]

def main():
    import 拆解前處理 as P
    import 引擎
    詳 = '--詳' in sys.argv
    計 = {}
    for 類, 組, q, 標 in 題們:
        報 = []
        短 = P.拆(q, 報)
        原句 = len(re.findall('[.?!](?:\\s|$)', q))
        新句 = len(re.findall('[.?!](?:\\s|$)', 短 if isinstance(短, str) else ' '.join(短)))
        切 = 新句 > 原句
        r = 引擎.解(q)
        if r.get('欄') != '主':
            r = P.樣板回寫(q, r, 引擎.解)
        答 = r.get('答')
        對 = 答 is not None and abs(float(答) - 標) < 1e-06
        計.setdefault(類, [0, 0, 0])
        計[類][0] += 1
        計[類][1] += 切
        計[類][2] += 對
        print(f"{('✓' if 切 else '✗')}切 {('✓' if 對 else '✗')}讀  [{類}/{組}] 答 {答}（標 {標}） {q[:70]}")
        if 詳:
            print('     拆：', 短, 報)
    for 類, (n, 切, 對) in 計.items():
        print(f'{類}：{n} 題，拆得開 {切}，讀對 {對}')
if __name__ == '__main__':
    main()
