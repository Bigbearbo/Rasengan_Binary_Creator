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

def 源們(行們) -> dict:
    return _源們(行們)

def 原字們(源: list) -> list:
    return _文們(源)

def 字們(行們, f: list) -> list:
    return _文們(_源們(行們)[f[1]])

def 說的物(行們, 種) -> set:
    源 = _源們(行們)
    動 = lambda f: 詞形.動詞原形((f[4] if f[0] == '做' else 源[f[1]][4].split('·')[0]).lower()) or f[4]
    return {(位, 動(f)) for f in 事實們(行們) if f[0] in 種 for 格, 位, _ in _文們(源[f[1]]) if 格 == '物'}

def _換(x, 表: dict):
    return [_換(y, 表) for y in x] if isinstance(x, list) else re.sub('空\\d+', lambda m: 表.get(m[0], m[0]), str(x))

def 換空格(f, 表: dict):
    return _換(f, 表)

def _有編號(字: str) -> bool:
    return bool(re.fullmatch('[A-Za-z]+ (?:[A-Z]|\\d+)', 字))

def _帳格(f: list) -> list:
    return 拿(f[0]).帳格(f[3:])

def 動到的格(f: list) -> list:
    return _帳格(f)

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

    def 提過的群(self, 到: int) -> list:
        出, 後來 = ([], set())
        for n, 們 in self.提到們:
            if n >= 到:
                continue
            這句 = [f for f in self.事實 if f[1].split('.')[0] == f'S{n}']
            說過, 用過 = ({x.號: x for x in 們}, set())

            def 幾(號, 這句=這句):
                寫了 = [f[5] for f in 這句 if f[0] == '量' and f[4] == 號] + [f[6] for f in 這句 if f[0] == '移轉' and f[5] == 號]
                return 寫了[0] if len(寫了) == 1 and str(寫了[0]).isdigit() else ''
            項 = lambda x: {'號': x.號, '名': x.字, '幾個': '好幾個' if x.多 else '一個', '幾': 幾(x.號) if x.多 else '1', '成員': [], '句': n}
            for x in 們:
                if x.號 in 用過:
                    continue
                排 = [y for y in 們 if y.號 == x.號 or self._並排說(這句, x.號, y.號)]
                用過 |= {y.號 for y in 排}
                if len(排) > 1:
                    出.append({'號': '+'.join((y.號 for y in 排)), '名': ' and '.join((y.字 for y in 排)), '幾個': '好幾個', '幾': '', '成員': [項(y) for y in 排], '句': n, '後來': 後來 | set()})
                elif x.多 or 幾(x.號) not in ('', '0', '1'):
                    出.append({**項(x), '幾個': '好幾個', '幾': 幾(x.號), '後來': 後來 | set()})
            人們 = [x for x in 說過.values() if x.類 == '人' and x.字[:1].isupper()]
            if len(人們) == 2 and (not any((g['句'] == n and g['成員'] and (人們[0].號 in g['號'].split('+')) for g in 出))):
                出.append({'號': '+'.join((x.號 for x in 人們)), '名': ' and '.join((x.字 for x in 人們)), '幾個': '好幾個', '幾': '2', '成員': [項(x) for x in 人們], '句': n, '後來': 後來 | set()})
            後來 |= {x.字.lower() for x in 們} | {str(f[5]).strip('"').lower() for f in 這句 if f[0] == '份'}
        return 出

    @staticmethod
    def _並排說(這句: list, 甲: str, 乙: str) -> bool:
        有 = [f for f in 這句 if 甲 in f[3:]]
        return any((g[0] == f[0] and len(g) == len(f) and (乙 in g[3:]) and ([y for y in f[3:] if y != 甲][:1] == [y for y in g[3:] if y != 乙][:1]) and (f.index(甲) == g.index(乙)) for f in 有 for g in 這句 if g is not f)) or any((f[0] == '加總' and {甲, 乙} <= {o.split('@')[0].split('.')[-1] for o in f[4][1:] if isinstance(o, str)} for f in 這句 if len(f) > 4 and isinstance(f[4], list)))

    def 可能是(self, 格: str) -> list:
        return [self.填[格]] if 格 in self.填 else self.未定.get(格, [格])

    def 有的(self, 人: str, 除了: str) -> list:
        人們 = set(self.可能是(人))
        return [(o, f[1]) for f in self.事實 if f[1] != 除了 for 主, 物 in _帳格(f) if 人們 & set(self.可能是(主)) for o in self.可能是(物) if o in self.提過]

class 鐘點(str):

    def __new__(cls, 字: str):
        m = re.fullmatch("(\\d{1,2})(?::(\\d\\d))?(?: ?([ap])\\.?m\\.?)?(?: o'clock)?", 字.strip().lower())
        if not m or (not m[2] and (not m[3]) and ("o'clock" not in 字.lower())):
            return None
        我 = super().__new__(cls, f"{int(m[1])}:{m[2] or '00'}{(' ' + m[3] + 'm' if m[3] else '')}")
        我.分 = (int(m[1]) % 12 + (12 if m[3] == 'p' else 0)) * 60 + int(m[2] or 0) if m[3] else None
        return 我

def _比較早(甲: str, 乙: str) -> bool:
    同 = 字表().get('時候同義', {})
    甲, 乙 = (x if isinstance(x, 鐘點) else 同.get(x, x) for x in (甲, 乙))
    if isinstance(甲, 鐘點) != isinstance(乙, 鐘點):
        甲, 乙 = (鐘點('12:00 p.m.') if x == 'noon' else x for x in (甲, 乙))
    if isinstance(甲, 鐘點) and isinstance(乙, 鐘點):
        return 甲.分 is not None and 乙.分 is not None and (甲.分 < 乙.分)
    return any((甲 in 排 and 乙 in 排 and (排.index(甲) < 排.index(乙)) for 排 in (*字表()['先後的日子'], 字表()['先後的月份'])))

def _大類(字: str, 原: str, 主位: bool, 專名: bool) -> str:
    import 骨架
    if 字.split()[-1] in 補空格.配類表()['字補']:
        return '物品'
    if re.fullmatch('(?:square|cubic) units?', 字):
        return '單位'
    import 文法部件
    專名 = 專名 and (not (原.isascii() and 原.islower()))
    if not 專名 and (補 := 文法部件._平常是(字.split()[-1])) not in ('', '不明', '一群人'):
        import 接基本行
        return 接基本行.登記()['型別對大類'][補]
    類 = 骨架.名類源(原 if 專名 else 字, '主' if 主位 else '受')[0]
    if 類 == '物品' and _是容器(字.split()[-1]):
        return '容器'
    if 類 in ('物品', '未定', '受體') and 一瓢(字.split()[-1]):
        return '單位'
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

@lru_cache(None)
def 一瓢(字: str) -> bool:
    from 詞網帳 import wn
    return 字.endswith('ful') and any((p.name() == 'containerful.n.01' for x in wn.synsets(字, 'n') for p in x.hypernyms()))

def _是容器(字: str) -> bool:
    from 詞網帳 import wn
    義 = wn.synsets(字, 'n')
    return bool(義) and any((x.name() == 'container.n.01' for p in 義[0].hypernym_paths() for x in p))

@lru_cache(None)
def _挑哪一段(字: str) -> bool:
    from 基本.查 import 字的用處
    from 詞網帳 import wn
    return 字 == 'this' or '接著那段' in 字的用處(字) or any((t.name() == 'ordinal.a.02' for x in wn.synsets(字, 'a') for t in x.similar_tos()))

def _說的是以前(字: str) -> bool:
    from 基本.查 import 字的用處
    return '以前的日子' in 字的用處(字)

@lru_cache(None)
def _是一場(字: str) -> bool:
    from 詞網帳 import wn
    往上 = [{h.name() for p in s.hypernym_paths() for h in p} for s in wn.synsets(字, 'n')[:6]]
    return bool(往上) and ('event.n.01' in 往上[0] or any((x & {'contest.n.01', 'game.n.01', 'part.n.09', 'locomotion.n.02', 'time_period.n.01', 'meeting.n.04'} for x in 往上)))

def _日字(x) -> set:
    字 = x.字.lower().split()
    if x.類 == '人':
        return set()
    if (日 := ({*字} & {*字表()['哪天的字']})):
        if len(字) == 2 and 字[1] in 日 and (字[0] != 'this') and _挑哪一段(字[0]) and (not _說的是以前(字[0])):
            return {x.字.lower()}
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
        return _文們(self.源們.get(f[1], ()))

    def 角色(self, f) -> str:
        return self.源們[f[1]][4]

    def 原形(self, 字: str) -> str:
        原 = 詞形.動詞原形(字.lower()) or 字.lower()
        return 字表().get('動作同義', {}).get(原, 原)

    def 沒說多少的動作(self) -> set:
        說了 = {(f[1].split('.')[0], self.原形(str(f[4]))) for f in self.帳.事實 if f[0] == '做量' and str(f[6]) != 'x'}
        return {w for f in self.帳.事實 if 拿(f[0]).不進帳 and '動作' in (欄 := 拿(f[0]).重播欄) and ('沒發生' not in str(f)) and ((f[1].split('.')[0], (w := self.原形(f[3 + 欄.index('動作')]))) not in 說了)}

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
        段們 = set()
        刻們 = [g for g in self.帳.事實 if g[0] == '事刻' and g[1].startswith(f'S{n}.') and (len(g) >= 8)]
        if 刻們:
            for g in 刻們:
                刻 = g[7].strip('"').lower().replace('.', '') if isinstance(g[7], str) else ''
                try:
                    from fractions import Fraction
                    時 = float(Fraction(str(g[6])))
                except Exception:
                    時 = -1
                if 刻 == 'am' and 5 <= 時 < 12:
                    段們.add('morning')
                elif 刻 == 'pm' and (時 == 12 or 1 <= 時 < 6):
                    段們.add('afternoon')
                elif 刻 == 'pm' and 6 <= 時 < 9:
                    段們.add('evening')
                elif 刻 == 'pm' and 9 <= 時 < 12:
                    段們.add('night')
                else:
                    段們.clear()
                    break
            if len(段們) != 1:
                段們.clear()
        return self.那天以外(self.並著的(出, f), f) | {鐘 for 格, _, 字 in self.文們(f) if 格 == '依' and (鐘 := 鐘點(字))} | 段們

    def 並著的(self, 字們: set, f) -> set:
        哪一句 = getattr(self.帳, '哪一句', None)
        if len(字們) < 2 or 哪一句 is None:
            return 字們
        字式 = '|'.join(sorted(map(re.escape, 字們), key=len, reverse=True))
        隔 = '(?:,? and |, |/)(?:(?:on|in|during|at) )?(?:(?:the|an?|his|her|their|its) )?(?:[a-z]+ )??'
        連 = [m[0] for m in re.finditer(f'\\b(?:{字式})(?:{隔}(?:{字式}))+\\b', 哪一句(f).lower())]
        for 段 in 連:
            們 = [d for d in 字們 if re.search(f'\\b{re.escape(d)}\\b', 段)]
            字們 = {*字們} - {*們} | {'＋'.join(sorted(們))}
        return 字們

    def _別句說的日子(self, f) -> set:
        句 = lambda g: int(g[1][1:].split('.')[0])
        們 = [(句(g), bool({'x', '-x'} & {*map(str, g)})) for g in self.帳.事實 if re.match('S\\d+\\.', g[1])]
        末 = max((k for k, _ in 們), default=-1)
        敘述 = {k for k, 問 in 們 if not (問 and k == 末)} - {句(f)}
        return {d for k, 們 in self.帳.提到們 if k in 敘述 for x in 們 for d in _日字(x) or ()}

    def 那天以外(self, 字們: set, f) -> set:
        哪一句 = getattr(self.帳, '哪一句', None)
        if not 字們 or 哪一句 is None:
            return 字們
        介 = '|'.join(字表()['那天前後'])
        句 = 哪一句(f).lower()
        說過 = self._別句說的日子(f)
        字們 = {f'than {d}' if d in 說過 and re.search(f'\\b(?:than|as)(?: [a-z]+ did)? (?:on|in|at|during) {re.escape(d)}\\b', 句) and (len(re.findall(f'\\b{re.escape(d)}\\b', 句)) == 1) else d for d in 字們}
        return {f'{m[1]} {d}' if (m := re.search(f'\\b({介}) {re.escape(d)}\\b', 句)) and (not re.search(f'\\b(?:on|in|at|from) {re.escape(d)}\\b', 句)) else d for d in 字們}

    @staticmethod
    def 只知道一共(日: set, 天: set) -> bool:
        return not 日 <= 天 and 日 <= {x for d in 天 for x in d.split('＋')}

    def 算進去了(self, f, 要) -> bool:
        找, 看過 = ([g[1] for g in self.帳.事實 if g[0] == 要[0] and g[3:5] == 要[3:5] and ('x' not in map(str, g))], set())
        while 找:
            號 = 找.pop()
            if 號 == f[1]:
                return True
            if 號 not in 看過:
                看過.add(號)
                找 += [x for 格, _, 字 in self.文們([None, 號]) if 格 == '依' for x in 字.split()]
        return False

    def 沒提過的天(self, 日: set, f) -> list:
        們, 說過 = ({x for d in 日 for x in d.split('＋')}, self._別句說的日子(f))
        return sorted(們 - 說過) if len(們) > 1 and 們 & 說過 else []

    @staticmethod
    def 一天一筆的(日: set, 天們) -> set:
        們 = {x for d in 日 for x in d.split('＋')}
        寫的 = [{x for x in d if not x.startswith('than ')} for d in 天們]
        return 們 if len(們) > 1 and (not any((日 <= d for d in 天們))) and all(({w} in 寫的 for w in 們)) else set()

def 只問一處(行們: list, 數=None) -> bool:
    填 = {d['代號']: d['填了'] for d in 語.取欄(行們, '填')}
    們 = [_換(f, 填) for f in 事實們([x for x in 行們 if str(x).startswith('(')])]
    問 = [f for f in 們 if f[-1] == 'x']
    有 = [f for f in 們 if f[0] == '量' and f[-1] != 'x']
    率們 = [f for f in 們 if f[0] == '率' and len(f) > 6]
    if len(問) == 1 and 問[0][0] == '量' and (len({f[4] for f in 率們}) > 1) and (我 := [f for f in 率們 if f[4] == 問[0][3] and f[5] == 問[0][4]]) and all((f[0] in ('量', '率', '移轉') for f in 們)):
        return not any((str(數) in (str(f[6]), *(str(g[5]) for g in 有 if g[4] == f[4])) for f in 我))
    if len(問) != 1 or 問[0][0] != '量' or any((f[0] not in ('量', '率') for f in 們)):
        return False
    處們 = {f[3] for f in 有}
    哪句 = lambda f: f[1].split('.')[0]
    這裡, 別處, 每份 = ({哪句(f) for f in 有 if f[3] == 問[0][3]}, {哪句(f) for f in 有 if f[3] != 問[0][3]}, {哪句(f) for f in 們 if f[0] == '率'})
    if 每份 & 別處 and (not 每份 & 這裡):
        return False
    return 問[0][3] in 處們 and len(處們) > 1 and ('那裡' not in 處們) and (not any((str(f[5]) == str(數) and f[3] == 問[0][3] for f in 有)))
換 = _換
