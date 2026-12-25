# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
根 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, 根)
os.environ.setdefault('詞類帳寫', '0')

def 講的話(題: str) -> tuple:
    import 描述入口
    try:
        r = 描述入口.解(題)
    except Exception as e:
        return ((), f'當掉 {type(e).__name__}')
    行們 = r['行們']
    填 = {m[1]: m[2] for x in 行們 if (m := re.match('填｜(空\\d+)｜([^｜]+)｜', x))}
    做什麼 = {m[1]: m[2] for x in 行們 if (m := re.match('\\(源 (S\\S+) \\S+ \\S+ ([一-龥]+) ', x))}
    出 = []
    for x in 行們:
        if not (m := re.match('\\((\\S+) (S\\S+) (.*)\\)$', x)) or m[1] == '源':
            continue
        字 = m[3].split()
        if m[1].startswith('做') and m[2] in 做什麼 and (len(字) > 2):
            字[2] = 做什麼[m[2]]
        出.append(' '.join([m[1], *(填.get(w, w) for w in 字 if not re.fullmatch('t\\d+', w))]))
    return (tuple(sorted(出)), r['答'] if r['判'] == '答' else f"不答：{str(r['因'])[:50]}")

def _換回(話: tuple, 數: list) -> tuple:
    表 = {str(n): f'數{i}' for i, n in enumerate(數)}
    return tuple(sorted((' '.join((表.get(w, w) for w in x.split())) for x in 話)))

def 量一組(組: dict) -> dict:
    行們 = []
    for 樣 in 組['說法']:
        for i, 數 in enumerate(組['數']):
            話, 答 = 講的話(樣.format(*數))
            行們.append((樣.format(*數), i, _換回(話, 數), 答))
    有 = collections.Counter((話 for _, _, 話, _ in 行們 if 話))
    標準 = 有.most_common(1)[0][0] if 有 else ()
    return {'行們': 行們, '標準': 標準, '穩': sum((話 == 標準 != () for _, _, 話, _ in 行們)), '不懂': sum((not 話 for _, _, 話, _ in 行們)), '全': len(行們)}

def main(a: list) -> None:
    組們 = json.load(open(os.path.join(根, '工具', '說話穩不穩.json'), encoding='utf-8'))
    只 = a[a.index('--組') + 1] if '--組' in a else None
    總 = collections.Counter()
    for 名, 組 in 組們.items():
        if 名.startswith('_') or (只 and 只 != 名):
            continue
        果 = 量一組(組)
        總.update(穩=果['穩'], 全=果['全'], 不懂=果['不懂'])
        print(f"{('穩' if 果['穩'] == 果['全'] else '不穩')}｜{名}｜一樣 {果['穩']}／{果['全']}｜不同 {果['全'] - 果['穩'] - 果['不懂']}｜沒寫出來 {果['不懂']}｜標準 {'；'.join(果['標準'])[:150]}")
        for 題, _, 話, 答 in 果['行們']:
            if 話 != 果['標準'] or 只:
                print(f"    {('＝' if 話 == 果['標準'] else '✗')} {題[:150]} → {'；'.join(話)[:170] or 答}")
    print(f"合計：{總['全']} 句，說一樣的話 {總['穩']}，說不一樣 {總['全'] - 總['穩'] - 總['不懂']}，沒寫出來 {總['不懂']}")
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1:])
