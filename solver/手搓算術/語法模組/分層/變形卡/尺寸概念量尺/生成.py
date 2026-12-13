# -*- coding: utf-8 -*-
import json
import os
import random
夾 = os.path.dirname(os.path.abspath(__file__))
種子 = 1212
主詞們 = [('garden', 2, None), ('field', 2, None), ('playground', 2, None), ('yard', 2, None), ('rug', 2, None), ('poster', 2, None), ('box', 3, 'high'), ('tank', 3, 'high'), ('room', 3, 'high'), ('aquarium', 3, 'tall'), ('pool', 3, 'deep'), ('container', 3, 'tall')]
單位們 = ['meters', 'centimeters', 'feet', 'inches']
高名 = {'high': 'height', 'tall': 'height', 'deep': 'depth'}

def _s(n, d, u, L, W, H, hw):
    return (n, d, u, L, W, H, hw)
說法們 = {'一句_long_wide': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'A rectangular {n} is {L} {u} long and {W} {u} wide' + (f', and {H} {u} {hw}.' if H else '.')), '分句_It_is': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'A rectangular {n} is {L} {u} long. It is {W} {u} wide.' + (f' It is {H} {u} {hw}.' if H else '')), 'length_of_is': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'The length of a rectangular {n} is {L} {u}. The width is {W} {u}.' + (f' The {高名[hw]} is {H} {u}.' if H else '')), 'has_a_length_of': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'A rectangular {n} has a length of {L} {u} and a width of {W} {u}' + (f', and a {高名[hw]} of {H} {u}.' if H else '.')), 'measures_by': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'A rectangular {n} measures {L} {u} by {W} {u}' + (f' by {H} {u}.' if H else '.')), 'dimensions_are': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'The dimensions of a rectangular {n} are {L} {u} by {W} {u}' + (f' by {H} {u}.' if H else '.')), 'in_length_in_width': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'A rectangular {n} is {L} {u} in length and {W} {u} in width' + (f', and {H} {u} in {高名[hw]}.' if H else '.')), '混合_Its_height': ({3}, '長', lambda n, u, L, W, H, hw: f'A rectangular {n} is {L} {u} long and {W} {u} wide. Its {高名[hw]} is {H} {u}.'), '混合_long_then_wide': ({2, 3}, '長', lambda n, u, L, W, H, hw: f'A rectangular {n} is {L} {u} long. Its width is {W} {u}' + (f', and it is {H} {u} {hw}.' if H else '.')), 'square_side': ({2}, '方', lambda n, u, L, W, H, hw: f'A square {n} has a side of {L} {u}.'), 'square_each_side': ({2}, '方', lambda n, u, L, W, H, hw: f'Each side of a square {n} is {L} {u} long.'), 'cube_side': ({3}, '方', lambda n, u, L, W, H, hw: f'A cube-shaped {n} has sides of {L} {u}.')}
問法們 = {'單_area_its': lambda n: (['area'], 'What is its area?'), '單_area_of': lambda n: (['area'], f'What is the area of the {n}?'), '單_perimeter_of': lambda n: (['perimeter'], f'What is the perimeter of the {n}?'), '單_volume_its': lambda n: (['volume'], 'What is its volume?'), '單_volume_of': lambda n: (['volume'], f'What is the volume of the {n}?'), '兩問_and': lambda n: (['area', 'perimeter'], 'What are its area and perimeter?'), '兩問_and_反': lambda n: (['perimeter', 'area'], f'What are the perimeter and area of the {n}?'), '兩句問': lambda n: (['area', 'perimeter'], 'What is its area? What is its perimeter?')}

def 算(所求, L, W, H):
    return {'area': L * W, 'perimeter': 2 * (L + W), 'volume': L * W * H}[所求]

def main():
    rnd = random.Random(種子)
    名們 = sorted(說法們)
    rnd.shuffle(名們)
    開, 盲 = ([], [])
    for 類 in ('方', '長'):
        組 = [x for x in 名們 if 說法們[x][1] == 類]
        for i, x in enumerate(組):
            (開 if i % 2 == 0 else 盲).append(x)
    題們 = {'開發': [], '說法盲測': []}
    for 半, 說們 in (('開發', 開), ('說法盲測', 盲)):
        for 說 in 說們:
            維集, 類, f = 說法們[說]
            for 問 in 問法們:
                合 = [(n, d, hw) for n, d, hw in 主詞們 if d in 維集 and ('volume' in 問法們[問](n)[0]) == (d == 3)]
                for n, d, hw in rnd.sample(合, min(2, len(合))):
                    求們, 問句 = 問法們[問](n)
                    for _ in range(1):
                        u = rnd.choice(單位們)
                        L = rnd.randint(4, 40)
                        W = L if 類 == '方' else rnd.randint(2, L - 1)
                        H = (L if 類 == '方' else rnd.randint(2, 30)) if d == 3 else None
                        q = f(n, u, L, W, H, hw) + ' ' + 問句
                        答 = [算(x, L, W, H or 0) for x in 求們]
                        題們[半].append({'題號': f'尺寸-{半[:2]}-{len(題們[半]) + 1:03d}', '題': q, '標答': '、'.join(map(str, 答)), '多所求': [str(x) for x in 答] if len(答) > 1 else None, '說法': 說, '問法': 問, '主詞': n})
    for 半, xs in 題們.items():
        with open(os.path.join(夾, 半 + '.jsonl'), 'w', encoding='utf-8', newline='\n') as fo:
            for x in xs:
                fo.write(json.dumps(x, ensure_ascii=False) + '\n')
    with open(os.path.join(夾, '切法.json'), 'w', encoding='utf-8', newline='\n') as fo:
        json.dump({'種子': 種子, '開發說法': 開, '盲測說法數': len(盲), '題數': {k: len(v) for k, v in 題們.items()}}, fo, ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in 題們.items()}, '開發說法', 開)
if __name__ == '__main__':
    main()
