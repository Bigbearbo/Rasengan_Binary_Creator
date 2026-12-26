# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 事實_做量
import 文法部件
import 移轉部件
import 詞形
import 每句出事實
import 單位換算
import 數詞
import 螺旋語 as 語
from 基本 import 查
from 基本.共用 import 表 as 登記表
from 常識 import 問值
from 讀者寫行 import 一句, 名字, 少, 數字
from 是誰的 import 只是弄一弄 as 弄一弄
from . import 升降 as 升降的
from . import 比較 as 比
from .比較 import 字表 as 比較字
from . import 附加費
from . import 配多少 as 配的
from .每一個裡面 import 字表 as 每份的字, 是一份的那格
from . import 價錢 as 價錢的
我 = '行成事實'
_當作的數 = '91'
_比的字 = ('than', 'as', 'many', 'much', 'more', 'fewer', 'less', 'times', 'twice')
_時候的話 = {'at first': '起初', 'in the beginning': '起初', 'at the beginning': '起初', 'at the very beginning': '起初', 'from the beginning': '起初', 'at the start': '起初', 'to begin with': '起初', 'to start with': '起初', 'in the end': '現在', 'at the end': '現在', 'now': '現在', 'currently': '現在'}
_每的字 = ('each', 'every', 'per')
_現在的字 = ('now', 'currently', 'away')
_得, _失 = (('拿到', '用錢換進來', '做出'), ('交出去', '用錢換出去', '用掉'))
_算數的 = ('發生', '沒說')
_起頭 = ('start', 'begin')
_量得到 = ('長', '寬', '高', '邊', '周長', '面積')
_尺寸的字 = ('long', 'wide', 'tall', 'high', 'deep', 'length', 'width', 'height', 'side', 'sides', 'perimeter', 'area', 'square')
_合計的字 = ('total', 'altogether', 'all', 'together', 'combined')

class _不懂(Exception):
    pass

def _合做的當一個(句: str, 行: list) -> tuple:
    角, 詞 = (語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')})
    有的 = {d['號'] for d in 語.取欄(行, '類') if d['類'] in ('有', '是')}
    if any((d['值'] == 'x' for d in 語.取欄(行, '數'))):
        for 動 in {d['號'] for d in 角 if d['角色'] == '共'} - 有的:
            主 = sorted((d['誰'] for d in 角 if d['號'] == 動 and d['角色'] == '主'), key=lambda h: int(詞[h]['位']) if h in 詞 else -1)
            if len(主) > 1 and all((h in 詞 and 詞[h]['型別'] == '人' for h in 主)):
                起, 迄 = (int(詞[主[0]]['位']), int(詞[主[-1]]['位']) + len(詞[主[-1]]['原字']))
                後 = {(動, h) for h in 主[1:]}
                留 = [x for x in 行 if not (語.種類(x) == '角' and (d := 語.取欄([x], '角')[0]) and (d['角色'] == '主') and ((d['號'], d['誰']) in 後)) and 語.種類(x) != '並列']
                return (留, {主[0]: 名字(起, 句[起:迄])})
    return (行, {})

def _除了寫成一種(行們: list) -> list:
    角, 數 = (語.取欄(行們, '角'), 語.取欄(行們, '數'))
    for r in (r for r in 角 if r['角色'] == '除外'):
        n = next((n for n in 數 if n['跟'] == r['誰'] and re.fullmatch('\\d+', n['值']) and (n['怎麼跟'] in ('省略', '幾個'))), None)
        全 = next((x for x in 數 if x['跟'] == r['號'] and x['值'] == 'all'), None)
        if not n or not 全:
            continue
        代 = {d['號'] for d in 語.取欄(行們, '代') if d['位'] and int(全['位']) < int(d['位']) < int(n['位'])}
        出 = []
        for x in 行們:
            種, d = (語.種類(x), 語.拆(x)[1] if 語.種類(x) in ('數', '角', '疑', '沒讀') else {})
            if 種 == '數' and d['位'] == 全['位'] or (種 == '角' and d['角色'] == '除外' and (d['誰'] == r['誰'])) or (種 in ('疑', '沒讀') and d.get('號') in {*代, r['誰']}):
                continue
            出.append(語.改(x, 跟=r['號'], 怎麼跟='除了') if 種 == '數' and d['位'] == n['位'] else x)
        return 出
    return 行們

class _料:

    def __init__(self, 句: str, 只開=None):
        import 接基本行
        from . import 傳行
        self.句, (self.行, self.合) = (句, _合做的當一個(句, _除了寫成一種(list(接基本行.基本行(句)))))
        發 = [語.改(x, 值=_當作的數) if 語.種類(x) == '數' and 語.拆(x)[1]['值'] == 'x' else x for x in self.行]
        self.桌 = 傳行.傳([句], 基本們=[發], 只開=只開)
        取 = lambda 種: 語.取欄(self.行, 種)
        self.詞 = {d['號']: d for d in 取('詞') if d['位'] != ''}
        self.代 = {d['號']: d for d in 取('代')}
        self.字 = {d['號']: d for d in 取('字') if d['位'] != ''}
        self.動 = {d['號']: d for d in 取('動') if d['位'] != ''}
        self.類行 = 取('類')
        self.類 = {d['號']: d['類'] for d in self.類行}
        self.旁 = [(int(d['位']), int(d['位']) + len(d['原字'])) for d in 取('旁') if d['位'] != '']
        self.角, self.數, self.修 = (取('角'), [d for d in 取('數') if d['位'] != ''], 取('修'))

    def 說數量(self) -> bool:
        return any((d['怎麼'] == '均分' for d in self.桌.取('每份'))) or (bool(self.桌.取('進出') or self.桌.取('成') or _全沒做的(self) or self.桌.取('來回') or any((d['型'] in ('倍', '沒變') for d in self.桌.取('升降'))) or self.只說變了()) or any((d['原字'].lower() not in ('a', 'an', 'the') for d in self.數)) or bool(re.search('\\d', self.句)) or any((類 in _得 + _失 and (not self.在旁邊(號)) and (not self.平常做的(號)) for 號, 類 in self.類.items())) or any((d['角色'] == '比' for d in self.角)) or bool(查.用處的字('其餘', '全部', '比多少', '又一份') & {w.lower() for w in re.findall('[A-Za-z]+', self.句)}))

    def 只說變了(self) -> bool:
        return any((d['型'] == '沒說' and {**self.詞, **self.字}.get(d['量'], {}).get('原字', '').lower() in ('number', 'count', 'total', 'amount') for d in self.桌.取('升降')))

    def 平常做的(self, 動) -> bool:
        return 動 in self.動 and self.動[動]['時態'] == '現在' and (self.動[動]['情形'] == '發生') and (not any((d['號'] == 動 and d['角色'] not in ('主', '處', '時', '變成') and (not (d['角色'] == '為' and self.在旁邊(d['誰']))) for d in self.角))) and (not any((d['號'] == 動 for d in self.修)))

    def 首動(self) -> str:
        return min(self.動.values(), key=lambda v: int(v['位'] or 10 ** 6))['號'] if self.動 else ''

    def 誰(self, 動, 色) -> list:
        return [d['誰'] for d in self.角 if d['號'] == 動 and d['角色'] == 色]

    def 在旁邊(self, 號) -> bool:
        位 = next((int(d[號]['位']) for d in (self.詞, self.字, self.動, self.代) if 號 in d), None)
        return 位 is not None and any((a <= 位 < b for a, b in self.旁))

    def 是主人的(self, 屬) -> bool:
        return any((d['誰'] == 屬['號'] and d['角色'] == '受' and (self.類.get(d['號']) in _失) and (len(self.誰(d['號'], '主')) == 1) for d in self.角)) or not any((k.startswith('人') for k in self.詞))

    def 起迄(self, 號) -> tuple:
        d = self.詞[號]
        迄, 起 = (int(d['位']) + len(d['原字']), int(d['位']))
        多大 = {int(m['位']) for n in self.數 if n['跟'] == 號 and n['怎麼跟'] == '修' and (m := (_多大(self, 號, n['值']) or [None, None])[1]) and 單位換算.單位(m['修'])}
        for m in sorted(((int(m['位']), m['修']) for m in self.修 if m['號'] == 號 and m['位'] and ('量詞' not in m.values())))[::-1]:
            if m[0] in 多大:
                break
            if m[0] + len(m[1]) == 起 - 1 and m[1].lower() not in _比的字 and (not (m[1].lower() == 'another' and any((x['物'] == 號 and x['值'] == '1' for x in self.桌.取('進出'))))):
                起 = m[0]
        if (n := self.編號(號)):
            迄 = int(n['位']) + len(n['原字'])
        if (n := self.面額(號)):
            起 = int(n['位'])
        return (起, 迄)

    def 是其餘(self, 號) -> bool:
        return 號 in self.詞 and (self.詞[號]['原形'].lower() in 查.用處的字('其餘') and (not self.誰(號, '內')) or (not self.跟的數(號) and any((m['號'] == 號 and m['修'].lower() in 查.用處的字('其餘') for m in self.修))))

    def 面額(self, 號):
        d = self.詞.get(號, {})
        們 = [n for n in self.數 if n['跟'] == 號 and n['怎麼跟'] == '修'] if d.get('原形') in 查.鈔票() else []
        return 們[0] if len(們) == 1 and 們[0]['值'] in 登記表()['鈔票的面額'] else None

    def 放進(self, 動) -> list:
        箱 = self.誰(動, '處') or self.誰(動, '到') if self.類.get(動) == '放' else self.誰(動, '到') if any((r['號'] == 動 and '看情況' in r['依據'] for r in self.類行)) else []
        return 箱 if len(箱) == 1 and 箱[0] in self.詞 and (self.詞[箱[0]]['型別'] == '容器' or self.編號(箱[0])) else []

    def 流過的箱(self, 動, 單) -> tuple:
        import 單位換算
        裝得了 = lambda x: x in self.代 and self.代[x]['原字'].lower() == 'it' and bool(單位換算.倍(單, 'liter')) or (x in self.詞 and (self.詞[x]['型別'] == '容器' or self.編號(x) or (單位換算.倍(單, 'liter') and (not self.會做事(x)))))
        到, 從 = (self.誰(動, '到'), self.誰(動, '從'))
        看情況 = any((r['號'] == 動 and '看情況' in r['依據'] for r in self.類行))
        if len(到) == 1 and (not 從) and 裝得了(到[0]) and (看情況 or self.類.get(動) == '移動'):
            return (到[0], '進')
        if len(從) == 1 and (not 到) and 裝得了(從[0]) and (看情況 or self.類.get(動) in ('移動', '用掉')):
            return (從[0], '出')
        return (箱[0], '進') if (箱 := self.放進(動)) else ('', '')

    def 編號(self, 號):
        d = self.詞[號]
        return next((n for n in self.數 if n['跟'] == 號 and n['怎麼跟'] == '編號' and (int(n['位']) == int(d['位']) + len(d['原字']) + 1)), None)

    def 字起迄(self, 號) -> tuple:
        if 號 in self.詞:
            return self.起迄(號)
        return (int(self.字[號]['位']), int(self.字[號]['位']) + len(self.字[號]['原字']))

    def 會做事(self, 號) -> bool:
        return self.代[號]['原字'].lower() != 'it' if 號 in self.代 else self.詞.get(號, {}).get('型別') in ('人', '一群人', '動物')

    def 照原句(self, d) -> str:
        位 = int(d['位'])
        if self.句[位:位 + len(d['原字'])] == d['原字']:
            return d['原字']
        m = re.match('[A-Za-z]+', self.句[位:])
        if not m:
            raise _不懂(d['原字'])
        return m[0]

    def 跟的數(self, 號):
        return next((d for d in self.數 if d['跟'] == 號), None)

class _寫:

    def __init__(self, 料: _料):
        self.料, self.筆, self.用過, self.說過的動 = (料, 一句(料.句, 我), set(), set())
        self.付過的 = set()
        有 = {n.位 for n in self.筆.數}
        self.筆.數 = sorted([*self.筆.數, *(數字(int(d['位']), d['原字'], d['值']) for d in 料.數 if int(d['位']) not in 有 and (not 查.數是(d, '一個')) and re.fullmatch('[\\d./]+|x', d['值']))], key=lambda n: n.位)
        self.空的 = {}
        self.比到 = -1
        self.時話 = [(m.start(), m[0]) for 話 in _時候的話 for m in re.finditer(f'\\b{話}\\b(?! of)', 料.句, re.I)]
        self.時 = _時候的話[self.時話[0][1].lower()] if len(self.時話) == 1 else ''
        self.件 = {}
        self.段時 = {}
        self.做的x = set()
        self.容量的 = set()
        self.繞著 = set()
        self.說過幾點 = set()
        self.哪一點的 = set()
        self.那時, self.同時, self.說過歲數 = ({}, set(), set())
        self.量的 = set()
        self.每過 = False

    def 說過時候(self, 疑: str) -> bool:
        d = self.料.字.get(語.拆(疑)[1]['號'])
        return bool(d) and '沒讀到' in 疑 and any((p <= int(d['位']) < p + len(話) for p, 話 in self.時話))

    def 數(self, d):
        位 = int(d['位'])
        if 位 in self.用過:
            raise _不懂(f"{d['原字']} 要入帳兩次")
        n = next((n for n in self.筆.數 if n.位 == 位), None)
        self.用過.add(位)
        if d['值'] in _幾個沒說:
            return self.筆.空('數', 位, d['原字'])
        if d['原字'].lower() in ('a', 'an') or (n is not None and n.值 is None and (d['原字'].lower() in 查.用處的字('沒說幾個'))):
            return self.筆.空('數', 位, d['原字'])
        if n is None or n.值 is None:
            raise _不懂(d['原字'])
        if d['值'] == '1' and d['怎麼跟'] == '其中' and (n.字.lower() == 'one'):
            return self.筆.空('數', 位, d['原字'])
        if d['值'].startswith('-') and d['值'][1:2].isdigit():
            return n._replace(值=d['值'])
        return n

    def 就一個(self, 號, 數=None):
        位, 字 = (int(數['位']), 數['原字']) if 數 else next(((int(m['位']), m['修'] if int(m['位']) else m['修'].capitalize()) for m in self.料.修 if m['號'] == 號 and m['修'].lower() == 'another'), (int(self.料.詞[號]['位']), self.料.詞[號]['原字']))
        return self.筆.空('數', 位, 字)

    def 再一筆(self, 數) -> tuple:
        起, 迄, 又字 = (int(數['位']), int(數['位']) + len(數['原字']), 查.用處的字('又一份'))
        們 = {(int(d['位']), d['原字']) for d in self.料.字.values() if d['位']} | {(int(m['位']), m['修']) for m in self.料.修 if m['位']}
        if 數['值'] == 'x':
            又字 = {*又字, 'fewer', 'less'}
        return tuple((名字(p, self.料.句[p:p + len(w)]) for p, w in sorted(們) if w.lower() in 又字 and (p == 迄 + 1 or p + len(w) + 1 == 起)))

    def 用字(self, 們, 說: str) -> None:
        for x in _字們(self.料.句, 們):
            self.筆.用到(說, x.位, x.位 + len(x.字))

    def 人(self, 號: str, 缺='人'):
        料 = self.料
        if 號 in ('外', '空', '沒寫', ''):
            return '外' if 號 == '外' else self.筆.空('人')
        if 號 in 料.合:
            if 號 not in self.空的:
                self.空的[號] = self.筆.空('人', 料.合[號].位, 料.合[號].字)
                self.用字(_合計的字, '合起來')
            return self.空的[號]
        if 號 in 料.代:
            if 號 not in self.空的:
                self.空的[號] = self.筆.空(缺, int(料.代[號]['位']), 料.代[號]['原字'])
            return self.空的[號]
        if 料.字.get(號, {}).get('原字', '').lower() == 'here':
            self.用字(('here',), '在這裡')
            return self.筆.空('人')
        if 號 not in 料.詞:
            raise _不懂(號)
        return self.筆.名(*料.起迄(號))

    def 一包(self, 號: str):
        料 = self.料
        內 = 料.誰(號, '內') if 料.詞.get(號, {}).get('型別') != '錢' else []
        if 號 in 料.詞 and len(內) == 1 and (內[0] in 料.詞):
            (起, 迄), (起二, 迄二) = (料.起迄(號), 料.起迄(內[0]))
            if 料.句[迄:起二] == ' of ':
                return self.筆.名(起, 迄二)
        return self.物(號)

    def 物(self, 號: str):
        if self.料.詞.get(號, {}).get('原形') in ('one', 'ones'):
            raise _不懂(f"{self.料.詞[號]['原字']} 是哪一種東西")
        if 號 in self.料.代:
            代, 內 = (self.料.代[號], self.料.誰(號, '內'))
            尾 = int(代['位']) + len(代['原字'])
            if 代['線索'].startswith('量詞') and len(內) == 1 and (內[0] in self.料.詞) and (self.料.起迄(內[0])[0] == 尾):
                return self.筆.名(int(代['位']), self.料.起迄(內[0])[1])
            if 代['線索'].startswith('量詞') and any((r['誰'] == 號 and 是一份的那格(查.查行(self.料.行), r) for r in self.料.角)):
                return self.筆.名(int(代['位']), 尾)
            return self.筆.空('東西', int(代['位']), 代['原字'])
        if 號 not in self.料.詞:
            raise _不懂(號 or '沒寫是什麼東西')
        if self.料.詞[號]['原字'].lower() == 'ones':
            raise _不懂('ones 是哪一種')
        if self.料.是其餘(號):
            if self.料.詞[號]['原形'].lower() in 查.用處的字('其餘'):
                return self.筆.空('東西', int(self.料.詞[號]['位']), self.料.詞[號]['原字'])
        return self.筆.名(*self.料.起迄(號))

def _字們(句: str, 要的) -> list:
    return [名字(m.start(), m[0]) for m in re.finditer('[A-Za-z]+', 句) if m[0].lower() in 要的]

def _每字們(料) -> list:
    出 = [名字(int(d['位']), d['原字']) for d in 料.數 if 查.數是(d, '每一個')]
    出 += [名字(int(料.字[r['誰']]['位']), 料.字[r['誰']]['原字']) for r in 料.角 if r['角色'] == '每' and r['誰'] in 料.字]
    return 出 + [x for x in _字們(料.句, _每的字) if x.位 not in {y.位 for y in 出}]

def _在(位: str) -> str:
    return 位.rsplit('@', 1)[-1]

def _沒做(寫, d) -> None:
    from 字義 import 沒有人
    料, 動 = (寫.料, 寫.料.動[d['動號']])
    數們 = [n for n in 料.數 if n['位'] == _在(d['依據'])] + [n for 錢 in 料.誰(d['動號'], '價') for n in 料.數 if n['跟'] == 錢]
    格 = lambda 號: '無' if 號 in ('外', '沒寫', '空', '') or 號 in 料.字 or (號 in 料.詞 and 沒有人(料.詞[號]['原字'])) else 寫.人(號) if 號 in 料.代 else 寫.一包(號)
    賣 = d['來'] not in ('外', '沒寫', '空', '')
    沒 = [n for n in 料.數 if n['值'] in ('no', 'none') and n not in 數們 and (int(n['位']) not in 寫.用過)]
    寫.用過 |= {int(n['位']) for n in 沒}
    依 = (*(寫.數(n) for n in 數們 if not 查.數是(n, '一個')), *(寫.筆.名(int(n['位']), int(n['位']) + len(n['原字'])) for n in 沒 if any((x.位 == int(n['位']) for x in 寫.筆.數))))
    依 += tuple((寫.筆.名(int(w['位']), int(w['位']) + len(w['原字'])) for n in 沒 for w in 料.字.values() if int(w['位']) == int(n['位']) + len(n['原字']) + 1))
    依 += tuple((寫.筆.名(*在) for 在 in _換掉的字(料, d['動號'])))
    動的 = 料.誰(d['動號'], '主')
    其中 = bool(數們) and (數們[0]['怎麼跟'] == '其中' or (d['物'] in 料.代 and 數們[0]['跟'] in 料.詞) or 數們[0]['跟'] in 動的 or (動的 == ['空']))
    性質 = {'沒發生': ''} if not 其中 else {'沒發生': '', '沒做的': 寫.筆.名(int(數們[0]['位']), int(數們[0]['位']) + len(數們[0]['原字']))}
    動格 = 寫.筆.名(int(動['位']), int(動['位']) + len(動['原字']))
    寫.筆.寫('做', 格(d['來'] if 賣 else d['去']), 動格, '無' if d['物'] in ('沒寫', '') else 寫.一包(d['物']), 格(d['去']) if 賣 else '無', 角色='沒做', 性質=性質, 依=依)
    _沒字(寫)
    for m in 料.修:
        if m['號'] == d['動號'] and m['位'] and (m['修'].lower() in d.get('動', '').split()):
            寫.筆.用到('沒做', int(m['位']), int(m['位']) + len(m['修']))
    寫.用字(('were', 'was', 'been', 'has', 'have', 'had', 'of', 'instead', 'rather', 'than'), '沒做')
    每 = len(數們) > 1
    if 每:
        寫.用字(_每的字, '沒做')
    寫.每過 = 寫.每過 or 每
    寫.用字(tuple(查.用處的字('其餘')), '沒做')
    for n in 數們:
        if n['跟'] in 料.詞 and n['跟'] != d['物']:
            寫.筆.用到('沒做', *料.起迄(n['跟']))
    for v in 料.動.values():
        if v['號'] != d['動號'] and 寫.料.類.get(v['號']) not in (*_得, *_失):
            寫.筆.用到('沒做', int(v['位']), int(v['位']) + len(v['原字']))

def _誰都沒做(料, 疑: str) -> bool:
    d = 語.拆(疑)[1]
    if not any((v['情形'] == '沒做' for v in 料.動.values())):
        return False
    return '沒有跟到東西' in d['為什麼'] and d['為什麼'].split()[0].lower() == 'no' or ('沒讀到' in d['為什麼'] and 料.字.get(d['號'], {}).get('原字', '').lower() in ('none', 'not', 'never'))

def _賣不掉的(料, 動) -> bool:
    主 = 料.誰(動, '主')
    return 料.類.get(動) in _失 and 料.動.get(動, {}).get('情形') == '沒做' and (not 料.誰(動, '受')) and (len(主) == 1) and (料.詞.get(主[0], {}).get('型別') not in ('人', '一群人', '動物', None))

def _全沒做的(料) -> list:
    空數 = ('any', 'all', 'no')
    return [k for k, v in 料.動.items() if v['情形'] == '沒做' and 料.類.get(k) in (*_得, *_失) and (len(料.誰(k, '主')) == 1) and (len((受 := 料.誰(k, '受'))) == 1) and (受[0] in {**料.詞, **料.代} or 料.字.get(受[0], {}).get('原字', '').lower() == 'any') and all((n['值'] in 空數 or 查.數是(n, '一個') for n in 料.數 if n['跟'] in (*受, *料.誰(k, '到'))))]

def _全沒做(寫) -> None:
    料 = 寫.料
    for k in _全沒做的(料):
        if any((d['動號'] == k for d in 料.桌.取('進出'))) or 料.動[k]['原形'] in ('use', 'need'):
            continue
        for n in 料.數:
            if n['值'] == 'any' and n['跟'] in 料.誰(k, '受'):
                寫.用過.add(int(n['位']))
                寫.筆.用到('沒做', int(n['位']), int(n['位']) + len(n['原字']))
        寫.用字(('more',), '沒做')
        到 = 料.誰(k, '到')
        物 = 料.誰(k, '受')[0]
        if 物 in 料.字:
            寫.用字(('any',), '沒做')
        _沒做(寫, {'動號': k, '依據': '', '來': 料.誰(k, '主')[0], '去': 到[0] if len(到) == 1 else '外', '物': '沒寫' if 物 in 料.字 else 物})

def _沒賣掉的(料, 疑: str) -> bool:
    d = 語.拆(疑)[1]
    return '可是沒有東西' in d['為什麼'] and _賣不掉的(料, d['號'])

def _沒賣掉(寫, 號, 數) -> bool:
    料 = 寫.料
    件 = [v for v in 料.動 if 號 in 料.誰(v, '主') and _賣不掉的(料, v)]
    用 = [v for v in 料.動 if 號 in 料.誰(v, '受') and 料.類.get(v) in (*_得, *_失) and (料.動[v]['情形'] == '沒做') and (len(料.誰(v, '主')) == 1) and (not 料.誰(v, '到'))]
    if len(件) + len(用) != 1:
        return False
    人 = 料.誰(用[0], '主')[0] if 用 else '沒寫'
    _沒做(寫, {'動號': (件 + 用)[0], '依據': f"{數['原字']}@{數['位']}", '來': 人, '去': '外', '物': 號})
    return True

def _換樣子(寫) -> set:
    from 事實_變樣 import 同一組樣子, 是樣子
    料, 變了 = (寫.料, set())
    for v, 動 in 料.動.items():
        物們 = 料.誰(v, '受') or 料.誰(v, '量') or (料.誰(v, '主') if 動['原形'] in ('become', 'turn', 'go') else [])
        樣們 = [(int(m['位']), m['修'], '') for m in 料.修 if m['號'] == v and m['位'] and 是樣子(m['修'].lower()) and (int(m['位']) > int(動['位']))]
        if not 物們 and 弄一弄(動['原形'], ''):
            沒接 = {語.拆(r)[1]['號'] for _, _, r in 料.桌.疑們 if r.startswith('疑') and '沒讀到' in r}
            物們 = [k for k in 料.詞 if k in 沒接 and 料.跟的數(k) and (int(料.詞[k]['位']) > int(動['位']))]
            變了 |= {*物們} if len(物們) == 1 else set()
        if not 樣們 and len(物們) == 1 and (物們[0] in 料.詞):
            樣們 = [(int(d['位']), d['原字'], k) for k, d in (*料.字.items(), *料.動.items()) if int(d['位']) == 料.起迄(物們[0])[1] + 1 and 是樣子(d['原字'].lower())]
        if len(物們) != 1 or len(樣們) != 1 or 物們[0] not in 料.詞 or (動['情形'] not in _算數的):
            continue
        物, (位, 樣, 字號), 數 = (物們[0], 樣們[0], 料.跟的數(物們[0]))
        原來 = [m['修'].lower() for m in 料.修 if m['號'] == 物]
        if 數 is None or not (any((同一組樣子(w, 樣.lower()) for w in 原來)) or (弄一弄(動['原形'], 料.詞[物]['原字']) and 同一組樣子(樣.lower(), 'red' if 樣.lower() != 'red' else 'blue'))):
            continue
        主 = [k for k in 料.誰(v, '主') if k != 物 and k != '空']
        寫.筆.寫('變樣', 寫.人(主[0]) if 主 else 寫.筆.空('人'), 寫.物(物), 寫.筆.名(位, 位 + len(樣)), 寫.數(數), 角色='變樣')
        變了.add(字號)
    return 變了

def _換掉的字(料, 動) -> list:
    段們 = [(d['動'], [tuple(map(int, x.split('-'))) for x in d['字在哪'].split('、')]) for d in 語.取欄(料.行, '段')]
    空 = [(前[-1][1], 後[-1][0]) for (_, 前), (誰, 後) in zip(段們, 段們[1:]) if 誰 == 動 and 前[-1][1] < 後[-1][0]]
    在 = [(int(w['位']), int(w['位']) + len(w['原字'])) for w in 料.字.values()] + [(b - len(中), b - len(中) + len(中.split()[0])) for a, b in 空 if (中 := 料.句[a:b].lstrip())]
    return [(a, b) for a, b in 在 if 料.句[a:b].lower() in ('instead', 'rather')]

def _留著要弄的(料) -> tuple:
    import 補空格
    出 = [(有, 弄, 物) for 有 in 料.動 if 料.誰(有, '剩') for 弄 in 料.動 if 弄 != 有 and 料.動[弄]['情形'] == '不知道' and 弄一弄(補空格.動詞原形(料.動[弄]['原字']), '') for 物 in 料.誰(有, '受') if {物, *料.誰(有, '主')} & {*料.誰(弄, '主'), *料.誰(弄, '受')} and 物 in 料.詞 and 料.跟的數(物)]
    return 出[0] if len(出) == 1 else ()

def _還要弄的(寫) -> set:
    if not (等 := _留著要弄的(寫.料)):
        return set()
    料, (有, 弄, 物) = (寫.料, 等)
    主 = [x for x in 料.誰(有, '主') if x in {**料.詞, **料.代}]
    寫.筆.寫('份', 寫.人(主[0]) if 主 else 寫.筆.空('人'), 寫.物(物), 寫.筆.名(int(料.動[弄]['位']), int(料.動[弄]['位']) + len(料.動[弄]['原字'])), 寫.數(料.跟的數(物)), 角色='佔一份', 性質={'非': ''})
    寫.用字(('are', 'is', 'were', 'was', 'have', 'has', 'left', 'to', 'still'), '一份')
    return {有, 弄}

def _還要做的(寫) -> set:
    料 = 寫.料
    還 = lambda 有: 料.誰(有, '剩') or '還沒做的' in 查.字的用處(料.動[有]['原形'])
    們 = [(有, 弄, 物) for 有 in 料.動 if 還(有) for 弄 in 料.動 if 弄 != 有 and 料.動[弄]['情形'] in ('不知道', '必須') and (料.類.get(弄) in ('做出', '拿到', '做')) for 物 in dict.fromkeys(料.誰(有, '受') + 料.誰(有, '主')) if 物 in 料.詞 and (數 := 料.跟的數(物)) and (數['值'] == 'x') and ({物, *料.誰(有, '主')} & {*料.誰(弄, '主'), *料.誰(弄, '受')} or (料.誰(弄, '主') == ['空'] and len(料.動) == 2))]
    if len(們) != 1:
        return set()
    (有, 弄, 物), v = (們[0], 料.動[們[0][1]])
    主 = [x for x in 料.誰(有, '主') if x in {**料.詞, **料.代} and x != 物]
    寫.筆.寫('目標', 寫.人(主[0]) if 主 else 寫.筆.空('人'), 寫.一包(物), 寫.數(料.跟的數(物)), v['原字'], 角色='還差', 依=(名字(int(v['位']), v['原字']),))
    寫.用字(('are', 'is', 'were', 'was', 'have', 'has', 'left', 'to', 'still', 'be', 料.動[有]['原字'].lower()), '還差')
    return {有, 弄}
_放東西的 = ('地方', '家具', '容器', '東西', '車')

def _自己的(料, 號) -> tuple:
    return tuple((名字(int(料.代[k]['位']), 料.代[k]['原字']) for k in 料.誰(號, '屬') if k in 料.代)) if 號 in 料.詞 else ()

def _留給自己(寫, 動) -> bool:
    料 = 寫.料
    自 = [x for x in 料.誰(動, '到') if x in 料.代 and 料.代[x]['原字'].lower() in 查.用處的字('自己')]
    自家 = [x for x in 料.誰(動, '到') if x in 料.詞 and 料.誰(x, '屬') and all((k in 料.代 for k in 料.誰(x, '屬')))]
    if 料.動[動]['原形'].lower() not in 查.用處的字('留著') or 料.動[動]['情形'] not in (*_算數的, '沒說') or 料.誰(動, '處') or (len(自) + len(自家) != len(料.誰(動, '到'))) or 料.句.rstrip().endswith(('?', '？')):
        return False
    for x in 自:
        位 = int(料.代[x]['位'])
        寫.筆.用到('自己', 位, 位 + len(料.代[x]['原字']))
    for x in 自家:
        寫.筆.用到('自家人', *料.起迄(x))
        for k in 料.誰(x, '屬'):
            寫.筆.用到('自家人', int(料.代[k]['位']), int(料.代[k]['位']) + len(料.代[k]['原字']))
    寫.用字(('for', 'only', '只'), '留著')
    return True

def _退錢(料, d) -> bool:
    表 = 附加費.字表()
    退 = [x for x in 料.誰(d['動號'], '為') if x in 料.詞 and 料.詞[x]['原形'].lower() in 表['退錢']]
    if 退 and (別 := [m['修'] for m in 料.修 if m['號'] == 退[0] and m['修'].lower() not in 表['全退']]):
        raise _不懂(f'{別[0]} refund')
    return bool(退)

def _進出(寫, d, 份=None, 除=()) -> None:
    if d['動號'] in 寫.說過幾點 and d['物'] in 寫.料.誰(d['動號'], '主'):
        return
    if _在(d['依據']) in 寫.付過的:
        return
    if d['動號'] in 寫.說過的動 and d['值'] == '':
        return
    if _在(d['依據']) in 寫.容量的 or (d['留下'] and int(_在(d['依據']) or -1) in 寫.用過):
        return
    if d['情形'] == '沒做' and d['物'] in 寫.料.詞 and (問 := next((n for n in 寫.料.數 if n['值'] == 'x' and n['位'] == _在(d['依據'])), None)) and _問沒做(寫, d['物'], 問):
        return
    if d['情形'] == '沒做' and (not d['留下']):
        _沒做(寫, d)
        return
    if d['留下'] or d['情形'] not in _算數的:
        raise _不懂(f"{d['動']} {('留下幾個' if d['留下'] else d['情形'])}")
    料, 動 = (寫.料, 寫.料.動.get(d['動號']))
    if not 動:
        raise _不懂(d['動'])
    if int(_在(d['依據']) or -1) in 寫.做的x:
        return
    if d['去'] == '外' and 動['原形'] == 'pay' and (料.詞.get(d['物'], {}).get('型別') not in (None, '錢')) and any((p['東西號'] == d['物'] for p in 料.桌.取('價'))):
        d = {**d, '來': '外', '去': d['來'], '動': 'buy'}
    數 = next((n for n in 料.數 if n['位'] == _在(d['依據'])), None)
    if d['來'] in 料.詞 and d['去'] == '外' and (剩 := [x['號'] for x in 語.取欄(料.行, '連') if x['怎麼連'] == '形容' and 料.誰(x['號'], '剩') and any((r['誰'] == x['對誰'] and r['依據'] == '在那裡' for r in 料.角))]):
        寫.筆.用到('做的人', *料.起迄(d['來']))
        剩的人 = [x for x in 料.誰(剩[0], '主') if x in {**料.詞, **料.代}]
        d = {**d, '來': 剩的人[0] if len(剩的人) == 1 else '沒寫'}
    整批 = 數 is None and d['值'] == '' and (not 料.數 or any((n['跟'] in 料.詞 and 料.詞[n['跟']]['型別'] != '錢' and (not 查.數是(n, '一個')) for n in 料.數))) and (料.代.get(d['物'], {}).get('原字', '').lower() in ('them', 'these', 'those', '它們', '牠們'))
    if 數 is None and d['值'] != '1' and (not 整批):
        raise _不懂(d['值'])
    if 料.詞.get(d['去'], {}).get('型別') in ('東西', '容器') and 料.誰(d['去'], '屬'):
        if 料.類.get(d['動號']) not in ('放', '移動'):
            raise _不懂(f"{d['動']} 到自己的東西裡，算不算換手")
        自己 = [料.代[k]['原字'].lower() for k in 料.誰(d['去'], '屬') if k in 料.代]
        if not 自己:
            raise _不懂(f"{d['動']} 進別人的東西裡，算不算給了")
    if d['來'] == '沒寫' and d['去'] == '外' and (數 is not None) and (數['值'] == 'x') and (料.類.get(d['動號']) in _得) and (料.類.get(d['動號']) != '用錢換進來'):
        d = {**d, '來': '外', '去': '沒寫'}
    if d['來'] in ('外', '沒寫') and d['去'] in 料.詞 and ('就是在場那一群' in 查.字的用處(料.詞[d['去']]['原形'])) and 料.會做事(d['物']) and any((x['號'] == d['去'] and x['怎麼'] == '前面的' for x in 語.取欄(料.行, '提到'))):
        寫.筆.用到('加入那一群', *料.起迄(d['去']))
        d = {**d, '來': '外', '去': '沒寫'}
    處 = 料.誰(d['動號'], '處')
    if 料.類.get(d['動號']) == '放' and d['來'] == '外' and (d['去'] in 料.誰(d['動號'], '主')) and (len(處) == 1) and (處[0] in 料.詞):
        d = {**d, '去': 處[0], '動手': d['去']}
    if d['來'] == '外' and 料.類.get(d['動號']) in ('用錢換進來', '做出') and (len((做的 := [x for x in 料.誰(d['動號'], '主') if x != '空'])) == 1) and (d['去'] in {**料.詞, **料.代}) and (d['去'] != 做的[0]) and ('動手' not in d):
        d = {**d, '動手': 做的[0]}
    一個 = d['值'] == '1' and d['物'][:1] in ('人', '動') and (數 is None or 數['原字'].lower() in ('a', 'an'))
    if 一個 and 數:
        寫.用過.add(int(數['位']))
    if d['去'] == '沒寫' and d['來'] == '外' and (料.類.get(d['動號']) == '移動') and (在 := 料.誰(d['動號'], '處')) and (在[0] in 料.詞) and (料.詞[在[0]]['型別'] in ('地方', '容器', '車')):
        d = {**d, '去': 在[0]}
    if d['來'] == d['去'] == '沒寫' and any((r['號'] == d['動號'] and r['角色'] == '主' and (r['誰'] == '空') and (r['寫的'] == '主動') for r in 料.角)):
        raise _不懂(f"{d['動']}，沒說是誰")
    if d['來'] in 料.代 and 料.誰(d['動號'], '共'):
        寫.用字(_合計的字, '合起來')
    if 份:
        寫.筆.寫('取分', 寫.人(d['來']), 寫.人(d['去']), *份, 角色=d['動'].replace(' ', '·'), 依=除)
    else:
        寫.筆.寫('移轉', 寫.人(d['來']), 寫.人(d['去']), 寫.筆.空('東西') if d['物'] == '沒寫' or _上下車的人(料, d) else 寫.一包(d['物']), 寫.筆.空('數') if 整批 else 寫.數(數) if 數 and (not 一個) else 寫.就一個(d['物'], 數), 角色=d['動'].replace(' ', '·') + ('·合' if _就買那些(寫, d) else '') + ('·放著' if 移轉部件.放在別處(料.行, d['動號']) else '') + ('·退錢' if _退錢(料, d) else ''), 依=(*(寫.再一筆(數) if 數 else ()), *_到那時(寫, d['動號']), *_花在(寫, d), *_那一個(寫, (d['來'], d['去'])), *_字們(料.句, ('own',) if 數 and 料.誰(d['物'], '屬') else ('them', 'these', 'those') if 數 and 數['怎麼跟'] == '其中' else ()), *(_自己的(料, d['去']) if 料.詞.get(d['去'], {}).get('型別') not in ('人', '一群人', '動物') and 數 else ())), 性質={'動手': 寫.人(d['動手'])} if '動手' in d else '')
    if d['去'] in 料.詞 and 料.詞[d['去']]['型別'] not in ('人', '一群人', '動物'):
        寫.用字(('into', 'onto'), '放到哪')
    if 料.類.get(d['動號']) == '放' and any((r['號'] == d['動號'] and r['角色'] in ('從', '到') and (r['誰'] in (d['來'], d['去'])) for r in 料.角)):
        寫.用字(('into', 'onto', 'out'), '從哪到哪')
    for x in 料.誰(d['動號'], '主'):
        if x in 料.代 and x not in (d['來'], d['去'], d['物']):
            寫.筆.用到('動手的人', int(料.代[x]['位']), int(料.代[x]['位']) + len(料.代[x]['原字']))
        if x in 料.詞 and x not in (d['來'], d['去'], d['物']):
            寫.筆.用到('動手的人', *料.起迄(x))
    if any((x['號'] == d['動號'] or x['對誰'] == d['動號'] for x in 語.取欄(料.行, '連') if x['怎麼連'] in ('早於', '晚於'))):
        寫.用字(('before', 'after'), '先後')
    for m in 料.修:
        if m['號'] == d['動號'] and m['位'] and (m['修'].lower() in d['動'].split() or (料.類.get(d['動號']) == '放' and d['去'] == '外' and ('流出來' in 查.字的用處(m['修'])))):
            寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    if d['情形'] == '發生' and (not any((x['原形'] == 'have' for x in 料.動.values()))):
        寫.用字(('has', 'have', 'had'), '動作')
    _從哪到哪的字(寫, d['動號'], (d['來'], d['去']))

def _從哪到哪的字(寫, 動號, 兩頭) -> None:
    for r in 寫.料.角:
        if r['號'] == 動號 and r['角色'] in ('到', '從') and (r['誰'] in 兩頭) and (r['依據'] in ('into', 'of', 'from', 'to')):
            寫.用字((r['依據'], 'out') if r['依據'] == 'of' else (r['依據'],), '從哪到哪')

def _上下車的人(料, d) -> bool:
    return 料.詞.get(d['物'], {}).get('原字') == '人' and 料.類.get(d['動號']) == '移動'

def _前面那幾個(寫) -> tuple:
    們 = [n for n in 寫.料.數 if int(n['位']) not in 寫.用過 and _就是前面的(寫.料, n)]
    for n in 們:
        寫.筆.用到('前面那幾個人', *寫.料.起迄(n['跟']))
    return tuple((寫.數(n) for n in 們))

def _就是前面的(料, 數) -> bool:
    if not any((m['號'] == 數['跟'] and m['修'] == '同前面的人' for m in 料.修)):
        return False
    們 = [r['誰'] for r in 料.角 if r['角色'] == '主' and r['誰'] in 料.詞 and (int(料.詞[r['誰']]['位']) < int(數['位']))]
    if 數['值'] != str(len(set(們))):
        raise _不懂(f"說 {數['原字']} 個人，前面只有 {len(set(們))} 個")
    return True

def _留在那(料, 動: str) -> bool:
    return 料.類.get(動) == '是' and 料.動[動]['原形'] == 'stay' and (not 料.誰(動, '樣'))

def _幾個在做(寫, 號: str, 數) -> bool:
    料 = 寫.料
    if 料.詞.get(號, {}).get('型別') not in ('人', '動物') or 數['怎麼跟'] != '幾個' or 查.數是(數, '一個') or any((號 in (p['物'], p['來'], p['去']) for p in 料.桌.取('進出'))):
        return False
    段 = lambda 位: len(re.findall('[，；,;]', 料.句[:int(位)]))
    別的數 = [n for n in 料.數 if n is not 數 and (not 查.數是(n, '一個')) and (段(n['位']) == 段(數['位']))]
    說的 = {x['號'] for x in 語.取欄(料.行, '連') if x['怎麼連'] == '形容' and x['對誰'] == 號 and (x['號'] in 料.動) and (料.動[x['號']]['情形'] in _算數的) and (not any((料.誰(x['號'], k) for k in ('受', '到', '從', '處', '時'))))}
    做 = sorted((v for v in 料.動 if 號 in 料.誰(v, '主') and v not in 說的), key=lambda v: int(料.動[v]['位']))
    說的 = 說的 if 做 else set()
    去 = len(做) > 1 and 料.動[做[0]]['原形'] in _登記字('去做一件事的去') and (not any((料.誰(做[0], k) for k in ('受', '到', '從'))))
    去號, 做 = (做[0], 做[1:]) if 去 else ('', 做)
    if 別的數 or len(做) != 1 or (not 去 and (料.類.get(做[0]) not in ('做', '移動', '用掉') and (not _留在那(料, 做[0])) or 料.動[做[0]]['原形'] in _登記字('去做一件事的去'))) or (料.動[做[0]]['情形'] not in _算數的 and (not 去)):
        return False
    比 = [r['誰'] for r in 料.角 if r['號'] in {去號, 做[0]} and r['角色'] == '比']
    if 比 and (len(比) != 1 or 數['值'] != 'x' or (比[0] not in 料.動 and (料.詞.get(比[0], {}).get('型別') != '時間' or 料.詞[比[0]]['原字'].lower() not in _哪天的字()))):
        return False
    玩的 = [x for x in 料.誰(做[0], '受') if x in 料.詞 and 料.詞[x]['型別'] not in ('人', '一群人', '動物', '錢', '時間', '度量') and (not any((n['跟'] == x for n in 料.數))) and (not 料.誰(x, '屬')) and (not 料.誰(x, '內'))]
    if len(料.誰(做[0], '受')) != len(玩的) or len(玩的) > 1 or (玩的 and (比 or 料.類.get(做[0]) not in ('做', '用掉'))) or any((r['角色'] not in ('主', '時', '處', '共', '比', '受') for r in 料.角 if r['號'] == 做[0])) or any((料.類.get(v) != '有' for v in 料.動 if v not in (*做, *比) and 號 not in 料.誰(v, '主'))):
        return False
    v, 人們 = (料.動[做[0]], 寫.一包(號))
    if len(說的) == 1 and 料.句[:料.起迄(號)[0]].endswith('的'):
        人們 = 寫.筆.名(int(料.動[[*說的][0]]['位']), 料.起迄(號)[1])
    依, 單位 = ((名字(int(v['位']), v['原字']), 人們), 人們.字.replace(' ', '·'))
    if 比:
        值 = 數字(int(數['位']), 數['原字'], ('-' if _字們(料.句, 比較字()['少']) else '') + 'x')
        另 = 名字(int(料.動[比[0]]['位']), 料.動[比[0]]['原字']) if 比[0] in 料.動 else None
        寫.筆.寫('比做量', '外', v['原字'], '外', 單位, '差', 值, 角色='做', 性質={'事': 另} if 另 else '', 依=依 if 另 else (*依, 寫.物(比[0])))
        寫.用字([*查.用處的字('比多少'), 'than'], '跟誰比')
    else:
        事 = 寫.筆.名(int(v['位']), 料.起迄(玩的[0])[1]) if 玩的 else 依[0]
        依 = (事, 人們)
        寫.筆.寫('做量', '外', 事.字.replace(' ', '·'), 單位, 寫.數(數), 角色='做·合計' if 數['值'] == 'x' and any((料.誰(k, '共') for k in 料.動)) else '做', 依=依)
    寫.用過.add(int(數['位']))
    寫.說過的動 |= {k for k in 料.動 if 號 in 料.誰(k, '主')} | {*比} & {*料.動}
    return True

def _做的人多幾個(寫, 動: str) -> bool:
    料 = 寫.料
    做 = lambda 人: max((v for v in 料.動 if 人 in 料.誰(v, '主') and any((x['號'] == v and x['怎麼連'] == '形容' and (x['對誰'] == 人) for x in 語.取欄(料.行, '連')))), key=lambda v: int(料.動[v]['位']), default='')
    甲, 乙 = ([x for x in 料.誰(動, 色) if x in 料.詞] for 色 in ('主', '比'))
    數 = next((n for n in 料.數 if n['值'] == 'x' and n['跟'] in 料.誰(動, '受')), None)
    if 料.類.get(動) != '有' or len(甲) != 1 or len(乙) != 1 or (數 is None) or (料.詞[甲[0]]['型別'] not in ('人', '動物')) or any((n is not 數 for n in 料.數)) or (not (件 := 做(甲[0]))) or 料.誰(件, '受'):
        return False
    是天, 另 = (料.詞[乙[0]]['原字'].lower() in _哪天的字(), 做(乙[0]))
    if not 是天 and (not 另 or 料.誰(另, '受') or 料.詞[乙[0]]['原形'] != 料.詞[甲[0]]['原形']):
        return False
    事 = lambda v: 名字(int(料.動[v]['位']), 料.動[v]['原字'])
    值 = 數字(int(數['位']), 數['原字'], ('-' if any((m['修'] in 比較字()['少'] for m in 料.修 if m['號'] == 數['跟'])) else '') + 'x')
    人們 = 寫.物(甲[0])
    寫.筆.寫('比做量', '外', 料.動[件]['原字'], '外', 人們.字.replace(' ', '·'), '差', 值, 角色='做', 性質='' if 是天 else {'事': 事(另)}, 依=(事(件), 人們, *((寫.物(乙[0]),) if 是天 else ())))
    寫.用過.add(int(數['位']))
    寫.說過的動 |= {*料.動}
    return True

def _有(寫, d) -> None:
    料, 號 = (寫.料, d['號'].split('@')[0])
    數 = next((n for n in 料.數 if n['位'] == d['數位'].split('@')[0]), None)
    if 數 is None:
        raise _不懂(d['名'] or d['值'])
    if int(數['位']) in 寫.用過:
        return
    if _就是前面的(料, 數):
        return
    if _幾個在做(寫, 號, 數) or (d['情形'] == '比' and any((_做的人多幾個(寫, v) for v in 料.動 if 號 in 料.誰(v, '受')))):
        return
    if (走 := next((r['號'] for r in 料.角 if r['角色'] == '主' and r['誰'] == 號 and (r['號'] in 料.動) and (not 料.動[r['號']]['原字'].isascii()) and (料.類.get(r['號']) == '移動')), None)):
        raise _不懂(f"還沒有寫法：{料.動[走]['原字']}")
    if _哪一個的數(料, d):
        寫.用過.add(int(數['位']))
        寫.筆.用到('哪一個', int(數['位']), int(數['位']) + len(數['原字']))
        寫.用字(('more',) if d['情形'] == '又' else (), '又一個')
        return
    if d['情形'] == '沒' and 數['怎麼跟'] == '幾個' and any((n['跟'] == 數['跟'] and n['怎麼跟'] == '其中' for n in 料.數)):
        主 = next((料.誰(v, '主') for v in 料.動 if 號 in 料.誰(v, '受')), [])
        寫.筆.寫('量', 寫.人(主[0] if len(主) == 1 else ''), 寫.一包(號), 寫.數(數), 角色='持有', 時=寫.時 or '沒說')
        return
    if _不在了(寫, 號) and (not any((數['位'] == _在(p['依據']) for p in 料.桌.取('進出')))):
        raise _不懂(數['原字'])
    if 數['值'] == 'x' and d['情形'] == '沒' and _問沒做(寫, 號, 數):
        return
    if (d['情形'] in ('裡', '沒') or any((號 in 料.誰(v, '主') and 料.誰(v, '樣') or (數['值'] == 'x' and (號 in 料.誰(v, '主') or 料.誰(v, '主') == ['空'])) for v in 料.動))) and _一份(寫, 號, 數):
        return
    if _換姿勢(寫, 號, 數):
        return
    if (問 := _問那幾個的(寫)):
        底, 裡, x = 問
        寫.筆.寫('率', 寫.數(x), 寫.一包(底), 寫.一包(裡), 寫.筆.空('數'), 角色='合起來')
        寫.筆.寫('量', 寫.筆.空('人'), 寫.一包(底), 寫.數(料.跟的數(底)), 角色='持有')
        return
    if _是底(寫, 號, 數):
        寫.筆.寫('量', 寫.人(''), 寫.一包(號), 寫.數(數), 角色='持有')
        寫.用字(('of',), '每一個的底')
        return
    if 號 in 料.詞 and '街上量路的' in 查.字的用處(料.詞[號]['原形']) and any((x['哪種'] == '遠' and x['單位'] == 料.詞[號]['原形'] and (x['值'] == 數['值']) for x in 料.桌.取('趟'))):
        return
    if d['情形'] == '裡':
        _佔(寫, 號, 數)
        return
    if d['情形'] == '沒' and _沒賣掉(寫, 號, 數):
        return
    if d['情形'] == '省' and 料.動 and any((r['誰'] == 號 and r['角色'] == '受' and (料.類.get(r['號']) == '有' or (料.類.get(r['號']) == '是' and 數['值'] != 'x' and 料.誰(r['號'], '剩'))) for r in 料.角)):
        _手上(寫, 號, 寫.筆.空('東西'), 數)
        return
    if d['情形'] == '又' and any((料.放進(r['號']) for r in 料.角 if r['誰'] == 號 and r['角色'] == '受')):
        寫.用字(查.用處的字('又一份'), '又一份')
    elif d['情形'] == '比' and 數['值'] == 'x' and any((_在(p['依據']) == 數['位'] for p in 料.桌.取('進出'))):
        return
    elif d['情形'] == '比' and _比並排的少(寫, 號, 數):
        return
    elif d['情形'] in ('又', '省', '比') and 數['值'] == 'x' and _這次多幾個(寫, 號, 數):
        return
    elif d['情形'] != '有':
        raise _不懂(f"{數['原字']} 是「{d['情形']}」")
    拿的 = 數['跟'] if d['單位'] and 數['跟'] in 料.詞 else 號
    _手上(寫, 拿的, 寫.筆.名(料.起迄(拿的)[0], 料.起迄(號)[1]) if 拿的 != 號 else 寫.一包(號), 數)

def _這次多幾個(寫, 號, 數) -> bool:
    料 = 寫.料
    做 = [v for v in 料.動 if 號 in (*料.誰(v, '受'), *料.誰(v, '久'))]
    if len(做) != 1 or 料.類.get(做[0]) not in ('做', '移動', '做出') or 料.動[做[0]]['情形'] not in _算數的 or (len((主 := 料.誰(做[0], '主'))) != 1) or (len(料.數) != 1) or any((r['角色'] not in ('主', '受', '久', '時') for r in 料.角 if r['號'] == 做[0])):
        return False
    時 = [x for x in 料.誰(做[0], '時') if x in 料.詞]
    少的, 多的 = (_字們(料.句, 比較字()['少']), _字們(料.句, 比較字()['多']))
    if len(時) != 1 or bool(少的) == bool(多的):
        return False
    那次 = 寫.筆.名(*料.起迄(時[0]))
    if not {*那次.字.lower().split()} & _哪天的字() and (not 比.哪一次(那次.字)):
        return False
    v, 人, 物 = (料.動[做[0]], 寫.人(主[0]), 寫.一包(號))
    寫.筆.寫('比做量', 人, v['原字'], 人, 物.字.replace(' ', '·'), '差', 數字(int(數['位']), 數['原字'], ('-' if 少的 else '') + 'x'), 角色='做', 依=(名字(int(v['位']), v['原字']), 物))
    寫.筆.用到('時候', *料.起迄(時[0]))
    寫.用字(查.用處的字('比多少'), '跟另一次比')
    寫.用過.add(int(數['位']))
    寫.說過的動.add(做[0])
    return True

def _問隨便一個(寫) -> None:
    料 = 寫.料
    x = next((n for n in 料.數 if n['值'] == 'x' and n['怎麼跟'] == '幾個' and (int(n['位']) not in 寫.用過)), None)
    事 = [r['號'] for r in 料.角 if x and r['誰'] == x['跟'] and (r['角色'] == '受')]
    主 = 料.誰(事[0], '主') if len(事) == 1 and 料.類.get(事[0]) in ('有', '是') and (not 料.誰(事[0], '剩')) else []
    數 = next((n for n in 料.數 if n['跟'] == 主[0] and n['值'] == '1' and (n['怎麼跟'] in ('幾個', '其中')) and (n['原字'].lower() == 'one')), None) if len(主) == 1 and 主[0] in 料.詞 else None
    if 數 is None or any((m['號'] == 主[0] and '又一份' in 查.字的用處(m['修']) for m in 料.修)) or any((d['號'].split('@')[0] == 主[0] and d['情形'] == '又' for d in 料.桌.取('有'))):
        return
    寫.用過.add(int(數['位']))
    寫.筆.用到('隨便一個', int(數['位']), int(數['位']) + len(數['原字']))
    寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(主[0]), 寫.物(x['跟']), 寫.數(x), 角色='每一個', 依=(名字(int(數['位']), 數['原字']),))

def _問那幾個的(寫) -> tuple:
    料 = 寫.料
    x = next((n for n in 料.數 if n['值'] == 'x' and n['怎麼跟'] == '幾個' and (int(n['位']) not in 寫.用過)), None)
    事 = [r['號'] for r in 料.角 if x and r['誰'] == x['跟'] and (r['角色'] == '受')]
    if len(事) != 1 or 料.類.get(事[0]) not in ('有', '是') or 料.誰(事[0], '剩'):
        return ()
    主 = 料.誰(事[0], '主')
    幾 = 料.跟的數(主[0]) if len(主) == 1 and 主[0] in 料.詞 and (料.詞[主[0]]['單複'] == '多') else None
    return (主[0], x['跟'], x) if 幾 and 幾['怎麼跟'] == '幾個' and 幾['值'].isdigit() and (int(幾['位']) not in 寫.用過) else ()

def _是底(寫, 號, 數) -> bool:
    料 = 寫.料
    if not any((d['怎麼'] == '裝' and (not d['每多久']) and (d['底號'].split('@')[0] == 號) and (d['底幾個'] == '1') for d in 料.桌.取('每份'))) or 料.詞.get(號, {}).get('單複') != '多':
        return False
    裝滿 = {v for v, 類 in 料.類.items() if 類 == '做' and 號 in 料.誰(v, '受') and any((d['底號'].split('@')[0] == 號 and d['物號'].split('@')[0] in 料.誰(v, '帶') for d in 料.桌.取('每份')))}
    return not any((r['誰'] == 號 and (r['角色'] == '受' and r['號'] not in 裝滿 or r['角色'] == '屬') for r in 料.角)) and (not 料.誰(號, '屬'))

def _一群合計(寫) -> None:
    料 = 寫.料
    for 動, v in 料.動.items():
        主, 樣 = (料.誰(動, '主'), 料.誰(動, '樣'))
        if v['原形'] != 'be' or v['情形'] not in _算數的 or len(主) != 1 or (len(樣) != 1) or (主[0] not in 料.詞):
            continue
        頭, 群 = (料.詞[主[0]], 料.誰(主[0], '內'))
        幾, 多少 = (料.跟的數(群[0]) if len(群) == 1 and 群[0] in 料.詞 else None, 料.跟的數(樣[0]))
        屬 = 比.字表()['屬性名'].get(頭['原形'].lower(), '')
        合 = 頭['原形'] == 'sum' or (屬 not in ('', '價錢', '大小') and any((m['號'] == 主[0] and m['修'].lower() in ('total', 'combined') for m in 料.修)))
        if not 合 or not 幾 or (not 多少) or (not re.fullmatch('\\d+', 幾['值'])) or (int(幾['值']) < 2) or {int(幾['位']), int(多少['位'])} & 寫.用過 or 料.誰(群[0], '屬') or (屬 and 多少['值'] == 'x'):
            continue
        寫.筆.寫('量', 寫.人(''), 寫.物(群[0]), 寫.數(幾), 角色='持有', 時='沒說')
        寫.筆.寫('量', 寫.物(群[0]), 寫.物(樣[0] if 樣[0] in 料.詞 else 主[0]), 寫.數(多少), 角色='合計', 時='沒說', 性質={'屬性': 屬} if 屬 else '')
        寫.用字((頭['原字'], 'total', 'combined'), '合起來')

def _兩樣一共(寫) -> None:
    料 = 寫.料
    合 = [n for n in 料.數 if n['怎麼跟'] == '合起來' and int(n['位']) not in 寫.用過]
    樣 = list(dict.fromkeys((n['跟'] for n in 合)))
    動們 = {r['號'] for r in 料.角 if r['誰'] in 樣 and r['角色'] == '受' and (r['號'] in 料.動)}
    if len({n['位'] for n in 合}) != 1 or len(樣) < 2 or len(動們) != 1 or (料.類.get((動 := 動們.pop())) not in ('有', '是')) or (料.動[動]['情形'] not in _算數的) or (not 料.誰(動, '共')) or (len((主 := 料.誰(動, '主'))) > 1) or (not set(樣) <= set(料.誰(動, '受'))):
        return
    他 = 寫.人(主[0] if 主 else '')
    寫.筆.寫('加總', 寫.數(合[0]), [(他, 寫.物(k)) for k in 樣], 角色='持有', 時=寫.時 or '沒說')
    寫.用字(_合計的字, '合起來')

def _比並排的少(寫, 號, 數) -> bool:
    料 = 寫.料
    少 = [m for m in 料.修 if m['號'] == 號 and m['修'].lower() in 比.字表()['少']]
    動 = next((r['號'] for r in 料.角 if r['誰'] == 號 and r['角色'] == '受' and (料.類.get(r['號']) in ('有', '是'))), None)
    別的 = [k for k in _並排的(料, 動, 號) if k != 號] if 動 else []
    if len(少) != 1 or len(別的) != 1 or 別的[0] not in 料.詞 or (not re.fullmatch('\\d+', 數['值'])) or (not 料.跟的數(別的[0])):
        return False
    起 = int(少[0]['位']) + len(少[0]['修']) + 1
    寫.用過.add(int(數['位']))
    寫.筆.寫('比物', 寫.人((料.誰(動, '主') or [''])[0]), 寫.筆.名(起, 料.起迄(號)[1]), 寫.物(別的[0]), '差', 數字(int(數['位']), 數['原字'], f"-{數['值']}"), 角色='持有', 時=寫.時 or '沒說')
    寫.用字((少[0]['修'],), '句型')
    return True

def _並排的(料, 動, 號) -> list:
    受 = 料.誰(動, '受')
    return next((們 for d in 語.取欄(料.行, '並列') if 號 in (們 := d['號們'].split('、')) and set(們) == set(受)), [號])

def _花在(寫, d) -> tuple:
    料 = 寫.料
    們 = [r['誰'] for r in 料.角 if r['號'] == d['動號'] and r['依據'] == 'on' and (r['誰'] in 料.詞) and (料.詞[r['誰']]['型別'] not in ('時間', '地方', '人', '錢')) and (料.詞[r['誰']]['單複'] == '多')]
    if d['去'] != '外' or 料.詞.get(d['物'], {}).get('型別') != '錢' or len(們) != 1:
        return ()
    return (名字(int(料.詞[們[0]]['位']), 料.詞[們[0]]['原字']),)

def _到那時(寫, 動) -> tuple:
    料 = 寫.料
    if '更早' in 料.動.get(動, {}).values() and any((r['號'] == 動 and r['角色'] == '時' and (r['依據'] == 'by') for r in 料.角)):
        return tuple(_字們(料.句, ('had',)))
    return ()

def _載得了(料, 號) -> bool:
    from 基本 import 多義的
    d = 料.詞[號]
    return d['型別'] in ('車', '容器') or '車' in 多義的.候選(d['原字'].lower().split()[0]) or any((n['跟'] == 號 and n['怎麼跟'] == '編號' for n in 料.數))

def _手上(寫, 號, 物, 數) -> None:
    料 = 寫.料
    if (帶著 := _帶在身上(料, 號)):
        寫.筆.寫('量', 寫.人(帶著[1]), 物, 寫.數(數), 角色='持有', 時=寫.時 or '沒說')
        寫.用字(('with', 'in', 'into', 'to'), '帶著')
        for x in 料.詞.values():
            if x['型別'] == '地方':
                寫.筆.用到('地方、時候', int(x['位']), int(x['位']) + len(x['原字']))
        return
    事 = [(r['號'], r['角色']) for r in 料.角 if r['誰'] == 號 and (r['角色'] == '受' or (r['角色'] == '帶' and 料.動.get(r['號'], {}).get('原形') in _起頭)) or (r['號'] in 料.動 and 移轉部件.給了誰(料.行, r['號']) == 號 and (r['角色'] == '到'))]
    if len(事) != 1 or (數['值'] != '0' and 料.動.get(事[0][0], {}).get('情形') not in _算數的):
        raise _不懂(數['原字'])
    (動, 色), 類 = (事[0], 料.類.get(事[0][0]))
    主 = 料.誰(動, '主')
    if len(主) > 1 and 類 == '有' and 料.誰(動, '共'):
        寫.筆.寫('加總', 寫.數(數), [(寫.人(k), 物) for k in 主], 角色='持有', 時=寫.時 or '沒說', 依=_前面那幾個(寫))
        寫.用字(_合計的字, '合起來')
        return
    if len(主) > 1:
        raise _不懂('好幾個人一起有')
    if 色 in ('受', '主') and 類 in ('有', '是') and 料.誰(動, '共') and (len((樣 := _並排的(料, 動, 號))) > 1) and (not any((料.跟的數(k) for k in 樣 if k != 號))):
        他 = 寫.人(主[0] if 主 else '')
        寫.筆.寫('加總', 寫.數(數), [(他, 寫.物(k)) for k in 樣], 角色='持有', 時=寫.時 or '沒說')
        寫.用字(_合計的字, '合起來')
        return
    if 類 == '有' and len(主) == 1 and (料.代.get(主[0], {}).get('原字', '').lower() == 'they') and 料.誰(動, '共'):
        寫.用字(_合計的字, '合起來')
    if 色 == '受' and 類 in ('移動', '放') and (len(主) == 1) and (主[0] in {**料.詞, **料.代}) and (料.詞.get(號, {}).get('型別') not in ('人', '一群人', '度量', '時間', '錢')) and (len((處 := (料.誰(動, '到') or 料.誰(動, '處')))) == 1) and (料.詞.get(處[0], {}).get('型別') in ('地方', '家具') or (料.詞.get(處[0], {}).get('型別') in _放東西的 and _自己的(料, 處[0]))) and (not 料.跟的數(處[0])) and (not 料.誰(動, '從')):
        if 料.誰(處[0], '屬') and (not _自己的(料, 處[0])):
            raise _不懂(f"{料.動[動]['原字']} 進別人的地方，算不算給了")
        寫.筆.寫('移轉', 寫.人(主[0]), 寫.筆.名(*料.起迄(處[0])), 物, 寫.數(數), 角色=料.動[動]['原字'], 依=_自己的(料, 處[0]))
        寫.用字(('into', 'onto'), '放到哪')
        return
    if 色 == '受' and 類 == '做出' and (數['值'] == 'x') and (料.詞.get(號, {}).get('型別') == '一群人' or 料.詞.get(號, {}).get('原形') in 每份的字['人排成的']):
        寫.筆.寫('裝載', '外', 物, 寫.數(數), 角色='裝滿')
        寫.說過的動.add(動)
        for k in 主:
            寫.筆.用到('分隊的人', *(料.起迄(k) if k in 料.詞 else (int(料.代[k]['位']), int(料.代[k]['位']) + len(料.代[k]['原字'])) if k in 料.代 else (0, 0)))
        return
    if (色 == '受' and (類 in ('做', '移動') or (類 == '做出' and 料.詞.get(號, {}).get('型別') == '讀物')) or 移轉部件.給了誰(料.行, 動) == 號) and 主 and (主[0] in {**料.詞, **料.代}):
        if 料.動[動]['原形'] == 'carry' and 主[0] in 料.詞 and _載得了(料, 主[0]):
            寫.筆.寫('裝載', 寫.物(主[0]), 物, 寫.數(數), 角色='載著')
            return
        if 料.詞.get(號, {}).get('型別') == '容器' and 數['值'] == 'x' and (料.動[動]['原形'] in ('fill', 'pack')):
            寫.筆.寫('裝載', 寫.人(主[0]), 物, 寫.數(數), 角色='裝滿')
            return
        if 料.詞.get(號, {}).get('型別') == '容器' and 數['值'] != 'x' and (not 弄一弄(料.動[動]['原形'], 料.詞[號]['原字'])):
            raise _不懂(f"{料.動[動]['原字']} 容器，裡面的怎麼變")
        v = 料.動[動]
        if 料.詞.get(號, {}).get('型別') == '錢':
            raise _不懂(f"{v['原字']} 的錢往哪邊走")
        if isinstance(物, str):
            raise _不懂(f"{v['原字']}了幾個什麼，沒寫")
        寫.筆.寫('做量', _誰或什麼(寫, 主[0]), v['原字'], 物.字.replace(' ', '·'), 寫.數(數), 角色='做·合計' if 數['值'] == 'x' and 料.誰(動, '共') else '做', 依=(名字(int(v['位']), v['原字']), 物))
        if not any((x['原形'] == 'have' for x in 料.動.values())):
            寫.用字(('has', 'have', 'had'), '動作')
        return
    if 色 == '受' and len(主) == 1 and (箱 := 料.放進(動)):
        幾個 = 料.跟的數(箱[0])
        if 料.誰(箱[0], '屬') or (幾個 and 幾個['值'] != '1' and (not 查.數是(幾個, '一個'))):
            raise _不懂(f"{料.動[動]['原字']} 進哪一個、還算不算他的")
        起, 迄 = 料.起迄(箱[0])
        if any((m['號'] == 箱[0] and m['修'].lower() == 'empty' for m in 料.修)):
            起 = int(料.詞[箱[0]]['位'])
        寫.筆.寫('移轉', 寫.人(主[0]) if 主[0] in 料.代 or 料.會做事(主[0]) else '外', 寫.筆.名(起, 迄), 物, 寫.數(數), 角色=料.動[動]['原字'], 依=_那一個(寫, 箱))
        寫.用字(('empty',), '空的')
        if 主[0] in 料.詞:
            寫.筆.用到('做的人', *料.起迄(主[0]))
        return
    if 色 == '受' and 類 not in ('有', '是'):
        raise _不懂(數['原字'])
    剩 = bool(料.誰(動, '剩'))
    時字 = [{**料.詞, **料.字}.get(x, {}).get('原字', '').lower() for x in 料.誰(動, '時')] + [m['修'].lower() for m in 料.修 if m['號'] == 動]
    問以前 = 數['值'] == 'x' and 料.句.rstrip(' .').endswith(' before')
    先 = 問以前 or any((x in 查.用處的字('一開始') for x in 時字))
    今 = any(({**料.詞, **料.字}.get(x, {}).get('原字', '').lower() in 查.用處的字('現在') for x in 料.誰(動, '時')))
    今 = 今 or any((x['怎麼連'] == '早於' and x['對誰'] == 動 and any((d['動'] == x['號'] and d['型'] == '倍' for d in 料.桌.取('升降'))) for x in 語.取欄(料.行, '連')))
    時 = '起初' if 色 == '帶' or 先 or _介紹他(料, 動) else '現在' if 剩 or 今 else 寫.時 or '沒說'
    if 料.動[動]['原形'] == 'hold' and 數['值'] == 'x' and 主 and (主[0] in 料.代) and (not 料.誰(動, '時')):
        raise _不懂('裝得下還是裝著')
    if _位子空不空(料, 號, [m['修'] for m in 料.修 if m['號'] == 號]):
        raise _不懂('空的位子')
    寫.件[動] = 寫.筆.寫('量', 寫.人(主[0] if 主 else '', _它缺(料, 主[0]) if 主 and 料.動[動]['原形'] != 'have' else '人'), 物, 寫.數(數), 角色='剩下' if 剩 else '留著' if _留給自己(寫, 動) else '持有', 時=時)
    寫.用字(('still',), '還在')
    if 先:
        寫.用字((*查.用處的字('一開始'), *(('before',) if 問以前 else ())), '時候')
    if 色 == '帶':
        寫.用字(('with',), '帶著')

def _帶在身上(料, 錢號) -> tuple:
    for r in 料.角:
        if r['誰'] != 錢號:
            continue
        動 = r['號'] if r['號'] in 料.動 else next((a for a, 類 in 料.類.items() if 類 == '移動'), '')
        走 = r['角色'] == '帶' and 料.類.get(動) == '移動' or (r['角色'] == '受' and 料.動.get(動, {}).get('原形') in ('take', 'bring') and any((料.詞.get(x, {}).get('型別') == '地方' for x in 料.誰(動, '到'))))
        if 走 and 料.動[動]['情形'] in _算數的 and (len((主 := 料.誰(動, '主'))) == 1) and (主[0] in {**料.詞, **料.代}):
            return (動, 主[0])
    return ()

def _介紹他(料, 動) -> bool:
    if 動 not in 料.動 or not any((r['號'] == 動 and r['角色'] == '主' and (r['依據'] == '前面那個名詞') for r in 料.角)) or (not 料.桌.取('進出')):
        return False
    if 料.誰(動, '剩') or 料.誰(動, '時') or any((r['號'] == 動 for r in 料.修)):
        return False
    主句 = [v for k, v in 料.動.items() if k != 動 and 料.類.get(k) in _得 + _失]
    if any((v['時態'] != 料.動[動]['時態'] and int(v['位']) < int(料.動[動]['位']) for v in 主句)):
        raise _不懂(f"{料.動[動]['原字']} 是換手以前還是現在")
    return True

def _賣的人(寫) -> None:
    料 = 寫.料
    for v in 料.動:
        賣, 價 = (料.誰(v, '受'), {d['東西號'] for d in 料.桌.取('價')})
        if 料.類.get(v) == '用錢換出去' and 賣 and {*賣} & 價 and (not any((料.跟的數(x) for x in 賣))) and (not any((d['動'] == v for d in 料.桌.取('進出')))):
            for k in 料.誰(v, '主'):
                if k in 料.詞:
                    寫.筆.用到('賣的人', *料.起迄(k))
                elif k in 料.代:
                    寫.筆.用到('賣的人', int(料.代[k]['位']), int(料.代[k]['位']) + len(料.代[k]['原字']))

def _有一些(寫) -> None:
    料 = 寫.料
    for 數 in 料.數:
        if 數['值'] in _幾個沒說 and int(數['位']) not in 寫.用過 and (數['跟'] in 料.詞) and any((r['誰'] == 數['跟'] and r['角色'] == '受' and (料.類.get(r['號']) == '有' or _那裡有(料, 數['跟'])) for r in 料.角)):
            _手上(寫, 數['跟'], 寫.物(數['跟']), 數)

def _手上的錢(寫) -> None:
    for 數 in 寫.料.數:
        if int(數['位']) not in 寫.用過 and 數['跟'] in 寫.料.詞 and (寫.料.詞[數['跟']]['型別'] == '錢'):
            事 = [r['號'] for r in 寫.料.角 if r['誰'] == 數['跟'] and r['角色'] in ('受', '帶')]
            if _帶在身上(寫.料, 數['跟']) or (len(事) == 1 and (寫.料.類.get(事[0]) == '有' or 寫.料.動.get(事[0], {}).get('原形') in _起頭 or _那裡有(寫.料, 數['跟']))):
                _手上(寫, 數['跟'], 寫.物(數['跟']), 數)

def _幾年前後(寫, d) -> None:
    料 = 寫.料
    if d['方向'] == '同時':
        寫.同時 |= {d['動'], d['從哪']}
        return
    if d['從哪'] in ('鐘面', '西元'):
        n = next((n for n in 料.數 if d['值'] in (_當作的數 if n['值'] == 'x' else n['值'], n['原字']) and int(n['位']) not in 寫.用過 and any((r['號'] == d['動'] and r['誰'] == n['跟'] for r in 料.角))))
        寫.用字(('in', 'the', 'year', 'at', 'from', 'to', 'until', 'till'), '哪一刻')
        if d['從哪'] == '鐘面':
            寫.哪一點的.add(n['位'])
            _事刻(寫, d['動'], d['方向'], 寫.數(n), next((k for k, w in {**料.詞, **料.字}.items() if w['原字'] == d['單位'] and int(w['位']) == int(n['位']) + len(n['原字']) + 1), ''))
        elif d['動'] in 寫.那時:
            raise _不懂('說了兩個時候')
        else:
            寫.那時[d['動']] = ('年份', 寫.數(n))
        return
    歲 = {_在(x['依據']) for x in 料.桌.取('大小')}
    有幾個 = d['單位'] != 'year' and 料.類.get(d['動']) in ('有', '是') and (料.動[d['動']]['原形'] not in 移轉部件.字['加動詞'])
    接著 = (d['從哪'] == '前一件' or 有幾個) and d['方向'] == '往後' and (d['動'] not in 寫.那時)
    們 = [n for n in 料.數 if n['跟'] in 料.詞 and 料.詞[n['跟']]['原形'] == d['單位'] and (接著 or d['單位'] == 'year') and (n['位'] not in 歲) and (d['值'] == (_當作的數 if n['值'] == 'x' else n['值'])) and any((r['號'] == d['動'] and r['誰'] == n['跟'] and (r['角色'] != '量' or {'往前', '往後'} & {*查.字的用處(r['依據']), *查.字的用處(料.字.get(r['依據'], {'原字': ''})['原字'])}) for r in 料.角))]
    if len(們) == 1 and 接著:
        寫.那時[d['動']] = ('年後' if d['單位'] == 'year' else 們[0]['跟'], 寫.數(們[0]))
        寫.用字(('later', 'after', *(('in',) if 有幾個 else ())), '哪一刻')
        寫.筆.用到('哪一刻', *料.起迄(們[0]['跟']))
        return
    if len(們) != 1 or d['從哪'] != '現在' or d['方向'] not in ('往前', '往後') or (d['動'] in 寫.那時):
        raise _不懂('「過」還不會記帳')
    寫.那時[d['動']] = (d['方向'], 寫.數(們[0]))
    寫.用字(('ago', 'in', 'from', 'now', 'later', 'after', 'will'), '哪一刻')
    寫.筆.用到('哪一刻', *料.起迄(們[0]['跟']))

def _誰或什麼(寫, 號):
    代 = 寫.料.代.get(號)
    return 寫.筆.空('誰或什麼', int(代['位']), 代['原字']) if 代 and 代['原字'].lower() == 'it' else 寫.人(號)

def _事刻(寫, 動, 方向, 數, 跟='', 單位='無') -> None:
    料, 表 = (寫.料, __import__('時間速度讀者')._表)
    v, 主 = (料.動[動], 料.誰(動, '主'))
    小詞 = [m for m in 料.修 if m['號'] == 動 and m['位'] and (f"{v['原形']} {m['修'].lower()}" in 表['出發的說法'])]
    端 = {'從': '起', '到': '止'}.get(方向) or ('起' if 小詞 or v['原形'] in 表['開始'] else '止' if v['原形'] in 表['結束'] or (v['原形'] in 表['到了才是結束'] and 料.誰(動, '到')) else '')
    if not 端 or len(主) != 1 or v['情形'] not in _算數的:
        raise _不懂(f"{v['原字']} 是哪一刻的事，還不會記帳")
    if len({料.詞[r['誰']]['原形'] for r in 料.角 if r['號'] == 動 and r['角色'] == '時' and (r['誰'] in 料.詞) and (料.詞[r['誰']]['型別'] == '時間') and 料.詞[r['誰']]['原字'][:1].isupper() and (料.詞[r['誰']]['原形'].lower() not in ('am', 'pm', 'a.m.', 'p.m.'))}) > 1:
        raise _不懂('隔了幾天，還不會')
    寫.說過幾點.add(動)
    天們 = [r['誰'] for r in 料.角 if r['號'] == 動 and r['角色'] == '時' and (r['誰'] in 料.詞) and (r['誰'] != 跟) and (料.跟的數(r['誰']) is None)]
    if len(天們) > 1:
        raise _不懂('說了兩個時候')
    天 = 寫.筆.名(min([int(料.詞[天們[0]]['位']), *(int(m['位']) for m in 料.修 if m['號'] == 天們[0] and m['位'])]), 料.起迄(天們[0])[1]) if 天們 else None
    差 = 寫.那時.get(動)
    if not 天們 and 差 and (料.詞.get(差[0], {}).get('原形') == 'day'):
        後 = next((w for k, w in 料.字.items() if any((r['號'] == 動 and r['角色'] == '時' and (r['誰'] == k) for r in 料.角)) and '往後' in 查.字的用處(w['原字'])), None)
        數位 = next((int(n['位']) for n in 料.數 if n['跟'] == 差[0]), None)
        if 後 is None or 數位 is None:
            raise _不懂('隔了幾天，還不會')
        天 = 寫.筆.名(數位, int(後['位']) + len(後['原字']))
        del 寫.那時[動]
    午 = {**料.詞, **料.字}.get(跟)
    單 = 寫.筆.名(int(午['位']), int(午['位']) + len(午['原字'])) if 午 else None
    寫.筆.寫('事刻', _誰或什麼(寫, 主[0]), v['原字'], 端, 數, 單 or 單位, 角色='時刻', 依=(名字(int(v['位']), v['原字']), *(寫.物(x) for x in 料.誰(動, '受') if x in 料.詞)), 性質={'哪天': 天} if 天 else {})
    寫.用字(('home',), '地方')
    for m in 小詞:
        寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    for x in 料.誰(動, '從') + 料.誰(動, '處') + 料.誰(動, '到'):
        if x in 料.詞 and 料.詞[x]['型別'] != '時間' and (料.跟的數(x) is None):
            寫.筆.用到('地方', *料.起迄(x))
            寫.用字(('to', 'from', 'at', 'in', 'the', 'its', 'his', 'her', 'their'), '地方')
    for 做 in 料.動.values():
        if int(做['位']) == int(v['位']) + len(v['原字']) + 1 and 做['原字'].endswith('ing') and (not 料.誰(做['號'], '受')) and (not 料.誰(做['號'], '時')) and (v['原形'] in 表['開始'] + 表['結束']):
            寫.說過的動.add(做['號'])
            寫.筆.用到('做的事', int(做['位']), int(做['位']) + len(做['原字']))
    if v['原形'] in 表['到了才是結束']:
        for x in 料.誰(動, '到'):
            if x in 料.詞:
                寫.筆.用到('做的事', *料.起迄(x))
        寫.用字(('to', 'the', 'its', 'his', 'her', 'their'), '地方')
    for x in 料.誰(動, '受'):
        if x in 料.詞:
            寫.筆.用到('做的事', *料.起迄(x))

def _幾成說了(料, 疑: str) -> bool:
    d = 語.拆(疑)[1]
    位們 = {x['數位'].split('@')[0] for x in 料.桌.取('成')}
    return any((x['號'] == d['號'] and x['為什麼'] == d['為什麼'] and (x['數位'] in 位們) for x in 語.取欄([r for _, _, r in 料.桌.行], '疑種')))

def _說了哪一點(料, 疑: str) -> bool:
    d = 語.拆(疑)[1]
    點們 = {x['動'] for x in 料.桌.取('過') if x['從哪'] in ('鐘面', '西元')}
    跟們 = {r['誰'] for r in 料.角 if r['號'] in 點們 and r['角色'] in ('時', '處')}
    return bool(點們) and ('寫的是一個數' in d['為什麼'] and d['號'] in 點們 or ('沒讀到是什麼' in d['為什麼'] and d['號'] in 跟們))

def _哪一刻(寫, 動, 何時='') -> tuple:
    寫.說過歲數.add(動)
    if 動 in 寫.那時 and 動 in 寫.同時:
        raise _不懂('說了幾年，又說跟別件事同時')
    if 動 in 寫.那時:
        if 寫.那時[動][0] not in ('年份', '往前', '往後'):
            raise _不懂('從哪一件事算起，歲數還不會')
        return 寫.那時[動]
    if 動 in 寫.同時:
        寫.用字(('when', 'will'), '哪一刻')
        return ('同時', '無')
    今 = any(({**寫.料.詞, **寫.料.字}.get(x, {}).get('原字', '').lower() in {'today', *查.用處的字('現在')} for x in 寫.料.誰(動, '時')))
    if 何時 not in ('現在', '沒說', '') and (not 今):
        raise _不懂('是哪一年的歲數，沒說')
    return ('現在', '無')

def _歲數(寫, d) -> None:
    料 = 寫.料
    if d['誰'] not in {**料.詞, **料.代} or (料.詞.get(d['誰']) or {'單複': '單'})['單複'] != '單':
        raise _不懂(d['值'] or d['哪種'])
    if d['哪種'] == '出生':
        寫.筆.寫('出生', 寫.人(d['誰']), *_哪一刻(寫, d['動'], d['何時']), 角色='歲數')
        寫.說過出生 = True
    else:
        數 = next((n for n in 料.數 if n['位'] == _在(d['依據'])), None)
        if 數 is None:
            raise _不懂(d['值'])
        形容 = 料.動.get(d['動'], {}).get('原形') != 'be' and any((m['號'] == d['誰'] and m['修'].lower() == 'old' for m in 料.修))
        寫.筆.寫('歲數', 寫.人(d['誰']), 寫.數(數), *_哪一刻(寫, d['動'], '' if 形容 else d['何時']), 角色='歲數·合計' if 料.誰(d['動'], '共') else '歲數')
        if 數['跟'] in 料.詞:
            寫.筆.用到('年紀', *料.起迄(數['跟']))
    寫.用字(('old', 'age', 'today', 'of'), '年紀')
    if (v := 料.動.get(d['動'])):
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))

def _它缺(料, 號) -> str:
    return '東西' if 料.代.get(號, {}).get('原字', '').lower() in ('it', 'its') else '人'

def _停在裡面(寫, d) -> bool:
    from .一趟 import _是停
    料 = 寫.料
    v, 主 = (料.動.get(d['動']), 料.誰(d['動'], '主'))
    數 = next((n for n in 料.數 if n['位'] == _在(d['依據']) and n['跟'] == d['誰']), None)
    單 = next((m for m in 料.修 if m['號'] == d['誰'] and m['位'] and (m['修'].lower() == d['單位'])), None)
    if not v or len(主) != 1 or 數 is None or (單 is None) or (d['誰'] not in 料.詞):
        return False
    物 = 料.詞[d['誰']]
    if d['誰'] in 料.誰(d['動'], '受') and _是停(物['原形'].lower(), 'n'):
        做, 色 = (v, '停')
    elif d['誰'] in 料.誰(d['動'], '時') and 物['型別'] == '時間' and _是停(v['原形'].lower(), 'v'):
        做, 色 = (物, '連停')
    else:
        return False
    單 = 名字(int(單['位']), 單['修'])
    寫.筆.寫('做量', _誰或什麼(寫, 主[0]), 做['原字'], 單.字, 寫.數(數), 角色=色, 依=(名字(int(v['位']), v['原字']), 單, 名字(int(物['位']), 物['原字'])))
    寫.用字(('a', 'an', 'during', 'over'), '那一段')
    return True

def _大小(寫, d) -> None:
    料 = 寫.料
    if d['哪種'] == '出生' or (d['哪種'] == '年紀' and d['單位'] == 'year' and (not (_在(d['依據']).isdigit() and int(_在(d['依據'])) in 寫.用過))):
        return _歲數(寫, d)
    if d['哪種'] == '多久' and (數 := next((n for n in 料.數 if n['位'] == _在(d['依據']) and n['跟'] in 料.詞), None)) and (d['動'] in 料.動) and (int(數['位']) not in 寫.用過) and (料.誰(d['動'], '主') == [d['誰']]):
        v, 單 = (料.動[d['動']], 寫.筆.名(*料.起迄(數['跟'])))
        寫.筆.寫('做量', _誰或什麼(寫, d['誰']), v['原字'], 單.字.replace(' ', '·'), 寫.數(數), 角色='持續', 依=(名字(int(v['位']), v['原字']), 單))
        寫.用字(('long', 'open'), '多久')
        return
    if d['哪種'] == '多久' and _停在裡面(寫, d):
        return
    if (位 := _在(d['依據'])).isdigit() and int(位) in 寫.用過:
        寫.用字(_尺寸的字, '哪一種尺寸')
        return
    if d['哪種'] == '合重' and d['誰'] in 料.詞 and (數 := next((n for n in 料.數 if n['位'] == 位 and n['跟'] in 料.詞), None)):
        寫.筆.寫('率', 寫.數(數), 寫.物(d['誰']), 寫.物(數['跟']), 寫.筆.空('數'), 角色='合起來')
        if (幾 := 料.跟的數(d['誰'])) and int(幾['位']) not in 寫.用過:
            寫.筆.寫('量', 寫.筆.空('人'), 寫.物(d['誰']), 寫.數(幾), 角色='持有')
        return
    if d['哪種'] == '重' and d['誰'] in {**料.詞, **料.代} and (d['冪'] == '1') and (d['何時'] in ('現在', '沒說')) and ((料.詞.get(d['誰']) or {'單複': '單'})['單複'] in ('單', '沒說')):
        數 = next((n for n in 料.數 if n['位'] == _在(d['依據']) and n['跟'] in 料.詞), None)
        if 數 is None:
            raise _不懂(d['值'])
        寫.筆.寫('量', 寫.人(d['誰']), 寫.物(數['跟']), 寫.數(數), 角色='持有')
        if (一 := 料.跟的數(d['誰'])) and 一['值'] == '1' and (int(一['位']) not in 寫.用過):
            寫.用過.add(int(一['位']))
            寫.筆.用到('一個', int(一['位']), int(一['位']) + len(一['原字']))
        if not {*料.類.values()} & {*_得, *_失}:
            for x in 料.詞:
                寫.筆.用到('別件事', *料.起迄(x))
            寫.用字(('that', 'which'), '連接')
        return
    if d['哪種'] not in _量得到 or d['誰'] not in {**料.詞, **料.代} or d['何時'] not in ('現在', '沒說'):
        raise _不懂(f"{d['哪種']} {d['值']}")
    位 = _在(d['依據'])
    數 = next((n for n in 料.數 if n['位'] == 位), None)
    if 數 is None or 數['跟'] not in 料.詞:
        raise _不懂(d['值'])
    起, 迄 = 料.起迄(數['跟'])
    單 = 寫.筆.名(起, 迄)
    if (d['冪'] == '1') != (len(單.字.split()) == 1):
        raise _不懂(單.字)
    寫.筆.寫('尺寸', 寫.人(d['誰'], _它缺(寫.料, d['誰'])), d['哪種'], 單.字.replace(' ', '_'), 寫.數(數), 角色='尺寸', 依=(單,))
    寫.用字(_尺寸的字, '哪一種尺寸')
    for m in 料.修:
        if m['號'] == d['誰'] and m['位'] and (m['修'].lower() == 'other'):
            寫.筆.用到('另外那一個', int(m['位']), int(m['位']) + len(m['修']))

def _放進(寫, 底號, 物號) -> tuple:
    料 = 寫.料
    for 號, v in 料.動.items():
        進 = [r for r in 料.角 if r['號'] == 號 and r['誰'] == 底號 and (r['角色'] in ('處', '到'))] if 物號 in 料.誰(號, '受') else [r for r in 料.角 if r['號'] == 號 and r['誰'] == 物號 and (r['角色'] == '帶')] if 料.類.get(號) == '做' and 底號 in 料.誰(號, '受') else []
        if 進:
            if v['情形'] not in _算數的:
                raise _不懂(v['原字'])
            誰 = [k for k in 料.誰(號, '主') if k in {**料.詞, **料.代} and k != 底號]
            寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
            寫.用字((進[0]['依據'],), '進去')
            for w in (料.代[x] for k in 誰 for x in 料.誰(k, '屬') if x in 料.代):
                寫.筆.用到('誰的', int(w['位']), int(w['位']) + len(w['原字']))
            return (v['原形'] + ('·放進' if 物號 not in 料.誰(號, '受') else ''), 誰) if len(誰) == 1 else ('', [])
    return ('', [])

def _每(寫, 底號, 物, 數, 依, 動='') -> None:
    寫.每過 = True
    可能是人 = 底號 in 寫.料.代 and any((r['誰'] == 底號 and r['角色'] == '主' and (寫.料.類.get(r['號']) == '有') and (not 是一份的那格(查.查行(寫.料.行), r)) for r in 寫.料.角))
    寫.用字(tuple(查.用處的字('值多少')), '值多少')
    現金 = 底號 in 寫.料.詞 and 查.是現金(寫.料.詞[底號]['原形']) and 查.用處的字('值多少') & {x['原形'] for x in 寫.料.字.values()}
    寫.筆.寫('率', 寫.筆.空('數'), 寫.筆.空('誰或什麼', int(寫.料.代[底號]['位']), 寫.料.代[底號]['原字']) if 可能是人 else 寫.一包(底號), 物, 寫.數(數), 角色='每一個·裝' if 現金 else f'每一個·{動}' if 動 else '每一個', 依=(*依, *_每字們(寫.料)))

def _鈔票(寫) -> None:
    for 號 in 寫.料.詞:
        if (額 := 寫.料.面額(號)) and int(額['位']) not in 寫.用過 and 寫.用過:
            元 = next((d for d in 寫.料.字.values() if int(額['位']) <= int(d['位']) < 寫.料.起迄(號)[1] and (d['原字'] == '$' or '錢' in 文法部件.型別(d['原字'].lower()))), None)
            if 元 is None:
                raise _不懂(f"{額['原字']} 是什麼錢")
            起 = int(元['位'])
            寫.筆.寫('率', 寫.筆.空('數'), 寫.物(號), 寫.筆.名(起, 起 + len(元['原字'])), 寫.數(額), 角色='每一個·裝')

def _是錢字(字: str) -> bool:
    import 骨架
    return 骨架.名類源(字.lower(), '受')[0] == '錢'

def _多大(料, 號, 值):
    for 數 in 料.數:
        if 數['跟'] == 號 and 數['怎麼跟'] == '修' and (數['值'] == 值):
            for m in 料.修:
                if m['號'] == 號 and m['位'] and (int(m['位']) == int(數['位']) + len(數['原字']) + 1):
                    return (數, m)
    return None

def _各有(料, 底號, 物號) -> list:
    動 = next((r['號'] for r in 料.角 if r['誰'] == 物號 and r['角色'] == '受' and (底號 in 料.誰(r['號'], '主'))), None)
    主 = 料.誰(動, '主') if 動 else []
    return 主 if len(主) > 1 and 料.類.get(動) == '有' and 料.誰(動, '每') and all((料.詞.get(k, {}).get('型別') == '人' and k not in {n['跟'] for n in 料.數} for k in 主)) else []

def _分好(寫, 底號, 物號, 每, 裡='') -> None:
    料 = 寫.料
    for r in 料.角:
        if r['角色'] == '屬' and r['號'] == 底號 and (r['誰'] in 料.代):
            寫.筆.用到('誰的', int(料.代[r['誰']]['位']), int(料.代[r['誰']]['位']) + len(料.代[r['誰']]['原字']))
    總, 幾 = (料.跟的數(物號), 料.跟的數(底號))
    if any((料.詞.get(x['去'], {}).get('原形') == 料.詞.get(底號, {}).get('原形') for x in 料.桌.取('進出'))):
        raise _不懂('分成幾堆，又說其中一堆放幾個')
    if 幾 is None and 每 is None:
        raise _不懂('分成幾份沒說')
    剩的, 起 = ((), int(料.詞[物號]['位']) if 物號 in 料.詞 and 料.是其餘(物號) else -1)
    if 起 >= 0:
        寫.用字(('remaining', 'leftover'), '剩下的那些')
        if 料.詞[物號]['原形'].lower() in 查.用處的字('其餘'):
            剩的 = (名字(起, 料.詞[物號]['原字']),)
    物 = 寫.筆.名(起, 起 + len(料.詞[物號]['原字'])) if 起 >= 0 and (not 剩的) else 寫.物(物號) if 物號 in 料.詞 else 寫.筆.空('誰或什麼', int(料.代[物號]['位']), 料.代[物號]['原字'])
    _, 誰 = _放進(寫, 底號, 物號)
    if 物號 in 料.代:
        寫.用過.add(int(料.代[物號]['位']))
    總格 = 寫.數(總) if 總 else 寫.筆.空('數')
    if 總 and 每:
        寫.筆.寫('裝載', '外', 物, 總格, 角色='在等')
    if not 總 and 每 and (len((裝的 := [r['號'] for r in 料.角 if r['角色'] == '受' and r['誰'] == 物號 and (r['號'] in 料.動) and (料.動[r['號']]['情形'] in _算數的)])) == 1):
        誰 = 誰 or [x for x in 料.誰(裝的[0], '主') if x != 底號 and x in {**料.代, **料.詞}][:1]
        寫.說過的動 |= {裝的[0]} if 誰 else set()
    if 每 and (組 := [號 for 號 in 料.動 if 底號 in 料.誰(號, '受') and 物號 in 料.誰(號, '主')]):
        寫.說過的動 |= {*組}
        if not 總:
            寫.筆.寫('裝載', '外', 物, 總格, 角色='全裝')
    if not 總 and (誰 or 起 >= 0):
        寫.筆.寫('裝載', 寫.人(誰[0] if 誰 else ''), 物, 寫.筆.空('數'), 角色='全裝')
    寫.筆.寫('量', 寫.人(誰[0]) if 誰 and (not 幾) else 寫.筆.空('人'), 寫.物(底號), 寫.數(幾) if 幾 else 寫.筆.空('數'), 角色='持有')
    寫.每過 = True
    寫.筆.寫('率', 總格, 寫.一包(底號), 寫.物(裡) if 裡 else 物, 寫.數(每) if 每 else 寫.筆.空('數'), 角色='每一個', 依=(*剩的, *(寫.筆.名(int(m['位']), int(m['位']) + len(m['修'])) for m in 料.修 if m['修'] in ('equally', 'evenly')), *(寫.筆.名(*料.起迄(k)) if k in 料.詞 else 名字(int(料.代[k]['位']), 料.代[k]['原字']) for k in 誰), *(_每字們(料) if 裡 else ())))
    for r in 料.角:
        if r['誰'] == 底號 and r['角色'] in ('處', '到'):
            寫.用字((r['依據'],), '進去')

def _各份(寫, d) -> None:
    料, 底號 = (寫.料, d['底號'].split('@')[0])
    主角 = [r['號'] for r in 料.角 if r['誰'] == 底號 and r['角色'] == '主' and (r['寫的'] != '關係子句')]
    if 主角:
        寫.筆.寫('量', 寫.筆.空('人'), 寫.物(底號), 寫.數(料.跟的數(底號)), 角色='持有')
    寫.每過 = True
    for 物 in d['物號'].split():
        物號 = 物.split('@')[0]
        寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(底號), 寫.物(物號), 寫.數(料.跟的數(物號)), 角色='每一個', 性質='各份')
    寫.用字(('respectively',), '照順序')

def _裝進去的那堆(料, d) -> str:
    底號, 物號 = (d['底號'].split('@')[0], d['物號'].split('@')[0])
    每 = 料.跟的數(物號)
    if d['每多久'] or d['底幾個'] != '1' or 每 is None or (not 每['值'][:1].isdigit()) or (料.跟的數(底號) is not None):
        return ''
    for v in 料.動:
        if 料.類.get(v) in ('放', '移動', '做') and 底號 in (*料.誰(v, '到'), *料.誰(v, '處')):
            for 堆 in 料.誰(v, '受') or 料.誰(v, '主'):
                if 堆 != 物號 and (堆 in 料.代 and '多' in 料.代[堆]['線索'] or (堆 in 料.詞 and 料.詞[堆]['原形'] == 料.詞.get(物號, {}).get('原形') and 料.跟的數(堆))):
                    return 堆
    return ''

def _好幾批裡的那批(料, 底號, 物號) -> str:
    原 = 料.詞.get(底號, {}).get('原形')
    帶的 = [(k, r['誰']) for r in 料.角 if 原 and r['角色'] == '帶' for k in ([r['號']] if r['號'] in 料.詞 else 料.誰(r['號'], '受'))]
    批們 = [k for k, _ in 帶的 if k != 底號 and 料.詞.get(k, {}).get('原形') == 原]
    我的 = {k for k, 誰 in 帶的 if 誰 == 物號 and k in 批們}
    return 我的.pop() if len({*批們}) > 1 and len(我的) == 1 else ''

def _每份(寫, d) -> None:
    if d['怎麼'] == '各份':
        return
    if d['怎麼'] == '沒說':
        return
    料, 物號 = (寫.料, d['物號'].split('@')[0])
    if d['怎麼'] == '裝' and len({x['值'] for x in 料.桌.取('每份') if x['怎麼'] == '裝' and (x['底'], x['物']) == (d['底'], d['物'])}) > 1:
        raise _不懂(f"{d['底']} 有兩批，各裝不一樣多")
    if d['怎麼'] == '裝' and (底卡 := 料.詞.get(d['底號'].split('@')[0])) and 查.是現金(底卡['原形']) and (料.詞.get(物號, {}).get('型別') != '錢'):
        raise _不懂(f"{d['底']} 是錢，不裝東西")
    裝的 = [(x, 堆) for x in 料.桌.取('每份') if x['怎麼'] == '裝' and (堆 := _裝進去的那堆(料, x))]
    if d['怎麼'] in ('均分', '分成') and any((堆 == 物號 for _, 堆 in 裝的)):
        return
    if (堆 := next((堆 for x, 堆 in 裝的 if x == d), None)):
        _分好(寫, d['底號'].split('@')[0], 堆, 料.跟的數(物號), 物號)
        return
    if d['怎麼'] in ('均分', '分成') and ' ' not in d['底號'] and (物號 in {**料.詞, **料.代}) and (not (d['怎麼'] == '均分' and (d['底號'].split('@')[0] in 料.代 or (料.是其餘(物號) and d['底號'].startswith('人')) or any((n['跟'] == 物號 and n['怎麼跟'] == '修' and (料.詞.get(物號, {}).get('型別') == '錢' or n['原字'][:1] == '$') for n in 料.數))))):
        _分好(寫, d['底號'].split('@')[0], 物號, None)
        return
    帳單 = next((n for n in 料.數 if n['跟'] == 物號 and n['怎麼跟'] == '修' and (料.詞.get(物號, {}).get('型別') == '錢' or n['原字'][:1] == '$')), None)
    if d['怎麼'] == '均分' and (總 := (True if 料.是其餘(物號) else 帳單 or 料.跟的數(物號) if 物號 in 料.詞 else 物號 in 料.代)):
        人們 = [x.split('@')[0] for x in d['底號'].split()]
        帶的 = {r['誰'] for r in 料.角 if r['角色'] == '帶' and r['誰'] in 人們}
        分的 = [r['誰'] for r in 料.角 if r['角色'] == '主' and r['誰'] in {**料.詞, **料.代} and (帶的 or r['誰'] not in 人們) and (物號 in 料.誰(r['號'], '受'))]
        來 = 寫.人(分的[0]) if 分的 else 寫.筆.空('人') if 總 is True else '外'
        依 = tuple((寫.筆.名(int(m['位']), int(m['位']) + len(m['修'])) for m in 料.修 if m['修'] in ('equally', 'evenly')))
        物 = 寫.物(物號)
        副 = [int(m['位']) for m in 料.修 if m['修'] in ('equally', 'evenly')]
        付的 = bool(帳單) or (物號 in 料.詞 and 料.詞[物號]['型別'] == '錢' and any((料.起迄(物號)[1] + 1 < x for x in 副)))
        if 帳單:
            元 = next((m for m in 料.修 if m['號'] == 物號 and m['位'] and ('錢' in 文法部件.型別(m['修'].lower()))), None)
            if not 元 and 帳單['原字'][:1] != '$':
                raise _不懂(f"{帳單['原字']} 是什麼錢")
            物 = 寫.筆.名(*((int(元['位']), int(元['位']) + len(元['修'])) if 元 else (int(帳單['位']), int(帳單['位']) + 1)))
            寫.筆.用到('帳單', *料.起迄(物號))
        值 = 寫.數(總) if 總 is not True else ''
        寫.用字(('remaining', 'leftover'), '剩下的那些')
        指 = 料.代.get(物號) or 料.詞[物號] if 總 is True else None
        寫.用過.add(int(指['位']) if 指 else 值.位)
        for k in 人們:
            if k in 料.詞 and (幾 := 料.跟的數(k)):
                寫.筆.寫('量', 寫.筆.空('人'), 寫.物(k), 寫.數(幾), 角色='持有')
            誰 = 寫.人(k)
            寫.筆.寫('移轉', *((誰, '外') if 付的 else (來, 誰)), 物, 值 or 寫.筆.空('數'), 角色='pay' if 付的 else 'give' if 分的 else 'get', 性質='均分', 依=(*依, 名字(int(指['位']), 指['原字'])) if 指 else 依)
        for r in 料.角:
            if r['角色'] == '屬' and r['號'] in 人們 and (r['誰'] in 料.代):
                寫.筆.用到('誰的', int(料.代[r['誰']]['位']), int(料.代[r['誰']]['位']) + len(料.代[r['誰']]['原字']))
        if 帶的:
            寫.用字(('with', 'along'), '跟誰一起分')
        寫.用字(('between', 'among'), '分給誰')
        return
    if any((m['號'] == 物號 and '錢' in 文法部件.型別(m['修'].lower()) for m in 料.修)):
        raise _不懂(f"每 {d['底']} 差多少錢")
    if d['怎麼'] != '裝' or d['底幾個'] != '1':
        raise _不懂(f"每 {d['底']}")
    底號 = d['底號'].split('@')[0]
    if d['每多久']:
        動 = next((r['號'] for r in 料.角 if r['誰'] == 物號 and r['角色'] == '受' and (底號 in 料.誰(r['號'], '主'))), None)
        if 動 is None:
            raise _不懂(f"每 {d['底']}")
        幾, 久 = d['每多久'].split(' ', 1)
        _趟(寫, {'誰': 底號, '動': 動, '哪種': '快', '值': d['值'], '單位': d['物'], '每幾': 幾, '每': 久, '情形': 料.動[動]['情形']})
        return
    if not 物號 and (多大 := _多大(料, 底號, d['值'])):
        數, 單 = 多大
        起 = int(單['位'])
        寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(底號), 寫.筆.名(起, 起 + len(單['修'])), 寫.數(數), 角色='每一個')
        return
    數 = 料.跟的數(物號)
    省 = next((n for n in 料.數 if n['怎麼跟'] == '省略' and n['值'] == d['值'] and (n['跟'] in 料.誰(底號, '內'))), None)
    if (裝成 := next((r['號'] for r in 料.角 if r['誰'] == 底號 and 是一份的那格(查.查行(料.行), r)), '')):
        省 = next((n for n in 料.數 if n['值'] == d['值'] and (n['跟'] == 物號 or (n['跟'] in 料.代 and n['跟'] in {r['誰'] for r in 料.角 if r['號'] == 裝成}))), None)
        數 = next((n for n in 料.數 if n['跟'] == 物號 and n is not 省 and n['值'][:1].isdigit()), None)
        寫.用過 |= {int(n['位']) for n in 料.數 if n['跟'] == 底號 and n['值'] == '1'}
    if 省 is not None and (not 裝成):
        _分好(寫, 底號, 物號, 省)
        return
    if 省 is not None and 數 is not None:
        寫.筆.寫('裝載', '外', 寫.物(物號), 寫.數(數), 角色='在等')
    elif 省 is not None and len((裝的 := [r['號'] for r in 料.角 if r['角色'] == '受' and r['誰'] == 物號 and (r['號'] in 料.動) and (料.動[r['號']]['情形'] in _算數的)])) == 1 and (len((主們 := [x for x in 料.誰(裝的[0], '主') if x != 底號 and x == '空' or (x != 底號 and x in {**料.代, **料.詞})])) == 1):
        寫.筆.寫('裝載', 寫.人(主們[0]), 寫.物(物號), 寫.筆.空('數'), 角色='全裝', 依=tuple((名字(int(x['位']), x['原字']) for x in 語.取欄(料.行, '字') if x['原字'] in 查.用處的字('其餘'))))
        寫.筆.寫('量', 寫.人(主們[0]), 寫.物(底號), 寫.筆.空('數'), 角色='持有')
        寫.說過的動.add(裝的[0])
    數 = 省 or 數
    if 數 is None:
        raise _不懂(d['值'])
    if 數['值'] != 'x' and (掉 := next((料.動[r['號']]['原字'] for r in 料.角 if r['誰'] == 物號 and r['角色'] == '受' and (r['號'] in 料.動) and (料.類.get(r['號']) in _失)), None)):
        raise _不懂(f'每個 {掉} 幾個')
    if (錢字 := next((m['修'] for m in 料.修 if m['號'] == 物號 and _是錢字(m['修'])), None)):
        raise _不懂(f"{數['原字']} 是 {錢字}，{d['物']} 怎麼算進價錢還不會")
    if any((查.數是(n, '每一個') and n['怎麼跟'] == '其中' for n in 料.數 if n['跟'] == 底號)) and (幾 := next((n for n in 料.數 if n['跟'] == 底號 and n['怎麼跟'] == '幾個' and n['值'].isdigit()), None)) and (int(幾['位']) not in 寫.用過):
        寫.筆.寫('量', 寫.筆.空('人'), 寫.物(底號), 寫.數(幾), 角色='持有')
    if (各 := _各有(料, 底號, 物號)):
        if int(數['位']) not in 寫.用過:
            v, 依 = (寫.數(數), _前面那幾個(寫))
            for 誰 in 各:
                寫.筆.寫('量', 寫.人(誰), 寫.物(物號), v, 角色='持有', 時=寫.時 or '沒說', 依=依)
        return
    動, 誰 = _放進(寫, 底號, 物號)
    if 誰 and any((int(n['位']) not in 寫.用過 and n['值'][:1].isdigit() for n in 料.數 if n['跟'] == 誰[0] and (not 查.數是(n, '一個')))):
        raise _不懂('好幾個人放')
    if 料.類.get((動號 := next((r['號'] for r in 料.角 if r['誰'] == 物號 and r['角色'] == '受'), ''))) == '放':
        動位 = int(料.動[動號]['位']) + len(料.動[動號]['原字']) + 1
        if 料.句[動位:].lower().startswith('out '):
            寫.筆.用到('擺出來', 動位, 動位 + 3)
    if (批 := _好幾批裡的那批(料, 底號, 物號)):
        寫.筆.用到('前面那批', *料.起迄(底號))
        底號 = 批
    _每(寫, 底號, 寫.一包(物號), 數, tuple((寫.筆.名(*料.起迄(k)) if k in 料.詞 else 名字(int(料.代[k]['位']), 料.代[k]['原字']) for k in 誰)) + tuple((名字(int(n['位']), n['原字']) for n in 料.數 if 裝成 and n['跟'] == 底號)), '' if 省 else 動)

def _那裡有(料, 錢號) -> bool:
    有 = {d['號'] for d in 語.取欄(料.行, '當') if d['依據'] == '那裡有'}
    return any((r['誰'] == 錢號 and r['角色'] == '受' and (r['號'] in 有) for r in 料.角))

def _是價名(原形: str) -> bool:
    return 原形.lower() in {*價錢的.字表()['價名'], *價錢的.字表()['按期付的']} - {'tag', 'amount'}

def _變過的價(寫, 號) -> set:
    出 = set()
    for m in 寫.料.修:
        if m['號'] == 號 and m['位'] and m['修'].isascii() and m['修'].lower().endswith('ed') and 價錢的.向(詞形.動詞原形(m['修'].lower()) or m['修'].lower(), True):
            寫.筆.用到('漲跌', int(m['位']), int(m['位']) + len(m['修']))
            出.add(m['位'])
    return 出

def _哪樣的價(寫, 們: list):
    料 = 寫.料
    for 號 in 們:
        if 號 in 料.代:
            if 料.代[號]['線索'].startswith('東西'):
                return 寫.筆.空('東西', int(料.代[號]['位']), 料.代[號]['原字'])
            continue
        c = 料.詞.get(號)
        if c is None or c['型別'] in ('錢', '人', '一群人'):
            continue
        if 價錢的.向(c['原形'].lower()):
            寫.筆.用到('漲跌', int(c['位']), int(c['位']) + len(c['原字']))
            掛 = [r['誰'] for r in 料.角 if r['依據'].lower() in ('on', 'for', 'off') and r['誰'] in 料.詞 and (料.詞[r['誰']]['型別'] not in ('時間', '錢', '人'))]
            寫.用字(('on', 'for'), '漲跌')
            return 寫.物(掛[0]) if len(掛) == 1 else None if 掛 else 寫.筆.空('東西')
        if not _是價名(c['原形']):
            if c['型別'] in ('地方', '時間'):
                continue
            return 寫.一包(號)
        起, 迄 = 料.起迄(號)
        寫.筆.用到('價錢', int(c['位']), int(c['位']) + len(c['原字']))
        if c['原形'].lower() in 價錢的.字表()['按期付的']:
            誰們 = 料.誰(號, '屬')
            寫.用字(tuple(價錢的.字表()['多久一次']), '多久付一次')
            return 寫.筆.名(料.起迄(誰們[0])[0], 迄) if len(誰們) == 1 and 誰們[0] in 料.詞 else 寫.筆.空('東西', *((int(料.代[誰們[0]]['位']), 料.代[誰們[0]]['原字']) if len(誰們) == 1 and 誰們[0] in 料.代 else ()))
        for 主 in (*料.誰(號, '屬'), *(x for x in 料.誰(號, '內') if 料.詞.get(x, {}).get('型別') != '錢')):
            if 主 in 料.詞 and 料.詞[主]['型別'] not in ('人', '一群人', '時間'):
                return 寫.一包(主)
            if 主 in 料.代 and 料.代[主]['線索'].startswith('東西'):
                return 寫.筆.空('東西', int(料.代[主]['位']), 料.代[主]['原字'])
            return None
        修 = [m for m in 料.修 if m['號'] == 號 and m['位'] and (int(m['位']) >= 起) and (not _哪時的價((m['修'],)))]
        過 = _變過的價(寫, 號)
        修 = [m for m in 修 if m['位'] not in 過]
        if c['原形'].lower() in ('fee', 'fare'):
            return 寫.筆.名(min([int(m['位']) for m in 修] or [int(c['位'])]), 迄)
        if len(修) == 1:
            return 寫.筆.名(int(修[0]['位']), int(修[0]['位']) + len(修[0]['修']))
        return None if 修 else 寫.筆.空('東西')
    return None

def _哪時的價(字們) -> str:
    import 漲跌讀者
    表 = 漲跌讀者._表()
    低 = {w.lower() for w in 字們}
    原, 現 = (bool(低 & {*表['原來'], *表['原來時']}), bool(低 & {*表['現在'], *表['現在時']}))
    return '' if 原 == 現 else '原' if 原 else '現'

def _價的動(寫, 數):
    料 = 寫.料
    直 = [r['號'] for r in 料.角 if 數['跟'] and r['誰'] == 數['跟'] and (r['號'] in 料.動)]
    前 = [k for k, v in sorted(料.動.items(), key=lambda x: int(x[1]['位'])) if int(v['位']) < int(數['位'])]
    return 直[0] if 直 else 前[-1] if 前 else next(iter(料.動), None)

def _哪天的(寫, 動) -> dict:
    料 = 寫.料
    們 = [r['誰'] for r in 料.角 if r['號'] == 動 and r['角色'] == '時' and (r['誰'] in 料.詞) and (料.詞[r['誰']]['型別'] == '時間') and ((r['依據'] or '').lower() in ('at', 'in', 'on', '')) and (not {'現在', '一開始'} & {*查.字的用處(料.詞[r['誰']]['原字'].lower())}) and (not any((n['跟'] == r['誰'] for n in 料.數)))]
    if len(們) != 1:
        return {}
    起, 迄 = 料.起迄(們[0])
    寫.筆.用到('時候', 起, 迄)
    寫.用字(('last', 'this', 'next'), '時候')
    return {'何時': 寫.筆.名(起, 迄)}

def _交代時候(寫, 動) -> None:
    料 = 寫.料
    for r in 料.角:
        if r['號'] == 動 and r['角色'] == '時' and (r['誰'] in 料.詞) and all((查.數是(n, '一個') for n in 料.數 if n['跟'] == r['誰'])):
            寫.筆.用到('時候', *料.起迄(r['誰']))
            if (介 := (r['依據'] or '').lower()) in ('during', 'before', 'after', 'by'):
                寫.用字((介,), '時候')

def _變價(寫, d) -> None:
    料 = 寫.料
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 數 is not None and int(數['位']) in 寫.用過:
        return
    if 數 is None or d['向'] not in ('漲', '跌') or d['也是'] or (d['照誰'] not in ('', '沒說', '現在的', '原來的')) or ((動 := _價的動(寫, 數)) is None):
        raise _不懂('「變價」還不會記帳')
    物 = _哪樣的價(寫, [*料.誰(動, '受'), *料.誰(動, '主')])
    if 物 is None:
        raise _不懂(f"{數['原字']} 是哪樣東西的價錢變了，沒讀到")
    折 = d['向'] == '跌' and d['單'] == '成' and bool({*(d['原字'].lower() for 們 in (料.字, 料.詞) for d in 們.values()), *(m['修'].lower() for m in 料.修), *(r['依據'].lower() for r in 料.角)} & {'off', 'discount', 'coupon', 'voucher', 'sale'})
    性質 = {**({'打折': ''} if 折 else {}), **({'底': '原'} if d['照誰'] == '原來的' else {}), **_哪天的(寫, 動)}
    if any((r['角色'] == '時' and r['依據'].lower() == 'after' and (r['誰'] == 數['跟']) for r in 料.角)):
        性質['過後'] = ''
    if 數['怎麼跟'] == '其中' and 數['跟'] in 料.詞 and _是價名(料.詞[數['跟']]['原形']):
        寫.筆.用到('價錢', int(料.詞[數['跟']]['位']), int(料.詞[數['跟']]['位']) + len(料.詞[數['跟']]['原字']))
        _變過的價(寫, 數['跟'])
        寫.用字(('original', 'current', 'new'), '時候')
    寫量 = 寫.數(數)
    if d['單'] == '元':
        寫.筆.用到('錢', *料.起迄(數['跟']))
        寫.筆.寫('變價', 物, '差', 少(寫量) if d['向'] == '跌' else 寫量, 角色='差', 性質=性質 or '')
    else:
        向 = '多成' if d['向'] == '漲' else '少成'
        寫.筆.寫('變價', 物, 向, 寫量, 角色=向, 性質=性質 or '')
        寫.用字(('percent',), '幾成')
    寫.量的.add(d['數位'])
    寫.說過的動.add(動)
    v = 料.動[動]
    寫.筆.用到('漲跌', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字(('up', 'down', 'more', 'less', 'expensive', 'cheaper', 'higher', 'lower', 'off', 'discount', 'by', 'further', 'additional'), '漲跌')
    寫.用字(('another',), '再一次')
    寫.用字(('first', 'then', 'now', 'today', 'later'), '時候')
    if not 價錢的.向(v['原形'].lower(), True):
        寫.用字(('after', 'with', 'at'), '漲跌')
    _交代時候(寫, 動)
    for x in 料.誰(動, '主'):
        if x in 料.詞 and 料.詞[x]['型別'] in ('地方', '人', '一群人'):
            寫.筆.用到('改價的', *料.起迄(x))

def _問價(寫) -> None:
    料 = 寫.料
    for n in 料.數:
        if n['值'] != 'x' or int(n['位']) in 寫.用過 or n['怎麼跟'] != '省略':
            continue
        動 = next((r['號'] for r in 料.角 if r['誰'] == n['跟'] and r['角色'] == '樣'), None)
        主們 = [x for x in 料.誰(動, '主') if x in 料.詞 and _是價名(料.詞[x]['原形'])] if 動 in 料.動 and 料.動[動]['原形'] == 'be' else []
        if len(主們) != 1 or any((料.誰(動, 色) for 色 in ('比', '量', '從', '到'))):
            continue
        if any((m['號'] == 主們[0] and m['修'].lower() in _合計的字 for m in 料.修)):
            continue
        物 = _哪樣的價(寫, 主們)
        if 物 is None:
            raise _不懂('問的是哪樣東西的價錢，沒讀到')
        那時 = _哪時的價([*(m['修'] for m in 料.修 if m['號'] == 主們[0]), *(料.字[x]['原字'] for x in 料.誰(動, '時') if x in 料.字)]) or ('過' if 料.動[動]['時態'] == '過去' else '')
        寫.筆.寫('價', 物, 寫.數(n), 角色='價錢', 性質=_哪天的(寫, 動) or ({'那時': 那時} if 那時 else ''))
        寫.量的.add(n['位'])
        寫.筆.用到('動作', int(料.動[動]['位']), int(料.動[動]['位']) + len(料.動[動]['原字']))
        寫.用字(('now', 'today', 'original', 'originally', 'new', 'current', 'final', 'initial'), '時候')

def _薪水多少(寫) -> None:
    料, 按期 = (寫.料, 價錢的.字表()['按期付的'])
    for n in 料.數:
        錢 = n['跟']
        if 料.詞.get(錢, {}).get('型別') != '錢' or not n['值'][:1].isdigit() or int(n['位']) in 寫.用過 or 料.誰(錢, '每'):
            continue
        是 = [(v, x) for v in 料.動 if 料.動[v]['原形'] == 'be' and 錢 in 料.誰(v, '樣') for x in 料.誰(v, '主')]
        有 = [(v, x) for v in 料.動 if 料.類.get(v) in ('有', '賺到', '拿到') for x in 料.誰(v, '受') if 錢 in 料.誰(x, '內')]
        們 = [(v, x) for v, x in 是 + 有 if x in 料.詞 and 料.詞[x]['原形'].lower() in 按期]
        if len(們) != 1 or 料.動[們[0][0]]['情形'] not in _算數的 or any((r['角色'] not in ('主', '受', '樣', '時') for r in 料.角 if r['號'] == 們[0][0])):
            continue
        v, x = 們[0]
        主們 = 料.誰(v, '主') if (v, x) in 有 else []
        if (v, x) in 有 and (len(主們) != 1 or 料.誰(x, '屬')):
            continue
        物 = _哪樣的價(寫, [x])
        if 物 is None:
            continue
        寫.筆.用到('錢', *料.起迄(錢))
        寫.筆.寫('價', 物, 寫.數(n), 角色='價錢', 性質=_哪天的(寫, v) or '')
        寫.量的.add(n['位'])
        寫.說過的動.add(v)
        寫.筆.用到('動作', int(料.動[v]['位']), int(料.動[v]['位']) + len(料.動[v]['原字']))
        寫.用字(('now', 'today', 'originally', 'original', 'before', 'new', 'old', 'current'), '時候')
        if (v, x) in 有:
            寫.筆.用到('誰的', *(料.起迄(主們[0]) if 主們[0] in 料.詞 else (int(料.代[主們[0]]['位']), int(料.代[主們[0]]['位']) + len(料.代[主們[0]]['原字']))))

def _標在前面的價(寫) -> None:
    料 = 寫.料
    if not 料.桌.取('變價'):
        return
    for n in 料.數:
        號 = n['跟']
        if n['怎麼跟'] != '修' or 號 not in 料.詞 or int(n['位']) in 寫.用過 or (not n['值'][:1].isdigit()) or 料.桌.取('價'):
            continue
        元 = [m for m in 料.修 if m['號'] == 號 and m['修'].lower() == 'dollar' and m['位'] and (int(m['位']) == int(n['位']) + len(n['原字']) + 1)]
        if not 元 and '$' not in n['原字']:
            continue
        d = 料.詞[號]
        寫.筆.寫('價', 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字'])), 寫.數(n), 角色='價錢', 性質={'那時': '原'})
        寫.量的.add(n['位'])
        寫.用字(('dollar', '$'), '錢')

def _是價名說的(寫, 數) -> bool:
    動 = _價的動(寫, 數)
    return any((x in 寫.料.詞 and _是價名(寫.料.詞[x]['原形']) for x in 寫.料.誰(動, '主')))

def _那時的價(寫, d, 數) -> None:
    料 = 寫.料
    動 = _價的動(寫, 數)
    變的 = [x for x in (*料.誰(動, '受'), *料.誰(動, '主')) if x in 料.詞 and _是價名(料.詞[x]['原形'])] if 料.動[動]['原形'] not in ('be', 'cost') else []
    物 = _哪樣的價(寫, 變的) if 變的 else 寫.一包(d['東西號']) if d['東西號'] in {*料.詞, *料.代} else _哪樣的價(寫, [*料.誰(動, '主'), *料.誰(動, '受')])
    if 物 is None:
        raise _不懂(d['元'])
    v = 料.動[動]
    if d['時候'] == '之後' and v['原形'] != 'be' and (not 料.桌.取('變價')):
        寫.筆.寫('變價', 物, '差', 寫.筆.空('數'), 角色='差')
    if v['原形'] != 'be' and d['時候'] in ('最早', '之後'):
        寫.說過的動.add(動)
        寫.筆.用到('漲跌', int(v['位']), int(v['位']) + len(v['原字']))
        寫.用字(('up', 'down', 'from', 'to'), '漲跌')
        _交代時候(寫, 動)
        寫.用字(('regular', 'usual', 'normal', 'original', 'old', 'previous'), '時候')
        for x in (*料.誰(動, '主'), *料.誰(動, '受'), *料.誰(動, '從'), *料.誰(動, '到')):
            if x in 料.詞 and _是價名(料.詞[x]['原形']):
                寫.筆.用到('價錢', int(料.詞[x]['位']), int(料.詞[x]['位']) + len(料.詞[x]['原字']))
    那時 = {'最早': '原', '現在': '現', '之後': '現'}.get(d['時候'], '') or ('原' if 料.桌.取('變價') and any((數['跟'] in 料.誰(x, '內') for x in 變的)) else '' if d['時候'] else _哪時的價([m['修'] for x in 料.誰(動, '主') for m in 料.修 if m['號'] == x]).replace('現', ''))
    天 = _哪天的(寫, 動) if not 那時 else {}
    if 那時 and (時號 := 升降的.各自的時候(升降的.料(料.行), 動).get(數['跟'])):
        天 = {'那時': 那時, '何時': 寫.筆.名(*料.起迄(時號))}
    if not 那時 and (not 天) and (not isinstance(物, str)):
        寫.筆.寫('率', 寫.筆.空('數'), 物, 寫.物(數['跟']), 寫.數(數), 角色='每一個')
        return
    寫.筆.用到('錢', *料.起迄(數['跟']))
    寫.筆.寫('價', 物, 寫.數(數), 角色='價錢', 性質=天 or ({'那時': 那時} if 那時 else ''))
    寫.說過的動.update({動} if 天 else ())
    寫.用字(('now', 'today', 'originally', 'original', 'before', 'new', 'to', *(('used',) if v['時態'] == '更早' else ())), '時候')

def _價(寫, d) -> None:
    料 = 寫.料
    if d['東西號'] in 料.詞 and 料.詞[d['東西號']]['原形'].lower() in 價錢的.字表()['按期付的'] and (not d['每']) and (d['每幾'] == '1'):
        d = {**d, '東西號': '', '東西': ''}
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 數 is not None and _那裡有(料, 數['跟']):
        return
    if 數 is not None and int(數['位']) in 寫.用過:
        return
    if 數 is None or 數['跟'] not in 料.詞:
        raise _不懂(d['元'])
    if (變 := 料.動.get(_價的動(寫, 數))) and 變['原形'] == 'become' and (變['情形'] in _算數的) and (not d['每']):
        _那時的價(寫, {**d, '時候': '之後'}, 數)
        return
    if (d['時候'] not in ('', '成交') or (d['東西號'] not in {*料.詞, *料.代} and _是價名說的(寫, 數)) or (數['值'] == 'x' and _哪天的(寫, _價的動(寫, 數)))) and (not d['每']) and (d['每幾'] == '1') and (not _字們(料.句, _每的字)):
        _那時的價(寫, d, 數)
        return
    if d['時候'] not in ('', '成交') and (not (d['時候'] == '現在' and d['每幾'] != '1' and (數['值'] == 'x'))):
        raise _不懂(d['元'])
    if d['時候'] == '現在':
        寫.用字(('now', 'today', 'currently'), '時候')
    底, 錢 = (d['東西號'], 寫.物(數['跟']))
    if _買一份(寫, d, 底, 錢, 數):
        return
    for r in 料.角:
        if r['角色'] == '主' and r['誰'] in 料.詞 and (料.類.get(r['號']) != '用錢換進來') and any((k['號'] == r['號'] and k['角色'] == '價' and (k['誰'] == 數['跟']) for k in 料.角)) and (料.跟的數(d['東西號']) is None):
            寫.筆.用到('誰的定價', *料.起迄(r['誰']))
    if d['每']:
        底 = next((r['誰'] for r in 料.角 if r['號'] == 數['跟'] and r['角色'] == '每'), '')
        if d['每幾'] != '1' and 問值.問(d['每'], '一組幾個') and (d['東西號'] in 料.詞) and (組 := 料.跟的數(底)):
            _一組的價(寫, d['東西號'], 錢, 數, 寫.數(組))
            return
        if d['每幾'] != '1' or 底 not in 料.詞 or 料.詞[底]['型別'] == '時間':
            raise _不懂(f"每 {d['每幾']} {d['每']}")
        _每(寫, 底, 錢, 數, (寫.物(d['東西號']),) if d['東西號'] in 料.詞 else ())
        return
    elif d['每幾'] != '1':
        幾 = 料.跟的數(底)
        if 幾 is None or 幾['值'] != d['每幾']:
            raise _不懂(d['元'])
        寫.筆.寫('率', 寫.數(數), 寫.物(底), 錢, 寫.筆.空('數'), 角色='合起來')
        if int(幾['位']) not in 寫.用過:
            寫.筆.寫('量', 寫.筆.空('人'), 寫.物(底), 寫.數(幾), 角色='持有')
        return
    elif 底 in 料.詞 and 料.詞[底]['單複'] == '多' and (not _字們(料.句, _每的字)) and (料.誰(底, '屬') or 查.用處的字('指前面那個') & {*料.句[:料.起迄(底)[0]].lower().split()[-1:]}):
        寫.筆.寫('率', 寫.數(數), 寫.物(底), 錢, 寫.筆.空('數'), 角色='合起來')
        return
    elif 底 in 料.代 and '多' in 料.代[底]['線索'] and (not _字們(料.句, _每的字)):
        寫.筆.寫('率', 寫.數(數), 寫.物(底), 錢, 寫.筆.空('數'), 角色='合起來')
        return
    幾 = 料.跟的數(底)
    if 幾 is not None and (雙 := 數詞.單位的字(幾['原字'], 數詞.一組當一件)) and ((組 := 問值.問(雙[1], '一組幾個', 料.詞[底]['原字'])) != 1):
        _一組的價(寫, 底, 錢, 數, 數字(int(幾['位']) + 雙[0], 雙[1], str(組)))
        return
    if 幾 is not None and 幾['原字'].lower() == 'one':
        寫.用過.add(int(幾['位']))
        _每(寫, 底, 錢, 數, (名字(int(幾['位']), 幾['原字']),))
        return
    標 = next((寫.料.動[x['號']] for x in 語.取欄(寫.料.行, '連') if x['怎麼連'] == '形容' and x['對誰'] == 底 and (x['號'] in 寫.料.動) and (寫.料.類.get(x['號']) == '是')), None)
    標 = 標 or next((料.動[r['號']] for r in 料.角 if r['誰'] == 底 and r['角色'] == '受' and (料.類.get(r['號']) in ('用錢換進來', '用錢換出去')) and _字們(料.句, _每的字)), None)
    _每(寫, 底, 錢, 數, (名字(int(標['位']), 標['原字']),) if 標 else ())
    if 標 and 標['號'] in 料.動 and (not any((x['怎麼連'] == '形容' for x in 語.取欄(料.行, '連')))):
        for k in 料.誰(標['號'], '主'):
            if k in 料.代:
                寫.筆.用到('動手的人', int(料.代[k]['位']), int(料.代[k]['位']) + len(料.代[k]['原字']))

def _買一份(寫, d, 底, 錢, 數) -> bool:
    料 = 寫.料
    動們 = [r['號'] for r in 料.角 if r['角色'] == '受' and r['誰'] == 底 and (料.類.get(r['號']) in ('用錢換進來', '用錢換出去'))]
    if len(動們) != 1 or 底 not in 料.詞 or 料.跟的數(底) or d['每'] or (d['每幾'] != '1') or _字們(料.句, _每的字) or (料.動[動們[0]]['情形'] != '發生') or (數['值'] == 'x'):
        return False
    動, 主們, 多 = (料.動[動們[0]], 料.誰(動們[0], '主'), 料.詞[底]['單複'] == '多')
    賣 = 料.類[動們[0]] == '用錢換出去'
    if len(主們) != 1 or 主們[0] not in {**料.詞, **料.代} or len(料.誰(動們[0], '受')) != 1 or any((x['動號'] == 動們[0] for x in 料.桌.取('進出'))):
        return False
    if 賣 and (主們[0] in 料.詞 and 料.詞[主們[0]]['型別'] != '人' or 多):
        return False
    if 賣 and 動['時態'] != '過去':
        raise _不懂(f"{數['原字']} 是定價還是賣掉收的，看不出來")
    人, 值 = (寫.人(主們[0]), 寫.數(數))
    寫.筆.寫('移轉', *(('外', 人) if 賣 else (人, '外')), 錢, 值, 角色='earn' if 賣 else 'spend', 依=(名字(int(動['位']), 動['原字']),))
    if 多:
        寫.筆.寫('率', 值, 寫.物(底), 錢, 寫.筆.空('數'), 角色='合起來')
    else:
        寫.筆.寫('率', 寫.筆.空('數'), 寫.物(底), 錢, 值, 角色='每一個')
    return True

def _一組的價(寫, 底: str, 錢, 數, 組) -> None:
    寫.筆.寫('率', 寫.數(數), 寫.物(底), 錢, 寫.筆.空('數'), 角色='合起來', 依=tuple(_每字們(寫.料)))
    寫.筆.寫('量', 寫.筆.空('人'), 寫.物(底), 組, 角色='定價')
    寫.用字(('per', 'a', *_每的字), '每一組')

@lru_cache(1)
def _分的動詞() -> frozenset:
    from 詞網帳 import wn
    return frozenset((x for 義 in ('divide.v.01', 'share.v.01', 'share.v.02') for x in wn.synset(義).lemma_names()))

def _比較(寫, d) -> None:
    料, 行 = (寫.料, 比.看得到的(寫.料.行))
    if d.get('動') not in 行.動:
        raise _不懂('比誰 那一行沒寫')
    if _比原來(寫, d) or _比做的(寫, d) or _比兩樣(寫, d) or _做的人多幾個(寫, d['動']):
        return
    是人 = lambda 號: 料.詞.get(號, {}).get('型別') in ('人', '一群人')
    if 是人(d['乙號']) and d['甲號'] in 料.詞 and (not 是人(d['甲號'])) and any((r['誰'] == d['甲號'] and r['依據'].startswith('前面那個') for r in 料.角)):
        raise _不懂('which 說的是前面哪一個')
    處 = lambda x: (行.動[x['動']]['位'], min((int(p) for p in x['數位'].split()), default=0))
    try:
        x = 比.照卡(行, d)
        底 = next((r for r in 料.桌.取('比底') if r['第幾筆'] == d.get('第幾筆')), None)
        寫.比到 = _寫比較(寫, 行, d['動'], x, (寫.比到, min((處(y)[0] if 處(y)[0] > 處(d)[0] else 處(y)[1] for y in 料.桌.取('比誰') if 處(y) > 處(d)), default=10 ** 9)), 底)
    except 比.缺 as e:
        raise _不懂(str(e)) from e
    寫.用過 |= {int(n['位']) for n in 料.數 if not n['值'][:1].isdigit() and n['怎麼跟'] == '其中' and (n['跟'] in (d['物號'], d['物乙號'], d['甲號'], d['乙號']))}
    if any((r['號'] == d['動'] or r['誰'] == d['物號'] for r in 料.角 if r['依據'].startswith('前面那個'))):
        寫.用字(('who', 'that', 'which'), '比較')

def _比做的(寫, d) -> bool:
    料 = 寫.料
    形 = lambda 物: next((x['號'] for x in 語.取欄(料.行, '連') if x['怎麼連'] == '形容' and x['對誰'] == 物 and (x['號'] in 料.動) and (物 in 料.誰(x['號'], '受'))), '')
    物, 乙, 甲事 = (d['甲號'], d['乙號'], 形(d['甲號']))
    數 = next((n for n in 料.數 if n['位'] == d['數位'].split()[0]), None) if d['數位'] else None
    if not 甲事 or d['型'] != '差' or d['用'] != '有' or (物 not in 料.詞) or (數 is None) or (int(數['位']) in 寫.用過) or 料.動[甲事]['原字'].isascii():
        return False
    主 = lambda 事: [x for x in 料.誰(事, '主') if x in {**料.詞, **料.代}]
    甲人 = 主(甲事)
    乙型, 乙事 = (料.詞.get(乙, {}).get('型別', ''), 形(乙))
    if len(甲人) != 1 or (料.數 and any((n['跟'] in (物, 乙) for n in 料.數 if n is not 數))):
        return False
    字 = lambda 事: 名字(int(料.動[事]['位']), 料.動[事]['原字'])
    事們 = lambda **們: {k: 字(v) for k, v in 們.items() if 料.類.get(v) not in ('有', '是')}
    負 = d['值'].startswith('-')
    值 = lambda: 數字(int(數['位']), 數['原字'], ('-' if 負 else '') + 數['值'])
    if 乙事:
        乙人 = 主(乙事) or 甲人
        if len(乙人) != 1 or (乙 in 料.詞 and 料.詞[乙]['原形'] != 料.詞[物]['原形']):
            return False
        寫.筆.寫('比較', 寫.人(甲人[0]), 寫.人(乙人[0]), 寫.物(物), '差', 值(), 角色='差', 性質=事們(事=甲事, 乙事=乙事))
    elif 乙型 in ('人', '一群人') or (乙 in 料.代 and 料.代[乙]['線索'].startswith('人')):
        寫.筆.寫('比較', 寫.人(甲人[0]), 寫.人(乙), 寫.物(物), '差', 值(), 角色='差', 性質=事們(事=甲事))
    elif 乙 in 料.詞 and 乙型 not in ('地方', '時間', '度量', '錢'):
        寫.筆.寫('比物', 寫.人(甲人[0]), 寫.物(物), 寫.物(乙), '差', 值(), 角色='差', 性質=事們(事=甲事))
    elif 乙型 == '時間' and 料.詞[乙]['原字'] in _哪天的字() and (len((時 := [h for h in 料.誰(甲事, '時') if 料.詞.get(h, {}).get('原字') in _哪天的字()])) == 1):
        寫.筆.寫('比較', 寫.人(甲人[0]), 寫.人(甲人[0]), 寫.物(物), '差', 值(), 角色='差', 性質=事們(事=甲事), 依=(寫.物(乙),))
        寫.筆.用到('時候', *料.起迄(時[0]))
    else:
        return False
    寫.用過.add(int(數['位']))
    for 事 in (甲事, 乙事, d['動']):
        if 事:
            寫.說過的動.add(事)
            寫.筆.用到('動作', int(料.動[事]['位']), int(料.動[事]['位']) + len(料.動[事]['原字']))
    return True

def _比兩樣(寫, d) -> bool:
    料, 物, 乙, 動 = (寫.料, d['甲號'], d['乙號'], 寫.料.動[d['動']])
    數 = next((n for n in 料.數 if d['數位'] and n['位'] == d['數位'].split()[0]), None)
    型 = lambda x: 料.詞.get(x, {}).get('型別', '')
    數得 = lambda x: 型(x) not in ('', '地方', '時間', '度量', '錢', '不明') and (型(x) not in ('人', '一群人') or 主(x) or 料.詞[x]['單複'] != '單')
    主 = lambda x: [r['誰'] for r in 料.角 if r['號'] == x and r['角色'] in ('屬', '處') and (r['誰'] in {**料.詞, **料.代}) and (型(r['誰']) != '時間')]
    在, 乙在 = (主(物), 主(乙))
    if 動['原字'] and 動['原字'].isascii() or d['型'] != '差' or d['用'] != '有' or (數 is None) or (int(數['位']) in 寫.用過) or (len(在) != 1) or (not 數得(物)) or any((n['跟'] in (物, 乙) for n in 料.數 if n is not 數)):
        return False
    同 = 乙 in 料.詞 and 料.詞[物]['原形'] == 料.詞[乙]['原形']
    地 = ('容器', '家具', '地方', '車')
    人的 = [乙] if not 乙在 and (型(乙) == '人' and 型(物) != '人' or (型(乙) in 地 and 型(在[0]) in 地)) else 乙在 if len(乙在) == 1 and (同 or 乙 in 料.代) else []
    值 = lambda: 數字(int(數['位']), 數['原字'], ('-' if d['值'].startswith('-') else '') + 數['值'])
    if 人的 and 人的 != 在:
        寫.筆.寫('比較', 寫.人(在[0]), 寫.人(人的[0]), 寫.物(物), '差', 值(), 角色='差')
    elif not 人的 and (not 同) and 數得(乙) and (乙在 in ([], 在)):
        寫.筆.寫('比物', 寫.人(在[0]), 寫.物(物), 寫.物(乙), '差', 值(), 角色='持有')
    else:
        return False
    寫.用過.add(int(數['位']))
    寫.說過的動.add(d['動'])
    return True

def _比原來(寫, d) -> bool:
    料 = 寫.料
    乙 = 料.詞.get(d['乙號'], {})
    if 乙.get('型別') != '時間' or 乙['原字'].lower() not in 查.用處的字('一開始') or d['型'] != '差' or (d['用'] != '有'):
        return False
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 數 is None or int(數['位']) in 寫.用過:
        return False
    主 = d['甲號']
    if 料.詞.get(主, {}).get('型別') in ('人', '一群人', '容器', '家具', '地方', '車') or 主 in 料.代:
        物 = d['物號'] or 數['跟']
        在 = [主]
    else:
        物, 在 = (主, [r['誰'] for r in 料.角 if r['號'] == 主 and r['角色'] in ('處', '屬') and (料.詞.get(r['誰'], {}).get('型別') != '時間')])
    if len(在) > 1:
        return False
    寫.用過.add(int(數['位']))
    誰 = 寫.人(在[0]) if 在 else 寫.筆.空('人')
    n = next((n for n in 寫.筆.數 if n.位 == int(數['位'])))
    寫.筆.寫('比較', 誰, 誰, 寫.物(物) if 物 in 料.詞 else 寫.筆.空('東西', int(料.代[物]['位']), 料.代[物]['原字']), '差', 數字(n.位, n.字, ('-' if d['值'].startswith('-') else '') + 數['值']), 角色='差', 時='現在', 性質={'底時': '最初'})
    寫.筆.用到('比原來', *料.起迄(d['乙號']))
    寫.筆.用到('動作', int(料.動[d['動']]['位']), int(料.動[d['動']]['位']) + len(料.動[d['動']]['原字']))
    return True

def _哪天的字() -> set:
    from 讀者寫行 import 字表
    return {*字表()['哪天的字']}

def _歲數比(寫, 行, 動, x, 甲, 人, 數) -> None:
    if x.型 not in ('差', '倍', '倍差'):
        raise _不懂('歲數跟誰比，沒寫')
    料, 本 = (寫.料, 寫.料.動[動])
    現 = '還沒' if 本['情形'] == '還沒' else 本['時態']
    後 = [d['原字'].lower() for d in 語.取欄(料.行, '旁') if d['寫的'] == '說過的動作' and x.乙 is not None and (int(d['位']) > x.乙.位)]
    乙現 = {'is': '現在', 'are': '現在', 'was': '過去', 'were': '過去', 'will': '還沒'}.get(後[0], '?') if 後 else 現
    if not 後 and x.乙 is not None and any((r['角色'] == '時' and (d := {**料.詞, **料.字}.get(r['誰'])) and d['位'] and (int(d['位']) > x.乙.位) and (d['原字'].lower() in 查.用處的字('今天', '現在')) for r in 料.角)):
        乙現 = '現在'
    向, 幾 = _哪一刻(寫, 動, 現)
    if 乙現 not in (現, '現在'):
        raise _不懂('後面那個人說的是哪一刻，沒讀到')
    倍, 差 = x.值 if x.型 == '倍差' else (x.值, None) if x.型 == '倍' else (None, x.值)
    自己 = 乙現 != 現 and x.乙 is not None and x.乙.代 and (sum((d['號'].startswith('人') for d in 料.詞.values())) == 1)
    if 自己:
        寫.筆.行們.append(語.行('用', '跟自己比', f'{x.乙.字}@{x.乙.位}', 我))
    寫.筆.寫('歲數比', 甲, 甲 if 自己 else 人(x.乙), '無' if 倍 is None else 數(倍), '無' if 差 is None else 數(差), 向, 幾, '那時' if 乙現 == 現 else '現在', 角色='歲數')
    if x.物 is not None:
        寫.筆.用到('年紀', x.物.位, x.物.位 + len(x.物.字))
    寫.用字(('old', 'older', 'younger', 'age', 'as', 'than', 'today'), '年紀')

def _得失(寫, 動: str, 字: str) -> str:
    if 字.isascii():
        向 = 每句出事實._方向().get(字.lower())
        if 向 is None and (真 := 移轉部件.句料(寫.料.行).得失(寫.料.動[動])):
            向 = 真[1] if 真[1] in ('得', '失') else None
        return 向
    類 = 寫.料.類.get(動)
    return '得' if 類 in _得 else '失' if 類 in _失 else None

def 寫成進出(料, 動: str, 字: str) -> bool:
    if not 字.isascii():
        return True
    查 = 移轉部件.句料(料.行)
    return next((查.得失(v) is not None for v in 查.動們 if v['號'] == 動), True)

def _寫比較(寫, 行, 動, x, 界, 底=None) -> int:
    表, 動卡, 筆 = (比.字表(), 行.動[動], 寫.筆)

    def 數(v):
        if v.位 in 寫.用過:
            raise _不懂(f'{v.字} 要入帳兩次')
        寫.用過.add(v.位)
        return 數字(v.位, v.字, str(v))
    字 = lambda n: 名字(n.位, n.字)
    人 = lambda n: 筆.空('人') if n is None else 筆.空('人', n.位, n.字) if n.代 or (行.合字 and ' and ' in n) else 字(n)
    值們 = x.值 if isinstance(x.值, tuple) else (x.值,)
    用們 = [n for n in (x.甲, x.乙, x.物, x.物乙, *值們) if n is not None]
    位們 = {n.位 for n in 用們} | {動卡['位']}
    時, 天, 後天 = _比的時候(寫, 行, 筆, 動)
    甲 = 人(x.甲)
    if x.物乙 is not None:
        事 = {} if x.用 == '有' else {'事': 名字(動卡['位'], 動卡['字'])} if 每句出事實._方向().get(動卡['字'].lower()) in ('得', '失') else None
        if x.型 == '倍差' or 事 is None:
            raise _不懂('還沒有寫法：兩樣東西比的不是有幾個')
        乙物 = 名字(x.物乙.位, x.物乙.字) if x.物乙.字.lower().endswith(' ones') else 字(x.物乙)
        筆.寫('比物', 甲, 字(x.物), 乙物, x.型, 數(x.值), 角色='比' if 事 else '持有', 時=時, 性質=事 or '')
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    if 底 and 底['底'] == '寫的':
        if x.型 == '倍差' or 天 is not None or 後天 is not None or (x.甲 is None):
            raise _不懂('還沒有寫法：跟寫出來的數比，又分了時候')
        字2, _, 位2 = 底['原字'].rpartition('@')
        數(比.名(字2, int(位2)))
        底數 = {'底數': 名字(int(位2), 字2)}
        寫物 = 字(x.物) if x.物 is not None else 筆.空('東西')
        if x.用 == '有' or _得失(寫, 動, 動卡['字']) in ('得', '失'):
            筆.寫('比較', 甲, 甲, 寫物, x.型, 數(x.值), 角色=x.型, 時=時, 性質=底數 if x.用 == '有' else {'事': 名字(動卡['位'], 動卡['字']), **底數})
        else:
            筆.寫('比做量', 甲, 動卡['字'], 甲, x.物.字.replace(' ', '·') if x.物 is not None else '同', x.型, 數(x.值), 角色='做', 時=時, 性質=底數, 依=(名字(動卡['位'], 動卡['字']), *([字(x.物)] if x.物 is not None else [])))
        起, 迄 = (值們[0].位, int(位2) + len(字2))
        for p, w in sorted({(行.字位[k], w) for k, w in 行.字.items()} | {(c['位'], c['字']) for c in 行.卡.values()}):
            if 起 < p < 迄 or (x.乙 is not None and p == x.乙.位):
                筆.用到('從哪裡算', p, p + len(w))
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    進 = _得失(寫, 動, 動卡['字']) if 底 else None
    if 底 and (not 進) and (底['底'] != '那件'):
        raise _不懂(f"還沒有寫法：{動卡['字']} 照手上有的來算")
    if 底 and 進:
        if x.型 == '倍差' or 天 is not None or 後天 is not None:
            raise _不懂(f"還沒有寫法：{動卡['字']} 照另一件事的數來算")
        字2, _, 位2 = 底['原字'].rpartition('@')
        import 補空格
        他, 名 = ({'he': 'm', 'she': 'f'}.get(x.乙.lower()), '' if x.甲.代 else 補空格._性別(str(x.甲)))
        同一人 = x.甲.lower() == x.乙.lower() if x.甲.代 else not (他 and 名 and (他 != 名))
        筆.寫('比較', 甲, 甲 if x.乙.代 and 同一人 else 人(x.乙), 字(x.物) if x.物 is not None else 筆.空('東西'), x.型, 數(x.值), 角色=x.型, 時=時, 性質={'事': 名字(動卡['位'], 動卡['字']), **({'底事': 名字(int(位2), 字2)} if 底['底'] == '那件' else {'底時': 底['底']})})
        for w, _, p in (y.rpartition('@') for y in 底['看過的'].split()):
            筆.用到('從哪裡算', int(p), int(p) + len(w))
        for 收, _ in [y for y in 行.角們(動, '到') if 進 == '失' and y[0] in 行.卡]:
            卡 = 行.卡[收]
            if x.乙.代 and (not 同一人) and ({'him': 'he', 'her': 'she', 'them': 'they', 'it': 'it'}.get(卡['字'].lower()) == x.乙.lower() or (他 and 補空格._性別(卡['字']) == 他)):
                筆.用到('給誰', 卡['位'], 卡['位'] + len(卡['字']))
        if x.乙.代 and 同一人:
            筆.用到('跟自己比', x.乙.位, x.乙.位 + len(x.乙.字))
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    if x.用 == '年齡':
        _歲數比(寫, 行, 動, x, 甲, 人, 數)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    那天 = x.乙 if x.乙 is not None and (not x.乙.代) and any(((c['型'] == '時間' or 比.哪一場(行, k)) and x.乙.位 in (c['位'], 行.名(k).位) for k, c in 行.卡.items())) else 後天 if x.乙 is None else None
    趟 = _比一趟(行, 動, x) if 那天 is None and (天 is None or x.乙 is not None) else None
    if 趟:
        x = x._replace(物=趟, 用=動卡['原'])
    elif (法 := _比屬性(寫, 行, 動, x, 天)) is not None:
        法(甲, 字, 人, 數, 時)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    elif x.用 in {*表['屬性多'].values(), *表['屬性名'].values()} - {'年齡', '重'}:
        raise _不懂(f'還沒有寫法：比屬性 {x.用}')
    這天 = 天
    if 那天 is not None:
        if 天 is None or (not {*那天.lower().split()} & _哪天的字() and (not 比.哪一次(那天))):
            raise _不懂(f'還沒有寫法：兩個時間比 {那天.字}')
        筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        x, 天, 後天 = (x._replace(乙=x.甲), 那天, None)
    if 後天 is not None and (not (x.乙 is not None and x.乙.代)):
        raise _不懂(f'還沒有寫法：兩個時間比 {後天.字}')
    if 天 is not None and 那天 is None and (x.乙 is not None) and (not x.乙.代) and (x.用 != '有') and (天.位 < min(動卡['位'], x.甲.位)):
        筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        天 = None
    自己 = 天 is not None and (那天 is not None or x.乙 is None or (x.乙.代 and x.甲.代 and (x.乙.lower() == x.甲.lower())) or (x.乙.代 and (not x.甲.代)))
    if 自己 and 那天 is None and (x.乙 is not None) and (x.用 != '有'):
        後 = [行.名(k) for k, c in 行.卡.items() if c['型'] == '時間' and c['位'] > x.乙.位]
        if len(後) != 1:
            raise _不懂('跟自己哪一天比，沒寫')
        筆.行們 += [語.行('用', '時候', f'{天.字}@{天.位}', 我)] if 天.位 != 後[0].位 else []
        筆.行們.append(語.行('用', '跟自己比', f'{x.乙.字}@{x.乙.位}', 我))
        天 = 後[0]
    if 自己 and x.用 == '有' and (x.型 in ('差', '倍')) and (x.乙 is None or 那天 is not None):
        筆.寫('比較', 甲, 甲, 字(x.物) if x.物 is not None else 筆.空('東西'), x.型, 數(x.值), 角色=x.型, 性質={'哪天': 字(這天)}, 依=(字(那天),) if 那天 is not None else ())
        if 那天 is None:
            筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    if 天 is not None and (not (自己 and x.用 != '有')):
        raise _不懂(f'還沒有寫法：兩個時間比 {天.字}')
    進出 = not 趟 and x.用 not in ('有', '年齡', '重') and 寫成進出(寫.料, 動, 動卡['字']) and _得失(寫, 動, 動卡['字'])
    乙 = 筆.空('人', 天.位, 天.字) if 自己 and x.乙 is None and 進出 else 甲 if 自己 and x.乙 is None and (x.用 not in ('有', '年齡', '重')) and (not 趟) else 筆.空('人', 天.位, 天.字) if 自己 and x.乙 is None else 甲 if 自己 else 人(x.乙)

    def 物():
        屬字 = next(((行.字位[k], w) for k, w in 行.字.items() if 比.原級(w) in {**表['屬性多'], **表['屬性少']}), ()) if x.用 in ('年齡', '重') else ()
        return 字(x.物) if x.物 is not None else 筆.空('東西', *屬字)
    if x.型 == '倍差':
        if x.用 not in ('有', '年齡', '重') and (not 進出 or 自己):
            raise _不懂(f"還沒有寫法：{動卡['字']} 比幾倍再多幾個")
        筆.寫('比倍差', 甲, 乙, 物(), *map(數, 值們), 角色='持有' if not 進出 else '倍差', 時=時, 性質={'事': 名字(動卡['位'], 動卡['字'])} if 進出 else '')
    elif x.用 in ('有', '年齡', '重') or 進出:
        筆.寫('比較', 甲, 乙, 物(), x.型, 數(x.值), 角色=x.型, 時=時, 性質={'事': 名字(動卡['位'], 動卡['字'])} if 進出 else '', 依=(字(天),) if 自己 and x.乙 is not None else ())
    else:
        if 天 is not None and 趟:
            raise _不懂(f'還沒有寫法：兩個時間比 {天.字}')
        依 = [名字(動卡['位'], 動卡['字'])] + ([字(x.物)] if x.物 is not None else []) + ([字(天)] if 那天 is not None else [])
        另 = next((v for k, v in 行.動.items() if k != 動 and x.乙 is not None and (x.乙.位 < v['位']) and (v['原'] not in (*表['有'], *表['重說'].values())) and (x.乙.位 in {行.名(k2).位 for k2, _ in 行.角們(k, '主') if k2 in 行.卡})), None)
        if 另 and (not 趟) and (另['原'] != 動卡['原']):
            raise _不懂(f"前面是 {動卡['字']}，後面是 {另['字']}，比的不是同一件事")
        if 自己 and x.乙 is None and (not 趟):
            筆.行們.append(語.行('用', '時候', f'{天.字}@{天.位}', 我))
        單 = x.物.字.replace(' ', '·') if x.物 is not None else '同'
        筆.寫('比做量', 甲, 動卡['字'], 乙, 單, x.型, 數(x.值), 角色='比' if 趟 else '做', 時=時, 性質={'事': 名字(另['位'], 另['字'])} if 另 else '', 依=tuple(依))
    return _比的交代(行, 筆, 動, 用們, 位們, 界)

def _比屬性(寫, 行, 動, x, 天):
    表 = 比.字表()
    if 天 is not None or x.乙 is None or x.用 not in (*_量得到, '價錢'):
        return None
    if x.用 == '價錢':

        def 寫價(甲, 字, 人, 數, 時):
            if x.型 not in ('差', '倍', '多成', '少成'):
                raise _不懂('價錢比幾倍再多幾元，還不會')
            if any((行.卡.get(k, {}).get('多') and 行.動[動]['字'].lower() != 'cost' for k, _ in 行.角們(動, '主'))) or any((n.代 for n in (x.甲, x.乙))):
                raise _不懂('比價錢的是哪一樣東西，沒說清楚')
            寫.筆.寫('價比', 字(x.甲), 字(x.乙), x.型, 數(x.值), 角色='價錢比', 依=(字(x.物),) if x.物 is not None else ())
        return 寫價
    另外的 = {表['屬性多'].get(比.原級(w)) for k, w in 行.字.items() if 行.字位[k] > x.乙.位} - {None}
    if 另外的 or (x.乙.代 and x.甲.代 and (x.乙.lower() == x.甲.lower())) or x.乙.lower() == 'it' or (x.甲.lower() == 'it' and x.用 == '長' and (x.物 is None)):
        return None

    def 寫尺寸(甲, 字, 人, 數, 時):
        if x.型 not in ('差', '倍', '倍差'):
            raise _不懂(f'{x.用} 多幾成，還不會')
        高 = x.用 == '長' and any((行.卡.get(k, {}).get('型') == '人' for k, _ in 行.角們(動, '主')))
        種 = '高' if 高 else x.用
        if x.型 == '差' and x.值.字.lower() == 'x' and (x.物 is not None):
            寫.筆.寫('尺寸差', 甲, 人(x.乙), 種, x.物.字.replace(' ', '_'), 數(x.值), 角色='尺寸相比', 依=(字(x.物),))
            寫.用字(_尺寸的字, '哪一種尺寸')
            return
        倍, 差 = (數(v) for v in x.值) if x.型 == '倍差' else ('1', 數(x.值)) if x.型 == '差' else (數(x.值), '0')
        if x.物 is None and x.型 != '倍':
            raise _不懂('差多少沒寫單位')
        if x.甲.split()[-1].lower() == x.乙.split()[-1].lower() and ("'s " in x.甲 + x.乙 or any((n.split()[0].lower() in ('his', 'her', 'their', 'its', 'my', 'your', 'our') for n in (x.甲, x.乙)))):
            raise _不懂(f'{x.甲} 和 {x.乙} 都叫 {x.甲.split()[-1]}，尺寸還分不開')
        寫.筆.寫('尺寸比', 甲, 種, 人(x.乙), 種, 倍, 差, x.物.字.replace(' ', '_') if x.物 is not None else '沒寫', 角色='尺寸相比', 依=(字(x.物),) if x.物 is not None else ())
        寫.用字(_尺寸的字, '哪一種尺寸')
    return 寫尺寸

def _比一趟(行, 動, x):
    from 事實_做量 import _換成
    表 = 比.字表()
    if x.型 not in ('差', '倍') or 行.動[動]['原'] == 'be' or 行.動[動]['原'] in 表['有']:
        return None
    if x.物 is not None and (_換成(x.物.lower()) or x.物.lower() in 表['一趟的量']):
        號 = next((k for k, c in 行.卡.items() if c['位'] == x.物.位), None)
        for 每, _ in 行.角們(號, '每') if 號 else ():
            if 行.卡.get(每, {}).get('位') != x.物.位 + len(x.物.字) + 5:
                raise _不懂('還沒有寫法：每小時幾哩的差，基本行沒留原字')
            return 比.名(f"{x.物.字} per {行.卡[每]['字']}", x.物.位)
        return x.物
    if x.物 is not None and 行.角們(動, '久'):
        return x.物
    if x.型 == '倍' and x.物 is None and (x.用 in 表['一趟的屬性']):
        return next((比.名(w, 行.字位[k]) for k, w in 行.字.items() if 表['屬性多'].get(w.lower()) == x.用), None)
    return None

def _比的時候(寫, 行, 筆, 動) -> tuple:
    表, 時, 日們 = (比.字表(), 寫.時 or '沒說', [])
    們 = [(行.字位[k], 行.字[k]) for k, _ in 行.角們(動, '時') if k in 行.字] + [(行.名(k).位, 行.名(k).字) for k, _ in 行.角們(動, '時') if k in 行.卡] + [(行.字位[k], w) for k, w in 行.字.items() if w.lower() in 表['現在字']]
    for p, w in sorted(set(們)):
        if w.lower() in 表['現在字']:
            時 = '現在'
        elif w.lower() not in 表['先後字']:
            日們.append(比.名(w, p))
            continue
        筆.行們.append(語.行('用', '時候', f'{w}@{p}', 我))
    than = max((行.字位[k] for k, w in 行.字.items() if w.lower() in ('than', 'as')), default=10 ** 9)
    前, 後 = ([d for d in 日們 if d.位 < than], [d for d in 日們 if d.位 > than])
    if len(前) > 1 or len(後) > 1:
        raise _不懂(f'還沒有寫法：兩個時間比 {日們[-1]}')
    return (時, (前 or 後 or [None])[0], 後[0] if 前 and 後 else None)

def _比的交代(行, 筆, 動, 用們, 位們, 界) -> int:
    表 = 比.字表()
    的 = {w.lower() for k in ('多', '少', '同', '標準', '量名', '屬性名', '倍字尾', '計') for w in 表[k]}
    起, 迄 = (min(位們), max((n.位 + len(n.字) for n in 用們)))
    候 = {(行.字位[k], w) for k, w in 行.字.items()} | {(p, w) for w, p, _ in 行.量字} | {(c['位'], c['字']) for c in 行.卡.values()}
    句型 = {(行.動[動]['位'], 行.動[動]['字'])}
    for p, w in 候:
        if not (max(界[0], 0) <= p < 界[1] and p not in {n.位 for n in 用們} and (起 - 20 <= p <= 迄 + 8)):
            continue
        低 = w.lower()
        if 低 in 的 or 比.原級(w) in {**表['屬性多'], **表['屬性少']} or (低 in 表['重說'] and p > 迄 - 1) or (p == 迄 + 1 and 低 in (行.動[動]['原'], 行.動[動]['字'].lower())):
            句型.add((p, w))
    句型 |= {(p, w) for w, p in 行.合字}
    for k, v in 行.動.items():
        if k != 動 and (v['原'] in 表['拿來比'] or (any((線.startswith('前面那個') for _, 線 in 行.角們(k, '受'))) and v['原'] in (行.動[動]['原'], 'have'))):
            句型.add((v['位'], v['字']))
    if 行.那裡有(動):
        for h in {對 for _, 角, 對, _ in 行.角 if 角 == '處'} | {對 for 對, _ in 行.角們(動, '主')}:
            if h in 行.卡:
                筆.行們.append(語.行('用', '地方', f"{行.卡[h]['字']}@{行.卡[h]['位']}", 我))
    向字 = [w for _, w in 句型 if w.lower() in 表['多'] + 表['少']]
    if len(向字) > 1:
        raise _不懂(f"有 {len(向字)} 個比較的字：{'、'.join(向字)}")
    for p, w in sorted(句型):
        筆.行們.append(語.行('用', '句型', f'{w}@{p}', 我))
    for p, w in sorted({z for n in 用們 for z in n.用}):
        筆.行們.append(語.行('用', '主語', f'{w}@{p}', 我))
    return 迄

def _這段時間做多少(寫) -> None:
    料 = 寫.料
    for d in 料.桌.取('趟'):
        x = next((n for n in 料.數 if n['值'] == 'x' and n['跟'] in 料.誰(d['動'], '受') and (int(n['位']) not in 寫.用過)), None)
        if d['哪種'] != '久' or x is None or x['跟'] not in 料.詞 or (料.詞[x['跟']]['型別'] == '時間') or (d['誰'] not in {**料.詞, **料.代}) or (d['情形'] not in _算數的) or 料.誰(d['動'], '比') or any((t['動'] == d['動'] and t['哪種'] != '久' for t in 料.桌.取('趟'))):
            continue
        動, 單 = (料.動[d['動']], 料.詞[x['跟']])
        量 = _量的(寫, 單)
        寫.筆.寫('做量', _誰或什麼(寫, d['誰']), 動['原字'], 量.字.replace(' ', '·'), 寫.數(x), 角色='做', 依=(名字(int(動['位']), 動['原字']), 量))
        寫.做的x.add(int(x['位']))

def _過(寫, d) -> None:
    料, 動 = (寫.料, 寫.料.動[d['動']])
    x = next((n for n in 料.數 if n['值'] == 'x' and n['跟'] in 料.詞), None)
    數們 = [n for n in 料.數 if n['值'] == d['值'] and n['跟'] in 料.詞 and (料.詞[n['跟']]['原形'] == d['單位']) and (int(n['位']) not in 寫.用過)]
    if x is None or d['方向'] != '往後' or len(數們) != 1 or (d['從哪'] not in ('前一件', '現在')):
        raise _不懂('「過」還不會記帳')
    單 = 料.詞[數們[0]['跟']]
    時, 做 = (名字(int(單['位']), 料.照原句(單)), 名字(int(動['位']), 動['原字']))
    寫.筆.寫('做量', '無', 動['原字'], 時.字, 寫.數(數們[0]), 角色='過了', 依=(做, 時))
    寫.用字(('after',), '過了多久')

def _量的(寫, 單):
    from 事實_做量 import _換成
    料, 內 = (寫.料, 寫.料.誰(單['號'], '內'))
    短 = 名字(int(單['位']), 料.照原句({**單}))
    if len(內) != 1 or 內[0] not in 料.詞 or _換成(單['原形']):
        return 短
    起, 迄 = 料.起迄(內[0])
    return 名字(短.位, 料.句[短.位:迄]) if 料.句[短.位 + len(短.字):起] == ' of ' else 短

def _另一次(寫, d) -> bool:
    料, 時 = (寫.料, lambda v: {x for x in 寫.料.誰(v, '時') if x in 寫.料.詞})
    return any((x['動'] != d['動'] and x['動'] in 寫.件 and (x['哪種'] == d['哪種']) and (x['單位'] == d['單位']) and (x['誰'] == d['誰']) and (料.動[x['動']]['原形'] == 料.動[d['動']]['原形']) and 時(x['動']) and (時(d['動']) - 時(x['動'])) for x in 料.桌.取('趟')))

def _走還是做(寫, d, 單) -> str:
    import 事實_做量
    from 時間速度讀者 import _是走, _表
    種, 動 = (事實_做量._單位(單)[0], 寫.料.動[d['動']])
    if d['情形'] == '停著' and {料字['原字'].lower() for x in 寫.料.誰(d['動'], '時') if (料字 := (寫.料.字.get(x) or 寫.料.詞.get(x)))} & {*_表['接著']}:
        return '停·接著'
    if d['情形'] == '停著':
        return '其中停' if any((x['哪種'] == '多久' and x['動'] == d['動'] and (x['誰'] in 寫.料.誰(d['動'], '時')) for x in 寫.料.桌.取('大小'))) else '停'
    if not ((種 in ('長', '時') or d['哪種'] == '遠' or '街上量路的' in 查.字的用處(d['單位'])) and (動['原形'] in _表['走'] or _是走(動['原字']) or (not 動['原字'].isascii() and 寫.料.類.get(d['動']) == '移動'))):
        return '做'
    寫.用字(tuple(查.用處的字('回來', '回家')), '去哪裡')
    寫.用字(tuple(查.用處的字('東南西北')), '往哪邊')
    去 = [x for x in 寫.料.誰(d['動'], '到') if x in 寫.料.詞 and 寫.料.詞[x]['型別'] not in ('人', '動物', '時間', '度量', '錢')]
    上班 = [v for v in 寫.料.動.values() if v['原形'] in _表['在做工'] and v['號'] != d['動'] and 寫.料.句[:int(v['位'])].endswith(' to ') and (not 寫.料.誰(v['號'], '受'))]
    if not 去 and len(上班) == 1:
        寫.筆.用到('去哪裡', int(上班[0]['位']), int(上班[0]['位']) + len(上班[0]['原字']))
        寫.用字(('to',), '去哪裡')
        return '走·地' + 上班[0]['原字']
    向 = {料字['原字'].lower() for r in 寫.料.角 if r['號'] == d['動'] and r['寫的'] == '往哪邊走' and ('東南西北' in 查.字的用處((料字 := (寫.料.字.get(r['依據']) or 寫.料.詞.get(r['依據']) or {'原字': ''}))['原字'])) and (n := 寫.料.跟的數(r['誰'])) and (d['值'] in (n['值'], _當作的數 if n['值'] == 'x' else n['值']))}
    if not 去 and len(向) == 1:
        return '走·地' + 向.pop()
    if len(去) != 1:
        return '走'
    寫.筆.用到('去哪裡', *寫.料.起迄(去[0]))
    寫.用字(('to', 'the', 'a', 'an'), '去哪裡')
    return '走·地' + 寫.料.照原句(寫.料.詞[去[0]]).replace(' ', '_')

def _登記字(名: str) -> list:
    from 讀者寫行 import 字表
    return 字表()[名]

def _繞圈(寫) -> None:
    import 數詞
    料 = 寫.料
    for 號, v in 料.動.items():
        處, 主 = ([r for r in 料.角 if r['號'] == 號 and r['角色'] == '處' and (r['依據'] == 'around')], 料.誰(號, '主'))
        幾次 = [n for x in 料.誰(號, '次') for n in 料.數 if n['跟'] == x and n['怎麼跟'] == '次數']
        一次 = [m for m in 料.修 if m['號'] == 號 and m['位'] and (數詞.次數詞.get(m['修'].lower()) == 1)]
        if len(處) != 1 or len(主) != 1 or 料.類.get(號) != '移動' or (v['情形'] not in _算數的) or (len(幾次) + len(一次) != 1):
            continue
        什麼 = 處[0]['誰']
        if 什麼 in 料.詞 and {'boundary', 'extremity', 'perimeter'} & {*料.詞[什麼]['屬於'].split()} | {'perimeter'} & {料.詞[什麼]['原形']}:
            if len((屬 := (料.誰(什麼, '屬') or 料.誰(什麼, '內')))) != 1:
                continue
            寫.筆.用到('邊上', *料.起迄(什麼))
            什麼 = 屬[0]
        if 什麼 not in {**料.詞, **料.代}:
            continue
        寫.筆.寫('繞', 寫.人(主[0]), v['原字'], 寫.物(什麼) if 什麼 in 料.詞 else 寫.筆.空('東西', int(料.代[什麼]['位']), 料.代[什麼]['原字']), 寫.數(幾次[0]) if 幾次 else '1', 角色='走', 依=(名字(int(v['位']), v['原字']),))
        寫.繞著.add(號)
        寫.用字(('around', 'once', 'times', 'the', 'of'), '繞幾圈')

def _趟(寫, d) -> None:
    料, 動 = (寫.料, 寫.料.動.get(d['動']))
    if d['哪種'] == '久' and d['單位'] == 'year' and any((x['從哪'] == '西元' and (x['動'], x['值']) == (d['動'], d['值']) for x in 料.桌.取('過'))):
        return
    其中 = 動 and d['情形'] == '停著' and (d['誰'] == '空') and (動['原形'] in ('include', 'contain'))
    if not 動 or d['情形'] not in (*_算數的, '停著', *(('能',) if d['哪種'] == '快' else ())) or (not 其中 and d['誰'] not in {**料.詞, **料.代}) or (d['哪種'] not in ('快', '久', '遠') and d['動'] not in 寫.繞著):
        raise _不懂(d['單位'] or '趟')
    次 = None
    if d['每'] == 'time':
        次們 = [x for x in 料.桌.取('趟') if x['單位'] == 'time' and x['動'] == d['動'] and (x['哪種'] == '快')]
        次 = next((n for n in 料.數 if len(次們) == 1 and n['值'] == 次們[0]['值'] and ('times' in (料.句[int(n['位']):].split() + ['', ''])[:2]) or n['原字'].lower() in ('twice', 'thrice', 'once')), None)
        if 次 is None or d['每幾'] != '1' or 次們[0]['每幾'] != '1':
            raise _不懂('一次多少，幾次沒說')
        d = {**d, '每': 次們[0]['每']}
    elif d['單位'] == 'time':
        if any((x['每'] == 'time' and x['動'] == d['動'] for x in 料.桌.取('趟'))):
            return
        if d['動'] in 寫.繞著:
            return
        raise _不懂('只說幾次')
    數們 = [n for n in 料.數 if d['值'] in (n['值'], _當作的數 if n['值'] == 'x' else n['值']) and n['跟'] in 料.詞 and (料.詞[n['跟']]['原形'] == d['單位']) and (int(n['位']) not in 寫.用過)]
    if len(數們) > 1 and d['哪種'] == '久':
        數們 = [n for n in 數們 if n['跟'] in 料.誰(d['動'], '久')]
    if len(數們) != 1:
        raise _不懂(d['值'])
    單 = {**料.詞[數們[0]['跟']]}
    量 = _量的(寫, 單)
    單['原字'] = 量.字
    誰, 做, 依 = ('無' if 其中 else 寫.人(d['誰']) if d['哪種'] == '快' and 料.類.get(d['動']) != '移動' else _誰或什麼(寫, d['誰']), 動['原字'], [名字(int(動['位']), 動['原字']), 名字(int(單['位']), 單['原字']), *寫.再一筆(數們[0])])
    if 其中:
        依 += [名字(int(料.詞[x]['位']), 料.詞[x]['原字']) for x in 料.誰(d['動'], '受') if x in 料.詞]
    if not any((x['原形'] == 'have' for x in 料.動.values())):
        寫.用字(('has', 'have', 'had'), '動作')
    if d['哪種'] != '快':
        if 數們[0]['值'] == 'x' and _這次多幾個(寫, 數們[0]['跟'], 數們[0]):
            return
        寫.件[d['動']] = 寫.筆.寫('做量', 誰, 做, 單['原字'].replace(' ', '·'), 寫.數(數們[0]), 角色=('其中停' if 其中 else _走還是做(寫, d, 單['原字'])) + ('·合計' if 數們[0]['值'] == 'x' and 料.誰(d['動'], '共') else '·另次' if _另一次(寫, d) else ''), 依=tuple(依))
        return
    底 = [t for t in 料.詞.values() if t['原形'] == d['每'] and (int(t['位']) > int(單['位']) or t['號'] in 料.誰(d['動'], '每') or (not t['原字'].isascii())) and (料.跟的數(t['號']) is not 數們[0]) and ((n := 料.跟的數(t['號'])) is None or n['原字'].lower() in ('a', 'an', *_每的字) or n['怎麼跟'] == '每一份' or (n['值'] in ('every', 'each')))]
    if d['每幾'] != '1':
        底 = [t for t in 料.詞.values() if t['原形'] == d['每'] and any((n['跟'] == t['號'] and n['值'] == d['每幾'] for n in 料.數))]
    if len(底) != 1:
        raise _不懂(f"每 {d['每幾']} {d['每']}")
    性質 = {}
    if (幾 := next((n for n in 料.數 if d['每幾'] != '1' and n['跟'] == 底[0]['號'] and (n['值'] == d['每幾'])), None)):
        寫.數(幾)
        性質 = {'每幾': 寫.筆.名(int(幾['位']), int(幾['位']) + len(幾['原字']))}
    if d['每'] not in ('hour', 'minute', 'second') and any((料.詞.get(x, {}).get('型別') == '時間' and 料.詞[x]['原形'] != 'time' and (x != 底[0]['號']) and (not (d['每'] == 'day' and '一天裡的時段' in 查.字的用處(料.詞[x]['原形']))) for x in (*料.誰(d['動'], '時'), *料.誰(d['動'], '處')))):
        raise _不懂('只有某幾天這樣')
    if 次:
        寫.數(次)
        性質 = {'幾次': 寫.筆.名(int(次['位']), int(次['位']) + len(次['原字']))}
        寫.用字(('times',), '幾次')
    for x in 料.誰(d['動'], '為'):
        if x in 料.詞 and 料.跟的數(x) is None and 事實_做量._是一趟(料.詞[x]['原形']):
            寫.筆.用到('整趟', *料.起迄(x))
            for m in 料.修:
                if m['號'] == x and m['位'] and ('整段連著' in 查.字的用處(m['修'].lower())):
                    寫.筆.用到('整趟', int(m['位']), int(m['位']) + len(m['修']))
    寫.筆.寫('做率', 誰, 做, 單['原字'].replace(' ', '·'), 料.照原句(底[0]), 寫.數(數們[0]), 角色=_走還是做(寫, d, 單['原字']), 依=(*依, 名字(int(底[0]['位']), 料.照原句(底[0])), *_每字們(料)), 性質=性質)
    if not 料.誰(d['動'], '比'):
        寫.用字(查.用處的字('又一份'), '再一筆')
    寫.每過 = True
    類 = 料.類.get(d['動'])
    if 類 == '做出' and (not 料.會做事(d['誰'])) and (單['型別'] != '錢') and ('印在紙上' in 查.字的用處(動['原形'])):
        return
    if 類 == '移動' and (單['型別'] == '度量' and (not 單位換算.倍(單['原形'], 'liter')) and 單位換算.倍(單['原形'], 'meter') or '街上量路的' in 查.字的用處(d['單位'])):
        return
    if 類 in ('有', '是') and 移轉部件.字['加動詞'].get(動['原形']) == '得':
        類 = '拿到'
    向 = ('外', 誰) if 類 in _得 else (誰, '外') if 類 in _失 else None
    箱, 哪邊 = 料.流過的箱(d['動'], 單['原形'])
    if 箱:
        內 = 料.誰(單['號'], '內')
        物 = 寫.筆.名(料.起迄(單['號'])[0], 料.起迄(內[0])[1]) if len(內) == 1 and 內[0] in 料.詞 else 寫.物(單['號'])
        寫.用字({r['依據'].lower() for r in 料.角 if r['號'] == d['動'] and r['誰'] == 箱 and (r['角色'] in ('到', '從'))}, '流到哪裡')
        if any((r['號'] == d['動'] and r['誰'] == 箱 and (r['依據'] == 'of') for r in 料.角)):
            寫.用字(('out',), '流到哪裡')
        另 = '外' if d['誰'] in 料.詞 and (not 料.會做事(d['誰'])) else 誰
        寫.筆.寫('做流', 誰, 做, 物, *((另, 寫.人(箱)) if 哪邊 == '進' else (寫.人(箱), 另)), 角色='流進' if 哪邊 == '進' else '流出', 依=(依[0],))
        return
    灌 = [x for x in 料.誰(d['動'], '受') if x != 單['號'] and (x in 料.詞 or x in 料.代)]
    if 灌 and '灌進去' in 查.字的用處(動['原形']) and (單['號'] in 料.誰(d['動'], '量')):
        寫.筆.寫('做流', 誰, 做, 寫.一包(單['號']), '外', 寫.人(灌[0]), 角色='流進', 依=(依[0],))
        return
    if 類 == '移動' and d['誰'] in 料.詞 and (not 料.會做事(d['誰'])) and (單['型別'] != '時間') and (not 料.誰(d['動'], '到')) and (not 料.誰(d['動'], '從')):
        後 = next((c['原字'] for c in 料.字.values() if int(c['位']) == int(動['位']) + len(動['原字']) + 1), '')
        if (方 := ({'流進去', '流出來'} & 查.字的用處(後))):
            桶 = 寫.筆.空('東西', int(料.詞[d['誰']]['位']), 料.詞[d['誰']]['原字'])
            寫.用字((後.lower(),), '往哪裡流')
            寫.筆.寫('做流', 誰, 做, 寫.一包(單['號']), *(('外', 桶) if 方 == {'流進去'} else (桶, '外')), 角色='流進' if 方 == {'流進去'} else '流出', 依=(依[0],))
            return
    if 類 == '交出去' and d['誰'] in 料.詞 and (not 料.會做事(d['誰'])) and (not 料.誰(d['動'], '到')):
        向 = ('外', 寫.筆.空('東西', int(料.詞[d['誰']]['位']), 料.詞[d['誰']]['原字']))
    那頭 = [x for x in 料.誰(d['動'], '到' if 類 in _失 else '從') if x in 料.代 or 料.詞.get(x, {}).get('型別') in ('人', '一群人')] if 向 else []
    if len(那頭) == 1:
        向 = (誰, 寫.人(那頭[0])) if 類 in _失 else (寫.人(那頭[0]), 誰)
    elif 向 and 類 in _得 and any(map(移轉部件.一定有對方, (動['原形'], *(f"{動['原形']} {m['修']}" for m in 料.修 if m['號'] == d['動'])))):
        向 = (寫.筆.空('人'), 誰)
        for m in 料.修:
            if m['號'] == d['動'] and m['位'] and 移轉部件.一定有對方(f"{動['原形']} {m['修']}"):
                寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    if 向 == (誰, '外') and '抽走' in 查.字的用處(動['原形']) and (d['誰'] in 料.詞) and (not 料.會做事(d['誰'])) and (not 料.誰(d['動'], '從')):
        向 = (寫.筆.空('東西', int(料.詞[d['誰']]['位']), 料.詞[d['誰']]['原字']), '外')
    if 向 and 單['號'] in 料.誰(d['動'], '受') and (單['型別'] != '時間'):
        寫.筆.寫('做流', 誰, 做, 寫.一包(單['號']), *向, 角色='流出' if 向[0] == 誰 else '流進', 依=(依[0],))

def _當成幾個(料, 數) -> dict | None:
    起 = int(數['位'])
    行們 = [語.改(x, 值='20', 原字='20', 怎麼跟='其中') if 語.種類(x) == '數' and 語.拆(x)[1]['位'] == 數['位'] else x for x in 料.行 if not (語.種類(x) == '字' and 起 <= int(語.拆(x)[1]['位'] or -1) < 起 + len(數['原字']) and (語.拆(x)[1]['號'] != 數['跟']))]
    們 = [x for x in 語.取欄(移轉部件.讀(行們), '進出') if _在(x['依據']) == 數['位']]
    return 們[0] if len(們) == 1 and 們[0]['情形'] in _算數的 and (們[0]['來'] != '外') and (not 們[0]['留下']) else None

def _最早有的(寫, 動: str) -> bool:
    料 = 寫.料
    if 動 not in 料.動 or 料.動[動]['情形'] != '發生':
        return False
    if 料.動[動]['原形'] in ('start', 'begin'):
        return True
    起 = int(料.動[動]['位'])
    return 料.類.get(動) == '有' and (any((p > 起 and _時候的話.get(話.lower()) == '起初' for p, 話 in 寫.時話)) or any((m['號'] == 動 and m['修'].lower() in 查.用處的字('一開始') for m in 料.修)))

def _那一個(寫, 號們) -> tuple:
    們 = [n for h in 號們 if h in 寫.料.詞 and 寫.料.詞[h]['型別'] in ('容器', '地方', '家具') for n in 寫.料.數 if n['跟'] == h and n['怎麼跟'] == '幾個' and (n['值'] == '1') and (not 查.數是(n, '一個'))]
    return tuple((寫.數(n) for n in 們))

def _成(寫, d) -> None:
    料, 號 = (寫.料, d['誰的'].split('@')[0])
    if d['動'] in 寫.說過的動:
        return
    if d['數位'].split('@')[0] in {str(x) for x in 寫.用過}:
        return
    if d['數位'].split('@')[0] in 寫.哪一點的:
        return
    數 = next((n for n in 料.數 if n['位'] == d['數位'].split('@')[0]), None) or next(({'原字': m['修'], '位': m['位']} for m in 料.修 if m['號'] == d['動'] and m['位'] == d['數位'].split('@')[0] and ('全部' in 查.字的用處(m['修']))), None)
    if 數 is None:
        raise _不懂(d['值'])
    進 = _當成幾個(料, 數) if d['怎麼'] == '佔' else None
    if d['怎麼'] == '佔' and (not 進):
        if not _一份(寫, 數['跟'], 數):
            _佔(寫, 號, 數)
        return
    主 = 料.誰(d['動'], '主')
    if d['怎麼'] in ('變少', '變多'):
        if any((x['數位'] == d['數位'].split('@')[0] for x in 料.桌.取('變價'))) and 料.桌.取('價'):
            return
        _變(寫, d, 號, 數)
        return
    兩頭 = 移轉部件.兩頭(料.行, d['動']) or ()
    if not 進 and (d['怎麼'] != '拿走' or (len(主) != 1 and (not 兩頭)) or 兩頭[:1] == ('外',) or (料.動.get(d['動'], {}).get('情形') not in _算數的)):
        raise _不懂(數['原字'])
    if not 進:
        到, 從, 類 = (料.誰(d['動'], '到'), 料.誰(d['動'], '從'), 料.類.get(d['動']))
        if 類 == '放':
            到 = 到 or [r['誰'] for r in 料.角 if r['號'] == d['動'] and r['角色'] == '處' and (r['依據'] == '語序')]
        if len(到) > 1 or len(從) > 1:
            raise _不懂('給了好幾個人')
        if 到 and (幾 := 料.跟的數(到[0])):
            if 幾['值'] != '1' and (not 查.數是(幾, '一個')):
                raise _不懂(f"{料.動[d['動']]['原字']} 進哪一個")
        if 類 == '放':
            寫.用字(('into', 'onto'), '放到哪')
        誰 = lambda x: 寫.筆.空('人') if x == '空' else 寫.人(x)
        頭尾 = 兩頭 or (從[0] if 從 else '空' if 類 == '拿到' else 主[0], 到[0] if 到 else 主[0] if 類 == '拿到' else '外')
        來, 去 = map(誰, 頭尾)
        _從哪到哪的字(寫, d['動'], 頭尾)
        for m in 料.修 if 頭尾[1] == '外' else ():
            if m['號'] == d['動'] and m['位'] and ('流出來' in 查.字的用處(m['修'])):
                寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
        if 主 and 主[0] not in ('空', *頭尾, 號):
            寫.筆.用到('動手的人', *料.起迄(主[0]))
    if any((x['怎麼連'] == '形容' and x['對誰'] == 號 and (料.動.get(x['號'], {}).get('原形') in ('remain', 'leave')) for x in 語.取欄(料.行, '連'))):
        底 = '現在'
        寫.用字(('that', 'which', 'remained', 'left'), '剩下的')
    else:
        底 = ''
    除 = ()
    if d['值'] == '1' and {'全部', '每一個'} & {*查.字的用處(數['原字'])}:
        寫.用過.add(int(數['位']))
        值, 底 = (數字(int(數['位']), 數['原字'], '1'), '現在')
    else:
        值 = 寫.數(數)
        if d['值'] != 數['值']:
            值 = 數字(int(數['位']), 數['原字'], d['值'])
            除 = tuple(_字們(料.句, ('all', 'but', 'except')))
    自己是其餘 = 料.是其餘(號) and 料.詞[號]['原形'].lower() in 查.用處的字('其餘')
    if 自己是其餘:
        底 = '現在'
    物 = 寫.筆.空('東西', int(料.詞[號]['位']), 料.詞[號]['原字']) if 自己是其餘 else 寫.物(號) if 號 else 寫.筆.空('東西')
    if 號 in 料.詞 and (剩 := next((m for m in 料.修 if m['號'] == 號 and m['位'] and (m['修'].lower() in 查.用處的字('其餘'))), None)):
        物, 底 = (寫.筆.名(int(料.詞[號]['位']), 料.起迄(號)[1]), '現在')
        寫.筆.用到('剩下的', int(剩['位']), int(剩['位']) + len(剩['修']))
    if 號 in 料.詞 and (not 底) and (原 := next((m for m in 料.修 if m['號'] == 號 and m['位'] and (m['修'].lower() in 查.用處的字('原來那些'))), None)):
        物, 底 = (寫.筆.名(int(料.詞[號]['位']), 料.起迄(號)[1]), '最初')
        寫.筆.用到('原來那些', int(原['位']), int(原['位']) + len(原['修']))
    if not 底 and (那 := next((x['號'] for x in 語.取欄(料.行, '連') if x['怎麼連'] == '形容' and x['對誰'] == 號 and _最早有的(寫, x['號'])), None)):
        if 料.誰(那, '到'):
            raise _不懂('started with … to')
        誰 = 料.誰(那, '主')
        if len(誰) != 1 or (誰 != 主 and (not (誰[0] in 料.代 and 主[0] in 料.代 and (料.代[誰[0]]['原字'].lower() == 料.代[主[0]]['原字'].lower())))):
            raise _不懂('started with')
        底 = '最初'
        卡 = 料.代.get(誰[0]) or 料.詞[誰[0]]
        寫.筆.用到('原來那些', int(卡['位']), int(卡['位']) + len(卡['原字']))
        寫.用字(('started', 'began', 'with', *查.用處的字('一開始')), '原來那些')
    哪一堆 = '' if 底 else 寫.筆.空('底', int(料.代[號]['位']), 料.代[號]['原字']) if 號 in 料.代 else 寫.筆.空('底', int(數['位']), 數['原字'])
    if 進:
        _進出(寫, 進, (物, 值, 底 or 哪一堆), 除)
        return
    寫.筆.寫('取分', 來, 去, 物, 值, 底 or 哪一堆, 角色=料.動[d['動']]['原形'] + ('' if 料.誰(號, '屬') or 號 in 料.代 else '·那堆'), 依=(*除, *_那一個(寫, 從[:1] + 到[:1])))
    if 去 == '外' and 料.類.get(d['動']) in (*_失, '移動'):
        寫.用字(('out',), '變少的小詞')

def 是一群(原形: str) -> bool:
    from 詞網帳 import wn
    return any((p.name() == 'group.n.01' for x in wn.synsets(原形, 'n')[:2] for q in x.hypernym_paths() for p in q))

def _變(寫, d, 號, 數) -> None:
    料 = 寫.料
    if not 號 and len((主 := 料.誰(d['動'], '主'))) == 1:
        號 = 主[0]
    if 料.動.get(d['動'], {}).get('情形') not in _算數的 or 號 not in 料.詞:
        raise _不懂(數['原字'])
    內, 屬, 卡 = (料.誰(號, '內'), 料.誰(號, '屬'), 料.詞[號])
    for n in 料.數:
        if n['跟'] == 號 and n['怎麼跟'] == '其中' and (not re.search('\\d', n['值'])):
            寫.用過.add(int(n['位']))
            寫.筆.用到('多少', int(n['位']), int(n['位']) + len(n['原字']))
            寫.用字(('of',), '多少')
    if len(內) == 1 and 內[0] in 料.詞:
        物 = 寫.筆.名(*料.起迄(內[0]))
        寫.筆.用到('多少', int(卡['位']), int(卡['位']) + len(卡['原字']))
        寫.用字(('of',), '多少')
    elif 是一群(卡['原形']):
        物 = 寫.筆.空('東西', int(卡['位']), 卡['原字'])
    else:
        物 = 寫.物(號)
    誰 = 寫.人(屬[0]) if len(屬) == 1 else 寫.人('')
    少 = d['怎麼'] == '變少'
    寫.筆.寫('取分', 誰 if 少 else '外', '外' if 少 else 誰, 物, 寫.數(數), '現在', 角色='變少' if 少 else '變多')
    寫.用字(('off', 'away', 'out'), '變少的小詞')

def _沒字(寫) -> None:
    寫.用字(('did', 'does', 'do', 'not', 'never', 'almost', 'nearly', 'no', 'nobody', 'none', 'nothing', 'single', 'without'), '沒做')
    for x in 寫.料.字.values():
        if x['原字'].lower() == "n't":
            寫.筆.用到('沒做', 寫.料.句.rfind(' ', 0, int(x['位'])) + 1, int(x['位']) + 3)

def _問分成幾份(寫) -> set:
    料, 做了 = (寫.料, set())
    for r in 料.角:
        數 = 料.跟的數(r['誰']) if (r['角色'], r['寫的']) == ('處', '變成幾份') else None
        if 數 is None or 數['值'] != 'x':
            continue
        for 物 in [x for x in 料.誰(r['號'], '受') if x in 料.詞 and (幾 := 料.跟的數(x)) and 幾['值'].isdigit()]:
            寫.筆.寫('裝載', '外', 寫.物(物), 寫.數(料.跟的數(物)), 角色='在等')
        寫.筆.寫('裝載', '外', 寫.物(r['誰']), 寫.數(數), 角色='裝滿')
        做了.add(r['號'])
    return 做了

def _位子空不空(料, 號, 字們) -> bool:
    from 占位讀者 import _表
    return 料.詞.get(號, {}).get('原形') in _表['位子'] and bool({x.lower() for x in 字們} & {*_表['空的'], *_表['佔了']} - {'left', 'remaining', 'used'})

def _用處在哪(料, *哪種) -> list:
    return [(int(d['位']), int(d['位']) + len(d['原字'])) for d in 語.取欄(料.行, '用處') if d['哪種'] in 哪種]

def _裡面包括(寫, 號, 群們, 數) -> bool:
    料 = 寫.料
    if len(群們) != 1 or 群們[0] not in 料.詞 or 號 not in 料.詞:
        return False
    修們 = [m for m in 料.修 if m['號'] == 號 and m['位']]
    同名 = 料.詞[號]['原形'].lower() == 料.詞[群們[0]]['原形'].lower()
    樣 = (int(修們[0]['位']), int(修們[0]['位']) + len(修們[0]['修'])) if 同名 and len(修們) == 1 else 料.起迄(號)
    if 同名 and 樣[0] == int(料.詞[號]['位']):
        return False
    寫.筆.寫('份', 寫.筆.空('人'), 寫.物(群們[0]), 寫.筆.名(*樣), 寫.數(數), 角色='佔一份')
    寫.用字(('including',), '一份')
    寫.筆.用到('一份', int(料.詞[號]['位']), int(料.詞[號]['位']) + len(料.詞[號]['原字']))
    return True

def _一份(寫, 號, 數) -> bool:
    料 = 寫.料
    件 = [r for r in 料.角 if r['誰'] == 號 and r['角色'] in ('主', '受') and (r['號'] in 料.動)]
    if len(件) == 1 and 件[0]['依據'] == 'including' and (件[0]['角色'] == '受'):
        return _裡面包括(寫, 號, 料.誰(件[0]['號'], '主'), 數)
    if len(件) != 1 or 件[0]['寫的'] == '那裡有' or 號 not in {**料.詞, **料.代, **料.字}:
        return False
    v, 類, 我是主 = (料.動[件[0]['號']], 料.類.get(件[0]['號']), 件[0]['角色'] == '主')
    沒, 變, 處, 時 = ((v['情形'] == '沒做') != bool(數.get('反')), 料.誰(v['號'], '變成'), 料.誰(v['號'], '處'), 料.誰(v['號'], '時'))
    if len(處) > 1 or (處 and (處[0] not in 料.詞 or 料.詞[處[0]]['型別'] not in ('地方', '容器', '家具', '植物') or 料.跟的數(處[0]))) or any(({**料.詞, **料.字}.get(x, {}).get('原字', '').lower() not in {'today', *查.用處的字('現在')} for x in 時)):
        return False
    自己長 = 類 in _得 and 我是主 and (not 料.誰(v['號'], '受')) and (料.詞.get(號, {}).get('型別') not in ('人', '一群人', '動物', None))
    樣子 = 自己長 or (len(變) == 1 and (not 我是主) and (料.誰(v['號'], '主') == ['空']) and (v['原字'] == 變[0])) or (not any((d['動號'] == v['號'] for d in 料.桌.取('進出'))) and (類 == '移動' or (類 in _失 and 料.誰(v['號'], '主') == ['空'])))
    if not 沒 and v['情形'] not in _算數的 or (類 in (*_得, *_失, '移動', '有', None) and (not 樣子)) or any((r['角色'] not in ('主', '受', '樣', '變成', '處', '時') for r in 料.角 if r['號'] == v['號'])) or any((x['號'] == 號 and x['怎麼'] == '前面的' and (數['怎麼跟'] != '其中') for x in 語.取欄(料.行, '提到'))):
        return False
    主, 受, 樣 = (料.誰(v['號'], 色) for 色 in ('主', '受', '樣'))
    if 料.詞.get(號, {}).get('型別') == '錢' or 料.詞.get(號, {}).get('原形') in 查.用處的字('找回的錢'):
        return False
    if _位子空不空(料, 號, [v['原字'], *({**料.詞, **料.字}.get(x, {}).get('原字', '') for x in 樣)]):
        raise _不懂('空的位子')
    if 類 == '是':
        if not 我是主 or len(樣) != 1 or 樣[0] not in {**料.詞, **料.字} or 料.跟的數(樣[0]):
            return False
        條 = 料.字起迄(樣[0])
    else:
        條 = (int(v['位']), int(v['位']) + len(v['原字']))
        if 我是主 and 受:
            if len(受) != 1 or 受[0] not in 料.詞 or 料.跟的數(受[0]):
                return False
            條 = (條[0], 料.起迄(受[0])[1])
    if 沒 and v['原形'] in ('include', 'count'):
        raise _不懂('另外那些不算在裡面，還不會')
    人 = '' if 我是主 or 主 in ([], ['空']) else 主[0] if len(主) == 1 else None
    if 人 is None or (人 and 處):
        return False
    外面 = [m for m in 料.修 if m['號'] == v['號'] and m['修'] == 'outside' and m['位']]
    if 外面 and (人 or 處):
        return False
    人 = 人 or next(iter(處), '')
    if not 人 and (not 外面) and (not 料.誰(號, '屬')) and (len((名處 := 料.誰(號, '處'))) == 1) and (名處[0] in 料.詞) and (料.詞[名處[0]]['型別'] in ('地方', '容器', '車', '家具', '一群人')):
        人 = 名處[0]
        寫.用字({r['依據'] for r in 料.角 if r['號'] == 號 and r['誰'] == 人}, '在哪裡')
    for x in 時:
        寫.筆.用到('時候', *料.字起迄(x))
    物 = 數.get('哪群', 號)
    屬, 值 = (料.誰(物, '屬'), 寫.數(數) if 數['值'] not in ('其餘', '全部的') else 寫.筆.空('數', int(數['位']), 數['原字']))
    餘的 = _用處在哪(料, '其餘', '全部') if 數['值'] == '其餘' else [x for x in _用處在哪(料, '其餘') if 號 in 料.字 and x[1] + 1 == int(數['位'])]
    for a, b in 餘的:
        寫.筆.用到('剩下的', a, b)
    if 數.get('反'):
        餘的 = _用處在哪(料, '全部')
    寫.筆.寫('份', 寫.筆.名(int(外面[0]['位']), int(外面[0]['位']) + len('outside')) if 外面 else 寫.人(人 or (屬[0] if len(屬) == 1 else '')), 寫.筆.空('東西', int(數['位']), 數['原字']) if not 物 else 寫.物(物) if 物 not in 料.字 else 寫.筆.空('東西'), 寫.筆.名(*條), 值, 角色='佔一份', 性質={**({'非': ''} if 沒 else {}), **({'就這幾份': ''} if 餘的 and 數['值'] != '其餘' else {})}, 依=(*(x for x in 寫.筆.數 for a, b in 餘的 if a <= x.位 < b and x is not 值), *(() if 類 == '是' else (名字(int(v['位']), v['原字']),))))
    寫.筆.用到('樣子', *條)
    寫.用字(('are', 'is', 'were', 'was', 'of', 'has', 'have', 'had'), '一份')
    if 沒:
        _沒字(寫)
    return True

def _除了幾個(寫) -> None:
    料 = 寫.料
    for n in (n for n in 料.數 if n['怎麼跟'] == '除了' and re.fullmatch('\\d+', n['值']) and (int(n['位']) not in 寫.用過)):
        號, 角 = (n['跟'], next((r for r in 料.角 if r['誰'] == n['跟'] and r['角色'] in ('主', '受') and (r['號'] in 料.動)), None))
        if not 角:
            continue
        v, 類, 主 = (料.動[角['號']], 料.類.get(角['號']), 料.誰(角['號'], '主'))
        全位 = next((int(d['位']) for d in 語.取欄(料.行, '用處') if d['哪種'] == '全部'), None)
        if 全位 is None or v['情形'] not in _算數的:
            continue
        物 = lambda: 寫.一包(號) if 號 in 料.詞 else 寫.筆.空('東西')
        if 角['角色'] == '主':
            假 = [語.改(x, 怎麼跟='幾個') if 語.種類(x) == '數' and 語.拆(x)[1]['位'] == n['位'] else x for x in 料.行]
            import 移轉部件
            走 = [d for d in 語.取欄(移轉部件.讀(假), '進出') if d['動號'] == 角['號'] and d['去'] == '外']
            if not 走 and (not (類 == '用掉' and (not 料.誰(角['號'], '受')))):
                if not _一份(寫, 號, {**n, '怎麼跟': '其中', '反': True}):
                    continue
            else:
                人, 東 = (寫.筆.空('人'), 物())
                寫.筆.寫('移轉', 人, '外', 東, 寫.筆.空('數', 全位, 料.句[全位:全位 + 3]), 角色=v['原字'])
                寫.筆.寫('量', 人, 東, 寫.數(n), 角色='剩下', 時='現在')
        elif len(主) != 1 or 主[0] == '空':
            continue
        elif 類 == '有':
            寫.筆.寫('移轉', 寫.人(主[0]), '外', 物(), 寫.數(n), 角色=v['原字'], 依=tuple((x for x in 寫.筆.數 if x.位 == 全位)))
        elif 類 in _失 and len((到 := 料.誰(角['號'], '到'))) < 2 and (not 到 or 料.會做事(到[0])):
            人, 東 = (寫.人(主[0]), 物())
            寫.筆.寫('移轉', 人, 寫.人(到[0]) if 到 else '外', 東, 寫.筆.空('數', 全位, 料.句[全位:全位 + 3]), 角色=v['原字'])
            寫.筆.寫('量', 人, 東, 寫.數(n), 角色='剩下', 時='現在')
        else:
            continue
        寫.說過的動.add(角['號'])
        寫.用字(('all', 'but', 'except', 'of', 'them'), '除了')
        for m in 料.修:
            if m['號'] == 角['號'] and m['位']:
                寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
        for r in 料.角:
            if r['號'] == 號 and r['角色'] == '屬' and (r['誰'] in 料.代):
                寫.筆.用到('自己的', int(料.代[r['誰']]['位']), int(料.代[r['誰']]['位']) + len(料.代[r['誰']]['原字']))

def 平分掉的(料, 號: str) -> bool:
    return any((d['怎麼'] == '均分' and d['物號'].split('@')[0] == 號 for d in 料.桌.取('每份')))

def _放到哪(料, 動) -> list:
    處 = 料.誰(動, '處') or 料.誰(動, '到')
    return 料.放進(動) or (處 if 料.類.get(動) == '放' and len(處) == 1 and (處[0] in 料.詞) and (料.詞[處[0]]['型別'] not in ('人', '一群人', '時間', '錢', '度量')) else [])

def _其餘給別人(寫) -> bool:
    料, 有 = (寫.料, False)
    for d in 語.取欄(料.行, '用處'):
        角 = next((r for r in 料.角 if r['誰'] == d['號'] and r['角色'] == '受' and (r['號'] in 料.動)), None) if d['哪種'] == '其餘' else None
        if not 角 or 平分掉的(料, d['號']) or (not (箱 := _放到哪(料, 角['號'])) and 料.類.get(角['號']) not in _失) or ((內 := 料.誰(d['號'], '內')) and (not 箱 or len(內) != 1 or 內[0] not in 料.詞 or 料.跟的數(內[0]))) or any((n['跟'] == d['號'] for n in 料.數)):
            continue
        v, 主, 到 = (料.動[角['號']], 料.誰(角['號'], '主'), 箱 or 料.誰(角['號'], '到'))
        if len(主) != 1 or 主[0] == '空' or len(到) > 1 or (到 and (not 箱) and (not 料.會做事(到[0]))) or (v['情形'] not in _算數的):
            continue
        起 = int(d['位']) - 4 if 料.句[max(0, int(d['位']) - 4):int(d['位'])].lower() == 'the ' else int(d['位'])
        字 = 料.句[起:int(d['位']) + len(d['原字'])]
        前 = [r['誰'] for r in 料.角 if r['角色'] == '受' and r['誰'] in 料.詞 and (r['誰'] != d['號']) and any((n['跟'] == r['誰'] for n in 料.數))]
        寫.筆.寫('移轉', 寫.人(主[0]), 寫.人(到[0]) if 到 else '外', 寫.物(內[0]) if 內 else 寫.一包(前[-1]) if 前 else 寫.筆.空('東西', 起, 字), 寫.筆.空('數', 起, 字), 角色=v['原字'], 依=tuple((x for x in 寫.筆.數 if 起 <= x.位 < 起 + len(字))))
        寫.筆.用到('剩下的', 起, 起 + len(字))
        寫.用字(tuple((r['依據'] for r in 料.角 if r['號'] == 角['號'] and r['角色'] == '到' and (r['誰'] in 箱))), '進去')
        寫.說過的動.add(角['號'])
        有 = True
    return 有

def _剩下的那些(料) -> list:
    出, 餘字 = ([], 查.用處的字('其餘'))
    形容 = {d['對誰']: d['號'] for d in 語.取欄(料.行, '連') if d['怎麼連'] == '形容' and 料.誰(d['號'], '剩')}
    for v in 料.動.values():
        受 = 料.誰(v['號'], '受') or [x for x in 料.誰(v['號'], '主') if x in 形容 and x in 料.代]
        箱 = _放到哪(料, v['號'])
        if not 箱 and 料.類.get(v['號']) not in _失 or len(受) != 1 or 料.跟的數(受[0]) or (v['情形'] not in (*_算數的, '沒說')) or (受[0] in 料.詞 and 料.詞[受[0]]['單複'] == '單'):
            continue
        字 = next((料.字[x] for x in 料.誰(形容[受[0]], '剩') if x in 料.字), None) if 受[0] in 形容 else next(({'位': m['位'], '原字': m['修']} for m in 料.修 if m['號'] == 受[0] and m['位'] and (m['修'].lower() in 餘字)), None)
        主, 到 = ([x for x in 料.誰(v['號'], '主') if x != 受[0]] or ['空'], 箱 or 料.誰(v['號'], '到'))
        if 字 and len(主) == 1 and (len(到) < 2) and (not 到 or 箱 or 料.會做事(到[0]) or (料.詞.get(到[0], {}).get('型別') == '地方' and 料.類.get(v['號']) == '交出去')):
            出.append((v['號'], 主[0], 受[0], 到, 字))
    return 出

def _剩下的拿走(寫) -> bool:
    料, 有 = (寫.料, False)
    for 動, 主, 號, 到, 字 in _剩下的那些(料):
        起, 迄 = (int(字['位']), int(字['位']) + len(字['原字']))
        東 = 寫.筆.空('東西', 起, 字['原字']) if 號 in 料.代 else 寫.筆.名(迄 + 1 if 迄 + 1 < int(料.詞[號]['位']) else int(料.詞[號]['位']), 料.起迄(號)[1])
        寫.筆.寫('移轉', 寫.筆.空('人') if 主 == '空' else 寫.人(主), 寫.人(到[0]) if 到 else '外', 東, 寫.筆.空('數', 起, 字['原字']), 角色=料.動[動]['原字'])
        寫.筆.用到('剩下的', 起, 迄)
        寫.說過的動.add(動)
        寫.說過的動 |= {d['號'] for d in 語.取欄(料.行, '連') if d['怎麼連'] == '形容' and d['對誰'] == 號}
        for m in 料.修:
            if m['號'] == 動 and m['位']:
                寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
        有 = True
    return 有

def _說是哪一份(料) -> list:
    提, 出 = ({d['號']: d for d in 語.取欄(料.行, '提到') if d['怎麼'] == '前面的' and d['位']}, [])
    for r in (r for r in 料.角 if r['角色'] == '受' and r['誰'] in 提 and (料.詞.get(r['誰'], {}).get('單複') == '多') and (r['號'] in 料.動) and (料.類.get(r['號']) in _失)):
        號, 主, 到 = (r['誰'], 料.誰(r['號'], '主'), 料.誰(r['號'], '到'))
        修 = [m['修'].lower() for m in 料.修 if m['號'] == 號 and m['位']]
        if len(修) == 1 and 修[0] not in 查.用處的字('其餘') and (not 料.跟的數(號)) and (not 料.誰(號, '內')) and (not 料.誰(號, '屬')) and (len(主) == 1) and (主[0] != '空') and (not 到 or (len(到) == 1 and 料.會做事(到[0]))) and (料.動[r['號']]['情形'] in _算數的):
            出.append((r['號'], 號, 到, 提[號]))
    return 出

def 拿走前面那些(句: str) -> set:
    料 = _料(句)
    提 = {d['號'] for d in 語.取欄(料.行, '提到') if d['怎麼'] == '前面的'}
    return {料.詞[r['誰']]['原形'].lower() for r in 料.角 if r['角色'] == '受' and r['誰'] in 提 and (料.詞.get(r['誰'], {}).get('單複') == '多') and (r['號'] in 料.動) and (料.類.get(r['號']) in _失) and (料.動[r['號']]['情形'] in _算數的) and (not 料.跟的數(r['誰']))}

def _拿走那一份(寫) -> bool:
    料, 有 = (寫.料, False)
    for 動, 號, 到, 提 in _說是哪一份(料):
        if 動 in 寫.說過的動:
            continue
        寫.筆.寫('移轉', 寫.人(料.誰(動, '主')[0]), 寫.人(到[0]) if 到 else '外', 寫.筆.名(*料.起迄(號)), 寫.筆.空('數', int(提['位']), 提['憑']), 角色=料.動[動]['原字'])
        寫.說過的動.add(動)
        有 = True
        for m in 料.修:
            if m['號'] == 動 and m['位']:
                寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    return 有

def _先看一份(寫) -> bool:
    料 = 寫.料
    其餘 = any((d['哪種'] == '其餘' for d in 語.取欄(料.行, '用處')))
    for n in 料.數:
        if n['跟'] and n['怎麼跟'] in ('省略', '其中', '幾個') and re.fullmatch('\\d+(/\\d+)?', n['值']) and any((r['誰'] == n['跟'] and (r['角色'] == '受' and 料.誰(r['號'], '變成') and (料.誰(r['號'], '主') == ['空']) or (r['角色'] == '主' and 料.誰(r['號'], '樣') and (其餘 or n['乘'] or '/' in n['值'] or 料.誰(r['號'], '處') or 料.誰(r['號'], '時')))) for r in 料.角)):
            _一份(寫, n['跟'], n)
        elif n['怎麼跟'] == '幾個' and re.fullmatch('\\d+', n['值']) and (v := next((料.動[r['號']] for r in 料.角 if r['誰'] == n['跟'] and r['角色'] == '主' and (料.類.get(r['號']) == '做') and 料.動[r['號']]['原字'].endswith('ing')), None)) and (not 料.誰(v['號'], '受')):
            _一份(寫, n['跟'], n)
    for w in 料.字.values():
        if '沒說幾個' in 查.字的用處(w['原字']) and any((r['誰'] == w['號'] and r['角色'] == '主' and (len(料.誰(r['號'], '樣')) == 1) for r in 料.角)) and (not any((n['跟'] == w['號'] for n in 料.數))):
            _一份(寫, w['號'], {'值': 'some', '怎麼跟': '省略', '位': w['位'], '原字': w['原字']})
    for n in 料.數:
        動 = next((r['號'] for r in 料.角 if r['誰'] == n['跟'] and r['角色'] == '主' and (r['號'] in 料.動)), None) if 查.數是(n, '全部') and n['怎麼跟'] in ('幾個', '其中') else None
        if 動 and any((m['怎麼跟'] == '其中' and m['跟'] != n['跟'] and (m['跟'] in 料.誰(動, '主')) for m in 料.數)) and _一份(寫, n['跟'], {**n, '值': '全部的', '怎麼跟': '其中'}):
            寫.用過.add(int(n['位']))
            for a, b in _用處在哪(料, '全部'):
                寫.筆.用到('全部', a, b)
    return _其餘的(寫)

def _其餘的(寫) -> bool:
    料, 有 = (寫.料, False)
    for d in 語.取欄(料.行, '用處'):
        if d['哪種'] != '其餘':
            continue
        位 = int(d['位'])
        號 = d['號'] if d['號'] in 料.詞 else next((m['號'] for m in 料.修 if m['位'] == d['位'] and m['號'] in 料.詞), '')
        if not 號 or 平分掉的(料, 號) or any((n['跟'] == 號 and (not 查.數是(n, '全部')) for n in 料.數)) or (號 != d['號'] and 料.詞[號]['單複'] != '多'):
            continue
        內 = 料.誰(號, '內') if 號 == d['號'] else [號]
        起 = 位 - len('the ') if 料.句[max(0, 位 - len('the ')):位].lower() == 'the ' else 位
        if len(內) < 2 and _一份(寫, 號, {'值': '其餘', '怎麼跟': '其中', '位': 起, '原字': 料.句[起:位 + len(d['原字'])], '哪群': 內[0] if 內 else ''}):
            寫.用過 |= {int(n['位']) for n in 料.數 if n['跟'] == 號}
            有 = True
    return 有

def _問沒做(寫, 號, 數) -> bool:
    料 = 寫.料
    件 = [v for v in 料.動 if 號 in 料.誰(v, '受') and 料.動[v]['情形'] == '沒做' and (len(料.誰(v, '主')) == 1)]
    if len(件) != 1:
        return False
    v, 主 = (料.動[件[0]], 料.誰(件[0], '主')[0])
    寫.筆.寫('份', 寫.人('' if 主 == '空' else 主), 寫.物(號), 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字'])), 寫.數(數), 角色='佔一份', 性質={'非': ''})
    寫.用字(('were', 'are'), '沒做')
    _沒字(寫)
    return True

def _不在了(寫, 號) -> bool:
    import 集合讀者
    料, 表 = (寫.料, 集合讀者.字表())
    for v in 料.動:
        if 號 in 料.誰(v, '主') and any((字.lower() in 表['走掉的詞'] for 字 in (料.動[v]['原字'], *({**料.詞, **料.字}.get(x, {}).get('原字', '') for x in 料.誰(v, '樣'))))):
            return True
        if 號 in 料.誰(v, '受') and 料.誰(v, '主') == ['空'] and (料.類.get(v) in (*_得, *_失, '移動')) and (料.動[v]['情形'] != '沒做') and (料.動[v]['原字'].lower() not in {*表['壞了的']} - {'sold', 'taken', 'used'}):
            return True
    return False

def _還做了站坐(料) -> str:
    from 常識 import 兩半
    變 = {d['號'] for d in 語.取欄(料.行, '角') if d['角色'] == '變成'}
    return next((v['原字'] for k, v in 料.動.items() if len(料.動) > 1 and k not in 變 and any((w.startswith(v['原形']) for w in 兩半.姿勢())) and (not 料.誰(k, '受')) and any((料.類.get(m) == '移動' and set(料.誰(m, '主')) & set(料.誰(k, '主')) for m in 料.動 if m != k))), '')

def _換位子(料, 號) -> str:
    import json
    from pathlib import Path
    表 = json.loads((Path(__file__).resolve().parents[1] / '占位讀者.json').read_text(encoding='utf-8'))
    動 = [k for k in 料.動 if 料.誰(k, '主') == [號]]
    if len(料.動) != 1 or len(動) != 1 or 料.動[動[0]]['情形'] not in _算數的 or (料.詞.get(號, {}).get('型別') != '人'):
        return ''
    位 = 料.誰(動[0], '受')
    if len(位) != 1 or 料.詞.get(位[0], {}).get('原形') not in 表['人坐的'] or 料.跟的數(位[0]):
        return ''
    return '起來' if 料.動[動[0]]['原形'] in 表['空出位子'] else '坐下' if 料.動[動[0]]['原形'] in 表['占上位子'] else ''

def _換姿勢(寫, 號, 數) -> bool:
    from 常識 import 兩半
    料 = 寫.料
    變 = [d for d in 語.取欄(料.行, '角') if d['角色'] == '變成' and d['誰'] in 兩半.姿勢() and (號 in 料.誰(d['號'], '主'))]
    if len(變) != 1 or 料.動[變[0]['號']]['情形'] not in _算數的 or 料.詞.get(號, {}).get('型別', '人') != '人' or (len(料.誰(變[0]['號'], '主')) != 1):
        return False
    又 = 寫.再一筆(數)
    寫.筆.寫('裝載', '外', 寫.物(號) if 號 in 料.詞 else 寫.筆.空('東西'), 寫.數(數), 角色=('坐下' if 變[0]['誰'] in ('sitting', 'seated') else '起來') + ('·多' if 又 else ''), 依=又)
    寫.用字(tuple((m['修'] for m in 料.修 if m['號'] == 變[0]['號'])), '換姿勢')
    return True

def _佔(寫, 號, 數) -> None:
    料 = 寫.料
    動 = next((r['號'] for r in 料.角 if r['誰'] == 號 and r['角色'] == '主' and (料.類.get(r['號']) == '是')), '')
    樣, 屬 = (料.誰(動, '樣'), 料.誰(號, '屬'))
    if len(樣) != 1 or 樣[0] not in {**料.詞, **料.字} or 料.動[動]['情形'] not in _算數的:
        raise _不懂(數['原字'])
    寫.筆.寫('份', 寫.人(屬[0] if 屬 else ''), 寫.筆.名(*料.起迄(號)) if 號 in 料.詞 and 料.是其餘(號) and (料.詞[號]['原形'].lower() not in 查.用處的字('其餘')) else 寫.物(號), 寫.筆.名(*料.字起迄(樣[0])), 寫.數(數), 角色='佔一份')

def _容量(寫, d) -> None:
    料 = 寫.料
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 數 is None:
        raise _不懂(d['值'])
    if any((v['原字'].lower() == d['依據'].lower() and v['情形'] in _算數的 and (料.誰(k, '主') == ['空']) for k, v in 料.動.items())):
        raise _不懂(數['原字'])
    import 換成問的單位
    if d['誰'] in 料.代 and 數['值'] == 'x' and 換成問的單位.倍(料.詞.get(數['跟'], {}).get('原形', ''), 'liter'):
        raise _不懂('裝幾毫升要看它多大')
    物 = 寫.物(數['跟']) if d['物'] == '空' else 寫.筆.名(料.起迄(數['跟'])[0], 料.起迄(d['物'])[1])
    if d['誰'] == '空' and d['哪種'] == '上限' and (not any((v['情形'] == '能' for v in 料.動.values()))):
        raise _不懂(f"{數['原字']} 是裝得下還是已經有")
    誰 = '外' if d['誰'] == '空' else 寫.物(d['誰'])
    if d['哪種'] in ('上限', '也許滿'):
        值 = 寫.數(數)
        寫.筆.寫('率', 誰, '外', 物, 值, 角色='裝得下', 性質='上限')
        if d['哪種'] == '也許滿':
            寫.筆.寫('裝載', 誰, 物, 值, 角色='也許滿')
    else:
        寫.筆.寫('裝載', 誰, 物, 寫.數(數), 角色='還能裝')
        寫.用字(查.用處的字('又一份'), '又')
    for x in 料.桌.取('用處') or 語.取欄(料.行, '用處'):
        if x['哪種'] in ('最多', '不只') and x['位']:
            寫.筆.用到('最多', int(x['位']), int(x['位']) + len(x['原字']))
    寫.用字(('can', 'could', 'cannot'), '裝得下')
    寫.用字((d['依據'].lower(),), '裝得下')
    if d['哪種'] == '上限':
        寫.用字(('when', 'completely', 'full'), '裝得下')
    寫.容量的.add(數['位'])
    for v in 料.動:
        if 數['跟'] in 料.誰(v, '受'):
            for m in 料.誰(v, '主'):
                if m != d['誰'] and m in 料.詞:
                    寫.筆.用到('做的人', *料.起迄(m))

def _相距(寫, d) -> None:
    料 = 寫.料
    數 = next((n for n in 料.數 if n['位'] == _在(d['依據'])), None)
    if 數 is None or 數['跟'] not in 料.詞 or d['甲'] not in 料.詞:
        raise _不懂('從哪到哪多遠，還不會記帳')
    if d['乙'] != '互相':
        _離(寫, d, 數)
        return
    處們 = [r['誰'] for r in 料.角 if r['角色'] == '處' and r['誰'] in 料.詞]
    圖名 = {' '.join([*前, 料.詞[x]['原形']]).lower() for x in 處們 for 前 in ([], *([m['修']] for m in 料.修 if m['號'] == x))}
    if 圖名 & {*登記表()['圖上']}:
        raise _不懂('地圖上量的長度，歸幾何量')
    單, 幾 = (寫.筆.名(*料.起迄(數['跟'])), 料.跟的數(d['甲']))
    寫.筆.寫('尺寸', 寫.物(d['甲']), '實長', 單.字, 寫.數(數), 角色='尺寸', 依=(單, *([寫.數(幾)] if 幾 else [])))
    寫.用字(('apart', 'distance', 'between'), '離多遠')

def _附加(寫, d) -> None:
    看過 = [(w, int(p)) for w, _, p in (x.rpartition('@') for x in d['看過的'].split())]
    數 = next((n for n in 寫.料.數 if n['位'] == d['數位']))
    if d['型'] == '每個':
        for w, p in 看過:
            寫.筆.用到('附加', p, p + len(w))
        值, 寫.每過 = (寫.數(數), True)
        寫.筆.寫('變價', 寫.物(d['誰']), '差', 數字(值.位, 值.字, f'-{值.值}') if d['值'].startswith('-') else 值, 角色='差', 性質='打折', 依=tuple(_每字們(寫.料)))
        寫.用字((*_每的字, 'off'), '每一個都')
        return
    if d['型'] == '少付':
        元 = 名字(int(數['位']), '$') if '$' in 數['原字'] else next((名字(p, w) for w, p in 看過 if w.lower() in ('dollar', 'dollars', 'cent', 'cents')))
        寫.筆.寫('移轉', '外', 寫.人(d['誰']), 元, 寫.數(數), 角色='折')
        for w, p in 看過:
            寫.筆.用到('折', p, p + len(w))
        寫.用字(('off',), '折')
        return
    import 詞形
    寫.用字(('per',), '附加')
    名 = next((名字(p, w) for w, p in 看過[::-1] if (詞形.幹(w.lower()) or w.lower()) == d['名目']), None) or next((名字(p, w) for w, p in 看過 if d['名目'] in (w.lower(), 詞形.動詞原形(w.lower()))))
    寫.筆.寫('附加', 寫.人(d['誰']) if d['誰'] else 寫.筆.空('人'), 名, d['型'], 寫.數(數), 角色='附加')
    for w, p in 看過:
        寫.筆.用到('附加', p, p + len(w))

def _單位名(寫, 號):
    if not 號:
        return '無'
    d = 寫.料.詞[號]
    return 寫.筆.名(寫.料.起迄(號)[0], int(d['位']) + len(寫.料.照原句(d)))

def _量值(寫, d) -> None:
    料, 升降 = (寫.料, '型' in d)
    if not 升降 and d['哪種'] in (*_量得到, '重') and (not (d['哪種'] == '重' and d['值'] == _當作的數 and any((n['值'] == 'x' and n['位'] == d['數位'] for n in 料.數)))) and (d['何時'] not in ('過去', '現在', '起初') and d['何時'] not in 料.詞 or d['哪種'] not in ('高', '重')):
        return
    if d['數位'] in {str(p) for p in 寫.用過}:
        return
    if d['量'] in 料.詞 and _是價名(料.詞[d['量']]['原形']) and any((x['數位'] == d['數位'] for 頭 in ('變價', '價') for x in 料.桌.取(頭))):
        return
    if 升降 and any((x['數位'] == d['數位'] for x in 料.桌.取('變價'))) and any((x in 料.詞 and _是價名(料.詞[x]['原形']) for x in 料.誰(d['動'], '受'))):
        return
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 升降 and d['型'] == '沒變':
        _沒做(寫, {'動號': d['動'], '依據': '', '來': d['誰的'] or '沒寫', '去': '外', '物': d['量']})
        寫.量的.add(d['數位'])
        寫.用過.add(int(d['數位']))
        return
    if d['哪種'] == '手上':
        _變倍(寫, d, 數)
        return
    if 升降 and 數 and _價錢變(寫, d, 數):
        return
    if d['量'] in ('', '空'):
        量 = 寫.筆.空('東西')
    elif d['量'] in 料.代:
        量 = 寫.人(d['量'])
    else:
        if d['量'] not in 料.詞:
            raise _不懂('剩的是什麼，沒寫')
        起, 迄 = 料.起迄(d['量'])
        for m in 料.修:
            if m['號'] == d['量'] and int(m['位'] or -1) == 起 and 升降的.早晚(m['修']):
                起 += len(m['修']) + 1
        量 = 寫.筆.名(起, 迄)
    的 = 寫.人(d['誰的']) if d['誰的'] else '無'
    值 = 寫.數(數) if 數 else _說幾倍(寫, d) if 升降 and d['型'] == '倍' else 寫.筆.空('數')
    寫.量的.add(d['數位'])
    單 = _單位名(寫, d['單位'])
    時 = 寫.時 or d['何時']
    if 時 == '不清楚':
        raise _不懂('什麼時候的')
    性質 = {'那時': {'起初': '原', '現在': '現', '過去': '過'}[時]} if 時 in ('起初', '現在', '過去') else {}
    if 時 in {**料.詞, **料.字}:
        起, 迄 = 料.起迄(時) if 時 in 料.詞 else (int(料.字[時]['位']), int(料.字[時]['位']) + len(料.字[時]['原字']))
        if (幾點 := 料.跟的數(時)):
            起 = min(起, int(幾點['位']))
            寫.用過.add(int(幾點['位']))
            寫.量的.add(幾點['位'])
            if 升降 and 寫.那時.get(d['動'], ('',))[0] == '年份':
                寫.那時.pop(d['動'])
        性質 = {'何時': 寫.筆.名(起, 迄)}
        寫.筆.用到('時候', 起, 迄)
    elif 時 in ('', '過去') and d['動'] in 寫.段時:
        性質 = {'何時': 寫.段時[d['動']]}
    動 = 料.動[d['動']]
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    if 動['時態'] == '更早' and 時 == '起初':
        寫.用字(('used', 'to', 'had'), '時候')
    if 升降 and ((型 := 料.詞.get(d['量'], {}).get('型別')) == '人' or (型 == '一群人' and d['單位'] and (料.詞.get(d['單位'], {}).get('型別') != '人'))) and (not d['誰的']) and (d['哪種'] != '個數') and (not 升降的.說自己(動['原字'])):
        raise _不懂(f"{動['原字']} 是誰變多，沒讀到")
    if 升降:
        _交代時候(寫, d['動'])
        寫.筆.寫('升降', 量, 的, d['向'], d['型'], 單, 值, 角色='自己變', 性質=性質, 依=tuple((x for x in 寫.筆.數 if x.值 is None and x.字.lower() == 'another')) if d['哪種'] == '長' else ())
        if d['哪種'] == '長':
            for r in 料.角:
                if r['號'] == d['動'] and r['角色'] in ('主', '從', '到') and (r['誰'] in {**料.詞, **料.代}) and (r['誰'] not in (d['量'], d['單位'])):
                    x = 料.代.get(r['誰']) or 料.詞.get(r['誰'])
                    寫.筆.用到('動手的人' if r['角色'] == '主' else '哪一頭', int(x['位']), int(x['位']) + len(x['原字']))
            寫.用字(('off', 'away', 'onto', 'another', 'more'), '接上、剪掉')
        寫.用字(('up', 'down', 'further', 'farther', 'out', 'away'), '往哪邊')
        for x in 料.角:
            if x['號'] == d['動'] and x['角色'] == '量' and (x['依據'] in 料.字):
                寫.筆.用到('往哪邊', *料.字起迄(x['依據']))
        for m in 料.修:
            if m['號'] == d['動'] and m['位'] and {**比.字表()['屬性多'], **比.字表()['屬性少']}.get((料.字.get(_字在(料, m['位'])) or {}).get('原形', '').lower()):
                寫.筆.用到('往哪邊', int(m['位']), int(m['位']) + len(m['修']))
        if not any((v['原形'] == 'have' for v in 料.動.values())):
            寫.用字(('had', 'has', 'have'), '時候')
    else:
        房 = tuple((名字(int(n['位']), n['原字']) for r in 料.角 if r['角色'] == '處' and (n := 料.編號(r['誰']))))
        if d['哪種'] == '各個':
            幾個 = str(sum((x['哪種'] == '各個' and x['動'] == d['動'] for x in 料.桌.取('量值'))))
            for n in 料.數:
                if n['跟'] in 料.詞 and n['跟'] != d['量'] and (n['值'] == 幾個) and (int(n['位']) not in 寫.用過):
                    房 = (*房, 寫.數(n))
                    寫.筆.用到('哪幾個的', *料.起迄(n['跟']))
        寫.筆.寫('量值', 量, 的, d['哪種'] or '自己', 單, 值, 角色='是多少', 性質=性質, 依=房)
        if 時 == '過去' and len(料.數) - sum((查.數是(n, '一個') for n in 料.數)) == 1:
            寫.用字(('before',), '時候')
        if d['哪種'] == '各個':
            寫.用字(('of', 'on', 'in'), '哪一種')
            寫.說過的動.add(d['動'])
        寫.用字((*_尺寸的字, *(('weight', 'of') if d['哪種'] == '重' else ())), '哪一種')
    if d['哪種'] == '個數':
        寫.用過 |= {int(n['位']) for n in 料.數 if n['跟'] == d['量'] and n['值'] == 'number'}
        寫.用字(('number',), '有幾個')
    for r in 料.角:
        if r['角色'] == '時' and r['依據'].lower() == 'after' and (r['誰'] in 料.詞) and (not 料.跟的數(r['誰'])):
            寫.用字(('after',), '時候')
    寫.用字(tuple((m['修'].lower() for m in 料.修 if m['號'] == d['量'])), '哪時候的、哪一種')
    寫.用字(('percent', '%'), '幾成')
    if 升降 and d['型'] == '差':
        寫.用字(('another',), '又一份')
    if 升降:
        for m in 料.修:
            if m['號'] == d['動'] and m['位'] and any((x['原字'] == m['修'] and x['級'] == '比較' for x in 料.字.values())):
                寫.筆.用到('往哪邊', int(m['位']), int(m['位']) + len(m['修']))
    _那段時候(寫, d['動'])

def _那段時候(寫, 動) -> None:
    料 = 寫.料
    是時間 = lambda x: x in 料.詞 and 料.詞[x]['型別'] == '時間' and (料.跟的數(x) is None)
    們 = [(r['誰'], r['依據']) for r in 料.角 if r['號'] == 動 and r['角色'] == '時' and 是時間(r['誰'])]
    某時 = lambda x: 是時間(x) or (x in 料.詞 and any((q['號'] == x and q['角色'] == '屬' and 是時間(q['誰']) for q in 料.角)))
    們 += [(d['誰'], d['介']) for d in 語.取欄(料.行, '附') if d['號'] in (動, *料.誰(動, '樣')) and 某時(d['誰'])]
    們 += [(r['誰'], r['依據']) for r in 料.角 if r['號'] == 動 and r['角色'] == '處' and 某時(r['誰'])]
    for 號, 依 in 們:
        for x in (號, *(q['誰'] for q in 料.角 if q['號'] == 號 and q['角色'] == '屬' and 是時間(q['誰']))):
            寫.筆.用到('時候', *料.起迄(x))
        if 依:
            寫.用字((依.lower(), 'of'), '時候')

def _字在(料, 位: str) -> str:
    return next((k for k, d in 料.字.items() if d['位'] == 位), '')

def _價錢變(寫, d, 數) -> bool:
    料 = 寫.料
    價們 = [x for x in 料.桌.取('變價') if x['數位'] == d['數位']]
    只說價 = 料.動[d['動']]['原形'] in 價錢的.字表()['只用在價錢']
    if len(價們) != 1 or (d['誰的'] and (not 只說價)) or (料.詞.get(d['量'], {}).get('原形') != 'price' and (not 只說價)) or (價們[0]['向'] not in ('漲', '跌')) or (價們[0]['照誰'] not in ('', '沒說', '現在的')) or (價們[0]['單'] != '成') or 價們[0]['也是']:
        return False
    if d['何時'] in 料.詞 and '今天' not in 查.字的用處(料.詞[d['何時']]['原形']) and ('現在' not in 查.字的用處(料.詞[d['何時']]['原形'])):
        return False
    物 = _哪樣的價(寫, [d['量'], *料.誰(d['動'], '受')]) if 只說價 else 寫.筆.空('東西')
    if 物 is None:
        return False
    值, 漲 = (寫.數(數), 價們[0]['向'] == '漲')
    寫.量的.add(d['數位'])
    if not 只說價:
        寫.筆.用到('價錢', *料.起迄(d['量']))
        _變過的價(寫, d['量'])
    if d['何時'] in 料.詞:
        寫.筆.用到('時候', *料.起迄(d['何時']))
    寫.用字((料.動[d['動']]['原字'], 'up', 'down', 'percent', 'further', 'additional'), '漲跌')
    寫.用字(('another',), '再一次')
    寫.用字(('first', 'then', 'later'), '時候')
    寫.筆.寫('變價', 物, '多成' if 漲 else '少成', 值, 角色='多成' if 漲 else '少成')
    return True

def _說幾倍(寫, d):
    位 = int(d['數位'])
    寫.用過.add(位)
    料 = 寫.料
    return 寫.筆.空('數', 位, next((x['原字'] for x in (*料.動.values(), *料.字.values(), *料.詞.values(), *料.數) if x['位'] == d['數位'])))

def _變倍(寫, d, 數) -> None:
    料, 號, 動 = (寫.料, d['量'], 寫.料.動[d['動']])
    卡 = 料.詞.get(號) or 料.字.get(號)
    if 卡 and (號 in 料.字 or 卡['原字'].lower() in 升降的.總稱()):
        物 = 寫.筆.空('東西', int(卡['位']), 卡['原字'])
    else:
        物 = 寫.物(號)
    寫.量的.add(d['數位'])
    寫.件[d['動']] = 寫.筆.寫('變倍', 寫.人(d['誰的']), 物, 寫.數(數) if 數 else _說幾倍(寫, d), 角色='自己變')
    寫.用過 |= {int(n['位']) for n in 料.數 if n['跟'] == 號 and n['值'] == 'number'}
    寫.用字(('number', 'again', 'after', *(m['修'].lower() for m in 料.修 if m['號'] == 號 and m['修'].lower() in ('remaining', 'all', 'entire', 'whole'))), '哪一堆')
    for r in 料.角:
        if r['角色'] == '屬' and r['號'] == 號 and (r['誰'] in 料.代):
            寫.筆.用到('自己的', int(料.代[r['誰']]['位']), int(料.代[r['誰']]['位']) + len(料.代[r['誰']]['原字']))
    if 號 in 料.字:
        後 = next((v for v in 料.動.values() if 號 in 料.誰(v['號'], '受')))
        寫.筆.用到('手上全部', int(卡['位']), int(後['位']) + len(後['原字']))

def _誰先(寫) -> None:
    for x in 語.取欄(寫.料.行, '連'):
        if x['怎麼連'] not in ('早於', '晚於'):
            continue
        前, 後 = (x['號'], x['對誰'])[::1 if x['怎麼連'] == '早於' else -1]
        倍的 = {d['動'] for d in 寫.料.桌.取('升降') if d['型'] == '倍'}
        趟的 = {d['動'] for d in 寫.料.桌.取('趟') if d['哪種'] != '快'}
        if not {前, 後} & 倍的 and (not {前, 後} <= 趟的 & {*寫.件}):
            continue
        if 前 not in 寫.件 or 後 not in 寫.件:
            if int(寫.料.動.get(前, {'位': 1})['位']) < int(寫.料.動.get(後, {'位': 0})['位']):
                continue
            raise _不懂(f"{(寫.料.動[後]['原字'] if 後 in 寫.料.動 else 後)} 之前的事，先後還不會排")
        寫.筆.早於(寫.件[前], 寫.件[後])
        寫.用字(('before', 'after'), '先後')

def _讓給升降(寫, 種: str, 筆: dict) -> bool:
    if 種 == '趟' and (not 寫.做的x) and (筆['動'] in 寫.料.動) and (寫.料.類.get(筆['動']) not in ('移動', '做', None)) and any((x['動號'] == 筆['動'] for x in 寫.料.桌.取('進出'))):
        return True
    if 種 in ('量值', '升降') or not 寫.量的:
        return False
    if 種 == '趟':
        return any((n['值'] == 筆['值'] or (n['值'] == 'x' and 筆['值'] == _當作的數) for n in 寫.料.數 if n['位'] in 寫.量的))
    位們 = {x.rpartition('@')[2] for x in 筆.get('依據', '').split('、')} | {筆.get('數位', '').split('@')[0]}
    return bool(位們 & 寫.量的)

def _量的數(料, 疑: str) -> bool:
    d, 位們 = (語.拆(疑)[1], {x['數位'] for 種 in ('量值', '升降') for x in 料.桌.取(種)})
    if (到們 := [x for x in 料.桌.取('升降') if x['型'] == '到']):
        if '在哪裡，寫的是' in d['為什麼'] or (d['為什麼'].startswith('up to') and any((m['修'].lower() == 'up' and m['號'] in 料.動 for m in 料.修))):
            return True
    if any((x['型'] == '倍' and x['動'] == d['號'] for x in 料.桌.取('升降'))) and '在哪裡，寫的是' in d['為什麼']:
        return True
    if '沒有跟到東西' not in d['為什麼'] and '沒進任何一件事' not in d['為什麼']:
        return False
    return any((n['位'] in 位們 and (n['跟'] == d['號'] or d['為什麼'].startswith(n['原字'] + ' ')) for n in 料.數))

def _是回來(料, 疑: str) -> bool:
    c = 料.字.get(語.拆(疑)[1]['號']) if 語.種類(疑) == '疑' else None
    return bool(c) and any((d['依據'] == f"{c['原字']}@{c['位']}" for d in 料.桌.取('來回')))

def _離(寫, d, 數) -> None:
    料 = 寫.料
    單 = 寫.筆.名(*料.起迄(數['跟']))
    if any(({'人', '一群人'} & {料.詞.get(x, {}).get('型別')} and x[:1] == '人' for x in (d['甲'], d['乙']))) or d['乙'] not in {*料.詞, '空'}:
        raise _不懂('人離多遠，還不會記帳')
    乙, 性質 = ('無' if d['乙'] == '空' else 寫.人(d['乙']), {})
    for 誰 in 料.誰(d['乙'], '屬'):
        x = 料.詞.get(誰) or 料.代[誰]
        名 = 寫.筆.名(int(x['位']), int(x['位']) + len(x['原字']))
        if {'dwelling', 'residence'} & {*料.詞[d['乙']]['屬於'].split()}:
            性質 = {'家': 名}
        寫.筆.用到('誰的', int(x['位']), int(x['位']) + len(x['原字']))
    寫.筆.寫('離', 寫.人(d['甲']), 乙, 單.字, 寫.數(數), 角色='離多遠', 性質=性質, 依=(單,))
    寫.用字(('away', 'apart', 'distance', 'between'), '離多遠')

def _來回(寫, d) -> None:
    料, 動 = (寫.料, 寫.料.動.get(d['動']))
    去, 從, 每 = (料.誰(d['動'], 色) for 色 in ('到', '從', '每'))
    if not 動 or 動['情形'] not in _算數的 or d['誰'] not in {**料.詞, **料.代} or (len(去) > 1) or (len(從) > 1) or (len(每) > 1) or any((x not in 料.詞 for x in (*去, *從, *每))):
        raise _不懂('來回哪裡，沒說清楚')
    if 每 and ((n := 料.跟的數(每[0])) is None or not 查.數是(n, '每一個')):
        raise _不懂(f"每 {料.詞[每[0]]['原字']}")
    依, 趟, 家 = ([名字(int(動['位']), 動['原字'])], '無', [])
    if (數 := next((n for x in 料.誰(d['動'], '受') for n in 料.數 if n['跟'] == x and n['值'] == str(d['幾趟'])), None)):
        趟 = 寫.數(數)
        寫.容量的.add(數['位'])
    if d['幾趟'] == '1/2':
        趟 = '1/2'
        if 去 and {'dwelling', 'residence'} & {*料.詞[去[0]]['屬於'].split()}:
            寫.筆.用到('回來', *料.起迄(去[0]))
            去, 家 = ([], 去)
    if str(d['幾趟']) not in ('1', '1/2') and (not 數):
        raise _不懂('來回幾趟')
    底 = '無'
    if 每:
        底 = 料.照原句(料.詞[每[0]])
        依 += [名字(int(料.詞[每[0]]['位']), 底), *_每字們(料)]
        寫.每過 = True
    寫.筆.寫('去回', 寫.人(d['誰']), 動['原字'], 寫.人(從[0]) if 從 else '無', 寫.人(去[0]) if 去 else '無', 趟, 底, 角色='走', 依=tuple(依))
    for x in 料.誰(d['動'], '受'):
        寫.筆.用到('來回', *料.起迄(x))
    for x in (*從, *去, *家):
        for 主 in 料.誰(x, '屬'):
            v = 料.詞.get(主) or 料.代[主]
            寫.筆.用到('誰的', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字(('back',), '回來')
    if any((m['號'] == d['動'] and '回家' in 查.字的用處(m['修']) for m in 料.修)):
        寫.用字(查.用處的字('回家'), '回來')

def _找錢(寫, d) -> None:
    料 = 寫.料
    數 = next((n for n in 料.數 if n['位'] == _在(d['依據'])), None)
    if 數 is None:
        raise _不懂('找錢')
    元 = next((m for m in 料.修 if m['號'] == d['錢號'] and '錢' in 文法部件.型別(m['修'].lower())), None)
    if 元:
        錢 = 寫.筆.名(int(元['位']), int(元['位']) + len(元['修']))
    else:
        錢 = 寫.物(d['錢號']) if 料.詞[d['錢號']]['原形'] not in 查.用處的字('找回的錢') else 寫.筆.空('東西')
    角 = '付' if d['付'] else '找'
    寫.筆.寫('找錢', 寫.人(d['誰']), 錢, *((寫.數(數), 寫.筆.空('數')) if d['付'] else (寫.筆.空('數'), 寫.數(數))), 角色=角)
    for x in 料.詞.values():
        寫.筆.用到(角, int(x['位']), int(x['位']) + len(x['原字']))
    寫.用字(('with', 'using', 'in', 'back'), 角)

def _哪種過(寫, d) -> None:
    段 = [r for r in 寫.料.角 if r['號'] == d['動'] and r['角色'] == '時' and (r['誰'] in 寫.料.詞) and (n := 寫.料.跟的數(r['誰'])) and (n['值'] == d['值'])] if any((x['動'] == d['動'] for x in 寫.料.桌.取('升降'))) else []
    if d['方向'] == '往前' and d['從哪'] == '現在' and any((x['動'] == d['動'] for x in 寫.料.桌.取('量值'))):
        段 = [r for r in 寫.料.角 if r['號'] == d['動'] and r['角色'] == '量' and (r['誰'] in 寫.料.詞) and (n := 寫.料.跟的數(r['誰'])) and (n['值'] == d['值'])]
        寫.用字(('ago',), '時候')
    if len(段) == 1 and d['方向'] in ('往後', '之內', '往前'):
        數 = 寫.料.跟的數(段[0]['誰'])
        寫.用過.add(int(數['位']))
        寫.段時[d['動']] = 寫.筆.名(int(數['位']), 寫.料.起迄(段[0]['誰'])[1])
        寫.用字((段[0]['依據'].lower(), 'next'), '時候')
        return
    問的 = next((n for n in 寫.料.數 if n['值'] == 'x' and n['跟'] in 寫.料.詞), None)
    攤 = 問的 is not None and d['方向'] == '往後' and (d['從哪'] in ('前一件', '現在')) and (寫.料.詞[問的['跟']]['型別'] != '時間') and (not 寫.料.桌.取('大小'))
    (_過 if 攤 else _幾年前後)(寫, d)

def _讀配(寫) -> list:
    料, d = (寫.料, 寫.料.桌.取('配')[0])
    配們 = 寫.料.桌.取('配')
    動, 數, 名, 依, 一起 = (料.動[d['動']], {}, {}, [], any((r['角色'] == '共' for r in 料.角)))
    try:
        每字 = next((x for x in _每字們(料) if d['做幾個'] == '1' and (d['做的'] in 料.誰(d['用的'], '每') or (d['用的'] in 料.誰(d['動'], '帶') and 料.誰(d['動'], '每')))), None)
        for 號 in dict.fromkeys((x[k] for x in 配們 for k in ('用的', '做的'))):
            if 每字 and 號 == d['做的']:
                名[號], 依 = (寫.一包(號), [*依, 寫.一包(號)])
                continue
            們 = [n for n in 料.數 if n['跟'] == 號 and n['怎麼跟'] in ('幾個', '修')]
            數[號] = next((n for n in 們 if n['怎麼跟'] == '修'), None) or next((n for n in 們 if not 查.數是(n, '每一個')), 們[0])
            單 = next((m for m in 料.修 if m['號'] == 號 and m['位'] and (數[號]['怎麼跟'] == '修')), None)
            名[號] = 名字(int(單['位']), 單['修']) if 單 else 寫.一包(號)
            依 += [名[號], *(名字(int(n['位']), n['原字']) for n in 們 if n is not 數[號] or 查.數是(n, '每一個')), *([寫.筆.名(*料.起迄(號))] if 單 else [])]
            寫.用過 |= {int(n['位']) for n in 們 if n is not 數[號] or 查.數是(n, '每一個')}
            for x in 料.誰(號, '內'):
                if x in 料.詞:
                    寫.筆.用到('裝的', *料.起迄(x))
                    寫.用字(('of',), '裝的')
        值 = {號: 寫.筆.空('數', int(n['位']), n['原字']) if 查.數是(n, '每一個') else 寫.數(n) for 號, n in 數.items()}
        if 每字:
            值[d['做的']], 做了 = (寫.筆.空('數', 每字.位, 每字.字), 料.跟的數(d['做的']))
        它 = d['誰'] in 料.代 and 料.代[d['誰']]['原字'].lower() == 'it' and (料.詞[d['用的']]['型別'] != '時間')
        誰, 做 = (_誰或什麼(寫, d['誰']) if d['誰'] and (not 它) else '無', 名字(int(動['位']), 動['原字']))
        if 它:
            寫.筆.用到('哪一台', int(料.代[d['誰']]['位']), int(料.代[d['誰']]['位']) + 2)
        格 = {號: x.字.replace(' ', '·') for 號, x in 名.items()}
        if 料.詞[d['用的']]['型別'] == '時間':
            for 號 in 數:
                寫.筆.寫('做量', 誰, 動['原字'], 格[號].split('·of·')[0], 值[號], 角色='做' + ('·合計' if 數[號]['值'] == 'x' and 一起 else ''), 依=(做, 名字(名[號].位, 名[號].字.split(' of ')[0]), *依))
        else:
            用掉 = 料.動.get(料.首動())
            換了 = 配的.是交換(動['原形'].lower()) and 動['情形'] == '發生' and d['誰'] and 料.會做事(d['誰']) and (not any((n['值'] == 'x' or 查.數是(n, '每一個') for n in 數.values())))
            真的 = 換了 or (用掉['情形'] == '發生' and d['誰'] and 料.會做事(d['誰']) and (料.類.get(用掉['號']) == '用掉') and (用掉 is not 動) and (料.類.get(d['動']) == '做出') and (not any((n['值'] == 'x' or 查.數是(n, '每一個') for n in 數.values()))))
            for x in 配們:
                寫.筆.寫('配', 誰, 動['原字'], 格[x['用的']], 值[x['用的']], 格[x['做的']], 值[x['做的']], 角色='配·記了' if 真的 else '配', 依=(做, *依))
            if 每字 and 做了:
                寫.筆.寫('移轉', '外', 誰, 寫.一包(d['做的']), 寫.數(做了), 角色=動['原字'])
            if 每字:
                寫.用字(('with', 'on', 'in', 'from'), '用什麼做')
            if 真的:
                寫.筆.寫('移轉', 誰, '外', 名[d['用的']], 值[d['用的']], 角色=用掉['原字'])
                寫.筆.寫('移轉', '外', 誰, 名[d['做的']], 值[d['做的']], 角色=動['原字'])
        if (剩 := [n['原字'] for n in 料.數 if int(n['位']) not in 寫.用過 and (not 查.數是(n, '一個'))]):
            raise _不懂(剩[0])
    except _不懂 as e:
        return 寫.筆.不懂(str(e))
    for v in 料.動.values():
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
        if v['情形'] == '能':
            寫.用字(('can', 'could'), '能')
    for x in 料.誰(料.首動(), '主'):
        if x in 料.詞 and x not in 值 and (not d['誰']):
            寫.筆.用到('哪一份的', *料.起迄(x))
            寫.用字(('that', 'which'), '哪一份的')
    for x in 料.誰(d['動'], '處'):
        if x in 料.詞 and _是快慢的字(料.詞[x]['原形'].lower()) and (料.跟的數(x) is None):
            寫.筆.用到('照這樣', *料.起迄(x))
            寫.用字(('this', 'that', 'same'), '照這樣')
    for v in 料.代.values():
        if v['原字'].lower() == 'it' and v['號'] != d['誰'] and (v['號'] in 料.誰(料.首動(), '主')):
            寫.筆.用到('沒說是誰', int(v['位']), int(v['位']) + len(v['原字']))
    if 一起:
        寫.用字(_合計的字, '合起來')
    寫.用字(('for', 'to', 'with', 'from', 'each', 'every', 'per'), '配多少')
    return _旁的話(寫)

@lru_cache(None)
def _是快慢的字(原形: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() == 'rate.n.01' for x in wn.synsets(原形, 'n')[:2] for 路 in x.hypernym_paths() for h in 路))
_會 = {'過': _哪種過, '量值': _量值, '升降': _量值, '容量': _容量, '找錢': _找錢, '來回': _來回, '趟': _趟, '相距': _相距, '成': _成, '變價': _變價, '進出': _進出, '每份': _每份, '價': _價, '附加': _附加, '大小': _大小, '比較': _比較, '有': _有}
_不用管 = ('清', '憑', '疑種', '比誰', '比底', '集', '筆', '沒用', '不懂', '沒乘', '乘', '除', '整', '種', '共', '份', '帶')

def _錢換手了(料, 疑: str) -> bool:
    d0, 筆們 = (語.拆(疑)[1], [*料.桌.取('進出'), *({'物': n['跟'], '動號': t['動']} for t in 料.桌.取('趟') if t.get('哪種') == '久' for n in 料.數 if n['值'] == 'x' and n['跟'] in 料.誰(t['動'], '受'))])
    號們 = {*d0['號'].split()}
    if d0['寫的'] != '價錢' or any((d['怎麼連'] == '若' for d in 語.取欄(料.行, '連'))):
        return False
    return any((d['物'] in 號們 and 號們 <= {d['物'], d['動號']} for d in 筆們))

def _空著的(寫) -> set:
    出 = {d['號'] for d in 語.取欄(寫.料.行, '連') if d['怎麼連'] == '形容' and 寫.料.動.get(d['號'], {}).get('原形') == '空著' and (寫.料.詞.get(d['對誰'], {}).get('型別') in ('容器', '家具', '車'))}
    for 號 in 出:
        寫.筆.用到('空的', int(寫.料.動[號]['位']), int(寫.料.動[號]['位']) + 2)
    return 出

def _同一趟的(寫) -> set:
    料, 出 = (寫.料, set())
    走的 = {tuple(料.誰(d['動號'], '主')) for d in 料.桌.取('進出') if 料.類.get(d['動號']) == '移動'} - {()}
    for 號, v in 料.動.items():
        if not v['原字'].isascii() and 料.類.get(號) == '移動' and (tuple(料.誰(號, '主')) in 走的):
            for x in 料.誰(號, '受'):
                if 料.詞.get(x, {}).get('型別') == '車' and (not 料.跟的數(x)):
                    寫.筆.用到('坐什麼去', *料.起迄(x))
            出.add(號)
    return 出

def _拿來做的(寫) -> set:
    料, 出 = (寫.料, set())
    用的 = {k for k, v in 料.動.items() if v['原形'] in _登記字('拿來做東西的動作') and 料.類.get(k) == '用掉' and any((料.跟的數(h) for h in 料.誰(k, '受')))}
    for 號, v in 料.動.items():
        做成 = 料.誰(號, '受')
        if 料.類.get(號) in ('做出', '做') and 做成 and any((料.誰(k, '主') == 料.誰(號, '主') and int(料.動[k]['位']) < int(v['位']) for k in 用的)) and all((x in 料.詞 and (not [n for n in 料.數 if n['跟'] == x and (not 查.數是(n, '一個'))]) for x in 做成)):
            for x in 做成:
                寫.筆.用到('為了什麼', *料.起迄(x))
            出.add(號)
    return 出

def _付那筆錢(寫) -> set:
    出 = set()
    for 號, v in 寫.料.動.items():
        受 = 寫.料.誰(號, '受')
        if v['原形'] in 查.動作是('付錢') and len(受) == 1 and (寫.料.詞.get(受[0], {}).get('型別') == '錢') and (not 寫.料.跟的數(受[0])) and (not 寫.料.誰(號, '到')):
            寫.筆.用到('付那筆錢', *寫.料.起迄(受[0]))
            寫.筆.用到('付那筆錢', int(v['位']), int(v['位']) + len(v['原字']))
            出.add(號)
    return 出

def _就買那些(寫, d) -> bool:
    料 = 寫.料
    if 料.詞.get(d['物'], {}).get('型別') != '錢' or d['去'] != '外' or len([x for x in 料.桌.取('進出') if 料.詞.get(x['物'], {}).get('型別') == '錢']) != 1:
        return False
    買們 = [k for k, 類 in 料.類.items() if 類 == '用錢換進來' and k != d['動號']]
    return len(買們) == 1 and len(料.誰(買們[0], '受')) == 1 and (料.誰(買們[0], '主') == 料.誰(d['動號'], '主')) and any((r['號'] == 買們[0] and r['角色'] == '主' and (r['依據'] == '接著做的') for r in 料.角))

def _花錢買的(寫) -> set:
    料, 出 = (寫.料, set())
    花們 = [d['動號'] for d in 料.桌.取('進出') if 料.詞.get(d['物'], {}).get('型別') == '錢' and (d['去'] == '外' or 料.類.get(d['動號']) == '交出去')]
    for 號, v in 料.動.items():
        受 = 料.誰(號, '受')
        if 料.類.get(號) == '用錢換進來' and v['情形'] in _算數的 and (len(受) == 1) and (受[0] in 料.詞) and (not 料.跟的數(受[0])) and (len(花們) == 1) and (花們[0] != 號) and any((r['號'] == 號 and r['角色'] == '主' and (r['依據'] == '接著做的') for r in 料.角)) and (料.誰(號, '主') == 料.誰(花們[0], '主')):
            寫.筆.用到('花錢買的', *料.起迄(受[0]))
            出.add(號)
    return 出

def _沒說到(寫, v) -> bool:
    料, 號 = (寫.料, v['號'])
    if 號 in 寫.說過的動 or any((d['量'] in 料.字 and d['量'] in 料.誰(號, '受') for d in 料.桌.取('升降'))):
        return False
    if v['情形'] == '不知道' and (not v['原字'].isascii()):
        return False
    if 號 in _全沒做的(料):
        return False
    if 料.類.get(號) in ('有', '是') or any((號 in (d.get('動號'), d.get('動')) for 種 in ('進出', '趟', '成', '大小', '升降', '附加') for d in 料.桌.取(種))):
        return False
    有數 = {n['跟'] for n in 料.數 if int(n['位']) in 寫.用過} | {k for k, d in 料.代.items() if int(d['位']) in 寫.用過}
    的 = [r for r in 料.角 if r['號'] == 號]
    if v['情形'] in _算數的 and (升降的.幾倍(v['原字']) or (升降的._往哪(v['原形'], '') and (not any((r['角色'] == '受' for r in 的))))):
        return True
    return any((r['角色'] == '受' for r in 的)) and (not any((r['誰'] in 有數 or r['角色'] == '每' for r in 的)))

def _要管(行: str) -> bool:
    return 語.種類(行) not in _不用管 and (not (語.種類(行) == '空' and 語.拆(行)[1]['缺'] == '跟誰比'))

def _付錢買(寫) -> None:
    料 = 寫.料
    新的 = {d['號'] for d in 語.取欄(料.行, '提到') if d['怎麼'] == '新的'}
    for 號, v in 料.動.items():
        主們, 錢們 = (料.誰(號, '主'), [x for x in 料.誰(號, '受') if 料.詞.get(x, {}).get('型別') == '錢'])
        付 = 料.跟的數(錢們[0]) if len(錢們) == 1 else None
        if 料.類.get(號) != '交出去' or v['情形'] not in _算數的 or len(主們) != 1 or (主們[0] not in {**料.詞, **料.代}) or (付 is None) or (付['怎麼跟'] != '幾個') or 料.誰(號, '到') or any((料.詞.get(x, {}).get('型別') == '時間' for x in 料.誰(號, '每'))):
            continue
        東西 = [r['誰'] for r in 料.角 if r['號'] == 號 and (r['角色'] == '為' or (r['角色'] == '處' and r['依據'] == 'on')) and (r['誰'] in 料.詞)]
        if len(東西) != 1 or (東西[0] not in 新的 and 料.詞[東西[0]]['型別'] != '度量') or 料.詞[東西[0]]['型別'] in ('人', '一群人', '動物', '時間', '地方', '錢') or ((幾 := 料.跟的數(東西[0])) is None) or (not re.fullmatch('[\\d./]+|x', 幾['值'])):
            continue
        寫.用字(('for', 'on'), '付錢買')
        if 付['值'] == 'x':
            寫.付過的.add(付['位'])
            寫.筆.用到('付的人', *(料.起迄(主們[0]) if 主們[0] in 料.詞 else (int(料.代[主們[0]]['位']), int(料.代[主們[0]]['位']) + len(料.代[主們[0]]['原字']))))
            continue
        單價 = [p for p in 料.桌.取('價') if p['東西號'] == 東西[0] and p['數位'] != 付['位']]
        if len(單價) > 1 or any((p['每幾'] != '1' for p in 單價)):
            continue
        元 = 寫.物(錢們[0])
        寫.筆.寫('移轉', '外', 寫.人(主們[0]), 寫.一包(東西[0]), 寫.數(幾), 角色='buy', 依=(名字(int(v['位']), v['原字']),))
        if 單價:
            寫.筆.寫('找錢', 寫.人(主們[0]), 元, 寫.數(付), 寫.筆.空('數'), 角色='付')
        elif _字們(料.句, ('each', 'apiece')):
            _每(寫, 東西[0], 元, 付, ())
        else:
            寫.筆.寫('率', 寫.數(付), 寫.物(東西[0]), 元, 寫.筆.空('數'), 角色='合起來')
        寫.付過的.add(付['位'])

def _換了位子(寫) -> set:
    料 = 寫.料
    for 數 in 料.數:
        if 數['跟'] in 料.詞 and (換 := _換位子(料, 數['跟'])):
            又 = 寫.再一筆(數)
            寫.筆.寫('裝載', '外', 寫.筆.名(int(料.詞[數['跟']]['位']), 料.起迄(數['跟'])[1]), 寫.數(數), 角色=換 + ('·多' if 又 else ''), 依=又)
            寫.用過.add(int(數['位']))
            寫.用字([v['原字'].lower() for v in 料.動.values()], '換姿勢')
            寫.用字((*(料.詞[x]['原字'].lower() for x in 料.詞 if x != 數['跟']), 'new', *(m['修'].lower() for m in 料.修 if m['號'] in 料.詞 and m['號'] != 數['跟']), 'their', 'the'), '地方、時候')
            return {*料.動}
    return set()

def _入帳(寫) -> None:
    桌 = 寫.料.桌
    if (站坐 := _還做了站坐(寫.料)):
        raise _不懂(站坐)
    _這段時間做多少(寫)
    _付錢買(寫)
    _問價(寫)
    換位 = _換了位子(寫)
    變倍們 = [d for d in 桌.取('升降') if d['哪種'] == '手上']
    for 種, 做 in _會.items():
        筆們 = [d for d in 桌.取(種) if d not in 變倍們]
        if 種 == '進出' and 變倍們:
            筆們 = sorted([*筆們, *變倍們], key=lambda d: int(寫.料.動.get(d.get('動號') or d.get('動'), {}).get('位') or 0))
        for 筆 in 筆們 if not 換位 else ():
            if 筆 in 變倍們:
                _量值(寫, 筆)
                continue
            if 種 == '比較':
                筆 = {**next((x for x in 桌.取('比誰') if x['第幾筆'] == str(桌.取('比較').index(筆) + 1)), {}), **筆}
            if _讓給升降(寫, 種, 筆):
                continue
            做(寫, 筆)
    for 動 in [k for k, (向, _) in 寫.那時.items() if 向 not in ('往前', '往後') and k not in 寫.說過歲數]:
        向, 幾 = 寫.那時.pop(動)
        料, 主們 = (寫.料, 寫.料.誰(動, '主'))
        if 向 not in ('年份', '年後') and 料.類.get(動) in ('有', '是') and (料.動[動]['原形'] not in 移轉部件.字['加動詞']) and (len(主們) == 1):
            v, 段 = (料.動[動], 料.詞[向])
            寫.筆.寫('做量', _誰或什麼(寫, 主們[0]), v['原字'], 寫.筆.名(int(段['位']), int(段['位']) + len(段['原字'])), 幾, 角色='過了', 依=(名字(int(v['位']), v['原字']),))
            continue
        _事刻(寫, 動, '在', 幾, *(('', 向.replace('份', '')) if 向 in ('年份', '年後') else (向,)))
    if {*寫.那時} - 寫.說過歲數:
        raise _不懂('「過」還不會記帳')
    if 寫.同時 & 寫.說過歲數 and 寫.同時 - 寫.說過歲數:
        raise _不懂('跟歲數同時的那件事，還不會記帳')
_幾個沒說 = 查.用處的字('沒說幾個') - 查.用處的字('沒有') - {'much'}
_目標不寫 = frozenset({'not', 'never', 'no', 'if', 'least', 'only', 't'}) | 查.用處的字('每一個')

def _要買的(料) -> list:
    return [(k, h) for k, v in 料.動.items() for h in 料.誰(k, '受') if h in 料.詞 and 料.詞[h]['型別'] != '錢' and (料.類.get(k) == '用錢換進來' and v['情形'] in ('打算', '必須', '不知道') or (v['原形'] == 'want' and v['情形'] in _算數的))]

def _寫要買(寫, 動號: str, 物號: str, 主) -> None:
    料, 數 = (寫.料, [n for n in 寫.料.數 if n['跟'] == 物號])
    if len(數) > 1 or (not 數 and 料.詞[物號]['單複'] != '單') or any((n['怎麼跟'] != '幾個' or n['值'] == 'x' for n in 數)):
        raise _不懂(f"要買幾個 {料.詞[物號]['原字']}，沒說清楚")
    v = 料.動[動號]
    寫.用過 |= {int(n['位']) for n in 數 if 查.數是(n, '一個')}
    寫.筆.寫('目標', 主, 寫.一包(物號), 寫.數(數[0]) if 數 and (not 查.數是(數[0], '一個')) else '1', '有' if v['原形'] == 'want' else v['原字'], 角色='要買', 依=(名字(int(v['位']), v['原字']),))

def _目標(寫) -> bool:
    料 = 寫.料
    買 = [(k, h) for k, h in _要買的(料) if not any((n['跟'] == h and n['值'] == 'x' for n in 料.數))]
    買的動, 買的物 = ({k for k, _ in 買}, {h for _, h in 買})
    過後 = {(d['值'], d['單位']) for d in 料.桌.取('過') if d['方向'] == '往後'}
    數們 = [n for n in 料.數 if not 查.數是(n, '一個') and n['跟'] not in 買的物 and ((n['值'], 料.詞.get(n['跟'], {}).get('原形')) not in 過後)]
    if len(買的動) == 1 and (not 數們) and (not _字們(料.句, _目標不寫)) and all((k in 買的動 or v['原形'] in ('want', 'need', 'plan', 'hope', 'like') for k, v in 料.動.items())) and (not any((d['角色'] in ('每', '比', '剩') for d in 料.角))):
        主 = [h for k in 料.動 for h in 料.誰(k, '主')]
        if len({*主}) == 1 and (主[0] in 料.代 or 料.會做事(主[0])):
            誰 = 寫.人(主[0])
            for x in 買:
                _寫要買(寫, *x, 誰)
            for k in 料.動.values():
                寫.筆.用到('動作', int(k['位']), int(k['位']) + len(k['原字']))
            寫.用字(('to', 'would', 'will'), '要做什麼')
            return True
    還沒做 = {k for k, v in 料.動.items() if len(數們) == 1 and 數們[0]['值'] != 'x' and (v['情形'] == '不知道') and (料.類.get(k) in ('做', '做出')) and any((u['原形'] == 'have' and u['情形'] in _算數的 and (料.誰(j, '主') == 料.誰(k, '主')) and (料.誰(j, '受') == 料.誰(k, '受') == [數們[0]['跟']]) for j, u in 料.動.items()))}
    if len(數們) != 1 or 數們[0]['怎麼跟'] != '幾個' or 數們[0]['跟'] not in 料.詞 or any((not {d['號'], d['對誰']} & {*買的動, *還沒做} for d in 語.取欄(料.行, '連'))) or any((d['角色'] in ('每', '比', '剩') for d in 料.角)):
        return False
    數, 號 = (數們[0], 數們[0]['跟'])
    是要 = lambda v: v['原形'] in _登記字('要的動作')
    還 = [名字(int(m['位']), m['修']) for m in 料.修 if m['號'] in 料.動 and m['位'] and (not m['修'].isascii()) and (m['修'] in _登記字('還差的小字'))]
    做 = [k for k, v in 料.動.items() if 號 in 料.誰(k, '受') and len(料.誰(k, '主')) == 1 and (是要(v) and v['情形'] in _算數的 or v['情形'] in ('打算', '必須') or (還 and v['情形'] == '不知道' and (數['值'] == 'x') and (料.類.get(k) in _得)) or (v['情形'] == '不知道' and any((u['原形'] in ('need', 'want', 'plan', 'hope', 'aim') and u['情形'] in _算數的 and (料.誰(j, '主') == 料.誰(k, '主')) for j, u in 料.動.items()))) or (k in 還沒做))]
    if len(做) != 1 or any((v['情形'] in ('沒做', '不會') for v in 料.動.values())) or _字們(料.句, _目標不寫):
        return False
    v, 類 = (料.動[做[0]], 料.類.get(做[0]))
    又 = [*_字們(料.句, 查.用處的字('又一份') | {'still'}), *還]
    if 還 and 數['值'] != 'x' and 是要(v):
        raise _不懂('還差這麼多，一共要幾個沒說')
    if 又 and 數['值'] != 'x' or (not 又 and 數['值'] == 'x') or (是要(v) and any((k != 做[0] and 料.誰(k, '受') and (料.動[k]['情形'] == '發生') for k in 料.動))):
        return False
    主 = 料.誰(做[0], '主')[0]
    if any((r['寫的'] != '價錢' and {做[0], 號, 主} & {*r['號'].split()} for r in 語.取欄([x for _, _, x in 料.桌.疑們 if 語.種類(x) == '疑'], '疑'))):
        return False
    做什麼 = '有' if 是要(v) or 類 in ('有', '拿到') or (料.詞[號]['型別'] == '錢' and 類 not in _失) else v['原字']
    寫.筆.寫('目標', 寫.人(主) if 主 in 料.代 or 料.會做事(主) else 寫.物(主), 寫.一包(號), 寫.數(數), 做什麼, 角色=('還差·做掉' if 類 in _失 or (類 == '做' and 做什麼 != '有') else '還差') if 數['值'] == 'x' else '要', 依=(名字(int(v['位']), v['原字']),))
    if 數['值'] == 'x':
        for d in 料.桌.取('過'):
            _過(寫, d)
    elif 過後:
        raise _不懂('過了多久以後才要，還不會記')
    if 買 and 數['值'] == 'x' and (料.詞[號]['型別'] == '錢'):
        誰 = 寫.人(主)
        for x in 買:
            _寫要買(寫, *x, 誰)
    for x in 又:
        寫.筆.用到('還差', x.位, x.位 + len(x.字))
    for k in 料.動.values():
        寫.筆.用到('動作', int(k['位']), int(k['位']) + len(k['原字']))
    寫.用字(('must', 'should', 'will', 'would', 'has', 'have', 'had'), '必須')
    if any((d['角色'] == '共' for d in 料.角)):
        寫.用字(_合計的字, '合起來')
    尾 = max(料.起迄(號)[1], int(數['位']) + len(數['原字']))
    合 = [x for x in _字們(料.句, _合計的字) if x.位 > 尾]
    尾 = max([尾, *(x.位 + len(x.字) for x in 合 if x.位 <= 尾 + 4)])
    if 買 and 數['值'] == 'x':
        寫.用字(('to',), '要做什麼')
        return True
    for 箱 in 料.放進(做[0]) if 類 == '放' else []:
        寫.筆.用到('放到哪', next((x.位 for x in _字們(料.句, ('in', 'into', 'onto')) if x.位 >= 尾), 料.起迄(箱)[0]), 料.起迄(箱)[1])
        尾 = max(尾, 料.起迄(箱)[1])
    起 = next((x.位 for x in _字們(料.句, ('to', 'for', 'in')) if x.位 == 尾 + 1), None)
    if 起 and 料.詞[號]['型別'] == '錢' and any((x['型別'] == '錢' and int(x['位']) > 起 and (not 料.跟的數(x['號'])) for x in 料.詞.values())):
        raise _不懂('用哪種錢來說，還不會換')
    if 起 and (not any((int(n['位']) > 起 and (not 查.數是(n, '一個')) for n in 料.數))):
        寫.筆.用到('為了什麼', 起, max((int(x['位']) + len(x['原字']) for x in (*料.詞.values(), *料.字.values(), *料.動.values(), *料.代.values()))))
    return True

def _哪一個(寫) -> None:
    料, 怎 = (寫.料, {d['號']: d for d in 語.取欄(寫.料.行, '提到')})
    for 動 in 料.動:
        for h in 料.誰(動, '主'):
            if h not in 料.詞 or 料.詞[h]['型別'] not in ('人', '動物', '容器') or 料.詞[h]['單複'] == '多':
                continue
            for 屬 in 料.誰(h, '屬'):
                if (x := (料.詞.get(屬) or 料.代.get(屬))):
                    迄 = int(x['位']) + len(x['原字'])
                    寫.筆.用到('哪一個', int(x['位']), 迄 + 2 * (料.句[迄:迄 + 2] == "'s"))
            for m in 料.修:
                if m['號'] == h and m['位'] and (怎.get(h, {}).get('怎麼') == '另外') and (m['位'] == 怎[h]['位']):
                    寫.筆.用到('哪一個', int(m['位']), int(m['位']) + len(m['修']))

def _哪一個的數(料, d) -> bool:
    數 = next((n for n in 料.數 if n['位'] == d['數位'].split('@')[0]), None)
    if 數 is None or 數['值'] != '1' or 數['原字'].lower() != 'one' or (料.詞.get(數['跟'], {}).get('型別') not in ('人', '動物', '容器')):
        return False
    return any((料.類.get(v) == '有' and 數['跟'] in 料.誰(v, '主') and any((料.跟的數(x) for x in 料.誰(v, '受'))) for v in 料.動))

@lru_cache(maxsize=None)
def _有人記帳(支: str) -> bool:
    from 接基本行 import 登記
    return not 登記()['部件'].get(支, {}).get('給問句用')

def _先看字(寫) -> None:
    from 接基本行 import 登記
    桌, 部 = (寫.料.桌, 登記()['部件'])
    認的 = {語.拆(r)[1].get('數位') for 支, _, r in 桌.行 if 部.get(支, {}).get('認得字')}
    if 認的 and 認的 >= {d['位'] for d in 寫.料.數 if not 查.數是(d, '一個')}:
        桌.行 = [x for x in 桌.行 if 部.get(x[0], {}).get('認得字')]

def _讀幾支(寫) -> list:
    from 接基本行 import 登記
    from . import 傳行
    桌, 部 = (寫.料.桌, 登記()['部件'])
    _先看字(寫)
    壞們 = [(傳行.哪個字(r), 語.拆(r)[1]['詞']) for 支, _, r in 桌.行 if 語.種類(r) == '不懂' and _有人記帳(支)]
    if (整句 := next((因 for 位, 因 in 壞們 if 位 is None), None)):
        raise _不懂(整句)
    if (外 := ({語.種類(r) for _, _, r in 寫.料.桌.行 if _要管(r)} - {*_會, '疑'})):
        raise _不懂('、'.join(sorted(外)))
    _入帳(寫)
    if (還用 := next((因 for 位, 因 in 壞們 if 位 in 寫.用過), None)):
        raise _不懂(還用)
    if not 寫.用過 and (not 寫.料.桌.取('來回')):
        return []
    if (錢 := _價錢沒人記(寫)):
        raise _不懂(f'{錢} 是一盒的價錢，沒人記')
    整 = _寫(寫.料)
    整句行 = _讀整句(整)
    return 整句行 if 整.用過 == 寫.用過 and (not 語.取欄(整句行, '不懂')) and (not _有話沒記(寫.料)) else _旁的話(寫)

def _價錢沒人記(寫) -> str:
    料 = 寫.料
    底們 = {d['底號'].split('@')[0] for d in 料.桌.取('每份') if d['怎麼'] == '裝'}
    return next((數['原字'] for 動 in 料.動 if {*料.誰(動, '主')} & 底們 for 物 in 料.誰(動, '受') if 料.詞.get(物, {}).get('型別') == '錢' and (數 := 料.跟的數(物)) and (int(數['位']) not in 寫.用過)), '')

def _有話沒記(料) -> bool:
    記了 = {h for 種 in ('進出', '成') for d in 料.桌.取(種) for h in (d.get('動號'), d.get('動'))}
    其餘 = 查.用處的字('其餘')
    是其餘 = lambda h: h in 料.詞 and (料.詞[h]['原字'].lower() in 其餘 or any((m['號'] == h and m['修'].lower() in 其餘 for m in 料.修)))
    return any((料.類.get(號) in (*_得, *_失) and 號 not in 記了 and any(map(是其餘, 料.誰(號, '受'))) for 號 in 料.動))

def _旁的話(寫) -> list:
    for d in 語.取欄(寫.料.行, '旁'):
        寫.筆.用到('旁的話', int(d['位']), int(d['位']) + len(d['原字']))
    return list(dict.fromkeys(寫.筆.行們))
_整句要有的 = {'有一群', '移轉部件'}

def 讀(句: str, 只開=None) -> list:
    料 = _料(句, 只開)
    if 料.桌.取('配'):
        return _讀配(_寫(料))
    if 只開 is not None:
        import 接基本行
        考過 = [k for k in 只開 if 接基本行.登記()['部件'].get(k, {}).get('預設')]
        if _整句要有的 <= {*只開} and (整 := _讀整句(_寫(料), 只開)) and (not 語.取欄(整, '不懂')) and any((x.startswith('(') for x in 整)):
            return 整
        if _整句要有的 <= {*只開} and [d['詞'] for d in 語.取欄(整, '不懂')] == [漲價前買的]:
            return 整
        寫 = _寫(料)
        try:
            return _讀幾支(寫) if 料.說數量() else []
        except _不懂 as e:
            if 考過 and len(考過) < len([*只開]) and (舊 := 讀(句, 考過)) and (not 語.取欄(舊, '不懂')):
                return 舊
            return 寫.筆.不懂(str(e))
    return _讀整句(_寫(料))

def _做什麼用(寫) -> set:
    料, 出 = (寫.料, set())
    for v in 料.動.values():
        前 = [w for w in 料.動.values() if 料.類.get(w['號']) in ('用掉', '交出去') and w['情形'] == '發生' and any((r['號'] == v['號'] and r['角色'] == '主' and (r['寫的'] == '借主語') and (r['依據'] == f"跟 {w['原字']} 同一個") for r in 料.角))]
        起, 受 = (int(v['位']) - 3, 料.誰(v['號'], '受'))
        if 前 and v['情形'] == '不知道' and (料.句[起:起 + 3].lower() == 'to ') and (len(受) == 1) and (受[0] in 料.詞) and (not any((int(n['位']) > 起 for n in 料.數))):
            寫.筆.用到('做什麼用', 起, 起 + 2)
            寫.筆.用到('做什麼用', int(v['位']), 料.起迄(受[0])[1])
            出.add(v['號'])
    return 出
漲價前買的 = '在價錢變以前買的，還不會記帳'

def _先發生的(寫) -> set:
    料, 句 = (寫.料, 寫.料.句)
    if not re.match('After [^,]*, ', 句) or not (們 := [*料.桌.取('變價'), *料.桌.取('升降'), *(d for d in 料.桌.取('價') if d['時候'] in ('最早', '之後'))]):
        return set()
    尾 = 句.index(',')
    前 = {k: v for k, v in 料.動.items() if int(v['位']) < 尾}
    if not 前 or any((int(d['數位']) < 尾 for d in 們)) or any((int(n['位']) < 尾 and (not 查.數是(n, '一個')) for n in 料.數)) or any((升降的.幾倍(v['原字']) or 升降的._往哪(v['原形'], '') or v['情形'] not in _算數的 or (k in 寫.說過的動) for k, v in 前.items())):
        return set()
    寫.筆.用到('先發生的事', 0, 尾)
    return set(前)

def _只說每份一樣(料) -> bool:
    說 = {r['號'] for r in 料.角 if r['角色'] == '樣' and r['寫的'] == '每份一樣多'}
    形 = {x['號'] for x in 語.取欄(料.行, '連') if x['怎麼連'] == '形容'}
    return bool(說) and (not 料.動.keys() - 說 - 形) and all((查.數是(n, '每一個') for n in 料.數))

def _讀整句(寫, 只開=None) -> list:
    料, 句 = (寫.料, 寫.料.句)
    if _只說每份一樣(料):
        for n in 料.數:
            寫.筆.用到('隨便一個', int(n['位']), int(n['位']) + len(n['原字']))
        寫.筆.用到('每份一樣', 0, len(句))
        return [*_旁的話(寫), 語.行('丟', 句, '只說每一份都一樣，沒有東西要記帳', '行成事實')]
    if not 料.說數量() and (not _說是哪一份(料)) and (not _剩下的那些(料)):
        if 只開 is None and any((v['原形'] in _分的動詞() for v in 料.動.values())):
            return 寫.筆.不懂('跟誰分，還不會記帳')
        return []
    _先看字(寫)
    from . import 每第幾個
    if (隔 := 每第幾個.找(料.桌.基本[0])):
        return 寫.筆.不懂(f'{隔[0][2]} 是隔幾個才一個，不是每一個')
    try:
        if _目標(寫):
            return _旁的話(寫)
        變了 = _換樣子(寫) | (_還要弄的(寫) or _還要做的(寫)) | _問分成幾份(寫)
        _除了幾個(寫)
        _繞圈(寫)
        有其餘 = _剩下的拿走(寫)
        有其餘 = _先看一份(寫) or 有其餘
        _薪水多少(寫)
        _標在前面的價(寫)
        看過的 = tuple((f"{n['原字']} 沒讀到是什麼" for n in 料.數 if int(n['位']) in 寫.用過 or n['位'] in {x['數位'].split('@')[0] for x in 料.桌.取('升降')}))
        if (疑 := next((r for _, _, r in 料.桌.疑們 if r.startswith('疑') and (not (看過的 and 語.拆(r)[1]['為什麼'].startswith(看過的))) and (語.拆(r)[1]['號'] not in 變了) and (not 寫.說過時候(r)) and (not _沒賣掉的(料, r)) and (not _誰都沒做(料, r)) and (not 料.在旁邊(語.拆(r)[1]['號'])) and (not _是回來(料, r)) and (not _量的數(料, r)) and (not (料.桌.取('容量') and '這麼多' in r)) and (not _錢換手了(料, r)) and (not _說了哪一點(料, r)) and (not _幾成說了(料, r))), None)):
            變前 = any((d['怎麼連'] == '早於' and d['對誰'] == 語.拆(疑)[1]['號'] for d in 語.取欄(料.行, '連'))) and 料.桌.取('進出')
            raise _不懂(漲價前買的 if 變前 and '價錢變了' in 語.拆(疑)[1]['為什麼'] else 語.拆(疑)[1]['為什麼'])
        行們 = [(語.種類(r), r) for _, _, r in 料.桌.行 if _要管(r)]
        if (外 := next((k for k, _ in 行們 if k not in _會 and k != '疑'), None)):
            raise _不懂(f'「{外}」還不會記帳')
        if (照做 := next((v['原字'] for k, v in 料.動.items() if v['原形'] == 'do' and v['情形'] in _算數的 and (not 料.誰(k, '受'))), None)):
            raise _不懂(f'{照做}，照誰做一樣的事')
        _一群合計(寫)
        共的 = [r['號'] for r in 料.角 if r['角色'] == '共']
        if 共的 and (not any((d['值'] == 'x' for d in 料.數))) and any((料.類.get(v) in ('有', '是') and any((料.代[k]['原字'].lower() not in ('they', 'their', 'he', 'she', 'it') if k in 料.代 else 料.詞[k]['單複'] == '多' for k in 料.誰(v, '主') if k in {**料.代, **料.詞} and k not in 料.誰(v, '受'))) for v in 共的)):
            raise _不懂('合起來有多少，還不會記帳')
        if (趟 := [d for d in 料.桌.取('趟') if d['哪種'] == '快']) and 料.桌.取('進出'):
            raise _不懂(f"另一件是不是也每 {趟[0]['每']}")
        for d in [d for d in 料.桌.取('每份') if d['怎麼'] == '各份']:
            _各份(寫, d)
        _問隨便一個(寫)
        for n in 料.數:
            if n['值'] == '1' and n['怎麼跟'] == '幾個' and (not n['原字'].isascii()) and (int(n['位']) not in 寫.用過) and (料.詞.get(n['跟'], {}).get('型別') in ('地方', '讀物')) and any((料.類.get(v) in ('有', '是') and n['跟'] in 料.誰(v, '主') for v in 料.動)):
                寫.用過.add(int(n['位']))
                寫.筆.用到('哪一個', int(n['位']), int(n['位']) + len(n['原字']))
        _入帳(寫)
        有其餘 = _其餘給別人(寫) or 有其餘
        有其餘 = _拿走那一份(寫) or 有其餘
        _誰先(寫)
        _全沒做(寫)
        _手上的錢(寫)
        _鈔票(寫)
        _有一些(寫)
        _賣的人(寫)
        _兩樣一共(寫)
        if any((d['依據'] != '題目' for d in 料.桌.取('帶'))):
            raise _不懂('「帶」還不會記帳')
        for d in 料.數:
            if int(d['位']) not in 寫.用過 and (d['值'] == 'x' or d['怎麼跟'] == '其中') and d['跟']:
                _一份(寫, d['跟'], d) or (d['值'] == 'x' and _這次多幾個(寫, d['跟'], d))
        if (剩 := [d['原字'] for d in 料.數 if int(d['位']) not in 寫.用過 and d['怎麼跟'] != '編號' and (not 查.數是(d, '一個')) and (not (寫.每過 and 查.數是(d, '每一個')))]):
            raise _不懂(剩[0])
    except _不懂 as e:
        return 寫.筆.不懂(str(e))
    買的 = _先發生的(寫) | _花錢買的(寫) | _付那筆錢(寫) | _空著的(寫) | _同一趟的(寫) | _做什麼用(寫) | _拿來做的(寫)
    if 寫.用過 and (漏 := next((v for v in 料.動.values() if v['號'] not in 買的 and _沒說到(寫, v) and (not 料.在旁邊(v['號']))), None)):
        return 寫.筆.不懂(漏['原字'])
    if (全 := next((m['修'] for m in 料.修 if m['號'] in 料.動 and m['位'] and ('全部' in 查.字的用處(m['修'])) and (m['號'] not in 寫.說過的動) and (not any((d['動'] == m['號'] for d in 料.桌.取('成'))))), None)):
        return 寫.筆.不懂(全)
    if not 寫.用過 and (not 有其餘) and (not 料.桌.取('進出')) and (not 料.桌.取('來回')) and (not _全沒做的(料)) and (not 料.只說變了()):
        return []
    if not {w.lower() for d in (*料.詞.values(), *料.字.values()) for w in [d['原字']]} & 查.鈔票():
        寫.用字(查.鈔票(), '鈔票')
    for v in 料.動.values():
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    if any((v['情形'] == '發生' for v in 料.動.values())) and (not any((v['原形'] == 'have' for v in 料.動.values()))):
        寫.用字(('has', 'have', 'had'), '動作')
    for a, b in 料.旁:
        寫.筆.用到('放一邊', a, b)
    if any((m['修'].lower() == 'instead' for m in 料.修)):
        寫.用字(('instead',), '改做這件')
    if any((r['依據'] == '前面那個名詞' for r in 料.角)):
        寫.用字(('who', 'which', 'that'), '前面那個')
    if any((r['角色'] == '剩' for r in 料.角)):
        寫.用字(('left', 'remaining', 'remain', 'remains'), '剩下')
        剩字 = {int(d['位']) + len(d['原字']) + 1 for d in 料.字.values() if d['原字'].lower() == 'left' and d['位']}
        if any((x.位 in 剩字 for x in _字們(句, ('over',)))) and (not any((n['值'] == 'x' for n in 料.數))):
            寫.用字(('over',), '剩下')
    if any((r['角色'] == '共' for r in 料.角)):
        for x in _字們(句, _合計的字):
            寫.筆.用到('合起來', x.位, x.位 + len(x.字))
    if 料.桌.取('進出') and (not 料.桌.取('比較')):
        寫.用字(('more',), '再一筆')
    for x in _字們(句, _現在的字):
        寫.筆.用到('時候', x.位, x.位 + len(x.字))
    if not any((n['值'] == 'x' for n in 料.數)):
        for m in 料.修:
            if m['號'] in 料.動 and m['位'] and ('往前' in 查.字的用處(m['修'])):
                寫.筆.用到('時候', int(m['位']), int(m['位']) + len(m['修']))
        for v in 料.動.values():
            if v['時態'] == '更早' and (們 := [x for x in _字們(句, ('had',)) if x.位 < int(v['位'])]):
                寫.筆.用到('時候', 們[-1].位, 們[-1].位 + len(們[-1].字))
    if len(寫.時話) == 1:
        寫.筆.用到('時候', 寫.時話[0][0], 寫.時話[0][0] + len(寫.時話[0][1]))
    if (m := re.search('\\bin all\\b', 句)):
        寫.筆.用到('合起來', m.start(), m.end())
    _哪一個(寫)
    人們 = [v for v in 料.詞.values() if v['號'].startswith('人')]
    for r in 料.角:
        if r['角色'] == '屬' and r['誰'] in 料.代 and (len(人們) == 1 or 料.是主人的(r) or (r['號'] in 料.詞 and 料.詞[r['號']]['型別'] == '人')) and (料.代[r['誰']]['原字'].lower() in ('his', 'her', 'its')):
            寫.筆.用到('自己的', int(料.代[r['誰']]['位']), (尾 := (int(料.代[r['誰']]['位']) + len(料.代[r['誰']]['原字']))))
            for x in 料.字.values():
                if x['原形'] == 'own' and int(x['位']) == 尾 + 1:
                    寫.筆.用到('自己的', 尾 + 1, 尾 + 1 + len(x['原字']))
        if r['角色'] == '屬' and r['誰'] in 料.詞 and (r['號'] in 料.詞) and any((x['誰'] == r['號'] and x['角色'] in ('主', '到', '從') for x in 料.角)):
            寫.筆.用到('主語', 料.起迄(r['誰'])[0], 料.起迄(r['號'])[0] - 1)
        if r['角色'] in ('處', '時') and r['誰'] in 料.詞:
            寫.筆.用到('地方、時候', *料.起迄(r['誰']))
            if r['角色'] == '時' and r['號'] in 料.動 and 料.桌.取('進出') and {'往前', '往後'} & {*查.字的用處(r['依據'])} and any(((數 := 料.跟的數(x['誰'])) and 數['值'] != _當作的數 for x in 料.角 if x['號'] == r['號'] and x['角色'] == '受')):
                起 = 料.起迄(r['誰'])[0]
                if (前 := [x.位 for x in _字們(句, (r['依據'],)) if x.位 < 起]):
                    寫.筆.用到('時候', max(前), 起 - 1)
        if r['角色'] == '時' and r['依據'] == 'by' and (r['號'] in 料.動) and (r['誰'] in 料.詞):
            寫.用字(('by',), '時候')
            for x in _到那時(寫, r['號']):
                寫.筆.用到('時候', x.位, x.位 + len(x.字))
    for v in 料.動.values():
        for m in 移轉部件.弄走(料.行, v['號']):
            寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    return _旁的話(寫)
