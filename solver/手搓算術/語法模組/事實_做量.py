# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from functools import lru_cache
import 問整趟多快
import 弄完的樣子
import 整列通過
from 概念 import 整件做完
import 螺旋語 as 語
import 詞形
from 事實表句型 import 時刻分
from 事實種類 import 一種, 分不清, 性質, 拿, 攤, 登記, 題目沒說
from 基本.查 import 字式, 用處的字
_同字 = {**dict.fromkeys(用處的字('一天裡的時段') - {'noon'}, 'day'), 'h': 'hour'}
_趟的 = ('做量', '做率', '做流', '比做量')
_比哪種 = {'far': '長', 'distance': '長', 'ground': '長', 'long': '時', 'time': '時', 'fast': '速', 'speed': '速'}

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
換成 = _換成
_一月 = 43200

def _兩把尺(事們) -> bool:
    們 = {_單位(x)[1] % _一月 == 0 for f in 事們 if f[0] in ('做量', '做率') for x in f[5:7] if not re.search('\\d', x) and _單位(x)[0] == '時'}
    return len(們) > 1

def _幾種合起來(事們, 要, 看) -> list:
    if 要[0] not in ('做量', '做率') or str(要[-1]) != 'x' or _單位(要[5])[0] in ('時', '長'):
        return 事們
    import 詞形
    from 常識 import 集合
    from 讀者寫行 import 字表
    尾 = lambda w: str(w).split('·')[-1].lower()
    們 = [f for f in 事們 if f[0] == '做率' and f[3] == 要[3] and (看.原形(str(f[4])) == 看.原形(str(要[4]))) and (_單位(f[5])[0] not in ('時', '長')) and re.fullmatch('[\\d.]+', str(f[7]))]
    問, 種們 = (尾(要[5]), [尾(f[5]) for f in 們])
    if len(們) < 2 or len({*種們}) != len(種們) or len({f[6] for f in 們}) != 1 or any(((詞形.幹(w) or w) == (詞形.幹(問) or 問) for w in 種們)):
        return 事們
    if 問 not in 字表()['泛稱的東西'] and (not all((集合.屬於(w, 問, 用候選=False)['值'] == 1 for w in 種們))):
        return 事們
    合 = [*們[0][:1], f'{們[0][1]}合', *們[0][2:5], 要[5], 們[0][6], str(sum((F(str(f[7])) for f in 們)))]
    看.抄來源(們[0], 合, 看.角色(們[0]))
    看.源們[合[1]] = [*看.源們[合[1]], *(x for f in 們[1:] for x in 看.源們[f[1]][6:])]
    return [合 if f is 們[0] else f for f in 事們 if not any((f is g for g in 們[1:]))]

def _是那種(小: str, 大: str) -> int:
    from 常識 import 集合
    import 詞形
    小, 大 = ([x.split() for x in str(w).replace('·', ' ').lower().split(' of ')] for w in (小, 大))
    if len(大) == 2 and len(小) == 1 and ([詞形.幹(w) or w for w in 大[0]] == ['piece']):
        大 = 大[1:]
    幹 = lambda w: 詞形.幹(w) or w
    if len(小) != len(大) or len(大) > 2 or (len(大) == 2 and (len(大[0]) > 1 or 幹(小[0][-1]) != 幹(大[0][0]))):
        return -1
    甲, 乙 = (小[-1], 大[-1])
    if not 甲 or not 乙 or [*map(幹, 甲)] == [*map(幹, 乙)]:
        return -1
    if [*map(幹, 甲)][-len(乙):] == [*map(幹, 乙)]:
        return 1
    if len(乙) > 1:
        return -1
    值 = max((集合.屬於(w, 乙[0], 用候選=False)['值'] or 0 for w in 甲), default=0) if len(大) == 2 else 集合.屬於(甲[-1], 乙[0], 用候選=False)['值']
    return 1 if 值 == 1 else 0 if 值 == 0 else -1

def _做了好幾種(事們, 要, 看) -> list:
    if 要[0] != '做量' or str(要[6]) != 'x' or len(要) > 7:
        return 事們

    def 拆(f):
        動, _, 樣 = str(f[4]).partition('·')
        return (看.原形(動.lower()), 樣) if f[3] == '外' else (看.原形(str(f[4]).lower()), f[5])
    動, 問 = 拆(要)
    們 = [f for f in 事們 if f[0] == '做量' and f[3] == 要[3] and (拆(f)[0] == 動) and (要[3] != '外' or 看.原形(str(f[5]).lower()) == 看.原形(str(要[5]).lower()))]
    if len(們) < 2 or any((not re.fullmatch('\\d+', str(f[6])) or len(f) > 7 for f in 們)) or any((_單位(f[5])[0] in ('時', '長') for f in (*們, 要))) or any((f[0] == '份' for f in 事們)):
        return 事們
    樣們 = [str(拆(f)[1]).lower() for f in 們]
    if 要[3] == '外' and (not 問) and (樣們.count('') == 1) and (len(看.在哪(們[樣們.index('')])) == 1):
        樣們[樣們.index('')] = '·'.join(看.在哪(們[樣們.index('')]))
    if len({*樣們}) < len(樣們) or '' in 樣們 or any(({'both', 'all'} & {*w.split('·')} for w in 樣們)):
        return 事們
    算 = [1 if 要[3] == '外' and (not 問) else _是那種(w, 問) for w in 樣們]
    if -1 in 算 or 算.count(1) < 2:
        return 事們
    在 = [f for f, k in zip(們, 算) if k == 1]
    合 = ['做量', f'{在[0][1]}合', 在[0][2], *要[3:6], str(sum((int(f[6]) for f in 在)))]
    看.抄來源(在[0], 合, 看.角色(在[0]))
    看.源們[合[1]] = [*看.源們[合[1]], *(x for f in 在[1:] for x in 看.源們[f[1]][6:])]
    看.弄完了 = {*getattr(看, '弄完了', ()), *(f[1] for f in 們)}
    return [合 if f is 在[0] else f for f in 事們 if not any((f is g for g in 在[1:]))]

def _說了一個月幾天(事們, 要, 看) -> tuple:
    說的 = [(看.叫(f[4]).lower().rstrip('s'), f) for f in 看.帳.事實 if f[0] == '率' and len(f) > 6 and (f[4] in 看.提過) and (f[5] in 看.提過) and (看.叫(f[5]).lower() in ('day', 'days')) and re.fullmatch('\\d+', str(f[6])) and (_單位(看.叫(f[4]))[0] == '時')]
    幾天 = dict(說的)
    if not 幾天 or not _兩把尺([*事們, *看.同問, 要]):
        return (事們, 要)
    if any((int(f[6]) <= 0 or f[6] != 幾天[名][6] for 名, f in 說的)):
        raise 分不清('一個月幾天，說的不一樣，或說的不是真的')
    問月 = 幾天.get(str(要[5]).lower().rstrip('s')) if 要[0] == '做量' and str(要[6]) == 'x' else None

    def 換(f):
        f = list(f)
        if 問月:
            月, 幾 = (看.叫(問月[4]).lower().rstrip('s'), int(問月[6]))
            if f[0] == '做量' and str(f[5]).lower() in ('day', 'days') and (str(f[6]) != 'x'):
                f[5:7] = [月 + 's', str(F(str(f[6])) / 幾)]
            elif f[0] == '做率' and str(f[6]).lower() == 'day' and (str(f[7]) != 'x'):
                f[6:8] = [月, str(F(str(f[7])) * 幾)]
            return f
        if f[0] == '做量' and (g := 幾天.get(str(f[5]).lower().rstrip('s'))) and (str(f[6]) != 'x'):
            f[5:7] = ['days', str(F(str(f[6])) * int(g[6]))]
        elif f[0] == '做率' and (g := 幾天.get(str(f[6]).lower().rstrip('s'))) and (str(f[7]) != 'x'):
            f[6:8] = ['day', str(F(str(f[7])) / int(g[6]))]
        return f
    看.同問 = [換(f) for f in 看.同問]
    return ([換(f) for f in 事們 if f[1] not in {g[1] for g in 幾天.values()}], 換(要))

def _一天():
    return _換成('day')[1]

def _同一句的(們, 看) -> bool:
    import 螺旋語 as 語
    原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
    句 = {原.get(x[1:].split('.')[0]) for t in 們 for x in t.哪幾筆}
    return len(句) == 1 and None not in 句

def _也說了那裡有(f, 看) -> bool:
    import 螺旋語 as 語
    這 = int(f[1][1:].split('.')[0])
    數 = lambda g: str(g[6] if g[0] == '移轉' else g[5])
    說 = lambda d, 下: f[4].split('·')[0] in d['原句'].split() or (下 > 這 and str(d['補的']).startswith(f'值={f[6]}@'))
    return any((any((g[0] in ('量', '移轉') and g[1].split('.')[0] == f'S{下}' and (數(g) == str(f[6])) for g in 看.帳.事實)) and any((d['號'] == str(下) and 說(d, 下) for d in 語.取欄(看.帳.行們, '拆'))) for 下 in (這 + 1, 這 - 1)))

def _單位(字):
    w = 字.lower().rstrip('.').removesuffix('·together')
    for x in (w, w[:-1] if w.endswith('s') else w):
        if (有 := _換成(x)):
            return 有[:2]
    if w == '$':
        return ('dollar', F(1))
    頭, of, 裡 = w.partition('·of·')
    if of:
        種 = _單位(頭)[0]
        return ((頭 if 種 in ('長', '時') else 種) + of + 裡, F(1))
    import 詞形通用
    return (next((l for 性, l, _ in 詞形通用.讀法們(w) if 性 == 'n'), w[:-1] if re.search('[^s]s$', w) else w), F(1))

def 是哪種單位(字: str, 連大小=False):
    return _單位(字) if 連大小 else _單位(字)[0]

def _那群在做的(要, 事們, 看) -> str:
    import 螺旋語 as 語
    from 基本.查 import 用處的字
    帳, 名 = (看.帳, _單位(要[5].split('·')[-1])[0])
    事們 = [看.換(g, 帳.填) for g in 帳.事實]
    處們 = {(帳.填.get(g[5], g[5]), g[3]) for g in 事們 if g[0] == '做' and _同動作({g[4].lower()}, {要[4].lower()}) and (_單位(看.叫(g[3]).split()[-1])[0] == 名) and any((f[0] == '量' and f[1].split('.')[0] == g[1].split('.')[0] and ((f[3], f[4]) == (帳.填.get(g[5], g[5]), g[3])) for f in 事們))}
    if len(處們) != 1:
        return ''
    處, 誰 = 處們.pop()
    問 = next((d['原問句'] for d in 語.取欄(帳.行們, '問法')), '').lower()
    早 = any((w in 問 for w in (*用處的字('一開始'), 'at first', 'at the start', 'at the beginning', 'to begin with')))
    return f"{處}.{誰}@{('t0' if 早 else 要[2])}"

class 趟:

    def __init__(self, 號, 主, 類):
        self.號, self.主, self.類, self.量, self.速, self.同長, self.加, self.差, self.流, self.地, self.動, self.每時, self.比, self.花, self.週幾, self.週數, self.每個 = (號, 主, 類, {}, None, None, [], None, None, set(), set(), None, None, False, None, None, None)
        self.共 = {}
        self.哪幾筆 = set()
        self.再 = 0
        self.一起做 = None
        self.合組 = None
        self.段, self.回程, self.接 = (0, False, False)
        self.接著 = False
        self.不付薪 = False
        self.通用速 = set()
        self.付薪 = False

    def 有(self, 種):
        return 種 in self.量 or (種 == self.同長 and 種 == '長')

def _英制公制(字, 事們) -> str:

    def 制(w):
        w = w.lower().rstrip('.')
        return next((有[2] for x in (w, w[:-1]) if (有 := _換成(x))), None) or None
    有 = {x for f in 事們 if f[0] in ('做量', '做率') for x in ({'英制'} if f[5].lower() == 'mph' else {制(f[5])}) if x}
    問 = '英制' if 字.lower() == 'mph' else 制(字)
    return '英里和公里怎麼換，題目沒說' if 問 and 有 and (有 != {問}) else ''

def _有一段沒說多久(t, 事們, 看) -> bool:
    排 = []
    for f in 事們:
        if f[1] in t.哪幾筆 and f[0] in ('做量', '做率') and (str(f[6]) != '0') and ((位 := next((int(p) for 格, p, _ in 看.文們(f) if 格 == '值' and str(p).isdigit()), None)) is not None):
            排.append((位, '久' if f[0] == '做率' or _單位(f[5])[0] == '時' else str(f[5]).lower()))
    單們 = [k for _, k in 排 if k != '久']
    if len(單們) < 2 or len({*單們}) != 1 or (not any((k == '久' for _, k in 排))):
        return False
    串 = ''.join(('久' if k == '久' else '幾' for _, k in sorted(排)))
    return bool(re.search('久久*幾(?!久)', 串) if 串[0] == '幾' else re.search('幾幾', 串))

def _同一種做(甲, 乙, 主: str, 看) -> bool:
    甲, 乙 = ({看.原形(w.split('·')[0]) for w in x} for x in (甲, 乙))
    if (x := 看.提過.get(主)) and x.類 in ('人', '一群人', '動物'):
        return 甲 == 乙 or {'work'} in (甲, 乙)
    from 時間速度讀者 import _表
    return 甲 == 乙 or (not {'use', 'spend', 'take', *_表['持續']} & (甲 | 乙) and _同動作(甲, 乙))

def _問最後一段(看) -> bool:
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    return any((a in ('last', 'final') and '一段路' in 字的用處(b) for d in 語.取欄(看.帳.行們, '問法') for 字們 in [re.findall('[a-z]+', d['原問句'].lower())] for a, b in zip(字們, 字們[1:])))

def _是一趟(字) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('travel.n.01', 'journey.n.01') for s in wn.synsets(字.split()[-1].lower(), 'n')[:3] for p in s.hypernym_paths() for h in p)) or _是運動(字.split()[-1].lower())

def 是整件工作(字: str) -> bool:
    from 基本.查 import 字的用處
    return '整件工作' in 字的用處(字.split()[-1].lower()) if 字 else False

def 是一趟(字: str) -> bool:
    return _是一趟(字)

def _沒說多久的那件(事們, 要, 看) -> tuple:
    import 詞形
    from 概念.時刻和編號 import 字們
    if 要[0] != '做量' or str(要[6]) != 'x' or _單位(要[5])[0] != '時' or (看.原形(str(要[4])) != 'take') or 看.同問 or ('合計' in 看.角色(要)):
        return (事們, 要)
    組 = {}
    for f in 事們:
        if f[0] == '做量' and re.fullmatch('[\\d./]+', str(f[6])):
            組.setdefault(f[1].split('.')[0], []).append(f)
    沒說 = [g for g in 組.values() if not any((_單位(f[5])[0] == '時' for f in g))]
    if len(沒說) != 1 or len(沒說[0]) != 1:
        return (事們, 要)
    那 = 沒說[0][0]
    原 = lambda w: 詞形.動詞原形(w) or w
    同樣 = [g for g in 組.values() if g is not 沒說[0] and any((_單位(f[5])[0] == '時' for f in g)) and any((f[3] == 那[3] and 原(f[4]) == 原(那[4]) and (f[5].rstrip('s') == 那[5].rstrip('s')) for f in g))]
    叫 = 看.叫(要[3]).lower().split() if 要[3] in 看.提過 else []
    說的是他 = 要[3] == 那[3] or (叫 and 'first' not in 叫 and (_是一趟(叫[-1]) or 叫[-1] in 字們('那件事的叫法')))
    if not 同樣 or len(組) != len(同樣) + 1 or (not 說的是他):
        return (事們, 要)
    import 數詞
    序 = [數詞.第幾[w] for w in 叫 if w in 數詞.第幾]
    if 序 and [*組.values()].index(沒說[0]) + 1 != 序[0]:
        raise 分不清(題目沒說(f'第 {序[0]} 次做了多少，沒說'))
    看.同問 = [那]
    return ([f for f in 事們 if f is not 那], [*要[:3], 那[3], 那[4], 要[5], 要[6]])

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

def 每幾(f):
    import 數
    幾 = lambda 字: F(str(數.吃數(字)[0].值)) if 字 else F(1)
    return 幾(性質(f).get('每幾')) / 幾(性質(f).get('幾次'))
_每幾 = 每幾

def 哪件事(字: str) -> str:
    return re.sub('(?i) (?:an?|the)(?= )', '', 字).replace(' ', '·')

def _同動作(甲, 乙) -> bool:
    import 詞形
    from 時間速度讀者 import _表
    甲, 乙 = ({_表['帶著東西的動作'].get(w, w) for w in x} for x in (甲, 乙))
    全甲, 全乙 = ({y for w in x for y in (詞形.動詞原形(w) or w, w)} for x in (甲, 乙))
    甲, 乙 = ({詞形.動詞原形(w) or w for w in x} for x in (甲, 乙))
    通 = {*_表['同一個動作都算'], *_表['持續'], *_表['開始'], 'distance', 'speed'}
    return not 甲 or not 乙 or bool(全甲 & 全乙) or (甲 <= 通) or (乙 <= 通) or _都是做出來(甲, 乙, {*_表['做出東西的通稱']})

def 同動作(甲, 乙) -> bool:
    return _同動作(甲, 乙)

def _都是做出來(甲: set, 乙: set, 通稱: set) -> bool:
    from 詞網帳 import wn
    做出 = lambda w: any((h.name() in ('make.v.03', 'produce.v.02') for s in wn.synsets(w, 'v')[:3] for 路 in s.hypernym_paths() for h in 路))
    return any((泛 <= 通稱 and all(map(做出, 專)) for 泛, 專 in ((甲, 乙), (乙, 甲))))

def _沒說怎麼走(t) -> set:
    import 詞形
    from 時間速度讀者 import 做出通稱
    return set() if t.類 == '走' and t.動 and all((做出通稱(詞形.動詞原形(w) or w) for w in t.動)) else t.動

def _怎麼做都算(w: str) -> bool:
    from 時間速度讀者 import _表
    from 詞網帳 import wn
    return w in _表['同一個動作都算'] or not wn.synsets(w, 'v')

def _是運動(w: str) -> bool:
    from 詞網帳 import wn
    身 = {'walk.v.01', 'run.v.01', 'swim.v.01', 'bicycle.v.01', 'hike.v.01', 'row.v.01', 'skate.v.01', 'ski.v.01', 'dance.v.02', 'trot.v.01', 'climb.v.01'}
    return any((h.name() in 身 for s in wn.synsets(w, 'v')[:4] for 路 in s.hypernym_paths() for h in 路))

def 是運動(w: str) -> bool:
    return _是運動(w)

def _在上班(快, 甲, 乙) -> bool:
    import 詞形
    from 時間速度讀者 import 是在做工
    甲, 乙 = ({詞形.動詞原形(w) or w for w in x} for x in (甲, 乙))
    return bool(快) and 快[0] == '長' and any((是在做工(工) and any(map(_是運動, 動)) for 工, 動 in ((甲, 乙), (乙, 甲))))

def _同一件(甲, 乙) -> bool:
    import 詞形
    原 = lambda x: {詞形.動詞原形(w) or w for w in x}
    return bool(原(甲) & 原(乙)) or 原(乙) <= {'spend', '花'}

def _又說一次(f, 事們, 角色) -> bool:
    if f[0] != '比做量' or f[3] == f[5] or {'再多', '再少'} & {*性質(f)} or (not re.fullmatch('-?[\\d./]+', str(f[8]))):
        return False
    import 詞形
    from 事實_比較 import 化
    原 = lambda w: 詞形.動詞原形(w) or w
    誰的 = lambda 誰: [g for g in 事們 if g[0] == '做量' and g[3] == 誰 and (原(g[4]) == 原(f[4])) and re.fullmatch('[\\d./]+', str(g[6])) and (_單位(g[5])[0] == _單位(f[6])[0])]
    甲們, 乙們, (型, 值), 倍 = (誰的(f[3]), 誰的(f[5]), 化(*f[7:9]), _單位(f[6])[1])
    if len(甲們) != 1 or len(乙們) != 1 or {'另次', '接著', '再來'} & set(角色(甲們[0]).split('·')):
        return False
    甲, 乙 = (F(g[6]) * _單位(g[5])[1] for g in (甲們[0], 乙們[0]))
    return 甲 == (乙 + F(值) * 倍 if 型 == '差' else 乙 * F(值))

def 單位長時(字) -> tuple:
    return _單位(字)

def 配趟(事們, 角色) -> list:
    if _兩把尺(事們):
        raise 分不清('月、年和天、週一起算，一個月幾天沒說')
    事們 = [f for f in 事們 if not _又說一次(f, 事們, 角色)]
    from 概念 import 幾段路
    趟們 = []

    def 開(主, 類):
        趟們.append(趟(len(趟們) + 1, 主, 類))
        return 趟們[-1]
    組們 = []
    for f in 事們:
        if f[0] == '比做量':
            組們.append(((f[1], f[3], f[4]), [(f, ['比'])], {'比'}))
        elif f[0] == '做流' and 組們 and (組們[-1][2] == {'比'}) and (組們[-1][0][1:] == (f[3], f[4])) and (組們[-1][0][0].split('.')[0] == f[1].split('.')[0]):
            組們[-1][1].append((f, 角色(f).split('·')))
        elif f[0] in _趟的:
            角, 鍵 = (角色(f).split('·'), (f[1].split('.')[0], f[3], 幾段路.第幾(角色(f)) or f[4]))
            種 = '流' if f[0] == '做流' else '速' if f[0] == '做率' else _單位(f[5])[0]
            末 = 組們[-1] if 組們 and 組們[-1][0] == 鍵 else None
            地們 = [{x for x in r if x[:1] == '地'} for r in (角, 末[1][-1][1])] if 末 and 種 in 末[2] else [0, 0]
            又一個速度 = 末 and 種 == '速' and ('速' in 末[2]) and (角[0] == '走' == 末[1][-1][1][0])
            if not 末 or 又一個速度 or (all(地們) and 地們[0] != 地們[1]) or ('另次' in 角) or ('加上' not in 角 and any((x in 角 and (x not in 末[1][-1][1] or 種 in 末[2]) for x in ('接著', '再來')))):
                末 = (鍵, [], set())
                組們.append(末)
            末[1].append((f, 角))
            末[2].add(種)
    for i, (鍵, 組, _) in enumerate(組們):
        if i and 組[0][1][0] == '連停' and (組們[i - 1][0][0] == 鍵[0]) and (組們[i - 1][1][0][1][0] == '其中停'):
            組們[i - 1:i + 1] = (組們[i], 組們[i - 1])
    for i, (鍵, 組, 種們) in enumerate(組們[:-1]):
        if 種們 == {'時'} and 組們[i + 1][0][0] == 鍵[0] and (組們[i + 1][0] != 鍵) and (同 := next((g for g in 組們[i + 2:] if g[0] == 鍵 and '時' not in g[2]), None)):
            同[1][:0] = 組
            同[2].add('時')
            種們.clear()
    組們 = [g for g in 組們 if g[2]]
    流們 = {}
    晚 = []
    含停 = {}
    for (句, 主, 動), 組, _ in 組們:
        if 組[0][0][0] == '比做量':
            if _比誰那趟(趟們, 組[0][0]):
                _比一趟(趟們, 組[0][0], 開, 組[1:])
            else:
                晚.append(組[0][0])
                流們[組[0][0][1]] = 組[1:]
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
            if f[0] == '做量' and isinstance(_值(f[6]), str) and (_值(f[6]) != 'x'):
                continue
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
        if (這段們 := 幾段路.配(趟們, 組, 主, 新, 速, 開, 事們, 角色)):
            for t in 這段們:
                t.哪幾筆 |= {f[1] for f, _ in 組}
                t.量.update(新)
                t.速, t.每時 = (速, 每時) if 速 else (t.速, t.每時)
            continue
        接著, 回程, 再來 = (any(('接著' in r for _, r in 組)), any(('回程' in r for _, r in 組)), any(('再來' in r for _, r in 組)))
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
            t = 開(主, '停' if 類 == '停' else '事')
            t.量.update(新)
            t.哪幾筆 |= {f[1] for f, _ in 組}
            t.動.add(動.lower())
            t.接著 = any(('接著' in r for _, r in 組))
            t.不付薪 = any(('不付薪' in r for _, r in 組))
            t.付薪 = any(('付薪' in r and '不付薪' not in r for _, r in 組))
            continue
        地 = {x for _, r in 組 for x in r if x[:1] in ('地', '事')}
        短 = any((isinstance(v, F) and v < _一天() for v in [新.get('時'), *(t.量.get('時') for t in 同人 if t.速 is None)]))
        花 = any(('花' in r for _, r in 組))

        def 不能乘(t):
            時 = 新.get('時') if '時' in 新 else t.量.get('時')
            return isinstance(時, F) and 時 < _一天() and ((每時 or t.每時) == _一天()) or _在上班(速 or t.速, t.動, {動.lower()})

        def 做完了(t):
            時 = t.量.get('時')
            if t.速 and isinstance(t.速[1], F) and isinstance(t.量.get(t.速[0]), F) and (not 速) and ('時' in 新):
                return True
            return bool(t.速 and isinstance(t.速[1], F) and isinstance(時, F) and (not t.週幾) and (not 速) and isinstance(新.get(t.速[0]), F) and (新[t.速[0]] != t.速[1] * 時))
        自己一句 = {f[1].split('.')[0] for f, _ in 組}
        缺 = [t for t in 同人 if not 做完了(t) and (not 不能乘(t)) and (_同一件 if 花 or t.花 else _同動作)(t.動, {動.lower()}) and (not (短 and '工時' in {(t.速 or [0])[0], (速 or [0])[0]})) and (not (地 and t.地 and (地 != t.地))) and (not set(新) & set(t.量)) and (not (速 and t.速)) and (not (回程 or 接著 or (再來 and 動.lower() not in t.動))) and (速 or t.速 or t.量)]
        if 缺 and len(新) + bool(速) == 1 and (not 流 or (速 and all((not t.流 and (not t.速) and (set(t.量) == {'時'}) for t in 缺)))):
            中 = [next((t for t in reversed(缺) if t.主 == p), None) or 開(p, '走' if 類 == '走' else '做') for p in 人們]
            if set(新) == {'時'} and len(人們) == 1 and (len(缺) > 1) and all((t.速 and t.每時 == _一天() for t in 缺)):
                中, 地 = (缺, set())
            if 速 and 速[0] == '長' and (not 新) and (len(人們) == 1) and 自己一句 and (len(缺) > 1) and (len(缺) == len(同人)) and all((set(t.量) == {'長'} for t in 缺)):
                中 = 缺
        else:
            中 = [開(p, '走' if 類 == '走' else '做') for p in 人們]
            for t in 中:
                前 = [o for o in 同人 if o.主 == t.主]
                if 回程 and 前:
                    t.同長 = '長'
                    t.量['長'] = f'段{前[-1].號}長'
                elif not 速 and (not (再來 and (not any(('照舊' in r for _, r in 組))))) and (set(新) == {'時'}) and 前 and 前[-1].速 and (not 不能乘(前[-1])) and _同動作(前[-1].動, {動.lower()}):
                    t.速 = 前[-1].速
                elif not 速 and set(新) == {'長'} and 前 and 前[-1].通用速 and 前[-1].速 and _同動作(前[-1].動, {動.lower()}):
                    t.速, t.通用速 = (前[-1].速, {*前[-1].通用速})
                    t.哪幾筆 |= t.通用速
        for t in 中:
            if 速 and (not 新) and 自己一句 and (not {x.split('.')[0] for x in t.哪幾筆} & 自己一句):
                t.通用速 = {f[1] for f, _ in 組}
            t.回程, t.接 = (t.回程 or 回程, t.接 or 回程 or 接著 or 再來)
            t.哪幾筆 |= {f[1] for f, _ in 組}
            t.量.update(新)
            t.共.update({k: 句 for k in 新} if len(人們) > 1 else {})
            if len(人們) > 1 and any(('合計' in r and (not (類 == '走' and '一起' in r)) for _, r in 組)):
                t.合組 = frozenset(人們)
            if len(人們) > 1 and 類 == '做' and set(新) - {'時'}:
                t.一起做 = frozenset(人們)
            t.地 |= 地
            t.花 |= 花
            t.週幾, t.週數 = (週幾 or t.週幾, 週數 or t.週數)
            t.動.add(動.lower())
            t.速, t.每時, t.每個 = (速, 每時, 每個) if 速 else (t.速, t.每時, t.每個)
            t.流 = 流 or t.流
            for 那速, _ in 別速:
                又 = 開(t.主, t.類)
                又.速, 又.每時, 又.動, 又.地, 又.哪幾筆, 又.週幾, 又.週數, 又.量 = (那速, t.每時, {*t.動}, {*t.地}, {*t.哪幾筆}, t.週幾, t.週數, {k: v for k, v in t.量.items() if k == '時'})
    for i, t in enumerate(趟們):
        前 = 趟們[i - 1] if i else None
        if t.類 == '停' and i == len(趟們) - 1 and any((w in ('take', 'takes', 'took') for w in t.動)) and 前 and (前.主 == t.主) and (前.類 in ('走', '做')) and 前.速 and (前.每時 == _一天()) and all((isinstance(x.量.get('時'), F) and x.量['時'] % _一天() == 0 for x in (前, t))) and (t.量['時'] < 前.量['時']) and (not 前.週幾):
            前.量['時'] -= t.量['時']
    for 全, 走 in 含停.values():
        候 = [t for t in 趟們 if t is not 走 and t.主 == 走.主 and (t.類 in ('走', '做')) and t.速 and ('時' not in t.量)]
        if '時' not in 走.量 and len(候) == 1:
            候[0].量['時'] = f'段{走.號}時'
    while 晚:
        f = next((f for f in 晚 if _比誰那趟(趟們, f)), 晚[0])
        晚.remove(f)
        _比一趟(趟們, f, 開, 流們[f[1]])
    for t in list(趟們):
        if t.週幾 and isinstance(t.量.get('時'), F):
            if not t.週數 and t.量['時'] > t.週幾 * _一天():
                raise 分不清('一週只做幾天，這段時間裡做了幾天沒說')
            t.量['時'] = t.週數 * _一天() * t.週幾 if t.週數 else t.量['時']
        if t.類 in ('走', '做') and t.速 and isinstance(t.量.get('時'), F) and (not any((t is x for g in 趟們 for x in g.加 or ()))):
            同主 = [o for o in 趟們 if o.主 == t.主 and o.類 in ('走', '做')]
            不付停 = [s for s in 趟們 if s.類 == '停' and s.不付薪 and (not s.接著) and (s.主 == t.主) and isinstance(s.量.get('時'), F) and (not any((s is x for g in 趟們 for x in g.加 or ())))]
            if len(同主) == 1 and 不付停:
                if sum((s.量['時'] for s in 不付停)) > t.量['時']:
                    raise 分不清(題目沒說('停的時間比這段時間還長'))
                全 = 開(t.主, '事')
                全.量['時'] = t.量.pop('時')
                全.加 = [t, *不付停]
    return 趟們
_每多久 = re.compile('(?i)mph|kph|/h|per|·(?:each|every|an?)·')

def _比誰那趟(趟們, f) -> list:
    _, _, _, _, 動, 乙, 單位 = f[:7]
    乙動 = 性質(f).get('事') or 動
    種 = _比哪種.get(單位.lower()) or ('速' if _每多久.search(單位) else _單位(單位)[0])
    return [t for t in 趟們 if t.主 == 乙 and t.類 in ('走', '做', '事', '停') and _同動作(t.動, {乙動.lower()}) and (種 in t.量 or (t.速 and t.速[0] == 種) or (種 == '速' and (t.速 or _多快(t))))]

def _多快(t):
    別 = [k for k in t.量 if k != '時']
    時 = t.量.get('時')
    return (別[0], t.量[別[0]] / 時) if len(別) == 1 and (not t.速) and isinstance(時, F) and (時 > 0) and isinstance(t.量[別[0]], F) else None

def _比一趟(趟們, f, 開, 流=()):
    _, 號, _, 甲, 動, 乙, 單位, 型, 值 = f[:9]
    乙動 = 性質(f).get('事') or 動
    倍 = F(1)
    if (種 := _比哪種.get(單位.lower())) is None:
        種, 倍 = ('速', None) if _每多久.search(單位) else _單位(單位)
    中 = _比誰那趟(趟們, f)
    if len(中) != 1 or '+' in 甲 + 乙:
        raise 分不清(f'{乙動} 了多少' + ('有好幾趟，不知道跟哪一趟比' if len(中) > 1 else '前面沒說') + f'，算不出 {動} 的')
    底 = 中[0]
    t = 開(甲, 底.類 if 底.類 in ('走', '做') else '做')
    t.動 = {動.lower()}
    if 種 == '速' and (not 底.速):
        if 型 != '倍' or __import__('事實_比物').再差(f) or 流:
            raise 分不清(f'{乙動} 多快，後面又加減，還不會')
        什麼, 多快 = _多快(底)
        t.速, t.每時 = ((什麼, 多快 * F(值)), 底.量['時'])
        t.動 |= {*底.動}
        return
    for g, _ in 流:
        t.流 = g
        t.哪幾筆 |= {f[1], g[1]}
    if 種 == '速':
        t.速 = (底.速[0], f'段{底.號}速比{t.號}')
        倍 = _速倍(單位) if 倍 is None else 倍
        t.每時 = 底.每時
    else:
        t.量[種] = '比'
    t.比 = (種, _名(底, 種), 型, F(值) * (倍 if 型 == '差' else 1))
    if (再 := __import__('事實_比物').再差(f)):
        t.再 = F(再) * (1 if 種 == '速' else 倍)

def _速倍(單位):
    w = 單位.lower()
    if w in ('mph', 'kph'):
        return _單位('mile' if w == 'mph' else 'km')[1] / _單位('hour')[1]
    上, 下 = (*(x.strip('·') for x in re.split('·(?:per|each|every|an?)·|per|/', w)[:2]), 'hour')[:2]
    return _單位(上)[1] / _單位(下)[1]

def 段名(t, 種):
    return _名(t, 種)

def _名(t, 種):
    return f'段{t.號}{種}'

def _哪種(d):
    return d.速[0] if d.速 else next((k for k in d.量 if k != '時'), None)

class _做(一種):
    有人在做 = True

    def 哪個動作(self, 參, 角色):
        return str(參[1]).strip('"')

    def 可寫(self, 文們):
        return {'無', *(w for 格, _, 字 in 文們 if 格 == '依' for w in (字.replace(' ', '·'), 哪件事(字))), *(['times'] if any((格 == '值' and 字.lower() in __import__('數詞').次數詞 for 格, _, 字 in 文們)) else ())}

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    @staticmethod
    def _做了什麼(f, 看) -> tuple:
        前 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] in ('做量', '做率', '比做量') and g[1] != f[1] and (g[2] <= f[2])]
        單 = [str(g[6] if g[0] == '比做量' else g[5]) for g in 前 if _同動作({str(g[4]).lower()}, {f[4].lower()})]
        單 = [x for x in 單 if x != '同' and (not x.startswith('空')) and (_單位(x)[0] != '時')]
        if 單 and len({_單位(x)[0] for x in 單}) == 1:
            return (單[-1], '前面做同一件事的那種')
        人 = 看.換(f[3], 看.帳.填)
        有 = {} if 單 else {看.帳.填.get(o, o): 1 for g in 看.帳.事實 if g[1] != f[1] for p, o in 看.帳格(看.換(g, 看.帳.填)) if 人 in 看.帳.可能是(p)}
        叫 = [看.叫(o) for o in 有 if o in 看.提過 and 看.提過[o].類 not in ('錢', '時間')]
        因 = f'{f[4]}了幾個什麼，沒說'
        if not 叫 and (not 單) and re.fullmatch('\\d+', str(f[6])):
            數過 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and g[2] <= f[2] and (g[0] not in ('做量',))]
            if len(數過) == 1 and 數過[0][0] == '量' and (數過[0][4] in 看.提過) and (看.提過[數過[0][4]].類 not in ('錢', '時間', '人', '一群人')) and re.fullmatch('\\d+', str(數過[0][5])) and (int(數過[0][5]) >= int(f[6])):
                return (看.叫(數過[0][4]).replace(' ', '·'), '前面只數過這一種')
        return (叫[0].replace(' ', '·'), '他手上只有這一種') if len(叫) == 1 else (None, 題目沒說(因) if 叫 else 因)

    @staticmethod
    def 扣過路長(看) -> bool:
        return any(('路長扣前面已走' in x for x in 看.帳.行們))

    def 補(self, 空, f, 看):
        字 = 空['原字'].split('@')[0].lower()
        if '一樣久' in 看.角色(f).split('·'):
            久們 = {str(F(str(g[6])) * _單位(g[5])[1]): (g[5], str(g[6])) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '做量' and g[1] != f[1] and (_單位(g[5])[0] == '時') and re.fullmatch('\\d+(?:[./]\\d+)?', str(g[6])) and (看.角色(g).split('·')[0] in ('走', '做', '停', '持續'))}
            if 空['代號'] in f[5:7]:
                return (next(iter(久們.values()))[f[5:7].index(空['代號'])], '前面說過的那段時間') if len(久們) == 1 else (None, 題目沒說('跟哪一段一樣久，前面說了不只一種' if 久們 else '一樣久，前面沒說多久'))
        if 空['缺'] == '數':
            if '整件' in 看.角色(f).split('·'):
                return ('1', '整件做完＝1')
            if '其餘' in 看.角色(f).split('·') and f[0] == '做量':
                種, 倍 = _單位(f[5])
                是數 = lambda v: bool(re.fullmatch('\\d+(?:[./]\\d+)?', str(v)))
                if 種 == '長':
                    全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
                    路們 = [(_單位(str(g[5])), F(str(g[6]))) for g in 全 if g[0] == '尺寸' and g[4] == '長' and (_單位(str(g[5]))[0] == '長') and 是數(g[6])]
                    if not 路們:
                        路們 = [(_單位(看.叫(g[4])), F(str(g[5]))) for g in 全 if g[0] == '目標' and g[5] != 'x' and (_單位(看.叫(g[4]))[0] == '長') and 是數(g[5])]
                    if not 路們:
                        from 概念.走一段 import 是路
                        路們 = [(_單位(str(g[6]).strip('"')), F(str(g[7]))) for g in 全 if g[0] == '量值' and g[3] in 看.提過 and 是路(看.提過[g[3]].字) and (_單位(str(g[6]).strip('"'))[0] == '長') and 是數(g[7])]
                        路們 = 路們 or [(_單位(str(g[5])), F(str(g[6]))) for g in 全 if g[0] == '離' and _單位(str(g[5]))[0] == '長' and 是數(g[6])]
                    if len(路們) == 1:
                        主 = 看.換(f, 看.帳.填)[3]
                        前 = [(_單位(str(g[5])), F(str(g[6]))) for g in 全 if g[0] == '做量' and g[1] != f[1] and (g[3] == 主) and (_單位(str(g[5]))[0] == '長') and 是數(g[6])]
                        if 前:
                            剩 = (路們[0][1] * 路們[0][0][1] - sum((v * u[1] for u, v in 前))) / 倍
                            if 剩 >= 0:
                                return (str(int(剩) if 剩.denominator == 1 else 剩), '路長扣前面已走')
            值 = 1 if 字 in ('a', 'an', 'each', 'every') or 字 in __import__('數詞').第幾 else F(1, 2) if 字.startswith('half') else F(時刻分(字), 60) if 字 in ('noon', 'midnight') else None
            return (str(值), f'{字}＝{值}') if 值 is not None else None
        if f[0] == '做量' and 空['代號'] == f[5]:
            return self._做了什麼(f, 看)
        if ' and ' in 空['原字']:
            號 = [next((h for h, x in 看.提過.items() if x.字.lower() == w), None) for w in 空['原字'].rpartition('@')[0].lower().replace(', and ', ' and ').replace(', ', ' and ').split(' and ')]
            return ('+'.join(號), '這句寫的兩個人') if all(號) else (None, f"{空['原字']} 對不到人")
        做的 = list(dict.fromkeys((x for g in reversed(看.帳.事實) if g[0] in _趟的 and g[1].split('.')[0] != f[1].split('.')[0] for x in 看.換(g[3], 看.帳.填).split('+') if x in 看.提過)))
        做的 = __import__('事實_水流').在走的(做的, f, 看)
        if 空['代號'] == f[3] and (not 字) and (not 做的) and (not any((x.類 == '人' for x in 看.提過.values()))):
            return ('無', '整題沒說是誰做的，誰做都一樣')
        if 空['代號'] == f[3] and (not 做的) and (字 == 'it'):
            from 概念.走一段 import 是路
            們 = [h for h, x in 看.提過.items() if x.類 not in ('單位', '時間', '錢', '人', '一群人') and (not 是路(x.字))]
            if len(們) == 1 and 看.角色(f).split('·')[0] == '走':
                return (們[0], '前面只有它會走，另外那個是路')
        if 空['代號'] != f[3] or not 做的:
            return None
        if 字 in ('they', 'both'):
            們 = 做的[:2] if 字 == 'both' else 做的
            return ('+'.join(們[::-1]), '前面在做這種事的那幾個') if len(們) > 1 else None
        if 字 and 字 != 'it':
            return None
        if not 字 and len(做的) > 1 and {'x', '-x'} & {str(v) for v in 攤(f[3:])}:
            return (None, '好幾個都在做，問的那句沒說是誰')
        return (做的[0], '前面在做這種事的那個')

    def 變成(self, f, 看):
        return [f]

    def 沒算到(self, f, 要, 看):
        if _乘好的(f, 看):
            return None
        import 文法部件
        動 = 看.原形(f[4].split('·')[0])
        if f[1] in getattr(看, '弄完了', ()):
            return None
        if any((g[1] == f'{f[1]}裡空' for g in getattr(看, '出', None) or ())):
            return None
        if f[0] == '做量' and __import__('事實_結果').算進去了(f, 要, 看):
            return None
        if f[1] in getattr(看, '率記', {}).get('分掉的做', ()):
            return None
        if f[0] == '做量' and f[1] in getattr(看, '當一共', ()):
            return None
        if f[0] == '做量' and str(f[5]).startswith('of·'):
            return f"{f[6]} {f[5].replace('·', ' ')} 是什麼的幾分之幾，還沒讀到"
        if f[0] == '做量' and '剩下' not in 看.問法 and (文法部件.動向(動) == '不動') and 文法部件.只是看想(動, f[5].replace('·', ' ')):
            return None
        if f[0] == '做量' and _也說了那裡有(f, 看):
            return None
        if any((g[0] == '量' and g[1] == f[1] + '96' and (看.源們[g[1]][2] == '整理_多重') for g in 看.帳.事實)):
            return None
        if any((f[1] in d['從'].split() and any((x.startswith(f"(移轉 {d['號']} ") for x in 看.帳.行們)) for d in __import__('螺旋語').取欄(看.帳.行們, '衍生'))):
            return None
        if 要[0] == '量' and 動 in {w for k in ('一定是存進去', '一定是拿回來') for w in __import__('載入').表('概念/行成事實_放著.json')[k]} and (f[0] != '做流') and any((g[0] == '做流' and g[3:5] == f[3:5] and ('外' in g[6:8]) for g in 看.事們)) and any((g[0] == '做量' and g[3:5] == f[3:5] for g in 看.事們)):
            return f'{f[4]} 了幾次，說不準'
        import 是誰的
        問剩幾個 = '剩下' in 看.問法 and '·別的' not in str(要)
        if 問剩幾個 and f[0] == '做量' and (f[5].lower() == 'them'):
            return f'{f[4]} 的那些算不算進手上有的，沒說'
        if (弄過 := _弄完就不是了(f, 要, 看)):
            return 弄過
        if not 問剩幾個 and __import__('移轉讀者').動作類(動) != '放' and 是誰的.弄的是手上的(f, 看) and (看.原形(str(要[4]).split('·')[0]) != 動):
            return None
        if 要[0] == '目標' and (動 == 看.原形(str(要[6])) or (要[6] == '有' and f[0] == '做量' and any((g[0] == '目標' and g[1] != 要[1] and (g[3] == 要[3]) and (看.原形(str(g[6])) == 動) for g in 看.事們)))):
            return None
        流 = next((g for g in 看.事們 if g[0] == '做流' and g[3:5] == f[3:5]), None)
        from 基本.共用 import 表 as 登記表
        import 螺旋語 as 語
        if 流 and any(({w.strip('.,').lower() for w in x.rpartition('｜')[2].split()} & {*登記表()['關著的']} for x in 看.帳.行們 if 語.種類(x) == '不懂')):
            return '說了有東西關著，哪一邊沒在流還不會分'
        if 流 and 要[0] == '量' and (要[3] not in (*流[6:8], '外', '那裡')) and (要[4] in 看.提過) and (看.叫(f[3]).lower() in 看.叫(要[4]).lower().split()):
            return f'{看.叫(f[3])} 是不是 {看.叫(要[3])} 裡的，沒說'
        if 要[0] == '移轉' and str(要[6]) == 'x' and (f[0] == '做率') and (f[3] in 要[3:5]) and (動 == 看.動詞(要)) and (_單位(f[5])[0] == _單位(看.叫(要[5]))[0]) and (not any((g[0] == '做流' and g[3:5] == f[3:5] for g in 看.事們))):
            return f'每 {f[6]} {f[4]} 的還沒算進去'
        種 = None if f[0] == '做流' else _單位(f[5])[0]
        if 種 in (None, '長', '時') or 看.角色(f).startswith('鐘點') or 要[0] in _趟的 or any((g[0] == '做流' and g[3:5] == f[3:5] for g in 看.事們)):
            return None
        if 要[0] == '移轉' and str(要[6]) == 'x' and any((g[0] == '移轉' and str(g[6]).isdigit() and (看.動詞(g) == 看.動詞(要)) and (g[3:6] == 要[3:6]) for g in 看.事們)):
            return None
        東西格 = {'量': 4, '移轉': 5, '率': 5}.get(要[0], 3) if f[0] == '做量' else 3
        格 = {x for v in 攤(要[東西格:]) for x in str(v).split('@')[0].split('.')}
        名們 = {_單位(w)[0] for x in 格 if x in 看.提過 for w in 看.提過[x.split('·')[0] if x.split('·')[0] in 看.提過 else x].字.split()}
        from 大類小類 import _是一種
        return f'{f[4]} 的 {f[5]} 算不算進手上有的，沒說' if {種, *(_單位(x)[0] for x in (f[5].split('·')[0], f[5].split('·')[-1]))} & 名們 or (要[0] == '量' and any((_是一種(種, w) for w in 名們))) else None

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
                if d.再:
                    量[f'{_名(d, 種)}份'] = None
                    簿.寫('比較', None, 0, f'{_名(d, 種)}份', 底, '公尺', 型, 值)
                    底, 型, 值 = (f'{_名(d, 種)}份', '差', d.再)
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

def _多少的單位(要, 事們, 看) -> list:
    if 要[0] != '做量' or str(要[5]).lower() not in ('dollars', 'dollar'):
        return 要
    問 = ' '.join((d['原問句'] for d in 語.取欄(看.帳.行們, '問法'))).lower()
    做的 = {str(f[5]) for f in 事們 if f[0] in ('做量', '做率') and f[3] == 要[3] and (f[1] != 要[1]) and _同動作({f[4].lower()}, {要[4].lower()}) and (_單位(f[5])[0] != '時')}
    if 'how much' not in 問 or {'dollar', 'dollars', 'money', 'cost', '$'} & {*問.rstrip('?').split()} or len(做的) != 1 or (not __import__('事實_進出').是容量(_單位((單 := 做的.pop()))[0])):
        return 要
    return [*要[:5], 單, *要[6:]]

def _問那幾個(要, 事們, 看) -> list:
    import 接基本行
    import 同名
    多們 = lambda 號, 句: {x.多 for n, 們 in 看.帳.提到們 if n == 句 for x in 們 if x.號 == 號}
    句號 = lambda f: int(f[1][1:].split('.')[0])
    p = 要[3]
    if p not in 看.提過 or True not in 多們(p, 句號(要)) or _單位(要[5])[0] == '時':
        return 要
    做的 = [f for f in 事們 if f[0] in ('做量', '做率', '比做量') and f[3] in 看.提過 and _同動作({f[4].lower()}, {要[4].lower()})]
    底 = 同名.底名(看.提過[p].字)
    們 = [x for x in 看.提過.values() if (同名.底名(x.字) == 底 or (not x.多 and any((f[3] == x.號 for f in 做的)) and (同名.底名(x.字).split()[-1] == 底))) and (x.號 != p or any((f[3] == p for f in 做的)))]
    空們 = {x[3].rpartition('@')[0].lower() for x in (行.split('｜') for 行 in 看.帳.行們 if 行.startswith('空｜')) if x[1] in 看.帳.填 and x[3]}
    們 = [x for x in 們 if any((f[3] == x.號 for f in 做的)) or x.字.lower() not in 空們]
    if len(們) < 2 or any((True in 多們(f[3], 句號(f)) for f in 做的 if f[3] == p)) or (not all((any((f[3] == x.號 for f in 做的)) for x in 們))):
        return 要
    行 = 接基本行.基本行(next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), ''))
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    幾 = {{'both': '2'}.get(n['值'], n['值']) for n in 語.取欄(行, '數') if n['跟'] in 詞 and 同名.底名(詞[n['跟']]['原形']) == 底 and (n['值'] != 'x')}
    return [*要[:3], '+'.join((x.號 for x in 們)), *要[4:]] if 幾 <= {str(len(們))} else 要

def 問做出幾個(事們: list, 要, 看) -> list:
    from 基本.查 import 動作類
    if 要[0] != '移轉' or 要[3] != '外' or 要[6] != 'x' or (要[5] not in 看.提過) or (動作類(看.動詞(要)) != '做出') or any((f[0] in ('量', '移轉', '取分', '做流') and 要[5] in f[3:6] for f in 事們)):
        return 要
    率們 = [f for f in 事們 if f[0] == '做率' and _單位(f[5])[0] == _單位(看.叫(要[5]))[0]]
    誰們 = list(dict.fromkeys((f[3] for f in 率們)))
    return ['做量', *要[1:3], '+'.join(誰們), 率們[0][4], 率們[0][5], 'x'] if 率們 and len({tuple(f[4:6]) for f in 率們}) == 1 and (not any(('空' in str(x) for x in 誰們))) else 要

def _乘好的(f, 看) -> bool:
    return f[1] in 看.源們 and 看.源們[f[1]][2] == '整理每人做的'

def _一隻或一群(要, 事們, 看) -> tuple:

    def 多(號, 句號):
        return next((x.多 for n, 們 in 看.帳.提到們 if n == 句號 for x in 們 if x.號 == 號), None)
    句號 = lambda f: int(f[1][1:].split('.')[0])
    if any((f[1] in 看.__dict__.get('乘過幾隻', ()) for f in 事們)):
        return ('1', '')
    問的 = 多(要[3], 句號(要))
    問的 = 問的 if 問的 is not None or not _問的是他們(要, 看) else 看.提過[要[3]].類 != '組織' if 要[3] in 看.提過 else True
    if 問的 is None and '沒寫誰做' in 看.__dict__:
        問的 = any((f[0] == '量' and f[4] == 要[3] for f in 事們)) or None
    說們 = [f for f in 事們 if f[0] in ('做量', '做率') and f[3] == 要[3] and _同動作({f[4].lower()}, {要[4].lower()})]
    率們 = [f for f in 說們 if f[0] == '做率']
    if 問的 is None or not 說們 or {True if _乘好的(f, 看) else 多(f[3], 句號(f)) for f in 說們} <= {問的, None}:
        return ('1', '')
    名 = 看.叫(要[3])
    幾們 = [f for f in 事們 if f[0] == '量' and f[4] == 要[3]]
    動過 = any((f[0] == '移轉' and f[5] == 要[3] for f in 事們))
    if 問的 and len(率們) == 1 and all((f in 率們 or _單位(f[5])[0] == '時' for f in 說們)) and (len(幾們) == 1) and (not 動過) and (_值(幾們[0][5]) is not None):
        if (份 := next((f for f in 看.帳.事實 if f[0] == '份' and f[4] == 要[3]), None)):
            return (None, 題目沒說(f'{名} 有幾個是 {看.叫(份[5])}，那幾個做不做，沒說'))
        看.記下(f'{名} 有 {幾們[0][5]} 個一起做', f'算進去 {幾們[0][1]}：一個做的乘上去')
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

def _好幾種各幾隻(self, 要, 事們, 看, 找):
    們 = [p for p in 要[3].split('+') if p != '無']
    if len(們) < 2 or _單位(要[5].split('·')[0])[0] == '時':
        return None
    要們 = [[*要[:3], p, *要[4:]] for p in 們]
    import 句子成分
    每個說 = lambda p: any((w.lower() in 用處的字('每一個') and 位 < 主位 for f in 事們 if f[0] in ('做量', '做率') and f[3] == p for 主位 in [next((q for 格, q, _ in 看.文們(f) if 格 == '主'), 0)] for _, 位, w in 看.文們(f)))
    有名字 = [not any((f[0] == '量' and f[4] == p for f in 事們)) and (p in 看.提過 and 看.提過[p].類 == '人' and 句子成分.是人名(看.叫(p)) or not 每個說(p)) for p in 們]
    if all((名 or _一隻或一群(x, 事們, 看)[0] == '1' for 名, x in zip(有名字, 要們))):
        return None
    if any(有名字):
        return (None, '有一個人，也有好幾個一群的，一起做了多少還不會加')
    出 = [找(self, x, 事們, 看) for x in 要們]
    if (因 := next((r[1] for r in 出 if isinstance(r, tuple) and r[0] is None), '')):
        return (None, 因)
    return (' + '.join((f'({r[0]})' for r in 出)), '')

def _看幾隻(找):

    def 新找(self, 要, 事們, 看):
        if (一起 := __import__('事實_一起做').算(要, 事們, 看)) is not None:
            return 一起
        if 要[0] == '量':
            return __import__('概念.幾個人做', fromlist=['要幾人']).要幾人(要, 事們, 看)
        if (一起 := __import__('事實_一起做').算(要, 事們, 看)) is not None:
            return 一起
        if (各 := _好幾種各幾隻(self, 要, 事們, 看, 新找)) is not None:
            return 各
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
        if self.名 == '做率' and _單位(要[5])[0] == '長' and (not any((f[0] in ('做量', '做率', '比做量') and any((_單位(str(x))[0] == '長' for x in f[5:7])) for f in 整列通過.補路(事們, 要, 看)))):
            return (None, 題目沒說('走了多遠沒說'))
        倍, 因 = _一隻或一群(要, 事們, 看)
        if 倍 in (None, '1'):
            return (None, 因) if 倍 is None else 答
        if self.名 == '做量' and _單位(要[5])[0] == '時':
            return (f'({答[0]}) / ({倍})', 答[1]) if any((g[0] == '做量' for g in 看.同問)) else 答
        return (f'({倍}) * ({答[0]})', 答[1])
    return 新找

def _同一句並排(號: str, 前: list, 看) -> bool:
    原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
    句們 = {原.get(x.split('.')[0].lstrip('S')) for x in (號, *(g[1] for g in 前))}
    return len(句們) == 1 and None not in 句們

def 做幾分之幾(f, 看) -> list | None:
    種, 號, t, 人, 動, 名, 值 = f[:7]
    if not re.fullmatch('\\d+/\\d+', str(值)) or _單位(名)[0] in ('長', '時'):
        return None
    from 讀者寫行 import 字表
    *飾, 頭 = 名.lower().replace('·', ' ').split()
    全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[1] != 號 and (g[3] in 看.提過) and (g[4] in 看.提過) and re.fullmatch('\\d+', str(g[5]))]
    說整個 = [g for g in 全 if 詞形.幹(頭) in (看.叫(g[3]).lower().split()[-1], 看.叫(g[3]).lower()) or 頭 in 字表()['代名詞']]
    們 = 說整個 or [g for g in 全 if (詞形.幹(頭) or 頭) == (詞形.幹(看.叫(g[4]).lower()) or 看.叫(g[4]).lower())]
    if len(們) != 1 or 看.提過[們[0][3]].類 == '人':
        return None
    頁 = 看.叫(們[0][4]).lower()
    前 = [g for g in 看.出 if g[0] == '做量' and g[3] == 人 and _同動作({g[4].lower()}, {動.lower()})]
    if any((not re.fullmatch('\\d+(?:/\\d+)?', str(g[6])) or (詞形.幹(g[5].lower()) or g[5].lower()) != (詞形.幹(頁) or 頁) for g in 前)):
        return None
    剩 = bool({*飾} & 用處的字('其餘'))
    if 前 and (not 剩) and (not 說整個) and (not {*飾} & {*用處的字('原來那些'), 'whole', 'entire', 'total'}) and (not _同一句並排(號, 前, 看)):
        raise 分不清(f'{值} 是整份的，還是剩下的，沒說')
    底 = F(們[0][5]) - (sum((F(g[6]) for g in 前)) if 剩 else 0)
    新 = [種, 號, t, 人, 動, 頁, str(底 * F(值)), *f[7:]]
    看.抄來源(f, 新, 看.角色(f))
    return [新]

def 合起來和比(f, 看) -> tuple:
    全 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] in ('做量', '比做量')]
    f = next((g for g in 全 if g[1] == f[1]), f)
    寫明 = lambda v: re.fullmatch('-?\\d[\\d./]*', str(v)) is not None
    做的人 = lambda g: {*g[3].split('+')} if g[0] == '做量' else {g[3], g[5]}
    同 = [g for g in 全 if 做的人(g) == 做的人(f) and _同動作({g[4].lower()}, {f[4].lower()})]
    共 = [g for g in 同 if g[0] == '做量' and '合計' in 看.角色(g) and 寫明(g[6])]
    比 = [g for g in 同 if g[0] == '比做量' and (not {'底數', '再多', '再少'} & {*性質(g)}) and 寫明(g[8])]
    if len(做的人(f)) != 2 or len(共) != 1 or len(比) != 1 or (比[0][6].lower() not in ('far', '同', 共[0][5].lower())):
        return ()
    return () if any((g[0] == '做量' and g[3] in 做的人(f) and (幾號(g) < max(幾號(共[0]), 幾號(比[0]))) and _同動作({g[4].lower()}, {f[4].lower()}) for g in 全)) else (共[0], 比[0])

def 幾號(f) -> tuple:
    return tuple(map(int, re.findall('\\d+', f[1])))

def 各寫一筆(比, 看) -> list:
    from 事實_比較 import 化
    if not (對 := 合起來和比(比, 看)):
        return []
    共, 比 = 對
    型, 值 = 化(比[7], 比[8])
    if 型 not in ('倍', '差') or not re.fullmatch('-?[\\d./]+', str(值)):
        return []
    全, 值 = (F(str(共[6])), F(str(值)))
    乙 = 全 / (值 + 1) if 型 == '倍' else (全 - 值) / 2
    if min(乙, 全 - 乙) < 0:
        raise 分不清(f'差了 {值}，比兩個人加起來還多')
    出 = [['做量', f'{比[1]}.{尾}', 比[2], 人, 共[4], 共[5], str(n)] for 尾, 人, n in (('甲', 比[3], 全 - 乙), ('乙', 比[5], 乙))]
    for g in 出:
        看.抄來源(比, g, '做')
    return 出

def 一圈多長(要, 同: list, 看):
    單 = lambda w: 詞形.幹(str(w).lower()) or str(w).lower()
    率們 = [(單(看.叫(底).split()[-1]), 單(看.叫(f[5])), f[6]) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '率' and f[4] in 看.提過 and (f[5] in 看.提過) and re.fullmatch('[\\d./]+', str(f[6])) for 底 in [f[4]]]
    做 = [f for f in 同 if f[0] == '做量' and re.fullmatch('[\\d./]+', str(f[-1]))]
    if not 率們 and (種 := _單位(要[5]))[0] == '長':
        全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        道 = [f for f in 全 if f[0] == '尺寸' and f[4] == '長' and (f[3] in 看.提過) and {*看.提過[f[3]].字.lower().split()} & 用處的字('繞著走的地方') and re.fullmatch('[\\d./]+', str(f[6]))]
        池 = any((f[0] == '尺寸' and f[4] == '長' and (f[3] in 看.提過) and (看.提過[f[3]].字.lower().split()[-1] == 'pool') for f in 全))
        圈們 = [] if 池 else [f for f in 全 if f[0] == '做量' and f[3] == 要[3] and (單(f[5]) in 用處的字('走一圈的圈')) and (str(f[6]) != 'x')]
        if len(道) == len(圈們) == 1 and re.fullmatch('[\\d./]+', str(圈們[0][6])):
            return (f'{圈們[0][6]} * {F(str(道[0][6])) * _單位(道[0][5])[1] / 種[1]}', '')
    if len(率們) != 1 or len(做) != 1:
        return None
    圈, 長, 每 = 率們[0]
    if (單(做[0][5]), 單(要[5])) == (長, 圈):
        return (f'{做[0][-1]} / {每}', '')
    if (單(做[0][5]), 單(要[5])) == (圈, 長):
        return (f'{做[0][-1]} * {每}', '')
    return None

def _弄完就不是了(f, 要, 看) -> str:
    import 詞形
    if f[0] != '做量' or 要[0] != '量' or 要[4] not in 看.提過:
        return ''
    *樣, 名 = 看.提過[要[4]].字.lower().split()
    if not 樣 or _單位(f[5].split('·')[-1])[0] != _單位(名)[0] or 樣[-1] in f[5].lower().split('·'):
        return ''
    成 = [w for w in 樣 if w.startswith('un') and 詞形.查動詞(w[2:]) or (詞形.查動詞(w) or {}).get('形') in ('過', '分')]
    return 題目沒說(f'{f[4]} 過的 {名} 還是不是 {成[0]}，沒說') if 成 else ''
_問多遠 = '(?:Find|Calculate|What (?:is|was)) '

@登記
class 做量(_做):
    分單複 = False
    名, 看同問 = ('做量', True)

    def 用得到同問(self, 要, 同問, 看) -> bool:
        return 要[0] == '量' and 看.角色(要) == '一起做'

    def 變成(self, f, 看):
        if not 看.問 and '+' in str(看.換(f, 看.帳.填)[3]) and (對 := 合起來和比(f, 看)) and 各寫一筆(對[1], 看):
            return []
        if '每個' in 性質(f):
            幾 = next((d.值 for d in __import__('讀者寫行').數們(性質(f).get('共幾個', ''))), None)
            import 螺旋語 as 語
            from 基本.查 import 字的用處
            問句 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
            問每個 = any(('每一個' in 字的用處(w) for w in re.findall('[a-z]+', 問句.lower())))
            if 幾 is None:
                raise 分不清(f"每一個 {性質(f)['每個']} 都做，有幾個沒說")
            if 問每個:
                率 = ['做率', *f[1:6], 性質(f)['每個'], f[6]]
                看.抄來源(f, 率, '做')
                return [率]
            return super().變成([*f[:6], str(F(f[6]) * F(幾))], 看)
        return (None if 看.問 else 做幾分之幾(f, 看)) or super().變成(f, 看)

    def 整理(self, 事們, 要, 看):
        import 事實_目標
        要 = _問那幾個(_多少的單位(要, 事們, 看), 事們, 看)
        事們 = __import__('概念.行成事實_每幾個得', fromlist=['算好']).算好(事們, 要, 看, 每幾, 是哪種單位)
        事們, 要 = __import__('事實_水流').換(事們, 要, 看)
        事們 = __import__('事實_進出').歸到桶(事們, 看)
        事們, 要 = 弄完的樣子.弄過的不算剩(整列通過.補路(事們, 要, 看), 要, 看)
        事們, 要 = 整件做完.補(整件做完.速度是(事們, 要, 看), 要, 看, _單位)
        事們, 要 = _說了一個月幾天(__import__('事實_平均快慢').補路(事們, 看), 要, 看)
        事們, 要 = _沒說多久的那件(_幾種合起來(_做了好幾種(事們, 要, 看), 要, 看), 要, 看)
        return 事實_目標.還沒讀的(要, 事們, 看) or super().整理(_只數容器(事們, 要), 要, 看)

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
        問的 = {w for f in [要, *看.同問] if f[0] == '做量' and str(f[6]) == 'x' for w in (f[5].lower(), 詞形.幹(f[5].lower()))}
        日 = {d for d in 看.哪天(要) if d not in 問的}
        同 = [f for f in 事們 if f[0] in ('做量', '做率', '做流', '比做量') and set(f[3].split('+')) & set(要[3].split('+')) and _同動作({f[4].lower()}, {要[4].lower()})]
        天們 = {f[1]: _做的那天(f, 看) for f in 同}
        if not 日 or not any(天們.values()):
            return (None, '')
        if not all(天們.values()):
            return (None, f'{看.叫(要[3])} 有一筆沒說是哪一天')

        def _補序(d, 全):
            補 = set(d)
            for x in d:
                if x.startswith('next ') and any((f'first {x[5:]}' in v for v in 全)):
                    補.add(f'second {x[5:]}')
                elif x.startswith('following ') and any((f'first {x[10:]}' in v for v in 全)):
                    補.add(f'second {x[10:]}')
            return 補
        天們 = {號: _補序(d, 天們.values()) for 號, d in 天們.items()}
        那 = {號 for 號, d in 天們.items() if 日 <= d}
        if not 那 and (幾天 := 看.一天一筆的(日, 天們.values())):
            那 = {號 for 號, d in 天們.items() if d & 幾天}
        if not 那 and (沒寫 := 看.沒提過的天(日, 要)):
            return (None, 題目沒說(f"{'、'.join(沒寫)} 做了多少沒說"))
        return (那, '' if 那 else f'{看.叫(要[3])} 那一天做了多少，沒說')

    def 接手(self, 要, 事們, 看):
        from 概念 import 幾段路
        return 幾段路.問哪段多長(要, 事們, 看) is not None or 整件做完.用得上(事們, 要, 看, _單位)

    @_看幾隻
    def 找(self, 要, 事們, 看):
        from 概念 import 幾段路
        if 要[3] == '無':
            事們 = [f for f in 事們 if not _乘好的(f, 看)]
        if (那段 := 幾段路.問哪段多長(要, 事們, 看)):
            倍 = self._問的單位(那段[1], 事們)[1]
            return 幾段路.多長(配趟(事們, 看.角色), 那段[0], 倍, _名, 看) if 倍 else (None, '題目講了好幾種單位，沒說要用哪一種')
        if (出 := (__import__('概念.手上的時間', fromlist=['還有幾個']).還有幾個(要, 事們, 看) or _多久滿或空(要, 事們, 看) or _多久到那麼多(要, 事們, 看) or __import__('概念.多久到幾公升', fromlist=['算']).算(要, 事們, 看) or __import__('事實_花多久').算(要, 事們, 看) or __import__('事實_進出').算(要, 事們, 看) or __import__('事實_一段一段').算(要, 事們, 看))):
            return 出
        做的人 = {f[3] for f in 事們 if f[0] in ('做量', '做率') and _同動作({f[4].lower()}, {要[4].lower()})}
        if 要[3] == '外' and (not 做的人) and (那群 := _那群在做的(要, 事們, 看)):
            return (那群, '')
        if 要[3] == '無' and '無' not in 做的人 and (len(做的人) == 1) and ('+' not in (他 := next(iter(做的人)))):
            要 = [*要[:3], 他, *要[4:]]
            看.同問 = [[*f[:3], 他, *f[4:]] if f[3:4] == ['無'] else f for f in 看.同問]
        import 螺旋語 as 語
        from 基本.查 import 字的用處
        原問 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
        if re.search('(?i)\\b(?:have to|need to|must|should)\\b', 原問) and (not any((f[0] == '目標' for f in 事們))):
            做過 = [f for f in 事們 if f[0] == '做量' and f[2] is not None]
            if 做過 and all(((詞形.動詞變化(詞形.動詞原形((w := f[4].split()[0]))) or {}).get('過') == w != 詞形.動詞原形(w) for f in 做過)):
                raise 分不清('問的是還要做幾個，題目說的是做過的')
        那天, 因 = self._那天的(要, 事們, 看)
        if 因:
            return (None, 因)
        同 = [f for f in 事們 if f[0] in ('做量', '做率', '做流') and f[3] == 要[3] and _同動作({f[4].lower()}, {要[4].lower()})]
        尾 = lambda 字: _單位(字.split('·')[-1])[0] if '·' in 字 and '·of·' not in 字 else ''
        帶樣子 = {g[5] for g in 同 if g[0] == '做量' and 尾(g[5]) == _單位(要[5])[0]}
        if 帶樣子 and (not any((g[0] != '做量' or _單位(g[5])[0] == _單位(要[5])[0] for g in 同))):
            if len(帶樣子) == 1:
                要 = [*要[:5], 帶樣子.pop(), *要[6:]]
            elif not 那天 and (not 看.哪天(要)) and (not any(('x' in map(str, g) for g in 同))):
                return (' + '.join((f'({g[6]})' for g in 同 if g[5] in 帶樣子)), '')
        那裡, 因 = 看.那裡的(要, 同)
        if 因:
            return (None, 因)
        那裡 = {f[1] for f in 那裡} if len(那裡) < len(同) else set()
        搬 = [g for g in 看.搬的們() if g[3] == 要[3] and g[4] != '外' and (看.動詞(g) == 看.原形(要[4])) and (_單位(看.叫(g[5]).split()[-1])[0] == _單位(要[5].split('·')[-1])[0])]
        if 搬 and (not 看.哪天(要)) and (not 那裡) and (not any(('x' in map(str, g) for g in [*搬, *同]))) and all((g[0] == '做量' for g in 同)):
            做的 = [g for g in 同 if _單位(g[5].split('·')[-1])[0] == _單位(要[5].split('·')[-1])[0]]
            return (' + '.join([*(f'({看.那筆的數(g)})' for g in 搬), *(f'({g[6]})' for g in 做的)]), '')
        if 要[3] == '外' and (not 那天) and (not 那裡) and (幾群 := self._好幾群一起(要, 同)):
            return (' + '.join((f'({f[6]})' for f in 幾群)), '')
        趟們, 同問, 誰 = (配趟(事們, 看.角色), 看.同問, '、'.join(map(看.叫, 要[3].split('+'))))
        if _兩把尺([*事們, *同問, 要]):
            return (None, '月、年和天、週一起算，一個月幾天沒說')
        if 要[0] == '做量' and (not 幾段路.叫第幾段(看.叫(要[3]).lower().split() if 要[3] in 看.提過 else [])) and (因 := 幾段路.沒說齊(趟們, 看)):
            return (None, 因)
        種, 倍 = self._問的單位(要[5], 事們)
        if 倍 is None:
            return (None, '題目講了好幾種單位，沒說要用哪一種')
        if 種 == '長' and (因 := _英制公制(要[5], 事們)):
            return (None, 因)
        角 = 看.角色(要).split('·')
        人們 = 要[3].split('+')
        if 人們 == ['無'] and any((t.段 for t in 趟們)) and (len((有名 := {t.主 for t in 趟們})) == 1):
            人們 = [*有名]
        if 種 == '時' and (m := re.fullmatch('(?:total )?([a-z]+ing) time', 看.叫(要[3]).lower())) and (len((做的 := {t.主 for t in 趟們 if t.類 in ('走', '做') and _同動作(t.動, {m[1]})})) == 1):
            要, 角 = ([*要[:3], next(iter(做的)), m[1], *要[5:]], ['做', '合計'])
            人們 = 要[3].split('+')
        if len(人們) == 1 and (not any((t.主 == 要[3] and t.類 in ('走', '做') for t in 趟們))) and any((t.主 == '無' and t.類 in ('走', '做') for t in 趟們)) and (角[0] in ('走', '做')):
            人們 = ['無']
        if (班 := _上一班多久(要, 趟們, 人們, 種, 倍, 看)):
            return 班
        合 = '合計' in 角 or len(人們) > 1
        if 角[0].startswith('鐘點'):
            return (None, '問幾點還不會')
        if 角[0] == '停':
            中 = [t for t in 趟們 if t.類 == '停' and (t.主 in 人們 or 要[3] == '無')] or [t for t in 趟們 if t.類 == '做' and t.主 in 人們 and (看.原形(要[4]) in {看.原形(w) for w in t.動})]
        elif 種 == '時' and (出 := 幾段路.問多久(趟們, 要, 角, 倍, 事們, 看, _名)):
            return 出
        elif 角[0] in ('還差', '離家後'):
            return self._離家(要, 角, 趟們, 倍, 誰)
        elif 角[0] == '持續' or (角[0] == '做' and 種 == '時' and (_是一趟(看.叫(要[3])) or 是整件工作(看.叫(要[3]))) and (not any((t.主 in 人們 for t in 趟們)))):
            中 = [t for t in 趟們 if t.類 == '事' and t.主 in 人們]
            if not 中 and (在動 := [t.加[0] for t in 趟們 if t.加 and len(t.加) == 2 and (t.加[1].類 == '停')]) and re.fullmatch('[a-z]+ing time', 看.叫(要[3]).lower()):
                中 = 在動
            他自己走的 = 看.提過.get(要[3]) and 看.提過[要[3]].類 == '人' and ({t.主 for t in 趟們 if t.類 == '走'} == {要[3]})
            if not 中 and 種 == '時' and (他自己走的 or _是一趟(看.叫(要[3])) or 是整件工作(看.叫(要[3]))) and (走 := [t for t in 趟們 if t.類 == '走' or (t.類 == '做' and 是整件工作(看.叫(要[3])))]) and (len({t.主 for t in 走}) == 1):
                from 概念.一趟 import _是停
                if {'來回', '回來的那趟'} & {x for w in 看.叫(要[3]).lower().split() for x in 字的用處(w)} and len(走) > 1 and (not any(('回程' in 看.角色(f) or f[0] == '去回' for f in 看.帳.事實))):
                    return (None, 題目沒說('只說了去的，回來那一趟沒說'))
                if '不含停' in 角 and all(('時' in t.量 or t.速 for t in 走)) and (not any((t.加 for t in 趟們))):
                    return ('(' + ' + '.join((_名(t, '時') for t in 走)) + f') / ({倍})', '')
                if any((_是停(w, 'v') for w in 看.沒說多少的動作())):
                    return (None, 題目沒說('停了多久，沒說'))
                全程 = [*走, *(t for t in 趟們 if t.類 == '停' and t.主 in (走[0].主, '無'))]
                整趟 = {'全部', '合起來'} & {x for d in 語.取欄(看.帳.行們, '問法') for w in re.findall('[a-z]+', d['原問句'].lower()) for x in 字的用處(w)}
                if (整趟 or any((格 == '主' and re.match('(?i)(?:whole|entire) ', 字) for 格, _, 字 in 看.文們(要)))) and len(全程) == sum((t.類 not in ('起', '止') for t in 趟們)) and all(('時' in t.量 or t.速 for t in 全程)) and (not any((t.加 for t in 趟們))):
                    return ('(' + ' + '.join((_名(t, '時') for t in 全程)) + f') / ({倍})', '')
                from 事實_平均快慢 import 停在中間
                if (停在中間(趟們, 走) or (是整件工作(看.叫(要[3])) and len(全程) == len(趟們))) and all(('時' in t.量 or t.速 for t in 全程)) and (not any((t.加 for t in 趟們))):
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
        elif 角[0] == '做' and 種 == '時' and (看.原形(str(要[4])) in ('take', 'last')) and (not any((t.主 in 人們 for t in 趟們))) and (段名 := 看.叫(要[3]).lower().split()) and (len(段名) >= 2) and ('一段路' in 字的用處(段名[-1])):
            import 數詞 as _數詞
            走 = [t for t in 趟們 if t.類 == '走' or (t.類 == '做' and {*t.量} - {'時'})]
            if len(走) >= 2 and len({t.主 for t in 走}) == 1:
                首 = 段名[0]
                if 首 in ('last', 'final', 'remaining'):
                    return (f"{_名(走[-1], '時')} / ({倍})", '')
                if (序 := _數詞.第幾.get(首)) and 1 <= 序 <= len(走):
                    return (f"{_名(走[序 - 1], '時')} / ({倍})", '')
            中 = []
        else:
            import 七格
            健行也是走 = lambda t: '合計' in 角 and 種 == '長' and (t.類 == '走') and bool(t.動) and all((七格.也算(看.原形(w), 看.原形(要[4])) for w in t.動))
            中 = [t for t in 趟們 if t.類 in ('走', '做') and t.主 in 人們 and ((_同一件 if '花' in 角 or t.花 else _同動作)(_沒說怎麼走(t), {要[4].lower()}) or 健行也是走(t))]
            中 = [t for t in 中 if not any((t is x for g in 中 for x in g.加 or ()))]
            原 = lambda 們: {看.原形(w) for w in 們}
            問動 = 看.原形(要[4])
            都 = [t for t in 趟們 if t.主 in 人們]
            if 問動 in ('take', 'spend') and 種 == '時' and ('合計' in 角) and any((t.類 == '停' for t in 都)) and all(('時' in t.量 and (not t.加) for t in 都)):
                return ('(' + ' + '.join((_名(t, '時') for t in 都)) + f') / ({倍})', '')
            if 問動 == 'exercise' and '花' not in 角:
                中 = [t for t in 趟們 if t.類 in ('走', '做') and t.主 in 人們 and any((w == 問動 or _是運動(w) for w in 原(t.動)))]
                合 = 合 or (len(中) > 1 and all((種 in t.量 for t in 中)))
            if 問動 == 'work' and 種 == '時' and any(('work' in 原(t.動) for t in 中)):
                中 = [t for t in 中 if not t.動 or 'work' in 原(t.動)]
            if 種 == '長' and _怎麼做都算(問動) and (not _是運動(問動)) and (len(中) > 1) and (len({*map(frozenset, map(原, (t.動 for t in 中)))}) > 1):
                合 = 合 or (all((種 in t.量 or (t.速 and t.速[0] == 種 and ('時' in t.量)) for t in 中)) and (not _問最後一段(看)))
            elif (正 := [t for t in 中 if 問動 in 原(t.動)]) and (not any(map(健行也是走, (t for t in 中 if t not in 正)))):
                中 = [t for t in 中 if any((t is x for x in 正)) or not t.動 or t.同長 or _同一種做(t.動, {要[4]}, t.主, 看) or (not _沒說怎麼走(t)) or any((_怎麼做都算(w) and (not _是運動(w)) or 七格.也算(問動, w) for w in 原(t.動)))]
                合 = 合 or (len(中) > 1 and len(正) == len(中) and (種 != '時') and all((種 in t.量 for t in 中)))
            鐘 = [t for t in 趟們 if t.類 in ('起', '止')]
            if not 中 and (not 同問) and (種 == '時') and 要[4].startswith('mov') and ([t.類 for t in 鐘] == ['起', '止']) and all((t.主 in 人們 for t in 鐘)):
                停 = ''.join((f" - {_名(t, '時')}" for t in 趟們 if t.類 == '停' and t.主 in 人們))
                return (f"({_名(鐘[1], '鐘')} - {_名(鐘[0], '鐘')}{停}) / ({倍})", '')
        if (種 != '時' or 同問) and any((t.一起做 and (not t.一起做 <= {*人們}) for t in 中)):
            raise 分不清(題目沒說(f'題目只說大家一起做了多少，{誰} 自己多少沒說'))
        if any((t.合組 and t.合組 != frozenset(人們) for t in 中)):
            return (None, f'題目只說大家加起來多少，{誰} 自己多少沒說')
        if 種 == '時' and 倍 < _一天() and any((t.速 and t.速[0] == '工時' for t in 中)):
            種 = '工時'
            天天的, 另外的 = ([t for t in 中 if t.速 and t.速[0] == '工時'], [t for t in 中 if not t.速 and set(t.量) == {'時'}])
            if 另外的 and (not 同問) and (not 那天) and (not 那裡) and (not 看.哪天(要)) and (len(天天的) + len(另外的) == len(中)):
                return ('(' + ' + '.join([*(_名(t, '工時') for t in 天天的), *(_名(t, '時') for t in 另外的)]) + f') / ({倍})', '')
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
                if 另 not in 有 and len((同 := {x for x in 有 if _省掉of(x, 另)})) == 1:
                    另 = 同.pop()
                if not (中[0].速 and 中[0].速[0] == 另 or {另, '時'} <= set(中[0].量)):
                    return (None, f'{誰} 做這件事的快慢沒說')
                if k == '時' and '時' not in 中[0].量:
                    from 概念.一趟 import 是停
                    停們 = [t for t in 趟們 if t.類 == '停' and (not t.付薪) and (t.主 in 人們) and ('時' in t.量) and (not any((t is x for g in 趟們 for x in g.加 or ())))]
                    if not 停們 and any((是停(w, 'v') for w in 看.沒說多少的動作())):
                        return (None, 題目沒說('停了多久，沒說'))
                    if 停們:
                        if all((isinstance(t.量['時'], F) for t in 停們)) and isinstance(多, F) and (sum((t.量['時'] for t in 停們)) > 多):
                            return (None, 題目沒說('停的時間比這段時間還長'))
                        扣 = ' - '.join((_名(t, '時') for t in 停們))
                        看.各份 = [*getattr(看, '各份', []), f'{速} * ({多 / 倍})']
                        return (f'{速} * (({多} - {扣}) / ({倍}))', '')
                做了 = 中[0].量.get('時')
                if k == '時' and 種 != '時' and isinstance(做了, F) and isinstance(多, F) and (做了 < 多) and (停們 := [t for t in 趟們 if t.類 == '停' and (not t.付薪) and (t.主 in 人們) and isinstance(t.量.get('時'), F)]):
                    if 做了 + sum((t.量['時'] for t in 停們)) != 多:
                        return (None, '這段時間裡有多久在做，湊不起來')
                    return (f"{速} * ({_名(中[0], '時')} / ({倍}))", '')
                return (f'{多} / {速} / ({倍})' if 種 == '時' else f'{速} * ({多 / 倍})', '')
            elif 種 == '時' and f[0] == '移轉' and (sum((g[0] not in ('做流', '做量') for g in 同問)) == 1) and (len(中) == 1) and 中[0].速 and (中[0].速[0] == _單位(看.叫(f[5]))[0]) and (看.角色(f) in {看.原形(w) for w in 中[0].動}) and str(f[6]).isdigit():
                次 = f"{_值(f[6]) * _單位(看.叫(f[5]))[1]} / {_名(中[0], '速')} / ({倍})"
                次數 = _值(f[6]) * F(_單位(看.叫(f[5]))[1]) / F(中[0].速[1]) / F(倍) if isinstance(中[0].速[1], (int, F)) else F(1)
                return (f'{次} + {-次數 % 1}' if 次數.denominator > 1 else 次, '')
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
            搬 = [g for g in 看.搬的們() if g[3] == 要[3] and 看.動詞(g) == 看.原形(要[4]) and (_單位(看.叫(g[5]))[0] == _單位(要[5])[0])]
            if 搬 and (not 看.哪天(要)) and (not any(('x' in map(str, g) for g in 搬))):
                return (' + '.join((f'({看.那筆的數(g)})' for g in 搬)), '')
            if '花' in 角 and (not 同問) and (他的 := [t for t in 趟們 if t.主 in 人們 and '時' in t.量]) and all((t.花 and t.動 and (not _同一件(t.動, {要[4].lower()})) for t in 他的)):
                raise 分不清(題目沒說(f'{誰} 花多久 {要[4]}，沒說'))
            return 一圈多長(要, 同, 看) or (None, f'表上沒有 {誰} 做這件事的 {要[5]}')
        if 種 == '長' and any((t.類 == '走' and (not any((t is x for x in 中))) for t in 全)):
            return (None, f'{誰} 有一趟多遠沒說，不能只加別趟')
        if len(中) > 1 and (not 合) and all((種 in t.量 or (t.速 and t.速[0] == 種 and ('時' in t.量)) for t in 中)) and (len({x.split('.')[0] for t in 中 for x in t.哪幾筆}) == 1):
            合 = True
        if len(中) > 1 and (not 合) and all((種 in t.量 for t in 中)) and (len({看.原形(w) for t in 中 for w in t.動}) == 1 or (_怎麼做都算(看.原形(要[4])) and all((t.類 == '走' for t in 中)))) and all((any((格 == '依' and 字.lower() in 用處的字('又一份') for f in 事們 if f[1] in t.哪幾筆 for 格, _, 字 in 看.文們(f))) for t in 中[1:])):
            合 = True
        if len(中) > 1 and (not 合) and (種 == '時') and all((t.通用速 and t.通用速 == 中[0].通用速 and ('長' in t.量) for t in 中)):
            合 = True
        if len(中) > 1 and (not 合) and (種 == '時') and all((x.endswith('久') for t in 中 for x in t.哪幾筆)):
            合 = True
        if len(中) > 1 and (not 合) and (種 != '時') and all((t.速 and t.速[0] == 種 and ('時' in t.量) for t in 中)) and (len({t.主 for t in 中}) == 1) and all((_同一種做(中[0].動, t.動, t.主, 看) for t in 中)):
            合 = True
        if len(中) == 2 and (not 合) and (種 in ('長', '時')) and any((x.endswith('路') for x in 中[1].哪幾筆)):
            合 = True
        if len(中) > 1 and (not 合):
            if 種 in ('長', '時') and all((t.類 == '走' for t in 中)) and _問最後一段(看):
                return (f'{_名(中[-1], 種)} / ({倍})', '')
            return (None, f'{誰} 做了 {len(中)} 趟，不知道問哪一趟')
        if 種 != '時' and 中 and any((t2.主 == 中[0].主 and t2.接 and ('時' in t2.量) and (not t2.速) and (種 not in t2.量) and _同動作(中[0].動, t2.動) for t2 in 配趟(事們, 看.角色) if t2.號 not in {t.號 for t in 中})):
            return (None, 題目沒說(f'{誰} 有一段做多快，沒說'))
        if 種 == '時' and any((_有一段沒說多久(t, 事們, 看) for t in 中)):
            return (None, 題目沒說(f'{誰} 有一段做多久，沒說'))
        if len(人們) > 1 and any((種 in t.共 for t in 中)):
            if '合計' in 角 or not all((種 in t.共 for t in 中)):
                return (None, f'{要[5]} 是每個人的還是大家加起來的，沒說')
            中 = list({t.共[種]: t for t in 中}.values())
        return ('(' + ' + '.join((_名(t, 種) for t in 中)) + f') / ({倍})', '')

    @staticmethod
    def _好幾群一起(要, 同) -> list:
        from 常識 import 集合
        名 = lambda f: str(f[5]).split('·')[-1].lower()
        問 = 名(要)
        們 = [f for f in 同 if f[0] == '做量' and re.fullmatch('\\d+', str(f[6]))]
        字們 = [名(f) for f in 們]
        if not 們 or len(們) != len(同) or len({*字們}) != len(字們) or any((詞形.幹(w) == 詞形.幹(問) for w in 字們)):
            return []
        是 = [f for f, w in zip(們, 字們) if 集合.屬於(w, 問, 用候選=False)['值'] == 1]
        if not 是 and len(字們) == 2 and (合 := 集合.合稱(*字們, 問)) and (合.get('值') == 1 or '沒有容器' in 合['句']):
            是 = 們
        return 是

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
        from 基本.查 import 字的用處
        滿 = re.fullmatch('How (?:long|many (?P<u>[a-z]+)) (?:(?:are|is) (?:needed|required)|(?:does|did|will|would) it take) to (?P<全>completely |fully )?(?P<v>[a-z]+) (?P<桶>it|the [a-z]+(?: [a-z]+)?)(?P<尾> completely| fully| up| to the (?:top|brim))?\\?', 問句)
        if 滿 and {'灌進去', '抽走'} & 字的用處(滿['v']) and (滿['尾'] or 滿['全'] or 'take to' not in 問句) and (not 滿['u'] or _單位(滿['u'])[0] == '時'):
            return [f"It takes x {滿['u'] or 'long'} to {滿['v']} {滿['桶']}."]
        m = re.fullmatch('How (?P<u>far|long)(?: in (?P<單前>[a-z]+))? (?P<助>did|does|do|will|would|can|could) (?P<s>(?:the |his |her )?(?:(?:first|second|third|other|next|last) )?[A-Za-z]+(?: and [A-Z][a-z]+)?) (?P<v>(?!take\\b)[a-z]+)(?: in (?P<單>[a-z]+))?(?P<合> in total| in all| altogether| in \\S+ [a-z]+)?\\?', 問句)
        if (m2 := re.fullmatch('How (?P<單>long|many [a-z]+) (?:(?:does|did|will|would) it take|(?:does|did|do|will|would) (?P<需>(?=.* need ))) ?(?P<s>(?:the |his |her |an? )?[A-Za-z]+) (?:need )?(?P<餘>to (?!spend\\b)[a-z]+ .+)\\?', 問句)):
            單 = m2['單'][5:] or 'long'
            誰 = {'he': 'him', 'she': 'her', 'they': 'them', 'I': 'me', 'we': 'us'}.get(m2['s'], m2['s'])
            return [f"It takes {誰} x {單} {m2['餘']}."] if 單 == 'long' or _單位(單)[0] == '時' else []
        if (m2 := re.fullmatch('What (?:is|was) (?:its|the) duration(?: of (?P<名>(?:the|his|her|its) [a-z ]+?))?(?: in (?P<u>[a-z]+))?\\?', 問句)) and (not m2['u'] or _單位(m2['u'])[0] == '時'):
            from 基本.查 import 字的用處
            哪段 = m2['名'] and any(({'去的那趟', '回來的那趟'} & {*字的用處(w)} for w in m2['名'].split()))
            return [f"{m2['名'][0].upper()}{m2['名'][1:]} takes x {m2['u'] or 'long'}." if 哪段 else f"It lasts x {m2['u'] or 'long'}."]
        if (m2 := re.fullmatch("(?:What|How long) (?:is|was) (?P<s>(?:his|her|its|their|the|[A-Z][a-z]+'s) total (?:[a-z]+ )?time(?: (?:of|for) (?:the|his|her|its) [a-z ]+?)?)(?: in (?P<u>[a-z]+))?\\?", 問句)) and (not m2['u'] or _單位(m2['u'])[0] == '時'):
            return [f"{m2['s'][0].upper()}{m2['s'][1:]} is x{(' ' + m2['u'] if m2['u'] else '')}."]
        if (句 := __import__('事實_進出').問多了多少(問句)):
            return [句]
        if (m2 := re.fullmatch('How (?:long|many (?P<u>[a-z]+)) (?:does|did|will|would) (?:a|the) (?P<n>\\d+(?:\\.\\d+)?|[a-z]+) (?P<lu>[a-z]+) (?P<dir>upstream|downstream) (?P<路>[a-z]+) take\\?', 問句)) and __import__('概念.走一段', fromlist=['是路']).是路(m2['路']) and ((_單位(m2['lu']) or [None])[0] == '長'):
            u = m2['u'] or 'hours'
            return [f"It takes x {u} to go {m2['n']} {m2['lu']} {m2['dir']}."] if (_單位(u) or [None])[0] == '時' else []
        if (m2 := re.fullmatch(f'{_問多遠}(?:the )?(?P<合>total )?(?P<w>distance|[a-z]+ing time)(?: (?:traveled|travelled|covered))?(?: (?:of|for) (?:the|his|her|its|their) (?P<路>[a-z]+))?(?:,? in (?P<u>[a-z]+))?,?(?: that (?:the|his|her|its|their) [a-z]+ [a-z]+)?[?.]', 問句)):
            if m2['路'] and (not __import__('概念.走一段', fromlist=['是路']).是路(m2['路'])):
                return []
            if m2['w'] != 'distance' and m2['u'] and (_單位(m2['u'])[0] != '時'):
                return []
            if not m2['路'] and (not m2['u']):
                return []
            return [f"The {m2['合'] or ''}{m2['w']} is x{(' ' + m2['u'] if m2['u'] else '')}."]
        if (m2 := re.fullmatch(f'{_問多遠}the distance in (?P<u>[a-z]+) (?:covered|traveled|travelled) in (?P<t>.+?)(?: at (?:that|the same) speed)?[?.]', 問句)) and (_單位(m2['u']) or [None])[0] == '長':
            return [f"It covers x {m2['u']} in {m2['t']}."]
        if (m2 := re.fullmatch('How many (?P<u>[a-z]+) (?:pass|go by|elapse|passed|went by|elapsed) (?:in all|in total|altogether)\\?', 問句)):
            return [f"The whole trip lasts x {m2['u']}."] if _單位(m2['u'])[0] == '時' else []
        if (m2 := re.fullmatch('How many (?P<u>[a-z]+) (?:is|was) the (?P<w>[a-z]+ing) time\\?', 問句)) and _單位(m2['u'])[0] == '時':
            return [f"The {m2['w']} time is x {m2['u']}."]
        if (m2 := re.fullmatch('How (?:long(?: in (?P<u前>[a-z]+))?|many (?P<u>[a-z]+)) (?:does|did|will|would) (?:this|that) take\\?', 問句)):
            u = m2['u'] or m2['u前'] or 'long'
            return [f'The trip lasts x {u}.'] if u == 'long' or _單位(u)[0] == '時' else []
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
        原單 = m['單'] or m['單前']
        單 = 原單 if 原單 and _單位(原單)[0] == ('長' if m['u'] == 'far' else '時') else ''
        if 原單 and (not 單):
            return []
        return [f"{主} {動} x {單 or m['u']}{m['合'] or ''}."]

def _做的那天(f, 看) -> set:
    from 事實_比較 import _哪天
    if f[0] == '做量' and (倒 := {d['值'] for d in 語.取欄(看.帳.行們, '歸') if d['代號'] == f[1] and d['哪種'] == '倒推的那天'}):
        return 倒
    return 看.哪天(f) - {_哪天(f, 看)}

@登記
class 比做量(_做):
    名, 看同問 = ('比做量', True)

    def 旁邊的人(self, 參, 代):
        return [x for x in (參[2], 參[0]) if x != 代] if 代 in (參[0], 參[2]) else None

    def 可寫(self, 文們):
        return {'多成', '少成', '同', *(w for 格, _, 字 in 文們 if 格 == '依' for w in (字.replace(' ', '·'), 哪件事(字))), *(['1'] if any((格 == '值' and re.match('(?i)as ', 字) for 格, _, 字 in 文們)) else ())}

    def 變成(self, f, 看):
        種, 號, t, 主, 動, 乙, 單位, 型, 值 = f[:9]
        if (再 := __import__('事實_比物').再差(f)):
            return self._再加減(f, 再, 看)
        if (底數 := 性質(f).get('底數')):
            from 事實_比較 import 從數算
            return [['做量', 號, t, 主, 動, 單位, 從數算(底數, 型, 值)]] if not {'x', '-x'} & {str(值)} else [f]
        if not 看.問 and (兩筆 := 各寫一筆(f, 看)):
            return 兩筆
        是比 = not 看.角色(f).startswith('做')
        if 是比 and 主 != 乙:
            return [f]
        if str(值).lstrip('-') == 'x':
            return [f]
        if (各 := __import__('事實_一共').兩種各做幾個(f, 看)):
            for g in 各:
                看.抄來源(f, g, '做')
            return 各
        if '+' in 乙 and '+' not in 主 and re.fullmatch('-?[\\d./]+', str(值)):
            from 事實_比較 import 從數算
            各 = [self.變成([*f[:5], p, 單位, '差', '0', *f[9:]], 看) for p in 乙.split('+')]
            if all((len(x) == 1 and x[0][0] == '做量' and re.fullmatch('[\\d./]+', str(x[0][6])) for x in 各)):
                return [['做量', 號, t, 主, 動, 各[0][0][5], 從數算(str(sum((F(x[0][6]) for x in 各))), 型, 值)]]
        if '+' in f'{主}{乙}':
            raise 分不清('好幾個人一起，每個人各多少')
        import 詞形
        from 事實_比較 import 化
        import 事實_一共
        if (比 := 事實_一共.當比物(f, 看)) and (們 := 事實_一共.說的那些(看)) and 們[4] and (兩筆 := 事實_一共.各做幾個(看, 比, 們)):
            return 兩筆
        中, 底物 = ([], 性質(f).get('底物', '').replace(' ', '·') or 單位)
        from 事實_比較 import _哪天
        日 = _哪天(f, 看)
        幾 = lambda 號: tuple(map(int, 號[1:].split('.')))
        那幾次 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('做量', '比做量') and g[1] != 號]
        if 主 == 乙 and (not 日) and (底物 == 單位):
            那幾次 = [g for g in 那幾次 if 幾(g[1]) < 幾(號)]
        for g in 那幾次:
            if 'x' in map(str, g) or (日 and _做的那天(g, 看) != {日}):
                continue
            if g[3] != 乙 or (詞形.動詞原形(g[4]) or g[4]) != (詞形.動詞原形(動) or 動):
                continue
            中 += [(h[5], h[6]) for h in ([g] if g[0] == '做量' else self.變成(g, 看)) if h[0] == '做量' and (單位 == '同' or _單位(h[5])[0] == _單位(底物)[0] or ('·' not in 底物 and '·of·' not in h[5] and (_單位(h[5].split('·')[-1])[0] == _單位(底物)[0])))]
        if not 日 and _又說一次(f, 那幾次, 看.角色):
            return []
        if not 中 and 底物 == 單位 and (換 := self._照搬的算(f, 日, 看)):
            return 換
        if not 中 and (not 日) and (主 != 乙 or 底物 != 單位) and ('外' not in (主, 乙)) and re.fullmatch('-?[\\d./]+', str(值)) and F(值):
            自己 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '做量' and g[1] != 號 and (g[3] == 主) and ((詞形.動詞原形(g[4]) or g[4]) == (詞形.動詞原形(動) or 動)) and (單位 == '同' or _單位(g[5])[0] == _單位(單位)[0])]
            if len(自己) == 1 and re.fullmatch('[\\d./]+', str(自己[0][6])):
                (型, 值), 有 = (化(型, 值), F(自己[0][6]))
                return [['做量', 號, t, 乙, 動, 自己[0][5] if 底物 == 單位 else 底物, str(有 - F(值) if 型 == '差' else 有 / F(值))]]
        if not 中 and 日 and (主 == 乙) and (主 != '外' or '·' in 動) and re.fullmatch('-?[\\d./]+', str(值)) and F(值):
            這天 = 看.哪天(f) - {日}
            自己 = [g for g in 那幾次 if g[0] == '做量' and str(g[6]) != 'x' and (g[3] == 主) and (看.原形(g[4]) == 看.原形(動)) and (單位 == '同' or _單位(g[5])[0] == _單位(單位)[0])]
            if len(自己) == 1 and 這天 and (_做的那天(自己[0], 看) <= 這天) and _做的那天(自己[0], 看) and re.fullmatch('[\\d./]+', str(自己[0][6])):
                (型, 值), 有 = (化(型, 值), F(自己[0][6]))
                新 = ['做量', 號, t, 主, 動, 自己[0][5], str(有 - F(值) if 型 == '差' else 有 / F(值))]
                看.帳.行們.append(語.行('歸', 號, '倒推的那天', 日, 日, '讀者指揮'))
                return [新]
        if len(中) != 1 or not re.fullmatch('[\\d./]+', str(中[0][1])) or (not re.fullmatch('-?[\\d./]+', 值)):
            if 是比:
                return [f]
            raise 分不清(f"{看.叫(乙)} {動} 了多少{('有好幾筆' if len(中) > 1 else '沒說清楚')}，算不出 {看.叫(主)} 的")
        (型, 值), 底 = (化(型, 值), F(中[0][1]))
        return [['做量', 號, t, 主, 動, 中[0][0] if 單位 == '同' or ('·' in 中[0][0] and '·' not in 單位 and ('·of·' not in 中[0][0])) else 單位, str(底 + F(值) if 型 == '差' else 底 * F(值))]]

    def _再加減(self, f, 再: str, 看) -> list:
        光倍 = [x for x in f if not (isinstance(x, (list, tuple)) and x[0] == '性質' and (x[1] in ('再多', '再少')))]
        出 = self.變成(光倍, 看)
        if 出 == [光倍]:
            return [f]
        g = 出[0] if len(出) == 1 else ['']
        if g[0] == '做量' and g[3] == f[3] and re.fullmatch('[\\d./]+', str(g[6])) and (F(g[6]) + F(再) >= 0):
            return [[*g[:6], str(F(g[6]) + F(再)), *g[7:]]]
        if g[0] == '移轉' and isinstance(g[6], list):
            return [[*g[:6], ['算', '差', g[6], 再], *g[7:]]]
        raise 分不清('幾倍再加減，算不出是從哪個數算起')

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
        if (誰 := __import__('事實_比較').第幾個(空, f, 看)):
            return 誰
        if 空['缺'] == '人' and 空['原字'].lower().startswith('it@') and 性質(f).get('底物'):
            import 事實_一共
            if (誰 := 事實_一共.做那件事的(看, f[4])):
                return 誰
        if 空['代號'] != f[5] or 空['原字']:
            return None
        前 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != f[1]]
        if _每多久.search(str(f[6])) and str(f[8]).lstrip('-') != 'x':
            快們 = list(dict.fromkeys((g[3] for g in 前 if g[0] == '做率' and g[3] != 看.換(f[3], 看.帳.填) and _同動作({g[4].lower()}, {f[4].lower()}))))
            return (快們[0], '前面做同一件事、說過多快的那個') if len(快們) == 1 else (None, 題目沒說('每次多做幾個，跟誰比沒說'))
        if str(f[8]).lstrip('-') != 'x':
            上次 = next((g for g in reversed(前) if g[0] == '做量' and _同動作({g[4].lower()}, {f[4].lower()})), None)
            誰們 = {g[3] for g in 前 if g[0] == '做量' and _同動作({g[4].lower()}, {f[4].lower()})}
            if 上次 and 上次[3] != 看.換(f[3], 看.帳.填) and (上次[3] in 看.提過) and (看.提過[上次[3]].類 != '人'):
                return (上次[3], '前面做同一件事的那個') if len(誰們) == 1 else None
            return (上次[3], '他自己前面那一次') if 上次 and 上次[3] == 看.換(f[3], 看.帳.填) else None
        他們 = list(dict.fromkeys((g[3] for g in 前 if g[0] == '做量' and g[3] != 看.換(f[3], 看.帳.填) and _同動作({g[4].lower()}, {f[4].lower()}))))
        return (他們[0], '前面做同一件事的那個') if len(他們) == 1 else (None, 題目沒說('多做了幾個，跟誰比沒說')) if 他們 or len(前) == 1 else None

    def 沒算到(self, f, 要, 看):
        return None

    def 找(self, 要, 事們, 看):
        if 要[7] not in ('差', '倍') or str(要[8]).lstrip('-') != 'x' or (要[7] == '倍' and _單位(要[6])[0] == '同'):
            return super().找(要, 事們, 看)
        if 要[6] == '同' and len((單 := {_單位(g[5])[0]: g[5] for g in 事們 if g[0] == '做量' and g[3] == 要[3] and _同動作({g[4].lower()}, {要[4].lower()})})) == 1:
            要 = [*要[:6], *單.values(), *要[7:]]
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
        底種 = _單位(性質(要).get('底物', '').replace(' ', '·') or 要[6])[0]
        if not 日 and 要[3] == 要[5] and ('底物' not in 性質(要)):
            別 = 看.哪天(要)
            次們 = [_做的那天(g, 看) for g in 事們 if g[0] == '做量' and g[3] == 要[3] and _同動作({g[4].lower()}, {要[4].lower()}) and (_單位(g[5])[0] == 種)]
            另 = [d for d in 次們 if d != 別]
            if len(別) != 1 or len(次們) != 2 or len(另) != 1 or (len(另[0]) != 1):
                return (None, '跟哪一次比，沒說清楚')
            日 = next(iter(另[0]))
        那天的 = lambda d: {g[1] for g in 事們 if _做的那天(g, 看) == {d}}
        from 時間速度讀者 import 說多久
        多久長 = 種 == '時' and 說多久(看.原形(要[4]))
        for 誰, 動, 天, 種 in ((要[3], 要[4], next(iter(別), ''), 種), (要[5], 乙動, 日, 底種 if '底物' in 性質(要) else 種)):
            全 = [t for t in 趟們 if t.主 == 誰 and t.類 in ('走', '做', *(('事', '停') if 多久長 else ())) and (多久長 or _同動作(t.動, {動.lower()})) and (not 天 or t.哪幾筆 & 那天的(天))]
            if not 全 and 多久長 and (誰 in 看.提過):
                全 = [t for t in 趟們 if t.類 == '停' and any((格 == '依' and w.lower() == 看.叫(誰).lower().split()[-1] for f in 看.帳.事實 if f[1] in t.哪幾筆 and f[1] in 看.源們 for 格, _, w in 看.文們(f)))]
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
        if (再 := __import__('事實_比物').再差(要)):
            出[0] = f'({出[0]} - ({F(再) * 倍}))'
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
    趟們, 率的 = (配趟(事們, 看.角色), {f[1] for f in 事們 if f[0] == '做率'})
    漏 = next((t for t in 趟們 if t.速 and (not t.流) and (t.速[0] in 流的) and (not any((o.流 and o.主 == t.主 and (o.速 == t.速) and (not t.哪幾筆 & 率的) for o in 趟們)))), None)
    return f"{看.叫(漏.主)} {'、'.join(sorted(漏.動))} 是進來還是出去，沒讀到" if 漏 else ''

def _灌唯一那桶(事們, 看) -> list:
    import 單位換算
    from 基本.查 import 字的用處
    桶們 = {(f[3], _單位(看.叫(f[5]))[0]) for f in 看.帳.事實 if f[0] == '率' and ['性質', '上限'] in f and (f[3] in 看.提過)}
    趟們 = [t for t in 配趟(事們, 看.角色) if t.速]
    if len(桶們) != 1 or not 趟們 or any((t.流 or '時' in t.量 or (t.速[0] != next(iter(桶們))[1] and (not 單位換算.倍(t.速[0], next(iter(桶們))[1]))) or (not any(('灌進去' in 字的用處(看.原形(w)) for w in t.動))) for t in 趟們)):
        return []
    for t in 趟們:
        t.流 = ['做流', '', '', t.主, '', '', '外', next(iter(桶們))[0]]
    return 趟們

def _桶的尺(桶, 有, 這, 看):
    if 有:
        return 看.叫(有[0][4])
    return next((看.叫(f[5]) for f in 看.帳.事實 if f[0] == '率' and f[3] == 桶 and (['性質', '上限'] in f)), 這[0].速[0])

def _倒掉加進(桶: str, 有: list, 這: list, 事們: list, 看) -> tuple:
    import 單位換算
    底 = _桶的尺(桶, 有, 這, 看)

    def 換(字):
        名 = 看.叫(字)
        return F(1) if 名 == 底 else 單位換算.倍(名, 底)
    if any((換(f[4]) != 1 for f in 有)):
        return (F(0), False)
    if any((單位換算.單位(看.叫(t.流[5])) and (not 換(t.流[5])) for t in 這)):
        return (F(0), False)
    別桶 = {f[3] for f in 事們 if f[0] == '量' and 換(f[4])} - {桶}
    淨 = F(0)
    動過 = [f for f in 事們 if f[0] == '移轉' and (not str(f[1]).endswith('.流'))]
    for f in 動過:
        倍 = 換(f[5])
        if not 倍:
            continue
        if f[4] == 桶 and f[3] in 看.提過 and (看.提過[f[3]].類 == '容器') and (f[3] != 桶):
            原事 = next((g for g in 看.帳.事實 if g[0] == '移轉' and g[1] == f[1]), None)
            if 原事 and any((d['代號'] == 原事[4] and (not d['原字']) for d in 語.取欄(看.帳.行們, '空'))):
                return (F(0), False)
        自己 = 桶 in f[3:5]
        if not 自己 and '外' in f[3:5] and any((p in 看.提過 and 看.提過[p].類 == '容器' for p in f[3:5])):
            continue
        if not 自己 and (別桶 or '外' not in f[3:5]):
            return (F(0), False)
        if not re.fullmatch('\\d+(?:[./]\\d+)?', str(f[6])):
            return (F(0), False)
        出 = f[3] == 桶 if 自己 else f[4] == '外'
        淨 += 倍 * (-F(str(f[6])) if 出 else F(str(f[6])))
    return (淨, True)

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
    成 = {g[3]: F(str(g[4])) * F(str(g[7])) for g in 事們 if g[0] == '比較' and g[6] == '倍' and re.fullmatch('[\\d./]+ [\\d./]+', f'{g[4]} {g[7]}')}
    有 = [[*f[:5], str(成[f[5]]), *f[6:]] if f[5] in 成 else f for f in 有]
    if any((not re.fullmatch('[\\d./]+', str(f[5])) for f in 有)):
        return (None, f'{看.叫(桶)} 現在有多少，還要先算')
    一次, 清楚 = _倒掉加進(桶, 有, 這, 事們, 看)
    if not 清楚:
        return (None, f'{看.叫(桶)} 中間動過多少，說得不夠清楚')
    有 = [[*f[:5], str(F(str(f[5])) + 一次), *f[6:]] for f in 有] if 一次 else 有
    if any(('時' in t.量 for t in 這)) or any((f[0] == '取分' and 桶 in f[3:5] and (not str(f[1]).endswith('.流')) for f in 事們)) or len({str(f[5]) for f in 有}) > 1 or (not 有 and 原 != 'fill'):
        return (None, f'{看.叫(桶)} 現在有多少、流了多久，說得不夠清楚')
    空的 = 原 == 'fill' and all((看.源們[f[1]][4] == '當作滿的' for f in 有))
    import 螺旋語 as 語
    if 空的 and (壞 := 語.取欄(看.帳.行們, '不懂')):
        return (None, f"有一句沒讀懂，不能當作 {看.叫(桶)} 是空的：{壞[0]['原句']}")
    if 空的 and any((t.流[6] == 桶 for t in 這)) and (min(這, key=lambda t: int(str(t.流[1])[1:].split('.')[0])).流[6] == 桶):
        return (None, 題目沒說(f'{看.叫(桶)} 先往外流，裡面本來有多少沒說'))
    if 空的:
        看.記下(f'{看.叫(桶)} 一開始是空的', '要裝滿它，又沒說裡面已經有多少')
    import 單位換算
    底 = _桶的尺(桶, 有, 這, 看)

    def 同尺(字, 值):
        倍 = 單位換算.倍(字, 底)
        if 倍 is None:
            if 字 in ('工時', '時', '長') or (單位換算.單位(字) and 單位換算.單位(底)):
                return None
            return 值
        return 值 * 倍
    速度們 = [同尺(t.速[0], t.速[1] if t.流[7] == 桶 else -t.速[1]) for t in 這]
    現量 = 一次 if 空的 else _值(有[0][5])
    限 = {同尺(看.叫(f[5]), _值(f[6])) for f in 看.帳.事實 if f[0] == '率' and f[3] == 桶 and (['性質', '上限'] in f)}
    if None in 速度們 or None in 限:
        return (None, f'{看.叫(桶)} 流速、現量與上限的單位對不上')
    淨 = sum(速度們)
    if 現量 < 0 or any((現量 > 上限 for 上限 in 限)):
        return (None, 題目沒說(f'{看.叫(桶)} 的量比裝得下的多，或比 0 少，題目自己對不上'))
    差 = -現量
    if 原 == 'fill':
        if len(限) != 1:
            return (None, f'{看.叫(桶)} 裝滿是多少，沒說')
        差 += 限.pop()
    if not 淨 or 差 / 淨 <= 0:
        return (None, 題目沒說(f"照這樣流，{看.叫(桶)} 不會{('滿' if 原 == 'fill' else '空')}"))
    return (f'({差}) / ({淨}) / ({種[1]})', '')

def _多久到那麼多(要, 事們, 看) -> tuple | None:
    種 = _單位(要[5])
    到 = [f for f in 看.同問 if f[0] == '做量' and f[3] == 要[3] and (f[4] == 要[4])]
    存 = 看.原形(要[4]) in 用處的字('存起來')
    if 種[0] != '時' or str(要[6]) != 'x' or (看.原形(要[4]) != 'have' and (not 存)) or (len(到) != 1) or (len(看.同問) != 1):
        return None
    物, 倍 = _單位(到[0][5].split('·of·')[0])
    趟們 = [t for t in 配趟(事們, 看.角色) if t.流 and t.速 and (要[3] in t.流[6:8])]
    if 存:
        if len(趟們) < 2 or len({t.流[7] == 要[3] for t in 趟們}) < 2 or any((f[0] == '量' and f[3] == 要[3] and (str(f[5]) != 'x') for f in 事們)):
            return None
        事們 = [*事們, ['量', 'S0.起', 't0', 要[3], 到[0][5], '0']]
    有 = [f for f in 事們 if f[0] == '量' and f[3] == 要[3] and (str(f[5]) != 'x')]
    有 = 有 or [[*f[:5], f[6]] for f in 事們 if f[0] == '做量' and f[3] == 要[3] and (看.原形(f[4]) == 'have') and (_單位(f[5])[0] == 物) and (f[2] != 要[2])]
    第幾 = lambda f: int(str(f[1])[1:].split('.')[0])
    開始 = min((第幾([0, x]) for t in 趟們 for x in t.哪幾筆), default=0)
    先動 = [f for f in 事們 if f[0] == '移轉' and 要[3] in f[3:5] and (not str(f[1]).endswith('.流')) and 有 and (第幾(有[0]) < 第幾(f) < 開始) and re.fullmatch('\\d+(?:[./]\\d+)?', str(f[6]))]
    if not 趟們 or len(有) != 1 or (not re.fullmatch('-?[\\d./]+', str(有[0][5]))) or any(('時' in t.量 or t.速[0].split('·')[0] != 物 for t in 趟們)) or any((f[0] in ('移轉', '取分') and 要[3] in f[3:5] and (not str(f[1]).endswith('.流')) and (not any((f is g for g in 先動))) for f in 事們)):
        return (None, f'{看.叫(要[3])} 現在有多少、每次變多少，說得不夠清楚')
    每 = sum((t.速[1] if t.流[7] == 要[3] else -t.速[1] for t in 趟們)) * 種[1] / 倍
    起, 迄 = (_值(有[0][5]) + sum((_值(f[6]) * (1 if f[4] == 要[3] else -1) for f in 先動)), _值(到[0][6]))
    if not 每 or (迄 - 起) / 每 <= 0:
        return (None, 題目沒說(f'照這樣變，{看.叫(要[3])} 不會到 {迄}'))
    差, 每 = (f'{迄} - {起}', 每) if 每 > 0 else (f'{起} - {迄}', -每)
    import 單位換算
    一份一份 = not 單位換算.單位(物) or 物 in ('dollar', 'cent')
    return (f'上整 ({差}) ÷ {每}' if 一份一份 else f'({差}) / ({每})', '')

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
        準 += [f for f in 同種 if f not in 準 and (_同一種做({f[4]}, {要[4]}, f[3], 看) or '回程' in 看.角色(f).split('·'))]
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
    種 = _單位(要[5])[0] if 要[0] == '做量' else '時'
    率們 = [f for f in 事們 if f[0] == '做率' and _單位(f[5])[0] == 種]
    if 種 == '時' or (種 != '長' and (not (len(率們) == 1 and 看.原形(率們[0][4]) == 看.原形(要[4])))):
        return 事們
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
    if 種 != '長' and (not 時們) and ([f[5] for f in 刻們] != ['起', '止']):
        刻們 = __import__('事實_進出').開到關(事們) or 刻們
    elif 時們 or [f[5] for f in 刻們] != ['起', '止']:
        return 事們
    if len(刻們) != 2:
        return 事們
    單, 久 = 鐘._相減(*刻們, 鐘._隔幾天(*刻們))
    g = ['做量', f'{刻們[0][1]}久', 刻們[0][2], 誰, 動, 單, 久]
    看.抄來源(刻們[0], g, '走')
    return [*事們, g]

def _只數容器(事們, 要) -> list:
    if 要[0] != '做量' or '·of·' in 要[5] or any((f is not 要 and f[0] == '做量' and (_單位(f[5])[0] == _單位(要[5])[0]) for f in 事們)):
        return 事們
    return [[*f[:5], 要[5], *f[6:]] if f[0] == '做量' and f[3:5] == 要[3:5] and _省掉of(f[5].lower(), _單位(要[5])[0]) else f for f in 事們]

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
                看.記下(f'{看.叫(f[3])} 有 {幾們[0][5]} 個一起做', f'算進去 {幾們[0][1]}：一個做的乘上去')
        出.append(f)
    return 出

def _同一次買的(事們, 要) -> list:
    準 = [f for f in 事們 if f[0] == '做率' and f[3:5] == 要[3:5] and (_單位(f[5]) == _單位(要[5])) and isinstance(_值(f[7]), F)] if 要[0] in ('做量', '做率') else []
    import 文法部件
    if len(準) < 2 or '錢' not in 文法部件.型別(要[5].lower()) or any((g[0] == '做量' and g[1].split('.')[0] == 準[0][1].split('.')[0] for g in 事們)) or (len({f[1].split('.')[0] for f in 準}) != 1) or (len({f[6] for f in 準}) != 1) or any((_每幾(f) != 1 for f in 準)):
        return 事們
    合 = [*準[0][:7], str(sum((_值(f[7]) for f in 準))), *準[0][8:]]
    return [合 if f is 準[0] else f for f in 事們 if f not in 準[1:]]

def _上一班多久(要, 趟們, 人們, 種, 倍, 看):
    from 概念.一趟 import _是停
    from 基本.查 import 字的用處
    班 = [t for t in 趟們 if t.主 in 看.提過 and '上班的一段' in 字的用處(看.叫(t.主).lower().split()[-1]) and ('時' in t.量)]
    if 種 != '時' or 看.原形(str(要[4])) != 'work' or len(班) != 1 or 看.同問 or any((t.主 in 人們 and t not in 班 and (t.類 != '停') for t in 趟們)):
        return None
    停 = [t for t in 趟們 if t.類 == '停' and '時' in t.量]
    if not 停 and any((_是停(w, 'v') for w in 看.沒說多少的動作())):
        return (None, 題目沒說('休息了多久，沒說'))
    if len({*班, *停}) != len(趟們):
        return (None, '除了上班和休息還說了別的時間，不知道算不算在裡面')
    if 停:
        看.各份 = [*getattr(看, '各份', []), f"{_名(班[0], '時')} / ({倍})", '(' + ' + '.join((_名(t, '時') for t in (*班, *停))) + f') / ({倍})']
    return ('(' + ' - '.join((_名(t, '時') for t in (*班, *停))) + f') / ({倍})', '')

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

def _一起進出(事們: list, 句們: set) -> list:
    句 = lambda f: f[1].split('.')[0]
    幾 = lambda t: int(re.sub('\\D', '', str(t)) or 0)
    主們 = {p for f in 事們 if f[0] == '做流' and 句(f) in 句們 for p in f[6:8] if p != '外'}
    有 = [i for i, f in enumerate(事們) if f[0] == '量' and f[3] in 主們 and (str(f[5]) != 'x')]
    首 = next((i for i, f in enumerate(事們) if 句(f) in 句們), None)
    晚說 = 首 is not None and len(有) == 1 and (有[0] > 首)
    if 晚說:
        事們 = [[*f[:2], 't0', *f[3:]] if i == 有[0] else f for i, f in enumerate(事們)]
    if 首 is None or (len(句們) < 2 and (not 晚說)):
        return 事們
    末 = max((f[2] for f in (*(f for f in 事們 if 句(f) in 句們), *(事們[i] for i in 有))), key=幾)
    進 = {句(f) for f in 事們 if f[0] == '做流' and f[6] == '外' and (句(f) in 句們)}
    動的 = sorted(([*f[:2], 末, *f[3:]] for f in 事們 if 句(f) in 句們), key=lambda f: 句(f) not in 進)
    界 = 有[-1] + 1 if 晚說 else 首
    return [*(f for f in 事們[:界] if 句(f) not in 句們), *動的, *(f for f in 事們[界:] if 句(f) not in 句們)]

def _過了多久(事們, 要, 看) -> list:
    過們 = [f for f in 看.同問 if 看.角色(f) == '過了']
    if len(過們) != 1 or 要[0] == '目標' or 拿(要[0]).用得到同問(要, 看.同問, 看):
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
    return _一起進出(出, {f[1].split('.')[0] for f in 出 if f[1].endswith('過')})

def _問整趟多快(問句: str, 主們: set, 長: str, 時: str) -> str:
    if not (問 := 問整趟多快.問的(問句)):
        return ''
    if 問.長 and 問.時:
        長, 時 = (問.長, 問.時)
    主 = 問.誰 or (next(iter(主們)) if len(主們) == 1 else '')
    主 = 主 if not 主 or 主[:1].isupper() else f'The {主}'
    return f'{主} travels x {長} per {時}.' if 主 and 長 and 時 else ''

def _問平均多快(看) -> bool:
    return any((問整趟多快.問的(d['原問句']) for d in 語.取欄(看.帳.行們, '問法')))

def 問平均多快(看) -> bool:
    return _問平均多快(看)

def _問停著多快(看) -> bool:
    import 詞形
    from 概念.一趟 import 是停
    for d in 語.取欄(看.帳.行們, '問法'):
        for m in re.finditer('\\bwhile\\s+([a-z]+)\\b', d['原問句'], re.I):
            w = 詞形.動詞原形(m.group(1).lower()) or m.group(1).lower()
            if 是停(w, 'v'):
                return True
    return False

def _照題目的單位(們: list) -> tuple:
    單 = {_單位(w)[0]: w for f in 們 for w in f[5:-1] if isinstance(w, str) and _單位(w)[0] in ('長', '時')} if len({_單位(w) for f in 們 for w in f[5:-1] if isinstance(w, str) and _單位(w)[0] == '長'}) == 1 else {}
    時單 = next((f[6] for f in 們 if f[0] == '做率'), '')
    return (單.get('長', ''), 時單 or ('hour' if _單位(單.get('長', ''))[1] >= 1000 and 單.get('時', '').lower().startswith('min') else 單.get('時', '')))

def _整趟平均(中, 要, 事們, 看) -> tuple:
    if _問停著多快(看):
        return (None, '問的是停著的時候多快，停著沒有在走')
    if 要[5] == 要[6] == 'speed' and all((單們 := _照題目的單位([f for f in 事們 if f[0] in ('做量', '做率')]))):
        要 = [*要[:5], *單們, *要[7:]]
    趟們 = 配趟(事們, 看.角色)
    停 = [t for t in 趟們 if t.類 == '停' and t.主 == 中[0].主]
    import 事實_平均快慢
    依據 = list(事實_平均快慢.這趟的事(中[0].主, 事們, 看)) if len({t.主 for t in 中}) == 1 else 事們
    if _單位(要[5])[0] == '長' and (因 := _英制公制(要[5], 依據)):
        return (None, 因)
    if _單位(要[5])[0] == '長' and _單位(要[6])[0] == '時' and (_每幾(要) == 1) and (分開 := 事實_平均快慢.分開說的(中[0].主, 事們, 看)):
        return (f'({分開[0]}) / ({分開[1]}) * ({_單位(要[6])[1] / _單位(要[5])[1]})', '')
    if _單位(要[5])[0] != '長' or _單位(要[6])[0] != '時' or _每幾(要) != 1 or any((t.加 or (not {'長', '時'} <= {*t.量} and (t.速 is None or not {'長', '時'} & {*t.量})) for t in 中)) or any(('時' not in t.量 for t in 停)):
        return (None, '每一段走多遠、走多久沒有都說，算不出整趟平均多快')
    不含停 = any((問.不含停 for 問 in filter(None, (問整趟多快.問的(d['原問句']) for d in 語.取欄(看.帳.行們, '問法')))))
    長, 時 = (' + '.join((_名(t, 種) for t in 們)) for 種, 們 in (('長', 中), ('時', 中 if 不含停 else [*中, *停])))
    for 問 in filter(None, (問整趟多快.問的(d['原問句']) for d in 語.取欄(看.帳.行們, '問法'))):
        幾, 單 = 問.說 or ('', '')
        種, 倍 = _單位(單) if 單 else ('', 0)
        各 = [t.量.get(種) for t in ([*中, *停] if 種 == '時' else 中)]
        if 單 and (種 not in ('長', '時') or not all((isinstance(x, F) for x in 各)) or sum(各) != F(幾) * 倍):
            return (None, 題目沒說(f'說整趟 {幾} {單}，跟一段一段加起來的對不上，或有一段沒說'))
    看.各份 = [*getattr(看, '各份', []), *(f"{_名(t, '時')} / ({_單位(要[6])[1]})" for t in 中)]
    return (f'({長}) / ({時}) * ({_單位(要[6])[1] / _單位(要[5])[1]})', '')

@登記
class 做率(_做):
    說每一個 = True

    def 接手(self, 要, 事們, 看):
        return 要[0] == '量' and __import__('概念.幾個人做', fromlist=['問幾人']).問幾人(要, 事們, 看)
    分單複 = False
    名, 看同問 = ('做率', True)

    def 整理(self, 事們, 要, 看):
        if __import__('概念.幾個人做', fromlist=['問幾人']).問幾人(要, 事們, 看):
            return (事們, 要)
        import 事實_離
        事們, 要 = __import__('事實_水流').換(事們, 要, 看)
        事們, 要 = _說了一個月幾天(*弄完的樣子.弄過的不算剩(事們, 要, 看), 看)
        事們 = _幾種合起來(事們, 要, 看)
        事們 = _那趟多久(事實_離.不重算那段路(事們, 看), 要, 看)
        要 = _問每一個做的(事們, 要, 看)
        from 概念 import 那幾個在做
        事們 = 那幾個在做.每段幾台(事們, 要, 看)
        return (_過了多久(_不到一天(_同一次買的(_接幾隻(_接每一個(_問哪一件(_接工時(事們, 要, 看), 要, 看), 要, 看), 要, 看), 要), 要, 看), 要, 看), 要)

    def 換問句(self, 問句):
        if (開 := __import__('概念.行成事實_水流', fromlist=['拿開']).拿開(問句)):
            單 = f' x {self.走的[1]} per {self.走的[2]}' if self.走的[1] and self.走的[2] else ' x fast'
            return [f"{句[:-1].replace(' x fast', 單)} {' '.join((問句[起:迄] for 起, 迄, _ in 開[1]))}." for 句 in self.換問句(開[0])]
        if (m := re.fullmatch("(?:What (?:is|was) the speed of|How fast (?:is|was)) (?P<s>(?:the|[A-Z][a-z]+'s) (?:[a-z]+ ){0,2}?[a-z]+)(?: in (?P<u>km/h|mph|[a-z]+ per [a-z]+))?\\?", 問句)):
            單 = m['u'] or f'{self.走的[1]} per {self.走的[2]}' if self.走的[1] and self.走的[2] else m['u']
            return [f"{m['s'][0].upper()}{m['s'][1:]} travels x {單}."] if 單 else []
        if (句 := __import__('問整趟多快').問哪段多快(問句)):
            return [句]
        if (句 := _問整趟多快(問句, *self.走的)):
            return [句]
        if (m := re.fullmatch('How long (?:does|did|will|would) it take (?P<誰>the [a-z]+ |[A-Z][a-z]+ )?(?P<餘>to (?!spend\\b)[a-z]+ .+)\\?', 問句)) and _單位(self.走的[2])[0] == '時':
            return [f"It takes {m['誰'] or ''}x {self.走的[2].rstrip('s')}s {m['餘']}."]
        if (m := re.fullmatch('(?:What distance|How (?:many (?P<單>[a-z]+)|far)) (?:per|an?|each|every) (?P<時>[a-z]+)(?: (?:does|did|do) (?P<s>[A-Za-z ]+?) [a-z]+| is (?:that|this|it))?\\?', 問句)) and _單位(m['時'])[0] == '時':
            名, 單 = (m['s'] or (next(iter(self.走的[0])) if len(self.走的[0]) == 1 else ''), m['單'] or self.走的[1])
            名 = 名 if not 名 or m['s'] or 名[0].isupper() else f'the {名}'
            return [f"{名[0].upper()}{名[1:]} travels x {單} per {m['時']}."] if 名 and _單位(單)[0] == '長' else []
        if (m := re.fullmatch("How fast (?P<助>does|did|do) (?P<s>(?:(?:the|his|her|its|[A-Z][a-z]+'s) (?:[a-z]+ ){0,2})?[A-Za-z]+) (?P<v>[a-z]+)\\?", 問句)):
            import 詞形
            變 = 詞形.動詞變化(m['v'])
            動 = 變.get('過') if m['助'] == 'did' else m['v'] if m['助'] == 'do' else 變.get('三')
            快 = f'{self.走的[1]} per {self.走的[2]}' if ' ' in m['s'] and self.走的[1] and self.走的[2] else 'fast'
            return [f"{m['s'][0].upper()}{m['s'][1:]} {動} x {快}."] if 動 else []
        m = re.fullmatch("What (?:is|was) (?P<s>his|her|its|that|the|the [a-z]+'s|[A-Z][a-z]+'s) speed(?: in (?P<u>km/h|mph|[a-z]+ per [a-z]+))?\\?", 問句)
        if not m:
            return []
        單 = m['u'] or (f'{self.走的[1]} per {self.走的[2]}' if self.走的[1] and self.走的[2] else '')
        if not 單:
            return []
        主 = {'his': 'He', 'her': 'She', 'its': 'It', 'that': 'It', 'the': 'It'}.get(m['s']) or m['s'][0].upper() + m['s'][1:-2]
        return [f'{主} travels x {單}.']

    def 有得問(self, 行們):
        import 看表
        帳 = 看表.指揮帳(行們)
        們 = [f for f in 帳.事實 if f[0] in ('做量', '做率')]
        走遠的 = [f for f in 們 if _單位(f[5])[0] == '長'] or 們
        self.走的 = ({帳.提過[f[3]].字 for f in 走遠的 if f[3] in 帳.提過}, *_照題目的單位(們))
        return True
    走的 = (set(), '', '')

    def 用得到同問(self, 要, 同問, 看) -> bool:
        from 概念 import 幾個人做
        if 幾個人做.問幾人(要, [看.換(g, 看.帳.填) for g in 看.帳.事實], 看, 同問):
            return True
        return 要[0] == '量' and '剩下' in 看.問法 and 拿('做流').用得到同問(要, 同問, 看) and any((弄完的樣子.是弄過的(f, f[3], 要[4], 看) for f in 看.帳.事實 if f[0] == '做率'))
    也問 = ('做量',)

    def 算用到(self, 字, 問句, 要):
        問 = 問整趟多快.問的(問句)
        return True if 字.lower() == 'one' and ' one ' in 問句 and (要[0] == '做率') and ('x' in 要) else bool(問 and 問.說 and (問.說[0] == str(__import__('數詞').整數詞().get(字.lower(), 字))))

    @staticmethod
    def _整趟多快(要, 事們, 看):
        from 概念 import 幾段路
        from 概念.一趟 import 是停
        趟們 = 配趟(事們, 看.角色)
        走 = [t for t in 趟們 if t.類 in ('走', '做')]
        誰 = {t.主 for t in 走}
        中 = [t for t in 走 if t.主 in 要[3].split('+') or t.主 == '無' or 要[3] == '無' or __import__('概念.走一段', fromlist=['是路']).是路(看.叫(要[3]) if 要[3] in 看.提過 else '')]
        if len(誰 - {'無'}) > 1 and 要[3] == '無' or not 中:
            return (None, 題目沒說('是誰走的那一趟，沒說'))
        if (段 := 幾段路.第幾(看.角色(要))):
            段 = int(段[1:-1])
            中 = [t for t in 中 if t.段 == 段 or (not t.段 and 段 == 2 and t.回程)] or (中[:1] if 段 == 1 and len(中) == 2 and 中[1].回程 else [])
            if len(中) != 1 or not (中[0].速 or {'長', '時'} <= {*中[0].量}):
                return (None, 題目沒說('問的那一段走多遠、走多久，沒說'))
            趟們 = 中
        elif (因 := 幾段路.沒說齊(趟們, 看)):
            return (None, 因)
        if (不知 := {w for w in 看.沒說多少的動作() if 是停(w, 'v')}):
            return (None, 題目沒說(f'{不知.pop()} 了多久，沒說'))
        if any((_有一段沒說多久(t, 事們, 看) for t in 中)):
            return (None, 題目沒說('有一段做多久，沒說'))
        用 = {x for t in 走 if t.主 in {*(t.主 for t in 中), '無'} for x in t.哪幾筆}
        單們 = [f for f in 事們 if f[0] in ('做量', '做率') and f[1] in 用]
        長 = {f[5].lower() for f in 單們 if _單位(f[5])[0] == '長'}
        時 = {f[6].lower() for f in 單們 if f[0] == '做率' and _單位(f[6])[0] == '時'} or {f[5].lower() for f in 單們 if f[0] == '做量' and _單位(f[5])[0] == '時' and (f[1] in {x for t in 中 for x in t.哪幾筆})}
        if len({_單位(w)[1] for w in 長}) != 1 or len({_單位(w)[1] for w in 時}) != 1:
            return (None, '快慢要用哪一種單位，沒說')
        要 = [*要[:5], next(iter(長)), next(iter(時)), *要[7:]]
        他的 = [f for f in 事們 if f[3:4] in ([t.主] for t in 中) or f[1] in 用 or f[0] not in ('做量', '做率')]
        if 段:
            if (整 := _整趟平均([t for t in 走 if t.主 in {中[0].主, '無'}], 要, 他的, 看))[0]:
                看.各份 = [*getattr(看, '各份', []), 整[0]]
        if not 段 and len(中) == 1 and (not any((t.類 == '停' for t in 趟們))) and 中[0].速:
            return (f"{_名(中[0], '速')} * ({_單位(next(iter(時)))[1] / _單位(next(iter(長)))[1]})", '')
        if 段:
            for f in 單們:
                if f[1] not in 中[0].哪幾筆 or (中[0].速 and f[0] == '做量'):
                    看.記下(str(f[7] if f[0] == '做率' else f[6]), '問的是另一段，用不到')
            if 中[0].速:
                return (f"{_名(中[0], '速')} * ({_單位(next(iter(時)))[1] / _單位(next(iter(長)))[1]})", '')
            return (f"{_名(中[0], '長')} / {_名(中[0], '時')} * ({_單位(next(iter(時)))[1] / _單位(next(iter(長)))[1]})", '')
        return _整趟平均(中, 要, 他的, 看)

    @_看幾隻
    def 找(self, 要, 事們, 看):
        if _問停著多快(看):
            return (None, '問的是停著的時候多快，停著沒有在走')
        if {'整趟', '平均'} & {*看.角色(要).split('·')}:
            return self._整趟多快(要, 事們, 看)
        中 = [t for t in 配趟(事們, 看.角色) if t.主 in 要[3].split('+') and (t.類 in ('走', '做') and _同動作(t.動, {要[4].lower()}) or (t.類 == '走' and _問平均多快(看)))]
        if 中 and _問平均多快(看) and (不知 := {w for w in 看.沒說多少的動作() if __import__('概念.一趟', fromlist=['_是停'])._是停(w, 'v')}):
            return (None, 題目沒說(f'{不知.pop()} 了多久，沒說'))
        if (len(中) > 1 and ('合計' in 看.角色(要) or '合計' in getattr(看, '問法', ()) or _問平均多快(看)) or (中 and ('合計' in {*getattr(看, '問法', ()), *看.角色(要).split('·')} or _問平均多快(看)) and any((t.類 == '停' and t.主 == 中[0].主 for t in 配趟(事們, 看.角色))))) and (not 看.同問):
            return _整趟平均(中, 要, 事們, 看)
        if len(中) > 1 and (not 看.同問) and (len((有快 := [t for t in 中 if t.速 or '時' in t.量])) == 1) and (len({t.主 for t in 中}) == 1) and (not 有快[0].加):
            中 = 有快
        都做 = len(中) > 1 and _同一句的(中, 看) and all((t.速 and t.速[0] == 中[0].速[0] == _單位(要[5])[0] and (t.每時 == _一天()) and ('時' not in t.量) for t in 中)) and (_單位(要[6])[0] == '時') and (not 看.同問)
        if 都做:
            return ('(' + ' + '.join((_名(t, '速') for t in 中)) + f') * ({_單位(要[6])[1] * _每幾(要) / _單位(要[5])[1]})', '')
        if len(中) > 1 and (not 看.同問) and (_單位(要[5])[0] == _單位(要[6])[0] == '時') and (_單位(要[6])[1] == _一天()) and all(('時' in t.量 and t.哪幾筆 and all((x.endswith('久') for x in t.哪幾筆)) for t in 中)):
            return (f"({' + '.join((str(t.量['時']) for t in 中))}) / {_單位(要[5])[1]}", '')
        if (合 := _幾個人一起多快(中, 要, 事們, 看)):
            return (合, '')
        from 概念 import 分到兩處
        if not 中 and _單位(要[6])[0] == '時' and (份 := 分到兩處.每一處幾個(看, 詞形.動詞原形(要[4]) or 要[4], 詞形.單(要[5].lower()))):
            return (份, '')
        if not 中 or (len(中) > 1 and len({t.速 for t in 中}) != 1) or (中[0].速 is None and len(中) > 1) or any((g[0] != '做流' for g in 看.同問)):
            return (None, f"{'、'.join(map(看.叫, 要[3].split('+')))} 做了 {len(中)} 趟，不知道問哪一趟的快慢")
        if any((_有一段沒說多久(t, 事們, 看) for t in 中)):
            整趟 = [F(問.說[0]) * _單位(問.說[1])[1] for d in 語.取欄(看.帳.行們, '問法') if (問 := 問整趟多快.問的(d['原問句'])) and 問.說 and (_單位(問.說[1])[0] == '時')]
            if len(整趟) == 1 and len(中) == 1 and (整趟[0] > 中[0].量.get('時', 0)) and (_單位(要[5])[0] in 中[0].量):
                return (f'{_名(中[0], _單位(要[5])[0])} / {整趟[0]} * ({_單位(要[6])[1] / _單位(要[5])[1]})', '')
            return (None, 題目沒說('有一段做多久，沒說'))
        if 中[0].合組 and 中[0].合組 != frozenset(要[3].split('+')):
            return (None, '題目只說大家加起來多少，一個人多少沒說')
        if 要[5] in ('speed', 'fast'):
            單們 = [f for f in 事們 if f[0] in ('做量', '做率')]
            長 = {_單位(w)[1] for f in 單們 for w in f[5:6] if _單位(w)[0] == '長'}
            時 = {_單位(w)[1] for f in 單們 for w in (f[5:6] if f[0] == '做量' else f[6:7]) if _單位(w)[0] == '時'}
            if len(長) != 1 or len(時) != 1 or (not any((k in 中[0].量 for k in ('長', '時'))) and (not any((f[0] == '做率' and f[3] == 中[0].主 for f in 單們)))):
                return (None, '快慢要用哪一種單位，沒說')
            return (f"{_名(中[0], '速')} * ({時.pop() / 長.pop()})", '')
        if (因 := _英制公制(要[5], 事們)):
            return (None, 因)
        if (因 := _整天都在做(看, 中[0], _單位(要[6])[1])):
            return (None, 因)
        週 = 中[0].週幾 if re.fullmatch('(?i)weeks?', 要[6]) else None
        倍 = (週 * _一天() if 週 else _單位(要[6])[1]) * _每幾(要) / _單位(要[5])[1]
        return (f"{_名(中[0], '速')} * ({倍})", '')

def _幾個人一起多快(中: list, 要, 事們, 看) -> str:
    誰們, 種 = (要[3].split('+'), _單位(要[5])[0])
    if len(誰們) < 2 or 種 == '長' or 要[5] in ('speed', 'fast') or (sorted((t.主 for t in 中)) != sorted(誰們)) or any((t.類 != '做' or t.速 is None or t.合組 or t.週幾 for t in 中)) or any((g[0] != '做流' for g in 看.同問)):
        return ''
    問 = ' '.join((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')))
    if re.search(f"(?i)\\b(?:they|the [a-z]+s) {字式('每一個')}\\b", 問) or any((_單位(w)[0] != '時' for w in re.findall(f"(?i)\\b{字式('每一個')} ([a-z]+)\\b", 問))):
        return ''
    率們 = [f for f in 事們 if f[0] == '做率' and f[3] in 誰們]
    if len(率們) != len(誰們) or any((_單位(f[5])[0] != 種 for f in 率們)) or any((_整天都在做(看, t, _單位(要[6])[1]) for t in 中)):
        return ''
    倍 = _單位(要[6])[1] * _每幾(要) / _單位(要[5])[1]
    return ' + '.join((f"{_名(t, '速')} * ({倍})" for t in 中))

@登記
class 做流(_做):
    名, 是事件, 跟著時間變 = ('做流', True, True)

    def 用得到同問(self, 要, 同問, 看) -> bool:
        還要 = 要[0] == '目標' and 要[6] == '有' and (要[5] == 'x')
        過 = [f for f in 同問 if not (還要 and f[0] == '目標')]
        return (要[0] == '量' or 還要) and len(過) == 1 and (過[0][0] == '做量') and (_單位(過[0][5])[0] == '時')

    def 整理(self, 事們, 要, 看):
        事們 = __import__('事實_進出').歸到桶(事們, 看)
        要 = __import__('事實_進出').問流了多少(要, 事們, 看)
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
        if 要[0] == '量' and __import__('事實_進出').滿出來([*事們, *補], 要[3], 看):
            raise 分不清(題目沒說(f'{看.叫(要[3])} 裝不下那麼多，會滿出來'))
        return (_一起進出([*事們, *補], {f[1].split('.')[0] for f in 補}), 要)

    def 帳格(self, 參):
        return [(x, 參[2]) for x in 參[3:5] if x != '外']

    def 補(self, 空, f, 看):
        if 空['代號'] in f[6:8] and 空['缺'] == '東西':
            單 = self._量字(f, 看)
            桶 = list(dict.fromkeys((看.換(p, 看.帳.填) for g in 看.帳.事實 if g[0] == '量' for p, o in 看.帳格(g) if 看.叫(o).lower().split(' of ')[0].rstrip('s') == 單)))
            桶 = 桶 or list(dict.fromkeys((看.換(g[3], 看.帳.填) for g in 看.帳.事實 if g[0] == '裝載' and 看.叫(g[4]).lower().split(' of ')[0].rstrip('s') == 單)))
            桶 = 桶 or list(dict.fromkeys((看.換(g[3], 看.帳.填) for g in 看.帳.事實 if g[0] == '率' and 性質(g).get('上限') is not None and (看.叫(g[5]).lower().split(' of ')[0].rstrip('s') == 單))))
            桶 = 桶 or list(dict.fromkeys((p for g in 看.帳.事實 if g[0] == '做流' and g[1] != f[1] and (self._量字(g, 看) == 單) for p in (看.換(x, 看.帳.填) for x in g[6:8]) if p in 看.提過 and (p != 看.換(g[3], 看.帳.填) or 看.提過[p].類 == '容器'))))
            桶 = 桶 or list(dict.fromkeys((p for g in 看.帳.事實 if g[0] == '裝載' and g[4] == '外' and ((p := 看.換(g[3], 看.帳.填)) in 看.提過) and __import__('事實_進出').是容量(單))))
            桶 = 桶 or list(dict.fromkeys((p for g in 看.帳.事實 if g[0] == '尺寸' and g[4] == '高' and ((p := 看.換(g[3], 看.帳.填)) in 看.提過) and (看.提過[p].類 == '容器') and __import__('事實_進出').是容量(單))))
            if len(桶) == 1:
                return (桶[0], '前面裝著水的那個')
            if 桶:
                return (None, '有好幾個桶，沒說是哪一個')
            if 空['原字'] and ' ' in 看.叫(f[3]) and (空['原字'].rpartition('@')[0].lower() == 看.叫(f[3]).lower().split()[-1]) and (f[6] == '外') and (sum((g[0] == '做流' and g[6] == '外' for g in 看.帳.事實)) > 1):
                return ('那裡', '沒說流到哪裡，記在那裡')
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
        字 = 看.叫(f[5]).lower().split()
        if len(字) > 1 and 字[0] in 用處的字('新來的') and (原 := [o for o, x in 看.提過.items() if x.字.lower() == ' '.join(字[1:])]):
            f = [*f[:5], 原[0], *f[6:]]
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
單位 = _單位
叫名 = _名
每幾 = _每幾
同動作 = _同動作
不知進出 = _不知進出

def 只有停著沒說做多久(事們: list, 問們: list, 填: dict, 源: dict) -> str:

    def _解填(v):
        看過 = set()
        while isinstance(v, str) and v in 填 and (v not in 看過):
            看過.add(v)
            v = 填[v]
        return v

    def _角(f):
        s = 源.get(f[1])
        return str(s[4]).split('·')[0] if s and len(s) > 4 else ''
    事, 問事 = ([[*f[:3], *map(_解填, f[3:])] for f in 們] for 們 in (事們, 問們))
    if any((f[0] == '做量' and _單位(f[5])[0] == '時' for f in 問事)):
        return ''
    for f in 事:
        if f[0] != '做率' or len(f) < 8 or _單位(f[6])[0] != '時':
            continue
        主 = f[3]
        有停 = any((g[0] == '做量' and len(g) >= 7 and (g[3] == 主) and (_單位(g[5])[0] == '時') and (_角(g) == '停') for g in 事))
        if not 有停:
            continue
        有做 = any((g[0] == '做量' and len(g) >= 7 and (g[3] == 主) and (_單位(g[5])[0] == '時') and (_角(g) != '停') for g in 事))
        有鐘 = any((g[0] == '事刻' and len(g) >= 6 and (g[3] == 主) for g in 事))
        有路 = any((g[0] == '做量' and len(g) >= 7 and (g[3] == 主) and (_單位(g[5])[0] == _單位(f[5])[0]) and ('x' not in map(str, g)) for g in 事))
        if 有做 or 有鐘 or 有路:
            continue
        if any((g[0] == '做量' and len(g) >= 7 and (g[3] == 主) and (_單位(g[5])[0] != '時') for g in 問事)) or any((g[0] == '移轉' and len(g) >= 7 and (g[4] == 主) and (_單位(g[5])[0] != '時') for g in 問事)) or any((g[0] == '份' and len(g) >= 7 and (g[3] == 主) and (_單位(g[4])[0] != '時') for g in 問事)):
            return '只有停著的時間，沒說做了多久'
    return ''
