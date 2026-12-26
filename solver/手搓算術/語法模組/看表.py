# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
from functools import lru_cache
import 螺旋語 as 語
import 補空格
import 詞形
from 事實種類 import 拿
from 讀者寫行 import 字表
提 = namedtuple('提', '號 類 字 位 多 稱', defaults=(False, ''))
那裡 = '那裡'

def 拆(行: str, 留引: bool=False) -> list:
    堆 = [[]]
    for w in re.findall('"[^"]*"|[()]|[^()"\\s]+', 行):
        if w == '(':
            堆.append([])
        elif w == ')':
            內 = 堆.pop()
            堆[-1].append(內)
        else:
            堆[-1].append(w if 留引 else w.strip('"'))
    if len(堆) != 1 or len(堆[0]) != 1 or (not isinstance(堆[0][0], list)):
        raise ValueError(f'不是一行積木：{行}')
    return 堆[0][0]

def _積木(行們, 留引=False) -> list:
    return [拆(x, 留引) for x in 行們 if 語.種類(x) == '事實']

def 事實們(行們) -> list:
    return [x for x in _積木(行們) if x[0] != '源']

def _源們(行們) -> dict:
    return {x[1]: x for x in _積木(行們) if x[0] == '源'}

def _文們(源: list) -> list:
    return [(x[1].split('@')[0], int(x[1].split('@')[1]), x[2].strip('"')) for x in 源[5:] if x[0] == '文']

def _換(x, 表: dict):
    return [_換(y, 表) for y in x] if isinstance(x, list) else re.sub('空\\d+', lambda m: 表.get(m[0], m[0]), str(x))

def _有編號(字: str) -> bool:
    return bool(re.fullmatch('[A-Za-z]+ (?:[A-Z]|\\d+)', 字))

def _帳格(f: list) -> list:
    return 拿(f[0]).帳格(f[3:])

class 指揮帳:

    def __init__(self, 行們):
        self.行們, self.提過, self.提到們 = (list(行們), {}, [])
        for d in 語.取欄(self.行們, '句'):
            們 = [提(a, b, c, int(p), bool(多)) for a, b, c, 多, p in (re.fullmatch('(.+?)=(.+?)=(.+?)(·多)?@(\\d+)', x).groups() for x in d['提到'].split('、') if x)]
            們 = [x._replace(稱=next((a.字 for a in 們 if x.字[0].isupper() and a.類 == '人' and (not a.多) and a.字.islower() and (a.位 + len(a.字) + 1 == x.位)), '')) for x in 們]
            self.提到們.insert(0, (int(d['號']), 們))
            for x in 們:
                舊 = self.提過.get(x.號, x)
                self.提過[x.號] = 舊._replace(多=x.多, 稱=x.稱 or 舊.稱, 字=x.字 if x.類 == '人' and x.字[0].isupper() and 舊.字.islower() else 舊.字)
        self.事實 = 事實們(self.行們)
        self.填 = {d['代號']: d['填了'] for d in 語.取欄(self.行們, '填')}
        self.未定 = {d['代號']: d['候選'].split() for d in 語.取欄(self.行們, '未定')}
        if any((那裡 in x for x in [self.填.values(), *self.未定.values()])):
            self.提過[那裡] = 提(那裡, '地方', 'there', -1)
        self.問法 = {w for d in 語.取欄(self.行們, '問法') for w in d['字'].split()}
        self.t = max((int(f[2][1:]) for f in self.事實), default=0)

    @property
    def 句號(self) -> int:
        return self.提到們[0][0] if self.提到們 else -1

    def 說過好幾個(self) -> dict:
        群 = {x.號 for _, 們 in self.提到們 for x in 們 if x.多}
        return {h: x._replace(多=x.多 or h in 群) for h, x in self.提過.items()}

    def 可能是(self, 格: str) -> list:
        return [self.填[格]] if 格 in self.填 else self.未定.get(格, [格])

    def 有的(self, 人: str, 除了: str) -> list:
        人們 = set(self.可能是(人))
        return [(o, f[1]) for f in self.事實 if f[1] != 除了 for 主, 物 in _帳格(f) if 人們 & set(self.可能是(主)) for o in self.可能是(物) if o in self.提過]

def _比較早(甲: str, 乙: str) -> bool:
    return any((甲 in 排 and 乙 in 排 and (排.index(甲) < 排.index(乙)) for 排 in (*字表()['先後的日子'], 字表()['先後的月份'])))

def _大類(字: str, 原: str, 主位: bool, 專名: bool) -> str:
    import 骨架
    if 字.split()[-1] in 補空格.配類表()['字補']:
        return '物品'
    import 文法部件
    if not 專名 and (補 := 文法部件._平常是(字.split()[-1])) not in ('', '不明', '一群人'):
        import 接基本行
        return 接基本行.登記()['型別對大類'][補]
    類 = 骨架.名類源(原 if 專名 else 字, '主' if 主位 else '受')[0]
    if 類 == '物品' and _是容器(字.split()[-1]):
        return '容器'
    類 = {'受體': '未定' if 專名 else '物品', '主體': '未定'}.get(類, 類)
    if 類 == '未定' and (not 專名):
        if 字.split()[-1] in _親友() or 文法部件.型別(字.split()[-1])[:1] == ('人',):
            return '人'
    return 類

@lru_cache(1)
def _親友() -> frozenset:
    import json
    from pathlib import Path
    return frozenset(json.loads((Path(__file__).resolve().parent / '文法還原.json').read_text(encoding='utf-8'))['親友'])

def _是容器(字: str) -> bool:
    from 詞網帳 import wn
    義 = wn.synsets(字, 'n')
    return bool(義) and any((x.name() == 'container.n.01' for p in 義[0].hypernym_paths() for x in p))

@lru_cache(None)
def _挑哪一段(字: str) -> bool:
    from 基本.查 import 字的用處
    from 詞網帳 import wn
    return 字 == 'this' or '接著那段' in 字的用處(字) or any((t.name() == 'ordinal.a.02' for x in wn.synsets(字, 'a') for t in x.similar_tos()))

@lru_cache(None)
def _是一場(字: str) -> bool:
    from 詞網帳 import wn
    往上 = [{h.name() for p in s.hypernym_paths() for h in p} for s in wn.synsets(字, 'n')[:6]]
    return bool(往上) and ('event.n.01' in 往上[0] or any((x & {'contest.n.01', 'game.n.01', 'part.n.09'} for x in 往上)))

def _日字(x) -> set:
    字 = x.字.lower().split()
    if x.類 == '人':
        return set()
    if (日 := ({*字} & {*字表()['哪天的字']})):
        return 日
    if not x.多 and len(字) == 2 and _挑哪一段(字[0]) and (x.類 == '時間' or (x.類 == '物品' and _是一場(字[1]))):
        return {x.字.lower()}
    return set()

class 看來源:

    def __init__(self, 帳, 源們):
        self.帳, self.提過, self.源們 = (帳, 帳.提過, 源們)

    def 叫(self, 號):
        return self.提過[號].字 if 號 in self.提過 else 號

    def 文們(self, f):
        return _文們(self.源們[f[1]])

    def 角色(self, f) -> str:
        return self.源們[f[1]][4]

    def 原形(self, 字: str) -> str:
        return 詞形.動詞原形(字.lower()) or 字.lower()

    def 沒說多少的動作(self) -> set:
        return {self.原形(f[3 + 欄.index('動作')]) for f in self.帳.事實 if 拿(f[0]).不進帳 and '動作' in (欄 := 拿(f[0]).重播欄)}

    def 動詞(self, f) -> str:
        return self.原形(self.角色(f).split('·')[0])

    def 說的時候(self, f) -> str:
        return self.源們[f[1]][5].strip('_')

    def 哪天(self, f) -> set:
        from 基本.查 import 用處的字
        n = int(f[1][1:].split('.')[0])

        def 起(g):
            return min((p for 格, p, _ in self.文們(g) if 格 == '值'), default=0)
        起們 = sorted({起(g) for g in (*self.帳.事實, f) if g[1].startswith(f'S{n}.') and g[1] in self.源們 and (拿(g[0]).是事件 or g[0] == f[0] == '做量')})
        我, 出 = (起(f), set())
        東西們 = next((們 for k, 們 in self.帳.提到們 if k == n), ())
        日位 = sorted((x.位 for x in 東西們 if _日字(x)))
        寫前面 = bool(日位 and 起們) and 日位[0] < 起們[0] and (日位[-1] < 起們[-1]) and (len(日位) > 1)
        for x in 東西們:
            if x.類 == '時間' and (not x.字.isascii()):
                if x.字 not in 用處的字('現在', '一開始') and 我 == next((p for p in 起們 if p >= x.位), 我):
                    出.add(x.字)
            elif (日 := _日字(x)):
                if 寫前面:
                    出 |= 日 if x.位 == max((p for p in 日位 if p < 我), default=-1) else set()
                    continue
                在 = [p for p in 起們 if p <= x.位]
                出 |= 日 if not 在 or 在[-1] == 我 else set()
        return 出
