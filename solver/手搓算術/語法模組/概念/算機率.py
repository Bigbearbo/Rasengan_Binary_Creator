# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 數詞
import 螺旋語 as 語
from . import 字條, 抽中
_機率字 = '|'.join(抽中.字表['機率'])

def 讀(句: str, 底: list) -> list:
    問 = 句.endswith('?')
    if re.search('\\b(?:more|less|not(?: all)? equally|unequally) likely\\b', 句) and (not 問):
        from 事實種類 import 題目沒說
        return [語.行('不懂', '算機率', 題目沒說('不是每個一樣容易抽到，各有多容易沒說'), '')]
    if 問 and (not re.search(f"\\b(?:{_機率字}|{'|'.join(抽中.字表['結果'])})s?\\b", 句, re.I)):
        return []
    行們 = 抽中.讀(底)
    if 行們 and (not 問) and re.search("\\b(?:not|never|without)\\b|n't\\b", 句):
        return [語.行('不懂', '算機率', '抽的那句說了不是', '')]
    return 行們

def 補(行們: list, 回條們=()) -> list:
    夾 = 字條.夾('機率', 回條們)
    求, 抽, 骰 = (語.取欄(行們, '求機率')[0], 語.取欄(行們, '抽'), 語.取欄(行們, '骰'))

    def 好(中, 總) -> list:
        return [語.行('補好', '求機率', _寫(中, 總, 求), f"{('1－' if 求['是'] == '不是' else '')}{中}÷{總}", '機率')]
    try:
        if len(抽) + len(骰) > 1:
            raise ValueError('抽了不只一次')
        if 求['名'] == '點':
            if len(骰) != 1:
                raise ValueError('骰子幾面沒說')
            n = int(骰[0]['面'])
            return 好(sum((_合(k, 求['樣']) for k in range(1, n + 1))), n)
        if 骰:
            raise ValueError('擲骰子，問的卻不是點數')
        抽的 = 抽[0]['名'] if 抽 else ''
        if 夾.問(抽的, '有沒有好幾個容器')[0] == '有':
            raise ValueError('不只一個袋子，不知道從哪個抽')
        if 夾.問('', '有沒有比大小')[0] == '有':
            raise ValueError('說了哪個比較大、比較多，機會不一定照個數')
        名, 多 = _一批(夾.問(抽的, '數了哪些東西')[0] or '', 抽的, 求['名'])
        return 好(*_數(求, 名, 多, 夾))
    except ValueError as e:
        return [語.行('不懂', '算機率', str(e), '')]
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

def _一批(數了: str, 抽的: str, 問的: str) -> tuple:
    數的 = dict((x.split('=', 1) for x in 數了.split('、') if x))
    for 名 in (抽的, 問的):
        if 名 and 名 in 數的:
            if len(數的) > 1:
                raise ValueError(f"還數了別的東西：{'、'.join(sorted(set(數的) - {名}))}")
            return (名, 數的[名] or _多個(名))
    if not 抽的 and len(數的) == 1 and all(數的.values()):
        return next(iter(數的.items()))
    raise ValueError('抽的是哪一種東西，沒讀到')

def _數(求, 名: str, 多: str, 夾) -> tuple:
    樣們 = 求['樣'].split()
    if 求['名'] and 求['名'] not in (名, 求['樣']) and (not (len(樣們) == 1 and 求['樣'] == 求['名'])):
        raise ValueError(f"問的是 {求['名']}，抽的是 {名}")
    是種 = 求['樣'] == 求['名']
    這種 = {w: [f'How many {w} {多} are there?', f'How many {多} are {(_多個(w) if 是種 else w)}?', *([f'How many {多} are {w} {多}?'] if 求['名'] == 名 else []), *([f'How many {_多個(w)} are there?'] if len(樣們) == 1 and 求['名'] in ('', w) else [])] for w in 樣們}
    w = _多個(樣們[0]) if 是種 else 樣們[0]
    全部, 不是的 = (f'How many {多} are there?', [f'How many {多} are not {w}?', *([f'How many {多} are not {w} {多}?'] if 求['名'] == 名 else [])] if len(樣們) == 1 else [])
    夾.先問([*(y for 們 in 這種.values() for y in 們), 全部, *不是的], '有幾個')

    def 問(話們) -> set:
        return {v for x in 話們 if (v := 夾.幾個(x)) is not None}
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
