# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 用處的字
from 事實種類 import 一種, 分不清, 登記, 題目沒說

def _拆(名: str) -> tuple:
    import 詞形
    頭, _, 裡 = 名.lower().replace('·', ' ').partition(' of ')
    幹 = lambda s: ' '.join([*s.split()[:-1], 詞形.幹(s.split()[-1]) or s.split()[-1]]) if s else ''
    return (幹(頭), 幹(裡))

def _差幾倍(甲: str, 乙: str):
    import 單位換算
    (a, x), (b, y) = (_拆(甲), _拆(乙))
    if x and y and (x != y):
        return None
    return 1 if a == b else 單位換算.倍(a.split()[-1], b.split()[-1])

def _同樣或幾份(甲: str, 乙: str):
    import 文法部件
    份 = lambda w: _拆(w)[0].split()[-1:] in (['serving'], ['portion'])
    人 = lambda w: '人' in 文法部件.型別((_拆(w)[0].split() or [''])[-1])
    return _差幾倍(甲, 乙) or (1 if 份(甲) and 人(乙) or (份(乙) and 人(甲)) else None)

def _算過(看) -> set:
    return 看.__dict__.setdefault('配算過', set())

def _做出來(g, 看) -> bool:
    from 基本.查 import 動作類
    return 動作類(看.動詞(g)) == '做出'

def _問句原文(看) -> str:
    from 事實_升降 import _原問句
    return _原問句(看)

def _買得到(g, 看) -> bool:
    from 基本.查 import 動作類
    return 動作類(看.動詞(g)) == '用錢換進來' and (re.search('(?i)\\b(?:can|could|enough)\\b', _問句原文(看)) is not None or _中文說能(_問句原文(看)))

def _一個用的們(做的, 人, 看, 錢=False) -> list:
    們 = []
    for f in 看.帳.事實:
        f = 看.換(f, 看.帳.填)
        if f[0] == '配' and str(f[8]) == '1' and re.fullmatch('\\d+(?:/\\d+)?', str(f[6])) and (_差幾倍(f[7], 看.叫(做的)) == 1) and (f[3] in ('無', 人) or (f[3] in 看.提過 and 看.提過[f[3]].類 not in ('人', '動物'))):
            同 = [o for o in 看.提過 if _差幾倍(看.叫(o), f[5]) == 1]
            帳上 = {o for g in 看.帳.事實 for _, o in 看.帳格(看.換(g, 看.帳.填))}
            有數 = {g[4] for g in 看.帳.事實 if g[0] == '量' and 'x' not in g}
            們.append((f, max(同, key=lambda o: (o in 有數, o in 帳上, _拆(看.叫(o)) == _拆(f[5])), default=''), F(f[6])))
        elif f[0] == '目標' and (f[3] == 做的 or (f[3] in 看.提過 and 看.提過[f[3]].類 not in ('人', '動物') and (看.叫(f[3]).lower().endswith(f' {看.叫(做的).lower()}') or {*map(lambda x: 看.叫(x).lower().split()[-1], (f[3], 做的))} <= 用處的字('照著做的')))) and re.fullmatch('\\d+(?:/\\d+)?', str(f[5])) and (f[4] in 看.提過):
            們.append((f, f[4], F(str(f[5]))))
        elif f[0] == '率' and f[4] == 做的 and re.fullmatch('\\d+(?:/\\d+)?', str(f[6])) and (f[5] in 看.提過) and (看.提過[f[5]].類 == '錢' if 錢 else 看.提過[f[5]].類 not in ('錢', '時間', '人')):
            們.append((f, f[5], F(str(f[6]))))
        elif f[0] == '移轉' and f[3] == 做的 and (f[4] == '外') and str(f[6]).isdigit() and (f[5] in 看.提過) and any((isinstance(x, list) and x[:2] == ['性質', '每個'] for x in f)) and (__import__('基本.查', fromlist=['動作類']).動作類(看.動詞(f)) == '用掉'):
            們.append((f, f[5], int(f[6])))
    return 們 if len({物 for _, 物, _ in 們}) == len(們) else []

def _幾個一共用(做的, 人, 看) -> list:
    們 = [f for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '配' and _同樣或幾份(f[7], 看.叫(做的)) == 1]
    if len(們) != 1 or not all((re.fullmatch('\\d+(?:/\\d+)?', str(x)) for x in (們[0][6], 們[0][8]))) or str(們[0][8]) in ('0', '1') or (not (們[0][3] in ('無', 人) or (們[0][3] in 看.提過 and 看.提過[們[0][3]].類 not in ('人', '動物')))) or 看.角色(們[0]).endswith('·記了'):
        return []
    f, = 們
    有數 = {g[4] for g in 看.帳.事實 if g[0] == '量' and 'x' not in g}
    料 = [o for o in 看.提過 if _差幾倍(看.叫(o), f[5]) == 1 and o in 有數]
    return [(f, 料[0], F(f[6]) / F(f[8]))] if len(料) == 1 else []

def _一個用幾個(做的, 人, 看, 錢=False, 料=None):
    們 = [x for x in _一個用的們(做的, 人, 看, 錢) if 料 in (None, x[1])]
    return 們[0] if len(們) == 1 else None

def _手上幾個(人, 物, 看):
    共 = None
    for g in (看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' not in g):
        if g[0] == '量' and g[3] in (人, '那裡') and (g[4] == 物):
            共 = F(g[5]) if 共 is None and str(g[5]).isdigit() else '亂'
        elif g[0] in ('移轉', '取分') and g[5] == 物 and (人 in g[3:5]):
            共 = '亂' if not str(g[6]).isdigit() or 共 == '亂' else (共 or 0) + (int(g[6]) if g[4] == 人 else -int(g[6]))
    return None if 共 == '亂' else 共

def _先用完的(們: list, 人, 看):
    夠 = [(有 // x[2], i) for i, x in enumerate(們) if x[2] and (有 := _手上幾個(人, x[1], 看)) is not None]
    return 們[min(夠)[1]] if len(夠) == len(們) else None

def _做法號們(要, 看) -> set:
    return {f[1] for f, _, _ in _一個用的們(要[5], 要[4], 看, 錢=_買得到(要, 看))} if _問做幾個(要, 看) else set()

def 是做法(f, 要, 看) -> bool:
    return f[1] in _做法號們(要, 看)

def _做了用幾個(要, 事們, 看) -> str:
    if 要[0] != '移轉' or 要[4] != '外' or 要[6] != 'x' or (看.動詞(要) != 'use') or any((g[0] == '移轉' and g[3] == 要[3] and (g[5] == 要[5]) and (g[4] == '外') and ('x' not in map(str, g)) for g in 事們)):
        return ''
    做 = [(g, 一個) for g in map(lambda g: 看.換(g, 看.帳.填), 看.帳.事實) if g[0] == '移轉' and g[3:5] == ['外', 要[3]] and re.fullmatch('\\d+(?:/\\d+)?', str(g[6])) and _做出來(g, 看) and (一個 := _一個用幾個(g[5], 要[3], 看, 料=要[5]))]
    做 = 做 or [(g, 一個) for g in map(lambda g: 看.換(g, 看.帳.填), 看.帳.事實) if g[0] == '做量' and g[3] == 要[3] and re.fullmatch('\\d+(?:/\\d+)?', str(g[6])) for o in 看.提過 if _差幾倍(看.叫(o), g[5]) == 1 and (一個 := _一個用幾個(o, 要[3], 看, 料=要[5]))]
    if len(做) != 1:
        return ''
    _算過(看).add(做[0][1][0][1])
    return f'({做[0][0][6]}) * ({做[0][1][2]})'

def 乘過了(f, 要, 看) -> bool:
    return bool(_做了用幾個(要, 看.事們, 看)) and f[1] in _算過(看)

def _照走的路(要, 看):
    if 要[0] != '移轉' or 要[4] != '外' or 要[6] != 'x' or (要[5] not in 看.提過) or ('剩下' in 看.問法):
        return None
    import 單位換算
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' not in g]
    長 = lambda w: (u := 單位換算.單位(str(w).split('·')[0])) and u.dim.startswith('長度')
    配們 = [f for f in 表 if f[0] == '配' and _差幾倍(f[5], 看.叫(要[5])) and 長(f[7])]
    if len(配們) != 1 or (配們[0][3] in 看.提過 and 配們[0][3] != 要[3]) or any((g[0] == '移轉' and g[3] == 要[3] and (g[5] in 看.提過) and _差幾倍(配們[0][5], 看.叫(g[5])) for g in 表)):
        return None
    return (配們[0], [g for g in 表 if g[0] == '做量' and g[3] == 要[3] and 長(g[5]) and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(g[6]))])

def _問做幾個(要, 看):
    if 要[0] != '移轉' or 要[3] != '外' or 要[6] != 'x' or (要[5] not in 看.提過) or (not ((買 := _買得到(要, 看)) or _做出來(要, 看))):
        return None
    們 = _一個用的們(要[5], 要[4], 看, 錢=買)
    一個 = 們[0] if len(們) == 1 else _先用完的(們, 要[4], 看) if 們 and (not 買) else None
    if 一個 and any((g[0] == '裝載' and 看.換(g[4], 看.帳.填) == 一個[1] and (g[1].split('.')[0] == 一個[0][1].split('.')[0]) for g in 看.帳.事實)):
        return None
    return 一個 if 一個 and 一個[1] in 看.提過 else None

def _平常這樣做(f, 看) -> bool:
    用 = next((源[4] for 源 in (看.源們[g[1]] for g in 看.帳.事實 if g[0] == '移轉' and g[1].split('.')[0] == f[1].split('.')[0] and (g[4] == '外') and (g[1] in 看.源們))), '')
    return 用.lower() in ((原 := 看.原形(用)), f'{原}s', f'{原}es')

def _中文說能(問句: str) -> bool:
    if 問句.isascii():
        return False
    import 接基本行
    return any((d['情形'] == '能' for d in 語.取欄(接基本行.基本行(問句), '動')))

def _盡量做(看) -> bool:
    return any((g[0] == '裝載' and 看.角色(g) == '盡量裝' for g in 看.帳.事實))

def _剩的零頭(要, 看):
    if 要[0] != '量' or 要[5] != 'x' or 要[4] not in 看.提過 or (not (_盡量做(看) and '剩下' in 看.問法 or re.search('(?i)\\bleft ?over\\b', _問句原文(看)))):
        return None
    們 = [f for f in 看.帳.事實 if f[0] == '配']
    價 = [f for f in map(lambda f: 看.換(f, 看.帳.填), 看.帳.事實) if f[0] == '率' and 看.提過.get(f[5]) and (看.提過[f[5]].類 == '錢') and (f[4] in 看.提過) and (看.提過[f[4]].類 not in ('時間', '人'))]
    做過 = any((g[0] in ('移轉', '裝載', '做量') for g in 看.帳.事實 if 看.角色(g) != '盡量裝'))
    if not 們 and len(價) == 1 and (not 做過) and (價[0][5] == 要[4]) and str(價[0][6]).isdigit():
        return int(價[0][6])
    if len(們) != 1 or 做過 or 看.換(們[0], 看.帳.填)[8] != '1' or (not str(們[0][6]).isdigit()) or (_差幾倍(們[0][5], 看.叫(要[4])) != 1):
        return None
    return int(們[0][6])

def _逐個配(f, 看) -> bool:
    每 = 用處的字('每一個')
    return f[1] in 看.源們 and any((格 == '每值' and 字.lower() in 每 for 格, _, 字 in 看.文們(f)))

def 照配用到(f, 要, 看) -> bool:
    return _照配換(要, 看) is not None and f[0] != '配'

def _照配換(要, 看):
    欄 = {'量': (3, 4, 5), '移轉': (None, 5, 6), '目標': (3, 4, 5), '做量': (3, 5, 6), '裝載': (3, 4, 5)}
    if 要[0] not in ('量', '移轉', '裝載', '做量') or 要[欄[要[0]][2]] != 'x' or '剩下' in 看.問法 or (len(看.帳.事實) > 40):
        return None
    名 = lambda o: 看.叫(o) if o in 看.提過 else str(o)
    數 = lambda v: re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(v)) is not None
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != 要[1]]
    配們, 問 = ([f for f in 表 if f[0] == '配'], 名(要[欄[要[0]][1]]))
    if len(配們) != 1 or not 數(配們[0][6]) or (not 數(配們[0][8])) or any(('x' in map(str, g) for g in 表)) or 看.角色(配們[0]).endswith('·記了'):
        return None
    f, = 配們
    用, 做 = (_差幾倍(f[5], 問), _差幾倍(f[7], 問))
    if bool(用) == bool(做):
        return None
    那邊 = f[7] if 用 else f[5]
    有 = [(g, 名(g[欄[g[0]][1]]), g[欄[g[0]][2]]) for g in 表 if g[0] in 欄]
    這次 = [(g, 物, 幾) for g, 物, 幾 in 有 if _同樣或幾份(那邊, 物)]
    if len(這次) != 1 or not 數(這次[0][2]) or any((_差幾倍(物, 問) for _, 物, _ in 有)) or (len(有) != 1):
        return None
    誰們 = {x for x in (f[3], *這次[0][0][3:5]) if x in 看.提過 and 看.提過[x].類 == '人'}
    if f[3] in 誰們 and len(誰們) > 1:
        return None
    _, 物, 幾 = 這次[0]
    物 = 物 if _差幾倍(那邊, 物) else 那邊
    得 = F(幾) * (F(f[6]) / F(f[8]) if 用 else F(f[8]) / F(f[6])) if F(f[6]) and F(f[8]) else F(1, 2)
    問的 = 看.提過.get(要[欄[要[0]][1]])
    if 得.denominator > 1 and (問的 is None or 問的.類 not in ('單位', '錢', '時間', '度量')):
        return None
    return ['配', 要[1], 要[2], '無', f[4], 問, 'x', 物, str(幾)] if 用 else ['配', 要[1], 要[2], '無', f[4], 物, str(幾), 問, 'x']

@登記
class 配(一種):
    名, 分單複, 看同問, 重播欄 = ('配', False, True, ('誰', '動作', '用的', '用幾個', '做的', '做幾個'))

    def 哪個動作(self, 參, 角色):
        return str(參[1]).strip('"')

    def 可寫(self, 文們):
        return {'無', *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 補(self, 空, f, 看):
        if 空['缺'] == '人' and any((g[0] == '配' and g[1] != f[1] and (g[3] == '無') for g in 看.帳.事實)) and (not any((x.類 == '人' for x in 看.提過.values()))):
            return ('無', '一個要用幾個，誰做都一樣')
        if 空['缺'] == '數':
            from 基本.查 import 用處的字
            字 = 空['原字'].split('@')[0].lower()
            if 字 in 用處的字('一個') or 字 in 用處的字('每一個'):
                return ('1', f'{字}＝1')
        return None

    def 變成(self, f, 看):
        return [f]

    def 整理(self, 事們, 要, 看):
        if (中 := _問做幾個(要, 看)) and 中[0][0] == '配' and 看.角色(中[0]).endswith('·記了') and any((g[0] == '量' and g[4] == 中[1] for g in 事們)):
            if not _平常這樣做(中[0], 看):
                raise 分不清(題目沒說(f'已經做的那一個 {中[0][7]} 算不算，沒說'))
            不是 = lambda g: g[0] == '移轉' and g[1].split('.')[0] == 中[0][1].split('.')[0]
            事們 = [g for g in 事們 if not 不是(g)]
            if getattr(看, '出', None):
                看.出 = [g for g in 看.出 if not 不是(g)]

        def 是做法(g) -> bool:
            return g[0] == '移轉' and g[4] == '外' and any((f[0] == '配' and 看.角色(f).endswith('·記了') and (f[4] == 看.角色(g)) and (f[1].split('.')[0] == g[1].split('.')[0]) and any((h[0] == '移轉' and h[3] == '外' and (h[1].split('.')[0] != f[1].split('.')[0]) and _做出來(h, 看) and (h[5] in 看.提過) and (_差幾倍(看.叫(h[5]), f[7]) == 1) for h in 事們)) for f in 看.帳.事實))
        if (做法們 := [g[1] for g in 事們 if 是做法(g)]):
            事們 = [g for g in 事們 if g[1] not in 做法們]
            if getattr(看, '出', None):
                看.出 = [g for g in 看.出 if g[1] not in 做法們]
        新 = []
        for g in 事們:
            if g[0] != '移轉' or g[3] != '外' or (not re.fullmatch('\\d+(?:/\\d+)?', str(g[6]))) or (not _做出來(g, 看)):
                continue
            for k, (f, 料物, 幾) in enumerate(_一個用的們(g[5], g[4], 看) or _幾個一共用(g[5], g[4], 看)):
                if 料物 not in 看.提過:
                    continue
                if f[0] == '配' and 看.角色(f).endswith('·記了') and (f[1].split('.')[0] == g[1].split('.')[0]):
                    continue
                有料的 = {h[3] for h in 事們 if h[0] == '量' and h[4] == 料物 and ('x' not in map(str, h))}
                誰的料 = '那裡' if 有料的 == {'那裡'} else g[4]
                新.append((g, ['移轉', f"{g[1]}裡{k or ''}用", g[2], 誰的料, '外', 料物, str(F(str(g[6])) * 幾)]))
                看.抄來源(g, 新[-1][1], 'use')
                _算過(看).add(f[1])
        from 基本.查 import 動作類
        問配 = 要[0] == '配' or bool(_剩的零頭(要, 看)) or (要[1] in 看.源們 and 看.源們[要[1]][5] in ('起初', '原本'))
        中問 = _問做幾個(要, 看)
        走路 = _照走的路(要, 看)
        改量 = {}
        for f in 事們:
            if f[0] != '配' or f[1] in _算過(看) or 看.角色(f).endswith('·記了') or 問配 or (中問 and f[1] in _做法號們(要, 看)) or (走路 and 走路[0][1] == f[1]) or (動作類(看.原形(str(f[4]))) != '用掉') or _逐個配(f, 看) or (not re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(f[6]))) or (not re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(f[8]))):
                continue
            if any((g is not f and g[0] != '配' and ('x' not in map(str, g)) and any((x in 看.提過 and _差幾倍(看.叫(x), f[7]) for x in g[3:] if isinstance(x, str))) for g in 事們)):
                continue
            import 文法部件
            if f[3] == '無' and '人' in 文法部件.型別((_拆(f[7])[0].split() or [''])[-1]):
                continue
            有料 = [(h, 倍) for h in 事們 if h[0] == '量' and 'x' not in map(str, h) and (h[4] in 看.提過) and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(h[5])) and (倍 := _差幾倍(f[5], 看.叫(h[4])))]
            誰 = f[3] if f[3] in 看.提過 else ''
            合 = {(h[3], h[4], 倍) for h, 倍 in 有料 if h[3] == 誰} or ({(h[3], h[4], 倍) for h, 倍 in 有料 if h[3] == '那裡'} if 誰 else {(h[3], h[4], 倍) for h, 倍 in 有料})
            if len(合) != 1:
                continue
            誰的料, 料物, 倍 = next(iter(合))
            量 = F(f[6]) * F(倍)
            同 = [h for h, _ in 有料 if h[2] == f[2] and h[3] == 誰的料 and (h[4] == 料物)]
            if len(同) == 1:
                舊 = 改量.get(同[0][1], F(同[0][5]))
                if 舊 - 量 < 0:
                    raise 分不清(f'{看.叫(料物)} 沒那麼多')
                改量[同[0][1]] = 舊 - 量
            else:
                新.append((f, ['移轉', f'{f[1]}裡用', f[2], 誰的料, '外', 料物, str(量)]))
                看.抄來源(f, 新[-1][1], 'use')
            _算過(看).add(f[1])
        換量 = lambda g: [*g[:5], str(改量[g[1]]), *g[6:]] if g[0] == '量' and g[1] in 改量 else g
        接 = lambda 們: [換量(x) for g in 們 for x in (g, *(y for h, y in 新 if h[1] == g[1]))]
        if (新 or 改量) and getattr(看, '出', None):
            看.出 = 接(看.出)
        return (接(事們) if 新 or 改量 else 事們, 要)

    def 沒算到(self, f, 要, 看):
        if '剩下' in 看.問法 and (因 := self._做之前還是之後(f, 看)):
            return 因
        if 乘過了(f, 要, 看):
            return None
        if (走 := _照走的路(要, 看)) and 走[0][1] == f[1]:
            return None if 走[1] else 題目沒說('每走多遠用多少說了，這一次走多遠沒說')
        if _照配換(要, 看):
            return None
        if 看.角色(f).endswith('·記了') or f[1] in _算過(看) or f[1] in getattr(看, '率記', {}).get('分掉的做', ()) or (f[1] in _做法號們(要, 看)) or _剩的零頭(要, 看):
            return None
        問 = [看.叫(x) if x in 看.提過 else x for x in 要[3:] if isinstance(x, str)]
        if '剩下' in 看.問法 and (not re.search('(?i)\\bleft ?over\\b', _問句原文(看))) and (str(f[8]) == '1') and (f[3] in 看.提過) and (看.提過[f[3]].類 == '人') and any((_差幾倍(str(x), f[5]) for x in 問 if re.search('[a-z]', str(x)))) and (not any((g is not f and g[0] != '配' and ('x' not in map(str, g)) and any((x in 看.提過 and _差幾倍(看.叫(x), f[7]) for x in g[3:] if isinstance(x, str))) for g in 看.帳.事實))):
            return 題目沒說(f'做一個 {f[7]} 用多少說了，做了幾個沒說')
        有 = lambda 物: [g for g in 看.帳.事實 if g is not f and g[0] != '配' and ('x' not in map(str, g)) and any((x in 看.提過 and _差幾倍(看.叫(x), 物) for x in g[3:] if isinstance(x, str)))]
        from 基本.查 import 動作類
        if 要[0] == '量' and any((_差幾倍(str(x), f[5]) for x in 問 if re.search('[a-z]', str(x)))) and 有(f[5]) and (not 有(f[7])) and (not ('剩下' in 看.問法 and 動作類(看.原形(str(f[4]))) == '用掉')):
            return None
        return '說的是用多少做多少，這樣問還不會算' if 要[0] != '配' and any((re.search('[a-z]', str(x)) and _差幾倍(str(x), y) for x in 問 for y in (f[5], f[7]))) else None

    @staticmethod
    def _做之前還是之後(f, 看) -> str:
        原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
        句 = lambda g: 原.get(g[1][1:].split('.')[0], g[1])
        換 = lambda x: 看.叫(看.換(x, 看.帳.填)) if 看.換(x, 看.帳.填) in 看.提過 else str(x)
        做 = [g for g in 看.帳.事實 if g[0] == '移轉' and _差幾倍(str(f[7]), 換(g[5])) == 1]
        料 = [g for g in 看.帳.事實 if g[0] == '量' and str(g[5]).isdigit() and (_差幾倍(str(f[5]), 換(g[4])) == 1)]
        撞 = next((h for g in 做 for h in 料 if 句(g) == 句(h) and int(g[1][1:].split('.')[0]) < int(h[1][1:].split('.')[0])), None)
        return f'{撞[5]} 個 {換(撞[4])} 是做之前有的，還是做完剩的，沒說' if 撞 else ''

    def 接手(self, 要, 事們, 看):
        if (走 := _照走的路(要, 看)) and 走[1]:
            _算過(看).add(走[0][1])
            return True
        if self._這次用了幾個(要, 看) is not None or _剩的零頭(要, 看) or self.要用的(要, 事們) or _做了用幾個(要, 事們, 看):
            return True
        return _問做幾個(要, 看) is not None and (not any((g[0] == '移轉' and g[5] == 要[5] and ('x' not in map(str, g)) for g in 事們)))

    @staticmethod
    def _這次用了幾個(要, 看):
        if (換了 := _照配換(要, 看)):
            return 換了
        if 要[0] != '移轉' or 要[3] != '外' or 要[6] != 'x' or (要[5] not in 看.提過) or {'合計', '剩下'} & {*看.問法}:
            return None
        表 = [g for g in 看.事們 if 'x' not in g]
        句 = lambda g: int(g[1][1:].split('.')[0].split('裡')[0])
        配們 = [f for f in 表 if f[0] == '配' and _差幾倍(f[7], 看.叫(要[5])) == 1]
        if len(配們) != 1:
            return None
        f = 配們[0]
        後 = [g for g in 表 if 句(g) > 句(f)]
        用 = [g for g in 後 if g[0] == '移轉' and g[4] == '外' and (g[3] == 要[4]) and (g[5] in 看.提過) and _差幾倍(f[5], 看.叫(g[5]))]
        if len(用) != 1 or len(後) != 1 or (f[3] in 看.提過 and f[3] != 要[4]):
            return None
        return ['配', 要[1], 要[2], 要[4], f[4], 看.叫(用[0][5]), str(用[0][6]), 看.叫(要[5]), 'x']

    def 找(self, 要, 事們, 看):
        要 = _照配換(要, 看) or 要
        if 要[0] == '裝載':
            return (' + '.join((g[6] for g in self.要用的(要, 事們))), '')
        if (用了 := _做了用幾個(要, 事們, 看)):
            return (用了, '')
        if (幾 := _剩的零頭(要, 看)):
            格 = 看.格們(要[3], 要[4])
            if len(格) != 1:
                return (None, f'{看.叫(要[4])} 有幾個，沒說')
            看.事們.append(['整除', f'{要[1]}整', f't{看.現}', 格[0], str(幾), 'k9801', 'k9802', 'k9803', None])
            return (f'{格[0]} - {幾} * k9801', '')
        if (走 := _照走的路(要, 看)) and 走[1]:
            f, 路們 = 走
            路 = ' + '.join((f'({g[6]}) * ({_差幾倍(g[5], f[7])})' for g in 路們))
            return (f'({f[6]}) * ({_差幾倍(f[5], 看.叫(要[5]))}) * ({路}) / ({f[8]})', '')
        要 = self._這次用了幾個(要, 看) or 要
        if 要[0] == '移轉':
            return self.做得出幾個(要, 事們, 看)
        if (要[6] == 'x') == (要[8] == 'x'):
            return (None, '兩邊都沒寫，或都寫了')
        問做 = 要[8] == 'x'
        中 = []
        for f in 事們:
            if f[0] != '配' or 'x' in (f[6], f[8]):
                continue
            用, 做 = (_差幾倍(f[5], 要[5]), _差幾倍(f[7], 要[7]))
            if 用 and 做:
                中.append((f, 用, 做))
        for f in 事們 if not 中 else ():
            底 = next((x for x in (f[4], f[7] if len(f) > 7 else '') if x in 看.提過), None) if f[0] == '率' else None
            if 底 and f[5] in 看.提過 and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(f[6])):
                g = ['配', f[1], f[2], '無', '', 看.叫(f[5]), str(f[6]), 看.叫(底), '1']
                用, 做 = (_差幾倍(g[5], 要[5]), _差幾倍(g[7], 要[7]))
                if 用 and 做:
                    中.append((g, 用, 做))
        他的 = [x for x in 中 if 要[3] in 看.提過 and x[0][3] == 要[3]]
        中 = 他的 or 中
        if len({(f[5], f[6], f[7], f[8]) for f, _, _ in 中}) != 1:
            return (None, '用多少做多少，' + ('好幾種配法，不知道照哪一種' if 中 else '沒說過'))
        f, 用, 做 = 中[0]
        if f[3] in 看.提過 and 要[3] in 看.提過 and (f[3] != 要[3]):
            return (None, f'{看.叫(要[3])} 是不是也照這樣，沒說')
        if 問做:
            return (f'({f[8]}) * ({做}) * ({要[6]}) / (({f[6]}) * ({用}))', '')
        return (f'({f[6]}) * ({用}) * ({要[8]}) / (({f[8]}) * ({做}))', '')

    @staticmethod
    def 要用的(要, 事們) -> list:
        return [g for g in 事們 if 要[0] == '裝載' and 要[5] == 'x' and (g[0] == '移轉') and g[1].endswith('裡用') and (g[5] == 要[4]) and (要[3] in (g[3], '外', '那裡'))]

    def 做得出幾個(self, 要, 事們, 看):
        _, 料物, 幾 = _問做幾個(要, 看)
        人 = 要[4] if any((p == 要[4] for g in 事們 for p, o in 看.帳格(g) if o == 料物)) else '那裡'
        格 = 看.格們(人, 料物)
        if len(格) != 1:
            return (None, f'{看.叫(料物)} 有幾個，沒說')
        if not _盡量做(看) and (not re.search('(?i)\\b(?:can|could|will|enough)\\b', _問句原文(看))) and (not _中文說能(_問句原文(看))):
            數們 = [g for g in 事們 if (人, 料物) in 看.帳格(g)]
            if len(數們) != 1 or 數們[0][0] != '量' or (not str(數們[0][5]).isdigit()) or int(數們[0][5]) % 幾:
                return (None, 題目沒說(f'{看.叫(料物)} 有沒有用完，沒說'))
        return (f"下整 {格[0]} ÷ {(幾 if F(幾).denominator == 1 else f'({幾})')}", '')

    def 入簿(self, 號, t, 參, 簿):
        return
