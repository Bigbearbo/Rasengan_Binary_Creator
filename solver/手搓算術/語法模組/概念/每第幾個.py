# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 數詞
import 螺旋語 as 語
我 = '每第幾個'

class 不會(ValueError):
    pass

def 第幾(字: str):
    return 2 if 字.lower() == 'other' else 數詞.第幾.get(字.lower())

def 找(行們) -> list:
    位們 = {d['位'] for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個'}
    接著 = [(m['號'], 第幾(m['修']), m['修'], m['位']) for m in 語.取欄(行們, '修')] + [(m['跟'], int(m['值']), m['原字'], m['位']) for m in 語.取欄(行們, '數') if m['怎麼跟'] == '第幾' and m['值'].isdigit()]
    return [(n['跟'], k, f"{n['原字']} {字}".lower()) for n in 語.取欄(行們, '數') if n['位'] in 位們 for 號, k, 字, 位 in 接著 if 號 == n['跟'] and k and (k > 1) and (int(位) == int(n['位']) + len(n['原字']) + 1)]

class _句:

    def __init__(self, 行們, 第幾句):
        self.行們, self.第幾句 = (行們, 第幾句)
        self.詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
        self.字 = {d['號']: d['原形'].lower() for 種 in ('詞', '字') for d in 語.取欄(行們, 種)}
        self.動 = {d['號']: d for d in 語.取欄(行們, '動')}
        self.類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
        self.角 = 語.取欄(行們, '角')
        self.數 = 語.取欄(行們, '數')
        self.用的 = [n for n in self.數 if n['怎麼跟'] == '第幾' and 找(行們)]

    def 樣(self, 號) -> set:
        return {m['修'].lower() for m in 語.取欄(self.行們, '修') if m['號'] == 號 and (not 第幾(m['修']))}

    def 誰(self, 動, *角色) -> list:
        return [r['誰'] for r in self.角 if r['號'] == 動 and r['角色'] in 角色]

    def 變成(self, 動) -> set:
        return {self.動[動]['原形'], *self.誰(動, '變成'), *(m['修'].lower() for m in 語.取欄(self.行們, '修') if m['號'] == 動)}

    def 幾個(self, 號):
        值 = [n for n in self.數 if n['跟'] == 號 and re.fullmatch('\\d+(?:[./]\\d+)?', n['值'])]
        if len(值) != 1:
            return None
        self.用的.append(值[0])
        return F(值[0]['值'])

    def 說(self, 哪裡, k, 名) -> str:
        return 語.行('輪', 哪裡, k, 名, ' '.join((n['值'] for n in self.用的)), ' '.join((f"{n['位']}@{self.第幾句}" for n in self.用的)))

def _是它(句: _句, 號, 名: str, 樣: set) -> bool:
    return 號 in 句.詞 and 句.詞[號]['原形'] == 名 and (句.樣(號) == 樣)

def _特殊的(句: _句, 號) -> dict:
    動們 = [v for v in 句.動 if 號 in 句.誰(v, '主', '受', '到', '給', '每')]
    if len(動們) != 1 or len(句.動) != 1 or 句.動[動們[0]]['情形'] != '發生':
        raise 不會('每第幾個怎麼了，沒讀懂')
    v = 動們[0]
    if (多 := [d['原字'] for h, d in 句.詞.items() if h != 號 and h not in [*句.誰(v, '主', '受', '樣', '到'), *句.誰(號, '處', '屬', '內')]]):
        raise 不會(f"{'、'.join(多)} 沒讀到")
    受 = [x for x in 句.誰(v, '受') if x != 號 and x in 句.詞]
    if 句.類.get(v) == '是':
        if len(受) == 1 and 句.詞[受[0]]['型別'] == '錢':
            if (價 := 句.幾個(受[0])) is None:
                raise 不會('特價多少錢沒讀到')
            return {'價': 價}
        樣 = [x for x in 句.誰(v, '樣') if x in 句.字]
        if len(樣) != 1:
            raise 不會('每第幾個是什麼樣，沒讀懂')
        if 句.字[樣[0]] == 'price':
            if (折 := 句.幾個(樣[0])) is None or not 0 < 折 < 1:
                raise 不會('特價多少錢沒讀到')
            return {'打折': 折}
        return {'價': F(0), '是': {'free'}} if 句.字[樣[0]] == 'free' else {'是': {句.字[樣[0]]}}
    if 號 in 句.誰(v, '受') and (not 受) and (not [x for x in 句.誰(v, '主') if x in 句.詞]):
        return {'是': 句.變成(v)}
    if len(受) != 1 or 句.詞[受[0]]['型別'] == '錢' or (幾 := 句.幾個(受[0])) is None:
        if 句.詞[號]['型別'] == '時間' and len(受) < 2 and all((句.詞[x]['單複'] == '單' for x in 受)):
            return {'做': 句.動[v]['原形']}
        raise 不會('每第幾個拿到什麼，沒讀懂')
    if 句.類.get(v) == '有' and 句.詞[號]['型別'] not in ('人', '動物'):
        raise 不會(f"別的 {句.詞[號]['原字']} 有沒有 {句.詞[受[0]]['原字']}，沒說")
    return {'物': 句.詞[受[0]]['原形'], '樣': 句.樣(受[0]), '幾個': 幾, '做': 句.動[v]['原形']}

def _總共(句們: list, 名: str, 樣: set) -> F:
    有 = [(s, h) for s in 句們 for h in s.詞 if _是它(s, h, 名, 樣) and any((n['跟'] == h and n['值'].isdigit() and (n['原字'].lower() not in 數詞.冠) for n in s.數))]
    if len(有) != 1:
        raise 不會(f"一共有幾個 {名}，{('說了不只一次' if 有 else '沒說')}")
    s, h = 有[0]
    if any((句情['情形'] != '發生' for 句情 in s.動.values() if s.第幾句 != 句們[-1].第幾句)):
        raise 不會(f'說有幾個 {名} 的那句不是已經有的')
    return s.幾個(h)

def _平常價(句們: list, 名: str, 樣: set) -> F:
    價們 = []
    for s in 句們:
        for v in s.動:
            主, 錢 = ([x for x in s.誰(v, '主') if _是它(s, x, 名, 樣)], [x for x in s.誰(v, '受') if x in s.詞 and s.詞[x]['型別'] == '錢'])
            if s.類.get(v) == '是' and 主 and (len(錢) == 1) and (s.幾個(主[0]) in (None, 1)):
                s.用的 = [n for n in s.用的 if n['跟'] != 主[0]]
                價們.append(s.幾個(錢[0]))
    if len(價們) != 1 or 價們[0] is None:
        raise 不會(f'平常一個 {名} 多少錢，沒說')
    return 價們[0]

def _問哪本(問: _句, 名: str, 樣: set, 特: dict) -> str:
    字們 = {*問.字.values()}
    if 字們 & {'left', 'more', 'fewer', 'less', 'than', 'each', 'per', 'every', 'average', 'both', 'neither', 'either'} or len(問.動) != 1:
        raise 不會('問的不是總共')
    v = next(iter(問.動))
    號, 沒 = (next((n['跟'] for n in 問.數 if n['值'] == 'x'), ''), 問.動[v]['情形'] == '沒做')
    if 問.字.get(號) == 'much':
        if {'價', '打折'} & {*特} and (問.類.get(v) == '是' or 問.動[v]['原形'] in ('pay', 'spend')) and (not 沒):
            return '錢'
        raise 不會('問多少錢，可是沒說價錢')
    if 號 not in 問.詞:
        raise 不會('問什麼沒讀懂')
    說的 = {問.字.get(x) for x in 問.誰(v, '受', '樣') if x != 號} - {None}
    if 號 in 問.誰(v, '受') and '是' in 特 and (問.類.get(v) != '是') and (not [x for x in 問.誰(v, '主') if x in 問.詞]):
        說的 |= 問.變成(v)
    這種 = 特.get('是', set()) | {特.get('物')} - {None}
    if 問.詞[號]['原形'] == 'time' and '做' in 特:
        if 問.動[v]['原形'] != 特['做'] or 沒:
            raise 不會('問的不是同一件事')
        return '特'
    if 問.詞[號]['原形'] == 名 and 樣 <= 問.樣(號) <= 樣 | 這種:
        if 說的 - 這種 or not (問.樣(號) - 樣 or 說的):
            raise 不會(f'問的是 {名}，沒說是哪一種')
        return '普' if 沒 else '特'
    if 問.詞[號]['原形'] == 特.get('物') and 問.樣(號) <= 特['樣'] and (not 沒) and (not {x for x in 說的 if x != 名}):
        return '送'
    raise 不會('問的不是這件事')

def 答(題: str) -> tuple:
    import 一輪事件
    import 基本
    import 題文正規
    句們 = [_句(基本.讀(x), k) for k, x in enumerate((x.strip() for x in 題文正規.切句(題) if x.strip()), 1)]
    中 = [(s, *x) for s in 句們[:-1] for x in 找(s.行們)]
    if not 中 or len(句們) < 2:
        return (None, '不歸它', [])
    if len(中) > 1 or 找(句們[-1].行們):
        return (None, '每第幾個說了不只一種', [])
    (特句, 號, k, 原字), 問 = (中[0], 句們[-1])
    名, 樣, 別句 = (特句.詞[號]['原形'], 特句.樣(號), [s for s in 句們 if s is not 特句])
    try:
        特 = _特殊的(特句, 號)
        帳 = _問哪本(問, 名, 樣, 特)
        總 = _總共(別句, 名, 樣)
        平 = _平常價(別句[:-1], 名, 樣) if 帳 == '錢' else None
    except 不會 as e:
        return (None, str(e), [])
    if 總.denominator != 1:
        return (None, '總共幾個不是整數', [])
    if (特句.詞[號]['型別'] == '時間' or 原字.endswith(' other')) and 總 % k:
        return (None, f"{原字} {特句.詞[號]['原字']}，{總} 個不是剛好幾輪，要看從哪一個算起，沒說", [])
    一輪 = [(k - 1, '普通', {'普': 1, '錢': 平 or 0}), (1, '特殊', {'特': 1, '送': 特.get('幾個', 0), '錢': 平 * 特['打折'] if 平 and '打折' in 特 else 特.get('價', 0)})]
    值, 表 = 一輪事件.算(一輪, int(總), 帳)
    if 值 is None:
        return (None, '模擬答不出來', [])
    return (str(值), '', [s.說(原字 if s is 特句 else '一共' if s.第幾句 != 問.第幾句 else '問', k if s is 特句 else 1, 名) for s in 句們 if s is 特句 or s.用的])
