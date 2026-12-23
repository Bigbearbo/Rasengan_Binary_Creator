# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import random
from fractions import Fraction as F
介紹 = ['A rectangular tank is {a} cm long, {b} cm wide, and {c} cm high.', 'A rectangular water tank measures {a} cm by {b} cm by {c} cm.', 'A tank has internal dimensions of {a} cm by {b} cm by {c} cm.', 'A rectangular tank has a length of {a} cm, a width of {b} cm, and a height of {c} cm.']
空介紹 = ['An empty rectangular tank is {a} cm long, {b} cm wide, and {c} cm high.', 'An empty rectangular water tank measures {a} cm by {b} cm by {c} cm.', 'A tank has internal dimensions of {a} cm by {b} cm by {c} cm. It is empty.', 'A rectangular tank is {a} cm long, {b} cm wide, and {c} cm high. The tank is empty at first.']
滿說 = {F(1, 4): ['It is 25% full.', 'The tank is one quarter full.'], F(1, 2): ['It is 50% full.', 'The tank is half full.'], F(3, 4): ['It is 75% full.', 'The tank is three quarters full.'], F(2, 5): ['It is 40% full.', 'The tank is 40 percent full.']}
還差問 = ['How many liters of water must be added to fill the tank?', 'How many liters of water should be added to fill the tank completely?', 'How many additional liters of water are needed to fill it?', 'How many liters of water are needed to fill the tank?', 'How many liters of water must be poured in to fill the tank?', 'How many liters of space are left in the tank?', 'How many more liters of water can it hold?']
牆 = ['A wall is {l} meters long and {w} meters high.', 'A rectangular wall measures {l} meters by {w} meters.']
園 = ['A rectangular garden is {l} meters long and {w} meters wide.', 'A rectangular garden measures {l} meters by {w} meters.', 'A rectangular garden has a length of {l} meters and a width of {w} meters.']

def 字(x: F) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else str(x)

def 出(種: int, 每: int):
    R = random.Random(種)
    題 = []

    def 加(組, 型, q, g):
        題.append({'題號': f'{型}-{len(題) + 1}', '題目': q, '標答': '拒' if g == '拒' else 字(g), '組': 組, '型': 型})

    def 缸():
        while True:
            a, b, c = (R.choice([40, 50, 60, 80, 100]), R.choice([25, 30, 40, 50]), R.choice([20, 25, 30, 40, 50]))
            V = F(a * b * c, 1000)
            if a >= b and V.denominator == 1 and (V % 20 == 0):
                return (a, b, c, V)
    因 = lambda n: [r for r in range(2, 21) if n % r == 0]
    for i, 式 in enumerate(介紹):
        for _ in range(每):
            for p in 滿說:
                a, b, c, V = 缸()
                頭, 滿 = (式.format(a=a, b=b, c=c), R.choice(滿說[p]))
                現 = V * p
                加('基本', '現量', f'{頭} {滿} How many liters of water are in the tank?', 現)
                加('基本', '還差', f'{頭} {滿} How many more liters of water are needed to fill the tank?', V - 現)
                加('基本', '還差換說', f'{頭} {滿} {R.choice(還差問)}', V - 現)
                r = R.choice(因(int(V - 現)))
                加('基本', '注滿', f'{頭} {滿} Water flows into it at {r} liters per minute. How many minutes does it take to fill the tank?', (V - 現) / r)
                r = R.choice(因(int(現)))
                加('基本', '排空', f'{頭} {滿} Water flows out at {r} liters per minute. How many minutes does it take to empty the tank?', 現 / r)
                淨, 出率 = (R.choice(因(int(V - 現))), R.randint(1, 6))
                加('基本', '淨流', f'{頭} {滿} Water flows into it at {淨 + 出率} liters per minute and flows out at {出率} liters per minute. How many minutes does it take to fill the tank?', (V - 現) / 淨)
                加('陷阱', '流反', f'{頭} {滿} Water flows into it at {出率} liters per minute and flows out at {淨 + 出率} liters per minute. How many minutes does it take to fill the tank?', '拒')
                t = R.randint(2, 6)
                r = R.randint(1, max(1, int((V - 現) / t)))
                加('基本', '流後', f'{頭} {滿} Water flows into it at {r} liters per minute for {t} minutes. How many liters of water are in the tank now?', 現 + r * t)
                r = int(V - 現) // t + 3
                加('陷阱', '溢出', f'{頭} {滿} Water flows into it at {r} liters per minute for {t} minutes. How many liters of water are in the tank now?', '拒')
                加('缺條件', '沒高', f'A rectangular tank is {a} cm long and {b} cm wide. {滿} How many liters of water are in the tank?', '拒')
                加('缺條件', '沒率', f'{頭} {滿} Water flows into it. How many minutes does it take to fill the tank?', '拒')
                加('缺條件', '沒滿度', f'{頭} Water flows into it at 5 liters per minute. How many more minutes does it take to fill the tank if it already has some water?', '拒')
                加('陷阱', '別單位', f'{頭} {滿} Water flows into it at 5 gallons per minute. How many minutes does it take to fill the tank?', '拒')
        for _ in range(每 * 2):
            a, b, c, V = 缸()
            頭 = 空介紹[i].format(a=a, b=b, c=c)
            r = R.choice(因(int(V)))
            加('基本', '空注滿', f'{頭} Water flows into it at {r} liters per minute. How many minutes does it take to fill the tank?', V / r)
    for _ in range(每 * 2):
        a, b = (R.choice([2, 3, 4]), R.choice([1, 2]))
        r = R.choice([20, 40, 50, 100])
        加('基本', '公尺缸', f'An empty rectangular tank is {a} m long, {b} m wide, and 1 m high. Water flows into it at {r} liters per minute. How many minutes does it take to fill the tank?', F(a * b * 1000, r))
        加('基本', '公尺缸', f'A rectangular tank is {a} m long, {b} m wide, and 1 m high. It is 25% full. How many more liters of water are needed to fill the tank?', F(a * b * 750))
    比們 = [('75%', F(3, 4)), ('20%', F(1, 5)), ('40 percent', F(2, 5)), ('one third', F(1, 3)), ('half', F(1, 2))]
    for 式 in 牆:
        for 說, p in 比們:
            for _ in range(每):
                l, w, k = (R.choice([6, 9, 12, 15, 30]), R.choice([4, 5, 10]), R.randint(2, 9))
                頭 = 式.format(l=l, w=w)
                價 = R.choice([f'Paint costs {k} dollars per square meter.', f'Painting costs ${k} per square meter.'])
                加('基本', '漆牆', f'{頭} {價} How much does it cost to paint the wall?', F(l * w * k))
                加('基本', '漆部分', f'{頭} {價} How much does it cost to paint {說} of the wall?', l * w * k * p)
                加('缺條件', '漆沒價', f'{頭} How much does it cost to paint {說} of the wall?', '拒')
                加('缺條件', '漆沒說多少', f'{頭} {價} How much does it cost to paint part of the wall?', '拒')
    for 式 in 園:
        for 說, p in 比們:
            for _ in range(每):
                l, w, k = (R.choice([12, 15, 18, 30]), R.choice([5, 10]), R.randint(2, 9))
                頭 = 式.format(l=l, w=w)
                大 = 說[0].upper() + 說[1:]
                甲 = f'{大} of its area is used for flowers.'
                乙 = f'Flowers cover {說} of the garden.'
                for 部 in (甲, 乙):
                    加('基本', '花價', f'{頭} {部} Each square meter of flowers costs {k} dollars. What is the total cost of the flowers?', l * w * p * k)
                    加('基本', '花價', f'{頭} {部} Flowers cost {k} dollars per square meter. How much do the flowers cost?', l * w * p * k)
                    加('基本', '草價', f'{頭} {部} The rest is covered with grass. Grass costs {k} dollars per square meter. How much does the grass cost?', l * w * (1 - p) * k)
                    加('陷阱', '價不同物', f'{頭} {部} Grass costs {k} dollars per square meter. How much do the flowers cost?', '拒')
                加('缺條件', '沒說多少花', f'{頭} Part of its area is used for flowers. Flowers cost {k} dollars per square meter. How much do the flowers cost?', '拒')
                加('缺條件', '沒花價', f'{頭} {甲} What is the total cost of the flowers?', '拒')
    for s in R.sample(range(5, 26), 4 * 每):
        k = R.randint(3, 15)
        園名 = R.choice(['square', 'square garden'])
        加('基本', '圍籬', f'A {園名} has an area of {s * s} square meters. A fence costs {k} dollars per meter. How much does it cost to fence the entire {園名.split()[-1]}?', F(4 * s * k))
        加('缺條件', '圍籬沒尺寸', f'A {園名} is in the park. A fence costs {k} dollars per meter. How much does it cost to fence the entire {園名.split()[-1]}?', '拒')
    for _ in range(4 * 每):
        w = R.randint(4, 12)
        l = w + 2 * R.randint(1, 6)
        k = R.randint(2, 9)
        加('基本', '同周長價', f'A rectangular floor is {l} meters long and {w} meters wide. A square floor has the same perimeter as the rectangular floor. Tiling costs {k} dollars per square meter. How much does it cost to tile the square floor?', F(l + w, 2) ** 2 * k)
        加('缺條件', '同周長沒寬', f'A rectangular floor is {l} meters long. A square floor has the same perimeter as the rectangular floor. Tiling costs {k} dollars per square meter. How much does it cost to tile the square floor?', '拒')
    return 題
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('出')
    ap.add_argument('--種', type=int, default=1223)
    ap.add_argument('--每', type=int, default=1)
    a = ap.parse_args()
    題 = 出(a.種, a.每)
    with open(a.出, 'w', encoding='utf-8', newline='\n') as f:
        for d in 題:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    import collections
    print(len(題), dict(collections.Counter((d['組'] for d in 題))))
