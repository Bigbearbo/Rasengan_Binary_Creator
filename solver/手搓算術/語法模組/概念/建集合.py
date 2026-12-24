# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
import 螺旋語 as 語
_人類 = ('人', '一群人')
_動東西 = frozenset({'拿到', '交出去', '用掉', '用錢換進來', '用錢換出去', '放', '做出'})

@lru_cache(None)
def _根(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

@lru_cache(None)
def _是一種(小: str, 大: str) -> bool:
    from .每個帶幾 import _是一種 as 是
    return 小 == 大 or bool(是(小, 大))

@lru_cache(None)
def _會做事(原形: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('social_group.n.01', 'establishment.n.04', 'building.n.01', 'marketplace.n.02') for x in wn.synsets(原形, 'n')[:3] for p in x.hypernym_paths() for h in p))

class _句:

    def __init__(self, 行們, k):
        self.k, self.行 = (k, 行們)
        self.詞 = {}
        for d in 語.取欄(行們, '詞'):
            self.詞.setdefault(d['號'], d)
        self.代 = {d['號']: d for d in 語.取欄(行們, '代')}
        self.類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
        self.角 = 語.取欄(行們, '角')
        self.數 = 語.取欄(行們, '數')
        self.修, self.屬 = ({}, {d['號']: d['誰'] for d in self.角 if d['角色'] == '屬'})
        for d in 語.取欄(行們, '修'):
            self.修.setdefault(d['號'], set()).add(d['修'].lower())

    def 位(self, 號) -> int:
        d = self.詞.get(號) or self.代.get(號) or {}
        return int(d.get('位') or 0)

    def 幾(self, 號):
        for n in self.數:
            if n['跟'] == 號 and n['怎麼跟'] in ('幾個', '其中'):
                return (int(n['值']) if n['值'].isdigit() else None, n['怎麼跟'] == '其中')
        return (1 if self.詞.get(號, {}).get('單複') == '單' else None, False)

    def 問的(self, 號) -> bool:
        return any((n['跟'] == 號 and n['值'] == 'x' for n in self.數))

class 本:

    def __init__(self, 基本們):
        import 集合表
        self.表, self.句 = (集合表.表(), {k: _句(行, k) for k, 行 in enumerate(基本們, 1)})
        self.點, self.成, self.處, self.為, self.疑 = ({}, {}, {}, {}, [])
        self.依據 = {}
        self.葉 = {}

    def _鍵(self, 號, k):
        s = self.句[k]
        d = s.詞.get(號)
        if d and d['單複'] == '單':
            主 = s.詞.get(s.屬.get(號, ''), {}).get('原形', '')
            if 號.startswith('人') and d['原字'][:1].isupper() and (not 主):
                return ('人名', d['原形'])
            if 主:
                return ('誰的', 主, _根(d['原形']))
        return ('這一個', 號, k)

    def _元(self, 號, k):
        鍵 = self._鍵(號, k)
        if 鍵 not in self.點:
            幾, _ = self.句[k].幾(號)
            型 = ''.join((c for c in 號 if not c.isdigit()))
            self.點[鍵] = i = self.表.新(型, 幾, [], f'句{k}', f'{號}@{k}')
            self.葉[i] = (號, k)
        return self.點[鍵]

    def _找處(self, 號, k):
        d = self.句[k].詞.get(號)
        if not d or d['單複'] != '單':
            return None
        飾, 主 = (self.句[k].修.get(號, set()), self.句[k].屬.get(號))
        主 = self.句[k].詞.get(主, {}).get('原形', '')
        中 = []
        for i, (h, j) in self.處.items():
            e = self.句[j].詞.get(h)
            飾2, 主2 = (self.句[j].修.get(h, set()), self.句[j].詞.get(self.句[j].屬.get(h, ''), {}).get('原形', ''))
            if e and e['單複'] == '單' and ((h, j) == (號, k) or (_根(e['原形']) == _根(d['原形']) and (飾 <= 飾2 or 飾2 <= 飾) and (not 主 or not 主2 or 主 == 主2))):
                中.append(i)
        準 = [i for i in 中 if self.處[i] == (號, k)]
        return (準 or 中)[0] if len(準 or 中) == 1 else None

    def _收(self, 集們):
        名 = {}
        for 份, 行們 in enumerate(集們):
            for d in 語.取欄(行們, '集'):
                幾 = int(d['個數']) if d['個數'].isdigit() else None
                i = self.表.新('集', None, [], d['為什麼'], f'集{len(self.成) + 1}')
                名[份, d['代號']], self.成[i], self.為[i] = (i, [], (d['為什麼'], 幾))
                if '@' in d['在哪']:
                    h, k = d['在哪'].split('@')
                    self.處[i] = (h, int(k))
            self.疑 += [r for r in 行們 if 語.種類(r) == '疑']
        for 份, 行們 in enumerate(集們):
            for d in 語.取欄(行們, '集'):
                i = 名[份, d['代號']]
                for m in d['成員'].split():
                    if '@' not in m:
                        j = 名.get((份, m))
                        if j is None:
                            self.疑.append(語.行('疑', d['代號'], f'成員 {m} 找不到', '建集合'))
                            continue
                    else:
                        h, k = m.split('@')
                        if int(k) not in self.句 or self.句[int(k)].問的(h):
                            continue
                        j = self._找處(h, int(k))
                        j = j if j not in (None, i) else self._元(h, int(k))
                    if j not in self.成[i]:
                        self.成[i].append(j)
                        self.表.節點[i]['成員'].append(j)
                        self.表.關(j, '成員' if j in self.葉 else '子集', i)
        self._互斥()

    def _互斥(self):
        並 = [set(self.成[i]) for i in self.成 if self.為[i][0] == '並列']
        點 = list(self.葉)
        for n, a in enumerate(點):
            for b in 點[n + 1:]:
                if self._不重疊(a, b, 並):
                    self.表.標互斥(a, b)

    def _不重疊(self, a, b, 並) -> bool:
        (h, k), (g, j) = (self.葉[a], self.葉[b])
        s, t = (self.句[k], self.句[j])
        x, y = (s.詞.get(h), t.詞.get(g))
        if not x or not y or s.幾(h)[1] or t.幾(g)[1]:
            return False
        if x['單複'] == y['單複'] == '單':
            return True
        if any(({a, b} <= m for m in 並)):
            return True
        裝a, 裝b = (self._裝在(a), self._裝在(b))
        if 裝a and 裝b and (not 裝a & 裝b):
            return True
        甲, 乙 = (x['原形'], y['原形'])
        return not (h.startswith(_人類) or g.startswith(_人類)) and (not _是一種(甲, 乙)) and (not _是一種(乙, 甲))

    def _裝在(self, a) -> set:
        return {i for i, 們 in self.成.items() if a in 們 and self.為[i][0] == '放在一起'}

    def 員(self, i) -> list:
        return list(self.成.get(i, []))

    def 葉們(self, i, 過=()) -> list:
        出 = []
        for j in self.成.get(i, []):
            出 += [j] if j in self.葉 else [] if j in 過 else self.葉們(j, (*過, i))
        return list(dict.fromkeys(出))

    def 共(self, i, 只要: str | None=None) -> tuple:
        葉 = [a for a in self.葉們(i) if 只要 is None or _是一種(self._字(a)['原形'], 只要)]
        if not 葉:
            return (None, '裡面沒有這種東西')
        if (沒 := [a for a in 葉 if self.表.數(a) is None]):
            return (None, f"{'、'.join(map(self.叫, 沒))} 有幾個沒說")
        n = self.表.加總(葉) if len(葉) > 1 else self.表.數(葉[0])
        if n is None:
            return (None, f"{'、'.join(map(self.叫, 葉))} 有沒有重疊沒說")
        說 = self.為[i][1] if i in self.為 and 只要 is None else None
        return (n, '') if 說 in (None, n) else (None, f'說 {說} 個，點到的是 {n} 個')

    def _字(self, a) -> dict:
        h, k = self.葉[a]
        return self.句[k].詞.get(h) or self.句[k].代.get(h) or {'原形': '', '原字': h}

    def 叫(self, i) -> str:
        if i in self.葉:
            h, k = self.葉[i]
            主 = self.句[k].詞.get(self.句[k].屬.get(h, ''), {}).get('原字', '')
            return f"{主} 的 {self._字(i)['原字']}" if 主 else self._字(i)['原字']
        頭 = self.句[self.處[i][1]].詞[self.處[i][0]]['原字'] if i in self.處 and self.為[i][0] == '放在一起' else ''
        return f"{頭}（{'、'.join(map(self.叫, self.成[i]))}）" if 頭 else '、'.join(map(self.叫, self.成[i]))

    def _到那時(self, i, k) -> frozenset:
        return frozenset((j for j in self.成[i] if (self.葉[j][1] if j in self.葉 else max((self.葉[a][1] for a in self.葉們(j)), default=0)) < k))

    def _是人(self, 員) -> bool:
        return all((self.葉[a][0].startswith(_人類) for j in 員 for a in ([j] if j in self.葉 else self.葉們(j))))

    def 連(self, k, 號, 行們=None) -> tuple:
        s = _句(行們, k) if 行們 is not None else self.句[k]
        if 號 in s.詞:
            return self._連名詞(s, 號)
        if '多' not in s.代.get(號, {}).get('線索', '').split():
            return (None, None, '不是一群的代名詞')
        幾, _ = s.幾(號)
        要人 = self._要什麼(s, 號)
        if 要人 is not False and (群 := self._真並列(s, 號)):
            return self._連並列(s, 號, 群, 幾)
        候, 對上, 只 = (self._候選(s, 號, 要人), False, False)
        if 幾 is not None and (準 := {員: i for 員, i in 候.items() if self._人數(員) == 幾}):
            候, 幾, 對上 = (準, None, True)
        elif 幾 is not None and len((人 := self._有名字的(k))) == 幾:
            候, 幾, 對上 = ({人: None}, None, True)
        if len(候) != 1:
            return (None, 幾, '前面沒有一群可以連' if not 候 else f"可以是 {'；或是 '.join(sorted((self._叫員(員) for 員 in 候)))}")
        員, i = next(iter(候.items()))
        if 幾 is None and (not 對上) and self._全是人(員) and (漏 := (self._漏了誰(s, 員) or self._沒點到(s, 員))) and (not (只 := self._只剩一種複數(s, 員))):
            return (None, 幾, f'{漏} 算不算在裡面，沒說')
        if i is None:
            節 = [self._元(x[1], x[2]) if isinstance(x, tuple) else x for x in sorted(員, key=str)]
            i = 節[0] if len(節) == 1 else self._暫(節, f'句{k} 前面點到的')
        elif i in self.成 and 員 != frozenset(self.成[i]):
            i = self._暫([x for x in self.成[i] if x in 員], f'{i}到句{k}')
        self.依據[k, 號] = '人數對上' if 對上 else '只有一群'
        return (i, 幾, self._一起算嗎(員) if 只 else '')

    def _真並列(self, s, 號) -> dict:
        群 = {}
        for j, t in sorted({**self.句, s.k: s}.items()):
            if j > s.k:
                break
            人 = {h: d for h, d in t.詞.items() if h.startswith('人') and d['位'] != '' and (j < s.k or t.位(h) < s.位(號))}
            名 = {h for h, d in 人.items() if d['單複'] == '單' and d['原字'][:1].isupper()}
            就是 = {g: h for g, e in 人.items() if g in t.屬 and g not in 名 for h in 名 if 0 < t.位(h) - t.位(g) - len(e['原字']) <= 2}
            有角 = {x['誰'] for x in t.角}
            for 動 in dict.fromkeys((x['號'] for x in t.角 if x['角色'] == '主')):
                們 = {x['誰'] for x in t.角 if x['號'] == 動 and x['角色'] == '主' and (x['誰'] in 人)}
                if len(們) > 1:
                    尾 = max(map(t.位, 們))
                    們 |= {h for h in 名 - 有角 if t.位(h) < 尾}
                    們 = {就是.get(h, h) for h in 們}
                    群.setdefault(frozenset((self._鍵(h, j) if j in self.句 else ('人名', 人[h]['原形']) for h in 們)), (j, sorted(們, key=t.位)))
        return {x: y for x, y in 群.items() if len(x) > 1}

    def _連並列(self, s, 號, 群, 幾) -> tuple:
        if s.k not in self.句:
            self.句[s.k] = s
        中 = {x: y for x, y in 群.items() if len(x) == 幾} if 幾 else 群
        全 = {鍵: (j, h) for j, 們 in 群.values() for h in 們 for 鍵 in [self._鍵(h, j)]}
        if not 中 and len(全) == 幾:
            中 = {frozenset(全): None}
        if not 中 and 幾 is not None:
            return (None, 幾, f'說 {幾} 個，前面並列的人數對不上')
        if len(中) > 1:
            return (None, 幾, '並列的不只一群：' + '；'.join(('、'.join((self.句[j].詞[h]['原字'] for h in 們)) for j, 們 in 中.values())))
        if 幾 is None and any(({'單', '人'} <= set(d['線索'].split()) and (not any((x['誰'] == 代 and x['角色'] in ('主', '屬') for x in s.角))) for 代, d in s.代.items())):
            return (None, None, '這句另外說了一個人，不知道是不是群裡的')
        (這群, 在), = 中.items()
        節 = [self._元(h, j) for j, h in 全.values()] if 在 is None else [self._元(h, 在[0]) for h in 在[1]]
        i = next((i for i in self.成 if frozenset(self.成[i]) == frozenset(節)), None) or self._暫(節, f'句{s.k} 並列')
        self.依據[s.k, 號] = '並列' if 幾 is None else '人數對上'
        return (i, None, '')

    def _只剩一種複數(self, s, 員) -> bool:
        前 = [(h, j, t.詞[h]) for h, j, t in self._前面的(s, '') if h.startswith('人')]
        return len(self._節(員)) == 1 and len({d['原形'] for _, _, d in 前 if d['單複'] == '多'}) == 1 and (len({self._鍵(h, j) for h, j, d in 前 if d['單複'] == '單'}) == 1)

    def _一起算嗎(self, 員) -> str:
        import 文法部件
        (h, j), = self._節(員)
        t = self.句[j]
        原 = {d['號']: d['原形'] for d in 語.取欄(t.行, '動')}
        for x in t.角:
            if x['誰'] == h and (x['角色'] == '帶' or t.類.get(x['號']) == '有' or 原.get(x['號']) in 文法部件.字表()['常一起算的']):
                主 = next((y['誰'] for y in t.角 if y['號'] == x['號'] and y['角色'] == '主' and (y['誰'] != h)), None)
                if 主:
                    return f"{(t.詞.get(主) or t.代.get(主) or {'原字': 主})['原字']} 算不算在內，沒說"
        return ''

    def _節(self, 員) -> list:
        return [(x[1], x[2]) if isinstance(x, tuple) else self.葉[a] for x in 員 for a in ([x] if isinstance(x, tuple) or x in self.葉 else self.葉們(x))]

    def _全是人(self, 員) -> bool:
        return all((h.startswith('人') for h, _ in self._節(員)))

    def _沒點到(self, s, 員) -> str:
        有 = {self._鍵(h, j) for h, j in self._節(員)}
        for a in self._有名字的(s.k):
            h, j = self.葉[a]
            if self._鍵(h, j) not in 有:
                return self.叫(a)
        return ''

    def _暫(self, 節, 名):
        j = self.表.新('集', None, 節, '代指', 名)
        self.成[j], self.為[j] = (節, ('代指', None))
        return j

    def _前面的(self, s, 號) -> list:
        物主 = {(j, 主) for j, t in {**self.句, s.k: s}.items() for 主 in t.屬.values()}
        出 = [(h, j, t) for j, t in self.句.items() if j < s.k for h in t.詞]
        出 += [(h, s.k, s) for h in s.詞 if s.詞[h]['位'] != '' and int(s.詞[h]['位']) < s.位(號)]
        return [(h, j, t) for h, j, t in 出 if t.詞[h]['位'] != '' and (not h.startswith(('度量', '時間', '錢'))) and (t.詞[h]['單複'] == '單' or (j, h) not in 物主)]

    def _候選(self, s, 號, 要人) -> dict:
        對 = lambda h: 要人 is None or h.startswith(_人類) == 要人
        if s.k not in self.句:
            self.句[s.k] = s
        候, 弱 = ({}, set())
        for i in [i for i in self.成 if self.為[i][0] != '代指']:
            員 = self._到那時(i, s.k)
            if 員 and (len(員) > 1 or self._多(員)) and (要人 is None or self._是人(員) == 要人):
                候.setdefault(員, i)
                if self.為[i][0] == '同一件事':
                    弱.add(員)
        前 = self._前面的(s, 號)
        在集 = {self.葉[a] for 員 in 候 for x in 員 for a in ([x] if x in self.葉 else self.葉們(x))}
        散 = {}
        for h, j, t in 前:
            d = t.詞[h]
            if d['單複'] == '多' and 對(h) and ((h, j) not in 在集) and (not t.問的(h) or j == s.k):
                鍵 = (_根(d['原形']), frozenset(t.修.get(h, ()))) if t.幾(h)[0] is None else (h, j)
                散[鍵] = frozenset([('字', h, j)])
            elif d['單複'] == '單' and 要人 and (not h.startswith('人')) and self._開店的(t, h):
                散[_根(d['原形'])] = frozenset([('字', h, j)])
        候.update({x: None for x in 散.values()})
        if 要人 is not False and (not any((len(員) > 1 for 員 in 候))):
            for h, j, t in 前:
                if 候 and j < s.k and (t.詞[h]['單複'] == '單') and (not h.startswith('人')) and any((d['誰'] == h and d['角色'] == '主' and (t.類.get(d['號'], '是') not in ('是', '有', '不明')) for d in t.角)):
                    候.setdefault(frozenset([('字', h, j)]), None)
        人 = frozenset((self._元(h, j) for h, j, _ in 前 if j == s.k and h.startswith('人') and (s.詞[h]['單複'] == '單') and s.詞[h]['原字'][:1].isupper()))
        if len(人) > 1 and 要人 is not False:
            候.setdefault(人, None)
            弱 |= {x for x in 候 if x < 人}
        return {x: i for x, i in 候.items() if not (x in 弱 and any((x < y for y in 候)))}

    @staticmethod
    def _開店的(t, h) -> bool:
        return h.startswith(('一群人', '地方', '不明', '東西')) and any((d['誰'] == h and d['角色'] == '主' and (t.類.get(d['號'], '是') not in ('是', '不明')) for d in t.角)) and _會做事(t.詞[h]['原形'])

    def _有名字的(self, k) -> frozenset:
        return frozenset((self._元(h, j) for j, t in list(self.句.items()) if j <= k for h, d in t.詞.items() if h.startswith('人') and d['單複'] == '單' and d['原字'][:1].isupper() and (h not in t.屬.values())))

    def _漏了誰(self, s, 員) -> str:
        if any(('單' in d['線索'].split() and any((x['誰'] == 號 and x['角色'] != '屬' for x in s.角)) for 號, d in s.代.items())):
            return ''
        位們 = [self.葉[a] for x in 員 if not isinstance(x, tuple) for a in ([x] if x in self.葉 else self.葉們(x))] + [(x[1], x[2]) for x in 員 if isinstance(x, tuple)]
        主們 = set()
        for h, j in 位們:
            t = self.句[j]
            if not h.startswith(_人類):
                return ''
            主 = t.屬.get(h, '')
            if not 主:
                主 = next((x['誰'] for d in t.角 if d['誰'] == h and d['角色'] == '受' and (t.類.get(d['號']) == '有') for x in t.角 if x['號'] == d['號'] and x['角色'] == '主'), '')
            if 主 in t.代 or (主 in t.詞 and 主.startswith('人')):
                主們.add((主, j))
        for 主, j in 主們:
            鍵 = self._鍵(主, j) if 主 in self.句[j].詞 else None
            if 鍵 is None and any((self._字(a)['原字'][:1].isupper() for a in (y for x in 員 if not isinstance(x, tuple) for y in ([x] if x in self.葉 else self.葉們(x))))):
                continue
            if 鍵 is None or self.點.get(鍵) not in 員:
                return (self.句[j].詞.get(主) or self.句[j].代[主])['原字']
        return ''

    def _多(self, 員) -> bool:
        return any((j not in self.葉 or self._字(j).get('單複') == '多' for j in 員))

    def _人數(self, 員):
        葉 = [a for j in 員 if not isinstance(j, tuple) for a in ([j] if j in self.葉 else self.葉們(j))]
        if not 葉:
            (_, h, j), = 員
            return self.句[j].幾(h)[0]
        數 = [self.表.數(a) for a in 葉]
        return None if None in 數 else self.表.加總(葉) if len(葉) > 1 else 數[0]

    def _叫員(self, 員) -> str:
        return '、'.join(sorted((self.句[j[2]].詞[j[1]]['原字'] if isinstance(j, tuple) else self.叫(j) for j in 員)))

    def _要什麼(self, s, 號):
        for d in s.角:
            if d['誰'] == 號 and d['角色'] == '主':
                return True if s.類.get(d['號'], '是') not in ('是', '不明') else None
            if d['誰'] == 號 and d['角色'] == '受' and (s.類.get(d['號']) in _動東西) and (sum((x['號'] == d['號'] and x['角色'] in ('受', '到') for x in s.角)) == 1):
                return False
        return None

    def _連名詞(self, s, 號):
        d = s.詞[號]
        字們 = {_根(d['原形']), *map(_根, s.修.get(號, ()))} | {_根(s.詞[x['誰']]['原形']) for x in s.角 if x['號'] == 號 and x['角色'] in ('屬', '內') and (x['誰'] in s.詞)}
        中 = {frozenset(self.成[i]): i for i, (h, k) in self.處.items() if k <= s.k and _根(self.句[k].詞[h]['原形']) in 字們}
        if len(中) == 1:
            return (next(iter(中.values())), None, '')
        return (None, None, f"可以是 {'；或是 '.join(map(self._叫員, 中))}" if 中 else '前面沒有這一群')

def 建(集們: list, 基本們: list) -> 本:
    b = 本(基本們)
    b._收(集們)
    return b
