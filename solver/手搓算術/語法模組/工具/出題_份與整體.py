# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import random
import re
import sys
from pathlib import Path
人 = [('Tom', 'He', 'he', 'him'), ('Ben', 'He', 'he', 'him'), ('Liam', 'He', 'he', 'him'), ('Sara', 'She', 'she', 'her'), ('Mia', 'She', 'she', 'her'), ('Nora', 'She', 'she', 'her')]
物 = ['marbles', 'beads', 'balloons', 'buttons', 'crayons', 'pencils', 'shirts']
色 = ['red', 'blue', 'green', 'yellow', 'black', 'white']
食 = ['cookies', 'apples', 'muffins', 'grapes', 'candies']
腳 = {'chickens': 2, 'ducks': 2, 'geese': 2, 'turkeys': 2, 'rabbits': 4, 'cows': 4, 'pigs': 4, 'goats': 4, 'sheep': 4, 'horses': 4, 'spiders': 8, 'ants': 6, 'beetles': 6}
輪 = {'cars': 4, 'motorcycles': 2, 'bicycles': 2, 'tricycles': 3, 'unicycles': 1}

def 份(R):
    名, He, he, _ = R.choice(人)
    o, (x, y) = (R.choice(物), R.sample(色, 2))
    a, b = (R.randint(3, 40), R.randint(3, 40))
    N = a + b
    句 = [f'{名} has {N} {o}. {a} are {x} and the rest are {y}.', f'{名} has {N} {o}. {a} of them are {x}. The rest are {y}.', f'There are {N} {o} in a box. {a} of the {o} are {x} and the others are {y}.', f'{名} has {N} {o}. Some are {y} and the other {a} are {x}.', f'{名} has {N} {o}, {a} of which are {x}. The remaining {o} are {y}.', f'A bag contains {N} {o}. {a} are {x}, and the remaining ones are {y}.', f'Of the {N} {o} in a jar, {a} are {x} and the rest are {y}.', f'There are {N} {o} in a drawer. Some of them are {y}. The other {a} are {x}.']
    問 = [(f'How many {o} are {y}?', b), (f'How many {y} {o} are there?', b), (f'How many of the {o} are {y}?', b)]
    return [(s, R.choice(問)) for s in 句]

def 人份(R):
    b, g = (R.randint(6, 30), R.randint(6, 30))
    N = b + g
    p, q = (R.randint(4, 20), R.randint(4, 20))
    M = p + q
    return [(f'A class has {N} students. {b} are boys and the rest are girls.', ('How many girls are there?', g)), (f'There are {N} students in a class. Some are boys and the other {g} are girls.', ('How many boys are in the class?', b)), (f'In a class of {N} students, {g} are girls. The rest are boys.', ('How many boys are there?', b)), (f'There are {N} children on a bus. {b} of them are boys. The others are girls.', ('How many girls are on the bus?', g)), (f'There are {M} students. {p} passed the test and the rest failed.', ('How many students failed?', q)), (f'{M} people came to a show. {p} were adults and the rest were children.', ('How many children came to the show?', q)), (f'There are {M} eggs in a basket. {p} are broken. The rest are good.', ('How many eggs are good?', q)), (f'A club has {M} members. {p} of the members are women and the remaining members are men.', ('How many men are in the club?', q))]

def 回整(R):
    名, He, he, _ = R.choice(人)
    o, (x, y) = (R.choice(物), R.sample(色, 2))
    a, b = (R.randint(3, 40), R.randint(3, 40))
    return [(f'{名} has some {o}. {a} are {x} and the other {b} are {y}.', (f'How many {o} does {名} have?', a + b)), (f'{名} has {a} {x} {o} and some {y} {o}. {He} has {a + b} {o} in total.', (f'How many {y} {o} does {名} have?', b)), (f'There are some {o} in a box. {a} of them are {x}. The remaining {b} are {y}.', (f'How many {o} are in the box?', a + b)), (f'A box has {a + b} {x} and {y} {o}. {a} of them are {x}.', (f'How many {y} {o} are there?', b))]

def 三份(R):
    a, b, c = (R.randint(3, 25) for _ in range(3))
    N = a + b + c
    x, y, z = R.sample(['cows', 'pigs', 'ducks', 'goats', 'horses', 'chickens'], 3)
    o, (p, q, r) = (R.choice(物), R.sample(色, 3))
    return [(f'There are {N} animals on a farm. {a} are {x}, {b} are {y}, and the others are {z}.', (f'How many {z} are there?', c)), (f'There are {N} {o} in a box. {a} are {p}, {b} are {q}, and the rest are {r}.', (f'How many {r} {o} are there?', c)), (f'There are {N} {o} in a box. {a} are {p} and {b} are {q}. The rest are {r}.', (f'How many {o} are {r}?', c)), (f'A farm has {N} animals. {a} of them are {x}. {b} of them are {y}. The remaining animals are {z}.', (f'How many {z} are on the farm?', c)), (f'There are {N} {o} in a box. Some are {p}, {b} are {q}, and the other {c} are {r}.', (f'How many {o} are {p}?', a))]

def 給(R):
    (名, He, he, him), (乙, *_), (丙, *_) = R.sample(人, 3)
    o = R.choice(食)
    a, b, c = (R.randint(3, 25), R.randint(3, 25), R.randint(3, 25))
    N = a + b
    return [(f'{名} had {N} {o}. {He} gave some to {乙} and kept the other {b}.', (f'How many {o} did {he} give to {乙}?', a)), (f'{名} had {N} {o}. {He} gave some to {乙}. Now {he} has {b} {o}.', (f'How many {o} did {名} give to {乙}?', a)), (f'{名} had {N} {o}. {He} gave some of them to {乙} and has {b} left.', (f'How many {o} did {乙} get?', a)), (f'{名} has {N} {o}. {He} ate {a} of them and gave the rest to {乙}.', (f'How many {o} did {乙} receive?', b)), (f'{名} had {N} {o}. {He} gave {乙} {a} {o} and kept the rest.', (f'How many {o} did {名} keep?', b)), (f'{名} had some {o}. {He} gave {a} to {乙}. {He} has {b} {o} left.', (f'How many {o} did {名} have at first?', N)), (f'{名} picked {N + c} {o}. {He} gave {a} to {乙}, {b} to {丙}, and kept the rest.', (f'How many {o} did {名} keep?', c)), (f'{名} baked {N} {o}. {a} were eaten and the rest were sold.', (f'How many {o} were sold?', b)), (f'There were {N} {o} on a table. Some were eaten. {b} {o} are left.', (f'How many {o} were eaten?', a)), (f'{名} had {N} {o}. {He} gave the first {a} away. The rest went into a jar.', ('How many went into the jar?', b))]

def 半(R):
    (名, He, he, _), (乙, *_), (丙, *_) = R.sample(人, 3)
    o = R.choice(食)
    k = R.choice([2, 3, 4])
    詞 = {2: 'half', 3: 'one third', 4: 'a quarter'}[k]
    r = k * R.randint(2, 9)
    a = R.randint(3, 20)
    N, 份 = (a + r, r // k)
    M = k * R.randint(3, 12)
    return [(f'{名} had {N} {o}. {He} ate {a} and gave {詞} of the rest to {乙}.', (f'How many {o} did {乙} get?', 份)), (f'{名} had {N} {o}. {He} sold {a} of them. Then {he} gave {詞} of the remaining {o} to {乙}.', (f'How many {o} does {名} have left?', r - 份)), (f'{名} has {N} dollars. {He} spends {a} dollars on food and {詞} of the rest on books.', (f'How much does {he} spend on books?', 份)), (f'{名} had {M} {o}. {He} gave {詞} of them to {乙} and the rest to {丙}.', (f'How many {o} did {丙} get?', M - M // k)), (f'{名} has {M} {o}. {詞.capitalize()} of them are red and the rest are green.', (f'How many {o} are green?', M - M // k)), (f'{名} had {N} {o}. {He} gave {a} to {乙}. {He} ate {詞} of what was left.', (f'How many {o} did {名} eat?', 份))]

def 又(R):
    名, He, he, _ = R.choice(人)
    o = R.choice(['books', 'shells', 'stamps', 'cards'])
    a, b, c = (R.randint(3, 40), R.randint(3, 40), R.randint(2, 9))
    N = a + b
    return [(f'{名} had {a} {o}. {He} bought some more. Now {he} has {N} {o}.', (f'How many {o} did {he} buy?', b)), (f'{名} read {a} pages on Monday. {He} read some more pages on Tuesday. In total {he} read {N} pages.', (f'How many pages did {名} read on Tuesday?', b)), (f'{名} collected {a} {o} on Monday and {b} more on Tuesday.', (f'How many {o} did {名} collect in total?', N)), (f'{名} has {a} {o}. {He} finds another {b} {o}.', (f'How many {o} does {名} have now?', N)), (f'{名} had {N + c} {o}. {He} lost {a} and then lost {b} more.', (f'How many {o} does {名} have left?', c))]

def 腳題(R):
    出 = []
    for 表, 部, 稱 in ((腳, 'legs', 'animals'), (輪, 'wheels', 'vehicles')):
        x, y = R.sample(list(表), 2)
        while 表[x] == 表[y]:
            x, y = R.sample(list(表), 2)
        a, b = (R.randint(3, 25), R.randint(3, 25))
        N, L = (a + b, a * 表[x] + b * 表[y])
        地 = 'farm' if 部 == 'legs' else 'shop'
        問 = [(f'How many {x} are there?', a), (f'How many {y} are there?', b), (f'How many {x} are in the {地}?' if 地 == 'shop' else f'How many {x} are on the farm?', a)]
        頭 = 'heads' if 部 == 'legs' else 'vehicles'
        for s in (f'A {地} has {x} and {y}. There are {N} {頭} and {L} {部}.', f'There are {N} {稱} in a {地}. Some are {x} and the rest are {y}. They have {L} {部} in total.', f'There are {N} {x} and {y} in a {地}. Together they have {L} {部}.', f'A {地} has some {x} and some {y}. There are {N} {稱} and {L} {部} altogether.', f'A {地} has only {x} and {y}. There are {N} {稱} in all. There are {L} {部} in total.', f'A {地} has {x} and {y}. In total there are {L} {部} and {N} {稱}.'):
            出.append((s, R.choice(問)))
        出 += [(f'A {地} has {a} {x} and {b} {y}.', (f'How many {部} are there in total?', L)), (f'A {地} has {a} {x} and some {y}. There are {L} {部} in total.', (f'How many {y} are there?', b)), (f'There are {N} {稱} in a {地}. {a} are {x} and the rest are {y}.', (f'How many {部} do the {稱} have in total?', L)), (f'A {地} has {x} and {y}. There are {N} {稱} and {L} {部}.', (f'How many more {x} than {y} are there?' if a > b else f'How many more {y} than {x} are there?', abs(a - b)))]
    a, b, p, q = (R.randint(3, 15), R.randint(3, 15), R.randint(3, 5), R.randint(6, 9))
    出.append((f'A shop has stools and tables. Each stool has {p} legs and each table has {q} legs. There are {a + b} items and {a * p + b * q} legs.', ('How many tables are there?', b)))
    return 出

def 比(R):
    k, b, d = (R.choice([2, 3]), R.randint(3, 20), R.randint(2, 9))
    倍 = {2: 'twice', 3: '3 times'}[k]
    a = k * b
    x, y = (R.sample(['chickens', 'ducks'], 1)[0], R.sample(['cows', 'rabbits', 'goats'], 1)[0])
    return [(f'A farm has {x} and {y}. There are {倍} as many {x} as {y}. There are {a + b} animals in total.', (f'How many {y} are there?', b)), (f'A farm has {x} and {y}. There are {倍} as many {x} as {y}. There are {2 * a + 4 * b} legs in total.', (f'How many {x} are there?', a)), (f'There are {2 * b + d} students in a class. There are {d} more girls than boys.', ('How many boys are there?', b)), (f'A farm has {x} and {y}. There are {d} more {y} than {x}. There are {2 * b + d} animals.', (f'How many {y} are there?', b + d)), (f'A farm has {x} and {y}. There are {d} fewer {x} than {y}. There are {2 * b + d} animals.', (f'How many {x} are there?', b))]

def 價(R):
    a, b, p, q = (R.randint(5, 40), R.randint(5, 40), R.randint(6, 15), R.randint(2, 5))
    T = a * p + b * q
    return [(f'A shop sold {a + b} tickets. {a} were adult tickets at {p} dollars each and the rest were child tickets at {q} dollars each.', ('How much money did the shop make?', T)), (f'A theater sold {a + b} tickets. Some were adult tickets and the rest were child tickets. Adult tickets cost {p} dollars each and child tickets cost {q} dollars each. The total was {T} dollars.', ('How many adult tickets were sold?', a)), (f'A theater sold {a + b} tickets. {a} were adult tickets and the rest were child tickets. Each adult ticket costs {p} dollars. Each child ticket costs {q} dollars.', ('How much money did the theater make in total?', T)), (f'There were {a + b} adult and child tickets. Adult tickets cost ${p} each and child tickets cost ${q} each. The total cost was ${T}.', ('How many child tickets were there?', b))]

def 必拒(R):
    (名, He, he, _), (乙, *_) = R.sample(人, 2)
    o, (x, y) = (R.choice(物), R.sample(色, 2))
    N, a = (R.randint(20, 40), R.randint(3, 15))
    雙 = 2 * R.randint(12, 18)
    return [(f'{名} has {N} {o}. Some are {x} and the rest are {y}.', f'How many {o} are {x}?'), (f'{名} has {N} {o}. {a} are {x} and the rest are large.', 'How many are large?'), (f'{名} has {N} {o}. {a} are {x} and {a - 1} are large. The rest are {y}.', f'How many are {y}?'), (f'{名} has {N} {o}. {a} are {x}.', f'How many are {y}?'), (f'A farm has chickens, rabbits, and cows. There are {N} heads and {3 * 雙} legs.', 'How many rabbits are there?'), (f'A farm has chickens and rabbits. There are {N} heads and {2 * N + 7} legs.', 'How many rabbits are there?'), (f'A farm has chickens and rabbits. There are {N} heads and {4 * N + 8} legs.', 'How many chickens are there?'), (f'A farm has chickens and rabbits. There are {N} heads and {2 * N - 4} legs.', 'How many rabbits are there?'), (f'A lab has chickens and zorbs. There are {N} animals and {3 * 雙} legs.', 'How many zorbs are there?'), (f'A yard has cars and trucks. There are {N} vehicles and {6 * N - 10} wheels.', 'How many trucks are there?'), (f'A pond has frogs and starfish. There are {N} animals and {3 * 雙} legs.', 'How many frogs are there?'), (f'{名} has {N} {o}. {N + a} are {x} and the rest are {y}.', f'How many are {y}?'), (f'{名} had some {o}. {He} gave some to {乙}. {He} has {a} left.', f'How many {o} did {名} have at first?'), (f'{名} has {4 * a + 1} {o}. Half of them are {x} and the rest are {y}.', f'How many are {y}?'), (f'There are {N} students. {a} like tea and {a + 1} like coffee. The rest like juice.', 'How many like juice?'), (f'{名} had {N} {o}. {He} gave some to {乙} and bought some more. Now {he} has {N} {o}.', f'How many {o} did {he} give to {乙}?')]
關係 = {'份': 份, '人份': 人份, '回整': 回整, '三份': 三份, '給': 給, '半': 半, '又': 又, '腳': 腳題, '比': 比, '價': 價, '必拒': 必拒}

def 出(種, 每):
    R = random.Random(種)
    for 名, f in 關係.items():
        for _ in range(每):
            for i, (身, 問) in enumerate(f(R)):
                問, 答 = (問, '拒') if isinstance(問, str) else 問
                yield (f'{名}{i + 1}', f'{身} {問}', str(答))

def 主():
    a = sys.argv[1:]
    取 = lambda k, d: a[a.index(k) + 1] if k in a else d
    if a[0] == '出':
        題 = list(出(int(取('--種', 1223)), int(取('--每', 3))))
        with open(a[1], 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n\n'.join((f'{q}\nAnswer: {v}\n# {k}' for k, q, v in 題)) + '\n')
        print('題數', len(題))
        return
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import 份與整體 as P
    from fractions import Fraction as F
    帳 = collections.defaultdict(collections.Counter)
    for b in re.split('\\n\\s*\\n', open(a[1], encoding='utf-8').read().strip()):
        m = re.fullmatch('(.+)\\nAnswer: *(\\S+)(?:\\n# (\\S+))?', b.strip(), re.S)
        題, 標, 名, 因 = (m[1], m[2], m[3] or '題', [])
        r = P.接(題, 因) or {}
        得 = r.get('答') if r.get('判') == '答' else '拒'
        對 = 得 == 標 or (得 != '拒' and 標 != '拒' and (F(得) == F(標)))
        結 = '對' if 對 else '拒' if 得 == '拒' else '錯'
        帳[re.sub('\\d+$', '', 名)][結] += 1
        if 結 != '對' or '--全' in a:
            print(結, 名, '標', 標, '得', 得, r.get('因') or 因, '|', 題)
    for k, c in 帳.items():
        print(k, '對', c['對'], '錯', c['錯'], '拒', c['拒'])
    print('合計', *(f'{k} {sum((c[k] for c in 帳.values()))}' for k in ('對', '錯', '拒')))
if __name__ == '__main__':
    主()
