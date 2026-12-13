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
    H.append({'題號': '變形-獵1202e-j' + 名, '期望': 期(expr), '來源': '手寫', '原題': '-', '種': 種, '題': ' '.join(句序) + ' ' + 問句, '卡': lines})
for 名, 人, 句1, 物, 單, n in [('01', 'coach', "Lena's coach brought a whistle to practice.", 'ball', 5, 9), ('02', 'waiter', "Omar's waiter brought him a menu.", 'taco', 4, 6), ('03', 'uncle', "Pete's uncle drove him to the market.", 'mango', 3, 12), ('04', 'clerk', 'The clerk at the shop smiled at Ruth.', 'candle', 7, 5)]:
    主 = {'01': 'lena', '02': 'omar', '03': 'pete', '04': 'ruth'}[名]
    句2 = f'{主.capitalize()} bought {n} {物}s at ${單} each.'
    卡('a' + 名, 'REFUSE', '描述式主人（乘價）', [(f'have({主}, {物}, {n}, -)', 句2), (f'price({物}, {單}, each)', 句2)], f'ask(mul(have({人}, {物}, ?, -), price({物}, ?, each)))', f'How much did the {人} pay for the {物}s?')
specs = [('b1', 'A diner sold 7 plates of rice at $5 a plate, 4 plates of noodles at $8 a plate and 2 plates of soup at $6 a plate.', [('rice plate', 7, 5), ('noodle plate', 4, 8), ('soup plate', 2, 6)], 1, 'How much money did the diner make from noodles?'), ('b2', 'A gym sells 9 day passes at $4 each, 3 monthly passes at $30 each and 5 towels at $2 each.', [('day pass', 9, 4), ('monthly pass', 3, 30), ('towel', 5, 2)], 1, 'How much did the gym earn from monthly passes?'), ('b3', 'A vendor sold 12 scarves at $9 each, 10 hats at $7 each and 6 gloves at $5 each.', [('scarf', 12, 9), ('hat', 10, 7), ('glove', 6, 5)], 2, 'How much money did the vendor get from the gloves?')]
for 名, 句, 品, 問, 問句 in specs:
    L = []
    for p, n, c in 品:
        L += [(f'have(seller, {p}, {n}, -)', 句), (f'price({p}, {c}, each)', 句)]
    p, n, c = 品[問]
    卡(名, f'{n}*{c}', '問品項（一句三品項）', L, f'ask(mul(have(seller, {p}, ?, -), price({p}, ?, each)))', 問句)
    其他 = [x for i, x in enumerate(品) if i != 問]
    式 = '+'.join((f'{n2}*{c2}' for _, n2, c2 in 其他))
    asks = ', '.join((f'mul(have(seller, {p2}, ?, -), price({p2}, ?, each))' for p2, _, _ in 其他))
    卡(名 + 'x', 式, '問品項（除了某品項以外）', L, f'ask(add({asks}))', 問句.replace('from ', 'from everything except ').replace('the ', 'the ', 1))
for 名, a, b, 甲, 乙, 物1, 物2, v in [('c1', 'Gia has 7 plums and 15 figs.', 'Her brother Hugo has 11 plums and 4 figs.', ('gia', 7, 15), ('hugo', 11, 4), 'plum', 'fig', 0), ('c2', 'Ida has 30 coins and 8 stamps.', 'Her cousin Jay has 12 coins and 20 stamps.', ('ida', 30, 8), ('jay', 12, 20), 'coin', 'stamp', 1)]:
    L = [(f'have({甲[0]}, {物1}, {甲[1]}, -)', a), (f'have({甲[0]}, {物2}, {甲[2]}, -)', a), (f'have({乙[0]}, {物1}, {乙[1]}, -)', b), (f'have({乙[0]}, {物2}, {乙[2]}, -)', b)]
    要 = 物2 if v else 物1
    i = 2 if v else 1
    卡(名, f'{甲[i]}+{乙[i]}', '問品項（兩人合計其中一種）', L, f'ask(add(have({甲[0]}, {要}, ?, -), have({乙[0]}, {要}, ?, -)))', f'How many {要}s do the two kids have together?')
for 名, 錢, 價, 物, 人 in [('d1', 53, 9, 'ticket', 'Kai'), ('d2', 100, 12, 'mug', 'Lou'), ('d3', 37, 4, 'pencil case', 'Mia'), ('d4', 75, 8, 'candle', 'Ned')]:
    s1, s2 = (f'{人} has ${錢}.', f'A {物} costs ${價}.')
    L = [(f'have({人.lower()}, dollar, {錢}, -)', s1), (f'price({物}, {價}, each)', s2)]
    卡(名, f'{錢}%{價}', '剩買（買最多件後剩多少）', L, f'ask(sub(have({人.lower()}, dollar, ?, -), mul(div(have({人.lower()}, dollar, ?, -), price({物}, ?, each)), price({物}, ?, each))))', f'{人} buys as many {物}s as possible. How much money does {人} have left?')
for 名, 錢, k, 價1, 價2, 人 in [('e1', 60, 3, 5, 7, 'Olga'), ('e2', 85, 4, 6, 9, 'Pat')]:
    s1, s2, s3 = (f'{人} has ${錢}.', f'{人} buys {k} books at ${價1} each.', f'With what is left, {人} buys as many pens as possible at ${價2} each.')
    p = 人.lower()
    L = [(f'have({p}, dollar, {錢}, -)', s1), (f'buy({p}, book, {k})', s2), (f'price(book, {價1}, each)', s2), (f'price(pen, {價2}, each)', s3)]
    卡(名, f'({錢}-{k}*{價1})%{價2}', '剩買（剩多少錢）', L, f'ask(sub(sub(have({p}, dollar, ?, -), mul(buy({p}, book, ?), price(book, ?, each))), mul(div(sub(have({p}, dollar, ?, -), mul(buy({p}, book, ?), price(book, ?, each))), price(pen, ?, each)), price(pen, ?, each))))', f'How much money does {人} have left at the end?')
    卡(名 + 'n', f'({錢}-{k}*{價1})//{價2}', '剩買（買幾支筆）', L, f'ask(div(sub(have({p}, dollar, ?, -), mul(buy({p}, book, ?), price(book, ?, each))), price(pen, ?, each)))', f'How many pens does {人} buy?')
with open(os.path.join(HERE, '候選卡_h3.jsonl'), 'w', encoding='utf-8') as f:
    for o in H:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print(len(H))
