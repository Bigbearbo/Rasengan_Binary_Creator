# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 數詞
import 螺旋語 as 語
from 事實種類 import 題目沒說
我 = '每第幾個'

class 不會(ValueError):
    pass

class 沒說(不會):
    pass

def 第幾(字: str):
    return 2 if 字.lower() == 'other' else 數詞.第幾.get(字.lower())

def 找(行們) -> list:
    位們 = {d['位'] for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個'}
    接著 = [(m['號'], 第幾(m['修']), m['修'], m['位']) for m in 語.取欄(行們, '修')] + [(m['跟'], int(m['值']), m['原字'], m['位']) for m in 語.取欄(行們, '數') if m['怎麼跟'] == '第幾' and m['值'].isdigit()]
    return [(n['跟'], k, f"{n['原字']} {字}".lower()) for n in 語.取欄(行們, '數') if n['位'] in 位們 for 號, k, 字, 位 in 接著 if 號 == n['跟'] and k and (k > 1) and (int(位) == int(n['位']) + len(n['原字']) + 1)]

def 找那個(行們) -> list:
    每 = {號 for 號, _, _ in 找(行們)}
    單的 = {d['號'] for d in 語.取欄(行們, '詞') if d['單複'] == '單'} - {n['跟'] for n in 語.取欄(行們, '數') if n['怎麼跟'] != '第幾'}
    return [(號, k, 字.lower()) for 號, k, 字 in [(m['號'], 數詞.第幾.get(m['修'].lower()), m['修']) for m in 語.取欄(行們, '修')] + [(m['跟'], int(m['值']), m['原字']) for m in 語.取欄(行們, '數') if m['怎麼跟'] == '第幾' and m['值'].isdigit()] if k and 號 in 單的 and (號 not in 每)]

class _句:

    def __init__(self, 行們, 第幾句):
        self.行們, self.第幾句 = (行們, 第幾句)
        self.詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
        self.字 = {d['號']: d['原形'].lower() for 種 in ('詞', '字') for d in 語.取欄(行們, 種)}
        self.動 = {d['號']: d for d in 語.取欄(行們, '動')}
        self.類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
        self.角 = 語.取欄(行們, '角')
        self.數 = 語.取欄(行們, '數')
        self.用的 = [n for n in self.數 if n['怎麼跟'] == '第幾' and (找(行們) or 找那個(行們))]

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
        if 值[0] not in self.用的:
            self.用的.append(值[0])
        return F(值[0]['值'])

    def 說(self, 哪裡, k, 名) -> str:
        return 語.行('輪', 哪裡, k, 名, ' '.join((n['值'] for n in self.用的)), ' '.join((f"{n['位']}@{self.第幾句}" for n in self.用的)))

def _是它(句: _句, 號, 名: str, 樣: set) -> bool:
    return 號 in 句.詞 and 句.詞[號]['原形'] == 名 and (句.樣(號) == 樣)

def _特殊的(句: _句, 號, 一次=False) -> dict:
    動們 = [v for v in 句.動 if 號 in 句.誰(v, '主', '受', '到', '給', '每', '時')]
    別動 = [v for v in 句.動 if v not in 動們]
    if len(動們) != 1 or 句.動[動們[0]]['情形'] != '發生' or any((_標價(句, v, 句.詞[號]['原形'], 句.樣(號), 號) is None and (not _其餘的(句, v)) and (not _天天(句, v, 句.詞[號]['原形'])) and (not 找得到(句, v)) for v in 別動)):
        raise 不會('每第幾個怎麼了，沒讀懂')
    v = 動們[0]
    if 一次 and any((r['誰'] == 號 and r['角色'] == '時' and (r['依據'].lower() not in ('on', 'in', '')) for r in 句.角)):
        raise 不會('說的是那之前、之後，不是那一個')
    if 一次 and 句.類.get(v) == '是' and (差 := [x for x in 句.誰(v, '量') if x in 句.詞 and 句.詞[x]['型別'] == '錢']):
        import 共用線_價目 as 價
        往 = {價._表['和差字']['向'].get(d['原字'].lower()) for d in 語.取欄(句.行們, '字') if d['號'] in {r['依據'] for r in 句.角 if r['號'] == v and r['角色'] == '量'}} - {None}
        if len(差) != 1 or len(往) != 1 or 'than' in 句.字.values() or ((多少 := 句.幾個(差[0])) is None):
            raise 不會('比平常貴多少、便宜多少，沒讀懂')
        return {'差': 多少 if 往 == {'more'} else -多少}
    if (多 := [d['原字'] for h, d in 句.詞.items() if h != 號 and h not in [*句.誰(v, '主', '受', '樣', '到'), *(句.誰(v, '久') if 句.詞[號]['型別'] == '時間' else []), *(附 := 句.誰(號, '處', '屬', '內')), *(x for 附的 in 附 for x in 句.誰(附的, '內')), *(x for 別 in 別動 for x in 句.誰(別, '主', '受', '樣', '久', '每'))]]):
        raise 不會(f"{'、'.join(多)} 沒讀到")
    受 = [x for x in 句.誰(v, '受') if x != 號 and x in 句.詞] or [x for x in 句.誰(v, '久') if x != 號 and x in 句.詞 and (句.詞[號]['型別'] == '時間')]
    if 句.詞[號]['型別'] == '時間' and _停了(句, v, 受):
        return {'停': 句.動[v]['原形']}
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
    if 號 in 句.誰(v, '受') and (not 受):
        return {'是': 句.變成(v)}
    if len(受) != 1 or (句.詞[受[0]]['型別'] == '錢' and 句.詞[號]['型別'] != '時間') or (幾 := 句.幾個(受[0])) is None:
        if 句.詞[號]['型別'] == '時間' and len(受) < 2 and all((句.詞[x]['單複'] == '單' for x in 受)):
            return {'做': 句.動[v]['原形']}
        raise 不會('每第幾個拿到什麼，沒讀懂')
    if 一次 and 句.類.get(v) == '有':
        return {'物': 句.詞[受[0]]['原形'], '樣': 句.樣(受[0]), '幾個': 幾, '做': 句.動[v]['原形'], '有': True}
    if 句.類.get(v) == '有' and 句.詞[號]['型別'] not in ('人', '動物', '時間') and (not any((n['跟'] == 受[0] and n['原字'].lower() in 數詞.冠 for n in 句.數))):
        raise 沒說(f"別的 {句.詞[號]['原字']} 有沒有 {句.詞[受[0]]['原字']}，沒說")
    return {'物': 句.詞[受[0]]['原形'], '樣': 句.樣(受[0]), '幾個': 幾, '做': 句.動[v]['原形']}

def _從哪個起(句: _句, 號, k: int) -> int:
    憑 = {r['依據'].lower() for r in 句.角 if r['誰'] == 號 and r['角色'] == '時'}
    if 'until' in 憑:
        raise 沒說(f"until 第 {k} 個 {句.詞[號]['原字']}，那一個算不算，沒說")
    return k + 1 if 'after' in 憑 else 0

def _之後(句: _句, 名: str) -> dict:
    if len(句.動) != 1:
        raise 不會('那之後怎麼了，沒讀懂')
    v = next(iter(句.動))
    if _停了(句, v, [x for x in 句.誰(v, '受') if x in 句.詞]):
        return {'停': 句.動[v]['原形']}
    if (天 := _天天(句, v, 名)):
        return {**天, '樣': set()}
    raise 不會('那之後怎麼了，沒讀懂')

def 找得到(句: _句, v) -> bool:
    return any((號 in 句.誰(v, '主', '受') for 號, _, _ in 找(句.行們)))

def _停了(句: _句, v, 受: list) -> bool:
    import 一輪事件
    from .一趟 import _是停
    return not 受 and (_是停(句.動[v]['原形'], 'v') or 一輪事件._有('停', 句.動[v]['原字'])) or (len(受) == 1 and _是停(句.詞[受[0]]['原形'], 'n'))

def _其餘的(句: _句, v) -> set:
    餘 = {d['號'] for d in 語.取欄(句.行們, '用處') if d['哪種'] == '其餘'}
    return {句.字[x] for x in 句.誰(v, '樣') if x in 句.字} if 句.類.get(v) == '是' and 餘 & {*句.誰(v, '主')} else set()

def _天天(句: _句, v, 名: str) -> dict:
    import 一輪事件
    第 = {號 for 號, _, _ in 找(句.行們)}
    if 句.動[v]['情形'] != '發生' or not any((x in 句.詞 and x not in 第 and (一輪事件._單(句.詞[x]['原形']) == 名) for x in 句.誰(v, '每'))):
        return {}
    做的 = [x for x in 句.誰(v, '受', '久') if x in 句.詞 and x not in 第]
    if 句.類.get(v) == '是' and any((句.詞[x]['型別'] == '錢' for x in 做的)):
        return {}
    if not 做的:
        return {'做': 句.動[v]['原形']}
    if len(做的) > 1 or (幾 := 句.幾個(做的[0])) is None:
        return {}
    return {'做': 句.動[v]['原形'], '物': 句.詞[做的[0]]['原形'], '幾個': 幾}

def _總共(句們: list, 名: str, 樣: set, 特們=()) -> F:
    有 = [(s, h) for s in 句們 for h in s.詞 if (s.第幾句, h) not in 特們 and _是它(s, h, 名, 樣) and any((n['跟'] == h and n['怎麼跟'] != '第幾' and n['值'].isdigit() and (n['原字'].lower() not in 數詞.冠) for n in s.數))]
    if not 有 and 名 == 'day':
        週 = [(s, h) for s in 句們 for h in s.詞 if s.詞[h]['原形'] == 'week' and s.幾個(h) is not None]
        if len(週) == 1:
            return 7 * next((F(n['值']) for n in 週[0][0].數 if n['跟'] == 週[0][1]))
    if len(有) != 1:
        raise 不會(f"一共有幾個 {名}，{('說了不只一次' if 有 else '沒說')}")
    s, h = 有[0]
    if any((句情['情形'] != '發生' for 句情 in s.動.values() if s.第幾句 != 句們[-1].第幾句)):
        raise 不會(f'說有幾個 {名} 的那句不是已經有的')
    return s.幾個(h)

def _標價(s: _句, v, 名: str, 樣: set, 特號=''):
    是它 = lambda x: x != 特號 and _是它(s, x, 名, 樣)
    錢們 = [x for x in s.誰(v, '受', '樣', '價') if x in s.詞 and s.詞[x]['型別'] == '錢']
    if len(錢們) != 1 or s.動[v]['情形'] != '發生':
        return None
    主 = s.誰(v, '主')
    if s.類.get(v) == '是' and any((是它(x) or (s.字.get(x) == 'price' and any(map(是它, s.誰(x, '內')))) for x in 主)):
        return 錢們[0]
    if s.類.get(v) in ('是', '做') and any(map(是它, [*s.誰(v, '每'), *s.誰(錢們[0], '每')])):
        return 錢們[0]
    if s.類.get(v) == '用錢換進來' and 錢們[0] in s.誰(v, '價') and s.誰(v, '每') and any(map(是它, s.誰(v, '受'))):
        return 錢們[0]
    return None

def _平常價(句們: list, 名: str, 樣: set, 特句, 號) -> F:
    價們 = [s.幾個(錢) for s in 句們 for v in s.動 if (錢 := _標價(s, v, 名, 樣, 號 if s is 特句 else ''))]
    if not 價們:
        from 同名 import 說樣子
        全名們 = {frozenset(多) for s in 句們 for h in s.詞 if s.詞[h]['原形'] == 名 and (多 := (s.樣(h) - 樣))}
        if len(全名們) == 1 and (not any(map(說樣子, (全名 := {*next(iter(全名們))})))):
            價們 = [s.幾個(錢) for s in 句們 for v in s.動 if (錢 := _標價(s, v, 名, 樣 | 全名, 號 if s is 特句 else ''))]
    if len(價們) != 1 or 價們[0] is None:
        raise 不會(f'平常一個 {名} 多少錢，沒說') if 價們 or any((d['型別'] == '錢' for s in 句們 if s is not 特句 for d in s.詞.values())) else 沒說(f'平常一個 {名} 多少錢，沒說')
    return 價們[0]

def _兩種(中: list, 句們: list) -> tuple:
    import 一輪事件
    from math import lcm
    問 = 句們[-1]
    try:
        特們 = [_特殊的(s, 號) for s, 號, _, _ in 中]
        名, 樣 = (中[0][0].詞[中[0][1]]['原形'], 中[0][0].樣(中[0][1]))
        種們 = [x.get('是', set()) | {x.get('物')} - {None} for x in 特們]
        if any((s.詞[號]['原形'] != 名 or s.樣(號) != 樣 for s, 號, _, _ in 中)) or not all(種們) or 種們[0] & 種們[1] or (len(問.動) != 1):
            raise 不會('兩種每第幾個，說的不是同一種東西')
        v = next(iter(問.動))
        號 = next((n['跟'] for n in 問.數 if n['值'] == 'x'), '')
        說的 = [問.字.get(x) for x in 問.誰(v, '受', '樣') if x != 號]
        各有 = len(說的) == 2 and all((any((w in 種 for w in 說的)) for 種 in 種們))
        都沒 = 'neither' in 問.字.values() or 問.動[v]['情形'] == '沒做'
        if 號 not in 問.詞 or 問.詞[號]['原形'] != 名 or 問.樣(號) != 樣 or (not (各有 or 說的 in (['both'], ['neither']))) or (問.動[v]['情形'] == '沒做' and 'neither' not in 問.字.values() and ('or' not in 問.字.values())):
            raise 不會('兩種每第幾個，問的不是都有、都沒有')
        總 = _總共(句們, 名, 樣, {(s.第幾句, 號) for s, 號, _, _ in 中})
    except 不會 as e:
        return (None, str(e), [])
    a, b = (中[0][2], 中[1][2])
    if 總.denominator != 1 or lcm(a, b) > 400:
        return (None, '排不成一輪', [])
    一輪 = [(1, '都有' if i % a == i % b == 0 else '都沒有' if i % a and i % b else '只有一種', {'都有': int(i % a == i % b == 0), '都沒有': int(bool(i % a and i % b))}) for i in range(1, lcm(a, b) + 1)]
    值, _ = 一輪事件.算(一輪, int(總), '都沒有' if 都沒 else '都有')
    if 值 is None:
        return (None, '模擬答不出來', [])
    出 = [s.說(原字, k, 名) for s, _, k, 原字 in 中]
    return (str(值), '', list(dict.fromkeys(出 + [s.說('一共', 1, 名) for s in 句們 if s.用的 and all((s is not x[0] for x in 中))])))

def _問哪本(問: _句, 名: str, 樣: set, 特: dict, 天: dict, 餘: set) -> str:
    字們 = {*問.字.values()}
    if 字們 & {'left', 'more', 'fewer', 'less', 'than', 'each', 'per', 'every', 'average', 'both', 'neither', 'either'} or len(問.動) != 1:
        raise 不會('問的不是總共')
    v = next(iter(問.動))
    號, 沒 = (next((n['跟'] for n in 問.數 if n['值'] == 'x'), ''), 問.動[v]['情形'] == '沒做')
    if 問.字.get(號) in ('much', 'money'):
        if 特.get('物') == 'dollar' and 問.動[v]['原形'] == 特['做'] and (not 沒):
            return '送'
        if {'價', '打折', '差'} & {*特} and (問.類.get(v) == '是' or 問.動[v]['原形'] in ('pay', 'spend')) and (not 沒):
            return '錢'
        raise 不會('問多少錢，可是沒說價錢')
    if 號 not in 問.詞:
        raise 不會('問什麼沒讀懂')
    說的 = {問.字.get(x) for x in 問.誰(v, '受', '樣') if x != 號} - {None}
    if 號 in 問.誰(v, '受') and '是' in 特 and (問.類.get(v) != '是'):
        說的 |= 問.變成(v)
    這種 = 特.get('是', set()) | {特.get('物')} - {None}
    if 問.詞[號]['原形'] == 名 and 天 and (問.動[v]['原形'] in (天['做'], 特.get('停'))) and (not 說的):
        return '特' if (問.動[v]['原形'] == 特.get('停')) != 沒 else '普'
    if 天 and 問.詞[號]['原形'] == 天.get('物') and (問.動[v]['原形'] == 天['做']) and (not 沒) and (not 說的):
        return '送'
    if '停' in 特:
        raise 不會('問的不是做了多少、做了幾天')
    if 問.詞[號]['原形'] == 名 and 餘 and (說的 or 問.樣(號) - 樣) and (說的 | 問.樣(號) - 樣 <= 餘):
        return '特' if 沒 else '普'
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
    if (一次 := (not 中 and (not 找那個(句們[-1].行們)))):
        中 = [(s, *x) for s in 句們[:-1] for x in 找那個(s.行們)]
    if not 中 or len(句們) < 2:
        return (None, '不歸它', [])
    if len(中) == 2 and (not 一次) and (not 找(句們[-1].行們)):
        return _兩種(中, 句們)
    if len(中) > 1 or 找(句們[-1].行們):
        return (None, '每第幾個說了不只一種', [])
    (特句, 號, k, 原字), 問 = (中[0], 句們[-1])
    名, 樣, 別句 = (特句.詞[號]['原形'], 特句.樣(號), [s for s in 句們 if s is not 特句])
    try:
        起 = _從哪個起(特句, 號, k) if 一次 and 特句.詞[號]['型別'] == '時間' else 0
        特 = _之後(特句, 名) if 起 else _特殊的(特句, 號, 一次)
        天們 = [x for s in 句們[:-1] if not (起 and s is 特句) for v in s.動 if (x := _天天(s, v, 名))] if 特句.詞[號]['型別'] == '時間' and (not {'價', '打折', '差'} & {*特}) else []
        if len(天們) > 1 or ('停' in 特 and (not 天們)):
            raise 不會('平常天天做什麼，沒說清楚')
        天, 餘 = (天們[0] if 天們 else {}, {x for s in 句們[:-1] for v in s.動 for x in _其餘的(s, v)})
        做的人, 問的人 = ({s.字[x] for v in s.動 for x in s.誰(v, '主') if x in s.詞 and s.詞[x]['型別'] == '人' and ((s, x) != (特句, 號))} for s in (特句, 問))
        if 做的人 and 問的人 and (not 做的人 & 問的人):
            raise 不會(f"做的是 {'、'.join(做的人)}，問的是 {'、'.join(問的人)}")
        帳 = _問哪本(問, 名, 樣, 特, 天, 餘)
        if 一次 and 特.get('有') and (帳 == '送') and (_總共(句們, 名, 樣, {(特句.第幾句, 號)}) > 1) and (not any((d['原形'] == 特['物'] for s in 別句[:-1] for d in s.詞.values()))):
            raise 沒說(f"別的 {名} 有幾個 {特['物']}，沒說")
        if 一次 and (not (帳 == '錢' or 天 or 餘)):
            raise 不會(f'只說了 {原字} 那一個，別的沒說')
        總 = _總共(句們, 名, 樣, {(特句.第幾句, 號)})
        平 = _平常價(句們[:-1], 名, 樣, 特句, 號) if 帳 == '錢' else None
        if 天 and '停' not in 特 and ((天['做'], 天.get('物')) != (特.get('做'), 特.get('物'))):
            raise 沒說(f"{原字} 那天還 {天['做']} 不 {天['做']}，沒說")
        平量 = 天.get('幾個')
    except 沒說 as e:
        return (None, 題目沒說(str(e)), [])
    except 不會 as e:
        return (None, str(e), [])
    if 總.denominator != 1:
        return (None, '總共幾個不是整數', [])
    if not 一次 and (特句.詞[號]['型別'] == '時間' and (not 天) and (帳 != '錢') or 原字.endswith(' other')) and 總 % k:
        return (None, f"{原字} {特句.詞[號]['原字']}，{總} 個不是剛好幾輪，要看從哪一個算起，沒說", [])
    一輪 = [(k - 1, '普通', {'普': 1, '錢': 平 or 0, '送': 平量 or 0}), (1, '特殊', {'特': 1, '送': 特.get('幾個', 0), '錢': 平 * 特['打折'] if 平 and '打折' in 特 else 平 + 特['差'] if 平 and '差' in 特 else 特.get('價', 0)})]
    if 起:
        一輪 = [(n, *件[1:]) for n, 件 in zip((min(起 - 1, int(總)), max(int(總) - 起 + 1, 0)), 一輪) if n]
    值, 表 = 一輪事件.算(一輪, int(總), 帳, 重複=not 一次)
    if 值 is None:
        return (None, '模擬答不出來', [])
    return (str(值), '', [s.說(原字 if s is 特句 else '一共' if s.第幾句 != 問.第幾句 else '問', k if s is 特句 else 1, 名) for s in 句們 if s is 特句 or s.用的])

def 照題(題: str) -> str:
    if 'very ' not in 題:
        return 題
    import 基本
    import 題文正規
    from 詞形通用 import 生
    原句 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(原句) < 3:
        return 題
    句們 = [_句(基本.讀(x), k) for k, x in enumerate(原句, 1)]
    中 = [(i, *x) for i, s in enumerate(句們[:-1]) for x in 找(s.行們)]
    if len(中) != 1 or 中[0][0] > 1:
        return 題
    i, 號 = 中[0][:2]
    特, 後 = (句們[i], 句們[i + 1:])
    字 = {d['號']: d['原字'].lower() for d in 語.取欄(特.行們, '字')}
    樣們 = [字[d['誰']] for d in 語.取欄(特.行們, '角') if d['角色'] == '樣' and d['誰'] in 字 and (號 in 特.誰(d['號'], '主'))]
    樣們 = 樣們 or [w for v in 特.動 if 號 in 特.誰(v, '主', '受') for w in 特.變成(v)]
    名 = 特.詞[號]['原形']
    說的 = [(s, h) for s in 後 for h, d in s.詞.items() if d['原形'] == 名]
    if len(樣們) != 1 or not 後[:-1] or (not 說的) or any((樣們[0] not in s.樣(h) for s, h in 說的)) or any((d['哪種'] == '其餘' for s in 後 for d in 語.取欄(s.行們, '用處'))):
        return 題
    幾, *_ = 答(' '.join([*原句[:i + 1], f"How many {生(名, 'n', '複')} are {樣們[0]}?"]))
    return ' '.join([f"There are {幾} {樣們[0]} {生(名, 'n', '複')}.", *原句[i + 1:]]) if 幾 else 題
