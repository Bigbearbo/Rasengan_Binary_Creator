# -*- coding: utf-8 -*-
import argparse
import collections
import json
import os
import random
import re
import sys
from fractions import Fraction
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import 描述入口
import 每句出事實 as 主線
import 指揮
import 螺旋語
import 題文正規
import 題面改寫
空問 = 'What is the answer?'
讀過 = collections.namedtuple('讀過', '句 因 事實')

def 描述(文: str) -> str:
    return re.sub('\\s+', ' ', ' '.join((s for s in 題文正規.切句(文) if not s.rstrip().endswith('?')))).strip().lower()

def 走一遍(題: str) -> list:
    正題, _, 拒因, 步 = 指揮.把題說完整(題)
    出 = [(名, 描述(文)) for 名, 文 in 步]
    if 拒因:
        return 出 + [('說不準就停', '')]
    正 = 題面改寫.題面正規化(正題)
    return 出 + [('題面正規化', 描述(正)), ('整理成句', 描述(' '.join(主線._句們(正))))]

def _寫成字(簿, f) -> str:
    名 = {號: 字 for 字, 號 in [*簿.人.items(), *簿.物.items()]}

    def 一格(x):
        if isinstance(x, (list, tuple)):
            return '(' + ' '.join(map(一格, x)) + ')'
        if isinstance(x, (int, Fraction)):
            return str(x)
        return re.sub('[^\\W\\d_]+\\d+', lambda m: re.sub('\\d+$', '', m[0]), re.sub('人集合[A-Z]+|物\\d+', lambda m: 名.get(m[0], m[0]), str(x)))
    return ' '.join([f[0], f't{f[2]}', *map(一格, f[3:])])

def 逐句讀(題: str) -> list:
    正題, _, 拒因, _ = 指揮.把題說完整(題)
    句們 = 主線._句們(題面改寫.題面正規化(正題))
    讀 = 主線._讀者()
    讀.子類, 讀.原文, 讀.句們 = (主線._子類表(句們), ' '.join(句們), 句們)
    出 = []
    for i, s in enumerate(句們[:-1]):
        舊事實, 舊數 = (list(讀.簿.事實), dict(讀.簿.量名))
        try:
            因 = str(主線._讀一句(讀, i, s) or '')
        except Exception as ex:
            因 = f'例外：{type(ex).__name__}'
        新 = [_寫成字(讀.簿, f) for f in 讀.簿.事實 if not any((f is x for x in 舊事實))]
        新 += [f"補數 {re.sub('[0-9]+$', '', k)} {v}" for k, v in 讀.簿.量名.items() if v is not None and 舊數.get(k) != v]
        出.append(讀過(s, 因[:80], tuple(新)))
    return 出

def 比(有: list, 無: list) -> list:

    def 鍵(x):
        return re.sub('\\s+', ' ', x.句).strip().lower()
    剩, 出 = (list(無), [])
    for a in 有:
        b = next((x for x in 剩 if 鍵(x) == 鍵(a)), None)
        if b is None:
            出.append(('消失·原本讀得出' if not a.因 else '消失·原本也讀不出', a, None))
            continue
        剩.remove(b)
        if bool(a.因) != bool(b.因):
            出.append(('讀得出→讀不出' if b.因 else '讀不出→讀得出', a, b))
        elif not a.因 and a.事實 != b.事實:
            出.append(('都讀得出但內容不同', a, b))
    return 出 + [('多出來·讀得出' if not b.因 else '多出來·讀不出', None, b) for b in 剩]

def 新入口讀(描述句們: list) -> list:
    用 = 描述入口.讀者們()
    return [bool((交 := 描述入口.讀一句(s, 用))) and 螺旋語.種類(交[0][0]) != '不懂' for s in 描述句們]

def 挑題(題檔: str, 抽: int, 種子: int) -> list:
    題們 = [str(r.get('題目') or r.get('題')) for r in map(json.loads, open(題檔, encoding='utf-8'))]
    題們 = [q for q in 題們 if len(題文正規.切句(q)) > 1 and 題文正規.切句(q)[-1].rstrip().endswith('?') and (' if ' not in 題文正規.切句(q)[-1].lower())]
    return random.Random(種子).sample(題們, 抽) if 抽 and 抽 < len(題們) else 題們

def _幾成(好, 共) -> str:
    return f'{好}/{共}（{好 / 共:.1%}）' if 共 else '0/0'

def 主():
    a = argparse.ArgumentParser()
    a.add_argument('題檔')
    a.add_argument('--抽', type=int, default=0)
    a.add_argument('--種子', type=int, default=7)
    a.add_argument('--列', type=int, default=3)
    a.add_argument('--存', default='', help='逐句對照存成 jsonl')
    a = a.parse_args()
    題們 = 挑題(a.題檔, a.抽, a.種子)
    計, 步計, 例 = (collections.Counter(), collections.Counter(), collections.defaultdict(list))
    組 = collections.defaultdict(collections.Counter)
    型計, 對照 = (collections.Counter(), [])
    有新入口 = bool(描述入口.字表()['讀者們'])
    for q in 題們:
        原句 = 題文正規.切句(q)
        遮 = f"{' '.join(原句[:-1])} {空問}"
        有, 無 = (走一遍(q), 走一遍(遮))
        差 = next((x[0] for x, y in zip(有, 無) if x != y), None)
        if 差:
            步計[差] += 1
            i = [x[0] for x in 有].index(差)
            例[差].append((q, 有[i][1], 無[i][1] if i < len(無) else ''))
        讀們 = {'看得到問句': 逐句讀(q), '看不到問句': 逐句讀(遮)}
        for 名, 們 in 讀們.items():
            for 桶, 前 in ((計, 名 + ' '), (組[min(len(原句), 11)], 名 + ' ')):
                桶[前 + '讀得出'] += sum((not x.因 for x in 們))
                桶[前 + '共'] += len(們)
                桶[前 + '整題'] += not any((x.因 for x in 們))
        組[min(len(原句), 11)]['題'] += 1
        if 有新入口:
            們 = 新入口讀(原句[:-1])
            計['新入口 讀得出'] += sum(們)
            計['新入口 共'] += len(們)
        for 型, x, y in 比(*讀們.values()):
            型計[型] += 1
            對照.append({'型': 型, '哪一步先不同': 差 or '', '題': q, **{f'{名}·{欄}': getattr(z, 欄) if z else None for 名, z in (('看得到', x), ('看不到', y)) for 欄 in 讀過._fields}})
    print(f'{len(題們)} 題（問句帶 if 的不算）')
    for 名 in ('看不到問句', '看得到問句'):
        print(f"  {名}：單句讀懂 {_幾成(計[名 + ' 讀得出'], 計[名 + ' 共'])}；整題描述都讀懂 {_幾成(計[名 + ' 整題'], len(題們))}")
    if 有新入口:
        print(f"  新入口（一句一句分開讀）：單句讀懂 {_幾成(計['新入口 讀得出'], 計['新入口 共'])}")
    print('照題目句數分（含問句；看不到問句時）：')
    for n in sorted(組):
        c = 組[n]
        print(f"  {('11 句以上' if n == 11 else f'{n} 句')}  {c['題']} 題  單句讀懂 {_幾成(c['看不到問句 讀得出'], c['看不到問句 共'])}  整題都讀懂 {_幾成(c['看不到問句 整題'], c['題'])}")
    print('逐句對照（看得到問句 → 看不到問句）：' + ('、'.join((f'{k} {v}' for k, v in 型計.most_common())) or '全部一樣'))
    if a.存:
        with open(a.存, 'w', encoding='utf-8', newline='\n') as f:
            f.writelines((json.dumps(r, ensure_ascii=False) + '\n' for r in sorted(對照, key=lambda r: r['型'])))
        print(f'  {len(對照)} 句存在 {a.存}')
    print(f'描述句因為問句不同而改得不一樣：{sum(步計.values())} 題，第一個不一樣的那一步：')
    for 名, n in 步計.most_common():
        print(f'  {名} {n}')
        for q, 有, 無 in 例[名][:a.列]:
            同 = os.path.commonprefix([有, 無])
            print(f'      題：{q[-150:]}\n      看了問句：…{有[max(len(同) - 20, 0):][:130]}\n      沒看問句：…{無[max(len(同) - 20, 0):][:130]}')
if __name__ == '__main__':
    主()
