# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 數詞
import 螺旋語 as 語
from . import 字條, 抽中
from .傳行 import 清憑
_機率字 = '|'.join(抽中.字表['機率'])

def 答(題: str, 回條們=()) -> tuple:
    import 基本
    import 題文正規
    題 = re.sub(f'\\b(?:If|When|Suppose) ([^.?]+?), (what is the (?:{_機率字})\\b)', lambda m: m[1][0].upper() + m[1][1:] + '. ' + m[2][0].upper() + m[2][1:], 題)
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if not 句們 or not re.search(f"\\b(?:{_機率字}|{'|'.join(抽中.字表['結果'])})s?\\b", 句們[-1], re.I):
        return (None, '不歸它', [])
    if any((re.search('\\b(?:more|less|not(?: all)? equally|unequally) likely\\b', x) for x in 句們[:-1])):
        from 事實種類 import 題目沒說
        return (None, 題目沒說('不是每個一樣容易抽到，各有多容易沒說'), [])
    底 = [基本.讀(x) for x in 句們]
    全 = [抽中.讀(x) for x in 底]
    行們 = [語.改(x, 位=' '.join((f'{w}@{k}' for w in 語.拆(x)[1]['位'].split()))) if '位' in 語.拆(x)[1] else x for k, y in enumerate(全, 1) for x in y]
    if (錯 := 語.取(行們, '不懂')):
        return (None, 錯[0], 行們)
    求 = 語.取欄(行們, '求機率')
    if len(求) != 1 or not 語.取(全[-1], '求機率'):
        return (None, '不是剛好一問、放在最後', 行們)
    求 = 求[0]
    if any((re.search("\\b(?:not|never|without)\\b|n't\\b", x) for x, y in zip(句們, 全[:-1]) if y)):
        return (None, '抽的那句說了不是', 行們)
    抽, 骰 = (語.取欄(行們, '抽'), 語.取欄(行們, '骰'))
    if len(抽) + len(骰) > 1:
        return (None, '抽了不只一次', 行們)
    if 求['名'] == '點':
        if len(骰) != 1 or len(句們) != 2:
            return (None, '骰子幾面沒說', 行們)
        n = int(骰[0]['面'])
        中 = [k for k in range(1, n + 1) if _合(k, 求['樣'])]
        行們 += [r for d in 語.取欄(底[0], '疑') for r in 清憑(底[0], d, '算機率')]
        return (_寫(len(中), n, 求), '', 行們)
    if 骰:
        return (None, '擲骰子，問的卻不是點數', 行們)
    if len([d for y in 底[:-1] for d in 語.取欄(y, '詞') if d['型別'] == '容器' and '新的' in [t['怎麼'] for t in 語.取欄(y, '提到') if t['號'] == d['號']] or (d['型別'] == '容器' and d['單複'] == '多')]) > 1:
        return (None, '不只一個袋子，不知道從哪個抽', 行們)
    描 = [(x, y) for x, y, z in zip(句們[:-1], 底, 全) if not z]
    if not 描:
        return (None, '沒說有哪些東西', 行們)
    if any(('比較' in d.values() for _, y in 描 for d in 語.取欄(y, '字'))):
        return (None, '說了哪個比較大、比較多，機會不一定照個數', 行們)
    try:
        名, 多 = _一批(描, 抽[0]['名'] if 抽 else '', 求['名'])
        中, 總 = _數(' '.join((x for x, _ in 描)), 求, 名, 多, 字條.夾('機率', 回條們))
    except ValueError as e:
        return (None, str(e), 行們)
    for k, y in enumerate(底[:-1], 1):
        數們 = [d for d in 語.取欄(y, '數') if d['值'] != 'x']
        if not 全[k - 1] and 數們:
            行們.append(語.行('中', 中, 總, 名, ' '.join((d['值'] for d in 數們)), ' '.join((f"{d['位']}@{k}" for d in 數們))))
    行們 += [r for y in 底[:-1] for d in 語.取欄(y, '疑') for r in 清憑(y, d, '算機率')]
    return (_寫(中, 總, 求), '', 行們)
_樣樣容易 = [(re.compile('(?i),? with (?:each|every|all)(?: [a-z]+){0,3} (?:being )?equally likely(?: to be [a-z]+)?(?=\\.$)'), ''), (re.compile('^(?:Each|Every|Any) ([a-z]+) is equally likely to be ([a-z]+)\\.$'), 'One \\1 is \\2 at random.'), (re.compile('\\bequally likely (?=[a-z]+s\\b)'), 'equal ')]

def 一樣容易(題: str) -> str:
    if 'equally likely' not in 題 or not re.search(f'\\b(?:{_機率字})\\b', 題, re.I):
        return 題
    import 題文正規
    句們 = 題文正規.切句(題)
    for 式, 換 in _樣樣容易:
        句們 = [x if x.endswith('?') else 式.sub(換, x) for x in 句們]
    return ' '.join(句們)

def _合(k: int, 樣: str) -> bool:
    return k % 2 == (樣 == '奇') if 樣 in ('偶', '奇') else k > F(樣[1:]) if 樣[0] == '>' else k < F(樣[1:]) if 樣[0] == '<' else k == F(樣[1:])

def _寫(中, 總, 求) -> str:
    v = F(中, 總)
    v = 1 - v if 求['是'] == '不是' else v
    return str(v * 100 if 求['成'] else v)

def _一批(描, 抽的: str, 問的: str) -> tuple:
    數的 = {}
    for _, y in 描:
        詞 = {d['號']: d for d in 語.取欄(y, '詞')}
        for n in 語.取欄(y, '數'):
            if n['跟'] in 詞 and n['原字'].lower() not in 數詞.冠 and (n['值'] != 'x'):
                d = 詞[n['跟']]
                if d['型別'] == '容器':
                    continue
                數的[d['原形']] = d['原字'].lower() if d['單複'] == '多' else 數的.get(d['原形'], '')
    for 名 in (抽的, 問的):
        if 名 and 數的.get(名):
            if len(數的) > 1:
                raise ValueError(f"還數了別的東西：{'、'.join(sorted(set(數的) - {名}))}")
            return (名, 數的[名])
    if not 抽的 and len(數的) == 1 and all(數的.values()):
        return next(iter(數的.items()))
    raise ValueError('抽的是哪一種東西，沒讀到')

def _數(描: str, 求, 名: str, 多: str, 夾) -> tuple:
    樣們 = 求['樣'].split()
    if 求['名'] and 求['名'] not in (名, 求['樣']) and (not (len(樣們) == 1 and 求['樣'] == 求['名'])):
        raise ValueError(f"問的是 {求['名']}，抽的是 {名}")
    是種 = 求['樣'] == 求['名']
    這種 = {w: [f'How many {w} {多} are there?', f'How many {多} are {(_多個(w) if 是種 else w)}?', *([f'How many {多} are {w} {多}?'] if 求['名'] == 名 else []), *([f'How many {_多個(w)} are there?'] if len(樣們) == 1 and 求['名'] in ('', w) else [])] for w in 樣們}
    w = _多個(樣們[0]) if 是種 else 樣們[0]
    全部, 不是的 = (f'How many {多} are there?', [f'How many {多} are not {w}?', *([f'How many {多} are not {w} {多}?'] if 求['名'] == 名 else [])] if len(樣們) == 1 else [])
    夾.先問([f'{描} {x}' for x in (*(y for 們 in 這種.values() for y in 們), 全部, *不是的)], '有幾個')

    def 問(話們) -> set:
        return {v for x in 話們 if (v := 夾.幾個(f'{描} {x}')) is not None}
    中 = 0
    for w, 話們 in 這種.items():
        if len((v := 問(話們))) != 1:
            raise ValueError(f"{w} 的有幾個，{('數得不一樣' if v else '還數不出來')}")
        中 += v.pop()
    總們 = 問([全部]) | {中 + x for x in 問(不是的)}
    if len(總們) != 1:
        raise ValueError(f"一共幾個 {多}，{('數得不一樣' if 總們 else '還數不出來')}")
    總 = 總們.pop()
    if len(樣們) > 1 and 求['名'] != 求['樣'] and (中 != 總) and (not _不會重疊(樣們)):
        raise ValueError(f"{'、'.join(樣們)} 會不會是同一個，沒說")
    if not 0 <= 中 <= 總 or not 總 or 中.denominator != 1 or (總.denominator != 1):
        raise ValueError('那種比全部還多')
    return (中, 總)

def _不會重疊(樣們: list) -> bool:
    from 常識 import 集合
    return any((all((集合.屬於(w, 類)['值'] == 1 for w in 樣們)) for 類 in 抽中.字表['大小']))

def _多個(w: str) -> str:
    import 詞形通用
    return 詞形通用.生(w, 'n', '複')
