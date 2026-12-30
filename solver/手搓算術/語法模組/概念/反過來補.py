# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
_是數 = re.compile('\\d+(?:\\.\\d+)?(?:/\\d+)?')
最多幾筆 = 8

def _格(行: str) -> list:
    return 行[1:-1].split(' ')

def _哪格(行: str) -> int:
    格, 深, 出 = (_格(行), 0, 0)
    for i, g in enumerate(格):
        if i > 2 and 深 == 0 and (g == 'x' or _是數.fullmatch(g)):
            出 = i
        深 += g.count('(') - g.count(')')
    return 出

def _換值(行: str, 值) -> str:
    格 = _格(行)
    格[_哪格(行)] = str(值)
    return f"({' '.join(格)})"

def _是事實(x: str) -> bool:
    return x.startswith('(') and (not x.startswith('(源'))

def _講到誰(行: str, 填: dict) -> set:
    出 = set()
    for g in re.findall('[^\\s().@+]+', ' '.join(_格(行)[3:])):
        出 |= {x for x in 填.get(g, g).split('+') if re.fullmatch('[\\u4e00-\\u9fff]+[A-Z]+', x)}
    return 出

def _問它(筆: str, 行們: list, 問行們: list, 那格: str, 值, 改=()) -> tuple:
    全 = [*行們, *問行們]
    句 = 1 + max((int(m) for x in 全 for m in re.findall('^\\(\\S+ S(\\d+)', x)))
    刻 = 1 + max((int(m) for x in 全 for m in re.findall('^\\(\\S+ S\\S+ t(\\d+) ', x)))
    種, 號, 時, *_ = _格(筆)
    描 = [dict(改).get(x, x) for x in 行們 if x != 筆 and (not x.startswith(f'(源 {號} '))] + [_換值(x, 值) if x == 那格 else x for x in 問行們 if 語.種類(x) != '問法']
    問 = [語.行('問法', '', '')]
    問 += [語.改(x, **{next(iter(語.拆(x)[1])): str(句)}) for x in 行們 if 語.種類(x) == '句' and next(iter(語.拆(x)[1].values())) == 號[1:].split('.')[0]]
    問 += [_換值(筆, 'x').replace(f'({種} {號} {時} ', f'({種} S{句}.1 t{刻} ', 1)]
    問 += [re.sub(' 句\\d+ ', f' 句{句} ', x.replace(f'(源 {號} ', f'(源 S{句}.1 ', 1), count=1) for x in 行們 if x.startswith(f'(源 {號} ')]
    return (描, 問)

def 補(題: str, 果: dict, 查, 還缺: list | None=None, 小問=False) -> dict | None:
    from 事實種類 import 拿, 缺一格
    行們, 問行們 = (果['行們'], 果['問行們'])
    那格們 = [x for x in 問行們 if _是事實(x)]
    if len(那格們) != 1 or not (哪 := _哪格(那格們[0])) or _格(那格們[0])[哪] != 'x' or any((語.種類(x) in ('不懂', '未定') for x in [*行們, *問行們])):
        return None
    那格, 有數的 = (那格們[0], [x for x in 行們 if _是事實(x) and _哪格(x)])
    if any(('第一次' in x for x in 問行們 if 語.種類(x) == '問法')) and _格(那格)[0] != '量' and all((x in 有數的 for x in 行們 if _是事實(x) and _格(x)[0] == _格(那格)[0] and (_格(x)[5:6] == _格(那格)[5:6]))):
        return None
    if not 有數的 or len(有數的) > 最多幾筆:
        return None
    if len(有數的) == 1 and '(性質' in 有數的[0] and ('(性質' in 那格) and (_格(那格)[0] == _格(有數的[0])[0]) and (有數的[0].partition('(性質')[2] != 那格.partition('(性質')[2]):
        return None
    if _格(那格)[0] == '做量' and (not any((_是事實(x) and _格(那格)[5] in x for x in 行們))):
        import 文法部件
        if not {*文法部件.型別(_格(那格)[5])} & {'度量', '時間', '錢'}:
            return None

    def 算(筆, 值, 改=()):
        原字 = next((m[1] for x in 行們 if x.startswith(f'(源 {_格(筆)[1]} ') and (m := re.search('\\(文 值@\\d+ "([^"]+)"\\)', x))), _格(筆)[_哪格(筆)])
        try:
            r = 查(*_問它(筆, 行們, 問行們, 那格, 值, 改), re.sub(f'(?<![\\w.]){re.escape(原字)}(?![\\w.]*\\d)', 'some', 題, count=1))
            if 還缺 is not None and isinstance(r['因'], 缺一格) and (not 拿(_格(筆)[0]).一個配幾個):
                還缺.append(r['因'])
            return (F(str(r['答'])) if r['判'] == '答' else None, r)
        except Exception:
            return (None, {})
    from 事實_做量 import 換成
    有單位 = lambda x: any((g.isascii() and g.isalpha() and 換成(g) for g in _格(x)[3:]))
    全部有數的 = 有數的
    有數的 = [x for x in 有數的 if 拿(_格(x)[0]).倒著補 and (not 有單位(x) or 有單位(那格))]
    成, 填 = ({}, {d['空'] if '空' in d else next(iter(d.values())): list(d.values())[1] for d in 語.取欄([*行們, *問行們], '填')})
    for i, 筆 in enumerate(有數的):
        後面的 = 行們[行們.index(筆) + 1:]
        刻 = lambda x: int(_格(x)[2][1:]) if re.fullmatch('t\\d+', _格(x)[2]) else -1
        if 拿(_格(筆)[0]).說有多少 and any((_是事實(x) and 拿(_格(x)[0]).搬東西 and (刻(x) > 刻(筆) >= 0) for x in 行們[:行們.index(筆)])):
            continue
        if 拿(_格(筆)[0]).說有多少 and any((_是事實(x) and (拿(_格(x)[0]).搬東西 or (拿(_格(x)[0]).說有多少 and _格(x)[4] == _格(筆)[4])) for x in 後面的)):
            continue
        if _講到誰(筆, 填) - {o for x in [*行們, *問行們] if _是事實(x) and x != 筆 for o in _講到誰(x, 填)}:
            continue
        三 = []
        for v in (1, 2, 3):
            三.append(算(筆, v)[0])
            if 三[-1] is None:
                break
        if None in 三 or 三[1] == 三[0] or 三[2] - 三[1] != 三[1] - 三[0]:
            continue
        說的 = F(_格(筆)[_哪格(筆)])
        值 = 1 + (說的 - 三[0]) / (三[1] - 三[0])
        回, r = 算(筆, 值) if 值 > 0 else (None, {})
        if 回 != 說的:
            continue
        沒動 = [x for x in 全部有數的 if x != 筆 and 算(筆, 值, {x: _換值(x, v / 2 if 0 < (v := F(_格(x)[_哪格(x)])) < 1 else v + 1)}.items())[0] == 說的]
        if 小問 or not 沒動:
            成[筆] = (值, 三, r)
    if len({v[0] for v in 成.values()}) != 1:
        return None
    筆, (值, 三, r) = next(iter(成.items()))
    物 = next((x for x in 果['問行們'] if 語.種類(x) == '句'), '')
    import 文法部件
    if 值.denominator != 1 and any(('容器' in 文法部件.型別(w) for w in re.findall('[=＝]單位[=＝]([a-z]+)(?![a-z ])', 物))):
        return None
    if 值.denominator != 1 and '＝錢＝' not in 物 and ('=錢=' not in 物) and ('=度量=' not in 物) and ('=單位=' not in 物):
        return None
    話 = f"假設那格是 1、2、3，{筆} 會變成 {'、'.join(map(str, 三))}；題目說 {_格(筆)[_哪格(筆)]}"
    return {'判': '答', '答': str(值), '因': '', '選': [*果.get('選', []), 語.行('選', '反過來補', str(值), 話, '讀者指揮')], '表': r.get('表', '')}
