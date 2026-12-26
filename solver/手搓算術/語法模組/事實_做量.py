# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from functools import lru_cache
from 事實表句型 import 時刻分
from 事實種類 import 一種, 分不清, 性質, 拿, 攤, 登記, 題目沒說
from 基本.查 import 用處的字
_同字 = {**dict.fromkeys(('morning', 'afternoon', 'evening', 'night'), 'day'), 'h': 'hour'}
_趟的 = ('做量', '做率', '做流', '比做量')
_比哪種 = {'far': '長', 'distance': '長', 'long': '時', 'time': '時', 'fast': '速', 'speed': '速'}

@lru_cache(None)
def _換成(w):
    import 單位換算
    w = _同字.get(w, 單位換算.數後單位(w)).replace('metre', 'meter')
    if (倍 := 單位換算.倍(w, 'month')):
        return ('時', 倍 * _一月, '')
    for 種, 底, 制 in (('時', 'minute', ''), ('長', 'meter', '公制'), ('長', 'foot', '英制')):
        if (倍 := 單位換算.倍(w, 底)):
            return (種, 倍, 制)
    return None
_一月 = 43200

def _兩把尺(事們) -> bool:
    們 = {_單位(x)[1] % _一月 == 0 for f in 事們 if f[0] in ('做量', '做率') for x in f[5:7] if not re.search('\\d', x) and _單位(x)[0] == '時'}
    return len(們) > 1

def _一天():
    return _換成('day')[1]

def _也說了那裡有(f, 看) -> bool:
    import 螺旋語 as 語
    下 = int(f[1][1:].split('.')[0]) + 1
    return any((g[0] == '量' and g[1].split('.')[0] == f'S{下}' and (str(g[5]) == str(f[6])) for g in 看.帳.事實)) and any((d['號'] == str(下) and f[4].split('·')[0] in d['原句'].split() for d in 語.取欄(看.帳.行們, '拆')))

def _單位(字):
    w = 字.lower().rstrip('.').removesuffix('·together')
    for x in (w, w[:-1] if w.endswith('s') else w):
        if (有 := _換成(x)):
            return 有[:2]
    頭, of, 裡 = w.partition('·of·')
    if of:
        種 = _單位(頭)[0]
        return ((頭 if 種 in ('長', '時') else 種) + of + 裡, F(1))
    import 詞形通用
    return (next((l for 性, l, _ in 詞形通用.讀法們(w) if 性 == 'n'), w[:-1] if re.search('[^s]s$', w) else w), F(1))

class 趟:

    def __init__(self, 號, 主, 類):
        self.號, self.主, self.類, self.量, self.速, self.同長, self.加, self.差, self.流, self.地, self.動, self.每時, self.比, self.花, self.週幾, self.週數, self.每個 = (號, 主, 類, {}, None, None, [], None, None, set(), set(), None, None, False, None, None, None)
        self.共 = {}
        self.哪幾筆 = set()
        self.合組 = None

    def 有(self, 種):
        return 種 in self.量 or (種 == self.同長 and 種 == '長')

def _英制公制(字, 事們) -> str:

    def 制(w):
        w = w.lower().rstrip('.')
        return next((有[2] for x in (w, w[:-1]) if (有 := _換成(x))), None) or None
    有 = {x for f in 事們 if f[0] in ('做量', '做率') for x in ({'英制'} if f[5].lower() == 'mph' else {制(f[5])}) if x}
    問 = '英制' if 字.lower() == 'mph' else 制(字)
    return '英里和公里怎麼換，題目沒說' if 問 and 有 and (有 != {問}) else ''

def _是一趟(字) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('travel.n.01', 'journey.n.01') for s in wn.synsets(字.split()[-1].lower(), 'n')[:3] for p in s.hypernym_paths() for h in p)) or _是運動(字.split()[-1].lower())

@lru_cache(None)
def 變快慢(原形: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('decelerate.v.01', 'accelerate.v.01') for s in wn.synsets(原形, 'v')[:2] for p in s.hypernym_paths() for h in p))

@lru_cache(None)
def 會變快慢(原形: str) -> bool:
    from 詞網帳 import wn
    return 變快慢(原形) or any((h.name() in ('help.v.01', 'join.v.01', 'cooperate.v.01') for s in wn.synsets(原形, 'v')[:1] for p in s.hypernym_paths() for h in p))

def _省掉of(全, 短) -> bool:
    頭, 有, _ = str(全).partition('·of·')
    return bool(有) and '·of·' not in str(短) and (_單位(頭)[0] == 短)

def _值(v):
    return v if v == 'x' or re.fullmatch('k\\d+', str(v)) else F(str(v))

def _每幾(f):
    import 數
    幾 = lambda 字: F(str(數.吃數(字)[0].值)) if 字 else F(1)
    return 幾(性質(f).get('每幾')) / 幾(性質(f).get('幾次'))

def _同動作(甲, 乙) -> bool:
    import 詞形
    from 時間速度讀者 import _表
    全甲, 全乙 = ({y for w in x for y in (詞形.動詞原形(w) or w, w)} for x in (甲, 乙))
    甲, 乙 = ({詞形.動詞原形(w) or w for w in x} for x in (甲, 乙))
    通 = {*_表['同一個動作都算'], *_表['持續'], *_表['開始'], 'distance', 'speed'}
    return not 甲 or not 乙 or bool(全甲 & 全乙) or (甲 <= 通) or (乙 <= 通)

def _怎麼做都算(w: str) -> bool:
    from 時間速度讀者 import _表
    from 詞網帳 import wn
    return w in _表['同一個動作都算'] or not wn.synsets(w, 'v')

def _是運動(w: str) -> bool:
    from 詞網帳 import wn
    身 = {'walk.v.01', 'run.v.01', 'swim.v.01', 'bicycle.v.01', 'hike.v.01', 'row.v.01', 'skate.v.01', 'ski.v.01', 'dance.v.02', 'trot.v.01', 'climb.v.01'}
    return any((h.name() in 身 for s in wn.synsets(w, 'v')[:4] for 路 in s.hypernym_paths() for h in 路))

def _在上班(快, 甲, 乙) -> bool:
    import 詞形
    from 時間速度讀者 import _表
    甲, 乙 = ({詞形.動詞原形(w) or w for w in x} for x in (甲, 乙))
    return bool(快) and 快[0] == '長' and any((工 and 工 <= {*_表['在做工']} and any(map(_是運動, 動)) for 工, 動 in ((甲, 乙), (乙, 甲))))

def _同一件(甲, 乙) -> bool:
    import 詞形
    原 = lambda x: {詞形.動詞原形(w) or w for w in x}
    return bool(原(甲) & 原(乙)) or 原(乙) <= {'spend', '花'}

def 配趟(事們, 角色) -> list:
    if _兩把尺(事們):
        raise 分不清('月、年和天、週一起算，一個月幾天沒說')
    趟們 = []

    def 開(主, 類):
        趟們.append(趟(len(趟們) + 1, 主, 類))
        return 趟們[-1]
    組們 = []
    for f in 事們:
        if f[0] == '比做量':
            組們.append(((f[1], f[3], f[4]), [(f, ['比'])], {'比'}))
        elif f[0] in _趟的:
            角, 鍵 = (角色(f).split('·'), (f[1].split('.')[0], f[3], f[4]))
            種 = '流' if f[0] == '做流' else '速' if f[0] == '做率' else _單位(f[5])[0]
            末 = 組們[-1] if 組們 and 組們[-1][0] == 鍵 else None
            地們 = [{x for x in r if x[:1] == '地'} for r in (角, 末[1][-1][1])] if 末 and 種 in 末[2] else [0, 0]
            if not 末 or (all(地們) and 地們[0] != 地們[1]) or '另次' in 角 or ('加上' not in 角 and '接著' in 角 and ('接著' not in 末[1][-1][1] or 種 in 末[2])):
                末 = (鍵, [], set())
                組們.append(末)
            末[1].append((f, 角))
            末[2].add(種)
    for i, (鍵, 組, _) in enumerate(組們):
        if i and 組[0][1][0] == '連停' and (組們[i - 1][0][0] == 鍵[0]) and (組們[i - 1][1][0][1][0] == '其中停'):
            組們[i - 1:i + 1] = (組們[i], 組們[i - 1])
    晚 = []
    含停 = {}
    for (句, 主, 動), 組, _ in 組們:
        if 組[0][0][0] == '比做量':
            if _比誰那趟(趟們, 組[0][0]):
                _比一趟(趟們, 組[0][0], 開)
            else:
                晚.append(組[0][0])
            continue
        類 = next((r[0] for f, r in 組 if f[0] != '做流'), '做')
        if 類.startswith('鐘點'):
            for f, r in 組:
                if r[0].startswith('鐘點'):
                    字, v = (f[5].lower().replace('.', ''), None if f[5].lower() in ('noon', 'midnight') else _值(f[6]))
                    分 = 時刻分(字) if v is None else (v % 12 + (12 if 字.startswith('p') else 0)) * 60
                    開(主, '起' if r[0].endswith('起') else '止').量['鐘'] = 分
            組 = [(f, r) for f, r in 組 if not r[0].startswith('鐘點')]
            if not 組:
                continue
            類 = 組[0][1][0]
        新 = {}
        速 = 流 = 每時 = 週幾 = 週數 = 每個 = None
        別速 = []
        for f, r in 組:
            if f[0] == '做量':
                種, 倍 = _單位(f[5])
                新[種] = 新.get(種, 0) + _值(f[6]) * 倍
                週數 = _值(f[6]) if re.fullmatch('(?i)weeks?', f[5]) else 週數
            elif f[0] == '做率':
                (種, a), (底種, b) = (_單位('mile'), _單位('hour')) if f[5].lower() == 'mph' else (_單位(f[5]), _單位(f[6]))
                if f[5].lower() == 'days' and f[6].lower() == 'week':
                    週幾 = _值(f[7])
                    continue
                每 = _每幾(f)
                每時 = b if 每 == 1 else None
                前速, 速 = (速, ('工時' if 種 == '時' else 種, _值(f[7]) * a / b / 每))
                if 前速 and 前速[0] == 速[0]:
                    速 = (速[0], 前速[1] + 速[1])
                elif 前速:
                    別速.append((前速, f[1]))
                每個 = next((F(x[2]) for x in f[8:] if isinstance(x, list) and x[:2] == ['性質', '每個']), None)
            else:
                流 = f
        人們 = 主.split('+')
        接著, 回程 = (any(('接著' in r for _, r in 組)), any(('回程' in r for _, r in 組)))
        同人 = [t for t in 趟們 if t.主 in 人們 and t.類 in ('走', '做')]
        if 類.startswith('連停') or any((r[0] == '連停' for _, r in 組)):
            全, 走 = (開(主, '事'), 開(主, '走'))
            if '時' in 新:
                全.量['時'] = 新.pop('時')
            else:
                起, 止 = [t for t in 趟們 if t.類 in ('起', '止')][-2:]
                全.差 = (止, 起)
            走.量.update(新)
            含停[句] = (全, 走)
            continue
        if 類 == '其中停':
            停 = 開(主, '停')
            停.量.update(新)
            if 句 in 含停:
                含停[句][0].加 = [含停[句][1], 停]
            elif len((全們 := [t for t in 趟們[:-1] if '時' in t.量 and t.類 in ('事', '走', '做') and (not t.加)])) == 1 and len(趟們) == 2:
                全 = 全們[0]
                全.加 = [開(全.主, '走'), 停]
            continue
        if 類 == '目的':
            t = 開(主, '目的')
            t.量.update(新)
            t.地 = {x for _, r in 組 for x in r if x[:1] in ('地', '事')}
            continue
        if 類 in ('停', '持續') and (not 速):
            開(主, '停' if 類 == '停' else '事').量.update(新)
            continue
        地 = {x for _, r in 組 for x in r if x[:1] in ('地', '事')}
        短 = any((isinstance(v, F) and v < _一天() for v in [新.get('時'), *(t.量.get('時') for t in 同人 if t.速 is None)]))
        花 = any(('花' in r for _, r in 組))

        def 不能乘(t):
            時 = 新.get('時') if '時' in 新 else t.量.get('時')
            return isinstance(時, F) and 時 < _一天() and ((每時 or t.每時) == _一天()) or _在上班(速 or t.速, t.動, {動.lower()})
        缺 = [t for t in 同人 if not 不能乘(t) and (_同一件 if 花 or t.花 else _同動作)(t.動, {動.lower()}) and (not (短 and '工時' in {(t.速 or [0])[0], (速 or [0])[0]})) and (not (地 and t.地 and (地 != t.地))) and (not set(新) & set(t.量)) and (not (速 and t.速)) and (not (回程 or 接著)) and (速 or t.速 or t.量)]
        if 缺 and len(新) + bool(速) == 1 and (not 流 or (速 and all((not t.流 and (not t.速) and (set(t.量) == {'時'}) for t in 缺)))):
            中 = [next((t for t in reversed(缺) if t.主 == p), None) or 開(p, '走' if 類 == '走' else '做') for p in 人們]
        else:
            中 = [開(p, '走' if 類 == '走' else '做') for p in 人們]
            for t in 中:
                前 = [o for o in 同人 if o.主 == t.主]
                if 回程 and 前:
                    t.同長 = '長'
                    t.量['長'] = f'段{前[-1].號}長'
                elif not 速 and set(新) == {'時'} and 前 and 前[-1].速 and (not 不能乘(前[-1])) and _同動作(前[-1].動, {動.lower()}):
                    t.速 = 前[-1].速
        for t in 中:
            t.哪幾筆 |= {f[1] for f, _ in 組}
            t.量.update(新)
            t.共.update({k: 句 for k in 新} if len(人們) > 1 else {})
            if len(人們) > 1 and any(('合計' in r and (not (類 == '走' and '一起' in r)) for _, r in 組)):
                t.合組 = frozenset(人們)
            t.地 |= 地
            t.花 |= 花
            t.週幾, t.週數 = (週幾 or t.週幾, 週數 or t.週數)
            t.動.add(動.lower())
            t.速, t.每時, t.每個 = (速, 每時, 每個) if 速 else (t.速, t.每時, t.每個)
            t.流 = 流 or t.流
            for 那速, _ in 別速:
                又 = 開(t.主, t.類)
                又.速, 又.每時, 又.動, 又.地, 又.哪幾筆, 又.週幾, 又.週數, 又.量 = (那速, t.每時, {*t.動}, {*t.地}, {*t.哪幾筆}, t.週幾, t.週數, {k: v for k, v in t.量.items() if k == '時'})
    for 全, 走 in 含停.values():
        候 = [t for t in 趟們 if t is not 走 and t.主 == 走.主 and (t.類 in ('走', '做')) and t.速 and ('時' not in t.量)]
        if '時' not in 走.量 and len(候) == 1:
            候[0].量['時'] = f'段{走.號}時'
    while 晚:
        f = next((f for f in 晚 if _比誰那趟(趟們, f)), 晚[0])
        晚.remove(f)
        _比一趟(趟們, f, 開)
    for t in 趟們:
        if t.週幾 and isinstance(t.量.get('時'), F):
            if not t.週數 and t.量['時'] > t.週幾 * _一天():
                raise 分不清('一週只做幾天，這段時間裡做了幾天沒說')
            t.量['時'] = t.週數 * _一天() * t.週幾 if t.週數 else t.量['時']
    return 趟們

def _比誰那趟(趟們, f) -> list:
    _, _, _, _, 動, 乙, 單位 = f[:7]
    乙動 = 性質(f).get('事') or 動
    種 = _比哪種.get(單位.lower()) or ('速' if re.search('(?i)mph|kph|/h|per', 單位) else _單位(單位)[0])
    return [t for t in 趟們 if t.主 == 乙 and t.類 in ('走', '做', '事', '停') and _同動作(t.動, {乙動.lower()}) and (種 in t.量 or (種 == '長' and t.速 and (t.速[0] == '長')) or (種 == '速' and t.速))]

def _比一趟(趟們, f, 開):
    _, 號, _, 甲, 動, 乙, 單位, 型, 值 = f[:9]
    乙動 = 性質(f).get('事') or 動
    倍 = F(1)
    if (種 := _比哪種.get(單位.lower())) is None:
        種, 倍 = ('速', None) if re.search('(?i)mph|kph|/h|per', 單位) else _單位(單位)
    中 = _比誰那趟(趟們, f)
    if len(中) != 1 or '+' in 甲 + 乙:
        raise 分不清(f'{乙動} 了多少' + ('有好幾趟，不知道跟哪一趟比' if len(中) > 1 else '前面沒說') + f'，算不出 {動} 的')
    底 = 中[0]
    t = 開(甲, 底.類 if 底.類 in ('走', '做') else '做')
    t.動 = {動.lower()}
    if 種 == '速':
        t.速 = (底.速[0], f'段{底.號}速比{t.號}')
        倍 = _速倍(單位) if 倍 is None else 倍
        t.每時 = 底.每時
    else:
        t.量[種] = '比'
    t.比 = (種, _名(底, 種), 型, F(值) * (倍 if 型 == '差' else 1))

def _速倍(單位):
    w = 單位.lower()
    if w in ('mph', 'kph'):
        return _單位('mile' if w == 'mph' else 'km')[1] / _單位('hour')[1]
    return _單位(re.split('·per|/', w)[0])[1] / _單位('hour')[1]

def _名(t, 種):
    return f'段{t.號}{種}'

def _哪種(d):
    return d.速[0] if d.速 else next((k for k in d.量 if k != '時'), None)

class _做(一種):
    有人在做 = True

    def 哪個動作(self, 參, 角色):
        return str(參[1]).strip('"')

    def 可寫(self, 文們):
        return {'無', *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 補(self, 空, f, 看):
        字 = 空['原字'].split('@')[0].lower()
        if 空['缺'] == '數':
            值 = 1 if 字 in ('a', 'an', 'each') else F(1, 2) if 字.startswith('half') else F(時刻分(字), 60) if 字 in ('noon', 'midnight') else None
            return (str(值), f'{字}＝{值}') if 值 is not None else None
        if ' and ' in 空['原字']:
            號 = [next((h for h, x in 看.提過.items() if x.字.lower() == w), None) for w in 空['原字'].rpartition('@')[0].lower().split(' and ')]
            return ('+'.join(號), '這句寫的兩個人') if all(號) else (None, f"{空['原字']} 對不到人")
        做的 = list(dict.fromkeys((x for g in reversed(看.帳.事實) if g[0] in _趟的 and g[1].split('.')[0] != f[1].split('.')[0] for x in 看.換(g[3], 看.帳.填).split('+') if x in 看.提過)))
        if 空['代號'] == f[3] and (not 字) and (not 做的) and (not any((x.類 == '人' for x in 看.提過.values()))):
            return ('無', '整題沒說是誰做的，誰做都一樣')
        if 空['代號'] != f[3] or not 做的:
            return None
        if 字 in ('they', 'both'):
            們 = 做的[:2] if 字 == 'both' else 做的
            return ('+'.join(們[::-1]), '前面在做這種事的那幾個') if len(們) > 1 else None
        if 字 in ('he', 'she') and any((看.提過[x].類 == '人' for x in 做的)) or 字 not in ('he', 'she', 'it', ''):
            return None
        if not 字 and len(做的) > 1 and {'x', '-x'} & {str(v) for v in 攤(f[3:])}:
            return (None, '好幾個都在做，問的那句沒說是誰')
        return (做的[0], '前面在做這種事的那個')

    def 變成(self, f, 看):
        return [f]

    def 沒算到(self, f, 要, 看):
        import 文法部件
        動 = 看.原形(f[4].split('·')[0])
        if any((g[1] == f'{f[1]}裡空' for g in getattr(看, '出', None) or ())):
            return None
        if f[0] == '做量' and str(f[5]).startswith('of·'):
            return f"{f[6]} {f[5].replace('·', ' ')} 是什麼的幾分之幾，還沒讀到"
        if f[0] == '做量' and '剩下' not in 看.問法 and (文法部件.動向(動) == '不動') and 文法部件.只是看想(動, f[5].replace('·', ' ')):
            return None
        if f[0] == '做量' and _也說了那裡有(f, 看):
            return None
        import 是誰的
        問剩幾個 = '剩下' in 看.問法 and '·別的' not in str(要)
        if 問剩幾個 and f[0] == '做量' and (f[5].lower() == 'them'):
            return f'{f[4]} 的那些算不算進手上有的，沒說'
        if not 問剩幾個 and 是誰的.弄的是手上的(f, 看) and (看.原形(str(要[4]).split('·')[0]) != 動):
            return None
        if 要[0] == '目標' and 動 == 看.原形(str(要[6])):
            return None
        流 = next((g for g in 看.事們 if g[0] == '做流' and g[3:5] == f[3:5]), None)
        from 基本.共用 import 表 as 登記表
        import 螺旋語 as 語
        if 流 and any(({w.strip('.,').lower() for w in x.rpartition('｜')[2].split()} & {*登記表()['關著的']} for x in 看.帳.行們 if 語.種類(x) == '不懂')):
            return '說了有東西關著，哪一邊沒在流還不會分'
        if 流 and 要[0] == '量' and (要[3] not in (*流[6:8], '外', '那裡')) and (要[4] in 看.提過) and (看.叫(f[3]).lower() in 看.叫(要[4]).lower().split()):
            return f'{看.叫(f[3])} 是不是 {看.叫(要[3])} 裡的，沒說'
        種 = None if f[0] == '做流' else _單位(f[5])[0]
        if 種 in (None, '長', '時') or 看.角色(f).startswith('鐘點') or 要[0] in _趟的 or any((g[0] == '做流' and g[3:5] == f[3:5] for g in 看.事們)):
            return None
        格 = {x for v in 攤(要[3:]) for x in str(v).split('@')[0].split('.')}
        名們 = {_單位(w)[0] for x in 格 if x in 看.提過 for w in 看.提過[x].字.split()}
        return f'{f[4]} 的 {f[5]} 算不算進手上有的，沒說' if {種, _單位(f[5].split('·')[-1])[0]} & 名們 else None

    def 入簿(self, 號, t, 參, 簿):
        if '趟' in 簿.記:
            return
        簿.記['趟'] = 趟們 = 配趟(簿.事們, 簿.角色)
        量 = 簿.簿.量名
        for d in 趟們:
            for 種, v in d.量.items():
                量[_名(d, 種)] = None if isinstance(v, str) else v
                if isinstance(v, str) and v.startswith('段'):
                    簿.寫('比較', None, 0, _名(d, 種), v, '公尺', '差', F(0))
            if d.比:
                種, 底, 型, 值 = d.比
                量.setdefault(底, None)
                量[_名(d, 種)] = None
                簿.寫('比較', None, 0, _名(d, 種), 底, '公尺', 型, 值)
            if d.差:
                量.setdefault(_名(d, '時'), None)
                簿.寫('加總', None, 0, _名(d.差[0], '鐘'), [_名(d.差[1], '鐘'), _名(d, '時')])
            if d.加:
                量.setdefault(_名(d.加[0], '時'), None)
                簿.寫('加總', None, 0, _名(d, '時'), [_名(x, '時') for x in d.加])
            if d.類 not in ('走', '做') or (種 := _哪種(d)) is None:
                continue
            for k in (種, '時'):
                量.setdefault(_名(d, k), None)
            if not (d.比 and d.比[0] == '速'):
                量[_名(d, '速')] = d.速[1] if d.速 and (not d.每個) else None
                if d.速 and d.每個:
                    量[_名(d, '件速')] = d.速[1] / d.每個
                    簿.寫('比較', None, 0, _名(d, '速'), _名(d, '件速'), '公尺', '倍', d.每個)
            簿.寫('比較', None, 0, _名(d, 種), _名(d, '時'), '公尺', '倍', _名(d, '速'))

def _問的是他們(要, 看) -> bool:
    import 螺旋語 as 語
    空 = next((g[3] for g in 看.帳.事實 if g[1] == 要[1]), None)
    return any((d['代號'] == 空 and d['原字'].rpartition('@')[0].lower() in ('they', 'them') for d in 語.取欄(看.帳.行們, '空')))

def _一隻或一群(要, 事們, 看) -> tuple:

    def 多(號, 句號):
        return next((x.多 for n, 們 in 看.帳.提到們 if n == 句號 for x in 們 if x.號 == 號), None)
    句號 = lambda f: int(f[1][1:].split('.')[0])
    if any((f[1] in 看.__dict__.get('乘過幾隻', ()) for f in 事們)):
        return ('1', '')
    問的 = 多(要[3], 句號(要))
    問的 = 問的 if 問的 is not None or not _問的是他們(要, 看) else True
    說們 = [f for f in 事們 if f[0] in ('做量', '做率') and f[3] == 要[3] and _同動作({f[4].lower()}, {要[4].lower()})]
    率們 = [f for f in 說們 if f[0] == '做率']
    if 問的 is None or not 說們 or {多(f[3], 句號(f)) for f in 說們} <= {問的, None}:
        return ('1', '')
    名 = 看.叫(要[3])
    幾們 = [f for f in 事們 if f[0] == '量' and f[4] == 要[3]]
    動過 = any((f[0] == '移轉' and f[5] == 要[3] for f in 事們))
    if 問的 and len(率們) == 1 and all((f in 率們 or _單位(f[5])[0] == '時' for f in 說們)) and (len(幾們) == 1) and (not 動過) and (_值(幾們[0][5]) is not None):
        if (份 := next((f for f in 看.帳.事實 if f[0] == '份' and f[4] == 要[3]), None)):
            return (None, 題目沒說(f'{名} 有幾個是 {看.叫(份[5])}，那幾個做不做，沒說'))
        return (str(幾們[0][5]), '')
    return (None, f"題目說的是{('一個' if 問的 else '好幾個')} {名}，問的是{('好幾個' if 問的 else '一個')}，對不起來")

def _整天都在做(看, 趟, 天數的單位) -> str:
    import 詞形
    from 讀者寫行 import 字表
    尾 = 看.叫(趟.主).lower().split()[-1]
    return f'{看.叫(趟.主)} 一天做幾小時沒說' if 看.提過.get(趟.主) and (not {尾, 詞形.幹(尾)} & {*字表()['整天不停的東西']}) and 趟.每時 and (趟.每時 < _一天() <= 天數的單位) else ''

@lru_cache(None)
def _手上又多(動: str) -> bool:
    import 詞形
    from 讀者寫行 import 字表
    from 詞網帳 import wn
    義 = wn.synsets(詞形.動詞原形(動) or 動, 'v')[:1]
    return any((上.name() in 字表()['得了就在手上的意思'] for 上 in (義[0].hypernyms() if 義 else ())))

def _是得到(動: str) -> bool:
    import 移轉字
    import 詞形
    from 詞網帳 import wn
    義 = wn.synsets(詞形.動詞原形(動) or 動, 'v')[:1]
    return any((移轉字.動詞表().get(w, ('', ''))[1] == '得' for 上 in (義[0].hypernyms() if 義 else ()) for w in 上.lemma_names()))

def _得來的(要, 事們, 看):
    import 詞形
    同字 = lambda 甲, 乙: (詞形.幹(甲.lower()) or 甲.lower()) == (詞形.幹(乙.lower()) or 乙.lower())
    得 = _是得到(要[4].lower())
    原 = lambda 動: 詞形.動詞原形(動.lower()) or 動.lower()
    if 看.同問 or 看.角色(要) not in ('做', '做·合計') or '+' in 要[3]:
        return None
    來 = [f for f in 事們 if 得 and f[0] == '移轉' and (f[4] == 要[3]) and (f[5] in 看.提過) and 同字(看.叫(f[5]), 要[5])]
    if any((f[3] != '外' for f in 來)):
        return None
    做的 = [(f, 率) for f in 事們 if f[0] == '做量' and f[3] == 要[3] and (原(f[4]) == 原(要[4]) or (得 and _是得到(f[4].lower()))) for 率 in 事們 if 率[0] == '率' and 率[7] in 看.提過 and (率[5] in 看.提過) and 同字(看.叫(率[7]), f[5]) and 同字(看.叫(率[5]), 要[5])]
    if len({f[1] for f, _ in 做的}) != len(做的) or (len(做的) > 1 and '合計' not in 看.角色(要)):
        return None
    return ' + '.join([*(f'({f[6]})' for f in 來), *(f'({f[6]}) * ({率[6]})' for f, 率 in 做的)]) or None

def _率的東西不一樣(要, 事們, 看):
    中 = [t for t in 配趟(事們, 看.角色) if t.類 in ('走', '做') and t.主 == 要[3] and _同動作(t.動, {要[4].lower()}) and t.速]
    種 = _單位(要[5].split('·')[0])[0]
    if not 中 or 要[5] in ('speed', 'fast') or any((t.速[0] == 種 or _省掉of(t.速[0], 種) or _省掉of(種, t.速[0]) for t in 中)) or {'長', '時', '工時'} & {種, *(t.速[0] for t in 中)}:
        return None
    率們 = [f for f in 事們 if f[0] == '率' and f[7] in 看.提過 and (f[5] in 看.提過) and (_單位(看.叫(f[7]))[0] == 中[0].速[0]) and (_單位(看.叫(f[5]))[0] == 種)]
    if len(中) != 1 or len(率們) != 1:
        return (None, f'快慢說的是 {中[0].速[0]}，問的是 {要[5]}')
    return (f"{_名(中[0], '速')} * ({_單位(要[6])[1] * _每幾(要)}) * ({率們[0][6]})", '')

def _看幾隻(找):

    def 新找(self, 要, 事們, 看):
        答 = 找(self, 要, 事們, 看)
        if self.名 == '做量' and isinstance(答, tuple) and (算 := _得來的(要, 事們, 看)):
            有 = any((f[0] == '做量' and f[3] == 要[3] and (re.split('[· ]of[· ]', f[5].lower())[0] == 要[5].lower()) for f in 事們))
            if not 有:
                return (算, '')
            if 答[0] is None or '合計' not in 看.角色(要):
                return (None, f'{看.叫(要[3])} 的 {要[5]} 說了一次，又有換得過來的，算不算同一批沒說')
            return (f'({答[0]}) + {算}', '')
        if not isinstance(答, tuple) or 答[0] is None:
            return 答
        if self.名 == '做率' and (錯 := _率的東西不一樣(要, 事們, 看)):
            return 錯
        倍, 因 = _一隻或一群(要, 事們, 看)
        if 倍 in (None, '1'):
            return (None, 因) if 倍 is None else 答
        if self.名 == '做量' and _單位(要[5])[0] == '時':
            return (f'({答[0]}) / ({倍})', 答[1]) if any((g[0] == '做量' for g in 看.同問)) else 答
        return (f'({倍}) * ({答[0]})', 答[1])
    return 新找

@登記
class 做量(_做):
    分單複 = False
    名, 看同問 = ('做量', True)

    def 說多久(self, f) -> bool:
        return _單位(f[5])[0] == '時'

    def 其實是(self, 參, 源, 本句, 前面):
        import 詞形
        if len(參) != 4 or not isinstance(參[1], str) or (not _手上又多(參[1].lower())):
            return None
        物 = next((x for x in 本句 if x.類 != '人' and f'依@{x.位}' in {y[1] for y in 源[6:]} and (x.字.lower() == (詞形.幹(參[2].lower()) or 參[2].lower()))), None)
        if not 物 or not any((f[0] == '量' and f[4] == 物.號 for f in 前面)):
            return None
        文 = [['文', {'主': '去'}.get(y[1].split('@')[0], y[1].split('@')[0]) + '@' + y[1].split('@')[1], y[2]] for y in 源[6:] if y[0] == '文' and y[1].split('@')[0] in ('主', '值')]
        return ('移轉', ['外', 參[0], 物.號, 參[3]], [*源[:4], 參[1], 源[5], *文, ['文', f'物@{物.位}', 參[2]]])

    @staticmethod
    def _那天的(要, 事們, 看) -> tuple:
        日 = 看.哪天(要)
        同 = [f for f in 事們 if f[0] in ('做量', '做率', '做流', '比做量') and set(f[3].split('+')) & set(要[3].split('+')) and _同動作({f[4].lower()}, {要[4].lower()})]
        天們 = {f[1]: _做的那天(f, 看) for f in 同}
        if not 日 or not any(天們.values()):
            return (None, '')
        if not all(天們.values()):
            return (None, f'{看.叫(要[3])} 有一筆沒說是哪一天')
        那 = {號 for 號, d in 天們.items() if d & 日}
        return (那, '' if 那 else f'{看.叫(要[3])} 那一天做了多少，沒說')

    @_看幾隻
    def 找(self, 要, 事們, 看):
        if (出 := _多久滿或空(要, 事們, 看)):
            return 出
        做的人 = {f[3] for f in 事們 if f[0] in ('做量', '做率') and _同動作({f[4].lower()}, {要[4].lower()})}
        if 要[3] == '無' and '無' not in 做的人 and (len(做的人) == 1) and ('+' not in (他 := next(iter(做的人)))):
            要 = [*要[:3], 他, *要[4:]]
            看.同問 = [[*f[:3], 他, *f[4:]] if f[3:4] == ['無'] else f for f in 看.同問]
        import 螺旋語 as 語
        from 基本.查 import 字的用處
        那天, 因 = self._那天的(要, 事們, 看)
        if 因:
            return (None, 因)
        同 = [f for f in 事們 if f[0] in ('做量', '做率', '做流') and f[3] == 要[3] and _同動作({f[4].lower()}, {要[4].lower()})]
        那裡, 因 = 看.那裡的(要, 同)
        if 因:
            return (None, 因)
        那裡 = {f[1] for f in 那裡} if len(那裡) < len(同) else set()
        趟們, 同問, 誰 = (配趟(事們, 看.角色), 看.同問, '、'.join(map(看.叫, 要[3].split('+'))))
        if _兩把尺([*事們, *同問, 要]):
            return (None, '月、年和天、週一起算，一個月幾天沒說')
        種, 倍 = self._問的單位(要[5], 事們)
        if 倍 is None:
            return (None, '題目講了好幾種單位，沒說要用哪一種')
        if 種 == '長' and (因 := _英制公制(要[5], 事們)):
            return (None, 因)
        角 = 看.角色(要).split('·')
        人們 = 要[3].split('+')
        if len(人們) == 1 and (not any((t.主 == 要[3] and t.類 in ('走', '做') for t in 趟們))) and any((t.主 == '無' and t.類 in ('走', '做') for t in 趟們)) and (角[0] in ('走', '做')):
            人們 = ['無']
        合 = '合計' in 角 or len(人們) > 1
        if 角[0].startswith('鐘點'):
            return (None, '問幾點還不會')
        if 角[0] == '停':
            中 = [t for t in 趟們 if t.類 == '停' and (t.主 in 人們 or 要[3] == '無')]
        elif 角[0] in ('還差', '離家後'):
            return self._離家(要, 角, 趟們, 倍, 誰)
        elif 角[0] == '持續' or (角[0] == '做' and 種 == '時' and _是一趟(看.叫(要[3])) and (not any((t.主 in 人們 for t in 趟們)))):
            中 = [t for t in 趟們 if t.類 == '事' and t.主 in 人們]
            if not 中 and (在動 := [t.加[0] for t in 趟們 if t.加 and len(t.加) == 2 and (t.加[1].類 == '停')]) and re.fullmatch('[a-z]+ing time', 看.叫(要[3]).lower()):
                中 = 在動
            他自己走的 = 看.提過.get(要[3]) and 看.提過[要[3]].類 == '人' and ({t.主 for t in 趟們 if t.類 == '走'} == {要[3]})
            if not 中 and 種 == '時' and (他自己走的 or _是一趟(看.叫(要[3]))) and (走 := [t for t in 趟們 if t.類 == '走']) and (len({t.主 for t in 走}) == 1):
                from 概念.一趟 import _是停
                if any((_是停(w, 'v') for w in 看.沒說多少的動作())):
                    return (None, 題目沒說('停了多久，沒說'))
                全程 = [*走, *(t for t in 趟們 if t.類 == '停' and t.主 in (走[0].主, '無'))]
                整趟 = {'全部', '合起來'} & {x for d in 語.取欄(看.帳.行們, '問法') for w in re.findall('[a-z]+', d['原問句'].lower()) for x in 字的用處(w)}
                if (整趟 or any((格 == '主' and re.match('(?i)(?:whole|entire) ', 字) for 格, _, 字 in 看.文們(要)))) and len(全程) == sum((t.類 not in ('起', '止') for t in 趟們)) and all(('時' in t.量 or t.速 for t in 全程)) and (not any((t.加 for t in 趟們))):
                    return ('(' + ' + '.join((_名(t, '時') for t in 全程)) + f') / ({倍})', '')
                if len(走) > 1 or any((t.類 == '停' or (t is not 走[0] and (t.主 == 走[0].主 or t.主 not in 看.提過) and ('時' in t.量)) for t in 趟們)):
                    return (None, '走了好幾段，或中間停過，不知道這一趟從哪裡算到哪裡')
                if any(('來回' in 字的用處(w) for w in 看.叫(要[3]).lower().split())):
                    if any((f[0] == '去回' for f in 看.帳.事實)):
                        return (None, '已經說了來回，問的是不是同一趟還不會看')
                    if not any((re.match('事to_|地', x) for x in 走[0].地)):
                        return (None, 題目沒說('說的是單程還是來回，沒說'))
                    看.各份 = [*getattr(看, '各份', []), f"{_名(走[0], '時')} / ({倍})"]
                    return (f"2 * {_名(走[0], '時')} / ({倍})", '')
                return (f"{_名(走[0], '時')} / ({倍})", '')
            鐘 = [t for t in 趟們 if t.類 in ('起', '止')]
            if not 中 and [t.類 for t in 鐘] == ['起', '止'] and (種 == '時'):
                if len({t.主 for t in 鐘} - {'無'}) > 1:
                    return (None, '出發的和到的不是同一個人')
                return (f"({_名(鐘[1], '鐘')} - {_名(鐘[0], '鐘')}) / ({倍})", '')
        else:
            中 = [t for t in 趟們 if t.類 in ('走', '做') and t.主 in 人們 and (_同一件 if '花' in 角 or t.花 else _同動作)(t.動, {要[4].lower()})]
            中 = [t for t in 中 if not any((t is x for g in 中 for x in g.加 or ()))]
            import 七格
            原 = lambda 們: {看.原形(w) for w in 們}
            問動 = 看.原形(要[4])
            都 = [t for t in 趟們 if t.主 in 人們]
            if 問動 == 'take' and 種 == '時' and ('合計' in 角) and any((t.類 == '停' for t in 都)) and all(('時' in t.量 and (not t.加) for t in 都)):
                return ('(' + ' + '.join((_名(t, '時') for t in 都)) + f') / ({倍})', '')
            if 問動 == 'exercise' and '花' not in 角:
                中 = [t for t in 趟們 if t.類 in ('走', '做') and t.主 in 人們 and any((w == 問動 or _是運動(w) for w in 原(t.動)))]
                合 = 合 or (len(中) > 1 and all((種 in t.量 for t in 中)))
            if 問動 == 'work' and 種 == '時' and any(('work' in 原(t.動) for t in 中)):
                中 = [t for t in 中 if not t.動 or 'work' in 原(t.動)]
            if (正 := [t for t in 中 if 問動 in 原(t.動)]):
                中 = [t for t in 中 if any((t is x for x in 正)) or not t.動 or t.同長 or any((_怎麼做都算(w) and (not _是運動(w)) or 七格._也算(問動, w) for w in 原(t.動)))]
                合 = 合 or (len(中) > 1 and len(正) == len(中) and (種 != '時') and all((種 in t.量 for t in 中)))
            鐘 = [t for t in 趟們 if t.類 in ('起', '止')]
            if not 中 and (not 同問) and (種 == '時') and 要[4].startswith('mov') and ([t.類 for t in 鐘] == ['起', '止']) and all((t.主 in 人們 for t in 鐘)):
                停 = ''.join((f" - {_名(t, '時')}" for t in 趟們 if t.類 == '停' and t.主 in 人們))
                return (f"({_名(鐘[1], '鐘')} - {_名(鐘[0], '鐘')}{停}) / ({倍})", '')
        if any((t.合組 and t.合組 != frozenset(人們) for t in 中)):
            return (None, f'題目只說大家加起來多少，{誰} 自己多少沒說')
        if 種 == '時' and 倍 < _一天() and any((t.速 and t.速[0] == '工時' for t in 中)):
            種 = '工時'
        if (地 := {x for x in 角 if x[:1] in ('地', '事') and (not (那天 and x[1:] in 看.哪天(要)))}):
            中 = [t for t in 中 if 地 <= t.地]
        elif '花' in 角 and len({(*t.地,) for t in 中}) == len(中) and all((t.花 for t in 中)):
            合 = True
        if 種 != '時':
            對 = [t for t in 中 if 種 in t.量 or (t.速 and t.速[0] == 種)]
            中 = [t for t in 中 if any((t is o for o in 對)) or not any((t.哪幾筆 & o.哪幾筆 for o in 對))]
        if 那天:
            中 = [t for t in 中 if t.哪幾筆 & 那天]
        if (出 := _大家一起(中, 人們, 種, 倍, '合計' in 角, 同問, 看, 誰)):
            return 出
        for f in 同問:
            if f[0] == '做率':
                k, a = _單位(f[5])
                中 = [t for t in 中 if t.速 == (k, _值(f[7]) * a / _單位(f[6])[1] / _每幾(f))]
            elif f[0] == '做流':
                continue
            elif f[0] == '做量' and sum((g[0] != '做流' for g in 同問)) == 1 and (len({t.速 or t.號 for t in 中}) == 1) and ('時' in (種, (k := _單位(f[5])[0]))) and (種 != k):
                if k == '時' and (因 := _整天都在做(看, 中[0], _單位(f[5])[1])):
                    return (None, 因)
                有 = [x for x in (中[0].速 and 中[0].速[0], *中[0].量) if x]
                if k not in (*有, '時') and len((同 := {x for x in 有 if _省掉of(x, k)})) == 1:
                    k = 同.pop()
                多, 速 = (_值(f[6]) * _單位(f[5])[1], _名(中[0], '速'))
                if 中[0].週幾 and k == '時':
                    if not re.fullmatch('(?i)(?:day|week)s?', f[5]) or (f[5].lower().startswith('day') and _值(f[6]) > 中[0].週幾):
                        return (None, '一週只做幾天，這段時間裡做了幾天沒說')
                    多 = _值(f[6]) * _一天() * (中[0].週幾 if f[5].lower().startswith('week') else 1)
                另 = k if 種 == '時' else 種
                if not (中[0].速 and 中[0].速[0] == 另 or {另, '時'} <= set(中[0].量)):
                    return (None, f'{誰} 做這件事的快慢沒說')
                return (f'{多} / {速} / ({倍})' if 種 == '時' else f'{速} * ({多 / 倍})', '')
            else:
                return (None, f'問的那句還有「{f[0]}」沒用到')
        if 種 == '時' and 倍 == _單位('week')[1] and any((t.週幾 for t in 中)):
            return (None, '一週只做幾天，問幾週還不會')
        if 那裡:
            中 = [t for t in 中 if t.哪幾筆 & 那裡]
        if 那天:
            if any((t.哪幾筆 & 那天 and (not t.哪幾筆 <= 那天) for t in 中)):
                return (None, '有一趟跨了兩天，那一天多少沒說')
            中, 合 = ([t for t in 中 if t.哪幾筆 & 那天], True)
        if len(人們) > 1 and 種 != '時' and (少 := [p for p in 人們 if p != '無' and (not any((p in t.主.split('+') for t in 中)))]):
            return (None, f"{'、'.join(map(看.叫, 少))} 做了多少，沒接上")
        全 = 中
        中 = [t for t in 中 if 種 in t.量 or (t.速 and 種 in (t.速[0], '時')) or (種 == '時' and t.類 in ('走', '做'))]
        if not 中:
            return (None, f'表上沒有 {誰} 做這件事的 {要[5]}')
        if 種 == '長' and any((t.類 == '走' and (not any((t is x for x in 中))) for t in 全)):
            return (None, f'{誰} 有一趟多遠沒說，不能只加別趟')
        if len(中) > 1 and (not 合) and all((種 in t.量 or (t.速 and t.速[0] == 種 and ('時' in t.量)) for t in 中)) and (len({x.split('.')[0] for t in 中 for x in t.哪幾筆}) == 1):
            合 = True
        if len(中) > 1 and (not 合) and all((種 in t.量 for t in 中)) and (len({看.原形(w) for t in 中 for w in t.動}) == 1) and all((any((格 == '依' and 字.lower() in 用處的字('又一份') for f in 事們 if f[1] in t.哪幾筆 for 格, _, 字 in 看.文們(f))) for t in 中[1:])):
            合 = True
        if len(中) > 1 and (not 合) and (種 == '時') and all((x.endswith('久') for t in 中 for x in t.哪幾筆)):
            合 = True
        if len(中) > 1 and (not 合):
            return (None, f'{誰} 做了 {len(中)} 趟，不知道問哪一趟')
        if len(人們) > 1 and any((種 in t.共 for t in 中)):
            if '合計' in 角 or not all((種 in t.共 for t in 中)):
                return (None, f'{要[5]} 是每個人的還是大家加起來的，沒說')
            中 = list({t.共[種]: t for t in 中}.values())
        return ('(' + ' + '.join((_名(t, 種) for t in 中)) + f') / ({倍})', '')

    @staticmethod
    def _問的單位(字, 事們):
        if 字.lower() not in _比哪種:
            return _單位(字)
        種 = _比哪種[字.lower()]
        們 = {_單位(w) for f in 事們 if f[0] in _趟的 for w in ([f[5]] if f[0] == '做量' else f[5:7] if f[0] == '做率' else [])}
        倍們 = {b for k, b in 們 if k == 種}
        return (種, 倍們.pop() if len(倍們) == 1 else None)

    @staticmethod
    def _離家(要, 角, 趟們, 倍, 誰):
        我的 = [t for t in 趟們 if t.主 == 要[3] and t.類 in ('走', '停', '目的')]
        走 = [t for t in 我的 if t.類 == '走']
        if not 走 or any((t.同長 or t.比 for t in 走)):
            return (None, f'{誰} 走了哪幾段說不清')
        if 角[0] == '還差':
            目 = [t for t in 我的 if t.類 == '目的' and t.地 == {x for x in 角 if x[:1] in ('地', '事')}]
            if len(目) != 1:
                return (None, '那個地方多遠沒說')
            return (f"({_名(目[0], '長')} - " + ' - '.join((_名(t, '長') for t in 走)) + f') / ({倍})', '')
        末 = [i for i, t in enumerate(我的) if t.類 == '走' and _同動作(t.動, {要[4].lower()})]
        if len(末) != 1 or not any((t.類 == '起' for t in 趟們)):
            return (None, '不知道是哪一段走完')
        return ('(' + ' + '.join((_名(t, '時') for t in 我的[:末[0] + 1] if t.類 != '目的')) + f') / ({倍})', '')

    def 換問句(self, 問句):
        m = re.fullmatch('How (?P<u>far|long) (?P<助>did|does|do|will|would|can|could) (?P<s>(?:the |his |her )?[A-Za-z]+(?: and [A-Z][a-z]+)?) (?P<v>(?!take\\b)[a-z]+)(?P<合> in total| in all| altogether| in \\S+ [a-z]+)?\\?', 問句)
        if (m2 := re.fullmatch('How (?P<單>long|many [a-z]+) (?:(?:does|did|will|would) it take|(?:does|did|do|will|would) (?P<需>(?=.* need ))) ?(?P<s>(?:the |his |her |an? )?[A-Za-z]+) (?:need )?(?P<餘>to (?!spend\\b)[a-z]+ .+)\\?', 問句)):
            單 = m2['單'][5:] or 'long'
            誰 = {'he': 'him', 'she': 'her', 'they': 'them', 'I': 'me', 'we': 'us'}.get(m2['s'], m2['s'])
            return [f"It takes {誰} x {單} {m2['餘']}."] if 單 == 'long' or _單位(單)[0] == '時' else []
        if (m2 := re.fullmatch('(?:Find|Calculate|What (?:is|was)) (?:the )?(?P<合>total )?(?P<w>distance|[a-z]+ing time)(?: (?:traveled|travelled|covered))?,? in (?P<u>[a-z]+)[?.]', 問句)):
            return [f"The {m2['合'] or ''}{m2['w']} is x {m2['u']}."] if m2['w'] == 'distance' or _單位(m2['u'])[0] == '時' else []
        if (m2 := re.fullmatch('How many (?P<u>[a-z]+) (?:pass|go by|elapse|passed|went by|elapsed) (?:in all|in total|altogether)\\?', 問句)):
            return [f"The whole trip lasts x {m2['u']}."] if _單位(m2['u'])[0] == '時' else []
        if (m2 := re.fullmatch('How many (?P<u>[a-z]+) (?:is|was) the (?P<w>[a-z]+ing) time\\?', 問句)) and _單位(m2['u'])[0] == '時':
            return [f"The {m2['w']} time is x {m2['u']}."]
        if (m2 := re.fullmatch('How (?:long|many (?P<u>[a-z]+)) (?:does|did|will|would) (?:this|that) take\\?', 問句)):
            return [f"The trip lasts x {m2['u'] or 'long'}."]
        if not m and (m2 := re.fullmatch('How long (?:does|did|will|would) (?P<s>(?:the|his|her) (?:[a-z]+ )?[a-z]+) take(?P<合> in total| in all| altogether)?\\?', 問句)):
            return [f"{m2['s'][0].upper()}{m2['s'][1:]} lasts x long{m2['合'] or ''}."]
        if not m:
            return []
        import 詞形
        變 = 詞形.動詞變化(m['v'])
        眾 = m['助'] == 'do' or ' and ' in m['s'] or m['s'].lower() in ('they', 'we', 'i', 'you')
        動 = 變.get('過') if m['助'] == 'did' else m['v'] if 眾 else 變.get('三')
        if not 動:
            return []
        主 = m['s'][0].upper() + m['s'][1:]
        return [f"{主} {動} x {m['u']}{m['合'] or ''}."]

def _做的那天(f, 看) -> set:
    from 事實_比較 import _哪天
    return 看.哪天(f) - {_哪天(f, 看)}

@登記
class 比做量(_做):
    名, 看同問 = ('比做量', True)

    def 旁邊的人(self, 參, 代):
        return [x for x in (參[2], 參[0]) if x != 代] if 代 in (參[0], 參[2]) else None

    def 可寫(self, 文們):
        return {'多成', '少成', '同', *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依'), *(['1'] if any((格 == '值' and re.match('(?i)as ', 字) for 格, _, 字 in 文們)) else ())}

    def 變成(self, f, 看):
        種, 號, t, 主, 動, 乙, 單位, 型, 值 = f[:9]
        if (底數 := 性質(f).get('底數')):
            from 事實_比較 import 從數算
            return [['做量', 號, t, 主, 動, 單位, 從數算(底數, 型, 值)]] if not {'x', '-x'} & {str(值)} else [f]
        if not 看.角色(f).startswith('做'):
            return [f]
        if str(值).lstrip('-') == 'x':
            return [f]
        if '+' in f'{主}{乙}':
            raise 分不清('好幾個人一起，每個人各多少')
        import 詞形
        from 事實_比較 import 化
        中 = []
        from 事實_比較 import _哪天
        日 = _哪天(f, 看)
        幾 = lambda 號: tuple(map(int, 號[1:].split('.')))
        那幾次 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('做量', '比做量') and g[1] != 號]
        if 主 == 乙 and (not 日):
            那幾次 = [g for g in 那幾次 if 幾(g[1]) < 幾(號)]
        for g in 那幾次:
            if 'x' in map(str, g) or (日 and _做的那天(g, 看) != {日}):
                continue
            if g[3] != 乙 or (詞形.動詞原形(g[4]) or g[4]) != (詞形.動詞原形(動) or 動):
                continue
            中 += [(h[5], h[6]) for h in ([g] if g[0] == '做量' else self.變成(g, 看)) if h[0] == '做量' and (單位 == '同' or _單位(h[5])[0] == _單位(單位)[0])]
        if not 中 and (換 := self._照搬的算(f, 日, 看)):
            return 換
        if len(中) != 1 or not re.fullmatch('[\\d./]+', str(中[0][1])) or (not re.fullmatch('-?[\\d./]+', 值)):
            raise 分不清(f"{看.叫(乙)} {動} 了多少{('有好幾筆' if len(中) > 1 else '沒說清楚')}，算不出 {看.叫(主)} 的")
        (型, 值), 底 = (化(型, 值), F(中[0][1]))
        return [['做量', 號, t, 主, 動, 中[0][0] if 單位 == '同' else 單位, str(底 + F(值) if 型 == '差' else 底 * F(值))]]

    def _照搬的算(self, f, 日, 看) -> list:
        import 詞形
        from 事實_比較 import 化
        主, 動, 乙, 單位, 型, 值 = f[3:9]
        幾 = lambda g: tuple(map(int, g[1][1:].split('.')))
        同 = lambda 字: 詞形.幹(字.replace('·', ' ').lower()) or 字.replace('·', ' ').lower()
        同物 = lambda 物: 單位 == '同' or 同(看.叫(物)) == 同(單位)
        中 = [g for g in 看.搬的們() if 乙 in g[3:5] and 看.動詞(g) == 看.原形(動) and 同物(g[5]) and (not 日 or _做的那天(g, 看) == {日}) and (主 != 乙 or 日 or 幾(g) < 幾(f))]
        if len(中) != 1:
            return []
        g, (型, 值) = (中[0], 化(型, 值))
        新 = ['移轉', *f[1:3], *(主 if x == 乙 else x for x in g[3:5]), g[5], ['算', 型, 看.那筆的數(g), 值]]
        看.抄來源(f, 新, 看.角色(g))
        return [新]

    def 補(self, 空, f, 看):
        return None

    def 沒算到(self, f, 要, 看):
        return None

    def 找(self, 要, 事們, 看):
        if 要[7] not in ('差', '倍') or str(要[8]).lstrip('-') != 'x' or (要[7] == '倍' and _單位(要[6])[0] == '同'):
            return super().找(要, 事們, 看)
        種, 倍 = _單位(要[6])
        趟們, 乙動 = (配趟(事們, 看.角色), 性質(要).get('事') or 要[4])
        if not any((種 in t.量 for t in 趟們)) and len((全名 := {k for t in 趟們 for k in t.量 if k.endswith('的' + 種)})) == 1:
            種 = 全名.pop()
        出 = []
        多久 = [f for f in 看.同問 if f[0] == '做量' and _單位(f[5])[0] == '時']
        if len(看.同問) != len(多久) or len(多久) > 1:
            return (None, '問的那句還有別的沒用到')
        from 事實_比較 import _哪天
        日 = _哪天(要, 看)
        別 = 看.哪天(要) - {日} if 日 else set()
        if 日 and len(別) != 1:
            return (None, '兩邊各是哪一天，沒說清楚')
        if not 日 and 要[3] == 要[5]:
            別 = 看.哪天(要)
            次們 = [_做的那天(g, 看) for g in 事們 if g[0] == '做量' and g[3] == 要[3] and _同動作({g[4].lower()}, {要[4].lower()}) and (_單位(g[5])[0] == 種)]
            另 = [d for d in 次們 if d != 別]
            if len(別) != 1 or len(次們) != 2 or len(另) != 1 or (len(另[0]) != 1):
                return (None, '跟哪一次比，沒說清楚')
            日 = next(iter(另[0]))
        那天的 = lambda d: {g[1] for g in 事們 if _做的那天(g, 看) == {d}}
        for 誰, 動, 天 in ((要[3], 要[4], next(iter(別), '')), (要[5], 乙動, 日)):
            全 = [t for t in 趟們 if t.主 == 誰 and t.類 in ('走', '做') and _同動作(t.動, {動.lower()}) and (not 天 or t.哪幾筆 & 那天的(天))]
            if 多久:
                if len(全) != 1 or not (全[0].速 and 全[0].速[0] == 種 or {種, '時'} <= set(全[0].量)) or 全[0].週幾:
                    return (None, f'{看.叫(誰)} {動} 的快慢沒說清楚')
                if (因 := _整天都在做(看, 全[0], _單位(多久[0][5])[1])):
                    return (None, 因)
                出.append(f"({_名(全[0], '速')} * ({_值(多久[0][6]) * _單位(多久[0][5])[1]}))")
                continue
            中 = [t for t in 全 if 種 in t.量 or (t.速 and 種 in (t.速[0], '時')) or 種 == '時']
            if not 中 or (len(中) != len(全) and 種 == '長'):
                return (None, f'{看.叫(誰)} {動} 了多少沒說清楚')
            出.append('(' + ' + '.join((_名(t, 種) for t in 中)) + ')')
        出 = 出[::-1] if str(要[8]).startswith('-') else 出
        return (f'({出[0]} - {出[1]}) / ({倍})' if 要[7] == '差' else f'{出[0]} / {出[1]}', '')

def _同一句拆的(趟們, 看) -> bool:
    import 螺旋語 as 語
    原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
    句們 = {原.get(號[1:].split('.')[0]) for t in 趟們 for 號 in t.哪幾筆}
    return len(句們) == 1 and None not in 句們 and all((t.速 and '時' not in t.量 for t in 趟們)) and (len({t.速[0] for t in 趟們}) == 1)

def _大家一起(中, 人們, 種, 倍, 合計: bool, 同問, 看, 誰) -> tuple | None:
    量 = [f for f in 同問 if f[0] == '做量']
    if len(人們) == 1 and len(中) > 1 and _同一句拆的(中, 看):
        人們, 合計 = ([t.主 for t in 中], True)
    elif len(人們) < 2:
        return None
    if len(量) != 1 or any((f[0] not in ('做量', '做流') for f in 同問)) or (not 中) or any((a.哪幾筆 & b.哪幾筆 for a in 中 for b in 中 if a is not b)):
        return None
    k, a = _單位(量[0][5])
    if any((t.速 is None and len({'時'} ^ {*t.量}) != 1 for t in 中)):
        return None
    做的 = {_哪種(t) for t in 中}
    if len(中) != len(人們) or {t.主 for t in 中} != set(人們) or any((t.速 and '時' in t.量 or t.週幾 for t in 中)):
        return (None, f'{誰} 每個人做了哪幾趟，對不起來')
    import 螺旋語 as 語
    from 基本.查 import 用處的字
    一起 = 合計 or bool({w.lower() for d in 語.取欄(看.帳.行們, '問法') for w in re.findall('[A-Za-z]+', d['原問句'])} & {*用處的字('合起來', '一起做')})
    if (k == '時') == (種 == '時') or 做的 != {k if 種 == '時' else 種}:
        return (None, f'{誰} 做的不是同一種東西，不能加起來')
    if not 一起 and '長' in 做的:
        return (None, f'{誰} 各走各的，問的是一個人走多遠還是加起來，沒說')
    if not 一起 and 種 == '時':
        return (None, f'{誰} 是一起做，還是各做各的，沒說')
    if (因 := next((x for t in 中 if (x := _整天都在做(看, t, a if k == '時' else 倍))), '')):
        return (None, 因)
    速 = '(' + ' + '.join((_名(t, '速') for t in 中)) + ')'
    多 = _值(量[0][6]) * a
    return (f'{多} / {速} / ({倍})' if 種 == '時' else f'{速} * ({多 / 倍})', '')

def _不知進出(事們, 看) -> str:
    流的 = {_單位(f[5])[0] for f in 事們 if f[0] == '做流'} | {_單位(看.叫(f[5]))[0] for f in 事們 if f[0] == '做流'}
    漏 = next((t for t in 配趟(事們, 看.角色) if t.速 and (not t.流) and (t.速[0] in 流的)), None)
    return f"{看.叫(漏.主)} {'、'.join(sorted(漏.動))} 是進來還是出去，沒讀到" if 漏 else ''

def _灌唯一那桶(事們, 看) -> list:
    from 基本.查 import 字的用處
    桶們 = {(f[3], _單位(看.叫(f[5]))[0]) for f in 看.帳.事實 if f[0] == '率' and ['性質', '上限'] in f and (f[3] in 看.提過)}
    趟們 = [t for t in 配趟(事們, 看.角色) if t.速]
    if len(桶們) != 1 or not 趟們 or any((t.流 or '時' in t.量 or t.速[0] != next(iter(桶們))[1] or (not any(('灌進去' in 字的用處(看.原形(w)) for w in t.動))) for t in 趟們)):
        return []
    for t in 趟們:
        t.流 = ['做流', '', '', t.主, '', '', '外', next(iter(桶們))[0]]
    return 趟們

def _多久滿或空(要, 事們, 看) -> tuple | None:
    原, 種 = (看.原形(要[4]), _單位(要[5]))
    if 種[0] != '時' or 原 not in ('empty', 'fill', 'drain') or 看.同問:
        return None
    趟們 = [t for t in 配趟(事們, 看.角色) if t.流 and t.速]
    if 原 == 'fill' and (not 趟們):
        趟們 = _灌唯一那桶(事們, 看)
    桶們 = {x for t in 趟們 for x in t.流[6:8] if x != '外'}
    if 桶們 and (沒 := _不知進出(事們, 看)):
        return (None, 沒)
    桶 = 要[3] if 要[3] in 桶們 else next(iter(桶們)) if len(桶們) == 1 and 要[3] not in {f[3] for f in 事們 if f[0] == '量'} else None
    if 桶 is None:
        return None
    這 = [t for t in 趟們 if 桶 in t.流[6:8]]
    有 = [f for f in 事們 if f[0] == '量' and f[3] == 桶 and (str(f[5]) != 'x')]
    if any((not re.fullmatch('[\\d./]+', str(f[5])) for f in 有)):
        return (None, f'{看.叫(桶)} 現在有多少，還要先算')
    if any(('時' in t.量 for t in 這)) or any((f[0] in ('移轉', '取分') and 桶 in f[3:5] and (not str(f[1]).endswith('.流')) for f in 事們)) or len({str(f[5]) for f in 有}) > 1 or (not 有 and 原 != 'fill'):
        return (None, f'{看.叫(桶)} 現在有多少、流了多久，說得不夠清楚')
    空的 = 原 == 'fill' and all((看.源們[f[1]][4] == '當作滿的' for f in 有))
    import 螺旋語 as 語
    if 空的 and (壞 := 語.取欄(看.帳.行們, '不懂')):
        return (None, f"有一句沒讀懂，不能當作 {看.叫(桶)} 是空的：{壞[0]['原句']}")
    if 空的:
        看.記下(f'{看.叫(桶)} 一開始是空的', '要裝滿它，又沒說裡面已經有多少')
    淨 = sum((t.速[1] if t.流[7] == 桶 else -t.速[1] for t in 這))
    差 = F(0) if 空的 else -_值(有[0][5])
    if 原 == 'fill':
        限 = {_值(f[6]) for f in 看.帳.事實 if f[0] == '率' and f[3] == 桶 and (['性質', '上限'] in f)}
        if len(限) != 1:
            return (None, f'{看.叫(桶)} 裝滿是多少，沒說')
        差 += 限.pop()
    if not 淨 or 差 / 淨 <= 0:
        return (None, 題目沒說(f"照這樣流，{看.叫(桶)} 不會{('滿' if 原 == 'fill' else '空')}"))
    return (f'{差} / {淨} / ({種[1]})', '')

def _問多久(要, 看):
    if 要[0] == '做率':
        return (要[6], _每幾(要))
    們 = [f for f in 看.同問 if f[0] == '做量' and _單位(f[5])[0] == '時']
    return (們[0][5], _值(們[0][6])) if len(們) == 1 else None

def _接工時(事們, 要, 看) -> list:
    同 = lambda f: 看.原形(f[4]) == 看.原形(要[4])
    問時 = 要[0] in ('做量', '做率') and _單位(要[5])[0] == '時'
    if 問時 and any((f[0] == '做率' and f[3] == 要[3] and (_單位(f[5]) == _單位(要[5])) and 同(f) for f in 事們)):
        事們 = [f for f in 事們 if f[0] != '做率' or f[3] != 要[3] or _單位(f[5])[0] == '時' or 同(f)]
    if 問時:
        return _領到的(事們, 要, 看)
    問, 事們 = (_問多久(要, 看), list(事們))
    for 頭 in [f for f in 事們 if f[0] == '做率' and _單位(f[5])[0] != '時' and (_值(f[7]) != 'x')]:
        f, 接過 = (頭, False)
        while (久們 := [g for g in 事們 if g[0] == '做率' and g[3] == f[3] and (_單位(g[5]) == _單位(f[6])) and (_單位(g[6])[1] > _單位(g[5])[1]) and (_值(g[7]) != 'x')]):
            if len(久們) > 1:
                raise 分不清(f'一{f[6]}做多少{久們[0][5]}，說了 {len(久們)} 次')
            g = 久們[0]
            if not _同動作({f[4].lower()}, {g[4].lower()}) or _每幾(f) != 1 or _每幾(g) != 1:
                raise 分不清(f'{g[4]} 的時間，是不是 {f[4]} 的時間沒說')
            到了 = 接過 and 問 and (_單位(問[0])[1] <= _單位(f[6])[1])
            if 到了 and 問[1] > _值(g[7]):
                raise 分不清('一週只做幾天，這段時間裡做了幾天沒說')
            事們.remove(g)
            if 到了:
                break
            新 = [*f[:6], g[6], str(_值(f[7]) * _值(g[7])), *f[8:]]
            事們[事們.index(f)], f, 接過 = (新, 新, True)
        if 接過 and 問 and (_單位(問[0])[1] < _單位(f[6])[1] or _單位(問[0])[1] > _單位(f[6])[1] == _一天()):
            raise 分不清(f'一{問[0]}做幾{f[6]}，沒說')
    return 事們

def _領到的(事們, 要, 看) -> list:
    率們 = [f for f in 事們 if f[0] == '做率' and f[3] == 要[3] and (_單位(f[6])[0] == '時') and (_值(f[7]) != 'x')]
    領 = [f for f in 事們 if f[0] == '移轉' and f[4] == 要[3] and (f[5] in 看.提過) and (看.提過[f[5]].類 == '錢') and ('⟨' not in str(f[6]))]
    if len(率們) != 1 or len(領) != 1 or 領[0][3] != '外' or any((f[0] == '做量' and f[3] == 要[3] for f in 事們)):
        return 事們
    if any((f[0] == '率' and any((x in 看.提過 and 看.提過[x].類 == '錢' for x in map(str, 攤(f)))) for f in 事們)):
        return 事們
    率, 筆 = (率們[0], 領[0])
    from 詞網帳 import wn
    賺 = any(('earn' in 義.lemma_names() for 義 in wn.synsets(看.動詞(筆), 'v')))
    if '$' != 率[5] and _單位(率[5]) != _單位(看.叫(筆[5])) or not (賺 or 看.動詞(筆) == 看.原形(率[4])):
        return 事們
    return [['做量', *筆[1:3], 要[3], 率[4], 率[5], 筆[6]] if f is 筆 else f for f in 事們 if f[0] != '做流' and '⟨' not in str(f[-1])]

def _拿掉(事們, 不要) -> list:
    流 = [f for f in 事們 if f[0] == '做流' and any((f[3:5] == g[3:5] and f[1].split('.')[0] == g[1].split('.')[0] for g in 不要))]
    號們 = {f'⟨{f[1]}⟩' for f in 流}
    return [f for f in 事們 if f not in 不要 and f not in 流 and (not 號們 & {str(x) for x in 攤(f)})]

def _問哪一件(事們, 要, 看) -> list:
    import 文法部件
    if 要[0] not in ('做量', '做率'):
        return 事們
    同種 = [f for f in 事們 if f[0] == '做率' and f[3] == 要[3] and (_單位(f[5]) == _單位(要[5])) and (_值(f[7]) != 'x')]
    原 = lambda f: 看.原形(f[4].split('·')[0])
    準 = [f for f in 同種 if 原(f) == 原(要)]
    if 準:
        return _拿掉(事們, [f for f in 同種 if f not in 準])
    if not 同種 or 文法部件.動型(原(要))[0] != '有':
        return 事們
    向 = {f[1]: next((1 if g[7] == f[3] else -1 for g in 事們 if g[0] == '做流' and g[3:5] == f[3:5] and (g[1].split('.')[0] == f[1].split('.')[0]) and (f[3] in g[6:8])), 0) for f in 同種}
    if not any(向.values()):
        return 事們
    if set(向.values()) != {1, -1} or len({f[6] for f in 同種}) != 1 or any((_每幾(f) != 1 for f in 同種)) or ((淨 := sum((向[f[1]] * _值(f[7]) for f in 同種))) < 0):
        raise 分不清(f'{看.叫(要[3])} {要[4]} 多少，要知道進多少、出多少')
    頭 = 同種[0]
    return [*_拿掉(事們, 同種), [*頭[:4], 要[4], 要[5], 頭[6], str(淨), *頭[8:]]]

def _那趟多久(事們, 要, 看) -> list:
    if 要[0] != '做量' or _單位(要[5])[0] != '長':
        return 事們
    率們 = [f for f in 事們 if f[0] == '做率' and _單位(f[5])[0] == '長']
    時們 = [f for f in 事們 if f[0] == '做量' and _單位(f[5])[0] == '時']
    if len(率們) != 1 or 率們[0][3] != 要[3] or any((看.角色(f).split('·')[0] == '停' or f[3] == 要[3] for f in 時們)) or any((f[0] in ('做量', '做率') and f not in 率們 and (f not in 時們) for f in 事們)):
        return 事們
    誰, 動 = 率們[0][3:5]
    if len(時們) == 1 and 時們[0][3] in 看.提過 and _是一趟(看.叫(時們[0][3])):
        import 螺旋語 as 語
        if any((d['代號'] == 時們[0][3] and d['哪種'] == '誰的' and (not d['值'].startswith('代詞 ')) and (d['值'].lower() != 看.叫(誰).lower()) for d in 語.取欄(看.帳.行們, '歸'))):
            raise 分不清(題目沒說(f'說的是別人那一趟，{看.叫(誰)} 走了多久沒說'))
        return [[*f[:3], 誰, 動, *f[5:]] if f is 時們[0] else f for f in 事們]
    import 事實_時間點 as 鐘
    刻們 = [鐘._照寫的(f) for f in 事們 if f[0] == '事刻' and f[3] == 誰]
    if 時們 or [f[5] for f in 刻們] != ['起', '止']:
        return 事們
    單, 久 = 鐘._相減(*刻們, 鐘._隔幾天(*刻們))
    g = ['做量', f'{刻們[0][1]}久', 刻們[0][2], 誰, 動, 單, 久]
    看.抄來源(刻們[0], g, '走')
    return [*事們, g]

def _接每一個(事們, 要, 看) -> list:
    if 要[0] in ('做量', '做率') and '·of·' in 要[5] and (not any((f[0] in ('做量', '做率') and _單位(f[5])[0] == _單位(要[5])[0] for f in 事們))):
        頭, _, 裡 = _單位(要[5])[0].partition('·of·')
        if (別 := next((f[5] for f in 事們 if f[0] in ('做量', '做率') and _單位(f[5])[0].startswith(頭 + '·of·')), None)):
            raise 分不清(f"說的是 {別.replace('·', ' ')}，不是 {裡}")
    if 要[0] not in ('做量', '做率') or any((f[0] == '做率' and (_單位(f[5]) == _單位(要[5]) or _省掉of(_單位(f[5])[0], _單位(要[5])[0])) for f in 事們)):
        return 事們
    拆 = lambda w: w.lower().partition('·of·')
    問單, _, 問裡 = 拆(要[5])
    import 文法部件
    import 詞形
    import 單位換算
    一個 = lambda w: 詞形.幹(w) or w
    幾倍 = lambda 甲, 乙: _單位(甲)[1] / _單位(乙)[1] if 一個(_單位(甲)[0]) == 一個(_單位(乙)[0]) else 單位換算.倍(甲, 乙)
    型 = lambda f: 文法部件.動型(看.原形(f[4].split('·')[0]))[0]
    出 = []
    for f in 事們:
        率們 = [g for g in 看.帳.事實 if g[0] == '率'] if f[0] == '做率' and _值(f[7]) != 'x' and (_單位(f[5])[0] != '時') else []
        率們 = [g for g in (看.換(g, 看.帳.填) for g in 率們) if _單位(看.叫(g[4]).split(' of ')[0])[0] == _單位(拆(f[5])[0].replace('·', ' '))[0] and 幾倍(看.叫(g[5]).split(' of ')[0], 問單)]
        if len(率們) > 1:
            raise 分不清(f'每 {f[5]} 多少，說了 {len(率們)} 次')
        if 率們 and re.fullmatch('[\\d./]+', str(率們[0][6])):
            錢 = 看.提過[率們[0][5]].類 == '錢'
            if 錢 and (花在 := {w for w in 看.在哪(要) if any((x.字.lower().split()[-1] == w.split()[-1] for x in 看.提過.values() if x.類 != '地方'))}) and (not any((w.split()[-1] in 看.叫(率們[0][4]).lower().split() for w in 花在))):
                raise 分不清(f"買的是 {看.叫(率們[0][4])}，問的是花在 {'、'.join(sorted(花在))} 上的")
            裡們 = {x for x in (拆(f[5])[2], 看.叫(率們[0][4]).lower().partition(' of ')[2], 看.叫(率們[0][5]).lower().partition(' of ')[2]) if x}
            if not 錢 and (len(裡們) > 1 or (問裡 and 裡們 and (裡們 != {問裡}))):
                raise 分不清(f"說的是 {'、'.join(sorted(裡們))}，問的是 {問裡 or 問單}")
            if not 錢 and _同動作({f[4].lower()}, {要[4].lower()}):
                動 = f[4]
            elif 錢 and (型(f) == '用錢換出去' and 文法部件.動向(看.原形(要[4])) == '得' or (型(f) == '用錢換進來' and 文法部件.動向(看.原形(要[4])) == '失')):
                動 = 要[4]
            elif not 錢 and _是一趟(看.原形(看.叫(率們[0][4]))) and (f[3] == 要[3]):
                動 = 要[4]
            else:
                raise 分不清(f'{f[4]} 的 {f[5]}，跟問的 {要[4]} 是不是同一件事，沒說')
            f = [*f[:4], 動, 要[5], f[6], str(_值(f[7]) * F(率們[0][6]) * F(幾倍(看.叫(率們[0][5]).split(' of ')[0], 問單))), *f[8:], ['性質', '每個', str(率們[0][6])]]
        出.append(f)
    return 出

def _問每一個做的(事們, 要, 看) -> list:
    做的 = [f for f in 事們 if f[0] == '做率' and 要[0] == '率' and (f[3] == 要[4]) and (要[5] in 看.提過) and (_單位(f[5]) == _單位(看.叫(要[5])))]
    if len(做的) != 1:
        return 要
    import 螺旋語 as 語
    問的 = {看.原形(w) for d in 語.取欄(看.帳.行們, '問法') for w in re.findall('[A-Za-z]+', d['原問句'])}
    if 'have' in 問的 and 看.原形(做的[0][4]) not in 問的 and any((g[0] in ('量', '移轉') and g[5 if g[0] == '移轉' else 4] == 要[5] and re.fullmatch('S[\\d.]+', g[1]) and ('x' not in map(str, g)) for g in 看.帳.事實)):
        raise 分不清(f'問每個 {看.叫(要[4])} 手上有幾個，不只問做了幾個，還不會合起來')
    return ['做量', *要[1:3], 要[4], 做的[0][4], 做的[0][5], 要[6]]

def _接幾隻(事們, 要, 看) -> list:
    if 要[0] in ('做量', '做率'):
        return 事們
    出 = []
    for f in 事們:
        if f[0] == '做率' and _值(f[7]) != 'x':
            單 = next((x.多 for n, 們 in 看.帳.提到們 if n == int(f[1][1:].split('.')[0]) for x in 們 if x.號 == f[3]), None) is False
            幾們 = [g for g in 事們 if g[0] == '量' and g[4] == f[3]]
            if 單 and 幾們:
                if len(幾們) > 1 or any((g[0] == '移轉' and g[5] == f[3] for g in 事們)) or (not re.fullmatch('[\\d./]+', str(幾們[0][5]))):
                    raise 分不清(f'{看.叫(f[3])} 有幾個在做，沒說清楚')
                if 要[3] == f[3] and next((x.多 for n, 們 in 看.帳.提到們 if n == int(要[1][1:].split('.')[0]) for x in 們 if x.號 == 要[3]), None) is False:
                    raise 分不清(f'問的是一個 {看.叫(f[3])}，後面的事是一群的還是一個的沒說')
                f = [*f[:7], str(_值(f[7]) * F(幾們[0][5])), *f[8:]]
                看.__dict__.setdefault('乘過幾隻', {})[f[1]] = f[3]
        出.append(f)
    return 出

def _同一次買的(事們, 要) -> list:
    準 = [f for f in 事們 if f[0] == '做率' and f[3:5] == 要[3:5] and (_單位(f[5]) == _單位(要[5])) and isinstance(_值(f[7]), F)] if 要[0] in ('做量', '做率') else []
    import 文法部件
    if len(準) < 2 or '錢' not in 文法部件.型別(要[5].lower()) or any((g[0] == '做量' and g[1].split('.')[0] == 準[0][1].split('.')[0] for g in 事們)) or (len({f[1].split('.')[0] for f in 準}) != 1) or (len({f[6] for f in 準}) != 1) or any((_每幾(f) != 1 for f in 準)):
        return 事們
    合 = [*準[0][:7], str(sum((_值(f[7]) for f in 準))), *準[0][8:]]
    return [合 if f is 準[0] else f for f in 事們 if f not in 準[1:]]

def _不到一天(事們, 要, 看) -> list:
    import 詞形
    from 讀者寫行 import 字表
    for f in 事們:
        if f[0] != '做率' or _單位(f[6])[0] != '時' or _單位(f[6])[1] < _一天() or (_單位(f[5])[0] in ('長', '時')):
            continue
        短 = any((g[0] == '做量' and _單位(g[5])[0] == '時' and (_值(g[6]) * _單位(g[5])[1] < _一天()) and (g[3] == f[3]) and (g in 看.同問 or _同動作({g[4].lower()}, {f[4].lower()})) for g in [*事們, *看.同問]))
        if 短 and (not {看.叫(f[3]).lower().split()[-1], 詞形.幹(看.叫(f[3]).lower().split()[-1])} & {*字表()['整天不停的東西']}):
            raise 分不清(f'每 {f[6]} 做多少說了，不到一天做多少沒說')
    return 事們

def _過了多久(事們, 要, 看) -> list:
    過們 = [f for f in 看.同問 if 看.角色(f) == '過了']
    if len(過們) != 1 or 要[0] == '目標':
        return 事們
    單, 幾 = (過們[0][5], _值(過們[0][6]))
    出, 攤了 = ([], False)
    for f in 事們:
        出.append(f)
        if f[0] != '做率' or not any((g[0] == '做流' and g[3:5] == f[3:5] for g in 事們)):
            continue
        if any((g[0] == '做量' and _單位(g[5])[0] == '時' and (g[3] == f[3]) for g in 事們)):
            raise 分不清(f'{f[4]} 做了多久說過了，又問 {過們[0][6]} {單} 以後')
        多, 每 = (幾 * _單位(單)[1], _單位(f[6])[1] * _每幾(f))
        if 每 >= _一天() and (多 / 每).denominator != 1:
            raise 分不清(f'每 {f[6]} 一次，{過們[0][6]} {單} 不是整數次')
        g = ['做量', f'{f[1]}過', f[2], f[3], f[4], 單, str(幾)]
        看.抄來源(f, g, 看.角色(f))
        出.append(g)
        攤了 = True
    if not 攤了:
        raise 分不清('這段時間裡會變多少，沒說')
    for t in 配趟(出, 看.角色):
        if (因 := _整天都在做(看, t, _單位(單)[1])):
            raise 分不清(因)
    return 出

@登記
class 做率(_做):
    說每一個 = True
    分單複 = False
    名, 看同問 = ('做率', True)

    def 整理(self, 事們, 要, 看):
        import 事實_離
        事們 = _那趟多久(事實_離.不重算那段路(事們, 看), 要, 看)
        要 = _問每一個做的(事們, 要, 看)
        return (_過了多久(_不到一天(_同一次買的(_接幾隻(_接每一個(_問哪一件(_接工時(事們, 要, 看), 要, 看), 要, 看), 要, 看), 要), 要, 看), 要, 看), 要)

    def 換問句(self, 問句):
        if (m := re.fullmatch('How fast (?P<助>does|did|do) (?P<s>(?:the |his |her )?[A-Za-z]+) (?P<v>[a-z]+)\\?', 問句)):
            import 詞形
            變 = 詞形.動詞變化(m['v'])
            動 = 變.get('過') if m['助'] == 'did' else m['v'] if m['助'] == 'do' else 變.get('三')
            return [f"{m['s'][0].upper()}{m['s'][1:]} {動} x fast."] if 動 else []
        m = re.fullmatch("What (?:is|was) (?P<s>his|her|its|the [a-z]+'s|[A-Z][a-z]+'s) speed in (?P<u>km/h|mph|[a-z]+ per [a-z]+)\\?", 問句)
        if not m:
            return []
        主 = {'his': 'He', 'her': 'She', 'its': 'It'}.get(m['s']) or m['s'][0].upper() + m['s'][1:-2]
        return [f"{主} travels x {m['u']}."]

    @_看幾隻
    def 找(self, 要, 事們, 看):
        中 = [t for t in 配趟(事們, 看.角色) if t.類 in ('走', '做') and t.主 in 要[3].split('+') and _同動作(t.動, {要[4].lower()})]
        if not 中 or (len(中) > 1 and len({t.速 for t in 中}) != 1) or (中[0].速 is None and len(中) > 1) or any((g[0] != '做流' for g in 看.同問)):
            return (None, f"{'、'.join(map(看.叫, 要[3].split('+')))} 做了 {len(中)} 趟，不知道問哪一趟的快慢")
        if 中[0].合組 and 中[0].合組 != frozenset(要[3].split('+')):
            return (None, '題目只說大家加起來多少，一個人多少沒說')
        if 要[5] in ('speed', 'fast'):
            單們 = [f for f in 事們 if f[0] in ('做量', '做率')]
            長 = {_單位(w)[1] for f in 單們 for w in f[5:6] if _單位(w)[0] == '長'}
            時 = {_單位(w)[1] for f in 單們 for w in (f[5:6] if f[0] == '做量' else f[6:7]) if _單位(w)[0] == '時'}
            if len(長) != 1 or len(時) != 1 or (not any((k in 中[0].量 for k in ('長', '時')))):
                return (None, '快慢要用哪一種單位，沒說')
            return (f"{_名(中[0], '速')} * ({時.pop() / 長.pop()})", '')
        if (因 := _英制公制(要[5], 事們)):
            return (None, 因)
        if (因 := _整天都在做(看, 中[0], _單位(要[6])[1])):
            return (None, 因)
        週 = 中[0].週幾 if re.fullmatch('(?i)weeks?', 要[6]) else None
        倍 = (週 * _一天() if 週 else _單位(要[6])[1]) * _每幾(要) / _單位(要[5])[1]
        return (f"{_名(中[0], '速')} * ({倍})", '')

@登記
class 做流(_做):
    名, 是事件, 跟著時間變 = ('做流', True, True)

    def 用得到同問(self, 要, 同問, 看) -> bool:
        還要 = 要[0] == '目標' and 要[6] == '有' and (要[5] == 'x')
        過 = [f for f in 同問 if not (還要 and f[0] == '目標')]
        return (要[0] == '量' or 還要) and len(過) == 1 and (過[0][0] == '做量') and (_單位(過[0][5])[0] == '時')

    def 整理(self, 事們, 要, 看):
        if not self.用得到同問(要, 看.同問, 看) or any((f[1].endswith('.過了') for f in 事們)):
            return (事們, 要)
        過 = next((f for f in 看.同問 if f[0] == '做量'))
        if (沒 := _不知進出(事們, 看)):
            raise 分不清(沒)
        流們 = {f[1] for f in 事們 if f[0] == '做流'}
        補 = []
        for t in 配趟(事們, 看.角色):
            這 = next((f for f in 事們 if f[1] in t.哪幾筆 & 流們), None)
            if 這 is None:
                continue
            if t.有('時'):
                if not isinstance(t.量.get('時'), F) or t.量['時'] > _值(過[6]) * _單位(過[5])[1]:
                    raise 分不清(f'{看.叫(這[3])} 做了多久、過了多久，兩個不一樣')
                continue
            補.append(['做量', f'{這[1]}.過了', 這[2], 這[3], 這[4], 過[5], 過[6]])
            看.抄來源(過, 補[-1], 看.原形(這[4]))
        return ([*事們, *補], 要)

    def 帳格(self, 參):
        return [(x, 參[2]) for x in 參[3:5] if x != '外']

    def 補(self, 空, f, 看):
        if 空['代號'] in f[6:8] and 空['缺'] == '東西':
            單 = self._量字(f, 看)
            桶 = list(dict.fromkeys((看.換(p, 看.帳.填) for g in 看.帳.事實 if g[0] == '量' for p, o in 看.帳格(g) if 看.叫(o).lower().split(' of ')[0].rstrip('s') == 單)))
            桶 = 桶 or list(dict.fromkeys((看.換(g[3], 看.帳.填) for g in 看.帳.事實 if g[0] == '裝載' and 看.叫(g[4]).lower().split(' of ')[0].rstrip('s') == 單)))
            桶 = 桶 or list(dict.fromkeys((看.換(g[3], 看.帳.填) for g in 看.帳.事實 if g[0] == '率' and 性質(g).get('上限') is not None and (看.叫(g[5]).lower().split(' of ')[0].rstrip('s') == 單))))
            桶 = 桶 or list(dict.fromkeys((p for g in 看.帳.事實 if g[0] == '做流' and g[1] != f[1] and (self._量字(g, 看) == 單) for p in (看.換(x, 看.帳.填) for x in g[6:8]) if p in 看.提過 and p != 看.換(g[3], 看.帳.填))))
            if len(桶) == 1:
                return (桶[0], '前面裝著水的那個')
            if 桶:
                return (None, '有好幾個桶，沒說是哪一個')
            if 空['原字'] and 空['原字'].rpartition('@')[0].lower() == 看.叫(f[3]).lower():
                return (f[3], '這句寫的就是它')
        if 空['代號'] in f[6:8] and 空['缺'] == '人' and (not 空['原字']):
            return 拿('移轉').補(空, ['移轉', f[1], f[2], f[6], f[7], f[5], 'x1'], 看)
        return super().補(空, f, 看)

    @staticmethod
    def _量字(f, 看):
        return 看.叫(f[5]).lower().split(' of ')[0].rstrip('s')

    def 變成(self, f, 看):
        過 = 看.__dict__.setdefault('流過', set())
        if f[1] in 過 or 看.問:
            return [f]
        過.add(f[1])
        物, 新 = (self._同一樣(f, 看), f'{f[1]}.流')
        看.抄來源(f, [None, 新], 看.原形(f[4]))
        return [f, ['移轉', 新, f[2], f[6], f[7], 物, 看.那筆的數(f)]]

    def _同一樣(self, f, 看):
        單 = 看.叫(f[5]).lower()
        桶 = {看.換(x, 看.帳.填) for x in f[6:8] if x != '外'}
        有 = {} if ' of ' in 單 else {o for g in 看.帳.事實 if g[0] != '做流' for p, o in 看.帳格(看.換(g, 看.帳.填)) if p in 桶 and o != f[5] and 看.叫(o).lower().startswith(單 + ' of ')}
        if not 有:
            return f[5]
        主 = 看.叫(f[3]).lower()
        if (len(有) > 1 or (f[4].startswith(('flow', 'lea', 'enter', 'drip')) and f[3] not in 桶)) and len((有 := {o for o in 有 if 看.叫(o).lower().endswith(' of ' + 主)})) != 1:
            raise 分不清(f'流的 {單} 是哪一種，沒說')
        return 有.pop()

    def 入簿(self, 號, t, 參, 簿):
        super().入簿(號, t, 參, 簿)
        簿.開帳(self.帳格(參))
        d = next((d for d in 簿.記['趟'] if d.流 and d.流[1] == 號), None)
        別 = [t for t in 簿.記['趟'] if d and t is not d and (t.主 == d.主) and (t.類 in ('走', '做')) and (not t.流) and ('時' in t.量) and _同動作(t.動, d.動)]
        接著 = 別 if d and d.速 and all((t.速 == d.速 and _哪種(t) == _哪種(d) for t in 別)) else []
        if 別 and (not 接著):
            d = None
        種 = d and _哪種(d)
        if not 種:
            return 簿.記數(號, 簿.未知('流'))
        名 = _名(d, 種)
        if 接著:
            名 = 簿.未知('流')
            簿.寫('加總', None, 0, 名, [_名(x, 種) for x in (d, *接著)])
        原名 = 名
        if (倍 := next((_單位(f[5])[1] for f in 簿.事們 if f[0] in ('做率', '做量') and f[3:5] == d.流[3:5] and (f[1].split('.')[0] == d.流[1].split('.')[0]) and (_單位(f[5])[0] == 種)), 1)) != 1:
            名 = 簿.未知('流')
            簿.寫('比較', None, 0, 原名, 名, '公尺', '倍', 倍)
        簿.記數(號, 名)
