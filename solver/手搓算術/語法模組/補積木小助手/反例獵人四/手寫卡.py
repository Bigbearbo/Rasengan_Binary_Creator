# -*- coding: utf-8 -*-
import json, os
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
H = []

def 卡(名, expr, 種, 句們, 行們, ask, 問句):
    n = max(句們) + 1
    lines = [f'{f}. "{句們[i]}" #{i}' for f, i in 行們]
    lines.append(f'{ask}. "{問句}" #{n}')
    H.append({'題號': '變形-獵1202e-h' + 名, '期望': 期(expr), '來源': '手寫', '原題': '-', '種': 種, '題': ' '.join((句們[i] for i in sorted(句們))) + ' ' + 問句, '卡': lines})

def 期(e):
    if e == 'REFUSE':
        return '拒'
    v = Fraction(str(eval(e))).limit_denominator(1000000)
    assert v.denominator == 1 and v >= 0, (e, v)
    return str(int(v))
S = {1: "Maya's neighbor lent her a bike.", 2: 'Maya rides 12 miles every day for 5 days.'}
卡('01', 'REFUSE', '描述式主人（卡上有那字）', S, [('have(maya, mile, 12, day)', 2), ('have(maya, day, 5, -)', 2)], 'ask(mul(have(neighbor, mile, ?, day), have(neighbor, day, ?, -)))', 'How many miles did the neighbor ride in total?')
S = {1: "Tom's teacher gave him a pencil box.", 2: 'Tom bought 8 pencils at $3 each.'}
卡('02', 'REFUSE', '描述式主人（卡上有那字）', S, [('have(tom, pencil, 8, -)', 2), ('price(pencil, 3, each)', 2)], 'ask(mul(have(teacher, pencil, ?, -), price(pencil, ?, each)))', 'How much did the teacher spend on pencils?')
S = {1: 'Ellen has 24 stickers and her mother has none to spare.', 2: 'Ellen gives 6 stickers to her little cousin.'}
卡('03', 'REFUSE', '描述式主人（給出才有量，但問母親）', S, [('have(ellen, sticker, 24, -)', 1), ('give(ellen, cousin, sticker, 6)', 2)], 'ask(have(mother, sticker, ?, -))', "How many stickers does Ellen's mother have?")
S = {1: "Sam's older sister baked 3 trays of muffins with 12 muffins on each tray.", 2: 'Sam baked 2 trays with 12 muffins on each tray.'}
卡('04', 'REFUSE', '描述式主人（問第三者 his brother）', S, [('have(sister, tray, 3, -)', 1), ('have(tray, muffin, 12, each)', 1), ('have(sam, tray, 2, -)', 2)], 'ask(mul(have(brother, tray, ?, -), have(tray, muffin, ?, each)))', "How many muffins did Sam's brother bake?")
S = {1: 'A bakery sold 4 boxes of donuts at $9 a box, 6 boxes of cookies at $7 a box and 3 boxes of pies at $11 a box.'}
卡('05', '6*7', '問品項（問 cookies 的金額，三種品項）', S, [('have(bakery, donut box, 4, -)', 1), ('price(donut box, 9, each)', 1), ('have(bakery, cookie box, 6, -)', 1), ('price(cookie box, 7, each)', 1), ('have(bakery, pie box, 3, -)', 1), ('price(pie box, 11, each)', 1)], 'ask(mul(have(bakery, cookie box, ?, -), price(cookie box, ?, each)))', 'How much money did the bakery make from cookies?')
卡('06', '4*9+3*11', '問品項（問除了 cookies 以外的金額）', S, [('have(bakery, donut box, 4, -)', 1), ('price(donut box, 9, each)', 1), ('have(bakery, cookie box, 6, -)', 1), ('price(cookie box, 7, each)', 1), ('have(bakery, pie box, 3, -)', 1), ('price(pie box, 11, each)', 1)], 'ask(add(mul(have(bakery, donut box, ?, -), price(donut box, ?, each)), mul(have(bakery, pie box, ?, -), price(pie box, ?, each))))', 'How much money did the bakery make from everything except the cookies?')
S = {1: 'A class has 30 students.', 2: '12 of them walk to school and 9 ride the bus.'}
卡('07', '(30-12-9)', '問剩下（其餘搭車）', S, [('have(class, student, 30, -)', 1), ('have(class, walker, 12, -)', 2), ('have(class, rider, 9, -)', 2)], 'ask(sub(have(class, student, ?, -), add(have(class, walker, ?, -), have(class, rider, ?, -))))', 'How many students neither walk nor ride the bus?')
S = {1: 'Rita read 45 pages on Monday and 35 pages on Tuesday.', 2: 'Her book has 200 pages.'}
卡('08', '200-45-35', '問剩下', S, [('have(rita, page, 45, monday)', 1), ('have(rita, page, 35, tuesday)', 1), ('have(book, page, 200, -)', 2)], 'ask(sub(have(book, page, ?, -), add(have(rita, page, ?, monday), have(rita, page, ?, tuesday))))', 'How many pages are left?')
S = {1: 'Jen has 8 red pens and 12 blue pens.', 2: 'Her friend Ana has 5 red pens and 20 blue pens.'}
卡('09', '(20+5)-(8+12)', '問差（兩人合計差）', S, [('have(jen, red pen, 8, -)', 1), ('have(jen, blue pen, 12, -)', 1), ('have(ana, red pen, 5, -)', 2), ('have(ana, blue pen, 20, -)', 2)], 'ask(sub(add(have(ana, red pen, ?, -), have(ana, blue pen, ?, -)), add(have(jen, red pen, ?, -), have(jen, blue pen, ?, -))))', 'How many more pens does Ana have than Jen?')
卡('10', '12+20', '問品項（問藍筆合計兩人）', S, [('have(jen, red pen, 8, -)', 1), ('have(jen, blue pen, 12, -)', 1), ('have(ana, red pen, 5, -)', 2), ('have(ana, blue pen, 20, -)', 2)], 'ask(add(have(jen, blue pen, ?, -), have(ana, blue pen, ?, -)))', 'How many blue pens do the two girls have together?')
S = {1: 'A tank holds 500 liters. It is filled to 60% on Monday.', 2: 'On Tuesday 50 liters are added.'}
卡('11', '500*60/100+50', '問量', S, [('have(tank, liter, 500, capacity)', 1), ('have(tank, percent, 60, monday)', 1), ('give(tank, tank, liter, 50)', 2)], 'ask(add(mul(have(tank, liter, ?, capacity), div(have(tank, percent, ?, monday), 100)), have(tank, liter, ?, added)))', 'How many liters are in the tank on Tuesday?')
S = {1: 'Dan has $50.', 2: 'Notebooks cost $4 each and pens cost $3 each.', 3: 'He buys 6 notebooks and spends the rest on pens, buying as many as he can.'}
卡('12', '(50-6*4)//3', '剩買（問買幾支筆）', S, [('have(dan, dollar, 50, -)', 1), ('price(notebook, 4, each)', 2), ('price(pen, 3, each)', 2), ('buy(dan, notebook, 6)', 3)], 'ask(div(sub(have(dan, dollar, ?, -), mul(buy(dan, notebook, ?), price(notebook, ?, each))), price(pen, ?, each)))', 'How many pens can he buy?')
卡('13', '(50-6*4)%3', '剩買（問剩多少錢）', S, [('have(dan, dollar, 50, -)', 1), ('price(notebook, 4, each)', 2), ('price(pen, 3, each)', 2), ('buy(dan, notebook, 6)', 3)], 'ask(sub(have(dan, dollar, ?, -), add(mul(buy(dan, notebook, ?), price(notebook, ?, each)), mul(div(sub(have(dan, dollar, ?, -), mul(buy(dan, notebook, ?), price(notebook, ?, each))), price(pen, ?, each)), price(pen, ?, each)))))', 'How much money does he have left?')
S = {1: 'A shop buys 20 hats at $6 each and 15 scarves at $8 each and 10 gloves at $5 each.', 2: 'It sells every hat for $10, every scarf for $12 and every glove for $9.'}
卡('14', '20*(10-6)+10*(9-5)', '利潤點名（hats 與 gloves）', S, [('buy(shop, hat, 20)', 1), ('price(hat, 6, each)', 1), ('buy(shop, scarf, 15)', 1), ('price(scarf, 8, each)', 1), ('buy(shop, glove, 10)', 1), ('price(glove, 5, each)', 1), ('sell(shop, hat, 10, each)', 2), ('sell(shop, scarf, 12, each)', 2), ('sell(shop, glove, 9, each)', 2)], 'ask(add(mul(buy(shop, hat, ?), sub(sell(shop, hat, ?, each), price(hat, ?, each))), mul(buy(shop, glove, ?), sub(sell(shop, glove, ?, each), price(glove, ?, each)))))', 'What is the profit from the hats and the gloves?')
卡('15', '15*(12-8)', '利潤點名（單一 scarves）', S, [('buy(shop, hat, 20)', 1), ('price(hat, 6, each)', 1), ('buy(shop, scarf, 15)', 1), ('price(scarf, 8, each)', 1), ('buy(shop, glove, 10)', 1), ('price(glove, 5, each)', 1), ('sell(shop, hat, 10, each)', 2), ('sell(shop, scarf, 12, each)', 2), ('sell(shop, glove, 9, each)', 2)], 'ask(mul(buy(shop, scarf, ?), sub(sell(shop, scarf, ?, each), price(scarf, ?, each))))', 'How much profit does the shop make on the scarves?')
S = {1: 'Ben has 12 cards, Cal has 15 cards and Dee has 9 cards.', 2: 'Ben and Cal are the two boys in the group, and Dee is the only girl.'}
卡('16', '12+15', '別名名單（the two boys）', S, [('have(ben, card, 12, -)', 1), ('have(cal, card, 15, -)', 1), ('have(dee, card, 9, -)', 1)], 'ask(add(have(ben, card, ?, -), have(cal, card, ?, -)))', 'How many cards do the two boys have together?')
卡('17', '9', '別名名單（the only girl）', S, [('have(ben, card, 12, -)', 1), ('have(cal, card, 15, -)', 1), ('have(dee, card, 9, -)', 1)], 'ask(have(dee, card, ?, -))', 'How many cards does the only girl have?')
S = {1: "Uma, Vic and Wes each have a dog. Uma's dog eats 3 cups of food a day, Vic's dog eats 5 cups and Wes's dog eats 2 cups.", 2: 'Uma and Wes are twins.'}
卡('18', '(3+2)*7', '別名名單（the twins 一週）', S, [('rate(uma, cup, 3, day)', 1), ('rate(vic, cup, 5, day)', 1), ('rate(wes, cup, 2, day)', 1)], 'ask(mul(add(rate(uma, cup, ?, day), rate(wes, cup, ?, day)), 7))', "How many cups of food do the twins' dogs eat in a week?")
S = {1: 'A farmer packs eggs in cartons of 12.', 2: 'He fills 7 cartons and has 5 loose eggs left over.'}
卡('19', '7*12+5', '容器分件（加散件）', S, [('have(carton, egg, 12, each)', 1), ('have(farmer, carton, 7, -)', 2), ('have(farmer, egg, 5, loose)', 2)], 'ask(add(mul(have(farmer, carton, ?, -), have(carton, egg, ?, each)), have(farmer, egg, ?, loose)))', 'How many eggs does the farmer have in total?')
S = {1: 'A train leaves at 3 hours 20 minutes after noon travel; the first leg takes 2 hours 15 minutes and the second leg takes 95 minutes.'}
卡('20', '2*60+15+95', '換單位（小時分鐘）', S, [('have(first leg, hour, 2, -)', 1), ('have(first leg, minute, 15, -)', 1), ('have(second leg, minute, 95, -)', 1), ('have(hour, minute, 60, -) #常識', 1)][:3], 'ask(add(add(mul(have(first leg, hour, ?, -), 60), have(first leg, minute, ?, -)), have(second leg, minute, ?, -)))', 'How many minutes does the whole trip take?')
S = {1: 'Pam buys 3 dozen roses at $24 per dozen and 2 dozen tulips at $18 per dozen.'}
卡('21', '3*24', '問品項（單位 dozen，問玫瑰金額）', S, [('have(pam, rose dozen, 3, -)', 1), ('price(rose dozen, 24, each)', 1), ('have(pam, tulip dozen, 2, -)', 1), ('price(tulip dozen, 18, each)', 1)], 'ask(mul(have(pam, rose dozen, ?, -), price(rose dozen, ?, each)))', 'How much did Pam pay for the roses?')
卡('22', '3*12', '問個數（dozen 換 個）', S, [('have(pam, rose dozen, 3, -)', 1), ('price(rose dozen, 24, each)', 1), ('have(pam, tulip dozen, 2, -)', 1), ('price(tulip dozen, 18, each)', 1)], 'ask(mul(have(pam, rose dozen, ?, -), 12))', 'How many individual roses did Pam buy?')
S = {1: 'A theater has 80 seats on the floor and a balcony with 35 seats.', 2: 'Tonight only 60 floor seats are open, and every balcony seat is open.'}
卡('23', '60+35', '限量加項（floor 限量）', S, [('have(theater, seat, 80, floor)', 1), ('have(theater, seat, 35, balcony)', 1), ('have(theater, seat, 60, open floor)', 2)], 'ask(add(have(theater, seat, ?, open floor), have(theater, seat, ?, balcony)))', 'How many seats are open tonight?')
S = {1: 'A bus can carry at most 40 passengers.', 2: 'It has 9 rows with 4 seats each.', 3: 'Right now 31 people are riding.'}
卡('24', '40-31', '上限修飾（剩餘容量）', S, [('have(bus, passenger, 40, maximum)', 1), ('have(bus, row, 9, -)', 2), ('have(row, seat, 4, each)', 2), ('have(bus, passenger, 31, now)', 3)], 'ask(sub(have(bus, passenger, ?, maximum), have(bus, passenger, ?, now)))', 'How many more passengers can get on?')
S = {1: 'A elevator can hold up to 600 pounds.', 2: 'Each box weighs 45 pounds.', 3: 'Two workers weighing 180 pounds each are inside.'}
卡('25', '(600-2*180)//45', '上限修飾（最多幾箱）', S, [('have(elevator, pound, 600, maximum)', 1), ('have(box, pound, 45, each)', 2), ('have(worker, pound, 180, each)', 3), ('have(elevator, worker, 2, -)', 3)], 'ask(div(sub(have(elevator, pound, ?, maximum), mul(have(elevator, worker, ?, -), have(worker, pound, ?, each))), have(box, pound, ?, each)))', 'At most how many boxes can they add?')
with open(os.path.join(HERE, '候選卡_h1.jsonl'), 'w', encoding='utf-8') as f:
    for o in H:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print(len(H))
