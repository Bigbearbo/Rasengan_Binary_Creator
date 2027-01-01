# -*- coding: utf-8 -*-
from __future__ import annotations
from dataclasses import dataclass, field
from functools import lru_cache
import 螺旋語 as 語
from 基本.查 import 用處的字
from 常識 import 集合
from 常識.兩半 import 另一種
from 概念.每個帶幾 import _硬幣
from 概念.總共 import _什麼人都可能是, _根, 是一種
_開頭 = {'人': '人物', '動物': '動物', '地方': '地點', '容器': '容器'}
_不發 = ('時間', '錢', '度量')
_人的通稱 = {'person', '人'}

class 不懂(Exception):
    pass

@dataclass(eq=False)
class 卡:
    名: str
    型: str
    原: str
    數: int | None
    樣: frozenset = frozenset()
    主: '卡 | None' = None
    句: int = 0
    單: bool = False
    人名: bool = False
    在: '卡 | None' = None
    走了: bool = False
    說了有幾個: bool = False
    每: int | None = None
    不好說: bool = False
    待過: list = field(default_factory=list)
    不是樣: frozenset = frozenset()
    分出來的: bool = False
    句分: int = 0
    另外的: bool = False
    也是: frozenset = frozenset()
    不是原: frozenset = frozenset()
    搬的: bool = False
    是其中: '卡 | None' = None
    泛: bool = False

@lru_cache(None)
def _是人字(名: str) -> bool:
    if 名 in _人的通稱 | _什麼人都可能是():
        return True
    if not 是一種(名, 'person'):
        return False
    if 名.isascii() and 集合.屬於(名, 'animal')['值'] == 1 and ('上位類' in 集合.屬於(名, 'animal')['句']):
        return False
    return not 名.isascii() or '類別＝' not in 集合.屬於(名, 'person')['句'] or 集合.往上有(名, 'person')

@lru_cache(None)
def _一群人的字() -> frozenset:
    from 集合表 import _集合名詞
    return frozenset(_集合名詞)

@lru_cache(None)
def _沒點名() -> frozenset:
    import 字義
    return frozenset(字義._單['沒有人'] + 字義._單['不知幾個'])

def 是人名(料, h) -> bool:
    return 料.型別(h) == '人' and 料.卡[h]['原字'].lower() not in _沒點名() and (料.卡[h].get('單複') == '單') and (not 料.是代(h)) and (料.卡[h]['原字'][:1].isupper() or (not 料.卡[h]['原字'].isascii() and bool(料.全部('提到', 號=h, 怎麼='名字'))))

@lru_cache(None)
def _不同時(a: str, b: str) -> bool:
    from 份與整體 import _詞
    return a != b and any((a in g and b in g for g in _詞['互斥組'].values()))

def 是另一種(卡片: 卡, 名: str) -> bool:
    return any((另一種(卡片.原, 群) == 名 for 群 in 卡片.也是))

def 是(卡片: 卡, 名: str, 樣=frozenset()):
    知 = True if 名 == 卡片.原 or 名 in 卡片.也是 or (名 not in 卡片.不是原 and any((另一種(x, 卡片.原) == 名 for x in 卡片.不是原))) else False if 名 in 卡片.不是原 or 是另一種(卡片, 名) else None if 卡片.人名 else 是一種(卡片.原, 名)
    if not 樣 and (名 in 卡片.也是 or (名 not in 卡片.不是原 and any((另一種(x, 卡片.原) == 名 for x in 卡片.不是原)))):
        return True
    換 = [(m, 集合.換掉了嗎(m, 卡片.原)) for m in sorted(卡片.樣 - {m.removeprefix('不:') for m in 樣}) if 知 is True and m.isalpha() and m.isascii()]
    if (換了 := [m for m, v in 換 if v is not False]):
        整們 = {是一種(f'{m} {卡片.原}', 名) if 名 != 卡片.原 else False if v else None for m, v in 換 if m in 換了}
        return True if True in 整們 else False if 整們 == {False} and all((v for m, v in 換 if m in 換了)) else None
    if 名 == 卡片.原 and (not 卡片.人名) and (not any((m.startswith('不:') for m in 樣))) and (樣 <= 卡片.樣):
        return True
    if 知 is True and (not 卡片.人名) and (not 樣) and (not _是人字(名)):
        return True
    if 卡片.型 != '人' and (卡片.原 in _一群人的字() or (卡片.型 == '一群人' and _是人字(名))):
        return True if 名 == 卡片.原 else None if _是人字(名) else 知
    if 卡片.型 != '人' and _是人字(名):
        return None if _是人字(卡片.原) else False
    if 卡片.人名 and (not _是人字(名)) and (名 != 'animal'):
        return False
    if 卡片.人名 or (卡片.原 in _什麼人都可能是() and 卡片.型 == '人' and (是一種(卡片.原, 名) is not True)):
        像 = True if 名 in _人的通稱 or 名 == 卡片.原 else None if 卡片.型 == '人' and 名 not in _什麼人都可能是() | {'animal'} or 卡片.人名 else False
    else:
        像 = True if 名 == 卡片.原 else 知
        if 名 in _人的通稱 and 卡片.型 == '人':
            像 = True if _是人字(卡片.原) or not 卡片.原.isascii() else None if 集合.有人當人用(卡片.原) else False
        if 像 is not True and any((m.isalpha() for m in 卡片.樣)):
            整們 = [是一種(f'{m} {卡片.原}', 名) for m in sorted(卡片.樣) if m.isalpha() and 是一種(f'{m} {卡片.原}', 卡片.原) is not False]
            像 = True if True in 整們 else None if 像 is None or None in 整們 else 像
        if 像 is not True and 名 not in 卡片.不是原 and 是一種(名, 卡片.原):
            像 = None
    反 = {m[2:] for m in 樣 if m.startswith('不:')}
    if 像 and 反:
        樣 = 樣 - {f'不:{m}' for m in 反}
        if 反 & 卡片.樣:
            return False
        像 = 像 if all((m in 卡片.不是樣 or any((_不同時(m, x) for x in 卡片.樣)) for m in 反)) else None
    if 像 and 樣 & 卡片.不是樣:
        return False
    if 像 and (not 樣 <= 卡片.樣):
        return None if not 卡片.樣 else False
    return 像

class 卡本:

    def __init__(self):
        self.卡們: list[卡] = []
        self.說到: dict = {}

    def 新(self, 料, k, h, 數, 照=None, **別的) -> 卡:
        d, 型 = ({'原形': 照.原}, 照.型) if 照 else (料.卡[h], 料.型別(h))
        頭 = _開頭.get(型, '物品')
        n = sum((c.名.rstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') == 頭 for c in self.卡們))
        c = 卡(頭 + (chr(65 + n) if n < 26 else str(n)), 型, d['原字'] if 別的.get('人名') else _根(d['原形']), 數, 句=k, 單=d.get('單複') == '單' if 數 is None else 數 == 1, **別的)
        c.也是 = frozenset().union(*(x.也是 for x in self.卡們 if x.原 == c.原 and (not c.人名)))
        self.卡們.append(c)
        return c

    @staticmethod
    def 原名(料, h) -> str:
        return _根(料.卡[h]['原形'])

    def 樣子(self, 料, h) -> frozenset:
        號 = {n['值'].lower() for n in 料.數.get(h, []) if n['怎麼跟'] == '編號'}
        return frozenset({m['修'].lower() for m in 料.修.get(h, [])} | 號) - {'other', 'both', 'all', 'same', 'more', 'another', 'own'} - 用處的字('指前面那個')

    def 幾個(self, 料, h):
        for n in 料.數.get(h, []):
            if n['怎麼跟'] == '編號':
                continue
            if n['值'].isdigit():
                return (int(n['值']), n)
            if 料.數是(n, '沒有'):
                return (0, n)
        return (1 if 料.卡[h].get('單複') == '單' else None, None)

    def 算(self, c: 卡, 名: str, 樣=frozenset()):
        像 = 是(c, 名, 樣)
        if 像 is True and c.原 != 名 and any((x is not c and x.原 == 名 and (not x.樣) and (x.句 == c.句) and (x.在 is c.在) and ((x.每 is None) == (c.每 is None)) for x in self.卡們)):
            return False
        if 像 is not True and 名 == 'member' and (not 樣) and _是人字(c.原) and (c.在 is not None) and (c.在.型 == '一群人' or c.在.原 in _一群人的字()):
            return True
        if 像 is None and 是(c, 名) is None and (not (c.型 != '人' and _是人字(c.原))) and (not c.人名) and (c.原 not in _什麼人都可能是() | _一群人的字()) and (not (c.型 == '一群人' and _是人字(名))) and (not c.原.endswith(名)):
            有 = [x for x in self.卡們 if x is not c and 是(x, 名)]
            if any((x.原 == 名 for x in 有)) and 是一種(名, c.原) is not True or (有 and any((x.在 is c for x in self.卡們))):
                return False
        return 像

    def 一起有的那群(self, 料, k, h) -> '卡 | None':
        if 料.是代(h) and (k, h) not in self.說到 and any((n['怎麼跟'] == '其中' and n['值'] == '1' for n in 料.數.get(h, []))):
            群 = [c for c in self.卡們 if c.句 < k and (not c.走了) and (not c.單) and (c.型 in ('人', '一群人')) and ((c.數 or 0) > 1)]
            return 群[0] if len(群) == 1 and any((c.在 is 群[0] and c.每 is None for c in self.卡們)) else None
        if (k, h) in self.說到 or h not in 料.卡 or h.startswith('字') or 料.是代(h) or (料.型別(h) in _不發 and 料.型別(h) != '地方'):
            return None
        數, 行 = self.幾個(料, h)
        if 數 != 1 or not 行 or 行['原字'].lower() not in ('one', '1', '一') or self.樣子(料, h):
            return None
        群 = [c for c in self.卡們 if c.句 < k and (not c.走了) and (not c.是其中) and (c.原 == self.原名(料, h)) and ((c.數 or 0) > 1)]
        return 群[0] if len(群) == 1 and any((c.在 is 群[0] and c.每 is None for c in self.卡們)) else None

    def 認(self, 料, k, h) -> list:
        if (k, h) not in self.說到 and 料.是代(h) and (群 := self.一起有的那群(料, k, h)):
            if any((c.是其中 is 群 for c in self.卡們)):
                raise 不懂(f'是不是前面那一個 {群.原}，沒說')
            self.說到[k, h] = [self.新(料, k, h, 1, 照=群, 在=群, 是其中=群)]
        if (k, h) not in self.說到:
            self.說到[k, h] = self._代(料, k, h) if 料.是代(h) else self._認(料, k, h)
        return self.說到[k, h]

    def _認(self, 料, k, h) -> list:
        if h not in 料.卡 or h.startswith('字'):
            raise 不懂(f'{(料.字(h) if h in 料.卡 else h)} 是什麼，看不出來')
        if 料.型別(h) in _不發 and (not (料.型別(h) == '度量' and (not 料.數.get(h)))) and (not _硬幣(料.卡[h]['原形'])):
            raise 不懂(f'{料.字(h)} 不是一個一個的東西')
        d, 怎麼 = (料.卡[h], {x['怎麼'] for x in 料.全部('提到', 號=h)})
        if any((n['怎麼跟'] == '編號' for n in 料.數.get(h, []))):
            怎麼 = {'第幾個'}
        if 怎麼 == {'名字'} and (同名 := [c for c in self.卡們 if c.人名 and c.原.lower() == d['原字'].lower()]):
            return 同名[:1]
        數, 行 = self.幾個(料, h)
        if (群 := self.一起有的那群(料, k, h)):
            if any((c.是其中 is 群 for c in self.卡們)):
                raise 不懂(f'是不是前面那一個 {群.原}，沒說')
            return [self.新(料, k, h, 1, 在=群, 是其中=群)]
        樣, 根 = (self.樣子(料, h), _根(d['原形']))
        if 行 and 行['怎麼跟'] not in ('幾個', '其中') or any((n['值'] == 'x' or '/' in n['值'] for n in 料.數.get(h, []))):
            raise 不懂(f'{料.字(h)} 的數不是單純有幾個')
        if '第幾個' not in 怎麼 and 是人名(料, h) and (not d['屬於']):
            return [next((c for c in self.卡們 if c.人名 and c.原 == d['原字']), None) or self.新(料, k, h, 1, 人名=True)]
        主 = self.認(料, k, 主們[0]) if (主們 := 料.誰(h, '屬')) else []
        if len(主) > 1:
            raise 不懂('東西是好幾個人的')
        同句也算 = '前面的' in 怎麼 and d['單複'] == '單'
        前 = [c for c in self.卡們 if (c.句 < k or (同句也算 and c.單)) and (not c.人名) and (c.原 == 根) and (樣 <= c.樣 or (c.樣 <= 樣 and (not c.樣))) and (not 主 or c.主 is 主[0] or c.在 is 主[0])]
        if d['單複'] != '單':
            前 = [c for c in 前 if not c.是其中]
        if 樣 and (有樣 := [c for c in 前 if 樣 <= c.樣]):
            前 = 有樣
        elif 樣 and 前 and ('前面的' in 怎麼) and (d['單複'] != '單'):
            raise 不懂(f"{' '.join(sorted(樣))} 的 {料.字(h)} 有幾個，沒說")
        全 = any((料.數是(n, '全部') for n in 料.數.get(h, []))) or '兩個都' in 怎麼 or any((n['值'] == 'both' for n in 料.數.get(h, [])))
        if 全:
            前 = [c for c in 前 if not c.走了]
        if any((n['怎麼跟'] == '其中' for n in 料.數.get(h, []))) and (not 全):
            raise 不懂(f'{料.字(h)} 說的是其中幾個，歸群和份')
        if '另外' in 怎麼 and any((m['修'].lower() == 'other' for m in 料.修.get(h, []))):
            if len(前) != 1 or not d['單複'] == '單':
                raise 不懂('the other 是哪些，看不出來')
            return [self.新(料, k, h, 1, 樣=樣 | {'other'})]
        if '前面的' in 怎麼 or '第幾個' in 怎麼 or 全 or (主 and 前):
            準 = [c for c in 前 if c.樣 == 樣] if d['單複'] == '單' and len(前) > 1 else 前
            if d['單複'] == '單' and (not 全):
                準 = [c for c in 準 if c.單]
                if len(準) == 1:
                    return 準
                if 準 or 前:
                    raise 不懂(f'the {料.字(h)} 是哪一個，看不出來')
                if 料.型別(h) == '人' and any((c.人名 for c in self.卡們)):
                    raise 不懂(f'the {料.字(h)} 是不是前面那個人，沒說')
                return [self.新(料, k, h, 1, 樣=樣, 主=主[0] if 主 else None)]
            if 前:
                說 = 2 if any((n['值'] == 'both' for n in 料.數.get(h, []))) else 數 if 行 else None
                if 說 is not None and (None in [c.數 for c in 前] or sum((c.數 for c in 前)) != 說):
                    raise 不懂(f'說 {說} 個 {料.字(h)}，前面數出來不一樣')
                return 前
            if not 行:
                raise 不懂(f'the {料.字(h)} 前面沒說過')
        elif 怎麼 == {'沒說'} and d['單複'] == '單' and (len(前) == 1) and 前[0].單 and (not 行):
            return 前
        elif 怎麼 - {'新的', '沒說', '沒有', '誰的', '另外', '第幾個'}:
            raise 不懂(f'{料.字(h)} 是怎麼提到的，看不出來')
        if 行 and len(前) == 1 and (前[0].數 is None) and (前[0].每 is None) and (前[0].樣 == 樣) and (not 前[0].搬的):
            前[0].數, 前[0].句, 前[0].單 = (數, k, 數 == 1)
            return 前
        if 前 and 行 is None and (d['單複'] != '單'):
            raise 不懂(f'{料.字(h)} 是不是前面那些，沒說')
        return [self.新(料, k, h, 數, 樣=樣, 主=主[0] if 主 else None)]

    def _代(self, 料, k, h) -> list:
        import 文法部件
        import 補空格
        import 集合表
        字 = 料.字(h).lower()
        數, 性 = (文法部件.字表()['人稱'].get(字) or ['', ''])[:2]
        if (線 := (set(料.卡[h].get('線索', '').split()) if not 字.isascii() else set())):
            數, 性 = (next(iter(線 & {'單', '複', '多'}), ''), next(iter(線 & {'男', '女'}), ''))
            數 = {'多': '複'}.get(數, 數)
        人 = [c for c in self.卡們 if c.型 == '人' and (not c.走了)]
        自己 = {id(c) for (j, g), 們 in self.說到.items() if j == k and g != h and (g in 料.誰(next((r['號'] for r in 料.全部('角', 誰=h)), ''), '主')) for c in 們}
        if not 字.isascii() and 數 == '單' and any((c.單 and c.句 < k for c in 人)):
            中 = [c for c in 人 if c.單 and c.句 < k and (id(c) not in 自己)]
        elif 數 == '單' and 性 in ('男', '女'):
            別 = {'男': 'm', '女': 'f'}[性]
            中 = [c for c in 人 if c.單 and id(c) not in 自己 and (補空格._性別(c.原) in (None, 別) if c.人名 else 集合表._型別(c.原)[1].get('性') in (None, 性))]
            if len(中) > 1 and len((前面 := [c for c in 中 if c.句 < k])) == 1:
                中 = 前面
        elif 數 == '單':
            中 = [c for c in self.卡們 if c.型 != '人' and c.單 and (c.句 == max((x.句 for x in self.卡們 if x.型 != '人' and x.單 and (x.句 < k)), default=0))]
        elif 數 == '複':
            if 料.誰(next((r['號'] for r in 料.全部('角', 誰=h)), ''), '受') == [h] and any((料.類.get(r['號']) in ('拿到', '交出去', '用掉', '放', '用錢換進來', '用錢換出去') for r in 料.全部('角', 誰=h))):
                raise 不懂(f'{字} 說的是哪些東西，看不出來')
            return self._他們(k, [c for c in 人 if id(c) not in 自己 and (not c.是其中)])
        else:
            raise 不懂(f'{字} 是誰，看不出來')
        if len(中) != 1:
            raise 不懂(f'{字} 是誰，看不出來')
        return 中

    def _他們(self, k, 人) -> list:
        並 = {}
        for (j, g), 們 in self.說到.items():
            if j < k and all((c.型 == '人' for c in 們)):
                並.setdefault(j, []).extend((c for c in 們 if c not in 並.get(j, []) and c in 人))
        for j in sorted(並, reverse=True):
            if j in self.並排句 and 並[j]:
                if (哪 := 並[j][0].在) is not None and 哪.型 != '人' and all((c.在 is 哪 for c in 並[j])):
                    return [c for c in 人 if c.在 is 哪]
                if len(並[j]) < 2:
                    break
                後 = [c for c in 人 if c not in 並[j]]
                if any((c.句 < j for c in 後)):
                    break
                return 並[j]
        if len(人) == 1 and (not 人[0].單):
            return 人
        if len(人) == 2 or (人 and all((c.說了有幾個 for c in 人))):
            return 人
        raise 不懂('they 是哪幾個，看不出來')
    並排句: frozenset = frozenset()

    def 寫行(self, 標籤=(), 拿走=()) -> list:
        return [語.行('類別卡', c.名, c.原, '' if c.數 is None else c.數, ' '.join(sorted(c.樣)), c.在.名 if c.在 else '', '' if c.每 is None else c.每, '走了' if c.走了 else f'拿走 {走}' if (走 := sum((n for 候, n, _ in 拿走 if 候 == [c]))) else '', ' '.join((t for t in 標籤 if t != c.原 and self.算(c, t) is True))) for c in self.卡們]

    def 說(self, 標籤=()) -> list:
        return [f"{d['名']}〔{' '.join((x for x in ('每個 ' + d['每個在裡面'] if d['每個在裡面'] else d['幾個'], d['樣'], d['原名']) if x))}" + ''.join((f'｜{x}' for x in ('在 ' + d['在'] if d['在'] else '', d['還在'], d['標籤']) if x)) + '〕' for d in 語.取欄(self.寫行(標籤), '類別卡')]
