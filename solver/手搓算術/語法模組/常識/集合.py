# -*- coding: utf-8 -*-
import json
import re
import sys
import time
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
這裡 = Path(__file__).resolve().parent
語法 = 這裡.parent
if str(語法) not in sys.path:
    sys.path.insert(0, str(語法))
from 分層 import 圈
from 分層 import 常識工具 as _T
from 分層.部分 import 同字頭
from 分層.詞形 import 詞組單數
from 常識 import 關係查詢 as 關
事實檔 = 這裡 / '集合_事實.json'
錄音檔 = 這裡 / '集合_錄音.jsonl'
候選檔 = 語法 / '知識庫' / '集合_候選.json'
或呼叫檔 = 語法 / '讀題整合研究' / 'A方向' / '閱讀測驗v2' / '或呼叫.py'
模型們 = ['nvidia/nemotron-3-ultra-550b-a55b:free', 'nvidia/nemotron-3.5-super-vl:free']
屬性單位 = {'腳數': ('leg',), '輪數': ('wheel', 'tire'), '腕數': ('arm',), '邊數': ('side',), '面數': ('face',), '會飛': ()}
屬性複數 = {'腳數': 'legs', '輪數': 'wheels', '腕數': 'arms', '邊數': 'sides', '面數': 'faces'}
_屬性別名 = {'leg': '腳數', 'legs': '腳數', 'wheel': '輪數', 'wheels': '輪數', 'tire': '輪數', 'tires': '輪數', 'tyre': '輪數', 'arm': '腕數', 'arms': '腕數', 'tentacle': '腕數', 'side': '邊數', 'sides': '邊數', 'face': '面數', 'faces': '面數', 'fly': '會飛', 'can fly': '會飛', 'foot': '腳數', 'feet': '腳數', 'ear': '耳數', 'ears': '耳數', 'wing': '翅數', 'wings': '翅數'}
是否屬性 = {'會飛'}
_粗類根 = {'people', 'person', 'human', 'animal', 'plant', 'food'}
_容器類 = {'容器', '量測單位', '時間單位', '貨幣單位'}
_量詞 = {'pair', 'piece', 'slice', 'bunch', 'set', 'pack', 'packet', 'group', 'dozen', 'half', 'quarter', 'third', 'stack', 'pile', 'row', 'batch', 'load', 'bundle', 'bag', 'box', 'jar', 'can', 'bottle', 'cup', 'bowl', 'plate', 'basket', 'bucket', 'carton', 'crate', 'case', 'tray', 'loaf', 'bar', 'sheet', 'roll', 'stick', 'pot', 'glass'}
_信得過 = ('同字頭', '自己從卡上學的', '學過的類別')

def 正(w):
    return 詞組單數(str(w).replace('_', ' ').strip().lower())

def 字(w):
    return str(w).strip().replace(' ', '_')

def _值字(v):
    if isinstance(v, F):
        return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    return str(v)

def 屬性名(名):
    n = str(名).strip().lower()
    return _屬性別名.get(n, str(名).strip())
_快 = {}

def _json(鍵, 路, 欄=None):
    if 鍵 not in _快:
        try:
            d = json.loads(Path(路).read_text(encoding='utf-8'))
            _快[鍵] = d[欄] if 欄 else d
        except Exception:
            _快[鍵] = {}
    return _快[鍵]

def _詞庫():
    return _json('詞庫', 語法 / '詞分類' / '庫.json', '詞')

def _名庫():
    return _json('名庫', 語法 / '知識庫' / '名詞類別_WordNet.json', '詞')

def _事實():
    return _json('事實', 事實檔)

def _換算():
    return _json('換算', 語法 / '知識庫' / '換算.json', '換算')

def _候選():
    if '候選' not in _快:
        try:
            _快['候選'] = json.loads(候選檔.read_text(encoding='utf-8')).get('候選', [])
        except Exception:
            _快['候選'] = []
    return _快['候選']

def 認得(w):
    return bool(_詞庫().get(w) or _名庫().get(w) or 圈.類別們(w))

def 上位鏈(w):
    出, 見 = ([], {w})

    def 加(x, 源):
        x = 正(x.split('.')[0])
        if x and x not in 見:
            見.add(x)
            出.append((x, 源))
    m = re.fullmatch('(.+?) of (.+)', w)
    if m:
        加(m.group(1), '中心詞')
        for x, 源 in 上位鏈(正(m.group(1))):
            加(x, 源)
        return 出
    ws = w.split()
    if len(ws) > 1:
        加(ws[-1], '同字頭')
        for x, 源 in 上位鏈(ws[-1]):
            加(x, 源)
    v = _詞庫().get(w)
    for x in (v or {}).get('上位鏈', []):
        加(x, '詞分類庫')
    v = _名庫().get(w)
    for x in (v or {}).get('is_a', []):
        加(x, '名詞快照')
    類們 = 圈._類()['類別']
    for k in 圈.類別們(w):
        en = 類們.get(k, {}).get('en') or []
        if en:
            加(en[0], '類別概念')
    return 出

class 世界:

    def __init__(self):
        self.設值 = {}
        self.屬 = {}
        self.否 = set()

    def 不屬於(self, A, B):
        self.否.add((正(A), 正(B)))
        return self

    def 設(self, 物, 名, 值):
        self.設值[正(物), 屬性名(名)] = 值
        return self

    def 屬於(self, A, B, 方式='未定'):
        self.屬.setdefault(正(A), []).append((正(B), 方式))
        return self

    def 標籤(self, A, B):
        self.屬.setdefault(正(A), []).append((正(B), '標籤'))
        return self

    def 斷句(self, A, B):
        return 關.關係句(A, '不屬於', B, '題內') if (A, B) in self.否 else None

def _題內式(X, 節, 母, 式):
    if 式 == '未定':
        式 = (_個體方式(X, 母) if 節 == 正(X) else None) or _題內類(母) or 方式(節, 母)
    return 式

def _題內圖(世, X):
    g = 關.關係圖()
    for 節, 母們 in 世.屬.items():
        for 母, 式 in 母們:
            式 = _題內式(X, 節, 母, 式)
            g.加(節, '標籤' if 式 == '標籤' else '屬於', 母, '題內', 式)
    for a, b in 世.否:
        g.加(a, '不屬於', b, '題內')
    return g

def _路字(路):
    return ''.join((f' (標籤 {字(s.主)} {字(s.客)})' if s.關係 == '標籤' else f' (屬於 {字(s.主)} {字(s.客)} 方式 類)' for s in 路))

def _句(種, *字們):
    return '(' + ' '.join([種] + [str(x) for x in 字們 if x != '']) + ')'

def _回(種, 句, 值=None, 方式=None, **多):
    if 種 == '答' and '(題內' not in 句 and ('(同詞)' not in 句) and (' 依據 ' in 句):
        句 = 句.replace(' 依據 ', ' 通常 依據 ', 1)
    return dict(種=種, 句=句, 值=值, 方式=方式, 強度='題內' if '(題內' in 句 else '通常', **多)

def _依圈(why):
    s = re.sub('[（）()\\s]', '', str(why)).replace('自己從卡上學的', '自學').replace('學過的類別：', '學過 ').replace('次', '')
    return '(圈 ' + 字(s) + ')'

def _屬於表(a, b):
    for r in _事實().get('屬於', []):
        if r['A'] == a and r['B'] == b:
            return (r['方式'], r.get('來源', ''))
    return None

def _部分現查(a, b):
    try:
        from 分層 import 詞網快照 as Q
    except Exception:
        return None

    def 算():
        try:
            from 詞網帳 import wn
        except Exception:
            return None
        目 = {b} | {x for x, _ in 上位鏈(b)}
        for s in wn.synsets(a.replace(' ', '_'), pos='n')[:3]:
            for 式, hs in (('部分', s.part_holonyms()), ('成員', s.member_holonyms())):
                for h in hs:
                    名 = {l.lower().replace('_', ' ') for l in h.lemma_names()}
                    if 名 & 目:
                        return (式, 'holonym ' + h.name())
        for s in wn.synsets(b.replace(' ', '_'), pos='n')[:1]:
            for 式, ms in (('部分', s.part_meronyms()), ('成員', s.member_meronyms())):
                for m in ms:
                    if m.lemma_names()[0].lower().replace('_', ' ').split()[-1] == a:
                        return (式, 'meronym ' + m.name())
        return None
    try:
        r = Q.查('集合部分', Q.鍵(a, b), 算)
        整名 = r[1].split()[-1].rsplit('.', 2)[0].replace('_', ' ') if r and r[1].startswith('meronym ') else a
        if 整名 != a and any((往上有(a, x) for x in ('structure', 'building', 'workplace'))):
            return None
        return tuple(r) if r else None
    except Exception:
        return None

def _候選查(關係, 參):
    for r in _候選():
        if r['關係'] == 關係 and r['參'] == list(參):
            return r
    return None

def _關了(e, 預=None):
    k = e.get('開關', 預) if isinstance(e, dict) else None
    return bool(k) and __import__('os').environ.get(k) == '0'

def _上位類是(a, b):
    for 名, e in _事實().get('上位類', {}).items():
        if 名.startswith('_') or not isinstance(e, dict) or _關了(e, 'A1五十三'):
            continue
        if b != 名 and b not in {正(x) for x in e.get('同義', [])}:
            continue
        通 = {正(x) for x in e.get('通常', [])}
        ws = a.split()
        if a in 通 or (len(ws) > 1 and ws[-1] in 通) or a in e.get('單字', []):
            return f'{名} 通常'
        if len(ws) > 1 and ws[0] in e.get('前綴', []) and (ws[-1] not in e.get('前綴不算', [])):
            return f'{名} 前綴 {ws[0]}'
        if a in {正(x) for x in (*e.get('可能', []), *e.get('不是', []))}:
            return None
        if e.get('平常型') and __import__('文法部件')._平常是(ws[-1]) in e['平常型']:
            return f'{名} 平常型'
        認 = {正(x) for x in e.get('上位鏈認', [])}
        if any((正(x) in 認 for x, 源 in 上位鏈(a) if 源 != '類別概念')):
            return f'{名} 上位鏈'
        return None
    return None

def 總稱(字詞: str):
    b = 正(字詞)
    return next((名 for 名, e in _事實().get('上位類', {}).items() if not 名.startswith('_') and isinstance(e, dict) and (b == 名 or b in {正(x) for x in e.get('同義', [])})), None)

def _直接是(a, x) -> bool:
    return bool(_上位類是(a, x)) or 往上有(a, x)

def _上位類說(a, 名):
    e = _事實()['上位類'].get(名) or {}
    if a in {正(x) for x in e.get('可能', [])} or any((_直接是(a, x) for x in e.get('說不準', []))):
        return '疑'
    return '否' if any((a == 正(x) or _直接是(a, x) for x in e.get('不是', []))) else None

def 同一刀(甲: str, 乙: str) -> bool:
    return any((正(甲) in 塊 and 正(乙) in 塊 and (正(甲) != 正(乙)) for e in _事實().get('分割', {}).values() if isinstance(e, dict) for 塊 in e.get('塊們', ())))

def 並列(甲: str, 乙: str) -> bool:
    return any(({正(甲), 正(乙)} <= {正(x) for x in e.get('並列', [])} for e in _事實()['上位類'].values() if isinstance(e, dict)))

def 總稱怎麼說(小: str, 大: str):
    稱 = 總稱(大)
    if not 稱:
        return None
    a = 正(小)
    return True if a == 稱 or _上位類是(a, 稱) else {'疑': '疑', '否': False}.get(_上位類說(a, 稱))

def 一起叫什麼(甲: str, 乙: str) -> str:
    from 基本 import 查
    from 大類小類 import 是一種
    算 = lambda 小, 大: (說 := 總稱怎麼說(小, 大)) is True or (說 is None and 是一種(小, 大))
    們 = [大 for 大 in 查.用處的字('一大類的') if 算(甲, 大) and 算(乙, 大)]
    if 'fruit' in 們 and 'tree' in 們:
        們.remove('tree')
    小的 = [x for x in 們 if not any((y != x and 是一種(y, x) for y in 們))]
    return 小的[0] if len(小的) == 1 else ''

@lru_cache(None)
def 是另一塊(a: str, b: str) -> bool:
    for e in _事實().get('分割', {}).values():
        先 = isinstance(e, dict) and e.get('兩塊都像時算')
        對面 = {正(x) for 塊 in e['塊們'] if 先 in 塊 for x in 塊 if x != 先} if 先 else ()
        if 先 and b != 先 and 圈.是子集(a, 先) and any((b == y or 圈.是子集(b, y) for y in 對面)):
            return True
    return False

def 大類不同(A, B) -> bool:
    from 句子成分 import _詞類
    甲, 乙 = ({x.split('.')[-1] for x in _詞類((正(w).split() or [''])[-1]) if x.split('.')[0] == 'noun'} for w in (A, B))
    return bool(甲) and bool(乙) and (not 甲 & 乙)

@lru_cache(None)
def _數得出的意思們(詞: str) -> tuple:
    from 詞網帳 import wn
    字, 出 = (詞.strip().lower().replace(' ', '_'), [])
    if len(字) < 2:
        return ()
    成雙 = [s for s in wn.synsets(字 + 's', 'n') if s.name().startswith(字 + 's.')]
    for s in 成雙 + [s for s in wn.synsets(字, 'n') if s not in 成雙]:
        上 = {x.name() for p in s.hypernym_paths() for x in p}
        if s.lexname().split('.')[-1] in ('artifact', 'animal', 'plant', 'food', 'communication', 'person', 'object', 'shape', 'body', 'Tops') and (not s.instance_hypernyms()) and ('substance.n.01' not in 上) and ('group.n.01' not in 上):
            出.append(s)
    能吃 = any((s.lexname() == 'noun.food' for s in 出))
    沒人這樣用 = lambda s: s.lexname() in ('noun.person', 'noun.body') and (not _幾次(s, 字))
    if 字 in _事實()['上位類'].get('animal', {}).get('通常', []):
        出.sort(key=lambda s: s.lexname() != 'noun.animal')
    return tuple(sorted(出, key=lambda s: 2 if s.lexname() == 'noun.communication' else 1 if 能吃 and s.lexname() == 'noun.plant' or 沒人這樣用(s) else 0))

def _幾次(s, 字: str) -> int:
    return sum((x.count() for x in s.lemmas() if x.name().lower() == 字))

@lru_cache(None)
def 有人當人用(詞: str) -> bool:
    字 = 詞.strip().lower().replace(' ', '_')
    return any((s.lexname() == 'noun.person' and _幾次(s, 字) for s in _數得出的意思們(詞)))

@lru_cache(None)
def _只會是人(詞: str) -> bool:
    字 = 詞.strip().lower().replace(' ', '_')
    們 = [s for s in _數得出的意思們(詞) if _幾次(s, 字)]
    return bool(們) and all((s.lexname() == 'noun.person' for s in 們))

def _數得出的意思(詞: str):
    return next(iter(_數得出的意思們(詞)), None)

def _大類們(詞: str, 幾個=None) -> set:
    大 = lambda s: s.name().split('.')[0] if s.lexname() == 'noun.Tops' else s.lexname().split('.')[-1]
    return {{'plant': '吃的長的', 'food': '吃的長的'}.get(大(s), 大(s)) for s in _數得出的意思們(詞)[:幾個]}

def 跳了一類(A: str, B: str) -> bool:
    甲, 乙 = (_數得出的意思(A), _數得出的意思(B))
    if 甲 is None or 乙 is None or 往上有(A, B):
        return False
    if 甲.lexname() == 'noun.food' and 乙.lexname() == 'noun.animal' and any((s.lexname() == 'noun.animal' and _在底下(s, B.lower()) for s in _數得出的意思們(A))):
        return False
    return not _大類們(A, 1) & _大類們(B, 1) or (甲.lexname() == 'noun.food' and 乙.lexname() == 'noun.plant')

def _在底下(s, b: str) -> bool:
    return any((b in (n.lower() for n in x.lemma_names()) for p in s.hypernym_paths() for x in p if x is not s))

@lru_cache(None)
def 往上有(A: str, B: str) -> bool:
    s, b = (_數得出的意思(A), B.strip().lower())
    認 = [b, *(_事實()['上位類'][稱].get('上位鏈認') or [] if (稱 := 總稱(b)) else [])]
    return s is not None and any((_在底下(s, x.replace(' ', '_')) for x in 認))

def _動植物不同種(A: str, B: str) -> bool:
    甲, 乙 = (_數得出的意思(A), _數得出的意思(B))
    return 甲 is not None and 乙 is not None and (甲.lexname() == 乙.lexname() in ('noun.animal', 'noun.plant')) and (not 往上有(A, B)) and (not 往上有(B, A))

@lru_cache(None)
def _其實是樣子(詞: str) -> bool:
    from 詞網帳 import wn
    類 = [s.lexname() for s in wn.synsets(詞.strip().lower(), 'n')[:2]]
    return 'noun.attribute' in 類 and 類[0] != 'noun.food'

def 一定不是(A, B) -> bool:
    if not A.isascii():
        from 基本.中文 import 詞庫
        return 詞庫.屬於(A, B) == '否'
    if _其實是樣子(A):
        return False
    a, b = (正(A), 正(B))
    if (稱 := 總稱(b)) and _上位類說(a, 稱) == '否':
        return True
    if 稱 and _事實()['上位類'][稱].get('說不準'):
        return False
    if any((b in e.get('不是', []) and _直接是(a, 名) for 名, e in _事實().get('上位類', {}).items() if isinstance(e, dict))):
        return True
    們, 乙類 = (_數得出的意思們(A), _大類們(B))
    if len(b.split()) == 1 and 們 and 乙類 and (not _大類們(A, 2) & 乙類) and (not any((_在底下(s, b) for s in 們))) and (屬於(A, B)['值'] != 1):
        return True
    if 們 and 乙類 and (not 乙類 & {'person', 'animal'}) and _只會是人(A) and (not any((_在底下(s, b) for s in 們))):
        return True
    return 大類不同(a, b) and (not 往上有(a, b)) or (_動植物不同種(A, B) and 屬於(A, B)['值'] != 1)

def _哪類(w):
    類 = set(圈.類別們(w)) | {(_詞庫().get(w) or {}).get('類')}
    return 類 if 圈._真的是人(w) else 類 - {'人', '職業'}

@lru_cache(None)
def _換表():
    表 = _json('換掉', 這裡 / '換掉東西.json')
    整 = {正(x): 成 for 成, 串 in 表['整個字'].items() if 成 != '說明' for x in 串.split(',')}
    前 = [(set(r['前'].split()), set(r.get('後', '').split()), set(r.get('後面這些字', '').split()), r['成'], 態) for 態 in ('換', '兩種都通') for r in 表[態]]
    return (整, 前)
_還是它 = ('色', '大小', '長短', '狀況', '新舊', '形', '開關', '生熟', '好壞', '性別', '長幼')

@lru_cache(None)
def 說樣子(字) -> bool:
    from 份與整體 import _詞 as 樣表
    return any((字.lower() in 樣表['互斥組'][g] for g in _還是它)) or 字.lower() in _json('換掉', 這裡 / '換掉東西.json')['樣子']['補'].split()

@lru_cache(None)
def _詞網合字(w):
    try:
        from 詞網帳 import wn
        義們 = wn.synsets(w.replace(' ', '_'), pos='n')
    except Exception:
        return None
    上 = [{l.lower() for x in 路[:-1] for l in x.lemma_names()} for 義 in 義們 for 路 in 義.hypernym_paths()]
    鄰 = {x.name() for 義 in wn.synsets(w.split()[-1], pos='n') for x in 義.hypernyms()} & {x.name() for 義 in 義們 for x in 義.hypernyms()}
    return bool(鄰) or any((w.split()[-1] in x for x in 上)) if 上 else None

@lru_cache(None)
def 怎麼換(A):
    ws = 正(A).split()
    if len(ws) < 2 or 'of' in ws:
        return None
    整, 前們 = _換表()
    尾, 兩 = (ws[-1], ' '.join(ws[-2:]))
    if 兩 in 整:
        return dict(態='換', 原=尾, 前=ws[-2], 成=整[兩])
    合 = _詞網合字(兩)
    if 合:
        ws = ws[:-2] + [尾]
    elif 合 is False and '動物' in _哪類(尾) and (not 說樣子(ws[-2])):
        return dict(態='換', 原=尾, 前=ws[-2], 成=None)
    類 = _哪類(尾)
    中 = [dict(態=態, 原=' '.join(ws[i + 1:]), 前=w, 成=成) for i, w in enumerate(ws[:-1]) for 字, 後, 只, 成, 態 in 前們 if w in 字 and ('什麼都算' in 後 or 後 & 類 or 尾 in 只)]
    return min(中, key=lambda d: d['態'] != '換', default=None)

def 換掉了嗎(前, 後):
    from 份與整體 import _詞 as 樣表
    換 = 怎麼換(f'{前} {後}')
    return False if not 換 else True if 換['態'] == '換' and 前.lower() not in 樣表['互斥組']['材'] else None

def 去掉真的(名):
    ws = 名.split()
    return ' '.join(ws[1:]) if len(ws) > 1 and ws[0] in _json('換掉', 這裡 / '換掉東西.json')['真的'].split() else 名

def 問的是哪些(名, 字們):
    名 = 正(名)
    真 = 名.split()[0] in _json('換掉', 這裡 / '換掉東西.json')['真的'].split()
    換 = {x: 怎麼換(x) for x in 字們}
    if 真:
        return ([x for x in 字們 if not 換[x]], [x for x in 字們 if 換[x]], [])
    換 = {x: r if r and r['前'] not in 名.split() else None for x, r in 換.items()}
    if all(換.values()):
        return (list(字們), [], [])
    return ([x for x in 字們 if not 換[x]], [x for x in 字們 if 換[x] and 換[x]['態'] == '換'], [x for x in 字們 if 換[x] and 換[x]['態'] != '換'])

def _換過的(a, b, 世, 用候選, 問):
    換 = 怎麼換(a)
    if not 換 or 換['前'] in b.split():
        return None
    依 = f"(換掉 {字(換['前'])} {字(換['原'])})"
    if 換['成'] and (b == 換['成'] or 屬於(換['成'], b, 世, 用候選, 問)['值'] == 1) or (b != 換['原'] and 換['態'] != '兩種都通' and (_詞網合字(a) is not None) and 圈._上位(a) and (b in 圈._上位(a))):
        return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '類', '依據', 依), 1, '類')
    if 屬於(換['原'], b, 世, 用候選, 問)['值'] != 1:
        return None
    if 換['態'] == '兩種都通' and b != 換['原'] and (屬於(b, 'animal', 世, 用候選, 問)['值'] == 1):
        return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', 依), 0, None)
    if 換['態'] == '兩種都通':
        return _回('疑', _句('疑', '屬於', 字(a), 字(b)), None, '未定')
    return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', 依), 0, None)

def 屬於(A, B, 世=None, 用候選=True, 問=False):
    a, b = (正(A), 正(B))
    if not a or not b:
        return _回('缺', _句('缺', '屬於', 字(a) or '?', 字(b) or '?'))
    if 世 is not None:
        if (a, b) in 世.否:
            return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', '(題內)'), 0, None)
        for 母, 式 in 世.屬.get(a, []):
            if 母 == b:
                if 式 == '未定':
                    式 = _個體方式(A, 母) or _題內類(母) or 方式(A, B)
                if 式 == '標籤':
                    return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '類', '依據', '(題內 標籤)'), 1, '類')
                return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', 式, '依據', '(題內)'), 1, 式)
        if 世.屬.get(a):
            r = 關.查屬於(_題內圖(世, A), a, b)
            if r['值'] == 1:
                return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', r['方式'], '依據', '(題內' + _路字(r['路徑']) + ')'), 1, r['方式'], 路徑=[關.說(t) for t in r['路徑']])
    if a == b:
        return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '類', '依據', '(同詞)'), 1, '類')
    if (換 := _換過的(a, b, 世, 用候選, 問)):
        return 換
    m = re.fullmatch('(.+?) of (.+)', a)
    if m:
        x, y = (m.group(1), m.group(2))
        if y == b or 同字頭(y, b) or 圈.是子集(y, b):
            v = _詞庫().get(x) or {}
            種 = '容器' if v.get('類') in _容器類 or x in _量詞 else '部分'
            return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', f'({種} {字(x)})'), 0, None)
        if x == b:
            return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '類', '依據', f'(中心詞 {字(x)})'), 1, '類')
        r = 屬於(x, b, 世, 用候選, 問)
        if r['種'] == '答':
            r['句'] = r['句'].replace(f'(答 屬於 {字(x)} ', f'(答 屬於 {字(a)} ', 1)
        return r
    if 同字頭(b, a) or any((x == a for x, _ in 上位鏈(b))):
        return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', f'(反向 {字(b)} 屬於 {字(a)})'), 0, None)
    t = _屬於表(a, b)
    if t:
        return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', t[0], '依據', '(集合事實)'), 1, t[0])
    t = _上位類是(a, b)
    if t:
        return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '類', '依據', f'(上位類 {字(t)})'), 1, '類')
    if (稱 := 總稱(b)):
        說 = _上位類說(a, 稱)
        if 說 == '疑':
            return _回('疑', _句('疑', '屬於', 字(a), 字(b)), None, '未定')
        if 說 == '否':
            return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', f'(上位類 {字(稱)} 不是)'), 0, None)
    for 名, 單們 in 屬性單位.items():
        if a in 單們:
            r = 屬性(b, 名, 用候選=False)
            if r['種'] == '答' and r['值']:
                return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '部分', '依據', f"(屬性 {字(b)} {名} {_值字(r['值'])})"), 1, '部分')
    時 = 圈.時間鏈
    if a in 時 and b in 時:
        if 時.index(a) < 時.index(b):
            return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '部分', '依據', '(時間鏈)'), 1, '部分')
        return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', '(時間鏈)'), 0, None)
    角 = _事實().get('角色', {}).get(b)
    if 角:
        if a in 角['通常'] or any((x in 角['通常'] for x, _ in 上位鏈(a)[:3])):
            return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '未定', '依據', f'(角色 {字(b)} 通常)'), 1, '未定')
        可 = 角.get('可能')
        if 可 and 圈.是子集(a, 可):
            return _回('疑', _句('疑', '屬於', 字(a), 字(b)), None, '未定')
        if 認得(a):
            return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', f"(角色 {字(b)} 限 {字(可 or '?')})"), 0, None)
        return _回('缺', _句('缺', '屬於', 字(a), 字(b)), None, '未定')
    if 是另一塊(a, b):
        return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', '(分割 另一塊)'), 0, None)
    why = 圈.是子集(a, b)
    if why and str(why).startswith('類別＝') and (b not in _粗類根):
        why = None
    if why:
        v = _詞庫().get(a) or {}
        歧 = v.get('歧義') or []
        b類 = (_詞庫().get(b) or {}).get('類') or 圈.泛稱.get(b)
        if not str(why).startswith(_信得過) and len(歧) > 1 and (b類 in 歧):
            return _回('疑', _句('疑', '類', 字(a), '候選', *歧), None, '類')
        return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', '類', '依據', _依圈(why)), 1, '類')
    p = _部分現查(a, b)
    if p:
        return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', p[0], '依據', f'(WordNet {字(p[1])})'), 1, p[0])
    if 用候選:
        r = _候選查('屬於', (a, b))
        if r:
            式 = r['值']
            if 式 == '不屬於':
                return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', '(候選 模型)'), 0, None, 候選=True)
            return _回('答', _句('答', '屬於', 字(a), 字(b), '是', '方式', 式, '依據', '(候選 模型)'), 1, 式, 候選=True)
    整們 = [r['B'] for r in _事實().get('屬於', []) if r['A'] == a and r['方式'] == '部分']
    if 整們 and b not in 整們 and (圈.類別們(b) or _詞庫().get(b)):
        return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', f'(部分 {字(a)} {字(整們[0])})'), 0, None)
    a鏈 = 上位鏈(a)
    b是類 = bool(圈.類別們(b) and b in {正(e) for k in 圈.類別們(b) for e in 圈._類()['類別'].get(k, {}).get('en', [])}) or any((b in _事實()['屬性'][n] for n in _事實().get('屬性', {})))
    同域 = (_詞庫().get(a) or {}).get('類') and (_詞庫().get(a) or {}).get('類') == (_詞庫().get(b) or {}).get('類')
    if a鏈 and (b是類 or 同域):
        return _回('答', _句('答', '屬於', 字(a), 字(b), '否', '依據', '(上位 ' + ' '.join((字(x) for x, _ in a鏈[:2])) + ')'), 0, None)
    缺 = _回('缺', _句('缺', '屬於', 字(a), 字(b)), None, '未定')
    if 問:
        return 問模型('屬於', (a, b), 缺)
    return 缺

def 方式(A, B, 世=None):
    return 屬於(A, B, 世).get('方式') or '未定'
_群字 = {'group', 'social group', 'organization', 'collection', 'unit'}

def 是群體(B):
    b = 正(B)
    return any((r['B'] == b and r['方式'] == '成員' for r in _事實().get('屬於', []))) or any((x in _群字 for x, _ in 上位鏈(b)))

def _個體方式(A, B):
    s = str(A).strip()
    if not s[:1].isupper():
        return None
    return '成員' if 是群體(B) else '類'

def _題內類(B):
    b = 正(B)
    return '類' if not 認得(b) and (not any((r['B'] == b for r in _事實().get('屬於', [])))) else None

def 有(B, A, 世=None):
    r = 屬於(A, B, 世)
    a, b = (字(正(A)), 字(正(B)))
    if r['種'] != '答':
        return _回(r['種'], r['句'].replace('(缺 屬於', '(缺 有', 1) if r['種'] == '缺' else r['句'], None, r.get('方式'))
    是 = r['值'] == 1 and r['方式'] in ('部分', '成員')
    依 = f'(反向 屬於 {a} {b} ' + (f"方式 {r['方式']})" if r['值'] == 1 else '否)')
    return _回('答', _句('答', '有', b, a, '是' if 是 else '否', '依據', 依), 1 if 是 else 0, r.get('方式'))

def 互斥(A, B, 世=None):
    a, b = (正(A), 正(B))
    for 名, 切 in (_事實().get('分割') or {}).items():
        if not 名.startswith('_') and any(({a, b} == {正(x) for x in 塊} for 塊 in 切.get('塊們', []))):
            return (1, f'(答 互斥 {字(a)} {字(b)} 是 依據 (分割 {名}))')
    for x, y in ((a, b), (b, a)):
        if x == y or 屬於(x, y, 世)['值'] == 1:
            return (0, f'(答 互斥 {字(a)} {字(b)} 否 依據 (屬於 {字(x)} {字(y)}))')
    角們 = {r['A'] for r in _事實().get('屬於', []) if r['方式'] == '成員'} | set(_事實().get('角色') or {})
    for x in (a, b):
        if x in 角們:
            return (0, f'(答 互斥 {字(a)} {字(b)} 否 依據 (角色 {字(x)} 跟分類交叉))')
    return (1, f'(答 互斥 {字(a)} {字(b)} 是)')

def 合稱(A, B, C, 容器=None, 他們=(), 世=None):
    a, b, c = (正(A), 正(B), 正(C))
    路 = []
    v, s = 互斥(a, b, 世)
    路.append(s)
    if not v:
        return {'值': 0, '句': f'(答 合稱 {字(a)} {字(b)} {字(c)} 否 依據 兩組不互斥)', '路徑': 路}
    for w in 他們:
        w = 正(w)
        if w and w not in (a, b, c) and (屬於(w, c, 世)['值'] == 1):
            路.append(f'(答 屬於 {字(w)} {字(c)} 是)')
            return {'值': 0, '句': f'(答 合稱 {字(a)} {字(b)} {字(c)} 否 依據 (題內另有 {字(w)}))', '路徑': 路}
    ra, rb = (屬於(a, c, 世), 屬於(b, c, 世))
    if ra['值'] == 1 and rb['值'] == 1:
        路 += [ra['句'], rb['句']]
        return {'值': 1, '句': f'(答 合稱 {字(a)} {字(b)} {字(c)} 是 依據 兩組都屬於)', '路徑': 路}
    for 名, 切 in (_事實().get('分割') or {}).items():
        if 名.startswith('_'):
            continue
        if not any(({a, b} == {正(x) for x in 塊} for 塊 in 切.get('塊們', []))):
            continue
        路.append(f"(答 分割 {字(切['母'])} {名} {字(a)} {字(b)})")
        rc = 屬於(c, 切['母'], 世)
        if rc['值'] != 1:
            return {'值': 0, '句': f"(答 合稱 {字(a)} {字(b)} {字(c)} 否 依據 ({字(c)} 不屬於 {字(切['母'])}))", '路徑': 路}
        路.append(rc['句'])
        if not 容器:
            return {'值': 0, '句': f'(缺 合稱 {字(a)} {字(b)} {字(c)} 依據 沒有容器)', '路徑': 路}
        rm = 屬於(c, 容器, 世)
        if rm['值'] != 1 or rm.get('方式') != '成員':
            return {'值': 0, '句': f'(答 合稱 {字(a)} {字(b)} {字(c)} 否 依據 ({字(正(容器))} 的成員不是 {字(c)}))', '路徑': 路}
        路.append(rm['句'])
        return {'值': 1, '句': f'(答 合稱 {字(a)} {字(b)} {字(c)} 是 依據 (分割 {名}＋容器 {字(正(容器))}))', '路徑': 路}
    return {'值': 0, '句': f'(答 合稱 {字(a)} {字(b)} {字(c)} 否 依據 查不到兩組合起來是 {字(c)})', '路徑': 路}

def 歸類(物, 所在=None):
    x = 正(物)
    線 = 圈.連(x, 'people')
    自類 = (圈.類別們(x) or [None])[0] or (_詞庫().get(x) or {}).get('類') or (_名庫().get(x) or {}).get('類別')
    if 線 and (not any((e == '代稱' for _, e, _ in 線))):
        return _回('答', _句('答', '歸類', 字(x), '人', '依據', '(' + ' '.join(['屬於'] + [字(線[0][0])] + [字(y) for _, _, y in 線]) + ')'), '人')
    if 線 and 所在 is not None and 是群體(所在):
        代 = next(((s, y) for s, e, y in 線 if e == '代稱'))
        return _回('答', _句('答', '歸類', 字(x), '人', '依據', f'(代稱 {字(代[0])} {字(代[1])})', f'(所在 {字(正(所在))} 群體)'), '人')
    if 自類:
        依 = f'(所在 {字(正(所在))} 不是群體)' if 所在 is not None else '(類別)'
        return _回('答', _句('答', '歸類', 字(x), 字(自類), '依據', 依), 自類)
    return _回('缺', _句('缺', '歸類', '物', 字(x)))

def _直接值(w, 名, 用候選):
    e = _事實().get('屬性', {}).get(名, {}).get(w)
    if e and _關了(e):
        e = None
    if e:
        if e.get('值') is None:
            return ('不統一', e.get('候選', []))
        return (F(e['值']) if not isinstance(e['值'], str) else e['值'], '集合事實')
    for r in _換算():
        if r.get('語境') == 名 and w in [正(x) for x in r.get('詞', [])] and ('值' in r.get('換算', {})):
            return (F(r['換算']['值']), f"換算#{r['id']}")
    for u in 屬性單位.get(名, ()):
        if (w, u) in _T._表:
            return (F(_T._表[w, u]), '常識工具小表')
    if 用候選:
        r = _候選查('屬性', (w, 名))
        if r:
            return (F(r['值']) if 名 not in 是否屬性 else r['值'], '候選')
    return None

def 屬性(X, 名, 世=None, 用候選=True, 問=False):
    名 = 屬性名(名)
    x = 正(X)
    專名 = str(X).strip()[:1].isupper()
    疑方式 = []

    def 取值(節):
        if 世 is not None and (節, 名) in 世.設值:
            return ('值', 世.設值[節, 名], '題內')
        d = _直接值(節, 名, 用候選)
        if d is None:
            return None
        return d if d[0] == '不統一' else ('值', d[0], d[1])

    def 取邊(節):
        邊 = []
        if 世 is not None:
            for 母, 式 in 世.屬.get(節, []):
                式 = _題內式(X, 節, 母, 式)
                if 式 == '未定':
                    疑方式.append((節, 母))
                    continue
                if 式 in ('類', '標籤'):
                    邊.append((母, 關.關係句(節, '標籤' if 式 == '標籤' else '屬於', 母, '題內', 式), None, 0))
        if not (節 == x and 專名):
            for i, (祖, 源) in enumerate(上位鏈(節)):
                邊.append((祖, 關.關係句(節, '上位', 祖, 源, '類'), 節, i))
        return 邊
    r = 關.查屬性(x, 名, 取邊, 取值, (lambda a, n: 世.斷句(a, n)) if 世 is not None else None)
    矛 = [dict(反證=f'{字(s.主)} 不屬於 {字(s.客)}', 正證=' → '.join((f'{字(t.主)} {t.關係} {字(t.客)}' for t in 路))) for s, 路 in r['矛盾']]
    if r['種'] == '答':
        節, 依路 = (r['節'], _路字(r['路徑']))
        if r['來源'] == '題內':
            return _回('答', _句('答', 名, 字(x), _值字(r['值']), '依據', f'(題內 {字(節)})' + 依路), r['值'], 路徑=[關.說(t) for t in r['路徑']], 矛盾=矛)
        依 = f'(屬性 {字(節)})' + 依路 + (' (候選 模型)' if r['來源'] == '候選' else '')
        return _回('答', _句('答', 名, 字(x), _值字(r['值']), '依據', 依), r['值'], 來源=r['來源'], 路徑=[關.說(t) for t in r['路徑']], 矛盾=矛)
    if r['種'] == '疑':
        if r['來源'] == '不統一':
            return _回('疑', _句('疑', '屬性', 名, '物', 字(x), '候選', *[str(c[0]) for c in r['候選']]))
        return _回('疑', _句('疑', '屬性', 名, '物', 字(x), '候選', *[_值字(c[0]) for c in r['候選']]), 候選=[dict(值=c[0], 從=c[1], 路徑=[關.說(t) for t in c[2]], 來源=c[3]) for c in r['候選']], 矛盾=矛)
    if 疑方式:
        return _回('疑', _句('疑', '方式', 字(疑方式[0][0]), 字(疑方式[0][1])))
    缺 = _回('缺', _句('缺', '屬性', 名, '物', 字(x)), 矛盾=矛) if 矛 else _回('缺', _句('缺', '屬性', 名, '物', 字(x)))
    if 問:
        return 問模型('屬性', (x, 名), 缺)
    return 缺

def 查(句, 世=None, 問=False):
    w = str(句).strip().strip('()').split()
    if len(w) == 3 and w[0] == '屬於':
        return 屬於(w[1], w[2], 世, 問=問)['句']
    if len(w) == 3 and w[0] == '方式':
        return _句('答', '方式', w[1], w[2], 方式(w[1], w[2], 世))
    if len(w) == 3 and w[0] == '屬性':
        return 屬性(w[1], w[2], 世, 問=問)['句']
    return _句('疑', '範圍', '集合', 字(句))
宣告 = {'常識.屬於': '(工具 常識.屬於 吃 (甲 乙) 吐 (是否) 階 1 確定)', '常識.屬性': '(工具 常識.屬性 吃 (類 屬性名) 吐 (數) 階 1 確定)'}

def 外呼_屬於(參, 入=()):
    r = 屬於(參[0], 參[1], 用候選=False)
    return {'值': F(r['值'])} if r['種'] == '答' else {'拒': r['句']}

def 外呼_屬性(參, 入=()):
    r = 屬性(參[0], 參[1], 用候選=False)
    if r['種'] != '答':
        return {'拒': r['句']}
    v = r['值']
    return {'值': F(1 if v == '是' else 0) if isinstance(v, str) else F(v)}

def _複(w):
    w = str(w)
    return w if w.endswith('s') else w[:-1] + 'ies' if w.endswith('y') and w[-2:-1] not in 'aeiou' else w + 'es' if w.endswith(('ch', 'sh', 'x')) else w + 's'

def 問句(關係, 參, 法):
    if 關係 == '屬性':
        x, 名 = 參
        if 名 in 是否屬性:
            return {'正': f'Can a {x} fly? Answer yes or no.', '反': f'Is a {x} unable to fly? Answer yes or no.'}[法]
        p = 屬性複數[名]
        return {'數': f'How many {p} does a {x} have? Answer with one number.', '有': f'Does a {x} have {p}? Answer yes or no.'}[法]
    a, b = 參
    return {'類': f'Is a {a} a kind of {b}? Answer yes or no.', '有': f'Does a {b} normally have {_複(a)} as its own parts or members (not things just placed in or on it)? Answer yes or no.'}[法]
問法們 = {'屬於': ('類', '有'), '屬性數': ('數', '有'), '屬性是否': ('正', '反')}

def _解(法, 回):
    t = str(回 or '').strip().lower()
    if not t:
        return None
    if 法 != '數':
        m = re.match('\\W*(yes|no)\\b', t)
        return {'yes': '是', 'no': '否'}[m.group(1)] if m else None
    m = re.match('\\W*(-?\\d+)\\b', t)
    if m:
        return m.group(1)
    n = {'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'ten': '10'}
    m = re.match('\\W*([a-z]+)', t)
    return n.get(m.group(1)) if m else None

def 判雙向(關係, 參, 正答, 反答):
    if 關係 == '屬於':
        if 正答 == '是' and 反答 == '是':
            return ('矛盾', None)
        if 正答 == '否' and 反答 == '否':
            return ('合理', '不屬於')
        return ('合理', '類' if 正答 == '是' else '部分')
    if 參[1] in 是否屬性:
        return ('合理', 正答) if 正答 != 反答 else ('矛盾', None)
    try:
        n = int(正答)
    except (TypeError, ValueError):
        return ('矛盾', None)
    return ('合理', 正答) if (n > 0) == (反答 == '是') else ('矛盾', None)

def _錄音():
    d = {}
    if 錄音檔.exists():
        for l in 錄音檔.read_text(encoding='utf-8').splitlines():
            if l.strip():
                r = json.loads(l)
                d[r['鍵']] = r
    return d
_或 = []

def _問一次(關係, 參, 法, 模型, 連網):
    鍵 = json.dumps([關係, list(參), 法, 模型], ensure_ascii=False)
    音 = _錄音()
    if 鍵 in 音:
        r = dict(音[鍵])
        r.pop('值', None)
        r.pop('拒', None)
        v = _解(法, r.get('回'))
        if v is not None:
            r['值'] = v
        else:
            r['拒'] = f"(疑 答型 {字(str(r.get('回'))[:30])})"
        return r
    if not 連網:
        return None
    if not _或:
        import importlib.util as u
        s = u.spec_from_file_location('或呼叫', str(或呼叫檔))
        m = u.module_from_spec(s)
        s.loader.exec_module(m)
        _或.append(m)
    q = 問句(關係, 參, 法)
    try:
        回 = _或[0].問(模型, q, 上限=40)
    except Exception as e:
        回 = None
        錯 = type(e).__name__
    else:
        錯 = ''
    值 = _解(法, 回)
    r = {'工具': '常識.集合問', '鍵': 鍵, '模型': 模型, '問句': q, '回': 回, '時間': time.strftime('%Y-%m-%d %H:%M:%S')}
    if 值 is not None:
        r['值'] = 值
    else:
        r['拒'] = f'(缺 錄音 常識.集合問)' if 回 is None else f'(疑 答型 {字(str(回)[:30])})'
        if 錯:
            r['錯'] = 錯
    if 回 is None:
        return r
    with 錄音檔.open('a', encoding='utf-8') as f:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
    return r

def _入候選(關係, 參, 值, 判們, 兩模型一致):
    全 = {'_meta': {'說明': '集合.py 問模型得來的候選常識。入庫條件：至少一個模型雙向問句合理（類否＋有是＝部分、類是＋有否＝類；數>0 配 有＝是）；兩模型一致是加分（欄 兩模型一致）。前後矛盾的模型不算。正式資料優先；用到時依據標 (候選 模型)。所有關係都是「通常」，題目原句優先。', '建立': 'Claude子代理-集合分類常識 2026-12-01'}, '候選': []}
    if 候選檔.exists():
        全 = json.loads(候選檔.read_text(encoding='utf-8'))
    if any((r['關係'] == 關係 and r['參'] == list(參) for r in 全['候選'])):
        return
    列 = {'關係': 關係, '參': list(參), '值': 值, '強度': '通常', '兩模型一致': 兩模型一致, '判': 判們, '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '狀態': '候選'}
    if 關係 == '屬於' and 值 == '部分':
        列['反向'] = ['有', 參[1], 參[0]]
    全['候選'].append(列)
    候選檔.write_text(json.dumps(全, ensure_ascii=False, indent=1), encoding='utf-8')
    _快.pop('候選', None)
允許連網 = False

def 問模型(關係, 參, 缺=None, 連網=None):
    連網 = 允許連網 if 連網 is None else 連網
    種 = '屬於' if 關係 == '屬於' else '屬性是否' if 參[1] in 是否屬性 else '屬性數'
    正法, 反法 = 問法們[種]
    判們, 合理 = ([], {})
    for m in 模型們:
        正 = _問一次(關係, 參, 正法, m, 連網)
        反 = _問一次(關係, 參, 反法, m, 連網)
        if not (正 and 反 and ('值' in 正) and ('值' in 反)):
            答型 = any((x and str(x.get('拒', '')).startswith('(疑 答型') for x in (正, 反)))
            判們.append({'模型': m, '判': '答型' if 答型 else '沒答', '回': [x.get('回') for x in (正, 反) if x]})
            continue
        判, 值 = 判雙向(關係, 參, 正['值'], 反['值'])
        判們.append({'模型': m, 正法: 正['值'], 反法: 反['值'], '判': 判, '值': 值})
        if 判 == '合理':
            合理[m] = 值
    缺句 = 缺 or _回('缺', _句('缺', 關係, *[字(p) for p in 參]))
    if not 合理:
        if any((j['判'] == '兩否' for j in 判們)):
            return _回('疑', _句('疑', '屬於', 字(參[0]), 字(參[1])), 紀錄=判們)
        if any((j['判'] == '矛盾' for j in 判們)):
            return _回('疑', _句('疑', '矛盾', 關係, *[字(p) for p in 參]), 紀錄=判們)
        r = dict(缺句)
        r['紀錄'] = 判們
        return r
    if len(合理) < 2 and '不屬於' in 合理.values():
        return _回('疑', _句('疑', '屬於', 字(參[0]), 字(參[1])), 紀錄=判們)
    if len(合理) < 2 and any((j['判'] in ('答型', '矛盾') for j in 判們)):
        頭 = ('疑', '屬性', 參[1], '物', 字(參[0])) if 關係 == '屬性' else ('疑', '方式', 字(參[0]), 字(參[1]))
        return _回('疑', _句(*頭, '候選', *sorted(set(合理.values()))), 紀錄=判們)
    值們 = sorted(set(合理.values()))
    if len(值們) > 1:
        頭 = ('疑', '屬性', 參[1], '物', 字(參[0])) if 關係 == '屬性' else ('疑', '方式', 字(參[0]), 字(參[1]))
        return _回('疑', _句(*頭, '候選', *值們), 紀錄=判們)
    _入候選(關係, 參, 值們[0], 判們, len(合理) == 2)
    r = 屬性(參[0], 參[1]) if 關係 == '屬性' else 屬於(參[0], 參[1])
    r['紀錄'] = 判們
    return r
if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '查':
        print(查(sys.argv[2]))
        sys.exit(0)
    例 = [('屬於', 'white horse', 'horse'), ('屬於', 'horse', 'white horse'), ('屬於', 'box of donuts', 'donut'), ('屬於', 'box of donuts', 'box'), ('屬於', 'spider', 'insect'), ('屬於', 'ladybug', 'insect'), ('屬於', 'chicken', 'animal'), ('屬於', 'wheel', 'bicycle'), ('屬於', 'block', 'town'), ('屬於', 'player', 'team'), ('屬於', 'day', 'week'), ('屬性', 'dog', '腳數'), ('屬性', 'beagle', '腳數'), ('屬性', 'butterfly', '腳數'), ('屬性', 'animal', '腳數'), ('屬性', 'crab', '腳數'), ('屬性', 'bird', '會飛'), ('屬性', 'penguin', '會飛'), ('屬性', 'wheel', '輪數'), ('屬性', 'white horse', 'leg')]
    for 何, a, b in 例:
        r = 屬於(a, b) if 何 == '屬於' else 屬性(a, b)
        print(f"{何}({a}, {b})  →  {r['句']}")
    w = 世界().設('Rex', '腳數', 3).屬於('Rex', 'dog').屬於('Tom', 'team')
    print('世界：Rex 屬於 dog、Rex 3 隻腳、Tom 屬於 team')
    for 何, a, b in [('屬性', 'Rex', '腳數'), ('屬性', 'dog', '腳數'), ('屬於', 'Rex', 'dog'), ('屬於', 'Rex', 'horse'), ('屬性', 'Tom', '腳數')]:
        r = 屬於(a, b, w) if 何 == '屬於' else 屬性(a, b, w)
        print(f"{何}({a}, {b})  →  {r['句']}")
    print('雙向：', 有('bicycle', 'wheel')['句'], '｜', 有('animal', 'dog')['句'])
    print('題內優先（車拆掉了輪子）：', 屬於('wheel', 'car', 世界().不屬於('wheel', 'car'))['句'], '｜ 常識：', 屬於('wheel', 'car')['句'])
    print('Codex 對照：', 歸類('trombonist', 'band')['句'], '｜', 歸類('trombone', 'band')['句'], '｜', 歸類('trombone', 'storeroom')['句'])
