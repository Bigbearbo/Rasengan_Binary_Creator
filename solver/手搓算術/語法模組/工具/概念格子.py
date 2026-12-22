# -*- coding: utf-8 -*-
import os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
N = 20
份量 = [('12 of the', 12), ('twelve of the', 12), ('a dozen of the', 12), ('all of the', 20), ('all the', 20), ('half of the', 10), ('half the', 10), ('1/4 of the', 5), ('a quarter of the', 5), ('three quarters of the', 15), ('30% of the', 6), ('thirty percent of the', 6), ('all but 6 of the', 14), ('all except 6 of the', 14), ('none of the', 0)]
份量句 = [('給出剩', 'Tom has 20 cups. He gives away {p} cups. How many cups does Tom have left?', lambda v: N - v), ('給人', 'Ann has 4 cups. Tom has 20 cups. Tom gives {p} cups to Ann. How many cups does Ann have now?', lambda v: 4 + v), ('是紅的', 'There are 20 cups on a table. {P} cups are red. How many cups are red?', lambda v: v), ('被賣掉', 'There are 20 cups in a shop. {P} cups are sold. How many cups are left?', lambda v: N - v), ('拿出來', 'A box has 20 pens. Tom takes {p} pens out of the box. How many pens are in the box now?', lambda v: N - v), ('每人帶', 'There are 20 students. {P} students bring 2 books each. How many books do they bring in total?', lambda v: 2 * v)]
份量錢 = [('all of her money', 20), ('all her money', 20), ('half of her money', 10), ('half her money', 10), ('1/4 of her money', 5), ('a quarter of her money', 5), ('three quarters of her money', 15), ('30% of her money', 6), ('all of her money except 3 dollars', 17), ('all but 3 dollars', 17), ('all but 3 dollars of her money', 17), ('none of her money', 0)]
份量錢句 = [('花掉', 'Mia has 20 dollars. She spends {p}. How much money does she have left?', lambda v: N - v), ('買書', 'Mia has 20 dollars. She spends {p} on a book. How many dollars does she have left?', lambda v: N - v), ('書多少錢', 'Mia has 20 dollars. She spends {p} on a book. How much does the book cost?', lambda v: v), ('給人', 'Ann has 4 dollars. Mia has 20 dollars. Mia gives {p} to Ann. How many dollars does Ann have now?', lambda v: 4 + v)]
數字 = [('0.5', 0.5), ('.5', 0.5), ('point five', 0.5), ('zero point five', 0.5), ('1.5', 1.5), ('one point five', 1.5), ('one and a half', 1.5), ('1 1/2', 1.5), ('2', 2), ('two', 2)]
數字句 = [('有量', 'A bottle contains {n} liters of water. How many milliliters of water does it contain?', lambda v: v * 1000), ('用掉', 'Mia has 6 liters of paint. She uses {n} liters of paint. How many liters of paint does she have left?', lambda v: 6 - v), ('加入', 'A tank has 3 liters of water. Tom adds {n} liters of water. How many liters of water are in the tank now?', lambda v: 3 + v), ('每個', 'Each bag weighs {n} kilograms. How many kilograms do 4 bags weigh?', lambda v: v * 4), ('走路', 'Tom walks {n} miles on Monday and 3 miles on Tuesday. How many miles does he walk in total?', lambda v: v + 3)]
時態 = [('bought', 1), ('will buy', 0), ('plans to buy', 0), ('wants to buy', 0), ('is going to buy', 0), ('might buy', 0), ('did not buy', 0)]
時態句 = [('現在', 'Mia has 14 cups. She {t} 6 more cups. How many cups does Mia have now?', lambda v: 14 + 6 * v), ('明天＋現在', 'Mia has 14 cups. Tomorrow she {t} 6 more cups. How many cups does Mia have now?', lambda v: 14 + 6 * v), ('給出＋現在', 'Ann has 14 cups. She {g} 6 cups to Tom. How many cups does Ann have now?', lambda v: 14 - 6 * v)]
給 = {'bought': 'gave', 'did not buy': 'did not give'}

def 題們(名):
    if 名 == '份量':
        return [(p, k, s.format(p=p, P=p[0].upper() + p[1:]), f(v)) for p, v in 份量 for k, s, f in 份量句]
    if 名 == '份量錢':
        return [(p, k, s.format(p=p), f(v)) for p, v in 份量錢 for k, s, f in 份量錢句]
    if 名 == '數字':
        return [(n, k, s.format(n=n), f(v)) for n, v in 數字 for k, s, f in 數字句]
    return [(t, k, s.format(t=t, g=給.get(t) or t.replace('buy', 'give')), f(v)) for t, v in 時態 for k, s, f in 時態句 if not (t in ('bought',) and k.startswith('明天'))]

def _跑(題):
    from fractions import Fraction
    import 指揮前置
    try:
        r = 指揮前置.事實表答(題[2])
        a = r.get('答')
    except Exception as e:
        return ('拒', type(e).__name__)
    if a is None:
        return ('拒', (r.get('因') or '')[:90])
    try:
        對 = abs(float(Fraction(str(a))) - float(題[3])) < 1e-09
    except ValueError:
        對 = False
    return ('對' if 對 else '錯', str(a))

def main():
    名們 = [a for a in sys.argv[1:] if not a.startswith('--')] or ['份量', '份量錢', '數字', '時態']
    with ProcessPoolExecutor(max_workers=3) as ex:
        for 名 in 名們:
            T = 題們(名)
            R = list(ex.map(_跑, T, chunksize=6))
            句 = list(dict.fromkeys((t[1] for t in T)))
            格 = {(t[0], t[1]): r[0] for t, r in zip(T, R)}
            print(f'## {名}：' + '／'.join((f'{k} {sum((r[0] == k for r in R))}' for k in '對錯拒')) + f'（{len(T)} 題）')
            print('| 說法 | ' + ' | '.join(句) + ' |\n|' + '---|' * (len(句) + 1))
            for p in dict.fromkeys((t[0] for t in T)):
                print(f'| {p} | ' + ' | '.join((格.get((p, k), '–') for k in 句)) + ' |')
            if '--題' in sys.argv:
                for t, r in zip(T, R):
                    if r[0] != '對':
                        print(r[0], f'標 {t[3]}', t[2], '｜', r[1])
            print(flush=True)
if __name__ == '__main__':
    main()
