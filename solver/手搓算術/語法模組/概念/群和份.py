# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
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
        return {_根(m['修']) for m in self.修.get(h, [])} - _剩 - _不算樣 - {''}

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
        字 = set() if self.類[動] in ('是', '有') and _根(v['原形']) in ('be', 'have') else {_根(v['原形'])}
        否, 場 = (v['情形'] == '沒做', set())
        for r in self.角.get(動, []):
            if r['誰'] == h or r['誰'] not in self.卡 or r['角色'] in ('每', '共', '剩') or (r['角色'] == '比' and r['依據'] != 'like'):
                continue
            if r['角色'] == '主' and self.是代(r['誰']):
                continue
            否 |= self.沒有(r['誰'])
            if self.是場(r, h):
                場 |= self.意(r['誰'])
            else:
                字 |= self.意(r['誰'])
        字 |= {_根(m['修']) for m in self.修.get(動, [])} - _剩 - _不算樣 - {''}
        位 = int(v['位'] or 0)
        下 = min([int(x['位']) for x in self.動們 if int(x['位'] or 0) > 位], default=10 ** 6)
        for x in self.全部('沒讀'):
            if x['號'] in self.卡 and x['號'] != h and (位 < int(self.卡[x['號']].get('位') or 0) < 下) and (not self.是代(x['號'])):
                字 |= self.意(x['號']) - _剩
        if not 字 - _不算樣:
            字 = 場
        elif 場:
            self.場[h] = self.場.get(h, set()) | 場 - _不算樣 - _剩
        return (字 - _不算樣, 否)

    def 全字(self) -> set:
        return set().union(*(self.意(x) for x in self.卡), {_根(v['原形']) for v in self.動們})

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

def _份們(料: 看) -> list:
    出, 做過 = ([], set())
    包 = {v['號'] for v in 料.動們 if _根(v['原形']) == 'include'}
    for n in 料.全部('數'):
        h, v = (n['跟'], n['值'])
        if v in _沒說幾個 and n['怎麼跟'] == '其中' and 料.事們(h):
            v = '空'
        elif not (_整數(v) or ('/' in v and 0 < F(v) < 1)) or 料.型別(h) in _度量:
            continue
        成 = 料.成.get(n['位'])
        if '/' in v:
            if not 成:
                raise (不懂 if n['怎麼跟'] in ('其中', '省略') else 不歸我)(f"{n['原字']} 是什麼的幾成，「幾成」沒寫")
            v = 成['值']
        if not (n['怎麼跟'] == '省略' and any((r['角色'] in ('處', '時') for r in 料.全部('角', 誰=h)))):
            if n['怎麼跟'] in ('其中', '省略', '除了') and (粗 := 有一群.不剛好(料, n)):
                raise 不懂(f"{粗} {n['原字']}，不是剛好這麼多")
            if n['怎麼跟'] == '其中' and (字 := 有一群.沒看懂的(料, n)):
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
        if not 事:
            raise 不懂(f"{n['原字']} 沒有跟到任何一件事")
        if 料.有字 & {'fewer', 'less'} or any((料.卡[x]['原字'].lower() == 'more' for a in 事 for x in 料.誰(a, '樣') + 料.誰(a, '比') if x in 料.卡)) or any((料.比多少(a) for a in 事)):
            raise 不歸我('講的是差多少，歸比較')
        if '/' in v and any((h in 們 and any((x != h and 料.名(x) for x in 們)) for a in 事 for 們 in [料.誰(a, '主')])):
            raise 不懂('這件事不只這一份在做')
        if '/' in v and any((h in 料.誰(a, '受') and any((_整數(m['值']) and m['怎麼跟'] == '幾個' for x in 料.誰(a, '主') if x != h for m in 料.數.get(x, []))) for a in 事)):
            raise 缺一格('整群有幾個沒說', 料, h)
        也整 = any((m['怎麼跟'] == '幾個' and _整數(m['值']) for m in 料.數.get(h, [])))
        形 = [a for a in 事 if (a, h) in 料.形容]
        用 = 形 if 也整 and 形 or len(形) == len(事) else [a for a in 事 if a not in 形]
        從誰, 從字 = 料.從(n)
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
        出.append((int(料.卡[h]['位']), n, '剩', ({料.名(h)} | 料.飾(h)) - _剩 - _通稱 - {''}, 字, 否, ''))
    for v in 料.動們:
        for h in 料.誰(v['號'], '主'):
            if h.startswith('字') and h in 料.卡 and (h not in 做過) and (料.卡[h]['原字'].lower() in _沒說幾個):
                出.append((int(料.卡[h]['位']), '空', '', set(), *料.說(v['號'], h), ''))
    return sorted(出, key=lambda x: x[0])

def _漏數(料: 看) -> str:
    for x in 料.全部('疑'):
        h = x['號']
        if any((_整數(n['值']) or '/' in n['值'] for n in 料.數.get(h, []))) and 料.型別(h) not in _度量 and (not 料.事們(h)):
            return 料.卡[h].get('原字', h) if h in 料.卡 else h
    return ''

def 讀全(行們們: list) -> list:
    料們 = [看(x, k) for k, x in enumerate(行們們, 1)]
    try:
        行們 = _讀(料們)
        整 = {d['號']: d['值'] for d in 語.取欄(行們, '整')}
        if any((d['值'].isdigit() and 整.get(d['從'], '').isdigit() and (int(d['值']) > int(整[d['從']])) for d in 語.取欄(行們, '份'))):
            raise 不歸我('份比整群還多')
        return 行們
    except 不歸我:
        return []
    except 缺一格 as e:
        return [e.行]
    except 不懂 as e:
        return [語.行('不懂', '群和份', str(e), '')] if _歸我(料們) else []

def _歸我(料們) -> bool:
    return any(((n['怎麼跟'] in ('其中', '幾成') or '/' in n['值']) and ':' not in n['原字'] for 料 in 料們 for n in 料.全部('數'))) or any((料.句裡有('其餘') for 料 in 料們))

def _讀(料們: list) -> list:
    有 = [{**d, '號@': d['號'].split('@')[0]} for 料 in 料們 for d in 語.取欄(有一群.一句(料, 料.k), '有') if not d['單位']]
    箱 = {(料.k, h) for 料 in 料們 for h in 料.卡 if 有一群.只有一箱(料, h)}
    有 = [{**d, '情形': '有'} if d['情形'] == '每' and (int(d['句']), d['號@']) in 箱 else d for d in 有]
    份原 = [(料, x) for 料 in 料們 for x in _份們(料)]
    if not [1 for _, x in 份原 if x[1] not in ('其餘', '空')] and (not any((d['情形'] == '有' for d in 有[1:]))):
        raise 不歸我('沒有說裡面的幾份')
    if any((料.有字 & {'ratio'} or any((料.卡[h].get('原形') == 'ratio' for h in 料.卡)) for 料 in 料們)):
        raise 不歸我('講的是比例，歸比例')
    成 = lambda 料, h: [v['情形'] for v in 料.動們 if v['號'] in 料.事們(h)]
    if any(((_整數(n['值']) or '/' in n['值']) and (x := 成(料, n['跟'])) and (not set(x) & {'發生', '沒做', '能', '沒說'}) for 料 in 料們 for n in 料.全部('數'))):
        raise 不懂('有還沒發生、不知道有沒有發生的')
    if any((料.比多少() or 料.全部('角', 角色='倍') for 料 in 料們)):
        raise 不歸我('有比較或幾倍，歸比較')
    if (壞 := [d for d in 有 if d['情形'] in ('又', '比', '每', '約', '均', '要') and d['值'] != '1']):
        raise 不懂(f"{壞[0]['值']} {壞[0]['名']} 不是單純有幾個")
    群 = _整群(料們, 有, 份原)
    gk = int(群['句'])
    群料 = 料們[gk - 1]
    群意 = 群料.飾(群['號@']).union(*(群料.說(a, 群['號@'])[0] for a in 群料.事們(群['號@'])))
    if (是份 := [(料, x) for 料, x in 份原 if '/' in x[1] and 料.k < gk and x[4] and (x[4] <= 群意)]):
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
        if d is 群 or d['情形'] != '有' or d['名'] in 旁 or (d['號@'] in 料.剩們):
            continue
        if d['值'] == 群['值'] and d['名'] == 群['名']:
            if 料 is not 群料 and any((x['怎麼'] == '另外' for x in 料.全部('提到'))):
                raise 不懂(f"另外還有一群 {d['名']}")
            continue
        if 群['值'] == '':
            raise 不懂(f"全部幾個沒說，{d['值']} {d['名']} 是不是裡面的，看不出")
        if 料 is 群料 and (排 := next((h for x in 料.全部('並列') if {群['號@'], d['號@']} <= set((h := x['號們'].split('、')))), None)) and (sum((int(x['值']) for x in 有 if x is not 群 and x['句'] == 群['句'] and (x['號@'] in 排))) != int(群['值'])):
            raise 不歸我(f"{群['名']} 和 {d['名']} 是並排的兩群，歸總共")
        事 = 料.事們(d['號@'])
        前 = lambda a: int(料.卡[d['號@']]['位']) < next((int(v['位']) for v in 料.動們 if v['號'] == a))
        主事 = [a for a in 事 if d['號@'] in 料.誰(a, '主') or (前(a) and any((r['依據'] == '那裡有' for r in 料.角.get(a, [])))) or ('空' in 料.誰(a, '主') and '那裡有' not in {r['依據'] for r in 料.角.get(a, [])})]
        動 = lambda a: next((_根(v['原形']) for v in 料.動們 if v['號'] == a))
        if int(d['值']) >= int(群['值']) or not 主事 or any((料.類[a] in _變動 and (not (d['號@'] in 料.誰(a, '主') and (料.誰(a, '受') or 料.誰(a, '樣')))) for a in 主事)):
            if d['名'] in _什麼人都可能是() and int(d['值']) < int(群['值']) and (int(d['句']) == gk):
                份原.append((料, (int(料.卡[d['號@']]['位']), d['值'], '', set(), {d['名']}, False, '')))
                continue
            raise 不懂(f"{d['值']} {d['名']} 跟 {群['值']} {群['名']} 是不是同一群，沒說")
        字, 否 = (set(), False)
        for a in 主事:
            x, y = 料.說(a, d['號@'])
            字, 否 = (字 | x, 否 or y)
        份原.append((料, (int(料.卡[d['號@']]['位']), d['值'], '', 料.飾(d['號@']) | {d['名']} - {群['名']}, 字 | 料.飾(d['號@']) | {d['名']} - {群['名']}, 否, '同')))
    for 料 in 料們:
        if (漏 := _漏數(料)):
            raise 不懂(f'有數沒交代：{漏}')
    份原 = [(料, (*x[:4], x[4] - x[3], *x[5:]) if x[4] - x[3] else x) for 料, x in 份原]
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
            if 指 in ('those', 'these') and len(前面) == 1 and (not 前面[0][1] & 樣):
                母 = 前面[0][0]
            else:
                母 = _them(前面, 樣, 上[2])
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
    for d in 有:
        if d['名'] in 旁 and any((d['名'] in 樣 and 值.isdigit() and (值 != d['值']) for _, 樣, 值 in 們.values())):
            raise 不懂(f"{d['名']} 又有一個數：{d['值']}")
    return 出

def _同群(群名, 名) -> bool:
    return 名 == 群名 or _同源(名, 群名) or 名 in _什麼人都可能是() or _大類(群名, 名)

def _整群(料們, 有, 份原) -> dict:
    首 = min((料.k for 料, x in 份原), default=2)
    候 = [d for d in 有 if d['情形'] == '有' and (int(d['句']) <= 首 or 首 == 1)]
    if 首 == 1:
        起 = min((x[0] for 料, x in 份原 if 料.k == 1))
        候 = [d for d in 候 if d['句'] == '1' and int(d['數位'].split('@')[0]) < 起] or 候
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
    return bool(事實_份._不會重疊(' '.join(a), ' '.join(b)))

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
    return {d['號']: (d['從'], set(d['樣'].split()), d['值']) for d in 語.取欄(行們, '份')}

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
