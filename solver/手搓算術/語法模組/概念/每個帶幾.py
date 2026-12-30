# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
from functools import lru_cache
import 數詞
import 螺旋語 as 語
import 集合表
from 基本.查 import 字的用處, 用處的字, 數是, 查行
from 概念 import 有一群

class 不懂(Exception):
    pass

def 照中文(題: str) -> str:
    import re
    物們 = ('枝 {} 元的筆', '本 {} 元的簿子', '個 {} 元的杯子', '頂 {} 元的帽子')
    幣 = re.findall('(\\d+) ?[個枚張] ?(\\d+) ?元(?:的)?(?:硬幣|銅板|紙鈔|鈔票)', 題)
    if not 1 <= len(幣) <= len(物們) or len(re.findall('\\d+', 題)) != 2 * len(幣) or len({b for _, b in 幣}) != len(幣) or (not re.search('(?:一共|總共|共|合起來|^小?[^，。桌]{1,3}有|，[^，。]{1,3}有)[^，。]{0,3}(?:幾|多少)(?:塊錢|元|錢)[^，。]*？$', 題.strip())) or re.search('花|用|給|買|換|拿|丟|掉|放|存了|剩|還|又|再', 題):
        return 題
    return f"小明買 {'和 '.join((f'{n} ' + 物.format(b) for (n, b), 物 in zip(幣, 物們)))}，一共要付幾元？"

def _欄(行們, 種):
    return 語.取欄(行們, 種)

def _根(字: str) -> str:
    import 詞形
    w = 字.lower()
    return 詞形.幹(w) or w

@lru_cache(None)
def _是一種(小, 大) -> bool:
    from 常識 import 集合
    r = 集合.屬於(小, 大)
    return r['種'] == '答' and r['值'] == 1 and (r['方式'] == '類')

@lru_cache(None)
def _每件(種, 部):
    import 份與整體
    import 單位換算
    if (v := 份與整體._每件(種, 部)):
        return F(v)
    a, b = (單位換算.單位(種), 單位換算.單位(部))
    return F(a.factor) / F(b.factor) if a and b and (a.dim == b.dim) and (a.canon != b.canon) and _硬幣(種) else None

@lru_cache(None)
def _硬幣(名) -> bool:
    return 名 not in ('cent', 'dollar') and _是一種(名, 'coin')

@lru_cache(None)
def _身上的(名) -> bool:
    from 常識 import 集合
    return 集合.屬性名(名) != 名 or 名 == 'head'

def _有零件(種) -> bool:
    return any((_每件(種, b) for b in ('leg', 'wheel')))

@lru_cache(None)
def _總稱(名, 種們: tuple) -> bool:
    from 詞網帳 import wn
    根們 = {x.name() for x in wn.synsets(名, 'n')[:2]}
    return all((_是一種(k, 名) for k in 種們)) or bool(根們 & {'item.n.01', 'item.n.03', 'thing.n.01', 'object.n.01', 'article.n.01', 'article.n.02', 'creature.n.01'})

class 名詞:

    def __init__(self, 號, 名, 位, 迄, 修, 幾, 每):
        self.號, self.名, self.位, self.迄, self.修, self.幾, self.每 = (號, 名, 位, 迄, frozenset(修), 幾, 每)
_再一個 = 用處的字('又一份') - {'more'}
_不分種 = 用處的字('每一個', '全部', '指前面那個', '沒說幾個', '比多少') | {'both', 'own', 'one', 'only', 'just', 'exactly', 'other', 'new', 'different'}

class 句(查行):

    def __init__(self, 行們, k):
        super().__init__(行們)
        self.k, self.詞們, 合過 = (k, [], set())
        for d in sorted((d for d in self.全部('詞') if d['位'] != ''), key=lambda d: int(d['位'])):
            跟 = self.數.get(d['號'], [])
            幾 = [n for n in 跟 if (n['怎麼跟'] == '幾個' or (n['怎麼跟'] == '合起來' and n['位'] not in 合過)) and _是數(n['值']) and (not 數是(n, '一個'))]
            合過 |= {n['位'] for n in 跟 if n['怎麼跟'] == '合起來'}
            w = 名詞(d['號'], _根(d['原形']), int(d['位']), int(d['位']) + len(d['原字']), set(), F(幾[0]['值']) if 幾 else None, any((數是(n, '每一個') for n in 跟)))
            w.約 = next((x for n in 幾[:1] if (x := 有一群.不剛好(self, n))), '')
            w.修數 = [n['值'] for n in 跟 if n['怎麼跟'] == '修']
            w.修 = frozenset([_根(m['修']) for m in self.修.get(d['號'], []) if m['修'].lower() not in _不分種] + w.修數)
            w.修 |= {_根(x['原形']) for h in self.誰(d['號'], '屬') for x in self.全部('詞', 號=h) if x['單複'] == '多'}
            w.多, w.冠, w.零 = (d['單複'] == '多', any((數是(n, '一個') for n in 跟)), any((n['值'] in ('0', 'no', 'none') for n in 跟)))
            w.專 = d['原字'][:1].isupper() and (not d['屬於'])
            if w.幾 == 1 and (not w.多) and (幾[0]['原字'] != '1') and (not (幾[0]['原字'].lower() not in 數詞.冠 and (self.誰(d['號'], '每') or d['型別'] == '錢'))):
                w.幾 = None
            self.詞們.append(w)
        self.有 = {w.號: w for w in self.詞們}
        self.提 = {d['號']: d['怎麼'] for d in self.全部('提到')}
        self.問 = [n['跟'] for n in self.全部('數') if n['值'] == 'x']
        self.分數 = any((n['乘'] or '/' in n['值'] for n in self.全部('數')))
        self.漏數 = [n['原字'] for n in self.全部('數') if _是數(n['值']) and n['跟'] not in self.有 and (not any((r['角色'] in ('時', '處') for r in self.全部('角', 誰=n['跟']))))]
        self.搬走 = {h for a, 類 in self.類.items() if 類 in ('交出去', '用掉', '用錢換出去') for h in self.誰(a, '受')}
        self.有者 = {h for a, 類 in self.類.items() if 類 == '有' for h in self.誰(a, '主')}

    def 同事(self, w) -> list:
        return [(r['角色'], self.有[r['誰']]) for a in dict.fromkeys((x['號'] for x in self.全部('角', 誰=w.號))) if a in self.類 for r in self.角.get(a, []) if r['誰'] in self.有 and r['誰'] != w.號]

    def 並(self, w) -> list:
        角 = {(r['號'], r['角色']) for r in self.全部('角', 誰=w.號)}
        沒說幾個 = lambda x: any(('沒說幾個' in 字的用處(n['原字'].lower()) or n['值'] == 'number' for n in self.數.get(x.號, [])))
        return [x for x in self.詞們 if x.位 > w.位 and x.幾 is None and (not 沒說幾個(x)) and 角 & {(r['號'], r['角色']) for r in self.全部('角', 誰=x.號)}]

def _是數(v) -> bool:
    return v.replace('.', '', 1).isdigit()

def 讀全(行們們: list) -> list:
    們 = [句(x, k) for k, x in enumerate(行們們, 1)]
    try:
        return _讀(們)
    except 不懂 as e:
        return [語.行('不懂', '每個帶幾', str(e), '')] if _歸我(們) else []

def _歸我(們) -> bool:
    try:
        配 = {(k.名, k.修, b.名) for s in 們 for k, b in _配每(s) if k.名 != b.名}
    except 不懂:
        配 = set()
    if any((sum((x[2] == b for x in 配)) >= 2 for *_, b in 配)):
        return True
    部們 = {w.名 for s in 們 for w in s.詞們 if _身上的(w.名)}
    if len({w.名 for s in 們 for w in s.詞們 if w.多 and _硬幣(w.名)}) >= 2:
        return True
    return any((len({w.名 for s in 們 for w in s.詞們 if w.多 and w.名 not in 部們 and _每件(w.名, b)}) >= 2 for b in 部們))

def _標的價(s, w):
    錢們 = [s.有[h] for a, 類 in s.類.items() for 物角, 錢角 in ([('受', '價')] if 類 in ('用錢換出去', '用錢換進來') else [('主', '受'), ('主', '樣')] if 類 == '是' else []) if w.號 in s.誰(a, 物角) for h in s.誰(a, 錢角) if h in s.有 and h.startswith('錢') and (s.有[h].幾 is not None)]
    return 錢們[0] if len(錢們) == 1 else None

def _算在價裡(w, 們) -> bool:
    return any((x.名 in ('price', 'cost', 'total', 'bill') and s.k > 0 and (not x.多) for s in 們 for x in s.詞們 if any((x.號 in s.誰(a, '主') for a, 類 in s.類.items() if 類 != '是'))))

def _後面說的是他(們, s, w) -> bool:
    for t in 們[s.k:]:
        if any((d['原字'].lower() in ('he', 'she') for d in t.全部('代'))):
            return all((d['號'] == w.號 and x.k == s.k for x in 們[:t.k] for d in x.全部('詞') if d['型別'] == '人'))
    return False

def _冠當每(們):
    中 = []
    for s in 們:
        for w in s.詞們:
            if w.幾 is not None or w.每:
                continue
            帶 = [s.有[h] for h in s.誰(w.號, '帶') if h in s.有 and s.有[h].幾 is not None]
            if any((w.號 in s.誰(a, '主') for a, 類 in s.類.items() if 類 != '是' and any((h.startswith('錢') for 色 in ('受', '價') for h in s.誰(a, 色))))):
                continue
            if w.冠 and (not w.多) and (s.型別(w.號) == '人') and _後面說的是他(們, s, w):
                continue
            if w.冠 and (not w.多):
                中 += [(w, x, '冠') for 色, x in s.同事(w) if x.幾 is not None and 色 in ('受', '樣', '量', '價') and (x.名 != w.名) and (x.位 > w.位) and (not x.號.startswith('度量') or (色 == '受' and 有一群._能裝(w.名)))]
            elif w.多 and 帶:
                中.append((w, 帶[0], '帶'))
            elif w.多 and (價 := _標的價(s, w)):
                中.append((w, 價, '帶'))
    for w, b, 種 in 中:
        if len({(x.名, x.修) for x, y, z in 中 if y.名 == b.名 and z == 種}) >= 2:
            w.每, w.配 = (True, b)

def _配每(s) -> list:
    出, 用 = ([], set())

    def 加(k, b):
        if b.號 not in 用 or all((x.號 != k.號 for x, y in 出 if y.號 == b.號)):
            出.append((k, b))
            用.add(b.號)
    for r in s.全部('角', 角色='每'):
        if r['號'] in s.有 and r['誰'] in s.有 and (s.有[r['號']].幾 is not None):
            加(s.有[r['誰']], s.有[r['號']])
    for w in s.詞們:
        if w.每 and any((m['修'].lower() in _再一個 for m in s.修.get(w.號, []))):
            raise 不懂(f'第一個 {w.名} 跟後面的不一樣，不是每一個都帶一樣多')
        if w.每:
            帶 = getattr(w, '配', None) or next((x for _, x in s.同事(w) if x.幾 is not None and (not x.每) and (x.名 != w.名) and (x.號 not in 用)), None) or next((s.有[h] for h in s.誰(w.號, '帶') if h in s.有 and s.有[h].幾 is not None), None)
            if 帶:
                加(w, 帶)
    for a in s.類:
        if any((h not in s.有 for h in s.誰(a, '每'))):
            受 = [s.有[h] for 色 in ('受', '樣', '量', '價', '到') for h in s.誰(a, 色) if h in s.有 and s.有[h].幾 is not None and (h not in 用)]
            主 = [s.有[h] for h in s.誰(a, '主') if h in s.有] or [s.有[h] for h in s.誰(a, '受') if h in s.有 and s.有[h] not in 受]
            if 受 and (not 主) and all((any((h in s.有 and s.有[h].幾 is not None for h in s.誰(x.號, '內'))) for x in 受)):
                continue
            if 受 and (not 主):
                raise 不懂(f'{受[0].幾} {受[0].名} 是每一個什麼的')
            for k in 主 if len(受) == 1 else []:
                加(k, 受[0])
    for w in s.詞們:
        for h in s.誰(w.號, '內') if w.多 else []:
            if h in s.有 and s.有[h].幾 is not None and (h not in 用):
                加(w, s.有[h])
    部名 = {b.名 for _, b in 出}
    for w in s.詞們:
        if w.多 and 部名 and all((x.號 != w.號 for x, _ in 出)) and (w.名 not in 部名):
            同 = [x for 色, x in s.同事(w) if x.名 in 部名 and x.幾 is not None and (x.號 not in 用) and (色 in ('受', '樣', '量', '價', '到')) and (x.位 > w.位)]
            if len(同) == 1:
                加(w, 同[0])
    for w in s.詞們:
        if len(w.修數) == 1 and (單 := next((m for m in sorted(w.修) if m in ('cent', 'dollar', 'point', 'page')), None)):
            x = 名詞(w.號, 單, w.位, w.迄, [], F(w.修數[0]), False)
            出.append((w, x))
    return 出

class 種表:

    def __init__(self):
        self.們 = []

    def 加(self, w):
        if self.找(w) is None:
            self.們.append((w.名, w.修))

    def 找(self, w):
        同 = [k for k in self.們 if k[0] == w.名]
        中 = [k for k in 同 if k[1] == w.修] or [k for k in 同 if k[1] and k[1] <= w.修 or (w.修 and w.修 <= k[1])]
        if len(中) == 1:
            return 中[0]
        return 同[0] if len(同) == 1 and (not (同[0][1] and w.修)) else None

    def 字(self, k):
        return '_'.join([*sorted(k[1]), k[0]]) if sum((x[0] == k[0] for x in self.們)) > 1 else k[0]

def _說全部(名, 全名) -> bool:
    return sum((x != 名 and _是一種(x, 名) for x in 全名)) >= 2

def _讀(們) -> list:
    _冠當每(們)
    配 = [(s, *x) for s in 們 for x in _配每(s)]
    if any((s.分數 for s in 們)):
        raise 不懂('有幾分之幾，歸群和份')
    if (漏 := [n for s in 們 for n in s.漏數]):
        raise 不懂(f'{漏[0]} 不知道是幾個什麼')
    if any((s.全部('角', 角色='比') for s in 們)):
        raise 不懂('有比較，歸比較')
    if any((s.型別(r['誰']) == '時間' for s in 們 for r in s.全部('角', 角色='每'))):
        raise 不懂('每段時間做幾個，歸率')
    if any((類 in ('拿到', '交出去', '用掉', '用錢換出去', '用錢換進來') and s.誰(a, '每') for s in 們 for a, 類 in s.類.items())):
        raise 不懂('每個人又拿到、又給出去，歸移轉')
    全名 = {w.名 for s in 們 for w in s.詞們}
    部名 = {b.名 for _, _, b in 配}
    配 = [(s, k, b) for s, k, b in 配 if k.名 not in 部名 and (not _身上的(k.名)) and (not _說全部(k.名, 全名))]
    表, 帶 = (種表(), {})
    for s, k, b in 配:
        表.加(k)
    for s, k, b in 配:
        if 帶.setdefault((表.找(k), b.名), b.幾) != b.幾:
            raise 不懂(f'{k.名} 帶幾說了兩次')
    部們 = {b for _, b in 帶} | {w.名 for s in 們 for w in s.詞們 if w.幾 is not None and _身上的(w.名)}
    錢們 = {w.名 for s in 們 for w in s.詞們 if w.幾 is not None and w.號.startswith('錢') and (not _硬幣(w.名))}
    用掉的 = {(b.號, s.k) for s, _, b in 配}
    if not 帶:
        for s in 們:
            for w in s.詞們:
                if _身上的(w.名) or w.名 in 錢們 or (not w.多):
                    continue
                if any((_每件(w.名, b) for b in 部們 | 錢們)) or (not 部們 | 錢們 and w.幾 is not None and (_有零件(w.名) or _硬幣(w.名))):
                    表.加(名詞(w.號, w.名, w.位, w.迄, [], w.幾, w.每))
    else:
        for s in 們:
            for w in s.詞們:
                if w.多 and w.名 not in 部們 and (not _身上的(w.名)) and any((_每件(w.名, b) for b in 部們)) and (表.找(w) is None) and (not any((k[0] == w.名 for k in 表.們))):
                    表.加(w)
    表.們 = [k for k in 表.們 if not any((j[0] != k[0] and _是一種(j[0], k[0]) for j in 表.們))]
    種 = 表.們
    if len(種) < 2:
        raise 不懂('看不出哪幾種放在一起')
    if any((表.找(w) is None and w.多 and (w.幾 is None) and any((m['修'].lower() == 'other' for m in s.修.get(w.號, []))) and any((表.找(x) for x in [*s.並(w), *(y for y in s.詞們 if w in s.並(y))])) for s in 們 for w in s.詞們)):
        raise 不懂('還有別種，沒說是什麼')
    名們 = [表.字(k) for k in 種]
    主們 = {w.名 for s in 們 for w in s.詞們 if w.號 in s.有者 and w.號.startswith(('人', '地方', '容器')) and (表.找(w) is None) and any((表.找(x) for x in s.詞們))}
    if len(主們) > 1:
        raise 不懂(f"是誰的，說了不只一個：{'、'.join(sorted(主們))}")
    if any((w.零 and 表.找(w) for s in 們 for w in s.詞們)):
        raise 不懂('說了沒有其中一種')
    專們 = [專 for s in 們 if (專 := {w.名 for w in s.詞們 if w.專 and w.號 in {h for a in s.類 for h in s.誰(a, '主') + s.誰(a, '處')}}) and any((w.幾 is not None for w in s.詞們))]
    if any((a - b and b - a for a in 專們 for b in 專們)):
        raise 不懂('說了不只一個人或地方')
    算到 = lambda w: w.幾 is not None and (表.找(w) or w.名 in 部們 | 錢們 or _總稱(w.名, tuple((k[0] for k in 種))))
    if (粗 := next((w for s in 們 for w in s.詞們 if w.約 and 算到(w)), None)):
        raise 不懂(f'{粗.約} {粗.幾} {粗.名}，不是剛好這麼多')
    if (另 := next((w for s in 們 for w in s.詞們 if ('另外' in s.提.values() or any((m['修'].lower() in _再一個 for 們2 in s.修.values() for m in 們2))) and 算到(w)), None)):
        raise 不懂(f'{另.幾} {另.名} 是另外的')
    for s in 們:
        for w in s.詞們:
            if 表.找(w) and any((n['怎麼跟'] == '其中' and n['值'] not in ('0', 'no', 'none', 'number') for n in s.數.get(w.號, []))) and any((x.名 in 部們 or x.名 in 錢們 or _身上的(x.名) for _, x in s.同事(w))):
                raise 不懂(f'有幾個 {w.名} 帶的跟別的不一樣')
    說過幾個, 說過 = (0, False)
    if (單 := next((w for s in 們 for d in s.全部('並列') if (同 := [s.有[h] for h in d['號們'].split('、') if h in s.有]) and any((表.找(x) for x in 同)) for w in 同 if w.冠 and (not w.多) and (w.幾 is None) and (not 表.找(w)) and (not s.誰(w.號, '內'))), None)):
        raise 不懂(f'還有一個 {單.名}')
    for s in 們:
        動到 = {h for a, 類 in s.類.items() if 類 in ('拿到', '交出去', '用掉', '用錢換出去', '用錢換進來', '移動') for h in s.誰(a, '主') + s.誰(a, '受')}
        if 說過幾個 and any((w.幾 is not None and w.號 in 動到 and 算到(w) and (w.名 not in 部們) for w in s.詞們)):
            raise 不懂('後來又有進出')
        換手 = {h for a, 類 in s.類.items() if 類 == '用錢換出去' or (類 in ('交出去', '拿到', '用掉') and '空' in s.誰(a, '主')) for h in s.誰(a, '受')}
        if 說過 and any((w.幾 is not None and w.號 in 換手 and 表.找(w) for w in s.詞們)):
            raise 不懂('後來又有進出')
        說過 |= any((w.幾 is not None and 算到(w) and ((w.號, s.k) not in 用掉的) for w in s.詞們))
        說過幾個 += any((w.幾 is not None and 算到(w) and (w.名 not in 部們) and ((w.號, s.k) not in 用掉的) for w in s.詞們))
    前次 = {}
    for s in 們:
        for w in s.詞們:
            if w.幾 is not None and w.名 not in 部名 and (k := 表.找(w)):
                if k in 前次 and (not (前次[k] == w.幾 and s.提.get(w.號) == '前面的')):
                    raise 不懂(f'{w.名} 有幾個說了兩次')
                前次[k] = w.幾
    出 = [語.行('種', k) for k in 名們] + [語.行('帶', 表.字(a), b, v, '題目') for (a, b), v in 帶.items()]
    共同 = {k[0] for k in 種} if len({k[0] for k in 種}) == 1 else set()
    未, 有總 = ([], False)
    有價 = all((any(((k, b) in 帶 for b in 錢們)) for k in 種))
    for s in 們:
        for w in s.詞們:
            k = 表.找(w) if w.名 not in 部們 else None
            if w.幾 is None or (w.號, s.k) in 用掉的:
                continue
            if any(((集合表.運算詞(v['原形']) or {}).get('運算') in ('加入', '離開') for v in s.動們 if v['號'] in {r['號'] for r in s.全部('角', 誰=w.號, 角色='主')})):
                raise 不懂(f'{w.幾} 個 {w.名} 是後來進出的')
            if any((h in s.有 and 表.找(s.有[h]) is None and (h != w.號) for r in [{'號': w.號}, *s.全部('角', 誰=w.號)] for h in s.誰(r['號'], '每'))):
                raise 不懂(f'{w.幾} {w.名} 是每一次的，不是一共')
            if k is not None:
                if w.號 in s.搬走 and _欄(出, '共'):
                    raise 不懂('後來又有進出')
                誰 = [k, *(x for x in (表.找(y) for y in s.並(w)) if x and x != k)]
                出.append(語.行('共', '個', w.幾, ' '.join(map(表.字, 誰))))
            elif w.名 in 部們 | 錢們:
                事 = [r for r in s.全部('角', 誰=w.號) if r['號'] in s.類]
                if w.名 in 錢們 and 有價 and any((r['角色'] == '受' for r in 事)) and (not any((h in s.有 and (not _算在價裡(s.有[h], 們)) for r in 事 for 色 in ('為', '處') for h in s.誰(r['號'], 色)))):
                    出.append(語.行('共', w.名, w.幾, ' '.join(名們)))
                    continue
                if any((r['角色'] == '主' and s.誰(r['號'], '樣') for r in 事)) or any((r['角色'] == '受' and s.類[r['號']] not in ('有', '是') and (not any((h in s.有 and 表.找(s.有[h]) for h in s.誰(r['號'], '主')))) for r in 事)):
                    raise 不懂(f'{w.幾} {w.名} 說的是其中幾個怎麼了')
                主 = {表.找(x) for 色, x in s.同事(w) if 色 == '主'} - {None}
                出.append(語.行('共', w.名, w.幾, ' '.join(map(表.字, 主 if len(主) == 1 else 種))))
            elif w.名 in 共同 or _總稱(w.名, tuple((k[0] for k in 種))):
                if w.號 in s.搬走 and _欄(出, '共'):
                    raise 不懂('後來又有進出')
                有總 = True
                出.append(語.行('共', '個', w.幾, ' '.join(名們)))
            else:
                未.append((s, w))
    if len(未) == 1 and (not 有總) and (sum((1 for x in 未[0][0].詞們 if 表.找(x) and x.位 > 未[0][1].位)) >= 2):
        出.append(語.行('共', '個', 未.pop()[1].幾, ' '.join(名們)))
    if 未:
        raise 不懂(f'{未[0][1].幾} {未[0][1].名} 沒有去處')
    for b in sorted({d['部'] for d in _欄(出, '共')} - {'個'}):
        for k in 種:
            if (k, b) not in 帶 and (v := (_換錢(帶, k, b) or _每件(k[0], b))):
                出.append(語.行('帶', 表.字(k), b, v, '常識'))
    return 出

def _換錢(帶, 種, 部):
    import 單位換算
    for (k, b), v in 帶.items():
        x, y = (單位換算.單位(b), 單位換算.單位(部))
        if k == 種 and x and y and (x.dim == y.dim):
            return v * F(x.factor) / F(y.factor)
    return None
