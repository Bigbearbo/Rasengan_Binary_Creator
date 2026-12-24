# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 文法部件
import 螺旋語 as 語
from 基本 import 查
from 讀者寫行 import 一句, 名字, 數字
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

class _料:

    def __init__(self, 句: str):
        import 接基本行
        from . import 傳行
        self.句, self.行 = (句, list(接基本行.基本行(句)))
        發 = [語.改(x, 值=_當作的數) if 語.種類(x) == '數' and 語.拆(x)[1]['值'] == 'x' else x for x in self.行]
        self.桌 = 傳行.傳([句], 基本們=[發])
        取 = lambda 種: 語.取欄(self.行, 種)
        self.詞 = {d['號']: d for d in 取('詞') if d['位'] != ''}
        self.代 = {d['號']: d for d in 取('代')}
        self.字 = {d['號']: d for d in 取('字') if d['位'] != ''}
        self.動 = {d['號']: d for d in 取('動') if d['位'] != ''}
        self.類 = {d['號']: d['類'] for d in 取('類')}
        self.角, self.數, self.修 = (取('角'), [d for d in 取('數') if d['位'] != ''], 取('修'))

    def 說數量(self) -> bool:
        return bool(self.桌.取('進出')) or any((d['原字'].lower() not in ('a', 'an', 'the') for d in self.數)) or bool(re.search('\\d', self.句)) or any((類 in _得 + _失 for 類 in self.類.values())) or any((d['角色'] == '比' for d in self.角)) or bool(查.用處的字('其餘', '全部', '比多少', '又一份') & {w.lower() for w in re.findall('[A-Za-z]+', self.句)})

    def 誰(self, 動, 色) -> list:
        return [d['誰'] for d in self.角 if d['號'] == 動 and d['角色'] == 色]

    def 是主人的(self, 屬) -> bool:
        return any((d['誰'] == 屬['號'] and d['角色'] == '受' and (self.類.get(d['號']) in _失) and (len(self.誰(d['號'], '主')) == 1) for d in self.角)) or not any((k.startswith('人') for k in self.詞))

    def 起迄(self, 號) -> tuple:
        d = self.詞[號]
        迄, 起 = (int(d['位']) + len(d['原字']), int(d['位']))
        for m in sorted(((int(m['位']), m['修']) for m in self.修 if m['號'] == 號 and m['位'] and ('量詞' not in m.values())))[::-1]:
            if m[0] + len(m[1]) == 起 - 1 and m[1].lower() not in _比的字 and (not (m[1].lower() == 'another' and any((x['物'] == 號 and x['值'] == '1' for x in self.桌.取('進出'))))):
                起 = m[0]
        return (起, 迄)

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
        self.比過 = set()
        self.時話 = [(m.start(), m[0]) for 話 in _時候的話 for m in re.finditer(f'\\b{話}\\b(?! of)', 料.句, re.I)]
        self.時 = _時候的話[self.時話[0][1].lower()] if len(self.時話) == 1 else ''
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
        if d['原字'].lower() in ('a', 'an') or (n is not None and n.值 is None and (d['原字'].lower() in 查.用處的字('沒說幾個'))):
            return self.筆.空('數', 位, d['原字'])
        if n is None or n.值 is None:
            raise _不懂(d['原字'])
        return n

    def 就一個(self, 號, 數=None):
        位, 字 = (int(數['位']), 數['原字']) if 數 else next(((int(m['位']), m['修'] if int(m['位']) else m['修'].capitalize()) for m in self.料.修 if m['號'] == 號 and m['修'].lower() == 'another'), (int(self.料.詞[號]['位']), self.料.詞[號]['原字']))
        return self.筆.空('數', 位, 字)

    def 再一筆(self, 數) -> tuple:
        m = re.search('\\banother $', self.料.句[:int(數['位'])], re.I)
        return (名字(m.start(), self.料.句[m.start():m.start() + 7]),) if m else ()

    def 用字(self, 們, 說: str) -> None:
        for x in _字們(self.料.句, 們):
            self.筆.用到(說, x.位, x.位 + len(x.字))

    def 人(self, 號: str):
        料 = self.料
        if 號 in ('外', '空', '沒寫', ''):
            return '外' if 號 == '外' else self.筆.空('人')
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
    if 色 == '受' and 類 == '做' and 主 and (主[0] in {**料.詞, **料.代}):
        if 料.詞.get(號, {}).get('型別') == '容器':
            raise _不懂(f"{料.動[動]['原字']} 容器，裡面的怎麼變")
        v = 料.動[動]
        寫.筆.寫('做量', 寫.人(主[0]), v['原字'], 物.字.replace(' ', '·'), 寫.數(數), 角色='做', 依=(名字(int(v['位']), v['原字']), 物))
        return
    if 色 == '受' and 類 == '放' and (len(主) == 1) and (len((箱 := 料.誰(動, '處'))) == 1) and (料.詞.get(箱[0], {}).get('型別') == '容器'):
        幾個 = 料.跟的數(箱[0])
        if 料.誰(箱[0], '屬') or (幾個 and (not 查.數是(幾個, '一個'))):
            raise _不懂(f"{料.動[動]['原字']} 進哪一個、還算不算他的")
        起, 迄 = 料.起迄(箱[0])
        if any((m['號'] == 箱[0] and m['修'].lower() == 'empty' for m in 料.修)):
            起 = int(料.詞[箱[0]]['位'])
        寫.筆.寫('移轉', 寫.人(主[0]), 寫.筆.名(起, 迄), 物, 寫.數(數), 角色=料.動[動]['原字'])
        寫.用字(('empty',), '空的')
        return
    if 色 == '受' and 類 not in ('有', '是'):
        raise _不懂(數['原字'])
    剩 = bool(料.誰(動, '剩'))
    先 = any(({**料.詞, **料.字}.get(x, {}).get('原字', '').lower() in 查.用處的字('一開始') for x in 料.誰(動, '時')))
    時 = '起初' if 色 == '帶' or 先 else '現在' if 剩 else 寫.時 or '沒說'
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
    寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(底號), 物, 寫.數(數), 角色='每一個', 依=(*依, *_每字們(寫.料)))

def _每份(寫, d) -> None:
    if d['怎麼'] == '沒說':
        return
    料, 物號 = (寫.料, d['物號'].split('@')[0])
    if d['怎麼'] != '裝' or d['底幾個'] != '1' or d['每多久']:
        raise _不懂(f"每 {d['底']}")
    底號 = d['底號'].split('@')[0]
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
    _每(寫, 底, 錢, 數, ())

@lru_cache(1)
def _分的動詞() -> frozenset:
    from 詞網帳 import wn
    return frozenset((x for 義 in ('divide.v.01', 'share.v.01', 'share.v.02') for x in wn.synset(義).lemma_names()))

def _比較(寫, d) -> None:
    料 = 寫.料
    if d['型'] not in ('差', '倍', '倍差') or (d['型'] == '倍差' and (d['物乙'] or not d['乙'] or d['用'] not in ('', '有'))):
        raise _不懂(d['型'])
    if not d['乙'] and (not d['物乙']) and (d['甲號'] not in 料.詞 or 料.詞[d['甲號']]['型別'] != '人' or d['用'] != '有' or (d['型'] == '差' and (not str(d['值']).startswith('-')))):
        raise _不懂('跟誰比沒說')
    if (少 := [k for k, 號 in (('甲', '甲號'), ('乙', '乙號'), ('物', '物號'), ('物乙', '物乙號')) if d[k] and (not d[號])]):
        raise _不懂(f'{d[少[0]]} 是哪一個，不知道')
    數們 = [n for 位 in d['數位'].split() for n in 料.數 if n['位'] == 位]
    if len(數們) != (2 if d['型'] == '倍差' else 1) or any((int(n['位']) in 寫.用過 for n in 數們)):
        raise _不懂('比的數不只一個')
    動 = 料.動.get(d['動'])
    類 = 料.類.get(d['動'])
    事 = {}
    if d['用'] not in ('', '有'):
        if not 動 or 動['情形'] not in _算數的 or 類 not in (*_得, *_失, '做') or d['物乙']:
            raise _不懂(f"{d['型']} {d['用']}")
        事 = {'事': 寫.筆.名(int(動['位']), int(動['位']) + len(動['原字']))}
    數 = 寫.數(數們[0])
    寫.用過 |= {int(n['位']) for n in 料.數 if not n['值'][:1].isdigit() and n['怎麼跟'] == '其中' and (n['跟'] in (d['物號'], d['物乙號'], d['甲號'], d['乙號']))}
    差 = 寫.數(數們[1]) if d['型'] == '倍差' else None
    if str(d['差'] if 差 else d['值']).startswith('-'):
        from 讀者寫行 import 少 as 變少
        數, 差 = (數, 變少(差)) if 差 else (變少(數), None)
    if d['物乙']:
        if d['甲號'] != d['乙號']:
            raise _不懂('人和東西都不一樣')
        寫.筆.寫('比物', 寫.人(d['甲號']), 寫.物(d['物號']), 寫.物(d['物乙號']), d['型'], 數, 角色='持有')
    elif 差:
        寫.筆.寫('比倍差', 寫.人(d['甲號']), 寫.人(d['乙號']), 寫.物(d['物號']) if d['物'] else 寫.筆.空('東西'), 數, 差, 角色='持有')
    elif 類 == '做' and 事:
        物 = 寫.物(d['物號'])
        寫.筆.寫('比做量', 寫.人(d['甲號']), 事['事'].字, 寫.人(d['乙號']), 物.字.replace(' ', '·'), d['型'], 數, 角色='做', 依=(事['事'], 物))
    else:
        寫.筆.寫('比較', 寫.人(d['甲號']), 寫.人(d['乙號']), 寫.物(d['物號']) if d['物'] else 寫.筆.空('東西'), d['型'], 數, 角色=d['型'], 性質=事, 時=寫.時 or '沒說', 依=tuple(_字們(料.句, ('number', 'amount'))))
    子句 = any((r['號'] == d['動'] or r['誰'] == d['物號'] for r in 料.角 if r['依據'].startswith('前面那個')))
    寫.用字((*_比的字, 'does', 'did', 'do', 'number', 'amount', *(('who', 'that', 'which') if 子句 else ())), '比較')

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
    單['原字'] = 料.照原句(單)
    誰, 做, 依 = (寫.人(d['誰']), 動['原字'], [名字(int(動['位']), 動['原字']), 名字(int(單['位']), 單['原字']), *寫.再一筆(數們[0])])
    if d['哪種'] != '快':
        寫.筆.寫('做量', 誰, 做, 單['原字'], 寫.數(數們[0]), 角色='做', 依=tuple(依))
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
    寫.筆.寫('做率', 誰, 做, 單['原字'], 料.照原句(底[0]), 寫.數(數們[0]), 角色='做', 依=(*依, 名字(int(底[0]['位']), 料.照原句(底[0])), *_每字們(料)), 性質=性質)
    if not 料.誰(d['動'], '比'):
        寫.用字(查.用處的字('又一份'), '再一筆')
    寫.每過 = True
    類 = 料.類.get(d['動'])
    if 類 == '做出' and (not 料.會做事(d['誰'])):
        raise _不懂(f"機器 {動['原字']}，是多了還是用掉")
    向 = ('外', 誰) if 類 in _得 else (誰, '外') if 類 in _失 else None
    if 向 and 單['號'] in 料.誰(d['動'], '受') and (單['型別'] != '時間'):
        寫.筆.寫('做流', 誰, 做, 寫.物(單['號']), *向, 角色='流進' if 向[0] == '外' else '流出', 依=(依[0],))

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
    if d['乙'] != '互相' or 數 is None or 數['跟'] not in 料.詞 or (d['甲'] not in 料.詞):
        raise _不懂('從哪到哪多遠，還不會記帳')
    單, 幾 = (寫.筆.名(*料.起迄(數['跟'])), 料.跟的數(d['甲']))
    寫.筆.寫('尺寸', 寫.物(d['甲']), '實長', 單.字, 寫.數(數), 角色='尺寸', 依=(單, *([寫.數(幾)] if 幾 else [])))
    寫.用字(('apart', 'distance', 'between'), '離多遠')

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
_會 = {'容量': _容量, '找錢': _找錢, '趟': _趟, '相距': _相距, '成': _成, '進出': _進出, '每份': _每份, '價': _價, '大小': _大小, '比較': _比較, '有': _有}
_不用管 = ('清', '比誰', '集', '筆', '沒用', '不懂', '沒乘', '乘', '除', '整', '種', '共', '份', '帶')

def _錢換手了(料, 疑: str) -> bool:
    d0 = 語.拆(疑)[1]
    return d0['寫的'] == '價錢' and any(({d['物'], d['動號']} >= {*d0['號'].split()} for d in 料.桌.取('進出')))

def _沒說到(寫, v) -> bool:
    料, 號 = (寫.料, v['號'])
    if 料.類.get(號) in ('有', '是') or any((號 in (d.get('動號'), d.get('動')) for 種 in ('進出', '趟', '成', '大小') for d in 料.桌.取(種))):
        return False
    有數 = {n['跟'] for n in 料.數 if int(n['位']) in 寫.用過}
    的 = [r for r in 料.角 if r['號'] == 號]
    return any((r['角色'] == '受' for r in 的)) and (not any((r['誰'] in 有數 or r['角色'] == '每' for r in 的)))

def 讀(句: str) -> list:
    import 描述入口
    料 = _料(句)
    寫 = _寫(料)
    if not 料.說數量():
        if any((v['原形'] in _分的動詞() for v in 料.動.values())):
            return 寫.筆.不懂('跟誰分，還不會記帳')
        return []
    try:
        if (疑 := next((r for _, _, r in 料.桌.疑們 if r.startswith('疑') and (not 寫.說過時候(r)) and (not (料.桌.取('容量') and '這麼多' in r)) and (not _錢換手了(料, r))), None)):
            raise _不懂(語.拆(疑)[1]['為什麼'])
        行們 = [(k, r) for _, _, r in 料.桌.行 for k in [r.split('｜')[0]] if k not in _不用管]
        if (外 := next((k for k, _ in 行們 if k not in _會 and k not in ('變價', '疑')), None)):
            raise _不懂(f'「{外}」還不會記帳')
        if (照做 := next((v['原字'] for k, v in 料.動.items() if v['原形'] == 'do' and v['情形'] in _算數的 and (not 料.誰(k, '受'))), None)):
            raise _不懂(f'{照做}，照誰做一樣的事')
        共的 = [r['號'] for r in 料.角 if r['角色'] == '共']
        if 共的 and (not any((d['值'] == 'x' for d in 料.數))) and any((料.類.get(v) in ('有', '是') and any((k in 料.代 or 料.詞[k]['單複'] == '多' for k in 料.誰(v, '主') if k in {**料.代, **料.詞} and k not in 料.誰(v, '受'))) for v in 共的)):
            raise _不懂('合起來有多少，還不會記帳')
        if (趟 := [d for d in 料.桌.取('趟') if d['哪種'] == '快']) and 料.桌.取('進出'):
            raise _不懂(f"另一件是不是也每 {趟[0]['每']}")
        for 種, 做 in _會.items():
            for 筆 in 料.桌.取(種):
                d = 筆 if 種 != '比較' else {**next((x for x in 料.桌.取('比誰') if x['第幾筆'] == str(料.桌.取('比較').index(筆) + 1)), {}), **筆}
                做(寫, d)
        _手上的錢(寫)
        if any((d['依據'] != '題目' for d in 料.桌.取('帶'))):
            raise _不懂('「帶」還不會記帳')
        if [d for d in 料.桌.取('變價') if d['數位'] == '' or int(d['數位']) not in 寫.用過]:
            raise _不懂('「變價」還不會記帳')
        if (剩 := [d['原字'] for d in 料.數 if int(d['位']) not in 寫.用過 and (not 查.數是(d, '一個')) and (not (寫.每過 and 查.數是(d, '每一個')))]):
            raise _不懂(剩[0])
    except _不懂 as e:
        return 寫.筆.不懂(str(e))
    if 寫.用過 and (漏 := next((v for v in 料.動.values() if _沒說到(寫, v)), None)):
        return 寫.筆.不懂(漏['原字'])
    if not 寫.用過 and (not 料.桌.取('進出')):
        return []
    if not {w.lower() for d in (*料.詞.values(), *料.字.values()) for w in [d['原字']]} & 查.鈔票():
        寫.用字(查.鈔票(), '鈔票')
    for v in 料.動.values():
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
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
    人們 = [v for v in 料.詞.values() if v['號'].startswith('人')]
    for r in 料.角:
        if r['角色'] == '屬' and r['誰'] in 料.代 and (len(人們) == 1 or 料.是主人的(r)) and (料.代[r['誰']]['原字'].lower() in ('his', 'her')):
            寫.筆.用到('自己的', int(料.代[r['誰']]['位']), int(料.代[r['誰']]['位']) + len(料.代[r['誰']]['原字']))
        if r['角色'] in ('處', '時') and r['誰'] in 料.詞:
            寫.筆.用到('地方、時候', *料.起迄(r['誰']))
    return 寫.筆.行們
