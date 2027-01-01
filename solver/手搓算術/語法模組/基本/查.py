# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語

class 看不懂(Exception):
    pass

class 缺欄(ValueError):
    pass

class 不只一個(ValueError):
    pass

def 取全(行們, 種) -> list:
    try:
        return 語.取欄(行們, 種)
    except ValueError as e:
        raise 缺欄(f"「{種}」這一行要有 {'、'.join(語.格式()['欄'][種])}：{e}") from None

@lru_cache(1)
def _用處表() -> dict:
    表 = json.loads(Path(__file__).with_name('登記.json').read_text(encoding='utf-8'))['用處']
    出 = {}
    for 用, 字們 in 表.items():
        for w in 字們 if 用 != '說明' else ():
            出.setdefault(w, set()).add(用)
    return 出

@lru_cache(None)
def _一次的事() -> frozenset:
    return frozenset(json.loads(Path(__file__).with_name('登記.json').read_text(encoding='utf-8'))['一次的事'])

@lru_cache(1)
def 一開始的話() -> str:
    return '|'.join(sorted(json.loads(Path(__file__).with_name('登記.json').read_text(encoding='utf-8'))['一開始的說法'], key=len, reverse=True))

def 字的用處(字: str) -> frozenset:
    return frozenset(_用處表().get(字.lower(), ()))

@lru_cache(None)
def 變哪邊(動詞: str) -> str:
    from 詞網帳 import wn
    往 = {'變多': {'increase.v.01', 'increase.v.02'}, '變少': {'decrease.v.01', 'decrease.v.02'}}
    上 = {p.name() for x in wn.synsets(動詞, 'v') for q in x.hypernym_paths() for p in q}
    中 = [k for k, v in 往.items() if v & 上]
    if len(中) != 1:
        from 尺寸句 import 說尺寸的字
        if 動詞 in 說尺寸的字('變哪種') and 說尺寸的字('比大小').get(動詞 + 'er'):
            return '變少'
    return 中[0] if len(中) == 1 and 'calculate.v.01' not in 上 else ''

@lru_cache(None)
def 用處的字(*用們: str) -> frozenset:
    if (錯 := (set(用們) - _用處名())):
        raise ValueError(f"沒有「{'、'.join(錯)}」這種用處")
    return frozenset((w for w, us in _用處表().items() if set(us) & set(用們)))

@lru_cache(None)
def 字式(*用們: str) -> str:
    return '(?:' + '|'.join(sorted(filter(str.isascii, 用處的字(*用們)), key=lambda w: (-len(w), w))) + ')'

def _是(字: str, 用: str) -> bool:
    if 用 not in _用處名():
        raise ValueError(f"沒有「{用}」這種用處，有的是 {'、'.join(sorted(_用處名()))}")
    return 用 in 字的用處(字)

@lru_cache(1)
def _用處名() -> frozenset:
    return frozenset((u for us in _用處表().values() for u in us))

def 鈔票() -> frozenset:
    import 問句讀法
    return frozenset(問句讀法.載()['持鈔']['鈔詞'])

@lru_cache(4096)
def 是現金(原形: str) -> bool:
    from 大類小類 import _是一種
    return 原形 in 鈔票() or 原形 == 'coin' or _是一種(原形, 'coin')

@lru_cache(4096)
def 動作類(動: str) -> str:
    if not 動.isascii():
        檔 = Path(__file__).with_name('中文') / '對照表.json'
        表 = json.loads(檔.read_text(encoding='utf-8'))['動作'] if 檔.exists() else {}
        return next((k for k, v in 表.items() if 動 in v.split()), '不明')
    import 文法部件
    return 文法部件.動型(動)[0]

@lru_cache(1)
def _用錢的() -> dict:
    return json.loads(Path(__file__).with_name('登記.json').read_text(encoding='utf-8'))['用錢的動作']

class 動作是:
    _類 = {'買': '用錢換進來', '賣': '用錢換出去'}

    def __init__(self, *用們, 還有=()):
        self.用們, self.還有 = (用們, frozenset(還有))

    def __contains__(self, 動) -> bool:
        return 動 in self.還有 or any((動 in _用錢的()[u] or (u in self._類 and bool(動) and (動作類(動) == self._類[u])) for u in self.用們))

    def __or__(self, 別):
        return 動作是(*self.用們, *別.用們, 還有=self.還有 | 別.還有) if isinstance(別, 動作是) else 動作是(*self.用們, 還有=self.還有 | set(別))
    __ror__ = __or__

def 數是(d: dict, 用: str) -> bool:
    if d['原字'] == '一':
        return 用 == '一個' and d.get('怎麼跟') == '一份'
    return _是(d['原字'], 用) or _是(d['值'], 用)

def 是一個字(字: str) -> bool:
    return 字 == '一' or _是(字.lower(), '一個')

def 主人是一個(料, 號) -> list:
    數們 = [n for n in 料.數 if n['跟'] == 號]
    return 數們 if len(數們) == 1 and (數是(數們[0], '一個') or 數們[0]['原字'] == '一') else []

def 動作是一種(動: str, 們: set, 幾個: int=3) -> bool:
    return bool(_動的上層(動, 幾個)[0] & 們)

@lru_cache(None)
def _動的上層(動: str, 幾個: int) -> tuple:
    from 詞網帳 import wn
    義, 名 = (wn.synsets(動, 'v'), set())
    們 = list(義[:幾個])
    while 們:
        x = 們.pop()
        if x.name() not in 名:
            名.add(x.name())
            們 += x.hypernyms()
    return (frozenset(名), any((x.lexname() == 'verb.stative' for x in 義[:3])))

class 查行:

    def __init__(self, 行們):
        self.行們 = 行們
        self._存 = {}
        self.卡 = {d['號']: {**d, '是代': 種 == '代'} for 種 in ('詞', '代', '字') for d in self.全部(種)}
        self.動們 = sorted(self.全部('動'), key=lambda d: int(d['位'] or 10 ** 6))
        self.動的 = {d['號']: d for d in self.動們}
        self.類 = {d['號']: d['類'] for d in self.全部('類')}
        self.據 = {d['號']: d['依據'] for d in self.全部('類')}
        self.有字 = {d['原字'].lower() for d in self.全部('字')}
        self.角, self.修, self.數 = (self._分('角', '號'), self._分('修', '號'), self._分('數', '跟'))

    def _分(self, 種, 鍵) -> dict:
        出 = {}
        for d in self.全部(種):
            出.setdefault(d[鍵], []).append(d)
        return 出

    def 全部(self, 種, **條件) -> list:
        if 種 not in self._存:
            self._存[種] = 取全(self.行們, 種)
        if not 條件:
            return list(self._存[種])
        if (沒有 := [k for k in 條件 if k not in 語.格式()['欄'][種]]):
            raise 缺欄(f"「{種}」沒有「{'、'.join(沒有)}」這一欄，有的是 {'、'.join(語.格式()['欄'][種])}")
        return [d for d in self._存[種] if all((d[k] == v for k, v in 條件.items()))]

    def 一個(self, 種, **條件):
        們 = self.全部(種, **條件)
        if len(們) > 1:
            raise 不只一個(f'「{種}」{條件} 有 {len(們)} 行')
        return 們[0] if 們 else None

    def 誰(self, 號, 色) -> list:
        return [r['誰'] for r in self.角.get(號, []) if r['角色'] == 色]

    def 字(self, 號) -> str:
        return self.卡[號]['原字'] if 號 in self.卡 else 號

    def 是代(self, 號) -> bool:
        return self.卡.get(號, {}).get('是代', False)

    def 型別(self, 號) -> str:
        return self.卡.get(號, {}).get('型別', '')

    def 可能是(self, 號, 型: str) -> str:
        沒定 = any((d['怎麼定'] in ('沒定', '分不出') for d in self.全部('型', 號=號)))
        if 沒定:
            return '可能' if any((d['型別'] == 型 for d in self.全部('候', 號=號))) else '不是'
        return '是' if self.型別(號) == 型 else '不是'

    def 是一段(self, 號) -> bool:
        return self.型別(號) == '時間' and (not _一次的事() & set(self.卡[號]['屬於'].split()))

    @staticmethod
    def 量什麼(單位: str) -> str:
        import 單位換算
        u = 單位換算.單位(單位.lower())
        return '' if not u else '時間' if u.dim.endswith('時間') else u.dim[:2]

    @staticmethod
    def 正名(單位: str) -> str:
        import 單位換算
        u = 單位換算.單位(單位.lower())
        return u.english[0] if u else 單位.lower()

    def 裝著(self, 號, 單位: str) -> bool:
        return self.型別(號) == '容器' or self.量什麼(單位) == '容量'

    def 會走(self, 主, 動號) -> bool:
        return 主 == '空' or self.是代(主) or self.型別(主) in ('人', '車', '動物') or (self.類.get(動號) == '移動' and self.型別(主) != '地方')

    def 往上(self, 動號) -> bool:
        return 'rise.v.01' in _動的上層(self.動的[動號]['原形'], 1)[0]

    def 佔著(self, 動號) -> bool:
        return _動的上層(self.動的[動號]['原形'], 1)[1]

    def 是人(self, 號) -> bool:
        return isinstance(號, str) and (self.型別(號) == '人' or self.卡.get(號, {}).get('線索', '').startswith('人'))

    def 同一個人(self, 號) -> list:
        對們 = [(d['號'], d['當成']) for d in self.全部('當', 依據='同一個人')]
        return [b if a == 號 else a for a, b in 對們 if 號 in (a, b)]

    def 省略的數(self) -> list:
        return self.全部('數', 怎麼跟='省略')

    def 起迄(self, 號) -> tuple:
        if not self.卡.get(號, {}).get('位'):
            raise 看不懂(next((v['原字'] for v in self.動們 if v['號'] == 號), 號))
        起 = int(self.卡[號]['位'])
        return (起, 起 + len(self.字(號)))

    def 緊鄰(self, 甲, 乙) -> bool:
        (甲起, 甲迄), (乙起, 乙迄) = (self.起迄(x) if isinstance(x, str) else x for x in (甲, 乙))
        return 0 <= (乙起 - 甲迄 if 甲起 <= 乙起 else 甲起 - 乙迄) <= 1

    def 全名(self, 號, 誰的=False, 不算=frozenset()) -> tuple:
        起, 迄 = self.起迄(號)
        if (補的 := [m for m in self.修.get(號, []) if m['位']]) and self._隔著別的(號, int(補的[0]['位']), 起):
            return (int(補的[0]['位']), int(補的[-1]['位']) + len(補的[-1]['修']))
        數後 = max([int(n['位']) for n in self.數.get(號, []) if n['位'] and int(n['位']) < 起], default=-1)
        起 = min([起, *(int(m['位']) for m in self.修.get(號, []) if m['修'] not in 不算 and m['位'] and (int(m['位']) > 數後))])
        for x in self.同一個人(號):
            甲, 乙 = self.起迄(x)
            if self.緊鄰((起, 迄), (甲, 乙)):
                起, 迄 = (min(起, 甲), max(迄, 乙))
        for x in self.誰(號, '內'):
            if any((not self.數是(n, '一個') for n in self.數.get(x, []))):
                raise 看不懂(self.字(號))
            迄 = max(迄, self.全名(x, 不算=不算)[1])
        for x in self.誰(號, '屬'):
            if not self.是代(x) and (誰的 or (self.型別(號) in ('人', '地方', '不明') and self.字(號)[0].isupper())):
                起 = min(起, self.全名(x, 不算=不算)[0])
        return (起, 迄)

    def _隔著別的(self, 號, 起, 迄) -> bool:
        return any((n['位'] and 起 < int(n['位']) < 迄 for 誰, 組 in self.數.items() if 誰 != 號 for n in 組))

    def 數是(self, d: dict, 用: str) -> bool:
        return 數是(d, 用)

    def 修是(self, 號, 用: str) -> bool:
        return any((_是(m['修'], 用) and 用 in self._看句子(號, m) for m in self.修.get(號, [])))

    def 用處(self, 號) -> set:
        return {u for u in _用處名() if any((self.數是(d, u) for d in self.數.get(號, [])))} | {u for m in self.修.get(號, []) for u in self._看句子(號, m)}

    def 句裡有(self, 用: str) -> bool:
        return any((用 in self.用處(號) for 號 in {*self.數, *self.修})) or any((_是(w, 用) and len(字的用處(w)) == 1 for w in self.有字))

    def _看句子(self, 號, 修) -> frozenset:
        們 = 字的用處(修['修'])
        if not {'又一份', '比多少'} <= 們:
            return 們
        事 = [v for v, 組 in self.角.items() if any((r['誰'] == 號 for r in 組))]
        數位 = [int(d['位']) for d in self.數.get(號, []) if d['位'] and d['值'][:1].isdigit()]
        比 = any((self.誰(v, '比') for v in 事)) or (修['位'] and any((int(修['位']) < p for p in 數位)))
        return 們 - ({'又一份'} if 比 else {'比多少'})
