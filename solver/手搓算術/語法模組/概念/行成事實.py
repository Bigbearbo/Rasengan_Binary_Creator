# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 文法部件
import 每句出事實
import 螺旋語 as 語
from 基本 import 查
from 基本.共用 import 表 as 登記表
from 讀者寫行 import 一句, 名字, 數字
from . import 比較 as 比
我 = '行成事實'
_當作的數 = '91'
_比的字 = ('than', 'as', 'many', 'much', 'more', 'fewer', 'less', 'times', 'twice')
_時候的話 = {'at first': '起初', 'in the beginning': '起初', 'at the start': '起初', 'in the end': '現在', 'at the end': '現在', 'now': '現在', 'currently': '現在'}
_每的字 = ('each', 'every', 'per')
_現在的字 = ('now', 'currently', 'away')
_得, _失 = (('拿到', '用錢換進來', '做出'), ('交出去', '用錢換出去', '用掉'))
_算數的 = ('發生', '沒說')
_起頭 = ('start', 'begin')
_量得到 = ('長', '寬', '高', '邊', '周長', '面積')
_尺寸的字 = ('long', 'wide', 'tall', 'high', 'length', 'width', 'height', 'side', 'sides', 'perimeter', 'area', 'square')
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

class _料:

    def __init__(self, 句: str, 只開=None):
        import 接基本行
        from . import 傳行
        self.句, (self.行, self.合) = (句, _合做的當一個(句, list(接基本行.基本行(句))))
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
        return bool(self.桌.取('進出') or self.桌.取('來回')) or any((d['原字'].lower() not in ('a', 'an', 'the') for d in self.數)) or bool(re.search('\\d', self.句)) or any((類 in _得 + _失 and (not self.在旁邊(號)) and (not self.平常做的(號)) for 號, 類 in self.類.items())) or any((d['角色'] == '比' for d in self.角)) or bool(查.用處的字('其餘', '全部', '比多少', '又一份') & {w.lower() for w in re.findall('[A-Za-z]+', self.句)})

    def 平常做的(self, 動) -> bool:
        return 動 in self.動 and self.動[動]['時態'] == '現在' and (self.動[動]['情形'] == '發生') and (not any((d['號'] == 動 and d['角色'] not in ('主', '處', '時') and (not (d['角色'] == '為' and self.在旁邊(d['誰']))) for d in self.角))) and (not any((d['號'] == 動 for d in self.修)))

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
        for m in sorted(((int(m['位']), m['修']) for m in self.修 if m['號'] == 號 and m['位'] and ('量詞' not in m.values())))[::-1]:
            if m[0] + len(m[1]) == 起 - 1 and m[1].lower() not in _比的字 and (not (m[1].lower() == 'another' and any((x['物'] == 號 and x['值'] == '1' for x in self.桌.取('進出'))))):
                起 = m[0]
        if (n := self.編號(號)):
            迄 = int(n['位']) + len(n['原字'])
        if (n := self.面額(號)):
            起 = int(n['位'])
        return (起, 迄)

    def 面額(self, 號):
        d = self.詞.get(號, {})
        們 = [n for n in self.數 if n['跟'] == 號 and n['怎麼跟'] == '修'] if d.get('原形') in 查.鈔票() else []
        return 們[0] if len(們) == 1 and 們[0]['值'] in 登記表()['鈔票的面額'] else None

    def 放進(self, 動) -> list:
        箱 = self.誰(動, '處') if self.類.get(動) == '放' else self.誰(動, '到') if any((r['號'] == 動 and '看情況' in r['依據'] for r in self.類行)) else []
        return 箱 if len(箱) == 1 and 箱[0] in self.詞 and (self.詞[箱[0]]['型別'] == '容器' or self.編號(箱[0])) else []

    def 編號(self, 號):
        d = self.詞[號]
        return next((n for n in self.數 if n['跟'] == 號 and n['怎麼跟'] == '編號' and (int(n['位']) == int(d['位']) + len(d['原字']) + 1)), None)

    def 字起迄(self, 號) -> tuple:
        if 號 in self.詞:
            return self.起迄(號)
        return (int(self.字[號]['位']), int(self.字[號]['位']) + len(self.字[號]['原字']))

    def 會做事(self, 號) -> bool:
        return self.代[號]['原字'].lower() != 'it' if 號 in self.代 else self.詞[號]['型別'] in ('人', '一群人', '動物')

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
        self.料, self.筆, self.用過 = (料, 一句(料.句, 我), set())
        有 = {n.位 for n in self.筆.數}
        self.筆.數 = sorted([*self.筆.數, *(數字(int(d['位']), d['原字'], d['值']) for d in 料.數 if int(d['位']) not in 有 and (not 查.數是(d, '一個')) and re.fullmatch('[\\d./]+|x', d['值']))], key=lambda n: n.位)
        self.空的 = {}
        self.比到 = -1
        self.時話 = [(m.start(), m[0]) for 話 in _時候的話 for m in re.finditer(f'\\b{話}\\b(?! of)', 料.句, re.I)]
        self.時 = _時候的話[self.時話[0][1].lower()] if len(self.時話) == 1 else ''
        self.做的x = set()
        self.容量的 = set()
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
        if d['值'] == 'some':
            return self.筆.空('數', 位, d['原字'])
        if d['原字'].lower() in ('a', 'an') or (n is not None and n.值 is None and (d['原字'].lower() in 查.用處的字('沒說幾個'))):
            return self.筆.空('數', 位, d['原字'])
        if n is None or n.值 is None:
            raise _不懂(d['原字'])
        return n

    def 就一個(self, 號, 數=None):
        位, 字 = (int(數['位']), 數['原字']) if 數 else next(((int(m['位']), m['修'] if int(m['位']) else m['修'].capitalize()) for m in self.料.修 if m['號'] == 號 and m['修'].lower() == 'another'), (int(self.料.詞[號]['位']), self.料.詞[號]['原字']))
        return self.筆.空('數', 位, 字)

    def 再一筆(self, 數) -> tuple:
        起, 迄, 又字 = (int(數['位']), int(數['位']) + len(數['原字']), 查.用處的字('又一份'))
        們 = {(int(d['位']), d['原字']) for d in self.料.字.values() if d['位']} | {(int(m['位']), m['修']) for m in self.料.修 if m['位']}
        return tuple((名字(p, self.料.句[p:p + len(w)]) for p, w in sorted(們) if w.lower() in 又字 and (p == 迄 + 1 or p + len(w) + 1 == 起)))

    def 用字(self, 們, 說: str) -> None:
        for x in _字們(self.料.句, 們):
            self.筆.用到(說, x.位, x.位 + len(x.字))

    def 人(self, 號: str):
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
                self.空的[號] = self.筆.空('人', int(料.代[號]['位']), 料.代[號]['原字'])
            return self.空的[號]
        if 號 not in 料.詞:
            raise _不懂(號)
        return self.筆.名(*料.起迄(號))

    def 一包(self, 號: str):
        料 = self.料
        內 = 料.誰(號, '內')
        if 號 in 料.詞 and len(內) == 1 and (內[0] in 料.詞):
            (起, 迄), (起二, 迄二) = (料.起迄(號), 料.起迄(內[0]))
            if 料.句[迄:起二] == ' of ':
                return self.筆.名(起, 迄二)
        return self.物(號)

    def 物(self, 號: str):
        if 號 in self.料.代:
            return self.筆.空('東西', int(self.料.代[號]['位']), self.料.代[號]['原字'])
        if 號 not in self.料.詞:
            raise _不懂(號 or '沒寫是什麼東西')
        return self.筆.名(*self.料.起迄(號))

def _字們(句: str, 要的) -> list:
    return [名字(m.start(), m[0]) for m in re.finditer('[A-Za-z]+', 句) if m[0].lower() in 要的]

def _每字們(料) -> list:
    出 = [名字(int(d['位']), d['原字']) for d in 料.數 if 查.數是(d, '每一個')]
    return 出 + [x for x in _字們(料.句, _每的字) if x.位 not in {y.位 for y in 出}]

def _在(位: str) -> str:
    return 位.rsplit('@', 1)[-1]

def _進出(寫, d) -> None:
    if _在(d['依據']) in 寫.容量的:
        return
    if d['留下'] or d['情形'] not in _算數的:
        raise _不懂(f"{d['動']} {('留下幾個' if d['留下'] else d['情形'])}")
    料, 動 = (寫.料, 寫.料.動.get(d['動號']))
    if not 動:
        raise _不懂(d['動'])
    if int(_在(d['依據']) or -1) in 寫.做的x:
        return
    數 = next((n for n in 料.數 if n['位'] == _在(d['依據'])), None)
    if 數 is None and d['值'] != '1':
        raise _不懂(d['值'])
    if 料.詞.get(d['去'], {}).get('型別') in ('東西', '容器') and 料.誰(d['去'], '屬'):
        raise _不懂(f"{d['動']} 到自己的東西裡，算不算換手")
    一個 = d['值'] == '1' and d['物'][:1] in ('人', '動') and (數 is None or 數['原字'].lower() in ('a', 'an'))
    if 一個 and 數:
        寫.用過.add(int(數['位']))
    if d['來'] in 料.代 and 料.誰(d['動號'], '共'):
        寫.用字(_合計的字, '合起來')
    寫.筆.寫('移轉', 寫.人(d['來']), 寫.人(d['去']), 寫.筆.空('東西') if d['物'] == '沒寫' else 寫.一包(d['物']), 寫.數(數) if 數 and (not 一個) else 寫.就一個(d['物'], 數), 角色=d['動'].replace(' ', '·'), 依=寫.再一筆(數) if 數 else ())
    for x in 料.誰(d['動號'], '主'):
        if x in 料.詞 and x not in (d['來'], d['去'], d['物']):
            寫.筆.用到('動手的人', *料.起迄(x))
    for m in 料.修:
        if m['號'] == d['動號'] and m['位'] and (m['修'].lower() in d['動'].split()):
            寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))

def _有(寫, d) -> None:
    料, 號 = (寫.料, d['號'].split('@')[0])
    數 = next((n for n in 料.數 if n['位'] == d['數位'].split('@')[0]), None)
    if 數 is None:
        raise _不懂(d['名'] or d['值'])
    if int(數['位']) in 寫.用過:
        return
    if _哪一個的數(料, d):
        寫.用過.add(int(數['位']))
        寫.筆.用到('哪一個', int(數['位']), int(數['位']) + len(數['原字']))
        寫.用字(('more',) if d['情形'] == '又' else (), '又一個')
        return
    if d['情形'] == '裡':
        _佔(寫, 號, 數)
        return
    if d['情形'] == '省' and 料.動 and any((r['誰'] == 號 and r['角色'] == '受' and (料.類.get(r['號']) == '有') for r in 料.角)):
        _手上(寫, 號, 寫.筆.空('東西'), 數)
        return
    if d['情形'] != '有':
        raise _不懂(f"{數['原字']} 是「{d['情形']}」")
    拿的 = 數['跟'] if d['單位'] and 數['跟'] in 料.詞 else 號
    _手上(寫, 拿的, 寫.筆.名(料.起迄(拿的)[0], 料.起迄(號)[1]) if 拿的 != 號 else 寫.一包(號), 數)

def _手上(寫, 號, 物, 數) -> None:
    料 = 寫.料
    if (帶著 := _帶在身上(料, 號)):
        寫.筆.寫('量', 寫.人(帶著[1]), 物, 寫.數(數), 角色='持有', 時=寫.時 or '沒說')
        寫.用字(('with', 'in', 'into', 'to'), '帶著')
        for x in 料.詞.values():
            if x['型別'] == '地方':
                寫.筆.用到('地方、時候', int(x['位']), int(x['位']) + len(x['原字']))
        return
    事 = [(r['號'], r['角色']) for r in 料.角 if r['誰'] == 號 and (r['角色'] == '受' or (r['角色'] == '帶' and 料.動.get(r['號'], {}).get('原形') in _起頭))]
    if len(事) != 1 or 料.動.get(事[0][0], {}).get('情形') not in _算數的:
        raise _不懂(數['原字'])
    (動, 色), 類 = (事[0], 料.類.get(事[0][0]))
    主 = 料.誰(動, '主')
    if len(主) > 1 and 類 == '有' and 料.誰(動, '共'):
        寫.筆.寫('加總', 寫.數(數), [(寫.人(k), 物) for k in 主], 角色='持有', 時=寫.時 or '沒說')
        寫.用字(_合計的字, '合起來')
        return
    if len(主) > 1:
        raise _不懂('好幾個人一起有')
    if 色 == '受' and 類 in ('做', '移動') and 主 and (主[0] in {**料.詞, **料.代}):
        if 料.詞.get(號, {}).get('型別') == '容器':
            raise _不懂(f"{料.動[動]['原字']} 容器，裡面的怎麼變")
        v = 料.動[動]
        寫.筆.寫('做量', 寫.人(主[0]), v['原字'], 物.字.replace(' ', '·'), 寫.數(數), 角色='做·合計' if 數['值'] == 'x' and 料.誰(動, '共') else '做', 依=(名字(int(v['位']), v['原字']), 物))
        return
    if 色 == '受' and len(主) == 1 and (箱 := 料.放進(動)):
        幾個 = 料.跟的數(箱[0])
        if 料.誰(箱[0], '屬') or (幾個 and (not 查.數是(幾個, '一個'))):
            raise _不懂(f"{料.動[動]['原字']} 進哪一個、還算不算他的")
        起, 迄 = 料.起迄(箱[0])
        if any((m['號'] == 箱[0] and m['修'].lower() == 'empty' for m in 料.修)):
            起 = int(料.詞[箱[0]]['位'])
        寫.筆.寫('移轉', 寫.人(主[0]) if 主[0] in 料.代 or 料.會做事(主[0]) else '外', 寫.筆.名(起, 迄), 物, 寫.數(數), 角色=料.動[動]['原字'])
        寫.用字(('empty',), '空的')
        if 主[0] in 料.詞:
            寫.筆.用到('做的人', *料.起迄(主[0]))
        return
    if 色 == '受' and 類 not in ('有', '是'):
        raise _不懂(數['原字'])
    剩 = bool(料.誰(動, '剩'))
    先 = any(({**料.詞, **料.字}.get(x, {}).get('原字', '').lower() in 查.用處的字('一開始') for x in 料.誰(動, '時')))
    今 = any(({**料.詞, **料.字}.get(x, {}).get('原字', '').lower() in 查.用處的字('現在') for x in 料.誰(動, '時')))
    時 = '起初' if 色 == '帶' or 先 or _介紹他(料, 動) else '現在' if 剩 or 今 else 寫.時 or '沒說'
    寫.筆.寫('量', 寫.人(主[0] if 主 else ''), 物, 寫.數(數), 角色='剩下' if 剩 else '持有', 時=時)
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

def _有一些(寫) -> None:
    料 = 寫.料
    for 數 in 料.數:
        if 數['值'] == 'some' and int(數['位']) not in 寫.用過 and (數['跟'] in 料.詞) and any((r['誰'] == 數['跟'] and r['角色'] == '受' and (料.類.get(r['號']) == '有') for r in 料.角)):
            _手上(寫, 數['跟'], 寫.物(數['跟']), 數)

def _手上的錢(寫) -> None:
    for 數 in 寫.料.數:
        if int(數['位']) not in 寫.用過 and 數['跟'] in 寫.料.詞 and (寫.料.詞[數['跟']]['型別'] == '錢'):
            事 = [r['號'] for r in 寫.料.角 if r['誰'] == 數['跟'] and r['角色'] in ('受', '帶')]
            if _帶在身上(寫.料, 數['跟']) or (len(事) == 1 and (寫.料.類.get(事[0]) == '有' or 寫.料.動.get(事[0], {}).get('原形') in _起頭)):
                _手上(寫, 數['跟'], 寫.物(數['跟']), 數)

def _大小(寫, d) -> None:
    料 = 寫.料
    if (位 := _在(d['依據'])).isdigit() and int(位) in 寫.用過:
        寫.用字(_尺寸的字, '哪一種尺寸')
        return
    if d['哪種'] == '合重' and d['誰'] in 料.詞 and (數 := next((n for n in 料.數 if n['位'] == 位 and n['跟'] in 料.詞), None)):
        寫.筆.寫('率', 寫.數(數), 寫.物(d['誰']), 寫.物(數['跟']), 寫.筆.空('數'), 角色='合起來')
        if (幾 := 料.跟的數(d['誰'])) and int(幾['位']) not in 寫.用過:
            寫.筆.寫('量', 寫.筆.空('人'), 寫.物(d['誰']), 寫.數(幾), 角色='持有')
        return
    if d['哪種'] in ('年紀', '重') and d['誰'] in {**料.詞, **料.代} and (d['冪'] == '1') and (d['何時'] in ('現在', '沒說')) and ((料.詞.get(d['誰']) or {'單複': '單'})['單複'] == '單'):
        數 = next((n for n in 料.數 if n['位'] == _在(d['依據']) and n['跟'] in 料.詞), None)
        if 數 is None:
            raise _不懂(d['值'])
        寫.筆.寫('量', 寫.人(d['誰']), 寫.物(數['跟']), 寫.數(數), 角色='持有')
        寫.用字(('old',), '年紀')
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
    寫.筆.寫('尺寸', 寫.人(d['誰']), d['哪種'], 單.字.replace(' ', '_'), 寫.數(數), 角色='尺寸', 依=(單,))
    寫.用字(_尺寸的字, '哪一種尺寸')

def _每(寫, 底號, 物, 數, 依) -> None:
    寫.每過 = True
    可能是人 = 底號 in 寫.料.代 and any((r['誰'] == 底號 and r['角色'] == '主' and (寫.料.類.get(r['號']) == '有') for r in 寫.料.角))
    寫.用字(tuple(查.用處的字('值多少')), '值多少')
    現金 = 底號 in 寫.料.詞 and 查.是現金(寫.料.詞[底號]['原形']) and 查.用處的字('值多少') & {x['原形'] for x in 寫.料.字.values()}
    寫.筆.寫('率', 寫.筆.空('數'), 寫.筆.空('誰或什麼', int(寫.料.代[底號]['位']), 寫.料.代[底號]['原字']) if 可能是人 else 寫.一包(底號), 物, 寫.數(數), 角色='每一個·裝' if 現金 else '每一個', 依=(*依, *_每字們(寫.料)))

def _鈔票(寫) -> None:
    for 號 in 寫.料.詞:
        if (額 := 寫.料.面額(號)) and int(額['位']) not in 寫.用過 and 寫.用過:
            元 = next((d for d in 寫.料.字.values() if int(額['位']) <= int(d['位']) < 寫.料.起迄(號)[1] and (d['原字'] == '$' or '錢' in 文法部件.型別(d['原字'].lower()))), None)
            if 元 is None:
                raise _不懂(f"{額['原字']} 是什麼錢")
            起 = int(元['位'])
            寫.筆.寫('率', 寫.筆.空('數'), 寫.物(號), 寫.筆.名(起, 起 + len(元['原字'])), 寫.數(額), 角色='每一個·裝')

def _每份(寫, d) -> None:
    if d['怎麼'] == '沒說':
        return
    料, 物號 = (寫.料, d['物號'].split('@')[0])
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
    數 = 料.跟的數(物號)
    if 數 is None:
        raise _不懂(d['值'])
    _每(寫, 底號, 寫.物(物號), 數, ())

def _價(寫, d) -> None:
    料 = 寫.料
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 數 is not None and int(數['位']) in 寫.用過:
        return
    if d['時候'] not in ('', '成交') or 數 is None or 數['跟'] not in 料.詞:
        raise _不懂(d['元'])
    底, 錢 = (d['東西號'], 寫.物(數['跟']))
    if d['每']:
        底 = next((r['誰'] for r in 料.角 if r['號'] == 數['跟'] and r['角色'] == '每'), '')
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
    _每(寫, 底, 錢, 數, ())

@lru_cache(1)
def _分的動詞() -> frozenset:
    from 詞網帳 import wn
    return frozenset((x for 義 in ('divide.v.01', 'share.v.01', 'share.v.02') for x in wn.synset(義).lemma_names()))

def _比較(寫, d) -> None:
    料, 行 = (寫.料, 比.看得到的(寫.料.行))
    if d.get('動') not in 行.動:
        raise _不懂('比誰 那一行沒寫')
    處 = lambda x: (行.動[x['動']]['位'], min((int(p) for p in x['數位'].split()), default=0))
    try:
        x = 比.照卡(行, d)
        寫.比到 = _寫比較(寫, 行, d['動'], x, (寫.比到, min((處(y)[0] if 處(y)[0] > 處(d)[0] else 處(y)[1] for y in 料.桌.取('比誰') if 處(y) > 處(d)), default=10 ** 9)))
    except 比.缺 as e:
        raise _不懂(str(e)) from e
    寫.用過 |= {int(n['位']) for n in 料.數 if not n['值'][:1].isdigit() and n['怎麼跟'] == '其中' and (n['跟'] in (d['物號'], d['物乙號'], d['甲號'], d['乙號']))}
    if any((r['號'] == d['動'] or r['誰'] == d['物號'] for r in 料.角 if r['依據'].startswith('前面那個'))):
        寫.用字(('who', 'that', 'which'), '比較')

def _哪天的字() -> set:
    from 讀者寫行 import 字表
    return {*字表()['哪天的字']}

def _寫比較(寫, 行, 動, x, 界) -> int:
    表, 動卡, 筆 = (比.字表(), 行.動[動], 寫.筆)

    def 數(v):
        if v.位 in 寫.用過:
            raise _不懂(f'{v.字} 要入帳兩次')
        寫.用過.add(v.位)
        return 數字(v.位, v.字, str(v))
    字 = lambda n: 名字(n.位, n.字)
    人 = lambda n: 筆.空('人') if n is None else 筆.空('人', n.位, n.字) if n.代 else 字(n)
    值們 = x.值 if isinstance(x.值, tuple) else (x.值,)
    用們 = [n for n in (x.甲, x.乙, x.物, x.物乙, *值們) if n is not None]
    位們 = {n.位 for n in 用們} | {動卡['位']}
    時, 天, 後天 = _比的時候(寫, 行, 筆, 動)
    甲 = 人(x.甲)
    if x.物乙 is not None:
        if x.型 == '倍差' or x.用 != '有':
            raise _不懂('還沒有寫法：兩樣東西比的不是有幾個')
        筆.寫('比物', 甲, 字(x.物), 字(x.物乙), x.型, 數(x.值), 角色='持有', 時=時)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    那天 = x.乙 if x.乙 is not None and (not x.乙.代) and any((c['型'] == '時間' and c['位'] == x.乙.位 for c in 行.卡.values())) else 後天 if x.乙 is None else None
    趟 = _比一趟(行, 動, x) if 那天 is None else None
    if 趟:
        x = x._replace(物=趟, 用=動卡['原'])
    elif (法 := _比屬性(寫, 行, 動, x, 天)) is not None:
        法(甲, 字, 人, 數, 時)
        return _比的交代(行, 筆, 動, 用們, 位們, 界)
    elif x.用 in {*表['屬性多'].values(), *表['屬性名'].values()} - {'年齡', '重'}:
        raise _不懂(f'還沒有寫法：比屬性 {x.用}')
    if 那天 is not None:
        if 天 is None or not {*那天.lower().split()} & _哪天的字():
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
    if 天 is not None and (not (自己 and x.用 != '有')):
        raise _不懂(f'還沒有寫法：兩個時間比 {天.字}')
    進出 = not 趟 and x.用 not in ('有', '年齡', '重') and 每句出事實._方向().get(動卡['字'].lower())
    乙 = 筆.空('人', 天.位, 天.字) if 自己 and x.乙 is None and 進出 else 甲 if 自己 and x.乙 is None and (x.用 not in ('有', '年齡', '重')) and (not 趟) else 筆.空('人', 天.位, 天.字) if 自己 and x.乙 is None else 甲 if 自己 else 人(x.乙)

    def 物():
        屬字 = next(((行.字位[k], w) for k, w in 行.字.items() if 比.原級(w) in {**表['屬性多'], **表['屬性少']}), ()) if x.用 in ('年齡', '重') else ()
        return 字(x.物) if x.物 is not None else 筆.空('東西', *屬字)
    if x.型 == '倍差':
        if x.用 not in ('有', '年齡', '重'):
            raise _不懂(f"還沒有寫法：{動卡['字']} 比幾倍再多幾個")
        筆.寫('比倍差', 甲, 乙, 物(), *map(數, 值們), 角色='持有', 時=時)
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
    if 另外的 or (x.乙.代 and x.甲.代 and (x.乙.lower() == x.甲.lower())) or x.乙.lower() == 'it':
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
        寫.筆.寫('做量', 寫.人(d['誰']), 動['原字'], 量.字.replace(' ', '·'), 寫.數(x), 角色='做', 依=(名字(int(動['位']), 動['原字']), 量))
        寫.做的x.add(int(x['位']))

def _量的(寫, 單):
    from 事實_做量 import _換成
    料, 內 = (寫.料, 寫.料.誰(單['號'], '內'))
    短 = 名字(int(單['位']), 料.照原句({**單}))
    if len(內) != 1 or 內[0] not in 料.詞 or _換成(單['原形']):
        return 短
    起, 迄 = 料.起迄(內[0])
    return 名字(短.位, 料.句[短.位:迄]) if 料.句[短.位 + len(短.字):起] == ' of ' else 短

def _趟(寫, d) -> None:
    料, 動 = (寫.料, 寫.料.動.get(d['動']))
    if not 動 or d['情形'] not in _算數的 or d['誰'] not in {**料.詞, **料.代} or (d['哪種'] not in ('快', '久', '遠')):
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
        raise _不懂('只說幾次')
    數們 = [n for n in 料.數 if d['值'] in (n['值'], _當作的數 if n['值'] == 'x' else n['值']) and n['跟'] in 料.詞 and (料.詞[n['跟']]['原形'] == d['單位']) and (int(n['位']) not in 寫.用過)]
    if len(數們) != 1:
        raise _不懂(d['值'])
    單 = {**料.詞[數們[0]['跟']]}
    量 = _量的(寫, 單)
    單['原字'] = 量.字
    誰, 做, 依 = (寫.人(d['誰']), 動['原字'], [名字(int(動['位']), 動['原字']), 名字(int(單['位']), 單['原字']), *寫.再一筆(數們[0])])
    if d['哪種'] != '快':
        寫.筆.寫('做量', 誰, 做, 單['原字'].replace(' ', '·'), 寫.數(數們[0]), 角色='做·合計' if 數們[0]['值'] == 'x' and 料.誰(d['動'], '共') else '做', 依=tuple(依))
        return
    底 = [t for t in 料.詞.values() if t['原形'] == d['每'] and int(t['位']) > int(單['位']) and (料.跟的數(t['號']) is not 數們[0]) and ((n := 料.跟的數(t['號'])) is None or n['原字'].lower() in ('a', 'an', *_每的字))]
    if d['每幾'] != '1':
        底 = [t for t in 料.詞.values() if t['原形'] == d['每'] and any((n['跟'] == t['號'] and n['值'] == d['每幾'] for n in 料.數))]
    if len(底) != 1:
        raise _不懂(f"每 {d['每幾']} {d['每']}")
    性質 = {}
    if (幾 := next((n for n in 料.數 if d['每幾'] != '1' and n['跟'] == 底[0]['號'] and (n['值'] == d['每幾'])), None)):
        寫.數(幾)
        性質 = {'每幾': 寫.筆.名(int(幾['位']), int(幾['位']) + len(幾['原字']))}
    if 次:
        寫.數(次)
        性質 = {'幾次': 寫.筆.名(int(次['位']), int(次['位']) + len(次['原字']))}
        寫.用字(('times',), '幾次')
    寫.筆.寫('做率', 誰, 做, 單['原字'].replace(' ', '·'), 料.照原句(底[0]), 寫.數(數們[0]), 角色='做', 依=(*依, 名字(int(底[0]['位']), 料.照原句(底[0])), *_每字們(料)), 性質=性質)
    if not 料.誰(d['動'], '比'):
        寫.用字(查.用處的字('又一份'), '再一筆')
    寫.每過 = True
    類 = 料.類.get(d['動'])
    if 類 == '做出' and (not 料.會做事(d['誰'])) and (單['型別'] != '錢'):
        raise _不懂(f"機器 {動['原字']}，是多了還是用掉")
    向 = ('外', 誰) if 類 in _得 else (誰, '外') if 類 in _失 else None
    if (箱 := 料.放進(d['動'])):
        內 = 料.誰(單['號'], '內')
        物 = 寫.筆.名(料.起迄(單['號'])[0], 料.起迄(內[0])[1]) if len(內) == 1 and 內[0] in 料.詞 else 寫.物(單['號'])
        寫.筆.寫('做流', 誰, 做, 物, '外' if d['誰'] in 料.詞 and (not 料.會做事(d['誰'])) else 誰, 寫.人(箱[0]), 角色='流進', 依=(依[0],))
        return
    if 向 and 單['號'] in 料.誰(d['動'], '受') and (單['型別'] != '時間'):
        寫.筆.寫('做流', 誰, 做, 寫.一包(單['號']), *向, 角色='流進' if 向[0] == '外' else '流出', 依=(依[0],))

def _成(寫, d) -> None:
    料, 號 = (寫.料, d['誰的'].split('@')[0])
    數 = 料.跟的數(號)
    if 數 is None:
        raise _不懂(d['值'])
    if d['怎麼'] == '佔':
        _佔(寫, 號, 數)
        return
    主 = 料.誰(d['動'], '主')
    if d['怎麼'] != '拿走' or len(主) != 1 or 料.動.get(d['動'], {}).get('情形') not in _算數的:
        raise _不懂(數['原字'])
    到 = 料.誰(d['動'], '到')
    if len(到) > 1:
        raise _不懂('給了好幾個人')
    if d['值'] == '1' and 查.數是(數, '全部'):
        寫.用過.add(int(數['位']))
        值, 底 = (數字(int(數['位']), 數['原字'], '1'), '現在')
    else:
        值, 底 = (寫.數(數), '')
    物 = 寫.物(號)
    if 號 in 料.詞 and (剩 := next((m for m in 料.修 if m['號'] == 號 and m['位'] and (m['修'].lower() in 查.用處的字('其餘'))), None)):
        物, 底 = (寫.筆.名(int(料.詞[號]['位']), 料.起迄(號)[1]), '現在')
        寫.筆.用到('剩下的', int(剩['位']), int(剩['位']) + len(剩['修']))
    寫.筆.寫('取分', 寫.人(主[0]), 寫.人(到[0]) if 到 else '外', 物, 值, 底 or 寫.筆.空('底', int(數['位']), 數['原字']), 角色='拿走幾分之幾')

def _佔(寫, 號, 數) -> None:
    料 = 寫.料
    動 = next((r['號'] for r in 料.角 if r['誰'] == 號 and r['角色'] == '主' and (料.類.get(r['號']) == '是')), '')
    樣, 屬 = (料.誰(動, '樣'), 料.誰(號, '屬'))
    if len(樣) != 1 or 樣[0] not in {**料.詞, **料.字} or 料.動[動]['情形'] not in _算數的:
        raise _不懂(數['原字'])
    寫.筆.寫('份', 寫.人(屬[0] if 屬 else ''), 寫.物(號), 寫.筆.名(*料.字起迄(樣[0])), 寫.數(數), 角色='佔一份')

def _容量(寫, d) -> None:
    料 = 寫.料
    數 = next((n for n in 料.數 if n['位'] == d['數位']), None)
    if 數 is None:
        raise _不懂(d['值'])
    物 = 寫.物(數['跟']) if d['物'] == '空' else 寫.筆.名(料.起迄(數['跟'])[0], 料.起迄(d['物'])[1])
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
    單, 幾 = (寫.筆.名(*料.起迄(數['跟'])), 料.跟的數(d['甲']))
    寫.筆.寫('尺寸', 寫.物(d['甲']), '實長', 單.字, 寫.數(數), 角色='尺寸', 依=(單, *([寫.數(幾)] if 幾 else [])))
    寫.用字(('apart', 'distance', 'between'), '離多遠')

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
    依, 趟 = ([名字(int(動['位']), 動['原字'])], '無')
    if (數 := next((n for x in 料.誰(d['動'], '受') for n in 料.數 if n['跟'] == x and n['值'] == str(d['幾趟'])), None)):
        趟 = 寫.數(數)
        寫.容量的.add(數['位'])
    if str(d['幾趟']) != '1' and (not 數):
        raise _不懂('來回幾趟')
    底 = '無'
    if 每:
        底 = 料.照原句(料.詞[每[0]])
        依 += [名字(int(料.詞[每[0]]['位']), 底), *_每字們(料)]
        寫.每過 = True
    寫.筆.寫('去回', 寫.人(d['誰']), 動['原字'], 寫.人(從[0]) if 從 else '無', 寫.人(去[0]) if 去 else '無', 趟, 底, 角色='走', 依=tuple(依))
    for x in 料.誰(d['動'], '受'):
        寫.筆.用到('來回', *料.起迄(x))
    for x in (*從, *去):
        for 主 in 料.誰(x, '屬'):
            v = 料.詞.get(主) or 料.代[主]
            寫.筆.用到('誰的', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字(('back',), '回來')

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
_會 = {'容量': _容量, '找錢': _找錢, '來回': _來回, '趟': _趟, '相距': _相距, '成': _成, '進出': _進出, '每份': _每份, '價': _價, '大小': _大小, '比較': _比較, '有': _有}
_不用管 = ('清', '憑', '疑種', '比誰', '集', '筆', '沒用', '不懂', '沒乘', '乘', '除', '整', '種', '共', '份', '帶')

def _錢換手了(料, 疑: str) -> bool:
    d0, 筆們 = (語.拆(疑)[1], [*料.桌.取('進出'), *({'物': n['跟'], '動號': t['動']} for t in 料.桌.取('趟') if t.get('哪種') == '久' for n in 料.數 if n['值'] == 'x' and n['跟'] in 料.誰(t['動'], '受'))])
    號們 = {*d0['號'].split()}
    if d0['寫的'] != '價錢' or any((d['怎麼連'] == '若' for d in 語.取欄(料.行, '連'))):
        return False
    return any((d['物'] in 號們 and 號們 <= {d['物'], d['動號']} for d in 筆們))

def _沒說到(寫, v) -> bool:
    料, 號 = (寫.料, v['號'])
    if 料.類.get(號) in ('有', '是') or any((號 in (d.get('動號'), d.get('動')) for 種 in ('進出', '趟', '成', '大小') for d in 料.桌.取(種))):
        return False
    有數 = {n['跟'] for n in 料.數 if int(n['位']) in 寫.用過}
    的 = [r for r in 料.角 if r['號'] == 號]
    return any((r['角色'] == '受' for r in 的)) and (not any((r['誰'] in 有數 or r['角色'] == '每' for r in 的)))

def _要管(行: str) -> bool:
    return 語.種類(行) not in _不用管 and (not (語.種類(行) == '空' and 語.拆(行)[1]['缺'] == '跟誰比'))

def _入帳(寫) -> None:
    桌 = 寫.料.桌
    _這段時間做多少(寫)
    for 種, 做 in _會.items():
        for 筆 in 桌.取(種):
            做(寫, 筆 if 種 != '比較' else {**next((x for x in 桌.取('比誰') if x['第幾筆'] == str(桌.取('比較').index(筆) + 1)), {}), **筆})
_目標不寫 = frozenset({'not', 'never', 'no', 'if', 'least', 'only', 't'}) | 查.用處的字('每一個')

def _目標(寫) -> bool:
    料 = 寫.料
    數們 = [n for n in 料.數 if not 查.數是(n, '一個')]
    if len(數們) != 1 or 數們[0]['怎麼跟'] != '幾個' or 數們[0]['跟'] not in 料.詞 or 語.取欄(料.行, '連') or any((d['角色'] in ('每', '比', '剩') for d in 料.角)):
        return False
    數, 號 = (數們[0], 數們[0]['跟'])
    做 = [k for k, v in 料.動.items() if 號 in 料.誰(k, '受') and len(料.誰(k, '主')) == 1 and (v['原形'] == 'need' and v['情形'] in _算數的 or v['情形'] in ('打算', '必須'))]
    if len(做) != 1 or any((v['情形'] in ('沒做', '不會') for v in 料.動.values())) or _字們(料.句, _目標不寫):
        return False
    v, 類 = (料.動[做[0]], 料.類.get(做[0]))
    又 = [x for x in _字們(料.句, 查.用處的字('又一份') | {'still'})]
    if 又 and 數['值'] != 'x' or (not 又 and 數['值'] == 'x') or (v['原形'] == 'need' and any((k != 做[0] and 料.誰(k, '受') and (料.動[k]['情形'] == '發生') for k in 料.動))):
        return False
    主 = 料.誰(做[0], '主')[0]
    if any((r['寫的'] != '價錢' and {做[0], 號, 主} & {*r['號'].split()} for r in 語.取欄([x for _, _, x in 料.桌.疑們 if 語.種類(x) == '疑'], '疑'))):
        return False
    做什麼 = '有' if v['原形'] == 'need' or 類 in ('有', '拿到') or (料.詞[號]['型別'] == '錢' and 類 not in _失) else v['原字']
    寫.筆.寫('目標', 寫.人(主) if 主 in 料.代 or 料.會做事(主) else 寫.物(主), 寫.一包(號), 寫.數(數), 做什麼, 角色=('還差·做掉' if 類 in _失 or (類 == '做' and 做什麼 != '有') else '還差') if 數['值'] == 'x' else '要', 依=(名字(int(v['位']), v['原字']),))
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
    起 = next((x.位 for x in _字們(料.句, ('to', 'for', 'in')) if x.位 == 尾 + 1), None)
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

def _讀幾支(寫) -> list:
    種們 = [r.split('｜') for _, _, r in 寫.料.桌.行]
    if (壞 := next((x for x in 種們 if x[0] == '不懂'), None)):
        raise _不懂(壞[2])
    if (外 := ({語.種類(r) for _, _, r in 寫.料.桌.行 if _要管(r)} - {*_會, '疑'})):
        raise _不懂('、'.join(sorted(外)))
    _入帳(寫)
    return _旁的話(寫) if 寫.用過 else []

def _旁的話(寫) -> list:
    for d in 語.取欄(寫.料.行, '旁'):
        寫.筆.用到('旁的話', int(d['位']), int(d['位']) + len(d['原字']))
    return list(dict.fromkeys(寫.筆.行們))

def 讀(句: str, 只開=None) -> list:
    import 描述入口
    料 = _料(句, 只開)
    寫 = _寫(料)
    if not 料.說數量():
        if 只開 is None and any((v['原形'] in _分的動詞() for v in 料.動.values())):
            return 寫.筆.不懂('跟誰分，還不會記帳')
        return []
    try:
        if 只開 is not None:
            return _讀幾支(寫)
        if _目標(寫):
            return _旁的話(寫)
        if (疑 := next((r for _, _, r in 料.桌.疑們 if r.startswith('疑') and (not 寫.說過時候(r)) and (not 料.在旁邊(語.拆(r)[1]['號'])) and (not _是回來(料, r)) and (not (料.桌.取('容量') and '這麼多' in r)) and (not _錢換手了(料, r))), None)):
            raise _不懂(語.拆(疑)[1]['為什麼'])
        行們 = [(語.種類(r), r) for _, _, r in 料.桌.行 if _要管(r)]
        if (外 := next((k for k, _ in 行們 if k not in _會 and k not in ('變價', '疑')), None)):
            raise _不懂(f'「{外}」還不會記帳')
        if (照做 := next((v['原字'] for k, v in 料.動.items() if v['原形'] == 'do' and v['情形'] in _算數的 and (not 料.誰(k, '受'))), None)):
            raise _不懂(f'{照做}，照誰做一樣的事')
        共的 = [r['號'] for r in 料.角 if r['角色'] == '共']
        if 共的 and (not any((d['值'] == 'x' for d in 料.數))) and any((料.類.get(v) in ('有', '是') and any((k in 料.代 or 料.詞[k]['單複'] == '多' for k in 料.誰(v, '主') if k in {**料.代, **料.詞} and k not in 料.誰(v, '受'))) for v in 共的)):
            raise _不懂('合起來有多少，還不會記帳')
        if (趟 := [d for d in 料.桌.取('趟') if d['哪種'] == '快']) and 料.桌.取('進出'):
            raise _不懂(f"另一件是不是也每 {趟[0]['每']}")
        _入帳(寫)
        _手上的錢(寫)
        _鈔票(寫)
        _有一些(寫)
        if any((d['依據'] != '題目' for d in 料.桌.取('帶'))):
            raise _不懂('「帶」還不會記帳')
        if [d for d in 料.桌.取('變價') if d['數位'] == '' or int(d['數位']) not in 寫.用過]:
            raise _不懂('「變價」還不會記帳')
        if (剩 := [d['原字'] for d in 料.數 if int(d['位']) not in 寫.用過 and d['怎麼跟'] != '編號' and (not 查.數是(d, '一個')) and (not (寫.每過 and 查.數是(d, '每一個')))]):
            raise _不懂(剩[0])
    except _不懂 as e:
        return 寫.筆.不懂(str(e))
    if 寫.用過 and (漏 := next((v for v in 料.動.values() if _沒說到(寫, v) and (not 料.在旁邊(v['號']))), None)):
        return 寫.筆.不懂(漏['原字'])
    if not 寫.用過 and (not 料.桌.取('進出')) and (not 料.桌.取('來回')):
        return []
    if not {w.lower() for d in (*料.詞.values(), *料.字.values()) for w in [d['原字']]} & 查.鈔票():
        寫.用字(查.鈔票(), '鈔票')
    for v in 料.動.values():
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    for a, b in 料.旁:
        寫.筆.用到('放一邊', a, b)
    if any((r['依據'] == '前面那個名詞' for r in 料.角)):
        寫.用字(('who', 'which', 'that'), '前面那個')
    if any((r['角色'] == '剩' for r in 料.角)):
        寫.用字(('left', 'remaining', 'remain', 'remains'), '剩下')
    if any((r['角色'] == '共' for r in 料.角)):
        for x in _字們(句, _合計的字):
            寫.筆.用到('合起來', x.位, x.位 + len(x.字))
    if 料.桌.取('進出') and (not 料.桌.取('比較')):
        寫.用字(('more',), '再一筆')
    for x in _字們(句, _現在的字):
        寫.筆.用到('時候', x.位, x.位 + len(x.字))
    if len(寫.時話) == 1:
        寫.筆.用到('時候', 寫.時話[0][0], 寫.時話[0][0] + len(寫.時話[0][1]))
    if (m := re.search('\\bin all\\b', 句)):
        寫.筆.用到('合起來', m.start(), m.end())
    _哪一個(寫)
    人們 = [v for v in 料.詞.values() if v['號'].startswith('人')]
    for r in 料.角:
        if r['角色'] == '屬' and r['誰'] in 料.代 and (len(人們) == 1 or 料.是主人的(r)) and (料.代[r['誰']]['原字'].lower() in ('his', 'her')):
            寫.筆.用到('自己的', int(料.代[r['誰']]['位']), (尾 := (int(料.代[r['誰']]['位']) + len(料.代[r['誰']]['原字']))))
            for x in 料.字.values():
                if x['原形'] == 'own' and int(x['位']) == 尾 + 1:
                    寫.筆.用到('自己的', 尾 + 1, 尾 + 1 + len(x['原字']))
        if r['角色'] in ('處', '時') and r['誰'] in 料.詞:
            寫.筆.用到('地方、時候', *料.起迄(r['誰']))
    return _旁的話(寫)
