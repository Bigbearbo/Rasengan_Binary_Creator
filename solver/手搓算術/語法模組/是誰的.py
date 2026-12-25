# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 機構主人
import 補空格
from 讀者寫行 import 字表
少掉的說不清 = '少掉的那些'
_他的地方說不清 = ('有沒有放進去，沒說', '算不算他有的，沒說', '動的是不是他的，沒說', '，整題都沒說')

def 他的地方說不清(因: str) -> bool:
    return 因.endswith(_他的地方說不清) or 'them 是哪一份，沒說' in 因 or 'the rest 是哪些以外的，沒說' in 因

def 說不清是誰的(因: str) -> bool:
    if 因.startswith('題目說的是') and '，問的是' in 因:
        return True
    if 因.startswith('someone '):
        return False
    return 因.endswith('沒說') and (少掉的說不清 in 因 or ('的那些' in 因 and '是不是從' in 因 and ('來的' in 因))) or ('是不是那些' in 因 and '裡的，沒說' in 因) or ('那幾個' in 因 and '是誰的，沒說' in 因) or ('是不是本來就有的，沒說' in 因)

def 從容器拿的(因: str) -> bool:
    from 大類小類 import _是一種
    處 = re.search('是不是(?:從)? ([a-z]+) (?:來的|的)，沒說$', 因)
    return bool(處) and '不小心' not in 因 and _是一種(處[1], 'container')

def 題目沒說(因: str) -> bool:
    return 說不清是誰的(因) or '算不算進手上有的，沒說' in 因 or (因.startswith('拿走或加進來的') and 因.endswith('沒說是哪一種'))

def 小類(小: str, 大: str) -> bool:
    小, 大 = (小.lower(), 大.lower())
    if 小 != 大 and re.fullmatch('[一-鿿]+', 小) and 小.endswith(大):
        from 基本.中文.斷 import 表
        return 小[:-len(大)] in 表['顏色樣子'].split()
    return 小.endswith(' ' + 大) and (' of ' not in 小 or ' of ' in 大) or 小.startswith(大 + ' of ')

def 算在裡面(小號: str, 大號: str, 提過: dict) -> bool:
    from 大類小類 import _是一種
    if not {小號, 大號} <= {*提過} or ' of ' in 提過[小號].字 or ' of ' in 提過[大號].字:
        return False
    if (提過[小號].類 == '錢') != (提過[大號].類 == '錢'):
        return False
    小, 大 = (詞頭(提過[小號].字), 詞頭(提過[大號].字))
    return 小 != 大 and (_是一種(小, 大) or 提過[小號].類 == 大 or (提過[小號].類 == '人' and 提過[小號].字[:1].isupper() and (大 in ('people', 'person', 'passenger'))))

def 說不準在不在裡面(小號: str, 大號: str, 提過: dict) -> bool:
    import 份與整體
    from 大類小類 import _是一種
    if not {小號, 大號} <= {*提過} or 提過[小號].類 in ('錢', '人', '時間', '單位'):
        return False
    可 = {*份與整體._詞['什麼都可能是']}
    小, 大 = (份與整體.根(詞頭(提過[x].字)) for x in (小號, 大號))
    return 大 in 可 and 小 not in 可 and (not _是一種(小, 大)) and (not (大 == 'toy' and _是一種(小, 'food')))

def 詞頭(名: str) -> str:
    return 名.lower().partition(' of ')[0].split()[-1]

def _手上的小類(人, 物, 提過, 有量) -> list:
    return [] if (人, 物) in 有量 or 物 not in 提過 else [o for q, o in 有量 if q == 人 and o in 提過 and 小類(提過[o].字, 提過[物].字)]

def 歸到(f, 提過, 有量):
    小 = _手上的小類(f[3], f[5], 提過, 有量)
    return 小[0] if len(小) == 1 else None

def _別的地方(f: list, 處: str, 看) -> list:
    return [詞頭(x.字) for 號, 們 in 看.帳.提到們 if f'S{號}.' in f[1] + '.' for x in 們 if x.號 not in (*f[3:6], 處) and 詞頭(x.字) != 詞頭(看.提過[處].字)]

def _像別家(字: str) -> bool:
    return 字 in 機構主人._載()['機構'] or 補空格.是地方(字)

def 說了別的地方(f: list, 看) -> bool:
    return f[4] in 看.提過 and any(map(_像別家, _別的地方(f, f[4], 看)))

def _在外面(f: list, 處: str, 看) -> bool:
    from 大類小類 import _是一種
    機 = 機構主人._載()
    問處 = 詞頭(看.提過[處].字)
    if 補空格.是地方(問處) and 問處 not in 機['機構']:
        return False
    return any((x == y or _是一種(x, y) for x in _別的地方(f, 處, 看) for y in 機['那裡的人']['外面的地方']))

def _自己帶的(f: list, 看) -> bool:
    名 = 看.提過[f[5]].字.lower().split() if f[5] in 看.提過 else []
    return bool({*名[:1], *(字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依')} & {*機構主人._載()['那裡的人']['自己帶的']})

def _歸那裡(f: list, 表: list, 看, 問的人) -> list:
    機, 提過 = (機構主人._載(), 看.提過)
    那 = 機['那裡的人']
    人 = f[4] if f[3] == '外' else f[3] if f[4] == '外' else ''
    if f[0] != '移轉' or 人 not in 提過 or f[5] not in 提過 or (not 提過[人].字.islower()) or (人 in 問的人):
        return f
    同 = [x for x in 提過 if x == f[5] or 詞頭(提過[x].字) == 詞頭(提過[f[5]].字)]
    有, 經手 = ({g[3] for g in 表 if g[0] == '量' and g[4] in 同}, {x for g in 表 if g[0] == '移轉' and g[1] != f[1] and (g[5] in 同) for y in g[3:5] for x in 看.帳.可能是(y)})
    可 = {*機['機構'], *(x for 種 in ('員工', '客人') for 地們 in 那[種].values() for x in 地們)}
    處們 = [p for p in {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]} if p in 提過 and 詞頭(提過[p].字) in 可]
    處, 職, 動 = (處們[0] if len(處們) == 1 else '', 詞頭(提過[人].字), 看.動詞(f))
    if not 處 or (有 | 經手 - {'外'} - _那裡的(提過, 處)) - {處} or any((_像別家(x) for x in _別的地方(f, 處, 看))) or _自己帶的(f, 看):
        return f
    if _是(職, 提過[處], '員工'):
        得 = {*機['自己人得'], *那['員工也得']} - ({*機['外人拿']} if 詞頭(提過[處].字) in 那['店'] else set())
        return [*f[:3], 處, *f[4:]] if f[4] == '外' else [*f[:4], 處, *f[5:]] if 動 in 得 else f
    if _是(職, 提過[處], '客人'):
        if f[3] == '外' and 動 in [*機['外人拿'], *那['客人也拿']]:
            return [*f[:3], 處, *f[4:]]
        if f[4] == '外' and 動 in 機['外人給'] and (動 not in 那['不算給那裡']):
            return [*f[:4], 處, *f[5:]]
    return f

def _是(職: str, 處, 哪種: str) -> bool:
    機, 地 = (機構主人._載(), 詞頭(處.字))
    return 地 in 機['那裡的人'][哪種].get(職, ()) or (哪種 == '員工' and 地 in 機['只在這裡算自己人'].get(職, ()))

def _那裡的(提過: dict, 處: str) -> set:
    return {x for x in 提過 if 提過[x].字.islower() and any((_是(詞頭(提過[x].字), 提過[處], 種) for 種 in ('員工', '客人')))}

def _加到自己帳上(f: list, 表: list, 看, 問的人) -> bool:
    from 大類小類 import _是一種
    if f[0] != '移轉' or f[4] not in 看.提過 or f[4] in 問的人 or (看.動詞(f) != 'add'):
        return False
    有 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]}
    return f[3] in 有 and f[4] not in 有 and _是一種(詞頭(看.提過[f[4]].字), 'tally')
_壞的 = None

def _是壞的(名: str) -> bool:
    global _壞的
    if _壞的 is None:
        import json
        from pathlib import Path
        表 = json.loads((Path(__file__).parent / '知識庫' / '二分屬性.json').read_text(encoding='utf-8'))['屬性']
        _壞的 = {x for 組 in 表 if 組['名'] == '好壞' for x in 組['值'][1]}
    return 名.lower().split()[0] in _壞的

def 原本就在裡面(f: list, 表: list, 看) -> bool:
    return f[0] == '移轉' and f[3] == '外' and (f[5] in 看.提過) and (看.動詞(f) in 字表()['發現的動作']) and _是壞的(看.提過[f[5]].字) and any((g[0] == '量' and g[3] == f[4] and (g[4] in 看.提過) and 小類(看.提過[f[5]].字, 看.提過[g[4]].字) for g in 表))

@lru_cache(None)
def _是拿走(動詞: str) -> bool:
    from 詞網帳 import wn
    return 動詞 in 字表()['從地方拿的動作'] or any((h.name() in ('take.v.04', 'take.v.08', 'remove.v.01') for x in wn.synsets(動詞, 'v')[:3] for p in x.hypernym_paths() for h in p))

def _只有一堆(f: list, 表: list, 看, 問的人) -> list:
    import 描述入口
    from 基本.查 import 動作是
    提過, 動詞 = (看.提過, 看.動詞(f))
    人 = f[4] if f[3] == '外' else f[3]
    if f[0] != '移轉' or 人 not in 提過 or 提過[人].類 != '人' or (f[5] not in 提過) or (人 in 問的人) or (動詞 in 動作是('買') | 動作是('賣')) or (動詞 in 字表()['不小心少掉的動作'] and (not {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {'them', 'these', 'those', 'the'})) or (f[3] == '外' and (not _是拿走(動詞))):
        return f
    同 = {x for x in 提過 if x == f[5] or 詞頭(提過[x].字) == 詞頭(提過[f[5]].字)}
    處們 = {g[3] for g in 表 if g[0] == '量' and g[4] in 同}
    處, = 處們 if len(處們) == 1 else ('',)
    if 處 not in 提過 or 提過[處].類 not in ('容器', '物品', '地方') or (f[4] in 提過 and (提過[f[4]].類 != '人' or 描述入口._有編號(提過[f[4]].字))) or (詞頭(提過[處].字) in 機構主人._載()['機構']) or (not any((g[0] == '量' and g[3:5] == [處, f[5]] for g in 表))):
        return f
    if any((g[0] in ('移轉', '取分') and g[1] != f[1] and (g[5] in 同) and (g[4] in f[3:5]) for g in 表 if len(g) > 5)) or _自己帶的(f, 看) or any(map(_像別家, _別的地方(f, 處, 看))):
        return f
    return [*f[:3], 處, *f[4:]]

def 只是弄一弄(動: str, 受: str) -> bool:
    from 基本.查 import 動作類
    from 詞網帳 import wn
    上 = lambda s: {h.name() for p in s.hypernym_paths() for h in p}
    類們 = [上(s) for s in wn.synsets(動, 'v')[:2]]
    if 動作類(動) not in ('做', '放') or any(({'separate.v.02', 'destroy.v.01', 'dissolve.v.02'} & h for h in 類們)) or (not any(({'change.v.01', 'change.v.02', 'touch.v.01', 'cover.v.01'} & h for h in 類們))):
        return False
    return not 受 or not any(({'representation.n.02', 'creation.n.02'} & 上(s) for s in wn.synsets(詞頭(受.lower()), 'n')[:1]))

def 講在前面(g: list, f: list, 看) -> bool:
    句 = lambda x: int(re.match('S(\\d+)', x[1])[1])
    if 句(g) != 句(f):
        return 句(g) < 句(f)
    位 = lambda x: max((p for _, p, _ in 看.文們(x)), default=0)
    return 位(g) < 位(f)

def 弄的是手上的(f: list, 看) -> bool:
    if f[0] != '做量' or not 只是弄一弄(看.原形(f[4].split('·')[0]), f[5].replace('·', ' ')):
        return False
    import 詞形
    誰, 值, 物 = (看.換(f[3], 看.帳.填), str(f[6]), 詞頭(f[5].replace('·', ' ').lower()))
    有 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '量' and int(g[2][1:]) <= int(f[2][1:])]
    return any((g[3] == 誰 and g[4] in 看.提過 and (詞頭(看.提過[g[4]].字) in (物, 詞形.幹(物))) and str(g[5]).isdigit() and 值.isdigit() and (int(值) <= int(g[5])) for g in 有))
_放東西的 = ('容器', '物品', '家具', '地方', '車')

def 換地方(f: list, 看) -> list | None:
    from 基本.查 import 動作類
    提過, 誰, 處 = (看.提過, f[3], f[4])
    if f[0] != '移轉' or 看.問 or 動作類(看.動詞(f)) not in ('放', '移動') or (誰 not in 提過) or (處 not in 提過) or (提過[誰].類 != '人') or (提過[處].類 not in _放東西的):
        return None
    問的人 = {看.換(p, 看.帳.填) for g in 看.帳.事實 if {'x', '-x'} & {str(v) for v in g} for p, _ in 看.帳格(g)}
    if 誰 not in 問的人 or 處 in 問的人:
        return None
    自己的 = bool({字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {'his', 'her', 'their', 'my'})
    if not 自己的 and 詞頭(提過[處].字) in 機構主人._載()['機構'] and (詞頭(提過[處].字) not in 字表()['家裡的地方']):
        return _停(f'搬到 {提過[處].字} 的那幾個還是不是 {提過[誰].字} 的，沒說') if 看.動詞(f) == 'move' else None
    if '剩下' in 看.問法:
        return None if not 自己的 and 提過[處].類 == '容器' else _停(f'放到 {提過[處].字} 的那幾個算不算剩下的，沒說')
    return [] if 自己的 or 提過[處].類 != '容器' or {'合計', '擁有'} & {*看.問法} else None

def 問的沒說在不在身上(看) -> bool:
    import 事實_升降
    return '剩下' not in 看.問法 and (not re.search('(?i)\\b(?:with|left|now|still|remain\\w*)\\b', 事實_升降._原問句(看)))

def _停(因: str):
    from 事實種類 import 分不清
    raise 分不清(因)

def _家人替他做(f: list, 表: list, 看, 問的人) -> list:
    from 基本.查 import 動作類, 用處的字
    from 大類小類 import _是一種
    提過, 人 = (看.提過, f[4])
    if f[0] != '移轉' or f[3] != '外' or 人 not in 提過 or (人 in 問的人) or (not _是一種(詞頭(提過[人].字), 'relative')) or (動作類(看.動詞(f)) != '做出'):
        return f
    if not any((格 == '依' and 字.lower() in 用處的字('又一份') for 格, _, 字 in 看.文們(f))):
        return f
    有 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]}
    主, = 有 if len(有) == 1 else ('',)
    return [*f[:4], 主, *f[5:]] if 主 in 提過 and 提過[主].類 == '人' and (主 in 問的人) else f

def 從哪拿(f: list, 表: list, 看, 問的人=()) -> list:
    提過, 動詞 = (看.提過, 看.動詞(f))
    if _加到自己帳上(f, 表, 看, 問的人):
        return [*f[:3], '外', f[3], *f[5:]]
    if (歸 := _歸那裡(f, 表, 看, 問的人)) != f:
        return 歸
    if (家 := _家人替他做(f, 表, 看, 問的人)) != f:
        return 家
    if (堆 := _只有一堆(f, 表, 看, 問的人)) != f:
        return 堆
    if f[0] != '移轉' or f[4] != '外' or 動詞 not in 字表()['從地方拿的動作'] or (f[3] not in 提過) or (f[3] in 問的人):
        return f
    有 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]} | {g[4] for g in 表 if g[0] == '移轉' and g[5] == f[5] and (g[1] != f[1])} - {'外'}
    處, = 有 if len(有) == 1 else (f[3],)
    return f if 處 == f[3] or 處 == '外' or (處 in 提過 and 提過[處].類 == '人') else [*f[:3], 處, *f[4:]]

def _不是他的(處: str, 提過: dict) -> bool:
    from 大類小類 import _是一種
    頭 = 詞頭(提過[處].字)
    return 提過[處].類 == '人' or _是一種(頭, 'institution') or (_是一種(頭, 'social group') and (not _是一種(頭, 'building')))

def 他的地方(要: tuple, 表: list, 帳) -> tuple:
    import 吸附
    import 螺旋語 as 語
    from 大類小類 import _是一種
    提過 = 帳.提過
    問到 = [x for x in 提過 if re.search(f'(?<!\\w){re.escape(x)}(?!\\w)', str(要[3:]))]
    if 要[0] not in ('量', '比較', '加總') or not 問到:
        return ({}, '')
    誰的 = {d['代號']: x for d in 語.取欄(帳.行們, '歸') if d['哪種'] == '誰的' for x in 提過 if 提過[x].類 == '人' and 提過[x].字.lower() == d['值'].lower()}
    for _, 們 in 帳.提到們:
        人們 = {x.號 for x in 們 if x.類 == '人'}
        誰的.update({x.號: next(iter(人們)) for x in 們 if len(人們) == 1 and x.號 not in 誰的 and (x.字.lower() in 字表()['隨身的地方'])})
    同 = {x for x in 提過 if 提過[x].類 != '人' and x not in 誰的 and (詞頭(提過[x].字) in {詞頭(提過[y].字) for y in 問到})}
    量們, 搬 = ([f for f in 表 if f[0] == '量' and f[4] in 同], [f for f in 表 if f[0] == '移轉' and f[5] in 同])
    出, 一共 = ({}, 要[0] == '加總' or '+' in str(要[3]))
    for 人 in dict.fromkeys((誰的.get(x, x) for x in 問到)):
        有 = {f[3] for f in 量們 if f[5] != 'x' and 誰的.get(f[3]) == 人}
        處, = 有 if len(有) == 1 else ('',)
        if 處 not in 提過 or any((f[3] == 人 for f in 量們)):
            continue
        叫, 哪 = (提過[人].字, 提過[處].字)
        零件 = any((吸附._是部件(詞頭(提過[x].字), 詞頭(哪)) for x in 同))
        if 零件 or _不是他的(處, 提過):
            首 = next((f for f in 搬 if 人 in f[3:5]), None)
            if 人 in 問到 and 首 and (零件 or 首[3] == 人):
                return ({}, f'{叫} 自己原來有幾個{_他的地方說不清[3]}')
        elif not (提過[處].類 == '容器' or 處.startswith('家具') or _是一種(詞頭(哪), 'furniture')):
            continue
        elif 處 in 問到:
            if any((f[4] == 人 and f[3] != 處 for f in 搬)):
                return ({}, f'{叫} 的 {哪}：{叫} 拿到的{_他的地方說不清[0]}')
        elif any(({人, 處} <= {*f[3:5]} for f in 搬)) and (not 一共):
            return ({}, f'{叫} 的 {哪} 裡的{_他的地方說不清[1]}')
        elif (別人 := ({f[3] for f in 搬 if f[4] == '外'} - {人, 處} - {f[4] for f in 搬} - {f[3] for f in 量們} & {*提過})):
            return ({}, f'{叫} 的 {哪}：{提過[next(iter(別人))].字} {_他的地方說不清[2]}')
        else:
            出[處] = 人
    return (出, '')

def 說不清(問的: tuple, f: list, 事們: list, 看, 有量: set, 動詞: str, 兩頭=False):
    import 描述入口
    from 基本.查 import 動作類
    (人, 物), 提過 = (問的, 看.提過)
    if 人 in 提過 and 人 not in f[3:5] and (提過[人].類 != '人') and (f[3] == '外' and _在外面(f, 人, 看) or (f[3] in 提過 and f[4] != '外' and 補空格.是地方(詞頭(提過[f[3]].字)) and (詞頭(提過[f[3]].字) != 詞頭(提過[人].字)))):
        return None
    if 人 == f[3] and (not f[1].endswith('錢')) and (人 in 提過) and (詞頭(提過[人].字) in 機構主人._載()['機構']) and ('來' not in {格 for 格, _, _ in 看.文們(f)}) and any(map(_像別家, _別的地方(f, 人, 看))):
        return f"{(提過[f[4]].字 if f[4] in 提過 else 提過[人].字)} 拿到的那些 {(提過[f[5]].字 if f[5] in 提過 else '')} 是不是從 {提過[人].字} 來的，沒說"
    if 人 not in f[3:5] and _自己帶的(f, 看):
        return None
    if 人 == f[3] and {人, f[4]} <= {*提過} and (看.動詞(f) == 'move') and ('來' not in {格 for 格, _, _ in 看.文們(f)}):
        from 大類小類 import _是一種
        這, 那 = (詞頭(提過[人].字), 詞頭(提過[f[4]].字))
        if 這 != 那 and (not _是一種(這, 那)):
            return f'搬到 {提過[f[4]].字} 的那些是不是離開 {提過[人].字}，沒說'
    if 物 in 提過 and f[5] in 提過 and (提過[物].類 == 提過[f[5]].類 == '單位') and (人 in 提過) and (提過[人].類 == '容器') and (人 not in f[3:5]) and (f[4] != '外') and (f[3] in 提過) and (提過[f[3]].類 == '人') and (not any((p == f[3] for p, _ in 有量))):
        from 換成問的單位 import 倍
        if 倍(詞頭(提過[物].字), 詞頭(提過[f[5]].字)):
            return f'{提過[f[3]].字} 動的那些 {提過[f[5]].字} 是從哪裡來的，沒說'
    if 物 not in 提過 or f[5] not in 提過 or 詞頭(提過[物].字) != 詞頭(提過[f[5]].字):
        return None
    if f[3] == '外' and 人 in 提過 and (f[4] in 提過) and (人 != f[4]) and (not {提過[人].類, 提過[f[4]].類} & {'人', '動物'}) and ((人, f[5]) in 有量) and (提過[f[5]].類 in ('人', '動物') or 動作類(看.動詞(f)) == '移動'):
        return f'到 {提過[f[4]].字} 的那些 {提過[f[5]].字} 是不是從 {提過[人].字} 來的，沒說'
    if 人 in f[3:5] and _手上的小類(人, f[5], 提過, 有量):
        return f'{提過[f[5]].字} 是哪一種，沒說'
    if 人 in f[3:5] and (人, f[5]) not in 有量 and 小類(提過[物].字, 提過[f[5]].字):
        return f'{提過[f[5]].字} 是不是 {提過[物].字}，沒說'
    if 人 in f[3:5] and (人, f[5]) in 有量:
        return None
    if 人 in 提過 and 人 not in f[3:5] and 提過[人].稱 and any((p in 提過 and 提過[p].字 == 提過[人].稱 for p in f[3:5])):
        return f'{提過[人].稱} 是不是 {提過[人].字}，沒說'
    if f[3] == '外' and 人 in 提過 and (提過[人].類 != '人') and ((人, f[5]) in 有量) and (f[4] in 提過) and (提過[f[4]].類 == '人'):
        return f'{提過[f[4]].字} 拿到的那些 {提過[f[5]].字} 是不是從 {提過[人].字} 來的，沒說'
    手上 = {*有量, *((g[4], g[5]) for g in 事們 if g[0] in ('移轉', '取分') and (g[3] == '外' or (g[1] != f[1] and g[2] < f[2])) and (g[4] in 提過) and 提過[g[4]].字[0].isupper())}
    if 人 not in f[3:5] and (f[4] == '外' or (f[4] in 提過 and 提過[f[4]].類 not in ('容器', '物品', '地方') and (not 描述入口._有編號(提過[f[4]].字)))) and (人 in 提過) and (提過[人].類 != '人') and ((人, f[5]) in 有量) and (f[3] in 提過) and (提過[f[3]].類 == '人') and ((f[3], f[5]) not in 手上):
        if any((g[0] == '量' and g[2] == f[2] and (g[3] == f[3]) and (g[4] == f[5]) and (看.角色(g) == '剩下') for g in 事們)):
            return f'剩下的 {提過[f[5]].字} 還不會算到 {提過[人].字}'
        return f"{提過[f[3]].字} {('不小心' if 看.動詞(f) in 字表()['不小心少掉的動作'] else '')}{少掉的說不清} {提過[f[5]].字} 是不是 {提過[人].字} 的，沒說"
    別人有 = [q for q, o in 手上 if o in 提過 and (o == f[5] or 小類(提過[o].字, 提過[f[5]].字))]
    動 = [p for p in f[3:5] if p in 提過]
    自己拿的 = lambda q: (拿 := [g for g in 事們 if g[0] in ('移轉', '取分') and g[4] == q and (g[5] == f[5])]) and all((g[3] == '外' and 看.動詞(g) in 字表()['從地方拿的動作'] for g in 拿)) and ((q, f[5]) not in 有量)
    付 = 提過[f[5]].類 == '錢' and f[1].endswith('錢')
    if 動 and (not 付) and (f[3] in 提過 and str(f[6]).startswith('k') or 動詞 in 字表()['從地方拿的動作']) and (動[0] != 人) and ((動[0], f[5]) not in 手上) and any((q != 動[0] and (not 自己拿的(q)) for q in 別人有)):
        return f'{提過[動[0]].字} 動的那些 {提過[f[5]].字} 是從哪裡來的，沒說'
    for p in () if 兩頭 else 動:
        if 提過[p].類 == '物品' and (not _像別家(詞頭(提過[p].字))):
            continue
        if 提過[p].字.islower() and (p, f[5]) not in 有量 and (p != 人 or 提過[p].字 in 字表()['泛稱的人']) and (人 not in f[3:5] or p == 人) and any((q != p and (o == f[5] or (o in 提過 and 小類(提過[f[5]].字, 提過[o].字))) for q, o in 手上)):
            return f'{提過[p].字} 那幾個 {提過[f[5]].字} 是誰的，沒說'
    return None
