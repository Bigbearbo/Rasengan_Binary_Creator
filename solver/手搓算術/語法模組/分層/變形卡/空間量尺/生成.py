# -*- coding: utf-8 -*-
import json
import os
import random
夾 = os.path.dirname(os.path.abspath(__file__))
種子 = 1212
盒說們 = {'long_wide_high': lambda n, u, a, b, c: f'A {n} is {a} {u} long, {b} {u} wide and {c} {u} high.', '左右前後上下': lambda n, u, a, b, c: f'A {n} measures {a} {u} from left to right, {b} {u} from front to back and {c} {u} from top to bottom.', 'sits_on_table': lambda n, u, a, b, c: f'A {n} sits on a table in front of you. It is {a} {u} long, {b} {u} deep and {c} {u} tall.', 'by_by': lambda n, u, a, b, c: f'A {n} on the table is {a} by {b} by {c} {u} (left to right, front to back, bottom to top).'}
操作們 = {'無': ('無', lambda: ''), 'quarter_turn': ('轉', lambda: 'Rotate it a quarter turn on the table.'), 'turn_90': ('轉', lambda: 'She turns it 90 degrees on the table.'), 'upside_down': ('翻', lambda: 'Turn it upside down.'), 'flip_over': ('翻', lambda: 'He flips it over.'), 'stand_end': ('立', lambda: 'Stand it on its end so that its longest edge is vertical.'), 'stand_upright': ('立', lambda: 'Now stand it upright on its smallest face.'), 'lay_flat': ('倒', None)}
問們 = {'front_facing_you': ('front', 'What is the area of the face facing you?'), 'front_face': ('front', 'What is the area of the front face?'), 'bottom_resting': ('bottom', 'What is the area of the face resting on the table?'), 'right_face': ('right', 'What is the area of the face on your right?'), 'height_now': ('高', 'How tall is it now?'), 'longest': ('長', 'What is the length of its longest edge?'), 'volume': ('體', 'What is its volume?')}
名們 = ['box', 'brick', 'block', 'carton', 'crate']
單位們 = ['cm', 'inches', 'centimeters']

def 模擬(d, 類, 倒面=None):
    x, y, z = d
    不定 = False
    if 類 == '轉':
        x, y = (y, x)
    elif 類 == '立':
        邊 = [x, y, z]
        i = 邊.index(max(邊))
        if i != 2:
            餘 = [邊[k] for k in range(3) if k != i]
            x, y, z = (餘[0], 餘[1], 邊[i])
    elif 類 == '倒':
        邊 = [x, y, z]
        for v in 倒面:
            邊.remove(v)
        x, y, z = (倒面[0], 倒面[1], 邊[0])
        不定 = True
    return (x, y, z, 不定)

def 答(x, y, z, 不定, 求):
    if 求 in ('front', 'right') and 不定:
        return None
    return {'front': x * z, 'right': y * z, 'bottom': x * y, '高': z, '長': max(x, y, z), '體': x * y * z}[求]

def 盒題(rnd, 盒說名, 操名, 問名):
    a, b, c = rnd.sample(range(3, 30), 3)
    n, u = (rnd.choice(名們), rnd.choice(單位們))
    設 = 盒說們[盒說名](n, u, a, b, c)
    類, f = 操作們[操名]
    倒面 = None
    if 類 == '倒':
        倒面 = rnd.choice([(a, b), (a, c), (b, c)])
        操 = f'Lay it flat on its {倒面[0]} {u} by {倒面[1]} {u} face.'
    else:
        操 = f()
    if 操名 == 'stand_upright':
        pass
    x, y, z, 不定 = 模擬((a, b, c), 類, 倒面)
    v = 答(x, y, z, 不定, 問們[問名][0])
    題 = ' '.join((s for s in (設, 操, 問們[問名][1]) if s))
    return (題, v)

def 標記題(rnd, 盒說名, 向):
    a, b, c = rnd.sample(range(3, 30), 3)
    n, u = (rnd.choice(名們), rnd.choice(單位們))
    設 = 盒說們[盒說名](n, u, a, b, c)
    色 = rnd.choice(['red', 'blue', 'green'])
    句 = {'順': 'Turn it 90 degrees clockwise as viewed from above.', '逆': 'Turn it 90 degrees counterclockwise as viewed from above.', '翻': 'Turn it upside down.'}[向]
    答 = {'順': 'left', '逆': 'right', '翻': 'back'}[向]
    return (f'{設} The {色} face is facing you. {句} Where is the {色} face now?', 答)

def 疊題(rnd, 盒說名):
    a, b, c = rnd.sample(range(3, 30), 3)
    h = rnd.randint(2, 30)
    n, u = (rnd.choice(名們), rnd.choice(單位們))
    設 = 盒說們[盒說名](n, u, a, b, c)
    return (f'{設} Another box {h} {u} tall is placed on top of it. How tall is the stack?', c + h)
_方 = {'north': (0, 1), 'south': (0, -1), 'east': (1, 0), 'west': (-1, 0)}

def 觀察題(rnd):
    人 = rnd.choice(['Tom', 'Mia', 'Ken', 'Lily'])
    代 = 'his' if 人 in ('Tom', 'Ken') else 'her'
    朝名 = rnd.choice(list(_方))
    物方 = rnd.choice(list(_方))
    物 = rnd.choice(['ball', 'tree', 'cat', 'lamp'])
    動 = rnd.choice(['', 'right', 'left', 'around', 'step'])
    句 = [f'{人} faces {朝名}.', f'A {物} is {物方} of {人}.']
    fx, fy = _方[朝名]
    if 動 in ('right', 'left', 'around'):
        句.append(f'{人} turns {動}.')
        fx, fy = (fy, -fx) if 動 == 'right' else (-fy, fx) if 動 == 'left' else (-fx, -fy)
    elif 動 == 'step':
        句.append(f'{人} takes a step to {代} right.')
    dx, dy = _方[物方]
    前, 右 = (dx * fx + dy * fy, dx * fy - dy * fx)
    答 = 'right' if 右 > 0 else 'left' if 右 < 0 else 'in front' if 前 > 0 else 'behind'
    句.append(f'Where is the {物} relative to {人}?')
    return (' '.join(句), 答)

def main():
    rnd = random.Random(種子)
    盒名 = sorted(盒說們)
    rnd.shuffle(盒名)
    開盒, 盲盒 = (盒名[:2], 盒名[2:])
    操名 = sorted((k for k in 操作們 if k != '無'))
    rnd.shuffle(操名)
    開操, 盲操 = (['無'] + 操名[:4], ['無'] + 操名[4:])
    for 邊, 盒們, 操們 in (('開發', 開盒, 開操), ('說法盲測', 盲盒, 盲操)):
        出 = []
        for 盒說名 in 盒們:
            for 操 in 操們:
                for 問名 in 問們:
                    題, v = 盒題(rnd, 盒說名, 操, 問名)
                    出.append({'題': 題, '標答': None if v is None else str(v), '類': '盒', '說法': 盒說名, '操作': 操, '問法': 問名})
            for 向 in ('順', '逆', '翻'):
                題, v = 標記題(rnd, 盒說名, 向)
                出.append({'題': 題, '文字標答': v, '標答': v, '類': '標記', '說法': 盒說名, '操作': 向})
            題, v = 疊題(rnd, 盒說名)
            出.append({'題': 題, '標答': str(v), '類': '疊', '說法': 盒說名})
        for _ in range(12):
            題, v = 觀察題(rnd)
            出.append({'題': 題, '文字標答': v, '標答': v, '類': '觀察'})
        with open(os.path.join(夾, 邊 + '.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
            for i, r in enumerate(出, 1):
                r = {'題號': f'空間-{邊}-{i:03d}', **r}
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(邊, len(出))
    with open(os.path.join(夾, '切法.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'種子': 種子, '開發盒說法': 開盒, '開發操作': 開操, '盲測說法數': [len(盲盒), len(盲操) - 1]}, f, ensure_ascii=False, indent=1)
if __name__ == '__main__':
    main()
