# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 用處的字, 數是, 查行
from 概念 import 有一群
_剩 = 用處的字('其餘') | {'remain'}
_通稱 = {'member', 'group', 'batch', 'whole', 'total', 'entire', 'collection', 'one', 'ones'}
_不算樣 = 用處的字('每一個', '全部', '指前面那個', '沒說幾個') - {'entire', 'whole', 'any'} | {'exactly', 'only', 'just', 'both', 'own'}
_比多少 = 用處的字('比多少')
_沒說幾個 = 用處的字('沒說幾個') - {'any', 'much'}
_變動 = {'拿到', '交出去', '用掉', '移動', '做出', '用錢換進來', '用錢換出去'}
_度量 = ('度量', '時間', '錢')
_代全 = {w for w in json.loads((Path(__file__).resolve().parents[1] / '基本' / '登記.json').read_text(encoding='utf-8'))['整群後面才是除外']['整群'] if ' ' not in w} - 用處的字('每一個', '全部')

class 不懂(Exception):
    pass

class 缺一格(不懂):

    def __init__(self, 話, 料, h):
        super().__init__(話)
        c = 料.卡.get(h, {})
        self.行 = 語.行('空', f'{h}@{料.k}', '幾個', f"{c.get('原字', '')}@{c.get('位', '')}" if c else '', '群和份')

class 不歸我(不懂):
    pass

@lru_cache(None)
def _根(字: str) -> str:
    import 詞形
    w = 字.lower().replace('_', ' ')
    return (詞形.動詞原形(w) if w.endswith(('ed', 'ing')) else None) or 詞形.幹(w) or w

@lru_cache(None)
def _樣根(字: str) -> str:
    import 詞形
    w = 字.lower()
    查 = 詞形.查動詞(w) or {}
    return 查['原形'] if 查.get('形') in ('分', '過') and (not 查.get('多義')) and (查['原形'] != w) and (w not in _剩) else _根(字)
根, 通稱, 不算樣 = (_樣根, _通稱, _不算樣)

@lru_cache(None)
def _同源(a: str, b: str) -> bool:
    from 常識.兩半 import 相反
    短, 長 = sorted((a, b), key=len)
    if 相反(長, 短):
        return False
    return len(短) >= 5 and (長.startswith(短) or 長.endswith(短))

@lru_cache(None)
def _說樣子(字: str) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(字, 'a') or wn.synsets(字, 'n')) and (not wn.synsets(字, 'r'))

@lru_cache(None)
def _大類(大: str, 小: str) -> bool:
    from 詞網帳 import wn
    return 大 == 小 or _同源(大, 小) or any((x in p for x in wn.synsets(大, 'n')[:2] for y in wn.synsets(小, 'n')[:2] for p in y.hypernym_paths()))

@lru_cache(None)
def _泛指人(字: str) -> bool:
    from 詞網帳 import wn
    return any((x.name() in ('people.n.01', 'person.n.01') for x in wn.synsets(字, 'n')[:1]))

def 做這條的(條: str, 人: str) -> bool:
    import 詞形
    字 = 條.lower().split()[:1]
    return bool(字 and 人) and ' ' not in 人 and (not _泛指人(人)) and _做這件事的(詞形.動詞原形(字[0]) or 字[0], 人)

@lru_cache(None)
def _做這件事的(動: str, 人: str) -> bool:
    from 詞網帳 import wn
    return any((r.name().lower() == 人 for x in wn.synsets(動, 'v') for m in x.lemmas() for r in m.derivationally_related_forms()))

@lru_cache(None)
def _什麼人都可能是() -> frozenset:
    import json
    from pathlib import Path
    return frozenset((_根(w) for w in json.loads((Path(__file__).resolve().parents[1] / '字義.json').read_text(encoding='utf-8'))['不含']['什麼人都可能是']))

def _整數(v) -> bool:
    return v.isdigit() and int(v) > 1

class 看(查行):

    def __init__(self, 行們, k):
        super().__init__(行們)
        self.k = k
        self.形容 = {(d['號'], d['對誰']) for d in self.全部('連', 怎麼連='形容')}
        from 概念 import 幾成
        self.成 = {d['數位'].split('@')[0]: d for d in 語.取欄(幾成.讀(行們), '成')}
        self.場 = {}
        self.剩們 = [h for h in self.卡 if self._是剩(h)]

    def _是剩(self, h) -> bool:
        return _根(self.卡[h]['原形'] if '原形' in self.卡[h] else self.卡[h]['原字']) in _剩 and (not any((m['修'].lower() in _剩 for g, 們 in self.修.items() if g != h for m in 們 if m['位'] == self.卡[h]['位']))) or any((m['修'].lower() in _剩 for m in self.修.get(h, [])))

    def 名(self, h) -> str:
        return '' if self.是代(h) or h not in self.卡 or h.startswith('字') else _根(self.卡[h]['原形'])

    def 飾(self, h) -> set:
        return {_樣根(m['修']) for m in self.修.get(h, [])} - _剩 - _不算樣 - {''}

    def 沒有(self, h) -> bool:
        return any((數是(n, '沒有') for n in self.數.get(h, [])))

    def 意(self, h, 深=0) -> set:
        if h not in self.卡 or self.是代(h):
            return set()
        出 = {_根(self.卡[h].get('原形') or self.卡[h]['原字'])} | self.飾(h) | {n['值'] for n in self.數.get(h, []) if _整數(n['值'])}
        if 深 < 2:
            for r in self.角.get(h, []):
                if r['角色'] in ('內', '帶', '處', '屬') and r['誰'] != h:
                    出 |= self.意(r['誰'], 深 + 1)
        return 出 - _不算樣

    def 類們(self, h) -> set:
        return {self.類[r['號']] for r in self.全部('角', 誰=h) if r['號'] in self.類}

    def 事們(self, h) -> list:
        return list(dict.fromkeys((r['號'] for r in self.全部('角', 誰=h) if r['號'] in self.類 and r['角色'] in ('主', '受', '帶'))))

    def 比多少(self, 動=None) -> bool:
        for r in self.全部('角', 角色='比'):
            if 動 is not None and r['號'] != 動 or r['依據'] == 'like':
                continue
            樣 = [self.卡[x]['原字'].lower() for x in self.誰(r['號'], '樣') if x in self.卡]
            if self.類.get(r['號']) != '是' or not 樣 or any((w in _比多少 for w in 樣)) or any((數是(n, '比多少') for x in self.誰(r['號'], '樣') for n in self.數.get(x, []))):
                return True
        return False

    def 是場(self, 角, h) -> bool:
        位 = [int(n['位']) for n in self.數.get(h, []) if n['位']]
        return 角['角色'] == '處' and bool(位) and (int(self.卡[角['誰']].get('位') or 0) < min(位))

    def 說(self, 動, h) -> tuple:
        v = next((x for x in self.動們 if x['號'] == 動))
        字 = set() if self.類[動] in ('是', '有') and (_根(v['原形']) in ('be', 'have') or not v['原形'].isascii()) else {_根(v['原形'])}
        否, 場 = (v['情形'] in ('沒做', '不能'), set())
        for r in self.角.get(動, []):
            if r['誰'] == h or r['誰'] not in self.卡 or r['角色'] in ('每', '共', '剩') or (r['角色'] == '比' and r['依據'] != 'like'):
                continue
            if r['角色'] == '主' and self.是代(r['誰']):
                continue
            否 |= self.沒有(r['誰'])
            否 ^= r['角色'] == '不在'
            if self.是場(r, h):
                場 |= self.意(r['誰'])
            else:
                字 |= self.意(r['誰'])
        字 |= self.給誰用(動, h)
        字 |= {_樣根(m['修']) for m in self.修.get(動, [])} - _剩 - _不算樣 - {''}
        字 |= set().union(*(self.意(d['誰']) for d in self.全部('附') if d['號'] == 動 and d['介'] == 'by' and (d['誰'] in self.卡) and (not self.是人(d['誰']))))
        位 = int(v['位'] or 0)
        下 = min([int(x['位']) for x in self.動們 if int(x['位'] or 0) > 位], default=10 ** 6)
        from 常識 import 兩半
        字 |= {d['原形'] for d in self.全部('字') if 位 < int(d['位'] or 0) < 下 and any((d['原形'] in 對 for 對 in 兩半.表態()))}
        for x in self.全部('沒讀'):
            if x['號'] in self.卡 and x['號'] != h and (位 < int(self.卡[x['號']].get('位') or 0) < 下) and (not self.是代(x['號'])):
                字 |= self.意(x['號']) - _剩
        if not 字 - _不算樣:
            字 = 場
        elif 場:
            self.場[h] = self.場.get(h, set()) | 場 - _不算樣 - _剩
        return (字 - _不算樣, 否)

    def 給誰用(self, 動, h) -> set:
        if self.類.get(動) == '做':
            return set()
        return set().union(*(self.意(r['誰']) for r in self.角.get(h, []) if h in self.誰(動, '受') and self.誰(動, '主') and (self.誰(動, '主') != ['空']) and (r['角色'] == '到') and (r['依據'] == 'for') and (r['誰'] in self.卡) and (self.型別(r['誰']) not in _度量)))

    def 說怎麼做的(self, 動: str) -> bool:
        from 常識 import 兩半
        return any((兩半.是怎麼做的(m['修']) for m in self.修.get(動, [])))

    def 全字(self) -> set:
        return set().union(*(self.意(x) for x in self.卡 if self.卡[x].get('級') not in ('問', '的', '量詞')), {_根(v['原形']) for v in self.動們})

    def 從(self, n) -> tuple:
        for g in self.全部('群'):
            if g['數的位'] == n['位']:
                起, 迄 = (int(g['起']), int(g['迄']))
                字 = {_根(d.get('原形') or d.get('原字') or d['修']) for 種 in ('詞', '修', '動') for d in self.全部(種) if d['位'] != '' and 起 <= int(d['位']) < 迄}
                return (g['誰'], 字 - _不算樣 - _剩 - {'be', 'have'})
        for r in self.角.get(n['跟'], []):
            if r['角色'] == '內':
                return (r['誰'], self.意(r['誰']))
        return ('', set())

def _同一件事各有幾個(料: 看, n) -> bool:
    受 = {r['誰']: r['號'] for r in 料.全部('角', 角色='受')}
    位 = {v['號']: v['位'] for v in 料.全部('動')}
    何 = lambda 動: {(r['角色'], r['誰']) for r in 料.全部('角') if r['號'] == 動 and r['角色'] in ('時', '處', '到')}
    我 = 受.get(n['跟'])
    return 我 is not None and any((h != n['跟'] and 動 != 我 and (位.get(動) == 位.get(我)) and 何(動) and 何(我) and (何(動) != 何(我)) for h, 動 in 受.items()))

def _哪一邊(料: 看, h) -> tuple:
    from 基本.共用 import 表 as 登記表
    動們 = {r['號'] for r in 料.全部('角', 誰=h, 寫的='那裡有') if r['角色'] == '受'}
    for r in 料.全部('角', 寫的='那裡有'):
        if r['號'] in 動們 and r['誰'] in 料.卡 and (r['角色'] == '處' or (r['角色'] == '主' and r['依據'] == '在那裡')):
            介 = r['依據'].lower()
            return ('裡' if r['角色'] == '主' or 介 in 登記表()['裝得下的介詞'] else 介, 料.名(r['誰']))
    return ()

def _份們(料: 看) -> list:
    出, 做過 = ([], set())
    包 = {v['號'] for v in 料.動們 if _根(v['原形']) == 'include'}
    for n in 料.全部('數'):
        h, v = (n['跟'], n['值'].removesuffix('*') + n['乘'])
        if v in _沒說幾個 and any((h in 料.誰(a, '受') for a in 包)):
            v = '空'
        elif v in _沒說幾個 and n['怎麼跟'] == '其中' and 料.事們(h):
            v = '空'
        elif not (_整數(v) or ((n['乘'] or '/' in v) and 0 < 語.幾倍(n) <= 1)) or 料.型別(h) in _度量:
            continue
        成 = 料.成.get(n['位'])
        if n['乘'] or '/' in v:
            if not 成:
                raise (不懂 if n['怎麼跟'] in ('其中', '省略') else 不歸我)(f"{n['原字']} 是什麼的幾成，「幾成」沒寫")
            v = 成['值'].removesuffix('*') + 成['乘']
        if not (n['怎麼跟'] == '省略' and any((r['角色'] in ('處', '時') for r in 料.全部('角', 誰=h)))):
            if n['怎麼跟'] in ('其中', '省略', '除了') and (粗 := 有一群.不剛好(料, n)):
                raise 不懂(f"{粗} {n['原字']}，不是剛好這麼多")
            if n['怎麼跟'] == '其中' and (字 := 有一群.沒看懂的(料, n)) and (字.lower() in 用處的字('在跟別的比')):
                raise 不歸我(f"{n['原字']} 是跟前面那個比，不是分出來的一份")
            if n['怎麼跟'] == '其中' and 字:
                raise 不懂(f"{n['原字']} 旁邊的 {字} 是什麼意思，沒讀到")
        事 = 料.事們(h)
        包在 = [a for a in 事 if a in 包 and h in 料.誰(a, '受')]
        if n['怎麼跟'] == '除了':
            for a in 事:
                字, 否 = 料.說(a, h)
                出.append((int(n['位']), v, *料.從(n), 字, 否 if 成 else not 否, ''))
            continue
        if 包在:
            主 = 料.誰(包在[0], '主')
            出.append((int(n['位']), v, 主[0] if 主 else '', set(), 料.意(h) - {料.名(x) for x in 主} - {v}, False, 料.名(h)))
            continue
        if n['怎麼跟'] not in ('其中', '省略'):
            continue
        if n['怎麼跟'] == '省略' and any((r['角色'] in ('處', '時') for r in 料.全部('角', 誰=h))):
            continue
        if n['怎麼跟'] == '省略' and _同一件事各有幾個(料, n):
            raise 不歸我(f"{n['原字']} 是另外的")
        if not 事 and n['怎麼跟'] == '省略' and any((r['角色'] == '內' and 料.型別(r['號']) == '一群人' for r in 料.全部('角', 誰=h))):
            continue
        if not 事 and 料.有字 & {'plus', 'minus'}:
            raise 不歸我('講的是差多少，歸比較')
        if not 事:
            raise 不懂(f"{n['原字']} 沒有跟到任何一件事")
        那裡 = lambda x: {r['號'] for r in 料.全部('角', 誰=x, 寫的='那裡有') if r['角色'] == '受'}
        if n['怎麼跟'] == '省略' and 那裡(h) and any((m['怎麼跟'] == '幾個' and m['值'].isdigit() and (int(m['位']) < int(n['位'])) and 那裡(m['跟']) - 那裡(h) for m in 料.全部('數'))):
            raise 不歸我('兩個地方各有幾個，歸集合帳')
        if 料.有字 & {'fewer', 'less'} or any((料.卡[x]['原字'].lower() == 'more' for a in 事 for x in 料.誰(a, '樣') + 料.誰(a, '比') if x in 料.卡)) or any((料.比多少(a) for a in 事)):
            raise 不歸我('講的是差多少，歸比較')
        if v.endswith('*') and any((h in 們 and any((x != h and 料.名(x) for x in 們)) for a in 事 for 們 in [料.誰(a, '主')])):
            raise 不懂('這件事不只這一份在做')
        if v.endswith('*') and any((h in 料.誰(a, '受') and any((_整數(m['值']) and m['怎麼跟'] == '幾個' for x in 料.誰(a, '主') if x != h for m in 料.數.get(x, []))) for a in 事)):
            raise 缺一格('整群有幾個沒說', 料, h)
        也整 = any((m['怎麼跟'] == '幾個' and _整數(m['值']) for m in 料.數.get(h, [])))
        形 = [a for a in 事 if (a, h) in 料.形容]
        用 = 形 if 也整 and 形 or len(形) == len(事) else [a for a in 事 if a not in 形]
        從誰, 從字 = 料.從(n)
        從字 = 從字 - set().union(*(料.給誰用(a, h) for a in 事))
        標 = ''
        if 從誰 in 料.剩們 or any((_根(w['原形']) in _剩 and 從誰 in 料.誰(w['號'], '主') for w in 料.動們)):
            標, 從字 = ('從剩', 從字 - _剩)
        elif (不是 := [v['號'] for v in 料.動們 if v['情形'] == '沒做' and (v['號'], 從誰) in 料.形容 or (v['情形'] == '沒做' and 從誰 in 料.誰(v['號'], '主') and any((r['依據'] == '前面那個名詞' for r in 料.角.get(v['號'], []))))]):
            標, 從字 = ('從不是', set().union(*(料.說(a, 從誰)[0] for a in 不是)))
            事 = [a for a in 事 if a not in 不是]
            用 = [a for a in 用 if a not in 不是]
        字, 否 = (set(), False)
        for a in 用:
            x, y = 料.說(a, h)
            字, 否 = (字 | x, 否 or y)
        出.append((int(n['位']), v, 從誰, 從字, 字, 否, 標))
        做過.add(h)
    出 += _除外的(料)
    for h in 料.剩們:
        if not 料.事們(h):
            h = next((r['號'] for r in 料.全部('角', 角色='屬', 誰=h)), h)
        if 料.沒有(h) or any((n['怎麼跟'] == '其中' and (not 數是(n, '全部')) for n in 料.數.get(h, []))) or any((n['值'] in _沒說幾個 or 數是(n, '沒說幾個') for n in 料.數.get(h, []))):
            continue
        if any((m['修'].lower() == 'other' and m['位'] == '0' for m in 料.修.get(h, []))) or (料.卡[h]['位'] == '0' and _根(料.卡[h]['原字']) == 'other'):
            raise 不懂('Other … 是不是其他的全部，沒說')
        事 = [a for a in 料.事們(h)]
        if not 事:
            continue
        if any((u['哪種'] == '比多少' or u['原字'].lower() == 'more' for u in 料.全部('用處'))) and (not any((料.類.get(a) == '是' for a in 事))):
            continue
        if (大半 := [m['修'] for a in 事 for m in 料.修.get(a, []) if not _說樣子(m['修'].lower())]):
            raise 不懂(f'其餘的 {大半[0]}，不是全部')
        n = next((n['值'] for n in 料.數.get(h, []) if _整數(n['值'])), '其餘')
        字, 否 = (set(), False)
        for a in [a for a in 事 if (a, h) not in 料.形容] or 事:
            x, y = 料.說(a, h)
            字, 否 = (字 | x, 否 or y)
        if 否 and 字 <= {'do'}:
            前 = [x for x in 出 if x[0] < int(料.卡[h]['位'])]
            if not 前:
                raise 不懂('do not 是不做什麼，看不出來')
            字 = max(前, key=lambda x: x[0])[4]
        if not 否 and 字 == {'do'} and (前 := [x for x in 出 if x[0] < int(料.卡[h]['位'])]) and max(前, key=lambda x: x[0])[5]:
            字 = max(前, key=lambda x: x[0])[4]
        出.append((int(料.卡[h]['位']), n, '剩', ({料.名(h)} | 料.飾(h)) - _剩 - _通稱 - {''}, 字, 否, ''))
    for v in 料.動們:
        for h in 料.誰(v['號'], '主'):
            if h.startswith('字') and h in 料.卡 and (h not in 做過) and (料.卡[h]['原字'].lower() in _沒說幾個):
                出.append((int(料.卡[h]['位']), '空', '', set(), *料.說(v['號'], h), ''))
    return sorted(出, key=lambda x: x[0])

def _除外的(料: 看) -> list:
    出 = []
    for h in dict.fromkeys((r['號'] for r in 料.全部('角', 角色='除外'))):
        外們, 數們 = (料.誰(h, '除外'), [n for n in 料.數.get(h, []) if 數是(n, '全部') or 數是(n, '每一個')])
        if any((料.型別(x) in (*_度量, '時間', '地方') for x in [h, *外們])):
            continue
        if h in 外們 or not 料.事們(h):
            raise 不懂('從哪一群扣掉，沒讀好')
        無 = any((d['怎麼'] == '沒有' for d in 料.全部('提到', 號=h))) or 料.沒有(h)
        代全 = h.startswith('字') and _根(料.卡[h]['原字'].lower()) in _代全
        if not (數們 or 無 or 代全):
            raise 不懂('說的是不是整群，沒說')
        怎麼 = {x: {d['怎麼'] for d in 料.全部('提到', 號=x)} for x in 外們}
        數 = [n['值'] for x in 外們 for n in 料.數.get(x, []) if n['值'].isdigit()]
        if all(('名字' in 怎麼[x] and 料.型別(x) == '人' for x in 外們)) and (not 數):
            v = str(len(外們))
        elif len(外們) == len(數) == 1:
            v = 數[0]
        elif len(外們) == 1 and (not 數) and ('前面的' in 怎麼[外們[0]]) and 料.名(外們[0]):
            v = '=' + ' '.join(sorted(料.飾(外們[0]) | {料.名(外們[0])}))
        else:
            raise 不懂('除了的有幾個，沒說')
        從 = 料.從(數們[0]) if 數們 else ('', set())
        從 = (從[0], 從[1] - set().union(*(料.意(x) for x in 外們)) - {'except', 'for'}) if 從[0] else (h, set() if h.startswith('字') else 料.飾(h) | {料.名(h)})
        for a in 料.事們(h):
            字, 否 = 料.說(a, h)
            出.append((int(料.卡[外們[0]]['位']), v, *從, 字, (否 and (not 無)) == 無, ''))
    return 出

def _只由幾種組成(料們: list) -> tuple:
    for 料 in 料們:
        for v in 料.動們:
            組成 = 料.誰(v['號'], '內') if v['原形'] in ('consist', 'make', 'compose') else 料.誰(v['號'], '受') if 料.類.get(v['號']) == '有' and 料.全部('用處', 哪種='只有') else []
            們 = [x for x in 組成 if x in 料.卡]
            if len(們) < 2 or any((料.數.get(x) for x in 們)):
                continue
            名們 = [料.名(x) for x in 們]
            if len(set(名們)) == 1:
                名們 = [' '.join(sorted(料.飾(x) - {'only'})) for x in 們]
            if len(set(名們)) == len(名們) and all(名們):
                return (料.k, 名們)
    return ()

def _兩樣都(料: 看):
    from 基本.查 import 字的用處
    兩樣 = [r['號'] for r in 料.全部('角', 角色='受') if any((n['值'] == 'both' for n in 料.數.get(r['誰'], [])))]
    for 動號 in [*(u['號'] for u in 料.全部('用處', 哪種='全部')), *兩樣]:
        v = next((x for x in 料.動們 if x['號'] == 動號), None)
        主 = 料.誰(動號, '主') if v else []
        if not 主:
            continue
        if any((料.沒有(h) or '沒有' in 字的用處(料.卡.get(h, {}).get('原字', '').lower()) for h in 主)):
            return ('0', '', _根(v['原形']))
        數 = [n for h in 主 for n in 料.數.get(h, []) if _整數(n['值']) or n['值'] == '1']
        if len(主) == len(數) == 1 and v['情形'] == '發生':
            return (數[0]['值'], 數[0]['位'], _根(v['原形']))
    return None

def _漏數(料: 看) -> str:
    for x in 料.全部('疑'):
        h = x['號']
        if any((_整數(n['值']) or n['乘'] or '/' in n['值'] for n in 料.數.get(h, []))) and 料.型別(h) not in _度量 and (not 料.事們(h)):
            return 料.卡[h].get('原字', h) if h in 料.卡 else h
    return ''

def 兩種算一群(行們: list) -> list:
    數們 = 語.取欄(行們, '數')
    合 = [n for n in 數們 if n['怎麼跟'] == '合起來']
    if len({n['位'] for n in 合}) != 1 or not any((n['值'] == 'total' for n in 數們)):
        return 行們
    出 = [x for x in 行們 if not (語.種類(x) == '數' and 語.拆(x)[1]['怎麼跟'] == '合起來' and (語.拆(x)[1]['跟'] != 合[0]['跟']) or (語.種類(x) == '疑' and 語.拆(x)[1]['號'] in {n['跟'] for n in 合} and ('有數，可是' in 語.拆(x)[1]['為什麼'])))]
    return [語.改(x, 怎麼跟='幾個') if 語.種類(x) == '數' and 語.拆(x)[1]['怎麼跟'] == '合起來' else x for x in 出]

def 讀全(行們們: list) -> list:
    料們 = [看(x, k) for k, x in enumerate(行們們, 1)]
    try:
        行們 = _讀(料們)
        整 = {d['號']: d['值'] for d in 語.取欄(行們, '整')}
        if any((d['值'].isdigit() and 整.get(d['從'], '').isdigit() and (int(d['值']) > int(整[d['從']])) for d in 語.取欄(行們, '份'))):
            raise 不歸我('份比整群還多')
        首 = 語.取欄(行們, '整')[:1]
        那群 = [d for d in 語.取欄(有一群.讀全(行們們), '有') if 首 and d['名'] == 首[0]['名'] and (d['值'] == 首[0]['值'])]
        if len(那群) == 1 and any((d['從'] == '群1' and '/' in d['值'] and (d['句'] != 首[0]['句']) and (d['樣'] in {m['修'].lower() for m in 語.取欄(行們們[int(那群[0]['句']) - 1], '修') if m['號'] == 那群[0]['號'].split('@')[0]}) for d in 語.取欄(行們, '份'))):
            raise 不歸我('說的那個數是其中一份')
        句 = {d['號']: d['句'] for d in 語.取欄(行們, '份')}
        if any((d['從'] in 句 and 句[d['從']] == d['句'] and _一起做(料們[int(d['句']) - 1]) for d in 語.取欄(行們, '份'))):
            raise 不歸我('兩種一起做同一件事，不是一份裡再分')
        return 行們
    except 不歸我:
        return []
    except 缺一格 as e:
        return [e.行]
    except 不懂 as e:
        return [語.行('不懂', '群和份', str(e), '')] if _歸我(料們) else []

def _一起做(料) -> bool:
    有數 = {n['跟'] for n in 料.全部('數') if _整數(n['值']) and n['怎麼跟'] == '幾個'}
    return any((len({r['誰'] for r in 料.全部('角', 號=v['號']) if r['角色'] == 色} & 有數) > 1 for v in 料.動們 for 色 in ('主', '受')))

def _歸我(料們) -> bool:
    return any(((n['怎麼跟'] in ('其中', '幾成') or n['乘'] or '/' in n['值']) and ':' not in n['原字'] for 料 in 料們 for n in 料.全部('數'))) or any((料.句裡有('其餘') or 料.全部('角', 角色='除外') for 料 in 料們))

def _幾種一起做(料: 看) -> bool:
    for v in 料.動們:
        們 = [n['值'] for h in 料.誰(v['號'], '主') for n in 料.數.get(h, []) if n['怎麼跟'] == '幾個']
        if 料.類.get(v['號']) != '有' and len(們) > 1 and any(map(_整數, 們)):
            return True
    return False

def _各做各的(料: 看, 後: 看) -> bool:
    from 大類小類 import 是一種

    def 做(料):
        出 = {}
        for v in 料.動們:
            if 料.類.get(v['號']) in ('有', '是') or v['情形'] != '發生':
                continue
            什麼 = {料.名(x) for 角 in ('受', '處', '到', '為') for x in 料.誰(v['號'], 角)} - {''}
            出.setdefault(v['原形'], []).extend(((h, 料.名(h), 什麼) for h in 料.誰(v['號'], '主') if any((n['怎麼跟'] == '幾個' and _整數(n['值']) for n in 料.數.get(h, [])))))
        return 出
    甲, 乙 = (做(料), 做(後))
    if 料 is 後 and any((人 == 人二 and h != h二 for 們 in 甲.values() for h, 人, _ in 們 for h二, 人二, _ in 們)):
        return True
    return any((人 == 人二 and 料 is not 後 and 什麼 and 什麼二 and (not 什麼 & 什麼二) and (not any((是一種(b, a) for a in 什麼 for b in 什麼二))) for 動 in {*甲} & {*乙} for h, 人, 什麼 in 甲[動] for h二, 人二, 什麼二 in 乙[動]))

def _讀(料們: list) -> list:
    有 = [{**d, '號@': d['號'].split('@')[0]} for 料 in 料們 for d in 語.取欄(有一群.一句(料, 料.k), '有') if not d['單位']]
    箱 = {(料.k, h) for 料 in 料們 for h in 料.卡 if 有一群.只有一箱(料, h)}
    有 = [{**d, '情形': '有'} if d['情形'] == '每' and (int(d['句']), d['號@']) in 箱 else d for d in 有]
    都們 = {料.k: v for 料 in 料們 if (v := _兩樣都(料))}
    有 = [d for d in 有 if int(d['句']) not in 都們]
    份原 = [(料, x) for 料 in 料們 if 料.k not in 都們 for x in _份們(料)]
    if not [1 for _, x in 份原 if x[1] not in ('其餘', '空')] and (not any((d['情形'] == '有' for d in 有[1:]))):
        raise 不歸我('沒有說裡面的幾份')
    if any((_幾種一起做(料) for 料 in 料們[1:])):
        raise 不歸我('兩種一起做，各有幾個，歸事實表加起來')
    if any((料.有字 & {'ratio'} or any((料.卡[h].get('原形') == 'ratio' for h in 料.卡)) for 料 in 料們)):
        raise 不歸我('講的是比例，歸比例')
    if any((n['乘'] and n['怎麼跟'] == '其中' and (料.字(n['跟']).lower() == 'what') for 料 in 料們 for n in 料.全部('數'))):
        raise 不歸我('一件事裡的幾分之幾，歸移轉')
    if any((v['情形'] == '沒做' and 料.類.get(v['號']) not in ('是', '有') and any((w['情形'] == '發生' and w['原形'] == v['原形'] for w in 料.動們)) for 料 in 料們 for v in 料.動們)):
        raise 不歸我('換掉的那件沒做，歸移轉')
    成 = lambda 料, h: [v['情形'] for v in 料.動們 if v['號'] in 料.事們(h)]
    if any(((_整數(n['值']) or n['乘'] or '/' in n['值']) and (x := 成(料, n['跟'])) and (not set(x) & {'發生', '沒做', '能', '不能', '沒說'}) for 料 in 料們 for n in 料.全部('數'))):
        raise 不懂('有還沒發生、不知道有沒有發生的')
    if any((_根(v['原形']) == 'include' and v['情形'] == '沒做' for 料 in 料們 for v in 料.動們)):
        raise 不懂('not including：不在那一群裡面')
    if any((料.比多少() or 料.全部('角', 角色='倍') or 料.全部('數', 怎麼跟='倍') for 料 in 料們)):
        raise 不歸我('有比較或幾倍，歸比較')
    if (壞 := [d for d in 有 if d['情形'] in ('又', '比', '每', '約', '均', '要') and d['值'] != '1']):
        if {d['情形'] for d in 壞} == {'每'} and any((數是(n, '每一個') and n['怎麼跟'] == '其中' for 料 in 料們 for n in 料.全部('數'))):
            raise 不歸我('每一個裡面有幾個，歸每份')
        raise 不懂(f"{壞[0]['值']} {壞[0]['名']} 不是單純有幾個")
    群 = _整群(料們, 有, 份原)
    gk = int(群['句'])
    群料 = 料們[gk - 1]
    if any((_各做各的(群料, 料) for 料 in 料們[gk - 1:])):
        raise 不歸我('兩群各做各的，不是一群裡的一份')
    群位 = int(群['數位'].split('@')[0]) if 群.get('數位') else 10 ** 6
    if any((int(d['位']) + len(d['原字']) + 1 == 群位 for d in 群料.全部('用處', 哪種='其餘') if d['位'])):
        raise 不懂(f"{群['值']} 是剩下的那些，一共幾個要倒推")
    from 常識 import 結果
    if any((結果.原字(d['原字']) in 結果.對錯字() and int(d['位']) > 群位 for d in [*群料.全部('字'), *[{'原字': m['修'], '位': m['位'] or 0} for m in 群料.全部('修')]])):
        raise 不歸我(f"{群['值']} {群['名']} 是做對（做錯）的那些，不是全部")
    主們 = lambda 料, h: [x for a in 料.事們(h) if 料.類.get(a) == '有' for x in 料.誰(a, '主') if x in 料.卡]
    if any((料.是代(x) for 料 in [群料] for x in 主們(群料, 群['號@']))) and any((料.型別(x) in ('容器', '地方', '家具') and any((料.名(x) == 前.名(h) and 前.飾(h) and 料.飾(x) and (前.飾(h) != 料.飾(x)) for 前 in 料們[:gk - 1] for h in 前.卡 if 前.型別(h) == 料.型別(x))) for 料, 份 in 份原 if 料.k > gk for n in 料.全部('數') if n['位'] == str(份[0]) for x in 主們(料, n['跟']))):
        raise 不歸我('另外一個箱子自己有幾個，不是前面那箱裡的一份')
    群意 = 群料.飾(群['號@']).union(*(群料.說(a, 群['號@'])[0] for a in 群料.事們(群['號@'])))
    做什麼 = lambda 料, v: _根(v['原形']) if v['原形'] != 'be' else ' '.join(sorted((料.字(r['誰']).lower() for r in 料.角.get(v['號'], []) if r['角色'] == '樣')))
    那次 = lambda 料, h: {(做什麼(料, v), frozenset((' '.join([*sorted(料.飾(r['誰'])), 料.字(r['誰']).lower()]) for r in 料.角.get(v['號'], []) if r['角色'] == '時'))) for v in 料.動們 if v['號'] in 料.事們(h) and 料.類.get(v['號']) != '有' and 做什麼(料, v)}
    群邊 = _哪一邊(群料, 群['號@'])
    if 群邊 and any(((邊 := _哪一邊(料, h)) and 邊[1] == 群邊[1] and (邊[0] != 群邊[0]) for 料, h in [*((料, x[2]) for 料, x in 份原), *((料們[int(d['句']) - 1], d['號@']) for d in 有)])):
        raise 不歸我('旁邊和裡面是兩個地方，歸持有')
    from . import 一進一出
    姿 = lambda 料, h: {v['原字'].lower() for v in 料.動們 if v['號'] in 料.事們(h) and 一進一出.待著的樣子(v['原字'])}
    if (群姿 := 姿(群料, 群['號@'])) and any(((別姿 := 姿(料們[int(d['句']) - 1], d['號@'])) and (not 別姿 & 群姿) for d in 有 if d['句'] != 群['句'] and d.get('怎麼跟') != '其中')):
        raise 不歸我('各待各的，不是一群裡的一份，歸份')
    這次 = 那次(群料, 群['號@'])
    if any((甲 == 乙 and 時甲 and 時乙 and (not 時甲 & 時乙) for 料, h in [*((料, x[2]) for 料, x in 份原 if _整數(x[1])), *((料們[int(d['句']) - 1], d['號@']) for d in 有 if d['名'] == 群['名'])] if 料 is not 群料 or h != 群['號@'] for 乙, 時乙 in 那次(料, h) for 甲, 時甲 in 這次)):
        raise 不歸我('同一件事，兩個時候各有幾個，不是一群裡的一份')
    補說 = [v['號'] for v in 群料.動們 if 群料.類.get(v['號']) == '是' and 群['號@'] in 群料.誰(v['號'], '樣') and any((r['依據'] == '前面那個名詞' for r in 群料.角.get(v['號'], []) if r['角色'] == '主'))]
    if 補說 and (同句 := [x for 料, x in 份原 if 料 is 群料 and x[1].endswith('*')]):
        x = 同句[0]
        if len(份原) > 1 or len([d for d in 有 if d['情形'] == '有']) > 1 or x[5] or (not x[4]):
            raise 不懂(f"{群['值']} {群['名']} 是全部還是那一份，看不出來")
        樣 = ' '.join(sorted(x[4]))
        return [語.行('整', '群1', 群['名'], '', gk), 語.行('份', '份1', '群1', 樣, x[1], gk, f'{x[0]}@{gk}'), 語.行('份', '份2', '群1', 樣, 群['值'], gk, 群['數位'])]
    if (分 := [(料, x) for 料, x in 份原 if x[1].endswith('*') and 料.k <= gk]) and _是剩下的數(群料, 群['號@']):
        料, x = 分[0]
        if len(份原) > 1 or len([d for d in 有 if d['情形'] == '有']) > 1 or x[5] or (not x[4]) or (料.名(x[2]) != 群['名']) or 料.飾(x[2]) - 群料.飾(群['號@']):
            raise 不歸我('剩下的有先後，歸移轉')
        樣, 餘 = (' '.join(sorted(x[4])), f"{1 - F(x[1].removesuffix('*'))}*")
        return [語.行('整', '群1', 群['名'], '', 料.k), 語.行('份', '份1', '群1', 樣, x[1], 料.k, f'{x[0]}@{料.k}'), 語.行('份', '份2', '群1', 'left', 餘, gk, ''), 語.行('份', '份3', '群1', 'left', 群['值'], gk, 群['數位'])]
    if (是份 := [(料, x) for 料, x in 份原 if x[1].endswith('*') and 料.k < gk and x[4] and (x[4] <= 群意)]):
        料, x = 是份[0]
        if len(份原) > 1 or len([d for d in 有 if d['情形'] == '有']) > 1 or x[5] or 群料.誰(群['號@'], '屬') or (料.名(x[2]) != 群['名']):
            raise 不懂(f"{群['值']} {群['名']} 是全部還是那一份，看不出來")
        樣 = ' '.join(sorted(x[4]))
        return [語.行('整', '群1', 群['名'], '', 料.k), 語.行('份', '份1', '群1', 樣, x[1], 料.k, f'{x[0]}@{料.k}'), 語.行('份', '份2', '群1', 樣, 群['值'], gk, 群['數位'])]
    並 = [x for r in 群料.全部('角', 誰=群['號@']) for x in 群料.誰(r['號'], r['角色']) if x != 群['號@'] and x in 群料.卡 and (r['號'] in 群料.類) and (not 群料.數.get(x)) and (int(群料.卡[x].get('位') or 0) > int(群料.卡[群['號@']].get('位') or 0))]
    if 並 and any((料.名(x[2]) in {群['名'], *map(群料.名, 並)} for 料, x in 份原 if x[2] in 料.卡 and (not (料 is 群料 and x[2] == 群['號@'])))):
        raise 不懂(f"{群['值']} 是 {群['名']} 和 {'、'.join(map(群料.名, 並))} 一起的，各有幾個沒說")
    群字 = 群料.全字() - set().union(*[x[4] for 料, x in 份原 if 料 is 群料])
    全樣, 定 = ({}, set())
    份動 = [料.類[r['號']] in ('拿到', '交出去', '用掉', '用錢換出去') and any((料.是人(x) or 料.是代(x) for x in 料.誰(r['號'], '主') if x != n['跟'])) for 料, x in 份原 for n in 料.全部('數') if n['位'] == str(x[0]) for r in 料.全部('角', 誰=n['跟']) if r['號'] in 料.類]
    們, 出, 上 = ({'群1': (None, set(), None)}, [語.行('整', '群1', 群['名'], 群['值'], gk)], None)
    旁 = {d['名'] for d in 有 if d is not 群 and d['名'] and (not _同群(群['名'], d['名'])) and (d['情形'] == '有')}
    for d in 有:
        料 = 料們[int(d['句']) - 1]
        if d is 群 or d['情形'] != '有' or d['名'] in 旁 or (d['號@'] in 料.剩們) or 料.全部('角', 角色='除外', 誰=d['號@']):
            continue
        if 料 is 群料 and any((料.型別(x) != 料.型別(d['號@']) for r in 料.全部('並列') if d['號@'] in (們2 := r['號們'].split('、')) for x in 們2)):
            raise 不歸我(f"{群['名']} 和 {d['名']} 是並排的兩群，歸總共")
        if d['值'] == 群['值'] and d['名'] == 群['名']:
            if 料 is not 群料 and any((x['怎麼'] == '另外' for x in 料.全部('提到'))):
                raise 不懂(f"另外還有一群 {d['名']}")
            continue
        if 群['值'] == '':
            raise 不懂(f"全部幾個沒說，{d['值']} {d['名']} 是不是裡面的，看不出")
        if 料 is 群料 and (排 := next((h for x in 料.全部('並列') if {群['號@'], d['號@']} <= set((h := x['號們'].split('、')))), None)) and (sum((F(x['值']) for x in 有 if x is not 群 and x['句'] == 群['句'] and (x['號@'] in 排))) != F(群['值'])):
            raise 不歸我(f"{群['名']} 和 {d['名']} 是並排的兩群，歸總共")
        事 = 料.事們(d['號@'])
        前 = lambda a: int(料.卡[d['號@']]['位']) < next((int(v['位']) for v in 料.動們 if v['號'] == a))
        主事 = [a for a in 事 if d['號@'] in 料.誰(a, '主') or (前(a) and any((r['依據'] == '那裡有' for r in 料.角.get(a, [])))) or ('空' in 料.誰(a, '主') and '那裡有' not in {r['依據'] for r in 料.角.get(a, [])})]
        動 = lambda a: next((_根(v['原形']) for v in 料.動們 if v['號'] == a))
        if int(d['值']) >= int(群['值']) or not 主事 or any((料.類[a] in _變動 and (not (d['號@'] in 料.誰(a, '主') and (料.誰(a, '受') or 料.誰(a, '樣') or 料.說怎麼做的(a)))) for a in 主事)):
            if d['名'] in _什麼人都可能是() and int(d['值']) < int(群['值']) and (int(d['句']) == gk):
                份原.append((料, (int(料.卡[d['號@']]['位']), d['值'], '', set(), {d['名']}, False, '')))
                continue
            raise 不懂(f"{d['值']} {d['名']} 跟 {群['值']} {群['名']} 是不是同一群，沒說")
        if 份原 and any((r['角色'] == '變成' and r['依據'] == '主' for a in 主事 for r in 料.角.get(a, []))):
            raise 不懂(f"{d['值']} 個 {d['名']} 後來變了樣子，本來是哪一份沒說")
        投 = lambda 哪, h: {(動2, 哪.名(o)) for v in 哪.動們 if v['號'] in 哪.事們(h) and h in 哪.誰(v['號'], '主') and (哪.類.get(v['號']) not in ('是', '有')) and (動2 := _根(v['原形'])) for 角 in ('受', '為') for o in 哪.誰(v['號'], 角)}
        if 料 is not 群料 and any((甲 == 乙 and x != y and x and y for 甲, x in 投(料, d['號@']) for 乙, y in 投(群料, 群['號@']))):
            raise 不歸我(f"{群['值']} {群['名']} 和 {d['值']} {d['名']} 各選各的，是並排的兩群")
        字, 否 = (set(), False)
        for a in 主事:
            x, y = 料.說(a, d['號@'])
            字, 否 = (字 | x, 否 or y)
        份原.append((料, (int(料.卡[d['號@']]['位']), d['值'], '', 料.飾(d['號@']) | {d['名']} - {群['名']}, 字 | 料.飾(d['號@']) | {d['名']} - {群['名']}, 否, '同')))
    for 料 in 料們:
        if (漏 := _漏數(料)):
            raise 不懂(f'有數沒交代：{漏}')
        if len([d for d in 料.全部('角') if d['角色'] == '樣']) > 1 and any((料.卡.get(x['號'], {}).get('原形') == 'or' for x in 料.全部('沒讀'))) and (not any((n['怎麼跟'] in ('其中', '幾個') and re.fullmatch('\\d+(?:/\\d+)?\\*?', n['值']) for n in 料.全部('數')))):
            raise 不懂('分成哪兩種，沒讀好')
        for x in 料.全部('沒讀'):
            位 = int(料.卡.get(x['號'], {}).get('位') or 0)
            if (並 := next((d['修'] for d in 料.全部('修') if int(d['位']) + len(d['修']) + len(' and ') == 位), '')):
                raise 不懂(f"{並} 和 {料.卡[x['號']]['原字']} 是兩種還是同一種，沒讀好")
    份原 = [(料, (*x[:4], x[4] - x[3], *x[5:]) if x[4] - x[3] else x) for 料, x in 份原]
    說過 = []
    for 料, (位, *_x) in [(料, x) for 料, x in 份原 if 料 is not 群料]:
        for x in 料.全部('沒讀'):
            if 料.型別(x['號']) in ('一群人', '地方') and 料.卡[x['號']]['原字'][:1].isupper() and (int(料.卡[x['號']]['位']) < 位) and (生 := (料.意(x['號']) - 群字 - _通稱)):
                raise 不懂(f"在哪裡沒讀好：{'、'.join(sorted(生))}")
    是群 = lambda w: w in 群字 | _通稱 or _大類(w, 群['名']) or any((_同源(w, x) for x in 群字))
    for 料, (位, 值, 從誰, 從字, 樣, 否, 標) in sorted(份原, key=lambda t: (t[0].k, t[1][0])):
        場 = set() if 料 is 群料 else {w for h, 字 in 料.場.items() if 位 == int(料.卡[h].get('位') or 0) or any((n['位'] == str(位) for n in 料.數.get(h, []))) for w in 字 if not 是群(w)}
        if (名場 := {w for w in 場 if any((_根(d['原字']) == w and d['原字'][:1].isupper() and (d['位'] != '0') for d in 料.全部('詞') + 料.全部('字')))}) and (not 場 & set().union(*(b for _, b, _ in 們.values()))):
            raise 不懂(f"說的是在 {'、'.join(sorted(名場))}，不是前面那群")
        場 &= set().union(*(b | 全樣.get(g, set()) for g, (_, b, _) in 們.items()))
        if (外 := (旁 & 從字 - set().union(*(b for _, b, _ in 們.values())))):
            raise 不懂(f"講到別的東西：{'、'.join(sorted(外))}")
        if 標 in ('從剩', '從不是'):
            上母 = 們[上[0]][0] if 上 and 們[上[0]][0] and (上[1] == 料.k or 們[上[0]][0] == '群1' or 們[們[上[0]][0]][2] == '其餘') else None
            if 上母 is None:
                raise 不懂('是哪一群剩下的，看不出來')
            同層 = [g for g, x in 們.items() if x[0] == 上母]
            if 標 == '從不是' and (not (len(同層) == 1 and 從字 and (從字 <= 們[同層[0]][1] | 全樣[同層[0]]))):
                raise 不懂(f"不是 {'、'.join(sorted(從字))} 的有哪些，看不出來")
            if any(份動):
                raise 不歸我('有進出，剩下的有先後，歸移轉')
            剩 = [g for g in 同層 if 們[g][2] == '其餘']
            if not 剩:
                剩 = [f'份{len(們)}']
                們[剩[0]] = (上母, set(), '其餘')
                全樣[剩[0]] = set()
                出.append(語.行('份', 剩[0], 上母, '', '其餘', 料.k, ''))
            定.add(上母)
            新 = {w for w in 樣 if not 是群(w)} or 樣 - {群['名']}
            if not 新:
                raise 不懂('不知道是哪一份')
            號 = f'份{len(們)}'
            全樣[號], 們[號] = (樣 - {群['名']}, (剩[-1], 新 | ({'不'} if 否 else set()), 值))
            說過 = 說過 + [(號, 新, 料.k)]
            上 = (號, 料.k, False)
            出.append(語.行('份', 號, 剩[-1], ' '.join(sorted(們[號][1])), 值, 料.k, f'{位}@{料.k}'))
            continue
        頭 = 料.名(從誰) if 從誰 not in ('', '剩') else ''
        同人 = {頭} if 頭 and 料.型別(從誰) == '人' and (群料.型別(群['號@']) == '人') and (頭 not in _什麼人都可能是()) and (not any((頭 in b for _, b, _ in 們.values()))) and (_泛指人(群['名']) or _大類(頭, 群['名']) or _大類(群['名'], 頭) or any((_同源(頭, x) for x in 群字)) or any((_做這件事的(v['原形'].lower(), 頭) for v in 群料.動們))) else set()
        要 = set() if 料 is 群料 and 從誰 == 群['號@'] else {w for w in 從字 - 同人 if not (w in 群字 or _大類(w, 群['名']) or w in _通稱)} if 標 != '同' else set()
        母 = '群1' if 料 is 群料 and 從誰 == 群['號@'] else _哪一份(從字 - {群['名']} - 同人 | 場 if 標 != '同' else 場, {g: (a, b | 全樣.get(g, set()), c) for g, (a, b, c) in 們.items()})
        if 標 == '同' and 母 == '群1' and (len((上們 := [g for g, (_, b, _) in 們.items() if b & 從字 and '不' not in b and 樣 - 從字])) == 1):
            母 = 上們[0]
        if 頭 in _什麼人都可能是() and 頭 != 群['名'] and (not any((頭 in b for _, b, _ in 們.values()))):
            raise 缺一格(f'{頭} 有幾個沒說', 料, 從誰 if 從誰 in 料.卡 else h)
        if 頭 and 頭 != 群['名'] and (料.型別(從誰) == '人' == 群料.型別(群['號@'])) and (not 同人) and (not 是群(頭)) and (not any((頭 in b for _, b, _ in 們.values()))):
            raise 不懂(f"{頭} 不是那群 {群['名']}")
        if 標 != '同' and (沒 := {w for w in 要 if w not in set().union(*(們[g][1] for g in _鏈(母, 們)))}):
            raise 不懂(f"不知道是哪一群的 {'、'.join(sorted(沒))}")
        if 母 == '群1' and 從誰 == '剩' and 上:
            if 上[1] == 料.k:
                母 = 們[上[0]][0]
            elif 們[們[上[0]][0]][2] == '其餘':
                母 = 們[上[0]][0]
            elif 們[上[0]][0] != '群1':
                raise 不懂('其餘是哪一群的其餘，看不出來')
        elif 母 == '群1' and (not 要) and 上 and (上[1] != 料.k) and (從誰 == '' and 標 == '' or (從誰 and (料.是代(從誰) or 料.卡.get(從誰, {}).get('原字', '').lower() in ('those', 'these')))):
            前面 = [(h, b) for h, b, q in 說過 if q == 上[1]]
            指 = 料.卡.get(從誰, {}).get('原字', '').lower()
            if '/' in 值 and 指 not in ('those', 'these') and any((料2.類.get(v['號']) in ('用掉', '交出去') for 料2 in 料們[:料.k - 1] if 料2 is not 群料 for v in 料2.動們)):
                raise 不懂('them 是原來那些，還是剩下的，沒說')
            if 指 in ('those', 'these') and len(前面) == 1 and (not 前面[0][1] & 樣):
                母 = 前面[0][0]
            else:
                母 = _them(前面, 樣, 上[2])
        if 值.startswith('='):
            同份 = [g for g, (m, _, q) in 們.items() if m == 母 and set(值[1:].split()) <= 全樣[g] | 們[g][1] and ('不' not in 們[g][1])]
            if len(同份) != 1 or not (值 := 們[同份[0]][2]).isdigit():
                raise 不懂('除了的是哪幾個，前面沒說清楚')
        新 = {w for w in 樣 if not 是群(w)} or 樣 - {群['名']}
        新 -= set().union(*(們[g][1] for g in _鏈(母, 們))) if 新 - set().union(*(們[g][1] for g in _鏈(母, 們))) else set()
        if not 新 and 值 != '空':
            raise 不懂('不知道是哪一份')
        if 母 in 定:
            raise 不懂('剩下的已經再分過，又多一份')
        號 = f'份{len(們)}'
        全樣[號] = 樣 - {群['名']}
        們[號] = (母, 新 | ({'不'} if 否 else set()), 值)
        說過 = ([] if 上 is None else 說過) + [(號, 新, 料.k)]
        上 = (號, 料.k, bool(從誰) and 從誰 != '剩' and 料.是代(從誰))
        出.append(語.行('份', 號, 母, ' '.join(sorted(們[號][1])), 值, 料.k, '' if 值 in ('其餘', '空') else f'{位}@{料.k}'))
    if len(們) == 1:
        raise 不歸我('沒有說裡面的幾份')
    for k, (值, 位, 動) in 都們.items():
        兩 = [g for g, (母, 樣, 值們) in 們.items() if 母 == '群1' and 值們 not in ('其餘', '空')]
        if len(兩) != 2 or not all((動 in 全樣[g] for g in 兩)):
            raise 不懂('兩樣都是哪兩樣，看不出來')
        出.append(語.行('份', f'份{len(們)}', ' '.join(兩), '', 值, k, f'{位}@{k}'))
    for d in 有:
        if d['名'] in 旁 and any((d['名'] in 樣 and 值.isdigit() and (值 != d['值']) for _, 樣, 值 in 們.values())):
            raise 不懂(f"{d['名']} 又有一個數：{d['值']}")
    if (種 := _只由幾種組成(料們)) and all((值 != '其餘' for _, _, 值 in 們.values())):
        說了 = {名 for 名 in 種[1] for 母, 樣, _ in 們.values() if 母 == '群1' and 名 in 樣}
        if len((沒說 := [名 for 名 in 種[1] if 名 not in 說了])) == 1 and 說了:
            出.append(語.行('份', f'份{len(們)}', '群1', 沒說[0], '其餘', 種[0], ''))
    份句 = [(int(d['句']), d['值']) for d in 語.取欄(出, '份') if d['從'] == '群1']
    自己做 = lambda 料, v: any((x in 料.剩們 or 料.名(x) == 群['名'] or (x.startswith('字') and 料.數.get(x)) for x in 料.誰(v['號'], '主')))
    弄 = lambda k: {v['原形'] for v in 料們[k - 1].動們 if 料們[k - 1].類.get(v['號']) in ('做', '放') and (not 自己做(料們[k - 1], v))}
    if (餘句 := [k for k, 值 in 份句 if 值 == '其餘']):
        if len({frozenset(弄(k)) for k, _ in 份句}) > 1 and all((弄(k) for k, _ in 份句)):
            raise 不懂('前面幾份做的事不一樣，剩下的是哪些看不出來')
    return 出

def _是剩下的數(料, h) -> bool:
    return any((料.誰(a, '剩') or any((v['號'] == a and v['原形'] in ('remain', 'leave') and (h in 料.誰(a, '主')) and (not 料.誰(a, '受')) for v in 料.動們)) for a in 料.事們(h)))

def _同群(群名, 名) -> bool:
    from 份與整體 import 互斥
    if {群名, 名} <= _什麼人都可能是() and 互斥(群名, 名):
        return False
    return 名 == 群名 or _同源(名, 群名) or 名 in _什麼人都可能是() or _大類(群名, 名)

def _整群(料們, 有, 份原) -> dict:
    首 = min((料.k for 料, x in 份原), default=2)
    候 = [d for d in 有 if d['情形'] == '有' and (int(d['句']) <= 首 or 首 == 1)]
    if 首 == 1:
        起 = min((x[0] for 料, x in 份原 if 料.k == 1))
        候 = [d for d in 候 if d['句'] == '1' and int(d['數位'].split('@')[0]) < 起] or 候
        做的 = lambda 料, h: {_根(v['原形']) for v in 料.動們 if v['號'] in 料.事們(h) and 料.類.get(v['號']) not in ('是', '有')}
        別的 = {(x[2], 動) for 料, x in 份原 if 料.k == 1 and '/' in x[1] and (x[2] in 料.卡) and (not 料.是代(x[2])) for 動 in 做的(料, x[2])}
        又做 = [d for d in 候 if d['句'] == '1' and d['號@'] not in {h for h, _ in 別的} and any((h != d['號@'] and 動 in 做的(料們[0], d['號@']) for h, 動 in 別的))]
        if 又做:
            raise 不懂(f"{又做[0]['值']} {又做[0]['名']} 是同一個動作做的另一批，不是整群")
    if not 候:
        頭 = next(((料, x[2]) for 料, x in 份原 if x[1] not in ('其餘', '空') and x[2] in 料.卡 and (not 料.是代(x[2])) and (not x[2].startswith('字'))), None)
        if not 頭 or any((_同群(頭[0].名(頭[1]), d['名']) for d in 有 if d['名'])) or any(('修' == n['怎麼跟'] and _整數(n['值']) for 料 in 料們 for n in 料.全部('數'))):
            raise 不懂('看不出哪個數是整群')
        return {'名': 頭[0].名(頭[1]), '值': '', '句': str(頭[0].k), '號@': 頭[1], '情形': '有', '樣': ''}
    if len(候) > 1 and all((int(x['句']) > int(候[0]['句']) and _同群(候[0]['名'], x['名']) and (int(x['值']) < int(候[0]['值'])) for x in 候[1:])):
        return 候[0]
    if len(候) > 1:
        被 = [(從誰, 料.名(從誰) if 從誰 not in ('', '剩') else '', 從字) for 料, (_, _, 從誰, 從字, _, _, _) in 份原]
        頭 = [d for d in 候 if any((d['名'] == b or d['名'] in c for _, b, c in 被))]
        後名 = {料.名(h) for 料 in 料們 for h in 料.卡 if 料.k > int(候[0]['句'])}
        頭 = 頭 or [d for d in 候 if d['名'] in 後名] or [d for d in 候 if d is 候[0] and all((_同群(d['名'], x['名']) or int(x['句']) > int(d['句']) for x in 候[1:]))]
        if len({(d['名'], d['值']) for d in 頭}) > 1:
            頭 = [max(頭, key=lambda d: int(d['值']))] if len({d['名'] for d in 頭}) == 1 and int(頭[0]['值']) == max((int(d['值']) for d in 頭)) and (len({d['句'] for d in 頭}) > 1) else []
        if not 頭:
            raise 不懂('一句有兩群，看不出哪個是整群')
        return 頭[0]
    return 候[0]

def _them(前: list, 樣: set, 前也them: bool) -> str:
    if any((b & 樣 or _不能同時(b, 樣) for _, b in 前)):
        return '群1'
    if len(前) == 1 and (not 前也them):
        return 前[0][0]
    raise 不懂('them 是哪一群')

def _不能同時(a, b) -> bool:
    import 事實_份
    return bool(a) and bool(b) and bool(事實_份._不會重疊(' '.join(a), ' '.join(b)))

def _鏈(h, 們) -> list:
    出 = []
    while h and h in 們:
        出.append(h)
        h = 們[h][0]
    return 出

def _哪一份(字們: set, 們: dict) -> str:
    合 = {h: len(字們 & 樣) for h, (_, 樣, _) in 們.items() if 字們 & 樣}
    if not 合:
        return '群1'
    大 = [h for h, v in 合.items() if v == max(合.values())]
    大 = [h for h in 大 if not any((h != g and h in _鏈(g, 們) for g in 大))] if len(大) > 1 else 大
    if len(大) != 1:
        raise 不懂('不知道從哪一份再分')
    return 大[0]

def 份表(行們) -> dict:
    return {d['號']: (d['從'], set(d['樣'].split()), d['值']) for d in 語.取欄(行們, '份') if ' ' not in d['從']}

def 不重疊(行們, 母='群1') -> bool:
    同 = [d for d in 語.取欄(行們, '份') if d['從'] == 母]
    if len({d['句'] for d in 同}) == 1 and any((d['值'] == '其餘' for d in 同)):
        return True
    們 = [set(d['樣'].split()) for d in 同 if d['值'] != '其餘']
    return all((a & b or _不能同時(a, b) or _都是東西(a, b) for i, a in enumerate(們) for b in 們[:i]))

def _都是東西(a, b) -> bool:
    from 詞網帳 import wn

    def 次(w, 性):
        return sum((l.count() for s in wn.synsets(w.replace(' ', '_'), 性) for l in s.lemmas() if l.name().lower() == w))

    def 類(x):
        return {s.lexname() for w in x for s in wn.synsets(w.replace(' ', '_'), 'n')[:3]}
    return bool(類(a) & 類(b)) and (not any((次(w, 'a') > 次(w, 'n') for w in a | b)))
