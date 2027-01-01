# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import importlib.util
import inspect
import json
import re
from collections import Counter, deque
from contextlib import contextmanager
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
_不算認領 = ('疑', '不懂', '空', '沒用', '沒乘', '清', '憑', '疑種', '比誰')
一題最多, 留最後 = (500, 10)

class 超時(Exception):
    pass

class 行帳:

    def __init__(self):
        self.幾行, self.最後, self.停, self.傳過 = (0, deque(maxlen=留最後), False, set())

    def 記(self, 誰: str, k: int, r: str) -> None:
        if (誰, r) in self.傳過 and (not self.停):
            return
        if self.停 or self.幾行 >= 一題最多:
            self.停 = True
            raise 超時(f'傳了 {一題最多} 行還沒完，最後是 {誰}')
        self.幾行 += 1
        self.傳過.add((誰, r))
        self.最後.append((誰, k, r))
_現在這題: list = []

@contextmanager
def 這一題():
    _現在這題.append(行帳())
    try:
        yield _現在這題[-1]
    finally:
        _現在這題.pop()

def 清憑(行們: list, d: dict, 誰: str) -> list:
    字 = {x['號']: x['原字'] for 種 in ('字', '詞', '動', '代') for x in 語.取欄(行們, 種)}
    原 = 字.get(d['號']) or (d['為什麼'].split()[0] if '沒有跟到東西' in d['為什麼'] else '')
    return [語.行('清', d['號'], d['為什麼'], 誰), 語.行('憑', d['號'], d['為什麼'], 原, 誰)] if 原 else []

@lru_cache(None)
def 登記() -> dict:
    d = json.loads((Path(__file__).resolve().parents[1] / '部件登記.json').read_text(encoding='utf-8'))
    d['部件'] = {k: v for k, v in d['部件'].items() if '輪' in v}
    查主人(d)
    return d

def 查主人(d: dict) -> None:
    主 = {}
    for 名, p in d['部件'].items():
        for 種 in p['寫']:
            if 種 in 主 and 種 not in d['共寫']:
                raise ValueError(f'「{種}」有兩個主人：{主[種]}、{名}')
            主[種] = 名

def _值(w: str):
    try:
        return Fraction(w)
    except (ValueError, ZeroDivisionError):
        return None

def _格(行: str) -> dict:
    try:
        return 語.拆(行)[1]
    except (KeyError, ValueError):
        return {'全部': [行]}

def _種(行: str) -> str:
    return 語.種類(行)

def _認領的(行: str) -> set:
    格們 = 登記()['認領'].get(_種(行))
    if 格們 is None:
        return set()
    格 = _格(行)
    字 = ' '.join((str(格.get(g, '')) for g in 格們)) if 格們 else 行
    return {v for w in re.split('[｜ "()]+', 字) if (v := _值(w)) is not None}

def _在哪句(k: int, 行: str) -> int:
    return k or max((int(n) for n in re.findall('@(\\d+)', 行)), default=0)

class 桌:

    def __init__(self, 基本們):
        self.基本 = 基本們
        self.行, self.退的, self.舊接法 = ([], [], [])
        self.換 = {}
        self.路 = []
        self.推理, self.推的 = ([], [])

    def 路由(self) -> list:
        出 = [f'{k}｜交棒｜{誰}｜{因}' for 誰, k, 法, 因 in self.路 if 法 == '交棒']
        for k, 位, 字, _ in self.每個數():
            誰們 = list(dict.fromkeys((誰 for 誰, j, r in self.行 if _種(r) not in _不算認領 and _在哪句(j, r) in (0, k) and (_值(next((d['值'] for d in 語.取欄(self.基本[k - 1], '數') if d['位'] == 位))) in _認領的(r)))))
            出.append(f"{k}｜{字}@{位}｜{(誰們[0] if 誰們 else '沒人')}｜{' '.join(誰們[1:])}")
        return 出

    def 會叫(self) -> dict:
        有們 = [記號們(x) for x in self.基本]
        全句, 全有 = (set(range(1, len(有們) + 1)), set().union(*有們))
        return {名: {k for k, 有 in enumerate(有們, 1) if 該問(名, 有)} if p['收'] == '一句' else 全句 if p['收'] == '前行' or 該問(名, 全有) else set() for 名, p in 登記()['部件'].items() if '輪' in p}

    def 漏叫(self) -> list:
        會 = self.會叫()
        return [x for x in self.行 if _種(x[2]) not in _不算認領 and x[0] in 會 and (not (會[x[0]] if not x[1] else x[1] in 會[x[0]]))]

    def 取(self, 種: str) -> list:
        return [{**_格(r), '部件': 誰, '第幾句': k} for 誰, k, r in self.行 if _種(r) == 種]

    def 寫過(self, 種: str) -> list:
        return [r for _, _, r in self.行 if _種(r) == 種]

    def _不必跟(self, k: int, 疑: dict) -> bool:
        數 = 疑['為什麼'].split()[0]
        值們 = [n['值'] for n in 語.取欄(self.基本[k - 1], '數') if n['原字'].lower() not in ('a', 'an') and n['值'] not in ('every', 'each', 'total', 'all') and (n['跟'] == 疑['號'] if '有數' in 疑['為什麼'] else 數 in (n['原字'], n['值']))]
        寫了 = {x for _, j, r in self.行 if j in (0, k) and _種(r) in 登記()['數不必跟東西'] for x in _認領的(r)}
        return {_值(x) for x in 值們} <= 寫了 and (bool(值們) or ('有數' in 疑['為什麼'] and bool(寫了)))

    def 清了(self, k: int, 疑: str) -> bool:
        d = 語.取欄([疑], '疑')[0]
        if ('有數' in d['為什麼'] or '沒有跟到東西' in d['為什麼']) and (not self._不必跟(k, d)):
            return False
        對 = lambda 種: [f for _, j, r in self.行 if j in (0, k) and _種(r) == 種 and ((f := _格(r))['號'] == d['號']) and (f['為什麼'] == d['為什麼'])]
        憑們 = {f['誰'] for f in 對('憑') if f['原字']}
        return any((f['誰說的'] in 憑們 for f in 對('清')))

    @property
    def 疑們(self) -> list:
        return [('基本讀者', k, r) for k, 行們 in enumerate(self.基本, 1) for r in 行們 if _種(r) == '疑' and (not self.清了(k, r))] + [x for x in self.行 if _種(x[2]) in ('疑', '不懂')]

    def _寫了(self) -> list:
        return [(_在哪句(k, r), r) for _, k, r in self.行 if _種(r) not in (*_不算認領, '乘', '除')]

    def 每個數(self) -> list:
        import 數詞
        寫了 = [(k, _認領的(r), set(re.split('[｜ ]+', r))) for k, r in self._寫了()]
        出 = []
        for k, 行們 in enumerate(self.基本, 1):
            名 = {d['號']: {d['原形'], d['原字'], f"{d['號']}@{k}"} for d in 語.取欄(行們, '詞')}
            有一天 = {r['誰'] for r in 語.取欄(行們, '角') if r['角色'] == '時' and (not r['依據'])} & {d['號'] for d in 語.取欄(行們, '詞') if d['型別'] == '時間' and d['單複'] == '單'}
            數們 = [d for d in 語.取欄(行們, '數') if d['值'][:1].isdigit() and d['怎麼跟'] != '編號' and (not (d['值'] == '1' and d['跟'] in 有一天 and (d['位'] == '0'))) and (d['原字'].lower() not in 數詞.冠)]
            幾次 = Counter((_值(d['值']) for d in 數們))
            for d in 數們:
                v = _值(d['值'])
                行 = [(值們, 字) for j, 值們, 字 in 寫了 if j in (0, k) and v in 值們]
                出.append((k, d['位'], d['原字'], bool(行 if 幾次[v] == 1 else [1 for _, 字 in 行 if 字 & (名.get(d['跟'], set()) | {f"{d['位']}@{k}"})])))
        return 出

    def 漏的數(self) -> list:
        return [(k, 字) for k, _, 字, 有 in self.每個數() if not 有]

    def 沒人寫(self) -> list:
        有寫 = {k for k, _ in self._寫了()}
        出 = []
        for k, 行們 in enumerate(self.基本, 1):
            if k in 有寫:
                continue
            數 = [字 for j, _, 字, _ in self.每個數() if j == k]
            沒 = [d for d in 語.取欄(行們, '數') if d['值'] in ('0', 'none', 'no')] + [d for d in 語.取欄(行們, '動') if d['情形'] in ('沒做', '不能')]
            if 沒 or 數:
                出.append((k, f"「{(沒[0]['原字'] if 沒 else 數[0])}」沒有一支部件寫"))
        return 出

    def 句行(self) -> list:
        出 = [[] for _ in self.基本]
        for _, k, r in self.行:
            if _種(r) not in (*_不算認領, '乘', '除') and 0 < _在哪句(k, r) <= len(出):
                出[_在哪句(k, r) - 1].append(r)
        return 出

    def 從哪來(self, 乘的: str) -> list:
        句行 = self.句行()
        return [句行[int(a)][int(b)] for a, b in (x.split('.') for x in _格(乘的)['從'].split())]

    def 集合(self):
        from . import 建集合
        們 = {}
        for 誰, _, r in self.行:
            if 語.種類(r) in ('集', '疑'):
                們.setdefault(誰, []).append(r)
        return 建集合.建(list(們.values()), self.基本)

    def 擋(self, 用到) -> str:
        if (沒 := self.沒人寫()):
            return f'第 {沒[0][0]} 句 {沒[0][1]}'
        用到, 句 = (set(用到), {int(x.split('@')[1]) for x in 用到})
        for k, 行們 in enumerate(self.基本, 1):
            號們 = {d['號'] for 種 in ('詞', '代', '動', '字') for d in 語.取欄(行們, 種)}
            數的 = {d['號'] for d in 語.取欄(行們, '字') if d['原字'][:1].isdigit() or any((n['位'] == d['位'] for n in 語.取欄(行們, '數')))}
            for d in (語.取欄([r], '疑')[0] for r in 行們 if _種(r) == '疑' and (not self.清了(k, r))):
                h = d['號']
                if h in 數的 or f'{h}@{k}' in 用到 or (h not in 號們 and k in 句):
                    return f"第 {k} 句的 {h} 有疑：{d['為什麼']}"
        for 誰, k, r in self.行:
            if _種(r) == '疑' and {x if '@' in x else f'{x}@{k}' for x in 語.拆(r)[1]['號'].split()} & 用到:
                return f'{誰}：{r}'
        return ''

def _成行(r) -> str:
    return r if isinstance(r, str) else 語.行(type(r).__name__, *('' if x is None else ' '.join(map(str, x)) if isinstance(x, (tuple, list)) else x for x in r))

def _該讓(行: str) -> bool:
    import 文法部件
    from 基本.查 import 查行
    if _種(行) == '每份' and _格(行).get('怎麼') in ('均分', '分成'):
        return False
    if _種(行) == '每份' and str(_格(行).get('底號')).startswith('人'):
        return False
    return any((_種(行) == x['行'] and (字 := str(_格(行).get(x['格'], '')).strip()) and (x['型別'] in 文法部件.型別(字)) and (查行.量什麼(字) != '重量') for x in 登記()['讓']))
_記號欄 = ('型別', '類', '怎麼跟', '角色', '哪種', '情形')

@lru_cache(None)
def 叫誰() -> dict:
    p = Path(__file__).resolve().parents[1] / '叫誰.json'
    return json.loads(p.read_text(encoding='utf-8'))['部件'] if p.is_file() else {}

def 記號們(行們: list) -> set:
    出 = set()
    for x in 行們:
        種 = _種(x)
        出.add(種)
        出 |= {f'{種}.{k}={v}' for k, v in _格(x).items() if k in _記號欄 and v}
    return 出

def 該問(名: str, 有: set) -> bool:
    t = 叫誰().get(名)
    return t is None or t['底'] + sum((t['分'].get(x, 0) for x in 有)) >= t['門']

def 哪個字(行: str) -> int | None:
    m = re.search('\\S@(\\d+)$', 語.拆(行)[1]['原句']) if _種(行) == '不懂' else None
    return int(m[1]) if m else None

def _讀得懂(p: dict, 記: dict) -> bool:
    if any((記['誰'] == x['詞'] and 記.get('底是', '') in x['底是'] for x in p.get('整句給我', ()))):
        return True
    層 = lambda w: {a: int(b) for a, b in re.findall('(\\w+) v(\\d+)', w)}
    要, 有, 缺 = (層(記['版']), 層(p.get('讀到', '')), p.get('讀到', '').partition('缺 ')[2].split('、'))
    return 記['誰'] not in 缺 and all((有.get(k, 0) >= v for k, v in 要.items()))

@lru_cache(1)
def _入口():
    if importlib.util.find_spec('概念.通用詞入口') is None:
        return None
    return importlib.import_module('概念.通用詞入口')

def _交棒(名: str, p: dict, b: 桌) -> dict:
    出 = {}
    for k, (行們, 記們) in b.換.items():
        不會 = [x['誰'] for x in 記們 if x.get('部件') != 名 and (not _讀得懂(p, x))]
        b.路.append((名, k, '交棒' if 不會 else '整句', '、'.join(不會)))
        if 不會:
            出[k] = (行們, 記們)
    return 出

def _組回(名: str, 行們: list, 換: dict, b: 桌) -> list:
    出, 口 = ([(k, r) for k, r in 行們 if k not in 換], _入口())
    for k, (_, 記們) in 換.items():
        if (這句 := [r for j, r in 行們 if j == k]):
            好, 錯 = 口.組(這句, 記們, b.基本[k - 1])
            出 += [(k, 語.行('不懂', 名, 錯[0], ''))] if 錯 else [(k, r) for r in 好]
    return 出

def _叫(p: dict, 句們, b: 桌, 答覆=(), 換=None) -> tuple:
    檔, 名 = p['讀'].split(':')
    模 = importlib.import_module(檔)
    if p['收'] == '前行':
        return ([(0, r) for r in getattr(模, 名)(b.句行())], False)
    讀 = getattr(模, '讀全', None) if p['收'] == '整題' else None
    讀 = 讀 or getattr(模, 名)
    參 = list(inspect.signature(讀).parameters)
    多 = {'前行': [r for _, _, r in b.行]} if '前行' in 參 else {}
    if 答覆:
        多['答覆'] = list(答覆)
    抄 = [list((換 or {}).get(k, (x,))[0]) for k, x in enumerate(b.基本, 1)]
    收行 = 參[0].startswith('行們')
    if p['收'] == '整題':
        return ([(0, r) for r in 讀(抄 if 收行 else list(句們), **多)], not 收行)
    if 收行:
        return ([(k, r) for k, 行 in enumerate(抄, 1) for r in 讀(行, **多)], False)
    return ([(k, r) for k, (句, 行) in enumerate(zip(句們, 抄), 1) for r in (讀(句, 行們=行, **多) if '行們' in 參 else 讀(句, **多))], True)

def _試叫(名: str, 句們, b: 桌, 答覆=()) -> tuple:
    try:
        p = 登記()['部件'][名]
        換 = _交棒(名, p, b) if b.換 and p['收'] != '前行' else {}
        行們, 舊 = _叫(p, 句們, b, 答覆, 換)
        return (_組回(名, [(_在哪句(k, r), r) for k, r in map(lambda x: (x[0], _成行(x[1])), 行們)], 換, b) if 換 else 行們, 舊)
    except Exception as e:
        return ([(0, 語.行('不懂', 名, *((str(e).replace('｜', ' '), getattr(e, '哪個字', '')) if '不懂' in type(e).__name__ else (f'當掉了 {type(e).__name__}', str(e)[:60].replace('｜', ' ')))))], False)

def _收(b: 桌, 名: str, 行們: list, 放: list, 帳: 行帳) -> None:
    表 = 登記()
    for k, r in ((k, _成行(r)) for k, r in 行們):
        帳.記(名, k, r)
        (放 if _種(r) in (*表['部件'][名]['寫'], *表['都能寫']) and (not _該讓(r)) else b.退的).append((名, k, r))

def _補空(b: 桌, 句們, 名們: list, 補, 用得到, 帳: 行帳) -> None:
    for 名 in 名們:
        答覆 = []
        for k, r in [(k, r) for 誰, k, r in b.行 if 誰 == 名 and _種(r) == '空' and (用得到 is None or 用得到(r))]:
            候, d = (補(r, k, b), _格(r))
            們 = ' '.join((h for h, _ in 候))
            行 = 語.行('填', d['代號'], *候[0], 們, '傳行') if len(候) == 1 else 語.行('未定', d['代號'], 們, '傳行', 句們[k - 1] if k else '')
            帳.記('傳行', k, 行)
            b.推理.append((名, k, 行))
            if len(候) == 1:
                答覆.append((k, 行))
        if 答覆:
            _收(b, 名, _試叫(名, 句們, b, 答覆)[0], b.推的, 帳)

def 傳(句們: list, 順序=None, 基本們=None, 補=None, 用得到=None, 只開=None) -> 桌:
    import 基本
    表 = 登記()
    帳 = _現在這題[-1] if _現在這題 else 行帳()
    b = 桌([基本.讀(s) for s in 句們] if 基本們 is None else [list(x) for x in 基本們])
    if (口 := _入口()):
        b.換 = {k: 果 for k, x in enumerate(b.基本, 1) if (果 := 口.拆(list(x)))}
    for 輪 in sorted({p['輪'] for p in 表['部件'].values()}):
        們, 收 = ([k for k, p in 表['部件'].items() if p['輪'] == 輪 and (只開 is None or k in 只開)], {})
        for 名 in sorted(們, key=lambda k: 順序.index(k) if 順序 else 0):
            收[名] = _試叫(名, 句們, b)
        for 名 in 們:
            行們, 舊 = 收[名]
            if 舊:
                b.舊接法.append(名)
            _收(b, 名, 行們, b.行, 帳)
        if 補:
            _補空(b, 句們, 們, 補, 用得到, 帳)
    return b
