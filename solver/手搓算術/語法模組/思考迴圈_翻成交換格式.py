# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
宣告 = '核心 v3＋整除 缺 借還、若、集合 ＋ 錢 v1 部分'
線名 = '思考迴圈'
螺旋宣告 = {'名': '思考迴圈 出向翻譯（讀格／工具鏈 → 交換格式事實表）', '檔': '語法模組\\思考迴圈_翻成交換格式.py', '吃': ['思考迴圈.末內部（題、讀格 b、推理鏈 T.鏈）'], '寫到': 宣告, '讀到': '—（只寫）', '守': ['每筆事實先用數字核過才交', '翻不出就未交＋翻不出帳，不降級硬翻', '殘表（未交非空）不准單線出主答'], '註': '#425 二任 12-15；中文線範本 交換\\中文原型\\主線\\翻成交換格式.py'}

def 開():
    return os.environ.get('思考迴圈_翻成交換格式', '1') not in ('0', 'false', 'False')

def _短詞():
    return os.environ.get('思考迴圈_翻譯短詞', '1') not in ('0', 'false', 'False')

def _數(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
_分圈快: dict = {}

def _分圈表():
    if not _分圈快:
        import json
        夾 = os.path.join(HERE, '英文階梯', '概念表_分')
        能有, 位 = (set(), set())
        try:
            for l in open(os.path.join(夾, '可所屬_WordNet帳.jsonl'), encoding='utf-8'):
                if l.strip():
                    能有.add(json.loads(l)['詞'])
            for l in open(os.path.join(夾, '人物分圈.jsonl'), encoding='utf-8'):
                if l.strip():
                    位 |= set(json.loads(l).get('位置詞') or [])
        except (OSError, ValueError, KeyError):
            pass
        _分圈快.update({'能有': 能有, '位置': 位})
    return _分圈快
_人名義 = {'noun.person', 'noun.quantity', 'noun.animal'}

def _小寫人名(字: str) -> bool:
    import 句子成分 as _成
    w = 字.split('的')[0].strip().lower()
    if not re.fullmatch('[a-z]+', w):
        return False
    _, _, 名 = _成._表()
    return w in 名 and _成._詞類(w) <= _人名義

def 分圈(字: str, 號: str, 事實) -> str:
    if 字 == '*':
        return '群'
    if 字[:1].isupper():
        return '人'
    if _小寫人名(字):
        return '人'
    表 = _分圈表()
    頭 = 字.lower().split()[-1] if 字.split() else 字.lower()
    單 = re.sub('(?<=[a-z])s$', '', 頭)
    if 頭 in 表['能有'] or 單 in 表['能有'] or 字.lower() in 表['能有']:
        return '人'
    if 頭 in 表['位置'] or 單 in 表['位置']:
        有 = False
        for f in 事實:
            if 號 not in f[3:5] and (not (f[0] == '量' and f[3] == 號)):
                if any((isinstance(x, str) and x.startswith(號 + '.') for x in f[3:])):
                    return '物'
                continue
            if f[0] == '量':
                continue
            if f[0] != '移轉' or '外' not in f[3:5]:
                return '物'
            有 = True
        return '位置' if 有 else '物'
    return '物'

class _簿:

    def __init__(self, T模):
        self.T模 = T模
        self.人, self.物, self.格名, self.量名 = ({}, {}, {}, {})
        self.事實 = []
        self.附表, self.未交, self.長寫 = ({}, [], [])
        self.問 = None
        self.問式 = None
        self.名數 = 0
        self.數格 = {}
        self.量角色 = {}
        self.行角色 = {}
        self.問時刻 = False
        self.量註 = {}
        self.物註 = {}
        self.無起始0 = set()

    def 人號(self, 主):
        if 主 not in self.人:
            if 主 == '*':
                self.人[主] = '全體'
            else:
                序, 變 = (len([x for x in self.人.values() if x.startswith('人集合')]) + 1, '')
                while 序:
                    序, 餘 = divmod(序 - 1, 26)
                    變 = chr(ord('A') + 餘) + 變
                self.人[主] = f'人集合{變}'
        return self.人[主]

    def 物號(self, 單):
        self.物.setdefault(單, f'物{len(self.物) + 1}')
        return self.物[單]

    def 格(self, k, b):
        if k in self.格名:
            return self.格名[k]
        主, 單 = (k[0], k[1])
        基 = self.人號(主)
        同 = [kk for kk in self.格名 if kk[0] == 主 and kk[1] == 單]
        實 = 基 if not 同 else f'{基}_{len(同) + 1}'
        if 同:
            self.人.setdefault(f'{主}#{len(同) + 1}', 實)
        self.格名[k] = f'{實}.{self.物號(單)}@t0'
        c = b.格.get(k, {})
        if c.get('來源') == '題':
            ID = f"E{(c.get('句') if c.get('句') is not None else 0)}.{len(self.事實) + 1}"
            self.事實.append(('量', ID, 0, 實, self.物號(單), F(c['值'])))
            self.附表[ID] = f'''(源 {線名} 句{c.get('句')} 讀格·{c.get('向') or '量'} _ (文 值 "{(c.get('片') or '').strip()[:40]}"))'''
        return self.格名[k]

    def 新量名(self, 前='g'):
        self.名數 += 1
        return f'{前}{self.名數}'

    def 可分(self, 單) -> bool:
        if self.物註.get(self.物.get(單)) == '不可分':
            return False
        return '/' in 單 or 單 == 'dollar' or 單 in ('速', '長', '時', 'percent') or (self.T模._維(單.partition(' of ')[0]) is not None) or (單 == 'number') or (self.物註.get(self.物.get(單)) == '可分') or _不可數(單)

    def 輸出(self, b):
        T模 = self.T模
        try:
            import 教材
            教材.標記(self)
        except ImportError:
            pass
        名行, 表名 = ([], [])
        位置號 = set()
        for 主, 號 in self.人.items():
            圈 = 分圈(主.split('#')[0], 號, self.事實)
            if 圈 == '位置':
                位置號.add(號)
            if '#' in 主:
                字 = 主.split('#')[0]
                名行.append(f'(名 {號} {字} ({圈} 另一格))')
                表名.append(f'名 {號} = {字} 另一格 ; {圈}')
            else:
                名行.append(f"(名 {號} {('全體' if 主 == '*' else 主)} ({圈}))")
                表名.append(f"名 {號} = {('全體' if 主 == '*' else 主)} ; {圈}")
        for 單, 號 in self.物.items():
            分 = self.可分(單)
            名行.append(f'''(名 {號} "{單.replace('/', ' per ')}" (起始0{(' 可分' if 分 else '')}))''')
            起0 = '' if 號 in self.無起始0 else ' 起始0'
            表名.append(f"名 {號} = {單.replace('/', ' per ')} ; {('可分' if 分 else '可數 不可分')}{起0}{(' 可負' if 號 in getattr(self, '可負物', ()) else '')}")
        行們, 表行 = (list(名行), list(表名))
        for 名, v in self.量名.items():
            行們.append(f"(名 {名} 量 ({('?' if v is None else _數(v))}))")
            表行.append(f"量 {名} = {('?' if v is None else _數(v))}" + (f' ; {self.量註[名]}' if self.量註.get(名) else ''))

        def 參(x):
            return _數(x) if isinstance(x, (F, int)) else str(x)
        for f in self.事實:
            種, ID, t = (f[0], f[1], f[2])
            if 種 == '量':
                _, _, _, 實, 物, v = f
                行們.append(f'(量 {ID} t{t} {實} {物} {參(v)})')
                表行.append(f't{t} 量({實}, {物}, {參(v)})')
            elif 種 == '移轉':
                _, _, _, 甲, 乙, 物, v = f
                型 = '移動' if {甲, 乙} & 位置號 else '移轉'
                行們.append(f'({型} {ID} t{t} {甲} {乙} {物} {參(v)})')
                表行.append(f't{t} {型}({甲} -> {乙}, {物}, {參(v)})')
            elif 種 == '比較':
                _, _, _, A, B, 物, 型, v = f
                行們.append(f'(比較 {ID} t{t} {A} {B} {物} {型} {參(v)})')
                表行.append(f't{t} 比較({A}, {B}, {物}, {型} {參(v)})')
            elif 種 == '加總':
                _, _, _, 整, 部們 = f
                行們.append(f"(加總 {ID} t{t} {整} (部 {' '.join(部們)}))")
                表行.append(f"t{t} 加總({整}, {', '.join(部們)})")
            elif 種 == '取分':
                _, _, _, 甲, 乙, 物, r = f
                行們.append(f'(取分 {ID} t{t} {甲} {乙} {物} {參(r)})')
                表行.append(f't{t} 取分({甲} -> {乙}, {物}, {參(r)})')
            elif 種 == '率':
                _, _, _, 總, 底, 物, v = f
                行們.append(f'(率 {ID} t{t} {總} {底} {物} {參(v)})')
                表行.append(f't{t} 率({總}, {底}, {物}, {參(v)})')
            elif 種 == '經過':
                _, _, _, v, 物 = f
                行們.append(f'(經過 {ID} t{t} {參(v)} {物})')
                表行.append(f't{t} 經過({參(v)}, {物})')
            elif 種 == '整除':
                _, _, _, 總, 每, 商, 餘, 進, 非零 = f
                尾 = ([參(進)] if 進 else []) + (['餘非零'] if 非零 else [])
                行們.append(f"(整除 {ID} t{t} {參(總)} {參(每)} {商} {餘} {(參(進) if 進 else '_')} {('餘非零' if 非零 else '_')})")
                表行.append(f"t{t} 整除({', '.join([參(總), 參(每), str(商), str(餘)] + 尾)})")
            if ID in self.行角色:
                表行[-1] += f'  # {self.行角色[ID]}'
        if isinstance(self.問, tuple) and self.問 and (self.問[0] == '查'):
            行們.append(f"(問 查 {' '.join((str(x) for x in self.問[1:]))})")
            表行.append(f"問 查 {' '.join((str(x) for x in self.問[1:]))}")
        elif isinstance(self.問, list):
            for x in self.問:
                行們.append(f'(問 {x})')
                表行.append(f'問 {x}')
        elif self.問:
            m = re.match('(上整|下整) (\\S+) ÷ (\\S+)$', self.問)
            行們.append(f'(問 ({m[1]} {m[2]} {m[3]}))' if m else f'(問 {self.問})')
            表行.append(f'問 {self.問}')
        return (行們, '\n'.join(表行))

def _時序(簿, b, 記):
    if not 記 or 記.get('至') is not None:
        簿.未交.append(('時序帳', '問中間時點（至）這一版不翻'))
        return None
    主, 單 = (記['主'], 記['單'])
    實, 物 = (簿.人號(主), 簿.物號(單))
    t = 0
    for n, (句, 位, 種, k) in enumerate(記['事件']):
        前 = f'{實}.{物}@t{t}'
        if n == 0:
            ID = f'E{句}.0'
            簿.事實.append(('量', ID, 0, 實, 物, F(b.格[k]['值'])))
            簿.附表[ID] = f'(源 {線名} 句{句} 時序帳·起 _)'
            continue
        t += 1
        ID = f'E{句}.{t}'
        if 種 == '量':
            c = b.格[k]
            甲乙 = (實, '外') if c.get('向') == '出' else ('外', 實)
            簿.事實.append(('移轉', ID, t, 甲乙[0], 甲乙[1], 物, F(c['值'])))
            簿.附表[ID] = f'''(源 {線名} 句{句} 時序帳·{c.get('向')} _ (文 值 "{(c.get('片') or '').strip()[:40]}"))'''
        elif 種 in ('百', '倍', '分'):
            if 種 == '百':
                kk = F(b.格[k]['百變'])
                r, 向 = (abs(kk - 1), '出' if kk < 1 else '入')
            elif 種 == '倍':
                r, 向 = (F(k['k']) - 1, '入')
            else:
                c = b.格[k]
                if str(c.get('基', '前')).startswith('時:'):
                    簿.未交.append(('時序帳·分', '分數的基準是別的時點（on Monday 的量），這一版不翻'))
                    return None
                r, 向 = (F(c['值']), c.get('向'))
                if 向 not in ('出', '入'):
                    簿.未交.append(('時序帳·分', '分數事件方向讀不出'))
                    return None
                if re.search('\\bof (?:them|it|his|her|their|its)\\b', c.get('片') or '') and (not re.search('\\b(?:remaining|rest|left|leftover|remainder)\\b', c.get('片') or '')) and any((g[0] in ('取分', '移轉') and 實 in (g[3], g[4]) for g in 簿.事實)):
                    簿.未交.append(('時序帳·分', '分數 of them 前面已有增減：them＝原來那批（三十八任，使用者 deepseek 1204 #4），這一版不翻'))
                    return None
            甲乙 = (實, '外') if 向 == '出' else ('外', 實)
            if _短詞():
                簿.事實.append(('取分', ID, t, 甲乙[0], 甲乙[1], 物, r))
                簿.附表[ID] = f'(源 {線名} 句{句} 時序帳·{種} _)'
            else:
                g = 簿.新量名()
                簿.量名[g] = None
                簿.事實.append(('比較', f'{ID}a', t, g, 前, 物, '倍', r))
                簿.事實.append(('移轉', ID, t, 甲乙[0], 甲乙[1], 物, g))
                簿.附表[ID] = f'(源 {線名} 句{句} 時序帳·{種} _ (補 值=長寫:比較倍+移轉))'
                簿.長寫.append(('比較倍+移轉', f'{種}：量＝前一拍帳值 × {_數(r)}'))
        elif 種 == '買':
            ck, pk = k
            cnt, price = (F(b.格[ck]['值']), F(b.格[pk]['值']))
            c名, g = (簿.新量名('n'), 簿.新量名())
            簿.量名[c名], 簿.量名[g] = (cnt, None)
            簿.事實.append(('比較', f'{ID}a', t, g, c名, 物, '倍', price))
            簿.事實.append(('移轉', ID, t, 實, '外', 物, g))
            簿.附表[ID] = f'(源 {線名} 句{句} 時序帳·買 _ (補 值=長寫:件數×單價))'
            簿.長寫.append(('比較倍+移轉（件數×單價）', '買 N 件 × 單價＝付出的錢'))
        else:
            簿.未交.append(('時序帳', f'事件種 {種} 這一版不翻'))
            return None
    return f'{實}.{物}@t{t}'

def _步(簿, b, s):
    名, 候, 值 = (s['工具'], s.get('候') or {}, F(s['值']))
    鍵們, 需值 = (s.get('需鍵') or [], [F(x) for x in s.get('需值') or []])
    for k, v in zip(鍵們, 需值):
        if k is None or k not in b.格 or F(b.格[k]['值']) != v:
            簿.未交.append((名, '需要的量對不回格（部分／衍生算的），這一版不翻'))
            return None
    新k = s.get('新k') or (f'{b.目標[0]}差', s.get('單') or b.目標[1], '差')
    出 = 簿.格(新k, b)
    t, 物 = (0, 簿.物號(新k[1]))
    ID = f'S{len(簿.事實) + 1}'
    if 名 in ('合計', '同動合計', '上位合計', '各人合計'):
        部鍵 = list(s.get('需格') or []) or list(鍵們)
        if not 部鍵 or sum((F(b.格[k]['值']) for k in 部鍵)) != 值:
            簿.未交.append((名, '合計的部分加起來對不上'))
            return None
        簿.事實.append(('加總', ID, t, 出, [簿.格(k, b) for k in 部鍵]))
    elif 名 == '比較（倍／差）':
        rel = 候.get('關')
        if not rel or len(鍵們) != 1:
            簿.未交.append((名, '比較關係缺'))
            return None
        k_, c_ = (F(rel['k']), F(rel['c']))
        入 = 簿.格(鍵們[0], b)
        A, B = (出, 入) if 候.get('向') == '正' else (入, 出)
        a值, b值 = (值, 需值[0]) if 候.get('向') == '正' else (需值[0], 值)
        if a值 != k_ * b值 + c_:
            簿.未交.append((名, '比較式核不過'))
            return None
        if c_ == 0:
            簿.事實.append(('比較', ID, t, A, B, 物, '倍', k_))
        elif k_ == 1:
            簿.事實.append(('比較', ID, t, A, B, 物, '差', c_))
        else:
            m = 簿.新量名('m')
            簿.量名[m] = None
            簿.事實.append(('比較', f'{ID}a', t, m, B, 物, '倍', k_))
            簿.事實.append(('比較', ID, t, A, m, 物, '差', c_))
            簿.長寫.append(('比較倍+比較差', 'N more/less than k times：中間量兩筆比較'))
    elif 名 in ('率乘·求總', '率乘·求底'):
        率們 = [候['率']] if '率' in 候 else list(候.get('率們') or [])
        if not 率們 or any((b.格[k].get('來源') != '題' for k in 率們)) or len(鍵們) != 1:
            簿.未交.append((名, '率不是題目明寫的格'))
            return None
        R = sum((F(b.格[k]['值']) for k in 率們))
        入 = 簿.格(鍵們[0], b)
        if 名 == '率乘·求總':
            if 值 != R * 需值[0]:
                簿.未交.append((名, '率×底 核不過'))
                return None
            簿.事實.append(('率', ID, t, 出, 入, 物, R) if _短詞() else ('比較', ID, t, 出, 入, 物, '倍', R))
        else:
            if R == 0:
                簿.未交.append((名, '率是 0'))
                return None
            if 值 != 需值[0] / R:
                import math
                q = 需值[0] / R
                邊 = '最小整數' if 值 == math.ceil(q) else '最大整數' if 值 == math.floor(q) else None
                if not 邊:
                    簿.未交.append((名, '總÷率 核不過'))
                    return None
                if _短詞():
                    簿.問式 = f"{('上整' if 邊 == '最小整數' else '下整')} {入} ÷ {_數(R)}"
                    return 簿.問式
                n = 簿.新量名('n')
                簿.量名[n] = None
                簿.問式 = f"{邊} {n} : {n} * {_數(R)} {('>=' if 邊 == '最小整數' else '<=')} {入}"
                簿.長寫.append(('最小／最大整數（率×份數 ≥ 總）', '進位／捨去：用 問 最小／最大整數 長寫'))
                return n
            簿.事實.append(('率', ID, t, 入, 出, 簿.物號(鍵們[0][1]), R) if _短詞() else ('比較', ID, t, 入, 出, 簿.物號(鍵們[0][1]), '倍', R))
        if not _短詞():
            簿.長寫.append(('比較倍（率×底）', '總＝底×率 寫成 比較 倍'))
    elif 名 == '率乘·求率（含平分）':
        if '總格們' in 候 or '總值' in 候:
            簿.未交.append((名, '合併總量／先扣再平分 這一版不翻'))
            return None
        if '總格' in 候 and len(鍵們) == 1:
            總k, 底k = (候['總格'], 鍵們[0])
        elif len(鍵們) == 2:
            總k, 底k = 鍵們
        else:
            簿.未交.append((名, '總量／底量對不上'))
            return None
        if b.格[底k].get('來源') != '題':
            簿.未交.append((名, '底不是題目明寫的格（算出來的底這一版不翻）'))
            return None
        總, 底 = (F(b.格[總k]['值']), F(b.格[底k]['值']))
        if 底 == 0 or 值 != 總 / 底:
            簿.未交.append((名, '總÷底 核不過'))
            return None
        簿.格(底k, b)
        簿.事實.append(('比較', ID, t, 簿.格(總k, b), 出, 物, '倍', 底))
        簿.長寫.append(('比較倍（率×底）', '平分／每份：總＝每份×份數'))
    elif 名 == '組成差':
        部鍵 = list(s.get('需格') or [])
        if len(部鍵) < 2 or F(b.格[部鍵[0]]['值']) - sum((F(b.格[k]['值']) for k in 部鍵[1:])) != 值:
            簿.未交.append((名, '合計－其餘 核不過'))
            return None
        簿.事實.append(('加總', ID, t, 簿.格(部鍵[0], b), [簿.格(k, b) for k in 部鍵[1:]] + [出]))
    elif 名 == '差（兩格）':
        if len(鍵們) != 2:
            簿.未交.append((名, '兩格缺'))
            return None
        a, bb = (簿.格(鍵們[0], b), 簿.格(鍵們[1], b))
        大, 小 = (a, bb) if s.get('大') == 'a' else (bb, a)
        if abs(需值[0] - 需值[1]) != 值:
            簿.未交.append((名, '差核不過'))
            return None
        簿.事實.append(('加總', ID, t, 大, [小, 出]))
    elif 名 == '單位換算':
        if len(鍵們) != 1 or 需值[0] == 0:
            簿.未交.append((名, '換算來源缺'))
            return None
        r = 值 / 需值[0]
        簿.事實.append(('比較', ID, t, 出, 簿.格(鍵們[0], b), 物, '倍', r))
        簿.附表[ID] = f'(源 {線名} _ 單位換算 _ (補 值=概念推理:單位表 {_數(r)}))'
    else:
        簿.未交.append((名, '這個工具交換格式還沒有對應（合併時再改讀事實表）'))
        return None
    簿.附表.setdefault(ID, f'(源 {線名} _ 工具·{名} _)')
    return 出

def _量或率(簿, t, 值, 積, 物):
    if not 積:
        return F(值)
    n, g = (簿.新量名('n'), 簿.新量名())
    簿.量名[n], 簿.量名[g] = (F(積[0]), None)
    _率事實(簿, f'R{len(簿.事實) + 1}', t, g, n, 物, 積[1])
    return g

def _率事實(簿, ID, t, 總, 底, 物, v):
    簿.事實.append(('率', ID, t, 總, 底, 物, F(v)) if _短詞() else ('比較', ID, t, 總, 底, 物, '倍', F(v)))

def _名量(簿, v=None, 前='g'):
    名 = 簿.新量名(前)
    簿.量名[名] = None if v is None else F(v)
    return 名

def _加總或單(簿, ID, t, 部們):
    if len(部們) == 1:
        return 部們[0]
    s = _名量(簿, None, 's')
    簿.事實.append(('加總', ID, t, s, list(部們)))
    return s

def _樹量(簿, 樹, 物):
    名們, 值 = ([], F(0))
    for _, 因, 子 in 樹[1]:
        if 子 is None:
            cur, v, 餘 = (_名量(簿, 因[0], 'n'), F(因[0]), 因[1:])
        else:
            cur, v = _樹量(簿, 子, 物)
            餘 = 因
        for f in 餘:
            g = _名量(簿)
            _率事實(簿, f'R{len(簿.事實) + 1}', 0, g, cur, 物, f)
            cur, v = (g, v * F(f))
        名們.append(cur)
        值 += v
    if not 名們:
        raise ValueError('空樹')
    return (_加總或單(簿, f'S{len(簿.事實) + 1}', 0, 名們), 值)

def _積_乘法鏈(簿, 記, 答):
    if not 記:
        簿.未交.append(('積木·乘法鏈', '沒有結構紀錄'))
        return False
    try:
        名, 值 = _樹量(簿, 記, 簿.物號('item'))
    except (ValueError, RecursionError):
        簿.未交.append(('積木·乘法鏈', '結構紀錄是空的'))
        return False
    if 值 != 答:
        簿.未交.append(('積木·乘法鏈', '件數×每件量 核不過'))
        return False
    簿.問 = 名
    return True

def _積_鏈扣(簿, 記, 答):
    if not 記 or not 記.get('鏈'):
        簿.未交.append(('積木·鏈扣', '沒有乘法鏈紀錄'))
        return False
    物 = 簿.物號('item')
    try:
        名, 值 = _樹量(簿, 記['鏈'], 物)
    except (ValueError, RecursionError):
        簿.未交.append(('積木·鏈扣', '結構紀錄是空的'))
        return False
    實 = 簿.人號('*')
    簿.事實.append(('比較', 'E0.0', 0, f'{實}.{物}@t0', 名, 物, '倍', F(1)))
    簿.事實.append(('移轉', 'E1.1', 1, 實, '外', 物, F(記['扣'])))
    if 值 - F(記['扣']) != 答:
        簿.未交.append(('積木·鏈扣', '總量－扣 核不過'))
        return False
    簿.問 = f'{實}.{物}@t1'
    return True
_進動 = {'pick', 'collect', 'dig', 'catch', 'find', 'buy', 'get', 'earn', 'receive', 'bake', 'make', 'harvest', 'gather', 'win', 'save', 'take', 'pull', 'draw', 'bring', 'grow', 'fold', 'pack', 'plant', 'build', 'paint', 'write', 'read', 'score', 'cut'}
_出動 = {'give', 'sell', 'eat', 'use', 'spend', 'lose', 'donate', 'throw', 'send', 'mail', 'ship', 'lend', 'drink', 'pay', 'hand', 'pass', 'drop'}

def _積_事件量加總(簿, 記, 答):
    主, 單, 動 = (記.get('主'), 記.get('物'), 記.get('動') or '')
    向 = '入' if 動 in _進動 else '出' if 動 in _出動 else None
    if not 主 or not 單 or 向 is None:
        簿.未交.append(('積木·事件量加總', f'做動作的人／物／動詞方向讀不出（主 {主}、物 {單}、動 {動}）'))
        return False
    實, 物 = (簿.人號(主), 簿.物號(單))
    部們, 值 = ([], F(0))
    for i, (n, k) in enumerate(記['事']):
        t = i + 1
        if k is None:
            g = _名量(簿, n)
            值 += F(n)
        else:
            g = _名量(簿)
            _率事實(簿, f'E{t}a', t, g, _名量(簿, k, 'n'), 物, n)
            值 += F(n) * F(k)
        甲乙 = ('外', 實) if 向 == '入' else (實, '外')
        簿.事實.append(('移轉', f'E{t}', t, 甲乙[0], 甲乙[1], 物, g))
        簿.附表[f'E{t}'] = f'(源 {線名} 事件量加總·{動} _)'
        部們.append(g)
    if not 部們 or 值 != 答:
        簿.未交.append(('積木·事件量加總', 'Σ 每筆動作量 核不過'))
        return False
    簿.問 = ' + '.join(部們)
    return True

def _積_倒推(簿, 記, 答):
    物 = 簿.物號(記['目'])
    實 = 簿.人號('*')
    名們, 帳差 = ([], F(0))
    for i, (種, x, 基) in enumerate(記['事']):
        t = i + 1
        if 基 is None:
            e, v = (_名量(簿, x, 'e'), F(x))
        else:
            e = _名量(簿, None, 'e')
            簿.事實.append(('比較', f'E{t}a', t, e, 名們[基][0], 物, '倍', F(x)))
            v = F(x) * 名們[基][1]
        名們.append((e, v))
        甲乙 = (實, '外') if 種 == '出' else ('外', 實)
        簿.事實.append(('移轉', f'E{t}', t, 甲乙[0], 甲乙[1], 物, e))
        帳差 += v if 種 == '出' else -v
    tN = len(名們)
    末 = 記['末']
    if not 末 or not 名們:
        簿.未交.append(('積木·倒推', '沒有末量或事件'))
        return False
    if 末[0] == '量':
        簿.事實.append(('比較', f'E{tN}z', tN, f'{實}.{物}@t{tN}', _名量(簿, 末[1], 'm'), 物, '倍', F(1)))
        末值 = F(末[1])
    else:
        _, k, z, Z = 末
        別 = 簿.人號(Z)
        簿.事實.append(('量', 'E0.0', 0, 別, 物, F(z)))
        簿.事實.append(('比較', f'E{tN}z', tN, f'{實}.{物}@t{tN}', f'{別}.{物}@t0', 物, '倍', F(k)))
        末值 = F(k) * F(z)
    if 末值 + 帳差 != 答:
        簿.未交.append(('積木·倒推', '末＋出－入 核不過'))
        return False
    簿.問 = f'{實}.{物}@t0'
    return True

def _積_相對速率(簿, 記, 答):
    長, 時 = (簿.物號(記['長']), 簿.物號(記['時']))
    r1, r2 = (F(記['r'][0]), F(記['r'][1]))
    換 = F(記['換'])
    if 記['型'] == '背':
        Tq = _名量(簿, 記['T問'], 'T')
        if 換 == 1:
            T = Tq
        else:
            T = _名量(簿, None, 'T')
            _率事實(簿, 'R0', 0, T, Tq, 時, 換)
        d1, d2 = (_名量(簿, None, 'd'), _名量(簿, None, 'd'))
        _率事實(簿, 'R1', 0, d1, T, 長, r1)
        _率事實(簿, 'R2', 0, d2, T, 長, r2)
        簿.問 = _加總或單(簿, 'S1', 0, [d1, d2])
        值 = (r1 + r2) * F(記['T問']) * 換
    else:
        D = _名量(簿, 記['D'], 'D')
        T = _名量(簿, None, 'T')
        快, 慢 = (r1, r2) if r1 >= r2 else (r2, r1)
        d1, d2 = (_名量(簿, None, 'd'), _名量(簿, None, 'd'))
        _率事實(簿, 'R1', 0, d1, T, 長, 快)
        _率事實(簿, 'R2', 0, d2, T, 長, 慢)
        if 記['型'] == '向':
            簿.事實.append(('加總', 'S1', 0, D, [d1, d2]))
            合 = 快 + 慢
        else:
            簿.事實.append(('加總', 'S1', 0, d1, [d2, D]))
            合 = 快 - 慢
        if 換 == 1:
            簿.問 = T
        else:
            Tq = _名量(簿, None, 'T')
            _率事實(簿, 'R0', 0, Tq, T, 時, 換)
            簿.問 = Tq
        if 合 <= 0:
            簿.未交.append(('積木·相對速率', '速差 0（同向同速）追不上，沒有答'))
            return False
        值 = F(記['D']) / 合 * 換
    if 值 != 答:
        簿.未交.append(('積木·相對速率', '距÷相對速率 核不過'))
        return False
    return True

def _積_流水平分(簿, 記, 答):
    實, 物 = (簿.人號('*'), 簿.物號('item'))
    帳, t = (None, 0)
    for 種, 值, 積 in 記:
        if 種 == '起':
            v = _量或率(簿, 0, 值, 積, 物)
            if isinstance(v, F):
                簿.事實.append(('量', 'E0.0', 0, 實, 物, v))
            else:
                簿.事實.append(('比較', 'E0.0', 0, f'{實}.{物}@t0', v, 物, '倍', F(1)))
            帳 = F(值)
        elif 種 in ('入', '出'):
            if 帳 is None:
                簿.未交.append(('積木·流水', '第一筆不是起量'))
                return False
            t += 1
            v = _量或率(簿, t, 值, 積, 物)
            甲乙 = (實, '外') if 種 == '出' else ('外', 實)
            簿.事實.append(('移轉', f'E{t}.1', t, 甲乙[0], 甲乙[1], 物, v))
            帳 = 帳 - F(值) if 種 == '出' else 帳 + F(值)
        elif 種 == '平分':
            M = F(值)
            if 帳 is None or 帳 / M != 答:
                簿.未交.append(('積木·流水', '帳÷份數 核不過'))
                return False
            每 = 簿.新量名('每')
            簿.量名[每] = None
            簿.事實.append(('比較', f'S{t}', t, f'{實}.{物}@t{t}', 每, 物, '倍', M))
            簿.問 = 每
            return True
    簿.未交.append(('積木·流水', '沒有平分那步'))
    return False

def _積_比例分配(簿, 記, 答):
    名, 份, N, 誰, 問 = (記['名'], [F(x) for x in 記['份']], F(記['N']), 記['誰'], 記['問'])
    物 = 簿.物號('item')
    k = 簿.新量名('k')
    簿.量名[k] = None
    格 = []
    for i, (人, a) in enumerate(zip(名, 份)):
        實 = 簿.人號(人)
        格.append(f'{實}.{物}@t0')
        簿.事實.append(('比較', f'C{i + 1}', 0, 格[-1], k, 物, '倍', a))
    全 = f"{簿.人號('*')}.{物}@t0"
    if 誰 is None or 問[0] == '合':
        簿.事實.append(('加總', 'S1', 0, 全, list(格)))
    if 誰 is None:
        簿.事實.append(('量', 'E0.0', 0, 簿.人號('*'), 物, N))
        單 = N / sum(份)
    else:
        簿.事實.append(('量', 'E0.0', 0, 簿.人號(名[誰]), 物, N))
        單 = N / 份[誰]
    if 問[0] == '差':
        i, j = (問[1], 問[2])
        值 = (份[i] - 份[j]) * 單
        簿.問 = f'{格[i]} - {格[j]}'
    elif 問[0] == '單':
        值 = 份[問[1]] * 單
        簿.問 = 格[問[1]]
    else:
        值 = sum(份) * 單
        簿.問 = 全
    if 值 != 答:
        簿.未交.append(('積木·比例分配', '份×一份 核不過'))
        return False
    return True

def _取分事實(簿, ID, t, 甲, 乙, 物, r):
    if _短詞():
        簿.事實.append(('取分', ID, t, 甲, 乙, 物, F(r)))
        return
    主 = 甲 if 甲 != '外' else 乙
    g = 簿.新量名()
    簿.量名[g] = None
    簿.事實.append(('比較', f'{ID}a', t, g, f'{主}.{物}@t{t - 1}', 物, '倍', F(r)))
    簿.事實.append(('移轉', ID, t, 甲, 乙, 物, g))

def _積_百分鏈(簿, 記, 答):
    實, 物 = ('價格', 簿.物號('dollar'))
    簿.人['價格'] = '價格'
    v = F(記['P'])
    簿.事實.append(('量', 'E0.0', 0, 實, 物, v))
    t = 0
    for 種, x in 記['操']:
        t += 1
        x = F(x)
        if 種 == '減':
            _取分事實(簿, f'E{t}', t, 實, '外', 物, x / 100)
            v = v * (100 - x) / 100
        elif 種 == '增':
            _取分事實(簿, f'E{t}', t, '外', 實, 物, x / 100)
            v = v * (100 + x) / 100
        elif 種 == '費':
            簿.事實.append(('移轉', f'E{t}', t, '外', 實, 物, x))
            v += x
        else:
            簿.事實.append(('移轉', f'E{t}', t, 實, '外', 物, x))
            v -= x
    if v != 答:
        簿.未交.append(('積木·百分鏈', '照文序算 核不過'))
        return False
    簿.問 = f'{實}.{物}@t{t}'
    return True

def _積_價目(簿, 記, 答):
    物 = 簿.物號('dollar')
    部們, 合 = ([], F(0))
    for n, _x, p in 記['項']:
        g = _名量(簿)
        _率事實(簿, f'R{len(簿.事實) + 1}', 0, g, _名量(簿, n, 'n'), 物, p)
        部們.append(g)
        合 += F(n) * F(p)
    if not 部們:
        簿.未交.append(('積木·價目', '沒有項'))
        return False
    s = _加總或單(簿, 'S1', 0, 部們)
    if 記.get('付') is None:
        值 = 合
        簿.問 = s
    else:
        實 = 簿.人號('*')
        簿.事實.append(('量', 'E0.0', 0, 實, 物, F(記['付'])))
        簿.事實.append(('移轉', 'E1.1', 1, 實, '外', 物, s))
        值 = F(記['付']) - 合
        簿.問 = f'{實}.{物}@t1'
    if 值 != 答:
        簿.未交.append(('積木·價目', 'Σ 件數×單價 核不過'))
        return False
    return True

def _積_速率求總(簿, 記, 答):
    長, 時 = (簿.物號(記['長']), 簿.物號(記['時']))
    部們, 值 = ([], F(0))
    for r, n, 換 in 記['段']:
        T = _名量(簿, n, 'T')
        if F(換) != 1:
            T2 = _名量(簿, None, 'T')
            _率事實(簿, f'R{len(簿.事實) + 1}', 0, T2, T, 時, 換)
            T = T2
        d = _名量(簿, None, 'd')
        _率事實(簿, f'R{len(簿.事實) + 1}', 0, d, T, 長, r)
        部們.append(d)
        值 += F(r) * F(n) * F(換)
    if not 部們 or 值 != 答:
        簿.未交.append(('積木·速率', 'Σ 速率×時間 核不過'))
        return False
    簿.問 = _加總或單(簿, 'S1', 0, 部們)
    return True

def _積_二元一次(簿, 記, 答):
    if len(記['問']) not in (1, 2):
        簿.未交.append(('積木·二元一次', '問句沒問到兩種裡的任何一種'))
        return False
    實 = 簿.人號('*')
    格 = [f'{實}.{簿.物號(w)}@t0' for w in 記['名']]
    屬 = 簿.物號(記['屬'])
    N, T = (_名量(簿, 記['N'], 'N'), _名量(簿, 記['T'], 'T'))
    簿.事實.append(('加總', 'S1', 0, N, list(格)))
    部們 = []
    for i, (c, a) in enumerate(zip(格, 記['每'])):
        g = _名量(簿)
        _率事實(簿, f'R{i + 1}', 0, g, c, 屬, a)
        部們.append(g)
    簿.事實.append(('加總', 'S2', 0, T, 部們))
    簿.問 = 格[記['問'][0]] if len(記['問']) == 1 else [格[i] for i in 記['問']]
    return True

def _積_計畫實際(簿, 記, 答):
    物 = 簿.物號(記['單'])
    if 記.get('問') == '合':
        實們, 值 = ([], F(0))
        for i, m in enumerate(記['段們']):
            P = _名量(簿, F(m['N']), '計')
            種, x = m['實']
            if 種 == '量':
                A = _名量(簿, F(x), '實')
                值 += F(x)
            else:
                A = _名量(簿, None, '實')
                簿.事實.append(('比較', f'C{i + 1}', 0, A, P, 物, 種, F(x)))
                值 += F(m['N']) + F(x) if 種 == '差' else F(m['N']) * F(x)
            實們.append(A)
        g = _名量(簿, None, 'g')
        簿.事實.append(('加總', 'G1', 0, g, 實們))
        簿.問 = g
        if 值 != 答:
            簿.未交.append(('積木·計畫實際', '兩段合計 核不過'))
            return False
        return True
    if 記.get('問') == '計每':
        P, A, d = (_名量(簿, None, '計'), _名量(簿, F(記['實'][1]), '實'), _名量(簿, None, 'd'))
        簿.事實.append(('比較', 'C1', 0, A, P, 物, '差', F(記['差'])))
        簿.事實.append(('比較', 'C2', 0, P, d, 物, '倍', F(記['期'])))
        簿.問 = d
        if (F(記['實'][1]) - F(記['差'])) / F(記['期']) != 答:
            簿.未交.append(('積木·計畫實際', '每期計畫 核不過'))
            return False
        return True
    if 記.get('問') == '計':
        P, A = (_名量(簿, None, '計'), _名量(簿, F(記['實'][1]), '實'))
        簿.事實.append(('比較', 'C1', 0, A, P, 物, '差', F(記['差'])))
        簿.問 = P
        if F(記['實'][1]) - F(記['差']) != 答:
            簿.未交.append(('積木·計畫實際', '計畫反推 核不過'))
            return False
        return True

    def 組量(v, 組, 前, ID):
        if not 組:
            return _名量(簿, v, 前)
        種g, 部 = 組
        if 種g == '積':
            總 = _名量(簿, None, 前)
            _率事實(簿, ID, 0, 總, _名量(簿, 部[0], 'n'), 物, 部[1])
            return 總
        return _加總或單(簿, ID, 0, [組量(None, x, 'p', f'{ID}{i}') if isinstance(x, tuple) else _名量(簿, x, 'p') for i, x in enumerate(部)])
    P = 組量(記['N'], 記.get('計組'), '計', 'P0')
    種, x = 記['實']
    if 種 == '量':
        A = 組量(x, 記.get('實組'), '實', 'A0')
        值A = F(x)
    else:
        A = _名量(簿, None, '實')
        簿.事實.append(('比較', 'C1', 0, A, P, 物, 種, F(x)))
        值A = F(記['N']) + F(x) if 種 == '差' else F(記['N']) * F(x)
    if 記['問'] == '實':
        值, 簿.問 = (值A, A)
    else:
        值 = abs(值A - F(記['N']))
        簿.問 = f'{A} - {P}' if 值A >= F(記['N']) else f'{P} - {A}'
    if 值 != 答:
        簿.未交.append(('積木·計畫實際', '實際／差 核不過'))
        return False
    return True

def _積_進出水(簿, 記, 答):
    實, 物 = (簿.人號('*'), 簿.物號(記['u']))
    簿.事實.append(('量', 'E0.0', 0, 實, 物, F(記['V'])))
    T = _名量(簿, 記.get('時') if 記['型'] == '末' else None, 'T')
    t, 淨 = (0, F(0))
    for r, 向 in sorted(記['流'], key=lambda x: x[1] != '入'):
        t += 1
        d = _名量(簿, None, 'd')
        _率事實(簿, f'E{t}a', t, d, T, 物, r)
        簿.事實.append(('移轉', f'E{t}', t, *(('外', 實) if 向 == '入' else (實, '外')), 物, d))
        淨 += F(r) if 向 == '入' else -F(r)
    if 記['型'] == '末':
        值 = F(記['V']) + 淨 * F(記['時'])
        簿.問 = f'{實}.{物}@t{t}'
    else:
        if 淨 >= 0:
            簿.未交.append(('積木·進出水', '淨流不是流出，流不空'))
            return False
        簿.事實.append(('比較', f'E{t}z', t, f'{實}.{物}@t{t}', _名量(簿, 0, 'z'), 物, '倍', F(1)))
        值 = F(記['V']) / -淨 * F(記['換'])
        if F(記['換']) == 1:
            簿.問 = T
        else:
            Tq = _名量(簿, None, 'T')
            _率事實(簿, 'R0', 0, Tq, T, 簿.物號(記['t']), 記['換'])
            簿.問 = Tq
    if 值 != 答:
        簿.未交.append(('積木·進出水', '起始＋淨率×時長 核不過'))
        return False
    return True

def _積_缺詞(原因):

    def 翻(簿, 記, 答):
        簿.未交.append(('積木·缺詞', 原因))
        return False
    return 翻
_積木表 = {'計畫（不進帳，只當基準）→比較（實際＝計畫 ± 差／倍）': _積_計畫實際, '進出水（淨率＝進－出）': _積_進出水, '二元一次（雞兔同籠：全當一種再補差）': _積_二元一次, '二元一次（兩種單價：全當一種再補差）': _積_二元一次, '週期們→最小公倍數（列倍數找第一個共同的）→讀回驗算': _積_缺詞('核心 v3 沒有整除／公倍數（最小的 n 使每個週期都整除 n），要先加詞才翻'), '價目清單（件數×單價）→合計': _積_價目, '價目清單（件數×單價）→找零（付的錢－合計）': _積_價目, '率乘·求總（距離＝速率×時間）': _積_速率求總, '率乘·求總（距離＝速率×時間）→分段合計': _積_速率求總, '百分鏈（照文序：×(1±p)、＋費、－券）': _積_百分鏈, '流水帳（起／入／出）→平分': _積_流水平分, '比例分配（一份＝全體÷總份數）': _積_比例分配, '乘法鏈（件數×每件量，可串接）': _積_乘法鏈, '乘法鏈（件數×每件量）→扣除（移出）': _積_鏈扣, '所求＝動作量（不是持有量）→事件量加總（每件量 × 件數＋另外一筆）': _積_事件量加總, '時序帳倒推（起＝末＋出－入）→倍事（k × 前一筆）': _積_倒推, '相對速率（相向相加、同向相減）': _積_相對速率}

def 翻成交換格式(題, 內部=None, 答=None):
    import 思考迴圈 as T模
    if not 開():
        return None
    內 = 內部 if 內部 is not None else T模.末內部
    簿 = _簿(T模)
    if 內.get('題') != 題:
        簿.未交.append(('—', '末內部不是這一題（要緊接 想() 之後呼叫）'))
        return _包(簿, None)
    b, T = (內.get('b'), 內.get('T'))
    if b is None or T is None:
        x = 內.get('積木') or {}
        名們 = '→'.join(x.get('工具') or [])
        翻積 = _積木表.get(名們)
        if 翻積 and x.get('記') is not None:
            try:
                答值 = F(答) if 答 is not None else F(x['答'])
            except (ValueError, TypeError):
                if 翻積 is not _積_二元一次:
                    簿.未交.append((f'積木·{名們}', f"答不是一個數（{str(答 if 答 is not None else x['答'])[:30]}），問兩樣的這一版不翻"))
                    return _包(簿, None)
                答值 = None
            if 翻積(簿, x['記'], 答值):
                return _包(簿, 簿)
            return _包(簿, None if not 簿.事實 else 簿)
        簿.未交.append((f"積木·{名們 or '?'}", '這個積木還沒交事實紀錄（工具先不改，合併時再改讀事實表）'))
        return _包(簿, None)
    鏈 = list(getattr(T, '鏈', []))
    if not 鏈:
        簿.未交.append(('—', '沒有推理鏈（目標格題目已給或衍生路沒記）'))
        return _包(簿, b)
    時序們 = [s for s in 鏈 if s['工具'] == '時序帳（剩）']
    if 時序們 and len(鏈) > 1:
        簿.未交.append(('時序帳＋工具', '時序帳和其他工具混用，這一版不翻'))
        return _包(簿, b)
    末格 = None
    for i, s in enumerate(鏈):
        末格 = _時序(簿, b, s.get('時序')) if s['工具'] == '時序帳（剩）' else _步(簿, b, s)
        if 末格 is None:
            return _包(簿, b)
        if 簿.問式 and i != len(鏈) - 1:
            簿.未交.append(('問', '進位／捨去的份數還要再往下算，這一版不翻'))
            return _包(簿, b)
    if 簿.問式:
        末格 = 簿.問式
    if 答 is not None and F(鏈[-1]['值']) != F(答):
        簿.未交.append(('問', '最後一步的值不是答案（答案由別的路算），這一版不翻'))
        return _包(簿, b)
    簿.問 = 末格
    return _包(簿, b)

def _包(簿, b):
    if b is not None:
        行們, 表 = 簿.輸出(b)
    else:
        行們, 表 = ([], '')
    return {'行們': 行們, '附表': 簿.附表, '表': 表, '宣告': 宣告, '未交': 簿.未交, '長寫': 簿.長寫, '問': 簿.問}

def 從交換格式讀(行們):
    raise NotImplementedError('從交換格式讀：第 3 步實作')

def 記帳(題號, 題, 翻):
    import 翻不出帳 as 帳
    已有 = {(d.get('線'), d.get('原句'), d.get('缺') or d.get('形狀')) for d in 帳.讀帳()}
    for 種, 因 in 翻['未交']:
        缺 = f'{種}：{因}'
        if (線名, 題, 缺) not in 已有:
            帳.記(線名, 題號, 題, '\n'.join(翻['行們']) or '(無)', 缺種='事實種', 缺=缺)
            已有.add((線名, 題, 缺))
    for 形, 註 in 翻['長寫']:
        if (線名, 題, 形) not in 已有:
            帳.記長寫(線名, 題號, 題, '\n'.join(翻['行們']), 形狀=形, 註=註)
            已有.add((線名, 題, 形))

def 驗收一題(題, 題號='', 寫帳=False):
    import 思考迴圈 as T模
    import 因果模擬
    r = T模.想(題, 讀回=T模.讀回_英文讀解)
    if r.get('答') is None:
        return ('迴圈沒答', None, None, None)
    try:
        翻 = 翻成交換格式(題, 答=r['答'])
    except Exception as e:
        翻 = {'未交': [('翻譯例外', f'{type(e).__name__} {str(e)[:60]}')], '行們': [], '長寫': [], '表': '', '附表': {}}
    if 翻 is None:
        return ('有未交', r['答'], None, {'未交': [('—', '翻譯開關關')], '行們': [], '長寫': []})
    if 寫帳:
        記帳(題號, 題, 翻)
    if 翻['未交']:
        return ('有未交', r['答'], None, 翻)
    try:
        結 = 因果模擬.模擬(翻['表'])
        模答 = 結[0]['值'] if 結 else None
        翻['模判'] = 結[0]['判'] + ('：' + str(結[0].get('拒因') or '')[:80] if 模答 is None else '') if 結 else '沒問'
    except Exception as e:
        模答, 翻['模判'] = (None, f'拒：{type(e).__name__} {str(e)[:80]}')
    if 模答 is None:
        return ('因果模擬拒', r['答'], None, 翻)
    if _短詞():
        舊 = os.environ.get('思考迴圈_翻譯短詞')
        os.environ['思考迴圈_翻譯短詞'] = '0'
        try:
            長 = 翻成交換格式(題, 答=r['答'])
            長結 = 因果模擬.模擬(長['表']) if 長 and (not 長['未交']) else None
            長答 = 長結[0]['值'] if 長結 else None
        except Exception:
            長答 = None
        finally:
            if 舊 is None:
                os.environ.pop('思考迴圈_翻譯短詞', None)
            else:
                os.environ['思考迴圈_翻譯短詞'] = 舊
        翻['長寫答'] = 長答
        if 長答 is None or F(長答) != F(模答):
            翻['模判'] = f'短詞答 {模答}、長寫答 {長答}（兩種寫法分岔）'
            return ('長短分岔', r['答'], 模答, 翻)
    return ('一致' if F(模答) == F(r['答']) else '不一致', r['答'], 模答, 翻)

def 反例檢查():
    import 思考迴圈 as T模
    import 因果模擬
    結 = []
    反例們 = [('相對速率·同向同速（電腦Codex 05:21）', _積_相對速率, {'型': '同', 'D': F(30), 'r': (F(40), F(40)), '換': F(1), '長': 'mile', '時': 'hour'})]
    for 名, 函, 記 in 反例們:
        for 短 in ('1', '0'):
            舊 = os.environ.get('思考迴圈_翻譯短詞')
            os.environ['思考迴圈_翻譯短詞'] = 短
            try:
                簿 = _簿(T模)
                交 = 函(簿, 記, None)
                _, 表 = 簿.輸出(None)
                r = 因果模擬.模擬(表)[0]
                ok = not 交 and bool(簿.未交) and (r.get('判') == '拒')
                結.append((f"{名}｜{('短詞' if 短 == '1' else '長寫')}", ok, f"未交 {簿.未交[:1]}；模擬 {r.get('判')} {r.get('拒因')}"))
            except Exception as e:
                結.append((f"{名}｜{('短詞' if 短 == '1' else '長寫')}", False, f'例外 {type(e).__name__}: {e}'))
            finally:
                if 舊 is None:
                    os.environ.pop('思考迴圈_翻譯短詞', None)
                else:
                    os.environ['思考迴圈_翻譯短詞'] = 舊
    return 結
if __name__ == '__main__':
    import collections
    import json
    參 = sys.argv[1:]
    寫 = '--寫帳' in 參
    參 = [x for x in 參 if x != '--寫帳']
    出檔 = None
    if '--出' in 參:
        i = 參.index('--出')
        出檔 = open(參[i + 1], 'w', encoding='utf-8')
        del 參[i:i + 2]
    統, 類 = (collections.Counter(), collections.Counter())
    for 檔 in 參:
        for l in open(檔, encoding='utf-8'):
            d = json.loads(l)
            號, 題 = (d.get('號') or d.get('題號') or d.get('類'), d.get('題') or d.get('題目'))
            狀, 迴答, 模答, 翻 = 驗收一題(題, 號, 寫帳=寫)
            統[狀] += 1
            if 翻 and 狀 == '有未交':
                for 種, 因 in 翻['未交'][:1]:
                    類[f'{種}｜{因[:30]}'] += 1
            if 出檔:
                出檔.write(json.dumps({'號': 號, '狀': 狀, '迴圈答': str(迴答), '模擬答': str(模答), '模判': (翻 or {}).get('模判'), '未交': (翻 or {}).get('未交'), '行們': (翻 or {}).get('行們'), '表': (翻 or {}).get('表')}, ensure_ascii=False) + '\n')
    print(json.dumps(dict(統), ensure_ascii=False))
    for k, v in 類.most_common(12):
        print(v, k)
    for 名, ok, 說 in 反例檢查():
        print(f"反例 {('過' if ok else '不過')}｜{名}｜{說}")

def _不可數(名) -> bool:
    try:
        from 常識 import 常識預設 as D
        return D.名詞屬性(名).get('可數') is False
    except Exception:
        return False
