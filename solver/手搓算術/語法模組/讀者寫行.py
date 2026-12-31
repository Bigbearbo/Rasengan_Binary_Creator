# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from collections import namedtuple
import 數詞
import 螺旋語 as 語
數字 = namedtuple('數字', '位 字 值')
名字 = namedtuple('名字', '位 字')
_字快 = None

def 字表() -> dict:
    global _字快
    if _字快 is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '描述入口.json'), encoding='utf-8') as f:
            _字快 = json.load(f)
    return _字快

def 數們(句: str) -> list:
    import 接基本行
    if 接基本行.是中文(句):
        return sorted({數字(int(d['位']), d['原字'], d['值'] if re.fullmatch('[\\d./]+|x', d['值']) else None) for d in 語.取欄(接基本行.基本行(str(句)), '數') if d['位'] != '' and (not 接基本行.只說一個(d))})
    import 數
    from fractions import Fraction
    from 基本 import 換寫
    出 = [幾枚(句, n) or 數字(n.起, 句[n.起:n.迄], str(n.值)) for n in 數.吃數(句)]
    for 起, 迄, 換 in (*換寫.又一半(句), *換寫.幾個半單位(句), *換寫.說是幾個(句)):
        出 = [d for d in 出 if not 起 <= d.位 < 迄] + [數字(起, 句[起:迄], str(Fraction(換[0][0].split()[0])))]
    組們 = {}
    if 數詞.單位的字(句):
        行 = 語.取欄(接基本行.基本行(str(句)), '數')
        組們 = {int(d['位']): d for d in 行 if d['位'] and 數詞.單位的字(d['原字']) and re.fullmatch('x|[\\d./]+', d['值'])}
        每組 = {int(d['位']) - 2 for d in 行 if d['位'] and 數詞.單位的字(d['原字']) and (' ' not in d['原字'])}
        出 = [數字(d.位, 組們[d.位]['原字'], 組們[d.位]['值']) if d.位 in 組們 else d for d in 出 if d.位 not in 每組]
    蓋 = [(d.位, d.位 + len(d.字)) for d in 出]
    for m in re.finditer('\\bx\\b|(?i:\\b(?:' + '|'.join(字表()['不定數']) + ')\\b)', 句):
        if re.fullmatch('(?i:in all)[ ?.,!]*', 句[max(0, m.start() - 3):]):
            continue
        if re.match('(?i)each other\\b', 句[m.start():]):
            continue
        if not any((a <= m.start() < b for a, b in 蓋)):
            出.append(數字(m.start(), 組們[m.start()]['原字'] if m.start() in 組們 else m[0], 'x' if m[0] == 'x' else None))
    出 += [數字(m.start(), m[0], '0') for m in re.finditer('\\b[Nn]o(?= (?!more\\b|longer\\b)[a-z]+s\\b)', 句)]
    if any((n.字.lower() == 'another' for n in 出)):
        一個 = {d['位'] for d in 語.取欄(接基本行.基本行(str(句)), '數') if d['值'] == '1' and d['原字'].lower() == 'another'}
        出 = [n._replace(值='1') if str(n.位) in 一個 else n for n in 出]
    return sorted(出)

def 幾枚(句: str, n):
    字, 後 = (句[n.起:n.迄], 句[n.迄:])
    if n.種類 != '分數詞' or not re.match('[.,?!]| (?:and|or|to|from|in|on|at|for|with|while|now|left|each|altogether)\\b', 後):
        return None
    if (m := re.fullmatch('(?i)(.+)[ -]quarters|(1) quarter', 字)):
        return 數字(n.起, m[1] or m[2], str(n.值 * 4))
    from 英文讀解_七六錢幣 import _面額表
    if 字.lower() == 'a quarter' and {*re.findall('[a-z]+', 句.lower())} & {*_面額表()} - {'quarter'}:
        return 數字(n.起, 字[0], '1')
    return None

def 少(d: 數字) -> 數字:
    return d._replace(值='-' + d.值)

class 一句:

    def __init__(self, 句: str, 誰: str):
        self.句, self.誰, self.數, self.行們 = (句, 誰, 數們(句), [])
        self._件 = 0
        self._空們 = {}

    def 名(self, 起: int, 迄: int) -> 名字:
        return 名字(起, self.句[起:迄])

    def 空(self, 缺: str, 位: int | None=None, 字: str='') -> str:
        代 = f'空{len(self._空們) + 1}'
        self._空們[代] = 名字(位, 字) if 字 else None
        self.行們.append(語.行('空', 代, 缺, f'{字}@{位}' if 字 else '', self.誰))
        return 代

    def 寫(self, 種: str, *格們, 角色: str, 時: str='沒說', 性質='', 依: tuple=()) -> int:
        self._件 += 1
        文, 參 = ([], 語.版本表()['詞'][種]['參'])

        def 一格(標, x):
            if isinstance(x, (list, tuple)) and (not isinstance(x, (數字, 名字))):
                return '(' + ' '.join([標, *('(' + ' '.join((一格(標, z) for z in y)) + ')' for y in x)]) + ')'
            原 = self._空們.get(x) if isinstance(x, str) else x
            if 原:
                文.append(f'(文 {標}@{原.位} "{原.字}")')
            return f'"{x.字}"' if isinstance(x, 名字) else str(x.值) if isinstance(x, 數字) else str(x)
        寫 = [一格(標, x) for 標, x in zip(參, 格們, strict=True)]
        文 += [f'(文 依@{原.位} "{原.字}")' for x in 依 if (原 := (self._空們.get(x) if isinstance(x, str) else x))]
        尾 = [f'(性質 {性質})'] if isinstance(性質, str) and 性質 else [f'(性質 {k} {一格(k, v)})' for k, v in dict(性質 or {}).items()]
        文 = list(dict.fromkeys(文))
        位 = next((i for i, x in enumerate(self.行們) if 語.種類(x) in ('空', '用')), len(self.行們))
        self.行們[位:位] = [f"({' '.join([種, str(self._件), 時, *寫, *尾])})", f"(源 {self._件} {self.誰} 本句 {角色} _ {' '.join(文)})"]
        return self._件

    def 用到(self, 說: str, 起: int, 迄: int) -> None:
        字 = self.句[起:迄].strip(' ,')
        if 字 and 起 >= 0:
            起 += len(self.句[起:迄]) - len(self.句[起:迄].lstrip(' ,'))
            self.行們.append(語.行('用', 說, f'{字}@{起}', self.誰))

    def 用到組(self, m, 起: int, 說們: dict, 從: int=0) -> None:
        for 組, 說 in 說們.items():
            if m.groupdict().get(組) and 起 + m.start(組) >= 從:
                self.用到(說, 起 + m.start(組), 起 + m.end(組))

    def 早於(self, 前: int, 後: int) -> None:
        self._件 += 1
        self.行們.append(f'(早於 {self._件} 沒說 {前} {後})')

    def 不懂(self, 詞: str) -> list:
        return [語.行('不懂', self.誰, 詞, self.句)]
