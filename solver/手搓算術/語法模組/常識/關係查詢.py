# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from collections import deque, namedtuple
from pathlib import Path
組合表檔 = Path(__file__).resolve().parent / '關係組合表.json'
關係句 = namedtuple('關係句', '主 關係 客 出處 方式', defaults=('題內', None))
_快: dict = {}

def 組合表() -> dict:
    try:
        mt = 組合表檔.stat().st_mtime_ns
    except OSError:
        mt = None
    if _快.get('mt') != mt:
        _快.clear()
        _快['mt'] = mt
        _快['表'] = json.loads(組合表檔.read_text(encoding='utf-8')) if mt else {}
    return _快['表']

def _關係們(欄: str) -> tuple:
    return tuple((組合表().get(欄) or {}).get('關係') or ())

def 傳屬性關係() -> tuple:
    return _關係們('傳屬性') or ('屬於', '上位', '標籤')

def 可串關係() -> tuple:
    return _關係們('可串') or ('屬於', '上位', '標籤')

def 斷關係() -> tuple:
    return _關係們('斷') or ('不屬於',)

def 方式串接(前, 後):
    前, 後 = (前 or '類', 後 or '類')
    return (組合表().get('方式串接') or {}).get(f'{前}+{後}')

def 說(句) -> str:
    s = f'{句.主} {句.關係} {句.客}'
    return s + (f'（方式 {句.方式}）' if 句.方式 else '') + (f'〔{句.出處}〕' if 句.出處 else '')

class 關係圖:

    def __init__(self, 句們=()):
        self.句們: list = []
        for s in 句們:
            self.加(*s) if not isinstance(s, 關係句) else self.句們.append(s)

    def 加(self, 主, 關係, 客, 出處='題內', 方式=None):
        s = 關係句(主, 關係, 客, 出處, 方式)
        if s not in self.句們:
            self.句們.append(s)
        return self

    def 出邊(self, 主, 關係們=None):
        return [s for s in self.句們 if s.主 == 主 and (關係們 is None or s.關係 in 關係們)]

    def 找(self, 主, 關係, 客):
        return [s for s in self.句們 if s.主 == 主 and s.關係 == 關係 and (s.客 == 客)]

    def 斷句(self, 主, 客):
        for r in 斷關係():
            h = self.找(主, r, 客)
            if h:
                return h[0]
        return None

    def 值(self, 節, 名):
        return [s for s in self.句們 if s.主 == 節 and s.關係 == 名]

def 上位序(節點, 取上位) -> list:
    出, 見, q = ([], {節點}, deque([節點]))
    while q:
        n = q.popleft()
        出.append(n)
        for p in 取上位(n) or ():
            if p not in 見:
                見.add(p)
                q.append(p)
    return 出

def 繼承收集(節點, 取上位, 取自己, 取排除=None, 鍵=None, 看=(), 父先排=False) -> list:
    鍵 = 鍵 or (lambda d: d)

    def 收(n, 看, 子先):
        if n in 看:
            raise ValueError(f"概念節點循環：{' → '.join(map(str, 看))} → {n}")
        自 = list(取自己(n))
        父們 = []
        for 父 in 取上位(n) or ():
            父們 += 收(父, (*看, n), 子先)
        out = 自 + 父們 if 子先 else 父們 + 自
        排 = set(取排除(n) if 取排除 else ())
        見, 結 = (set(), [])
        for d in out:
            k = 鍵(d)
            if (d.get('詞') if isinstance(d, dict) else d) in 排 or k in 見:
                continue
            見.add(k)
            結.append(d)
        return 結
    贏 = 收(節點, 看, True)
    if not 父先排:
        return 贏
    贏表 = {鍵(d): d for d in 贏}
    return [贏表[鍵(d)] for d in 收(節點, 看, False) if 鍵(d) in 贏表]

def 查屬於(圖: 關係圖, A, B) -> dict:
    斷 = 圖.斷句(A, B)
    正 = _找路(圖, A, B)
    if 斷 is not None:
        return dict(值=0, 方式=None, 路徑=[斷], 反證=正[0] if 正 else None, 矛盾=bool(正))
    if 正:
        return dict(值=1, 方式=正[1], 路徑=正[0], 反證=None, 矛盾=False)
    return dict(值=None, 方式=None, 路徑=[], 反證=None, 矛盾=False)

def _找路(圖, A, B):
    可 = 可串關係()
    q = deque([(A, [], None)])
    見 = {A}
    while q:
        n, 路, 式 = q.popleft()
        for s in 圖.出邊(n, 可):
            if s.客 in 見 or (圖.斷句(A, s.客) is not None and s.客 != B):
                continue
            這式 = s.方式 or ('標籤' if s.關係 == '標籤' else '類')
            新式 = 這式 if 式 is None else 方式串接(式, 這式)
            if 新式 is None:
                continue
            if s.客 == B:
                return (路 + [s], '類' if 新式 == '標籤' else 新式)
            見.add(s.客)
            q.append((s.客, 路 + [s], 新式))
    return None

def 查屬性(起點, 名, 取邊, 取值, 被斷=None) -> dict:
    q = deque([(起點, [], None, 0)])
    見 = {起點}
    擋 = {}
    矛盾 = []
    while q:
        節, 路, 源, 位 = q.popleft()
        if 源 is not None and 位 > 擋.get(源, 10 ** 9):
            continue
        d = 取值(節)
        if d is not None:
            if d[0] == '不統一':
                if 節 == 起點:
                    return dict(種='疑', 值=None, 候選=[(c, 節, 路, '不統一') for c in d[1]], 路徑=路, 來源='不統一', 矛盾=矛盾)
                if 源 is not None:
                    擋[源] = min(擋.get(源, 10 ** 9), 位)
                continue
            找到 = [(d[1], 節, 路, d[2])]
            if 源 is None and 路:
                for 他, 他路, 他源, _ in list(q):
                    if 他源 is None and len(他路) == len(路) and (他 != 節):
                        e = 取值(他)
                        if e is not None and e[0] == '值' and all((e[1] != v for v, *_ in 找到)):
                            找到.append((e[1], 他, 他路, e[2]))
            if len(找到) > 1:
                return dict(種='疑', 值=None, 候選=找到, 路徑=路, 來源='同層不同值', 矛盾=矛盾)
            return dict(種='答', 值=d[1], 候選=找到, 路徑=路, 來源=d[2], 節=節, 矛盾=矛盾)
        for 母, 句, 鏈, i in 取邊(節) or ():
            if 母 in 見:
                continue
            斷 = 被斷(起點, 母) if 被斷 else None
            if 斷 is not None:
                矛盾.append((斷, 路 + [句]))
                見.add(母)
                continue
            見.add(母)
            q.append((母, 路 + [句], 鏈, i))
    return dict(種='缺', 值=None, 候選=[], 路徑=[], 來源=None, 矛盾=矛盾)

def 查屬性_圖(圖: 關係圖, 起點, 名) -> dict:
    可 = 傳屬性關係()

    def 取邊(n):
        return [(s.客, s, None, 0) for s in 圖.出邊(n, 可) if (s.方式 or '類') in ('類', '標籤')]

    def 取值(n):
        h = 圖.值(n, 名)
        if not h:
            return None
        vs = list(dict.fromkeys((s.客 for s in h)))
        return ('值', vs[0], h[0].出處) if len(vs) == 1 else ('不統一', vs)
    return 查屬性(起點, 名, 取邊, 取值, lambda a, n: 圖.斷句(a, n))

def _取(欄, 前, 後):
    句, 位 = 欄.split('.')
    return getattr(前 if 句 == '前' else 後, 位)

def 推(圖: 關係圖) -> list:
    新 = []
    for r in (組合表().get('推論') or {}).get('規則', []):
        for a in [s for s in 圖.句們 if s.關係 == r['前']]:
            for b in 圖.出邊(a.客, (r['後'],)):
                g = r['得']
                客 = g['客']
                客 = ' '.join((_取(t, a, b) if t in ('前.主', '前.客', '後.主', '後.客') else t for t in 客.split())).replace(' 的 ', '的')
                s = 關係句(_取(g['主'], a, b), g['關係'], 客, f'推：{說(a)}＋{說(b)}')
                if s not in 新 and (not 圖.找(s.主, s.關係, s.客)):
                    新.append(s)
    return 新

def _自測():
    錯 = []

    def 驗(名, 條件, 看=''):
        print(('✓ ' if 條件 else '✗ ') + 名 + (f'：{看}' if 看 else ''))
        if not 條件:
            錯.append(名)
    g = 關係圖().加('zorb', '屬於', 'miv', '句1', '類').加('miv', '屬於', 'tav', '句2', '類').加('tav', '腳數', 6, '句3')
    r = 查屬於(g, 'zorb', 'tav')
    驗('GPT1 多層屬於', r['值'] == 1 and len(r['路徑']) == 2, ' → '.join(map(說, r['路徑'])))
    驗('GPT1 多層屬性', 查屬性_圖(g, 'zorb', '腳數')['值'] == 6)
    g2 = 關係圖().加('zorb', '屬於', 'tav', '句1', '類').加('zorb', '不屬於', 'tav', '句2').加('tav', '腳數', 6, '句3')
    r = 查屬於(g2, 'zorb', 'tav')
    p = 查屬性_圖(g2, 'zorb', '腳數')
    驗('GPT2 不屬於→屬於回否＋矛盾', r['值'] == 0 and r['矛盾'])
    驗('GPT2 不屬於→不繼承 6', p['種'] == '缺' and p['矛盾'], str(p['矛盾'][:1]))
    g2b = 關係圖().加('zorb', '屬於', 'miv', '句1', '類').加('miv', '屬於', 'tav', '句2', '類').加('tav', '腳數', 6, '句3').加('zorb', '不屬於', 'tav', '句4')
    驗('GPT2 中間層也擋', 查屬性_圖(g2b, 'zorb', '腳數')['種'] == '缺' and 查屬於(g2b, 'zorb', 'tav')['值'] == 0)
    for 序 in ((('A', 4), ('B', 6)), (('B', 6), ('A', 4))):
        g3 = 關係圖()
        for 類, _ in 序:
            g3.加('zorb', '屬於', 類, f'句{類}', '類')
        for 類, v in 序:
            g3.加(類, '腳數', v, f'值{類}')
        p = 查屬性_圖(g3, 'zorb', '腳數')
        驗(f'GPT3 同層不同值（先登記 {序[0][0]}）', p['種'] == '疑' and sorted((c[0] for c in p['候選'])) == [4, 6])
    表 = {'父': {'上位': [], '說': [{'詞': 'test', '值': 2}]}, '子': {'上位': ['父'], '說': [{'詞': 'test', '值': 3}]}}
    收 = 繼承收集('子', lambda n: 表[n]['上位'], lambda n: 表[n]['說'], None, lambda d: d['詞'])
    驗('GPT4 子蓋父', [d['值'] for d in 收] == [3])
    表['父']['說'].insert(0, {'詞': 'aa', '值': 1})
    收 = 繼承收集('子', lambda n: 表[n]['上位'], lambda n: 表[n]['說'], None, lambda d: d['詞'], 父先排=True)
    驗('GPT4 子蓋父（父先排：順序照舊、值換子的）', [(d['詞'], d['值']) for d in 收] == [('aa', 1), ('test', 3)])
    上 = {'x': ['a', 'b'], 'a': ['r'], 'b': ['s'], 'r': [], 's': []}
    驗('GPT5 多上位都走', 上位序('x', lambda n: 上[n]) == ['x', 'a', 'b', 'r', 's'])
    g4 = 關係圖().加('小明', '擁有', '盒子', '句1').加('盒子', '包含', '糖果', '句2')
    新 = 推(g4)
    驗('Codex 擁有＋包含→在', any((s.主 == '糖果' and s.關係 == '在' and (s.客 == '小明的盒子') for s in 新)), '; '.join(map(說, 新)))
    驗('Codex 不推 小明 擁有 糖果', not any((s.主 == '小明' and s.關係 == '擁有' and (s.客 == '糖果') for s in 新)))
    g5 = 關係圖().加('媽媽', '標籤', '女性', '字典').加('媽媽', '標籤', '親屬', '字典').加('親屬', '上位', '人物', '字典').加('人物', '可持有', True, '字典')
    驗('標籤 屬於', 查屬於(g5, '媽媽', '女性')['值'] == 1)
    r = 查屬於(g5, '媽媽', '人物')
    驗('標籤→上位 一路接', r['值'] == 1, ' → '.join(map(說, r['路徑'])))
    驗('標籤 傳屬性', 查屬性_圖(g5, '媽媽', '可持有')['值'] is True)
    g5b = 關係圖().加('媽媽', '標籤', '女性', '字典').加('女性', '屬於', '人物', '字典')
    r = 查屬於(g5b, '媽媽', '人物')
    驗('標籤再查字典 媽媽→女性→人物', r['值'] == 1 and len(r['路徑']) == 2, ' → '.join(map(說, r['路徑'])))
    g6 = 關係圖().加('wheel', '屬於', 'car', '表', '部分').加('car', '輪數', 4, '表').加('car', '屬於', 'fleet', '表', '部分')
    驗('部分不傳屬性', 查屬性_圖(g6, 'wheel', '輪數')['種'] == '缺')
    驗('部分＋部分不串', 查屬於(g6, 'wheel', 'fleet')['值'] is None)
    print('全過' if not 錯 else f'錯 {len(錯)}：{錯}')
    return not 錯
if __name__ == '__main__':
    raise SystemExit(0 if _自測() else 1)
