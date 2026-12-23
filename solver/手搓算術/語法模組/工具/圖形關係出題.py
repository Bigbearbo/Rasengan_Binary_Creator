# -*- coding: utf-8 -*-
import json
import random
import sys
from fractions import Fraction as F
名 = {'S': 'square', 'R': 'rectangle', 'T': 'triangle'}
量們 = {'S': ['side', 'perimeter', 'area'], 'R': ['length', 'width', 'perimeter', 'area'], 'T': ['base', 'height', 'area']}
字 = {'side': 'side length'}

def 冪(x):
    return 2 if x == 'area' else 1

def 造形(形, r):
    if 形 == 'S':
        s = r.randint(2, 24)
        return {'side': s, 'perimeter': s + s + s + s, 'area': s ** 2}
    if 形 == 'R':
        w = r.randint(2, 20)
        l = w + r.randint(1, 20)
        return {'length': l, 'width': w, 'perimeter': l + w + l + w, 'area': l * w}
    b, h = (r.randint(2, 30), r.randint(2, 30))
    return {'base': b, 'height': h, 'area': F(b * h, 2)}

def 夠(形, 知):
    if 形 == 'S':
        return bool(知)
    return len(知) >= 2 and 知 != {'perimeter', 'area'}

def 推得(題, 知甲, 知乙, 有關係, 問):
    甲, 乙, x, y = 題
    知 = [set(知甲), set(知乙)]
    for _ in range(4):
        for i, 形 in enumerate((甲, 乙)):
            if 夠(形, 知[i]):
                知[i] = set(量們[形])
        if 有關係 and x in 知[0]:
            知[1].add(y)
        if 有關係 and y in 知[1]:
            知[0].add(x)
    return 問 in 知[0]

def 寫數(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else str(float(v))

def 帶單(x, v, 單):
    return f"{寫數(v)} {('square ' if 冪(x) == 2 else '')}{單}"

def 給句(誰, 值, 給, 單, 式):
    給 = list(給)
    if set(給) == {'length', 'width'}:
        l, w = (帶單('length', 值['length'], 單), 帶單('width', 值['width'], 單))
        return [f'{誰} is {l} long and {w} wide.', f'{誰} has a length of {l} and a width of {w}.', f'{誰} measures {l} by {w}.', f'The length of {誰.lower()} is {l} and the width is {w}.'][式 % 4]
    段 = [('an ' if x == 'area' else 'a ') + f'{字.get(x, x)} of {帶單(x, 值[x], 單)}' for x in 給]
    if len(給) == 1 and 式 % 2:
        return f'The {字.get(給[0], 給[0])} of {誰.lower()} is {帶單(給[0], 值[給[0]], 單)}.'
    return f"{誰} has {' and '.join(段)}."

def 關係句(甲, 乙, x, y, 關, 單):
    大 = lambda s: s[0].upper() + s[1:]
    X, Y = (字.get(x, x), 字.get(y, y))
    冠 = 'an' if X[0] in 'a' else 'a'
    if 關[0] == '等':
        出 = [f'The {X} of {甲} is equal to the {Y} of {乙}.', f'The {X} of {甲} equals the {Y} of {乙}.', f'{大(甲)} has {冠} {X} equal to the {Y} of {乙}.', f'The {X} of {甲} is the same as the {Y} of {乙}.']
        if x == y:
            出 += [f'{大(甲)} has the same {X} as {乙}.', f'{大(甲)} and {乙} have the same {X}.', f'The {X} of {甲} is equal to that of {乙}.', f'{大(甲)} and {乙} have equal {X}s.', f'{大(甲)} and {乙} are equal in {X}.']
        return 出
    if 關[0] == '倍':
        出 = [f'The {X} of {甲} is {關[2]} the {Y} of {乙}.', f'{大(甲)} has {冠} {X} that is {關[2]} the {Y} of {乙}.']
        if x == y:
            出 += [f'The {X} of {甲} is {關[2]} that of {乙}.', f'{大(甲)} has {關[2]} the {X} of {乙}.']
        return 出
    if 關[0] == '百':
        p, 向 = 關[1:]
        出 = [f'The {X} of {甲} is {p}% {向} than the {Y} of {乙}.', f'The {X} of {甲} is {p} percent {向} than the {Y} of {乙}.', f'{大(甲)} has {冠} {X} {p}% {向} than the {Y} of {乙}.']
        if x == y:
            出 += [f'The {X} of {甲} is {p}% {向} than that of {乙}.']
        return 出
    d, 向 = 關[1:]
    出 = [f'The {X} of {甲} is {帶單(x, d, 單)} {向} than the {Y} of {乙}.', f'{大(甲)} has {冠} {X} {帶單(x, d, 單)} {向} than the {Y} of {乙}.']
    if x == y:
        出 += [f'The {X} of {甲} is {帶單(x, d, 單)} {向} than that of {乙}.']
    return 出

def 問句(誰, x, 單, 式):
    X = 字.get(x, x)
    u = ('square ' if 冪(x) == 2 else '') + 單
    出 = [f'What is the {X} of {誰} in {u}?', f'What is the {X} of {誰}?', f'What is the {X}, in {u}, of {誰}?', f'Find the {X} of {誰}.']
    if x in ('length', 'width'):
        出.append(f"How {('long' if x == 'length' else 'wide')} is {誰}?")
    if x == 'side':
        出.append(f'How long is each side of {誰}?')
    return 出[式 % len(出)]
倍詞 = {F(2): 'twice', F(3): '3 times', F(1, 2): 'half', F(3, 4): 'three-fourths of', F(4): 'four times'}

def 配值(甲, 乙, x, y, 類, r):
    for _ in range(60000):
        a, b = (造形(甲, r), 造形(乙, r))
        if a == b:
            continue
        p, q = (F(a[x]), F(b[y]))
        if 類 == '等' and p == q:
            return (a, b, ('等',))
        if 類 == '倍' and p / q in 倍詞:
            return (a, b, ('倍', p / q, 倍詞[p / q]))
        if 類 == '百' and p / q in (F(6, 5), F(3, 2), F(5, 4), F(4, 5), F(3, 4)):
            k = p / q
            return (a, b, ('百', int(abs(k - 1) * 100), 'larger' if k > 1 else 'smaller'))
        if 類 == '差' and 1 <= abs(p - q) <= 12 and ((p - q).denominator == 1):
            return (a, b, ('差', abs(p - q), 'more' if p > q else 'less'))
    return None

def 給法(形):
    if 形 == 'S':
        return [('side',), ('perimeter',), ('area',)]
    if 形 == 'R':
        return [('length', 'width'), ('length', 'perimeter'), ('width', 'perimeter'), ('length', 'area'), ('width', 'area')]
    return [('base', 'height'), ('area', 'base'), ('area', 'height')]

def 主(argv):
    r = random.Random(int(argv[argv.index('--種') + 1]) if '--種' in argv else 1223)
    每 = int(argv[argv.index('--每') + 1]) if '--每' in argv else 2
    單們 = ['centimeters', 'cm', 'inches', 'meters', 'feet']
    出, 見 = ([], set())

    def 收(組, 句們, 標, 說=''):
        q = ' '.join(句們)
        if q not in 見:
            見.add(q)
            出.append({'題號': f'圖關-{len(出) + 1:04d}', '題目': q, '標答': 標, '組': 組, '結構': 說})
    k = 0
    for 甲 in 'SRT':
        for 乙 in 'SRT':
            for x in 量們[甲]:
                for y in 量們[乙]:
                    if 冪(x) != 冪(y):
                        continue
                    for 類 in ('等', '倍', '百', '差'):
                        for 問 in 量們[甲]:
                            for _ in range(每 if 類 == '等' else 1):
                                配 = 配值(甲, 乙, x, y, 類, r)
                                if not 配:
                                    continue
                                a, b, 關 = 配
                                給乙 = r.choice(給法(乙))
                                給甲 = () if 甲 == 'S' or 問 == x else (r.choice([z for z in 量們[甲] if z not in (x, 問) and {z, x} != {'perimeter', 'area'}] or [None]),)
                                if None in 給甲 or not 推得((甲, 乙, x, y), 給甲, 給乙, True, 問):
                                    continue
                                k += 1
                                單 = 單們[k % len(單們)]
                                同 = 甲 == 乙
                                A名, B名 = (f'{名[甲].capitalize()} A', f'{名[乙].capitalize()} B') if 同 else (名[甲], 名[乙])
                                先關 = k % 2 == 1
                                首 = (lambda n: n) if 同 else lambda n: 'a ' + n
                                後 = (lambda n: n) if 同 else lambda n: 'the ' + n
                                大 = lambda s: s[0].upper() + s[1:]
                                if 先關:
                                    說們 = 關係句(首(A名), 首(B名), x, y, 關, 單)
                                    關s = 說們[k // 2 % len(說們)]
                                    乙s = 給句(大(後(B名)), b, 給乙, 單, k // 3)
                                    句 = {'關': 關s, '乙': 乙s}
                                else:
                                    乙s = 給句(大(首(B名)), b, 給乙, 單, k // 3)
                                    說們 = 關係句(首(A名), 後(B名), x, y, 關, 單)
                                    關s = 說們[k // 2 % len(說們)]
                                    句 = {'乙': 乙s, '關': 關s}
                                if 給甲:
                                    句['甲'] = 給句(大(後(A名)), a, 給甲, 單, k // 5)
                                if 同:
                                    句 = {i: s.replace(A名.lower(), A名).replace(B名.lower(), B名) for i, s in 句.items()}
                                問s = 問句(後(A名), 問, 單, k)
                                說 = f'{甲}{乙} {x}={y} {類} 問{問}'
                                收('基本', [*句.values(), 問s], 寫數(a[問]), 說)
                                少 = r.choice(list(句))
                                知甲 = () if 少 == '甲' else 給甲
                                知乙 = () if 少 == '乙' else 給乙
                                if not 推得((甲, 乙, x, y), 知甲, 知乙, 少 != '關', 問):
                                    收('缺條件', [s for i, s in 句.items() if i != 少] + [問s], '拒', 說 + f' 少{少}')
                                if len(給乙) == 2 and k % 3 == 0 and (not 推得((甲, 乙, x, y), 給甲, 給乙[:1], True, 問)):
                                    收('缺條件', [給句(大((後 if 先關 else 首)(B名)), b, 給乙[:1], 單, 0) if i == '乙' else s for i, s in 句.items()] + [問s], '拒', 說 + ' 少半句')
    陷 = ['A rectangle is {l} cm long and {w} cm wide. A square does not have the same perimeter as the rectangle. What is the area of the square?', 'A rectangle is {l} cm long and {w} cm wide. A square has almost the same perimeter as the rectangle. What is the area of the square?', 'A rectangle is {l} cm long and {w} cm wide. A square has the same color as the rectangle. What is the area of the square?', 'A rectangle is {l} cm long and {w} cm wide. A square has the same perimeter as a triangle. What is the area of the square?', 'A rectangle is {l} cm long and {w} cm wide. A triangle has the same area as the rectangle. What is the height of the triangle?', 'A rectangle is {l} cm long and {w} cm wide. A square has the same perimeter as the rectangle. What is the area of the circle?', 'A rectangle is {l} cm long and {w} cm wide. A square has the same perimeter as the rectangle. What is the area of the triangle?', 'A rectangle is {l} cm long and {w} cm wide. A square has the same perimeter as the rectangle. The square is then cut in half. What is the area of the square?', 'A rectangle is {l} cm long and {w} inches wide. A square has the same perimeter as the rectangle. What is the area of the square in square centimeters?', 'A rectangle has a perimeter of {p} cm and an area of {a} square cm. A square has a side length equal to the length of the rectangle. What is the area of the square?', 'A rectangle has a perimeter of {p} cm. A square has the same area as the rectangle. What is the side length of the square?', 'A square has a side of {w} cm. A rectangle has the same area as the square. What is the width of the rectangle?', 'A square has a side of {w} cm. Another square has a side of {l} cm. A rectangle has the same perimeter as the square. What is the length of the rectangle?', 'A rectangle is {l} cm long and {w} cm wide. A square has the same perimeter as the rectangle. A triangle has a base of {w} cm and a height of {l} cm. What is the area of the triangle and the square?', 'A triangle has a base of {l} cm and a height of {w} cm. A square has the same perimeter as the triangle. What is the area of the square?', 'A square has a perimeter equal to the area of a rectangle. The rectangle is {l} cm long and {w} cm wide. What is the area of the square?', 'The side of a square is at least the width of a rectangle. The rectangle is {l} cm long and {w} cm wide. What is the area of the square?', 'A rectangle is {l} cm long and {w} cm wide. If a square had the same perimeter as the rectangle and was then stretched, what would be its area?']
    for t in 陷:
        for _ in range(3):
            v = 造形('R', r)
            收('陷阱', [t.format(l=v['length'], w=v['width'], p=v['perimeter'], a=v['area'])], '拒', '陷阱')
    with open(argv[0], 'w', encoding='utf-8', newline='\n') as f:
        for d in 出:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    from collections import Counter
    print('出題', len(出), dict(Counter((d['組'] for d in 出))))
if __name__ == '__main__':
    主(sys.argv[1:])
