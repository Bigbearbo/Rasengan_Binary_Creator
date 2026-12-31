# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from .行成事實_相似 import 次方, 集
from 事實種類 import 分不清, 題目沒說
_線 = {'寬', '長', '高', '邊', '對應邊', '最長邊', '最短邊', '中間邊', '周長', '底', '半徑', '直徑', '斜邊', '影長'}

def _次(格: str) -> int:
    return 次方.get(格, 1)

def _根(x: F, n: int) -> F:

    def 整(y):
        r = round(y ** (1 / n))
        return next((z for z in (r - 1, r, r + 1) if z >= 0 and z ** n == y), None)
    上, 下 = (整(x.numerator), 整(x.denominator))
    if n == 1:
        return x
    if 上 is None or 下 is None:
        raise 分不清('倍數開不盡，還不會')
    return F(上, 下)

def _換算(字: str):
    import 單位換算
    return 單位換算.單位(單位換算.數後單位(re.sub('^(?:square|cubic)_', '', 字)))

def _量(f):
    單 = _換算(str(f[5]))
    return F(str(f[6])) * (單.factor ** _次(f[4]) if 單 else 1)

def _代號分開(事們, 要, 看) -> tuple:

    def 代(f):
        名 = next((w for 格, _, w in 看.文們(f) if 格 == '主'), '')
        return m[1] if f[0] == '尺寸' and (m := re.search(' ([A-Z]{1,6})$', 名)) else ''
    有 = {}
    for f in [*事們, 要]:
        if 代(f):
            有.setdefault(f[3], set()).add(代(f))
    混 = {號 for 號, 們 in 有.items() if len(們) > 1}
    if not 混:
        return (事們, 要)
    if any((f[0] == '尺寸' and f[3] in 混 and (not 代(f)) for f in [*事們, 要])):
        raise 分不清('是哪一個，名字分不出來')

    def 改(f):
        return [*f[:3], f'{f[3]}·{代(f)}', *f[4:]] if f[0] == '尺寸' and f[3] in 混 else f
    return ([改(f) for f in 事們], 改(要))

class _表:

    def __init__(self, 事們, 要, 看):
        self.看, 事們, 要 = (看, *_代號分開(事們, 要, 看))
        self.要 = 要
        self.似們 = [f for f in 事們 if f[0] == '相似']
        self.尺們 = [f for f in 事們 if f[0] == '尺寸']
        self.圖 = {}
        self.名 = {}
        self.三邊 = {}
        self._分圖()

    def _字(self, 號) -> list:
        冠 = {'a', 'an', 'the', 'this', 'that', 'its', 'similar'}
        格名 = {'相似': ('甲', '乙'), '尺寸': ('主',)}
        名 = next((w for f in (*self.似們, *self.尺們, self.要, *self.看.同問) for 格, x in zip(格名.get(f[0], ()), f[3:]) if x == 號 for g, _, w in self.看.文們(f) if g == 格 and w.lower() not in ('it', 'its', 'they', 'their')), self.看.叫(號) if 號 in self.看.提過 else '')
        return [w if re.fullmatch('[A-Z]{1,6}', w) and i else w.lower() for i, w in enumerate(re.findall('[A-Za-z]+', 名)) if w not in 冠 and (w.lower() not in 冠 or i)]

    def _標(self, 號) -> tuple:
        if 號 in ('另一個', '第1個', '第2個'):
            return (號, '')
        字 = self._字(號)
        字 = 字[:-1] if len(字) > 1 and 字[-1] == 'one' else 字
        小, 大, 後 = (集['小的'], 集['大的'], 集['變了以後'])
        分 = ['小' if w in 小 else '大' if w in 大 else '另一個' if w in 後 else w for w in 字]
        只 = 集['只說哪個']
        頭 = '' if not 字 or 字[-1] in 只 | 後 or 字[-1].isupper() else 字[-1]
        if len(分) == 1 and self._是節(號):
            return ('節' + 字[0].upper(), '')
        return (' '.join(分[:-1] if 頭 else 分[-1:] if 字 and 字[-1].isupper() else 分), 頭)

    def _是節(self, 號) -> bool:
        return any((格 == '主' and re.fullmatch('[A-Z]{2}', w) and (f[3] == 號) for f in (*self.尺們, self.要) for 格, _, w in self.看.文們(f)))

    def _分圖(self):
        號們 = list(dict.fromkeys((x for f in (*self.似們, *self.尺們, self.要, *self.看.同問) for x in (f[3:5] if f[0] == '相似' else f[3:4] if f[0] == '尺寸' else ()) if x in self.看.提過 or '·' in str(x) or x in ('另一個', '第1個', '第2個'))))
        標們 = {x: self._標(x) for x in 號們}
        for x in 號們:
            if 標們[x][0].startswith('節'):
                continue
            同 = self.名.get(前[0]) if 標們[x][0] == 'original' and (前 := [f[3] for f in self.似們 if f[4] == '另一個' and f[3] in self.名]) else None
            同 = 同 or next((y for y in self.圖 if {標們[x][0], 標們[y][0]} in ({'', 'first'}, {'', 'original'}) and 標們[y][1] == 標們[x][1]), None)
            同 = 同 or next((y for y in self.圖 if 標們[y][0] == 標們[x][0] and (標們[y][1] == 標們[x][1] or not 標們[x][1] or (not 標們[y][1]))), None)
            self.圖.setdefault(同 or x, {})
            self.名[x] = 同 or x
        self.標 = {y: 標們[y] for y in self.圖}
        self._成對()
        for x in 號們:
            if 標們[x][0].startswith('節'):
                點 = 標們[x][0][1:]
                在 = [(y, frozenset((self.標[y][0].index(c) for c in 點))) for y in (self.甲, self.乙) if set(點) <= set(self.標[y][0])]
                if len(在) != 1:
                    raise 分不清(f'{點} 是哪個圖形的邊')
                self.名[x] = 在[0]
        self._填()

    def _成對(self):
        影 = [y for y, 標 in self.標.items() if any((f[0] == '尺寸' and f[4] == '影長' and (self.名.get(f[3]) == y) for f in (*self.尺們, self.要)))] if not self.似們 else []
        if 影:
            全 = [y for y in self.圖 if {'高', '影長'} <= {f[4] for f in self.尺們 if self.名.get(f[3]) == y}]
            問 = self.名.get(self.要[3])
            if len(全) != 1 or 問 is None or 問 == 全[0]:
                raise 分不清(題目沒說('哪一個的高和影子都說了，不只一個或沒有'))
            self.甲, self.乙, self.照大小 = (全[0], 問, False)
            return
        指名 = [(self.名[f[3]], self.名[f[4]]) for f in self.似們 if f[3] in self.名 and f[4] in self.名 and ('兩個' not in f[3:5])]
        真 = [y for y in self.圖 if y not in ('第1個', '第2個')]
        if 指名:
            if len({frozenset(x) for x in 指名}) != 1 or 指名[0][0] == 指名[0][1]:
                raise 分不清('相似的不只兩個圖形')
            self.甲, self.乙 = 指名[0]
            多 = [y for y in self.圖 if y not in (self.甲, self.乙)]
            大小 = self._乙比較大() if self.乙 == '另一個' else None
            for y in 多 if self.乙 == '另一個' else ():
                標 = self.標[y][0]
                是 = (self.乙 if (標 == '大') == 大小 else self.甲) if 標 in ('大', '小') and 大小 is not None else self.乙 if len(多) == 1 and 標 else None
                if 是:
                    self.圖.pop(y)
                    self.名 = {x: 是 if z == y else z for x, z in self.名.items()}
        else:
            只有名 = [y for y in 真 if self.標[y][0]]
            真 = 只有名 if len(只有名) >= 1 else 真
            if len(真) > 2:
                raise 分不清('相似的不只兩個圖形')
            次序 = {'小': 0, 'first': 0, 'original': 0, '大': 1, 'second': 1, '另一個': 1}
            標 = [self.標[y][0] for y in 真]
            if len(真) == 2 and 標[0] != 標[1]:
                鍵 = [次序.get(x, None) for x in 標]
                if None not in 鍵 and 鍵[0] != 鍵[1]:
                    真 = [y for _, y in sorted(zip(鍵, 真))]
                elif None in 鍵 and all((len(x) == 1 for x in 標)):
                    真 = [y for _, y in sorted(zip(標, 真))]
            elif len(真) == 1:
                k = 次序.get(標[0], 0)
                真 = [*真, '沒說的'] if k == 0 else ['沒說的', *真]
                self.圖.setdefault('沒說的', {})
                self.標['沒說的'] = ('大' if 標[0] == '小' else '小' if 標[0] == '大' else '', '')
            else:
                if 真 or (not {'第1個', '第2個'} & {*self.圖} and (not any((f[3] == '兩個' and f[5] != '形' for f in self.似們)))):
                    raise 分不清('相似的是哪兩個圖形')
                真 = ['第1個', '第2個']
                for y in 真:
                    self.圖.setdefault(y, {})
                    self.標.setdefault(y, (y, ''))
            self.甲, self.乙 = 真
        self.照大小 = {self.標[self.甲][0], self.標[self.乙][0]} == {'小', '大'}

    def _乙比較大(self):
        for f in self.似們:
            if f[5] != '形' and 'x' not in map(str, f[6:8]):
                return F(str(f[7])) > F(str(f[6]))
        量 = {(self.名.get(f[3]), f[4]): _量(f) for f in self.尺們 if str(f[6]) != 'x'}
        return next((v > 量[self.甲, 格] for (y, 格), v in 量.items() if y == self.乙 and (self.甲, 格) in 量), None)

    def _填(self):
        換, 對 = ({}, {})
        for f in [*self.尺們, *self.看.同問]:
            if f[0] == '尺寸' and self.看.角色(f) == '對應':
                對.setdefault(f[1].split('.')[0], []).append(f)
        self.對們 = [兩 for 兩 in 對.values() if len(兩) == 2]
        self.尺們 = [f for f in self.尺們 if self.看.角色(f) != '對應']
        for f in self.尺們:
            if str(f[6]) == 'x':
                continue
            if f[3] in ('第1個', '第2個'):
                換.setdefault((f[4], f[1].split('.')[0]), {})[f[3]] = f
                continue
            在 = self.名.get(f[3])
            if isinstance(在, tuple):
                self.圖[在[0]][在[1]] = f
                continue
            if f[4] == '邊' and [g[3:5] for g in self.尺們].count([f[3], '邊']) >= 3:
                self.三邊.setdefault(在, []).append(f)
                continue
            if 在 in self.圖:
                格 = '對應邊' if f[4] == '邊' else f[4]
                if 格 in self.圖[在] and _量(self.圖[在][格]) != _量(f):
                    raise 分不清('同一個圖形的同一格說了兩個數')
                self.圖[在][格] = f
        for (格, _), 兩 in 換.items():
            if len(兩) != 2:
                continue
            兩 = [兩['第1個'], 兩['第2個']]
            if self.照大小 and _量(兩[0]) > _量(兩[1]):
                兩 = 兩[::-1]
            for y, f in zip((self.甲, self.乙), 兩):
                self.圖[y].setdefault('對應邊' if 格 == '邊' else 格, f)
        for y, 們 in self.三邊.items():
            if y in self.圖:
                排 = sorted(們, key=_量)
                self.圖[y].update({'最短邊': 排[0], '最長邊': 排[-1], **({'中間邊': 排[1]} if len(排) == 3 else {})})
        for y in (self.甲, self.乙):
            兩 = [self.圖[y][g] for g in ('寬', '長', '高') if g in self.圖[y]]
            if len(兩) == 2 and self.標[y][1] not in ('box', 'prism', 'cylinder', 'cone', 'building'):
                兩.sort(key=_量)
                self.圖[y].setdefault('最短邊', 兩[0])
                self.圖[y].setdefault('最長邊', 兩[1])

    def 倍(self, 問格=''):
        得 = []
        for f in self.似們:
            if f[5] == '形' or 'x' in map(str, f[6:8]) or (f[5] in ('寬', '長', '高') and f[5] != 問格 and (len(self.似們) == 1)):
                continue
            比 = F(str(f[7])) / F(str(f[6]))
            if f[3] == '兩個':
                if self.照大小:
                    比 = max(比, 1 / 比)
                elif '沒方向' in self.看.角色(f):
                    if 比 != 1:
                        raise 分不清(題目沒說('差幾倍說了，哪個比較大沒說'))
            elif self.名[f[3]] == self.乙:
                比 = 1 / 比
            得.append(_根(比, _次(f[5])))
        for 前, 後 in self.對們:
            值 = [_量(前), _量(後)]
            if 前[3] in ('第1個', '第2個'):
                值 = sorted(值) if self.照大小 else 值
            elif self.名.get(前[3]) == self.乙:
                值 = 值[::-1]
            得.append(值[1] / 值[0])
        甲, 乙 = (self.圖[self.甲], self.圖[self.乙])
        for 格 in 甲:
            if 格 in 乙:
                得.append(_根(_量(乙[格]) / _量(甲[格]), 1 if isinstance(格, frozenset) else _次(格)))
        if not 得:
            得 += [_根(_量(乙圖[格]) / 值 if 正 else 值 / _量(乙圖[格]), _次(格)) for 甲名, 乙圖, 正 in ((self.甲, 乙, True), (self.乙, 甲, False)) for 格 in ('周長', '面積', '體積') if 格 in 乙圖 and (值 := self._算出(甲名, 格))]
        if len(set(得)) > 1:
            raise 分不清(題目沒說('對應的邊差的倍數不一樣，不是相似的'))
        if not 得 and len(self.似們) == 1 and (self.似們[0][5] in ('寬', '長', '高')):
            raise 分不清('只說了一格是幾倍，沒說相似')
        if not 得:
            raise 分不清(題目沒說('兩個圖形差幾倍，沒說也算不出來'))
        if 得[0] <= 0 or (self.照大小 and 得[0] < 1):
            raise 分不清(題目沒說('小的比大的還大'))
        return 得[0]

    def _算出(self, 名, 格):
        import 事實_尺寸 as 尺
        筆們 = [f for g, f in self.圖[名].items() if isinstance(g, str)]
        單 = {re.sub('^(?:square|cubic)_', '', f[5]) for f in 筆們}
        號 = next((x for x, y in self.名.items() if y == 名 and x in self.看.提過), None)
        if not 筆們 or len(單) != 1 or (not 號):
            return None
        單 = {'面積': 'square_', '體積': 'cubic_'}.get(格, '') + 單.pop()
        全 = [[*f[:3], 號, *f[4:]] for f in 筆們]
        值 = 尺.算多大(['尺寸', *全[0][1:3], 號, 格, 單, 'x'], 全, self.看)
        if 值 is None:
            return None
        return _量(['尺寸', *全[0][1:3], 號, 格, 單, str(值)]) or None

def _圖形() -> frozenset:
    return 集['圖形']

def _問的(表, 要, 看):
    在 = 表.名.get(要[3])
    問 = {w.strip('?.,').lower() for d in 語.取欄(看.帳.行們, '問法') for w in d['原問句'].split()}
    if 表.乙 == '另一個' and 在 == 表.甲 and ('original' not in 問):
        格 = '對應邊' if 要[4] == '邊' else 要[4]
        if 問 & (集['變了以後'] | 集['形狀一樣'] | {'other', 'second'}) or (問 & {'its', 'it'} and 格 in 表.圖[在]):
            return '另一個'
    return 在

def 換(事們: list, 要, 看) -> tuple:
    影 = {f[3] for f in [*事們, 要] if f[0] == '尺寸' and f[4] == '影長'}
    if 要[0] != '尺寸' or (not any((f[0] == '相似' for f in 事們)) and (not 影 or len(影 | {要[3]}) < 2)):
        if 要[0] == '尺寸' and 影 == {要[3]} and (要[4] in ('高', '影長')) and (not any((f[0] == '尺寸' and f[3] == 要[3] and (f[4] == 要[4]) and (str(f[6]) != 'x') for f in 事們))):
            raise 分不清(題目沒說('只說了一個影子，沒有別的東西可以比'))
        return (None, 事們, 要)
    表 = _表(事們, 要, 看)
    要 = 表.要
    目 = _問的(表, 要, 看)
    格 = '對應邊' if 要[4] == '邊' else 要[4]
    if isinstance(目, tuple):
        目, 格 = 目
    if 目 not in (表.甲, 表.乙):
        raise 分不清('問的不是相似的那兩個圖形')
    if 看.角色(要) == '對應':
        那邊 = [f for f in 看.同問 if f[0] == '尺寸' and 看.角色(f) == '對應' and (str(f[6]) != 'x')]
        if len(那邊) != 1 or 表.名.get(那邊[0][3]) not in (表.甲, 表.乙) or 表.名[那邊[0][3]] == 目:
            raise 分不清('問的是跟哪一條邊對應')
        return (F(str(那邊[0][6])) * (表.倍() if 目 == 表.乙 else 1 / 表.倍()), 事們, 要)
    別 = 表.乙 if 目 == 表.甲 else 表.甲
    我的, 他的 = (表.圖[目], 表.圖[別])
    if 格 not in 我的 and 他的:
        k = 表.倍(格)
        k = k if 目 == 表.乙 else 1 / k
        for g, f in 他的.items():
            if g not in 我的:
                我的[g] = [*f[:3], 目, f[4], f[5], str(F(str(f[6])) * k ** (1 if isinstance(g, frozenset) else _次(g)))]
                看.抄來源(f, 我的[g], '照倍數')
    if 格 in 我的 or (格 == '長' and '寬' not in 我的 and ('對應邊' in 我的) and (格 := '對應邊')):
        f = 我的[格]
        if 要[5] in ('沒寫', f[5]) or f[5] == '沒寫':
            return (F(str(f[6])), 事們, 要)
        甲, 乙 = (_換算(f[5]), _換算(要[5]))
        if not 甲 or not 乙 or 甲.dim != 乙.dim:
            raise 分不清('單位接不上')
        return (F(str(f[6])) * (甲.factor / 乙.factor) ** _次(要[4]), 事們, 要)
    新 = [[*f[:3], 要[3], f[4], *f[5:]] for g, f in 我的.items() if g not in ('對應邊', '最長邊', '最短邊', '中間邊') or f[4] == '邊']
    源 = 要
    if 表._標(要[3])[1] not in 集['圖形'] and (有形 := next((f for f in 表.尺們 if 表.名.get(f[3]) in (表.甲, 表.乙) and 表._標(f[3])[1] in 集['圖形']), None)):
        源, 要 = (有形, [要[0], *有形[1:4], *要[4:]])
        新 = [[*f[:3], 要[3], *f[4:]] for f in 新]
    for i, f in enumerate(新, 1):
        f[1] = f'{f[1]}像{i}'
        看.抄來源(源, f, '照倍數')
    return (None, [*新, *(f for f in 事們 if f[0] not in ('相似', '尺寸'))], 要)

def 差幾倍(要, 事們: list, 看) -> str:
    表 = _表(事們, 要, 看)
    if not 表.似們:
        if 要[3] == '兩個' or not {表.甲, 表.乙} <= {表.名[要[3]], 表.名[要[4]]}:
            raise 分不清('沒說是哪兩個')
        if not (要[5] == '邊' and all((集['每邊一樣長'] & {表.標[y][1], *表._字(x)} for x, y in 表.名.items() if not isinstance(y, tuple)))):
            值 = [_量(表.圖[y][要[5]]) if 要[5] in 表.圖[y] else 表._算出(y, 要[5]) for y in (表.甲, 表.乙)]
            if None in 值 or not 值[0]:
                raise 分不清('這兩個的大小算不出來')
            k = 值[1] / 值[0]
            k = k if 表.名[要[3]] == 表.甲 else 1 / k
            return str(1 / k if str(要[6]) == 'x' else k)
    k = 表.倍()
    if 要[3] == '兩個':
        if '沒方向' in 看.角色(要) and (not 表.照大小):
            raise 分不清(題目沒說('從哪個放大到哪個，沒說'))
    elif 表.名[要[3]] == 表.乙:
        k = 1 / k
    k **= _次(要[5])
    if str(要[6]) == 'x':
        return str(1 / k)
    return str(k)
_多大 = '(?:as (?:large|big|great|long|wide|tall) )'
_問們 = [(f'(?i)how many times {_多大}is (?P<前>(?:the|its) (?:new )?(?:area|perimeter|volume)(?: of the [a-z ]+?)?|the new [a-z]+)\\s*\\?', None), (f'(?i)how many times {_多大}is (?P<前>the (?:area|perimeter|volume|side) of .+?|.+?) (?:compared to|as) (?P<底>.+?)\\s*\\?', None), (f'(?i)(?:how many times {_多大}?(?:as )?(?P<底>the .+?) is (?P<大>the .+?)|by what factor .*)\\s*\\?', '{大} is x times {底}.'), ('(?i)what (?P<格>length|side|side length) (?:in|of|on) (?P<誰>the [a-z ]+?) (?P<動>corresponds to|matches) (?P<後>.+?)\\s*\\?', 'A side of length x of {誰} {動} {後}.'), ('(?i)how many (?P<單>(?:square |cubic )?[a-z]+)(?: long)? (?:is|are|was|will) (?P<誰>(?=.*\\b(?:side|sides|edge|base|hypotenuse|counterpart|area|perimeter|volume)\\b).+?)(?: be)?\\s*\\?', '{誰} is x {單}.'), ('(?i)how many (?P<單>[a-z]+) (?P<樣>long|wide|tall|high) (?:is|are|was|will) (?P<誰>.+?)(?: be)?\\s*\\?', '{誰} is x {單} {樣}.'), ('(?i)how (?P<樣>long|wide|tall|high) (?:is|was|will|would|are) (?P<誰>(?=.*\\b(?:side|sides|edge|base|hypotenuse)\\b).+?)(?: be)?(?P<單> in [a-z ]+)?(?: now)?\\s*\\?', '{誰} is x{單}.'), ('(?i)how (?P<樣>long|wide|tall|high) (?:is|was|will|would|are) (?P<誰>.+?)(?: be)?(?P<單> in [a-z ]+)?(?: now)?\\s*\\?', '{誰} is x{單} {樣}.'), ('(?i)what (?:is|was|will|would) (?P<何>.+?)(?: be)?(?P<單> in [a-z ]+)?(?: now)?\\s*\\?', '{何} is x{單}.')]

def 換問句(問句: str) -> list:
    for 式, 句 in _問們:
        if (m := re.fullmatch(式, 問句.strip())):
            格 = {k: v or '' for k, v in m.groupdict().items()}
            if 句 is None:
                什麼 = re.search('(?i)area|perimeter|volume', 格['前'])
                if 格.get('底'):
                    return [f"{格['前'][0].upper()}{格['前'][1:]} is x times {('' if not 什麼 or 什麼[0].lower() in 格['底'].lower() else 'the ' + 什麼[0].lower() + ' of ')}{格['底']}."]
                句 = f'The new {什麼[0].lower()} is x times the original {什麼[0].lower()}.' if 什麼 else ''
            elif '大' in 格 and (not 格['大']):
                句 = ''
            if '單' in 格 and 格['單'].startswith(' in '):
                格['單'] = 格['單'].replace(' in ', ' ', 1)
            句 = 句.format(**格)
            return [句[0].upper() + 句[1:]] if 句 else []
    return []
_寫法 = [(re.compile('(?<![A-Za-z])(?:∆|△|Δ) ?([A-Z]{3})\\b'), 'triangle \\1'), (re.compile('\\b(triangle [A-Z]{3}) ?[~∼] ?(triangle [A-Z]{3})\\b'), '\\1 is similar to \\2'), (re.compile('\\b([A-Z]{2}) = (?=\\d)'), '\\1 is '), (re.compile('(\\bA similar ([a-z]+) [^.?]*\\. What (?:is|was)) its (area|perimeter|volume)\\b'), '\\1 the \\3 of the similar \\2'), (re.compile('\\b(the (?:larger|smaller|bigger|new|enlarged|original)) square (?!(?:in|is|was|has|if|and|after|that|with|than|be)\\b)(?=[a-z]+\\b)'), '\\1 ')]

def 照題(題: str) -> str:
    新 = re.sub("\\b([Tt]he) ([a-z]+)'s shadow\\b", '\\1 shadow of the \\2', 題)
    for 式, 換 in _寫法:
        新 = 式.sub(換, 新)
    return 新 if 新 == 題 else re.sub('(^|[.?!] )([a-z])', lambda m: m[1] + m[2].upper(), 新)
