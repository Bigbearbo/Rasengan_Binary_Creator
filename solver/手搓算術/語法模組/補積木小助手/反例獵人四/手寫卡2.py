# -*- coding: utf-8 -*-
import json, os
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
H = []

def 期(e):
    if e == 'REFUSE':
        return '拒'
    v = Fraction(str(eval(e))).limit_denominator(1000000)
    assert v.denominator == 1 and v >= 0, (e, v)
    return str(int(v))

def 卡(名, expr, 種, 行們, ask, 問句):
    句序 = []
    for _, s in 行們:
        if s not in 句序:
            句序.append(s)
    lines = [f'{f}. "{s}" #{句序.index(s) + 1}' for f, s in 行們]
    lines.append(f'{ask}. "{問句}" #{len(句序) + 1}')
    H.append({'題號': '變形-獵1202e-i' + 名, '期望': 期(expr), '來源': '手寫', '原題': '-', '種': 種, '題': ' '.join(句序) + ' ' + 問句, '卡': lines})
a, b, c = ('Nora bought 5 apples at $2 each.', 'She bought 3 melons at $6 each.', 'She also bought 4 pears at $3 each.')
L = [('have(nora, apple, 5, -)', a), ('price(apple, 2, each)', a), ('have(nora, melon, 3, -)', b), ('price(melon, 6, each)', b), ('have(nora, pear, 4, -)', c), ('price(pear, 3, each)', c)]
卡('01', '3*6', '問品項（各自一句，問 melons）', L, 'ask(mul(have(nora, melon, ?, -), price(melon, ?, each)))', 'How much did Nora pay for the melons?')
卡('02', '5*2+4*3', '問品項（問 apples 與 pears）', L, 'ask(add(mul(have(nora, apple, ?, -), price(apple, ?, each)), mul(have(nora, pear, ?, -), price(pear, ?, each))))', 'How much did Nora pay for the apples and the pears?')
卡('03', '4*3', '問品項（問單一 pears 的錢）', L, 'ask(mul(have(nora, pear, ?, -), price(pear, ?, each)))', 'What was the total cost of the pears?')
a = 'A machine makes 30 bolts per hour and 45 nuts per hour.'
b = 'It runs for 4 hours.'
L = [('rate(machine, bolt, 30, hour)', a), ('rate(machine, nut, 45, hour)', a), ('have(machine, hour, 4, -)', b)]
卡('04', '45*4', '問品項（速率，問 nuts）', L, 'ask(mul(rate(machine, nut, ?, hour), have(machine, hour, ?, -)))', 'How many nuts does the machine make?')
卡('05', '45*4-30*4', '問差（nuts 比 bolts 多）', L, 'ask(sub(mul(rate(machine, nut, ?, hour), have(machine, hour, ?, -)), mul(rate(machine, bolt, ?, hour), have(machine, hour, ?, -))))', 'How many more nuts than bolts does the machine make?')
a, b = ('Kim has 6 cats and 9 dogs.', 'Her sister Lee has 4 cats and 11 dogs.')
L = [('have(kim, cat, 6, -)', a), ('have(kim, dog, 9, -)', a), ('have(lee, cat, 4, -)', b), ('have(lee, dog, 11, -)', b)]
卡('06', '9+11', '問品項（兩人合計狗）', L, 'ask(add(have(kim, dog, ?, -), have(lee, dog, ?, -)))', 'How many dogs do the two sisters have altogether?')
卡('07', '6+4', '問品項（兩人合計貓，問句 both）', L, 'ask(add(have(kim, cat, ?, -), have(lee, cat, ?, -)))', 'How many cats do both of them own?')
卡('08', '6+9+4+11', '合計（對照：全部動物）', L, 'ask(add(have(kim, cat, ?, -), have(kim, dog, ?, -), have(lee, cat, ?, -), have(lee, dog, ?, -)))', 'How many pets do Kim and Lee have in total?')
卡('09', '(9+11)-(6+4)', '問差（狗比貓多）', L, 'ask(sub(add(have(kim, dog, ?, -), have(lee, dog, ?, -)), add(have(kim, cat, ?, -), have(lee, cat, ?, -))))', 'How many more dogs than cats do the two of them have?')
a, b = ("Hal's roommate left a message about the rent.", 'Hal pays $450 for rent and $60 for utilities every month.')
L = [('have(hal, dollar, 450, rent)', b), ('have(hal, dollar, 60, utilities)', b)]
卡('10', 'REFUSE', '描述式主人（roommate 在別句出現）', L, 'ask(add(have(roommate, dollar, ?, rent), have(roommate, dollar, ?, utilities)))', 'How much does his roommate pay each month in total?')
a = 'Ivy rides the school bus 14 miles each way.'
L = [('have(ivy, mile, 14, each way)', a)]
卡('11', 'REFUSE', '描述式主人（the driver）', L, 'ask(mul(have(driver, mile, ?, each way), 2))', 'How many miles does the driver travel to school and back?')
a = 'Joel picked 18 pears and his cousin picked some too.'
L = [('have(joel, pear, 18, -)', a)]
卡('12', 'REFUSE', '描述式主人（cousin 沒有量）', L, 'ask(have(cousin, pear, ?, -))', 'How many pears did his cousin pick?')
a, b = ('Zoe bakes 3 batches of bread a week with 8 loaves in each batch.', 'Her friend Max bakes bread too.')
L = [('have(zoe, batch, 3, week)', a), ('have(batch, loaf, 8, each)', a)]
卡('13', 'REFUSE', '描述式主人（her friend Max）', L, 'ask(mul(have(max, batch, ?, week), have(batch, loaf, ?, each)))', 'How many loaves does Max bake per week?')
a, b, c = ('Eli has $40.', 'A shirt costs $7.', 'He buys as many shirts as he can.')
L = [('have(eli, dollar, 40, -)', a), ('price(shirt, 7, each)', b)]
卡('14', '40//7', '剩買（買最多件）', L, 'ask(div(have(eli, dollar, ?, -), price(shirt, ?, each)))', 'How many shirts can he buy?')
卡('15', '40%7', '剩買（剩多少）', L, 'ask(sub(have(eli, dollar, ?, -), mul(div(have(eli, dollar, ?, -), price(shirt, ?, each)), price(shirt, ?, each))))', 'How much money is left after he buys as many shirts as he can?')
a, b, c = ('Fay has $90.', 'She buys a jacket for $35.', 'Then she spends the rest on scarves that cost $8 each, buying as many as possible.')
L = [('have(fay, dollar, 90, -)', a), ('price(jacket, 35)', b), ('price(scarf, 8, each)', c)]
卡('16', '(90-35)//8', '剩買（先買一件再買最多）', L, 'ask(div(sub(have(fay, dollar, ?, -), price(jacket, ?)), price(scarf, ?, each)))', 'How many scarves does she buy?')
卡('17', '(90-35)%8', '剩買（剩多少錢）', L, 'ask(sub(sub(have(fay, dollar, ?, -), price(jacket, ?)), mul(div(sub(have(fay, dollar, ?, -), price(jacket, ?)), price(scarf, ?, each)), price(scarf, ?, each))))', 'How much money does she have left at the end?')
a, b = ('Gus bought 10 mugs for $4 each and 8 plates for $6 each and 5 bowls for $9 each.', 'He sold the mugs for $7, the plates for $10 and the bowls for $12 each.')
L = [('buy(gus, mug, 10)', a), ('price(mug, 4, each)', a), ('buy(gus, plate, 8)', a), ('price(plate, 6, each)', a), ('buy(gus, bowl, 5)', a), ('price(bowl, 9, each)', a), ('sell(gus, mug, 7, each)', b), ('sell(gus, plate, 10, each)', b), ('sell(gus, bowl, 12, each)', b)]
卡('18', '8*(10-6)', '利潤點名（單一 plates）', L, 'ask(mul(buy(gus, plate, ?), sub(sell(gus, plate, ?, each), price(plate, ?, each))))', 'How much profit did Gus make on the plates?')
卡('19', '10*(7-4)+5*(12-9)', '利潤點名（mugs 與 bowls）', L, 'ask(add(mul(buy(gus, mug, ?), sub(sell(gus, mug, ?, each), price(mug, ?, each))), mul(buy(gus, bowl, ?), sub(sell(gus, bowl, ?, each), price(bowl, ?, each)))))', 'How much profit did he make from the mugs and the bowls together?')
卡('20', '10*(7-4)+8*(10-6)+5*(12-9)', '利潤（全部，對照）', L, 'ask(add(mul(buy(gus, mug, ?), sub(sell(gus, mug, ?, each), price(mug, ?, each))), mul(buy(gus, plate, ?), sub(sell(gus, plate, ?, each), price(plate, ?, each))), mul(buy(gus, bowl, ?), sub(sell(gus, bowl, ?, each), price(bowl, ?, each)))))', 'What was his total profit?')
a = 'A recipe uses 3 dozen eggs for each cake.'
b = 'Hana bakes 5 cakes.'
L = [('have(cake, dozen egg, 3, each)', a), ('have(hana, cake, 5, -)', b)]
卡('21', '3*12*5', '單位（dozen 換個）', L, 'ask(mul(mul(have(cake, dozen egg, ?, each), 12), have(hana, cake, ?, -)))', 'How many eggs does Hana use?')
a = 'Ron works 2 hours and 30 minutes every day.'
b = 'He works 6 days.'
L = [('have(ron, hour, 2, day)', a), ('have(ron, minute, 30, day)', a), ('have(ron, day, 6, -)', b)]
卡('22', '(2*60+30)*6', '單位（問分鐘）', L, 'ask(mul(add(mul(have(ron, hour, ?, day), 60), have(ron, minute, ?, day)), have(ron, day, ?, -)))', 'How many minutes does Ron work in total?')
a, b = ('A school has 200 students.', '40 of them play soccer and 50 play tennis.')
L = [('have(school, student, 200, -)', a), ('have(school, soccer player, 40, -)', b), ('have(school, tennis player, 50, -)', b)]
卡('23', '50*100/200', '問百分比（網球）', L, 'ask(mul(div(have(school, tennis player, ?, -), have(school, student, ?, -)), 100))', 'What percent of the students play tennis?')
卡('24', '200-40-50', '問剩下', L, 'ask(sub(have(school, student, ?, -), add(have(school, soccer player, ?, -), have(school, tennis player, ?, -))))', 'How many students play neither sport?')
a = 'Pia has 14 shells, Quin has 9 shells, Rex has 20 shells and Sue has 7 shells.'
b = 'Pia and Rex are in the older group.'
L = [('have(pia, shell, 14, -)', a), ('have(quin, shell, 9, -)', a), ('have(rex, shell, 20, -)', a), ('have(sue, shell, 7, -)', a)]
卡('25', '14+20', '別名名單（older group）', L, 'ask(add(have(pia, shell, ?, -), have(rex, shell, ?, -)))', 'How many shells does the older group have?')
卡('26', '9+7', '別名名單（除了某某以外）', L, 'ask(add(have(quin, shell, ?, -), have(sue, shell, ?, -)))', 'How many shells do Quin and Sue have together?')
卡('27', '14+9+20+7-14', '別名名單（除了 Pia）', L, 'ask(sub(add(have(pia, shell, ?, -), have(quin, shell, ?, -), have(rex, shell, ?, -), have(sue, shell, ?, -)), have(pia, shell, ?, -)))', 'How many shells do the others have besides Pia?')
with open(os.path.join(HERE, '候選卡_h2.jsonl'), 'w', encoding='utf-8') as f:
    for o in H:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print(len(H))
