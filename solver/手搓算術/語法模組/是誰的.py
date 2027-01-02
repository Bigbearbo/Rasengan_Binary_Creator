# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 機構主人
import 補空格
from 讀者寫行 import 字表
少掉的說不清 = '少掉的那些'
_他的地方說不清 = ('有沒有放進去，沒說', '算不算他有的，沒說', '動的是不是他的，沒說', '，整題都沒說')

def 他的地方說不清(因: str) -> bool:
    return 因.endswith(_他的地方說不清) or 'them 是哪一份，沒說' in 因 or 'the rest 是哪些以外的，沒說' in 因 or 因.partition('）：')[0].endswith(' 有幾個，沒說')
兩個地方走的 = '從兩個地方走掉'

def 說不清是誰的(因: str) -> bool:
    if 因.startswith('題目說的是') and '，問的是' in 因:
        return True
    if 因.startswith('someone '):
        return False
    return 因.endswith('沒說') and (少掉的說不清 in 因 or 兩個地方走的 in 因 or ('的那些' in 因 and '是不是從' in 因 and ('來的' in 因))) or ('是不是那些' in 因 and '裡的，沒說' in 因) or ('那幾個' in 因 and '是誰的，沒說' in 因) or ('是不是本來就有的，沒說' in 因) or ('挑了有沒有買，沒說' in 因)

def 從容器拿的(因: str) -> bool:
    from 大類小類 import _是一種
    處 = re.search('是不是(?:從)? ([a-z]+) (?:來的|的)，沒說$', 因)
    return bool(處) and '不小心' not in 因 and _是一種(處[1], 'container')

def 題目沒說(因: str) -> bool:
    return 說不清是誰的(因) or '算不算進手上有的，沒說' in 因 or (因.startswith('拿走或加進來的') and 因.endswith('沒說是哪一種'))

def 看帳也是猜(因: str) -> bool:
    return '是不是那些' in 因 and '裡的，沒說' in 因

def 小類(小: str, 大: str) -> bool:
    小, 大 = (小.lower(), 大.lower())
    if 小 != 大 and re.fullmatch('[一-鿿]+', 小) and 小.endswith(大):
        from 基本.中文.斷 import 表
        return 小[:-len(大)] in 表['顏色樣子'].split()
    return 小.endswith(' ' + 大) and (' of ' not in 小 or ' of ' in 大) or 小.startswith(大 + ' of ') or (' of ' in 小 and ' of ' not in 大 and 小.partition(' of ')[0].endswith(' ' + 大)) or 裝的是一種(小, 大)

def 裝的是一種(小: str, 大: str) -> bool:
    from 大類小類 import _是一種
    (甲, _, 子), (乙, _, 丑) = (小.lower().partition(' of '), 大.lower().partition(' of '))
    return bool(子 and 丑 and (甲 == 乙) and (子 != 丑) and (' of ' not in 子 + 丑) and (小類(子, 丑) or _是一種(子, 丑)))

def _去件(名: str) -> str:
    import 詞形
    件, _, 東西 = 名.partition(' of ')
    return 東西 if 東西 and (詞形.幹(件.lower()) or 件.lower()) in 字表()['只是一件一件數'] else 名

def _中文是一種(小: str, 大: str) -> bool:
    from 基本.中文 import 詞庫
    小, 大 = (小.split()[-1], 大.split()[-1])
    太大 = {'動物', '食物', '東西', '植物'}
    from 基本.中文.斷 import 表
    去子 = 大[:-1] if len(大) == 2 and 大[1] == '子' and (大 not in 表['只有一堆']['子不能去']) else 大
    甲, 乙 = (詞庫.查(小), 詞庫.查(大))
    同類 = 甲['型別'][:1] == 乙['型別'][:1] and 甲['型別'][:1] not in ([], ['動物'], ['人'], ['地方'], ['不明'])
    return 小 != 大 and (詞庫.屬於(小, 大) == '是' or (小.endswith(大) and bool({*甲['往上']} & {*乙['往上']} - 太大)) or (小.endswith(去子) and 同類))

def 是一種(小: str, 大: str) -> bool:
    return _中文是一種(小, 大) if not 大.isascii() else 小類(小, 大)

def _中文可能是(小: str, 大: str) -> bool:
    from 基本.中文 import 詞庫
    from 常識 import 中文往上
    寬, 大 = (小.split()[-1], 大.split()[-1])
    頭 = 寬[0] if len(寬) == 2 and 寬[1] in '片朵本輛隻張枝條顆粒匹艘' else 寬
    if 大 != 寬 and (not 中文往上.往上(寬)) and 中文往上.表()['成員'].get(大) and (寬 not in 中文往上.表()['成員']) and (詞庫.查(寬)['從'] != '整詞'):
        return True
    return 大 != 寬 and (大.endswith(頭) or 詞庫.屬於(大, 寬) == '是')

def 問硬幣也算(小名: str, 大名: str) -> bool:
    import 換成問的單位
    import 詞形
    return (詞形.幹(詞頭(大名).lower()) or 詞頭(大名).lower()) == 'coin' and 換成問的單位.是硬幣(小名)

def 算在裡面(小號: str, 大號: str, 提過: dict, 換過也算=False) -> bool:
    from 大類小類 import _是一種
    if not {小號, 大號} <= {*提過}:
        return False
    小名, 大名 = (_去件(提過[小號].字), _去件(提過[大號].字))
    if ' of ' in 小名 or ' of ' in 大名:
        return False
    if not 大名.isascii():
        return _中文是一種(小名, 大名)
    if (提過[小號].類 == '錢') != (提過[大號].類 == '錢') and (not 問硬幣也算(小名, 大名)):
        return False
    from 常識 import 集合
    if not 換過也算 and ' ' in 小名 and 集合.怎麼換(小名.lower()) and (集合.屬於(小名.lower(), 大名.lower(), 用候選=False)['值'] == 0):
        return False
    if (說 := 集合.總稱怎麼說(小名, 大名)) is not None:
        return 說 is True and 小名.lower() != 大名.lower()
    if 多說了樣子(小名, 大名):
        return False
    小, 大 = (詞頭(小名), 詞頭(大名))
    return 小 != 大 and (_是一種(小, 大) or 提過[小號].類 == 大 or (提過[小號].類 == '人' and (提過[小號].字[:1].isupper() and 大 in ('people', 'person', 'passenger') or 大 in ('people', 'person'))))

def 分過別群(大號: str, 看) -> bool:
    return any((g[0] == '份' and 看.帳.填.get(g[4], g[4]) != 大號 for g in 看.帳.事實))

def 說過在裡面(小號: str, 大號: str, 帳) -> bool:
    import 詞形
    if not {小號, 大號} <= {*帳.提過}:
        return False
    根 = lambda w: 詞形.幹(w.strip('"').lower()) or w.strip('"').lower()
    return any((g[0] == '份' and 帳.填.get(g[4], g[4]) == 大號 and (根(str(g[5])) == 根(帳.提過[小號].字)) for g in 帳.事實))

def 多說了樣子(小名: str, 大名: str) -> bool:
    import 事實_份
    多 = {*大名.lower().split()[:-1]} - {*小名.lower().split()}
    return bool(多 and 事實_份.說的是樣子(多))

def 一定不是那種樣子(小名: str, 大名: str) -> bool:
    import 事實_份
    甲, 乙 = ({*x.lower().split()[:-1]} for x in (小名, 大名))
    return bool(事實_份.說的是樣子(甲 - 乙) & 事實_份.說的是樣子(乙 - 甲))

def 說不準在不在裡面(小號: str, 大號: str, 提過: dict) -> bool:
    import 份與整體
    from 大類小類 import _是一種
    if {小號, 大號} <= {*提過} and (not 提過[大號].字.isascii()):
        return 小號 != 大號 and (not _中文是一種(提過[小號].字, 提過[大號].字)) and _中文可能是(提過[小號].字, 提過[大號].字)
    if not {小號, 大號} <= {*提過} or 提過[小號].類 in ('錢', '人', '時間', '單位'):
        return False
    from 常識 import 集合
    小名, 大名 = (提過[小號].字, _去件(提過[大號].字))
    if 多說了樣子(小名, 大名) and _是一種(詞頭(小名), 詞頭(大名)):
        return not 一定不是那種樣子(小名, 大名)
    裡面 = 小名.partition(' of ')[2]
    if 集合.總稱怎麼說(_去件(小名), 大名) == '疑' or (裡面 and _去件(小名) == 小名 and (裡面.lower() == 大名.lower() or 集合.總稱怎麼說(裡面, 大名))):
        return True
    可 = {*份與整體._詞['什麼都可能是']}
    裡大 = 提過[大號].字.lower().partition(' of ')[2]
    if 裡面 and 裡大 in {*可, 'food'} and (詞頭(提過[小號].字) == 詞頭(提過[大號].字)):
        根 = 份與整體.根(裡面.lower().split()[-1])
        return not _是一種(根, 裡大) and (not 集合.大類不同(根, 裡大))
    小, 大 = (份與整體.根(詞頭(提過[x].字)) for x in (小號, 大號))
    return 大 in 可 and 小 not in 可 and (not _是一種(小, 大)) and (not (大 == 'toy' and _是一種(小, 'food')))

def 詞頭(名: str) -> str:
    return 名.lower().partition(' of ')[0].split()[-1]

def _手上的小類(人, 物, 提過, 有量) -> list:
    return [] if (人, 物) in 有量 or 物 not in 提過 else [o for q, o in 有量 if q == 人 and o in 提過 and 小類(提過[o].字, 提過[物].字)]

def 歸到(f, 提過, 有量):
    if f[3] == '外':
        return None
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

def _他自己的(f: list, 看) -> bool:
    p, 格 = (f[3] if f[4] == '外' else f[4] if f[3] == '外' else '', {格: (位, 字) for 格, 位, 字 in 看.文們(f)})
    return p in 看.提過 and 看.提過[p].類 == '人' and (看.動詞(f) in 字表()['動的是自己東西的動作']) and ('值' in 格) and ('物' in 格) and (int(格['物'][0]) == int(格['值'][0]) + len(格['值'][1]) + 1)

def _他們是那裡的(f: list, 表: list, 看) -> list:
    提過 = 看.提過
    if f[0] != '移轉' or f[4] != '外' or f[3] in 提過:
        return f
    們 = [p for p in 看.帳.可能是(f[3]) if p in 提過]
    經手 = [p for p in 們 if any((g[0] == '移轉' and g[1] != f[1] and (g[4] == p) and (g[5] == f[5]) for g in 表))]
    return [*f[:3], 經手[0], *f[4:]] if len(們) > 1 and len(經手) == 1 else f

def _從他的包包(f: list, 表: list, 看) -> list:
    import 螺旋語 as 語
    提過 = 看.提過
    if f[0] != '移轉' or f[5] not in 提過:
        return f
    同 = {x for x in 提過 if x == f[5] or 詞頭(提過[x].字) == 詞頭(提過[f[5]].字)}
    有 = {g[3] for g in 表 if g[0] == '量' and g[4] in 同}
    主人 = {d['代號']: d['值'].lower() for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '誰的'}
    放在 = {d['值'].lower() for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] in ('在哪', '收在')}
    包 = f[3]
    們 = [p for p in 有 if p in 提過 and 提過[p].字.lower() == 主人.get(包)]
    if 包 not in 提過 or 提過[包].類 not in ('容器', '物品') or len(們) != 1 or (主人.get(f[4]) == 主人.get(包)):
        return f
    兩處 = 提過[包].字.lower() in 放在 and sum((g[0] == '量' and g[3] == 們[0] and (g[4] in 同) for g in 表)) > 1
    return f if 兩處 or any((包 in g[3:] for g in 表 if g[1] != f[1])) else [*f[:3], 們[0], *f[4:]]

def 裝它的(表: list, 物們) -> set:
    外, 看過 = ({*物們}, set())
    while 外:
        外 = {g[4] for g in 表 if g[0] == '率' and g[5] in 外} - 看過
        看過 |= 外
    return 看過

def _歸那裡(f: list, 表: list, 看, 問的人) -> list:
    if (主的 := _從他的包包(f, 表, 看)) != f:
        return 主的
    機, 提過 = (機構主人._載(), 看.提過)
    那 = 機['那裡的人']
    f = _他們是那裡的(f, 表, 看)
    人 = f[4] if f[3] == '外' else f[3] if f[4] == '外' else ''
    if f[0] != '移轉' or 人 not in 提過 or f[5] not in 提過 or (not 提過[人].字.lower() == 提過[人].字 and (not (提過[人].多 and 提過[人].位 == 0))) or (人 in 問的人):
        return f
    同 = [x for x in 提過 if x == f[5] or 詞頭(提過[x].字) == 詞頭(提過[f[5]].字)]
    裡外 = {*同, *裝它的(表, 同)}
    有, 經手 = ({g[3] for g in 表 if g[0] == '量' and g[4] in 裡外}, {x for g in 表 if g[0] == '移轉' and g[1] != f[1] and (g[5] in 同) for y in _他們是那裡的(g, 表, 看)[3:5] for x in 看.帳.可能是(y)})
    可 = {*機['機構'], *(x for 種 in ('員工', '客人') for 地們 in 那[種].values() for x in 地們)}
    處們 = [p for p in 有 if p in 提過 and 詞頭(提過[p].字) in 可]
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

def _買新的補上(f: list, 表: list, 看, 問的人) -> list:
    from 基本.查 import 動作是, 用處的字
    提過 = 看.提過
    if f[0] != '移轉' or f[3] != '外' or f[4] not in 提過 or (提過[f[4]].類 != '人') or (f[4] in 問的人) or (f[5] not in 提過) or (看.動詞(f) not in 動作是('買')) or (not {*看.叫(f[5]).lower().split()[:-1]} & {'new'}):
        return f
    有 = {(g[3], g[4]) for g in 表 if g[0] == '量' and g[4] in 提過 and 小類(看.叫(f[5]), 看.叫(g[4]))}
    if len(有) != 1:
        return f
    處, 物 = 有.pop()
    現在 = {*看.問法} & {'現在'} or bool(用處的字('現在') & {w.strip('?.,').lower() for w in _問句字(看)})
    if 處 not in 問的人 or 處 not in 提過 or 提過[處].類 not in ('容器', '物品') or (詞頭(提過[處].字) in 機構主人._載()['機構']) or (not 現在) or any((g[0] in ('移轉', '取分') and g[1] != f[1] for g in 表)):
        return f
    return [*f[:4], 處, 物, *f[6:]]

def _問句字(看) -> list:
    import 螺旋語 as 語
    return next((d['原問句'].split() for d in 語.取欄(看.帳.行們, '問法')), [])

def _只有一堆(f: list, 表: list, 看, 問的人) -> list:
    import 看表
    from 基本.查 import 動作是, 動作類, 用處的字
    提過, 動詞 = (看.提過, 看.動詞(f))
    人 = f[4] if f[3] == '外' else f[3]
    import 移轉字
    送來 = f[0] == '移轉' and f[3] == '外' and (人 in 提過) and (提過[人].類 == '人') and 提過[人].字.islower() and (人 not in 問的人) and any((動詞 in 們 for 們 in 移轉字.字['送進來'].values()))
    if 送來 and len((處們 := {g[3] for g in 表 if g[0] == '量' and '裡' not in g[1] and (g[4] in {f[5], *裝它的(表, [f[5]])})})) == 1 and ((處 := next(iter(處們))) in 提過) and (提過[處].類 != '人'):
        return [*f[:4], 處, *f[5:]]
    if f[0] == '移轉' and f[3] == '外' and (動詞 in 移轉字.地方字('放進來')) and (動作類(動詞) == '拿到') and {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & 用處的字('又一份') and (not any((g[0] == '移轉' and g[1] != f[1] and (看.動詞(g) == 動詞) for g in 表))):
        這句 = next((x for x in 看.帳.行們 if x.startswith(f"句｜{f[1][1:].split('.')[0]}｜")), '')
        if 問的人 and 人 not in 問的人 and (問的人 <= {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]}) and (not any((f'{x}=' in 這句 for x in 問的人))):
            from 事實種類 import 分不清, 題目沒說
            raise 分不清(題目沒說(f'{(提過[人].字 if 人 in 提過 else 人)} 又 {動詞} 的那些是放進去還是拿走，沒說'))
        return f
    if f[0] == '移轉' and f[4] == '外' and (動詞 in 移轉字.字['放在別處']):
        return f
    if f[0] != '移轉' or 人 not in 提過 or 提過[人].類 != '人' or (f[5] not in 提過) or (人 in 問的人) or (動詞 in 動作是('買') | 動作是('賣')) or (動詞 in 字表()['不小心少掉的動作'] and f[4] == '外' and (not {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {'them', 'these', 'those', 'the'})) or (f[3] == '外' and (not _是拿走(動詞))):
        return f
    同 = {x for x in 提過 if x == f[5] or 詞頭(提過[x].字) == 詞頭(提過[f[5]].字)}
    說有 = lambda g: 'x' not in g and (g[0] == '量' or (g[0] == '裝載' and 看.角色(g) == '也許滿'))
    處們 = {g[3] for g in 表 if 說有(g) and g[4] in 同}
    處, = 處們 if len(處們) == 1 else ('',)
    放進別處 = f[4] in 提過 and 提過[f[4]].類 in (*_放東西的, '單位') and (not 看表._有編號(提過[f[4]].字)) and (f[4] != 處) and (動作類(動詞) in ('放', '移動') or 動詞 in 字表()['不小心少掉的動作']) and (詞頭(提過[f[4]].字) not in 機構主人._載()['機構'])
    if 處 not in 提過 or (提過[處].類 not in ('容器', '物品', '地方') and (not (提過[處].類 == '未定' and 提過[處].字.islower() and (not 提過[處].多)))) or (f[4] in 提過 and (not 放進別處) and (提過[f[4]].類 != '人' or 看表._有編號(提過[f[4]].字))) or (詞頭(提過[處].字) in 機構主人._載()['機構']) or (not any((說有(g) and g[3:5] == [處, f[5]] for g in 表))):
        return f
    if any((g[0] in ('移轉', '取分') and g[1] != f[1] and (g[5] in 同) and (g[4] in f[3:5]) for g in 表 if len(g) > 5)) or _自己帶的(f, 看) or any(map(_像別家, _別的地方(f, 處, 看))):
        return f
    return [*f[:3], 處, *f[4:]]

def _店裡架上的(f: list, 表: list, 看, 問的人) -> list:
    提過 = 看.提過
    if f[0] != '移轉' or f[4] != '外' or f[3] not in 提過 or (f[5] not in 提過) or (f[3] in 問的人) or (not 機構主人.是機構(詞頭(提過[f[3]].字))):
        return f
    同 = {x for x in 提過 if x == f[5] or 詞頭(提過[x].字) == 詞頭(提過[f[5]].字)}
    有 = {g[3] for g in 表 if g[0] in ('量', '裝載') and 'x' not in g and (g[4] in 同)} | {g[4] for g in 表 if g[0] == '移轉' and g[5] in 同 and (g[1] != f[1])} - {'外'}
    處, = 有 if len(有) == 1 else ('',)
    if 處 not in 提過 or 提過[處].類 not in ('容器', '物品', '家具') or 機構主人.是機構(詞頭(提過[處].字)):
        return f
    物們 = {g[4] for g in 表 if g[0] in ('量', '裝載') and g[3] == 處 and (g[4] in 同)}
    物 = 物們.pop() if len(物們) == 1 and f[5] not in 物們 and 看.叫(f[5]).lower().startswith(看.叫(next(iter(物們))).lower() + ' of ') else f[5]
    return [*f[:3], 處, f[4], 物, *f[6:]]

def _中文那一堆(f: list, 表: list, 看, 問的人) -> list:
    提過 = 看.提過
    if f[0] != '移轉' or f[3] not in 提過 or f[5] not in 提過 or 提過[f[5]].字.isascii() or (提過[f[3]].類 not in ('人', '動物')) or (f[3] in 問的人) or _自己帶的(f, 看):
        return f
    同 = lambda o: o == f[5] or (o in 提過 and (詞頭(提過[o].字) == 詞頭(提過[f[5]].字) or _中文是一種(提過[f[5]].字, 提過[o].字)))
    有的 = {g[3] for g in 表 if g[0] == '量' and 同(g[4])} | {g[4] for g in 表 if g[0] == '移轉' and g[3] == '外' and (g[1] != f[1]) and 同(g[5])}
    處, = 有的 if len(有的) == 1 else ('',)
    if any((g[0] == '移轉' and g[1] != f[1] and (g[4] == f[3]) and 同(g[5]) and (int(g[2][1:]) < int(f[2][1:])) for g in 表)):
        return f
    if 處 not in 提過 or 處 == f[3] or 處 in f[3:5] or (處 not in 問的人) or (提過[處].類 == '人' and ('剩下' not in 看.問法 or f[4] != '外')):
        return f
    return [*f[:3], 處, *f[4:]]

def 只是弄一弄(動: str, 受: str) -> bool:
    import 文法部件
    from 基本.查 import 動作類
    from 詞網帳 import wn
    from 移轉字 import 字
    if 動 == 'fold' and 受.lower().startswith('paper '):
        return False
    if 動 in ('carve', 'engrave') and 動 in 字['拿原來的去做']:
        return True
    上 = lambda s: {h.name() for p in s.hypernym_paths() for h in p}
    類們 = [上(s) for s in wn.synsets(動, 'v')[:2]]
    if 受 and 文法部件.只是煮熟(動, 詞頭(受.lower())):
        return True
    if 動作類(動) in ('做', '是') and any(({'examine.v.02', 'analyze.v.01', 'count.v.01', 'measure.v.01', 'measure.v.03', 'designate.v.01'} & h for h in 類們)):
        return True
    if 動作類(動) not in ('做', '放') and (not (動作類(動) == '移動' and 類們 and ('cover.v.01' in 類們[0]))) or any(({'separate.v.02', 'destroy.v.01', 'dissolve.v.02'} & h for h in 類們)) or (not any(({'change.v.01', 'change.v.02', 'touch.v.01', 'cover.v.01'} & h for h in 類們))):
        return False
    if not any((x.lexname() == 'verb.creation' for x in wn.synsets(動, 'v')[:2])):
        return True
    return not 受 or not any(({'representation.n.02', 'creation.n.02'} & 上(s) for s in wn.synsets(詞頭(受.lower()), 'n')[:1]))

def 講在前面(g: list, f: list, 看) -> bool:
    句 = lambda x: int(re.match('S(\\d+)', x[1])[1])
    if 句(g) != 句(f):
        return 句(g) < 句(f)
    位 = lambda x: max((p for _, p, _ in 看.文們(x)), default=0)
    return 位(g) < 位(f)

def 剛拿到的(f: list, 看):
    import 螺旋語 as 語
    from 基本.查 import 用處的字
    from 事實_移轉 import _同物, 字表
    帳, 填 = (看.帳, 看.帳.填)
    指 = next((字.lower() for 格, _, 字 in 看.文們(f) if 格 == '物'), '')
    總稱 = bool(指) and 指 not in 字表()['指整批的字']
    if 總稱 and (not {'his', 'her', 'their', 'the'} & {字.lower() for _, _, 字 in 看.文們(f)}):
        return None
    前 = [看.換(g, 填) for g in reversed(帳.事實) if g[0] != '做' and 講在前面(g, f, 看)]
    我 = 填.get(f[3], f[3])
    if not 前 or 前[0][0] != '移轉' or 前[0][4] != 我 or (我 == '外'):
        return None
    if f[4] != '外' and getattr(看.提過.get(填.get(f[4], f[4])), '類', '人') != '人':
        return None
    原 = {d['號']: d['原句'] for d in 語.取欄(帳.行們, '拆')}
    哪句 = lambda g: 原.get(g[1][1:].split('.')[0]) or g[1].split('.')[0]
    批 = [g for g in 前 if g[0] == '移轉' and g[4] == 我 and (哪句(g) == 哪句(前[0]))][::-1]
    if 總稱:
        種 = lambda o: o in 看.提過 and f[5] in 看.提過 and 小類(看.叫(o), 看.叫(f[5]))
        有過 = {o for g in 前 for p, o in 看.帳格(g) if p == 我 and (o == f[5] or 種(o))}
        批 = [g for g in 批 if 種(g[5])]
        return ([(g[5], str(g[6])) for g in 批], f'{批[0][1]} 剛拿到的每一種') if 批 and 有過 == {g[5] for g in 批} and all((str(g[6]).isdigit() for g in 批)) else None
    if not any((_同物(帳, f[5], g[5]) for g in 批)) or not all((str(g[6]).isdigit() for g in 批)):
        return None
    同種 = lambda o: any((_同物(帳, o, g[5]) or _同物(帳, g[5], o) for g in 批))
    本來 = any((g[0] == '量' and g[3] == 我 and 同種(g[4]) for g in 前))
    if any((g[0] == '移轉' and g[4] == 我 and (g not in 批) and 同種(g[5]) for g in 前)):
        return ([], 'them 是剛拿到的哪幾次，還是手上全部，沒說') if 本來 else None
    if 本來 and any(({字.lower() for 格, _, 字 in 看.文們(g) if 格 == '依'} & 用處的字('又一份') for g in 批)) and (指 not in str(哪句(前[0])).lower().split()):
        return ([], 'them 是剛拿到的那幾個，還是手上全部，沒說')
    return ([(g[5], str(g[6])) for g in 批], f'{批[0][1]} 剛拿到的那幾個')

def 從地上撿(f: list, 看):
    from 基本.查 import 動作類
    from 事實_移轉 import _同物, 字表
    上 = next((看.換(g, 看.帳.填) for g in reversed(看.帳.事實) if g[0] == '移轉' and g[1] != f[1] and 講在前面(g, f, 看)), None)
    if 上 and 上[4] == '外' and (上[3] != '外') and (看.動詞(f) in 字表()['撿回來的動作']) and (動作類(看.動詞(上)) == '用掉') and (_同物(看.帳, f[5], 上[5]) or _同物(看.帳, 上[5], f[5])):
        return str(上[6])
    return None

def 拿自己的(f: list, 看) -> bool:
    import 螺旋語 as 語
    from 事實_移轉 import _同物, 字表
    帳, 填 = (看.帳, 看.帳.填)
    我 = 填.get(f[4], f[4])
    if f[0] != '移轉' or f[3] != '外' or 我 == '外' or (看.動詞(f).split('·')[0] not in ('take', 'grab')) or any((格 == '來' for 格, _, _ in 看.文們(f))) or {字.lower() for _, _, 字 in 看.文們(f)} & {*字表()['又一次的字']}:
        return False
    原 = {d['號']: d['原句'] for d in 語.取欄(帳.行們, '拆')}
    句 = 原.get(f[1][1:].split('.')[0])
    後 = [g for g in 帳.事實 if g[0] in ('移轉', '取分') and g[1] != f[1] and (not 講在前面(g, f, 看)) and 句 and (原.get(g[1][1:].split('.')[0]) == 句)]
    本來 = any((我 == p and _同物(帳, f[5], o) for g in 帳.事實 if g[1] != f[1] and 講在前面(g, f, 看) for p, o in 看.帳格(看.換(g, 填))))
    return 本來 and any((填.get(g[3], g[3]) in (我, '') or g[3] not in 看.提過 for g in 後))

def 剛弄掉的(f: list, 看) -> bool:
    from 基本.查 import 動作類
    from 事實_移轉 import _同物, 字表
    填 = 看.帳.填
    指 = next((字.lower() for 格, _, 字 in 看.文們(f) if 格 == '物'), '')
    上 = next((看.換(g, 填) for g in reversed(看.帳.事實) if g[0] != '做' and g[1] != f[1] and 講在前面(g, f, 看)), None)
    return bool(上) and 指 in 字表()['指整批的字'] and (上[0] == '移轉') and (上[4] == f[4] == '外') and (上[3] == 填.get(f[3], f[3])) and str(上[6]).isdigit() and _同物(看.帳, f[5], 上[5]) and (動作類(看.動詞(上)) == 動作類(看.動詞(f)) == '用掉')

def 弄的是手上的(f: list, 看) -> bool:
    if f[0] != '做量' or not 只是弄一弄(看.原形(f[4].split('·')[0]), f[5].replace('·', ' ')):
        return False
    import 詞形
    誰, 值, 物 = (看.換(f[3], 看.帳.填), str(f[6]), 詞頭(f[5].replace('·', ' ').lower()))
    有 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '量' and int(g[2][1:]) <= int(f[2][1:])]
    有 += [['量', *g[1:3], *g[4:]] for g in (看.換(x, 看.帳.填) for x in 看.帳.事實 if x[0] == '移轉' and int(x[2][1:]) <= int(f[2][1:]))]
    return any((g[3] == 誰 and g[4] in 看.提過 and (詞頭(看.提過[g[4]].字) in (物, 詞形.幹(物))) and str(g[5]).isdigit() and 值.isdigit() and (int(值) <= int(g[5])) for g in 有))
_放東西的 = ('容器', '物品', '家具', '地方', '車')

def 新來的(f: list, 提過: dict, 有量) -> str | None:
    if f[3] != '外' or f[5] not in 提過 or (not 提過[f[5]].字.lower().startswith('new ')):
        return None
    剩 = 提過[f[5]].字.lower().removeprefix('new ')
    return next((o for p, o in 有量 if p == f[4] and o in 提過 and (提過[o].字.lower() == 剩)), None)

def 不是他做的(表上: list, 要: list, 提過: dict, 原問: str) -> tuple:
    import 基本
    import 螺旋語 as 語
    from 事實種類 import 性質
    if len(要) != 6 or 要[0] != '量' or 要[3] not in 提過 or (提過[要[3]].類 != '人') or (not re.match('(?i)how (?:many|much)\\b.* did ', 原問)):
        return ('', 表上)
    行 = 基本.讀(原問)
    做 = {d['號'] for d in 語.取欄(行, '類') if d['類'] == '做出'}
    主 = {d['誰'] for d in 語.取欄(行, '角') if d['號'] in 做 and d['角色'] == '主'}
    if not any((d['號'] in 主 and d['原字'] == 提過[要[3]].字 for d in 語.取欄(行, '詞'))):
        return ('', 表上)
    到手 = [f for f in 表上 if f[0] == '移轉' and f[4] == 要[3] and (f[5] == 要[4])]
    別人的 = [f for f in 到手 if 性質(f).get('動手') not in (None, 要[3], 提過[要[3]].字)]
    if not 別人的 or len(別人的) < len(到手):
        return ('', [f for f in 表上 if f not in 別人的])
    誰 = {str(提過[x].字 if x in 提過 else x) for x in (性質(f)['動手'] for f in 別人的)}
    return (f"做的是 {'、'.join(sorted(誰))}，不是 {提過[要[3]].字}", 表上)

def 叫短了(要: list, 表上: list, 提過: dict) -> list:
    if len(要) < 5 or not isinstance(要[3], str) or 要[3] not in 提過 or any((要[3] in f[3:] for f in 表上)):
        return 要
    import 同名
    短 = 提過[要[3]].字.lower()
    們 = {f[3] for f in 表上 if f[0] == '量' and f[3] in 提過 and 提過[f[3]].字.lower().endswith(' ' + 短) and (同名.哪一邊(提過[f[3]].字) == 同名.哪一邊(短))}
    都叫 = {x for f in 表上 for x in f[3:] if isinstance(x, str) and x in 提過 and 提過[x].字.lower().endswith(' ' + 短)}
    return [*要[:3], 們.pop(), *要[4:]] if len(們) == 1 and (not (提過[要[3]].多 and 都叫 - 們)) and (' ' not in 短) and 提過[要[3]].字.islower() else 要

def 放進去就沒了(處: str, 物) -> bool:
    from 大類小類 import _是一種
    from 移轉部件 import 字
    表, 名 = (字['放進去就沒了'], 處.lower())
    是 = lambda 們: any((名 == w or 名.endswith(' ' + w) for w in 們))
    return 是(表['什麼都是']) or (是(表['錢才是']) and 物 is not None and (物.類 == '錢' or any((_是一種(詞頭(物.字), x) for x in ('coin', 'money'))) or 詞頭(物.字) in ('coin', 'money', 'token')))

def 是買進來(f: list, 看) -> bool:
    from 基本.查 import 動作是
    沒說誰 = lambda g: g[0] == '移轉' and g[4] == '外' and (not {'來', '主'} & {格 for 格, _, _ in 看.文們(g)})
    return 沒說誰(f) and 看.動詞(f) in 動作是('買') and any((g[1] != f[1] and 'x' not in g and 沒說誰(g) and (看.動詞(g) == 'sell') and (g[3] == f[3]) and (g[5] == f[5]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實)))

def 換地方(f: list, 看) -> list | None:
    from 基本.查 import 動作類
    if getattr(看.帳, '放好了', False):
        return None
    提過, 誰, 處 = (看.提過, f[3], f[4])
    if f[0] != '移轉' or 看.問 or (動作類(看.動詞(f)) not in ('放', '移動') and (not (動作類(看.動詞(f)) == '做' and 處 in 提過 and (提過[處].類 == '容器')))) or (誰 not in 提過) or (處 not in 提過) or (提過[誰].類 != '人') or (提過[處].類 not in _放東西的):
        return None
    問的人 = {看.換(p, 看.帳.填) for g in 看.帳.事實 if {'x', '-x'} & {str(v) for v in g} for p, _ in 看.帳格(g)}
    import 同名
    if 誰 not in 問的人 or 處 in 問的人 or any((p in 提過 and 提過[p].多 and 同名.是裡面的一個(提過[處].字, 提過[p].字) for p in 問的人)):
        return None
    自己的 = bool({字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {'his', 'her', 'their', 'my'})
    if 看.角色(f).split('·退')[0] in 字表()['還的動作'] or any((g[0] == '移轉' and g[1] != f[1] and (g[5] == f[5]) and (看.換(g, 看.帳.填)[3:5] == [處, 誰]) for g in 看.帳.事實)):
        return None
    後來 = [h for h in (看.換(g, 看.帳.填) for g in 看.帳.事實) if h[0] == '移轉' and h[1] != f[1] and (h[3] == 誰) and (h[6] == '全部') and (int(h[2][1:]) > int(f[2][1:])) and (h[4] == '外' or (h[4] in 提過 and 提過[h[4]].類 == '人'))]
    from 基本.查 import 用處的字
    其餘的 = [h for h in (看.換(g, 看.帳.填) for g in 看.帳.事實) if h[0] == '取分' and h[3] == 誰 and (h[7:8] == ['現在']) and (int(h[2][1:]) > int(f[2][1:])) and any(({*w.lower().split()} & 用處的字('其餘') for _, _, w in 看.文們(h)))]
    if 其餘的 and any((g[0] in ('移轉', '取分') and {'x', '-x'} & {str(v) for v in g} for g in 看.帳.事實)):
        return None
    if 後來:
        問事 = any((g[0] == '移轉' and {'x', '-x'} & {str(v) for v in g} for g in 看.帳.事實))
        from 事實種類 import 題目沒說 as 是題目沒說
        return None if 問事 else _停(是題目沒說(f'放到 {提過[處].字} 的那幾個算不算 {提過[誰].字} 還有的，沒說'))
    if 看.角色(f).split('·退')[0] in 字表()['還的動作'] or any((g[0] == '移轉' and g[1] != f[1] and (g[5] == f[5]) and (看.換(g, 看.帳.填)[3:5] == [處, 誰]) for g in 看.帳.事實)):
        return None
    if any((g[0] == '量' and g[1] != f[1] and ('剩下' in str(看.角色(g)) or 看.說的時候(g) == '現在') and (看.換(g[3], 看.帳.填) == 誰) and (看.換(g[4], 看.帳.填) == 看.換(f[5], 看.帳.填)) and (int(g[2][1:]) >= int(f[2][1:])) and ('x' not in g) for g in 看.帳.事實)):
        return _停(f'放到 {提過[處].字} 的那幾個算不算 {提過[誰].字} 全部有的，沒說') if {'合計', '擁有'} & {*看.問法} and (not any((g[0] == '量' and str(g[5]) == 'x' and (g[2] == 't0') for g in 看.帳.事實))) else None
    if 放進去就沒了(提過[處].字, 提過.get(f[5])):
        return None
    if not 自己的 and 詞頭(提過[處].字) in 機構主人._載()['機構'] and (詞頭(提過[處].字) not in 字表()['家裡的地方']):
        return _停(f'搬到 {提過[處].字} 的那幾個還是不是 {提過[誰].字} 的，沒說') if 看.動詞(f) == 'move' else None
    if '剩下' in 看.問法 and '裡' in f[1]:
        return None
    if '剩下' in 看.問法:
        return None if not 自己的 and 提過[處].類 == '容器' else _停(f'放到 {提過[處].字} 的那幾個算不算剩下的，沒說')
    return [] if 自己的 or f[6] == '全部' or 提過[處].類 != '容器' or {'合計', '擁有'} & {*看.問法} or 問的沒說在不在身上(看) else None

def 問的沒說在不在身上(看) -> bool:
    import 事實_升降
    return '剩下' not in 看.問法 and (not re.search('(?i)\\b(?:with|left|now|still|remain\\w*)\\b', 事實_升降._原問句(看)))

def _後面才說在哪(行們: list) -> list:
    import 看表
    填 = {x.split('｜')[1]: x for x in 行們 if x.startswith('填｜') and '｜那裡｜整題沒說' in x}
    if not 填:
        return 行們
    表, 源 = (看表.事實們(行們), 看表.源們(行們))
    動們, 先後 = ([f for f in 表 if f[0] in ('移轉', '取分')], {(h[3], h[4]) for h in 表 if h[0] == '早於'})
    句號 = lambda f: int(f[1][1:].split('.')[0])
    for f in 動們:
        空 = next((p for p in f[3:5] if p in 填), None)
        有 = [g for g in 表 if g[0] == '量' and g[4] == f[5]]
        if not 空 or len({g[3] for g in 有}) != 1 or 有[0][3] in 填 or 有[0][3].startswith('空'):
            continue
        誰 = 有[0][3]
        if all((句號(g) > 句號(f) and (源[g[1]][5] == '現在' or (f[1], g[1]) in 先後) for g in 有)) and (not any((g[0] == '份' and g[4] == f[5] or (g in 動們 and g is not f and (g[5] == f[5]) and (not {空, 誰} & {*g[3:5]})) for g in 表))):
            行們 = [f'填｜{空}｜{誰}｜前面沒說是誰的，整題只有後面這裡說過有｜｜讀者指揮' if x == 填[空] else x for x in 行們]
    return 行們

def 那裡是哪裡(行們: list, 類們: dict) -> list:
    行們 = _後面才說在哪(行們)
    事 = [x[1:-1].split() for x in 行們 if x.startswith(('(量 ', '(移轉 ', '(取分 ', '(份 '))]
    走 = {(f[3], f[5]) for f in 事 if f[0] in ('移轉', '取分') and f[4] == '外' and (類們.get(f[3]) in ('物品', '容器', '地方'))}
    走 |= {(f[3], f[4]) for f in 事 if f[0] == '份' and 類們.get(f[3]) in ('物品', '容器', '地方', '組織')}
    if len(走) != 1:
        return 行們
    (處, 物), = 走
    有 = [f for f in 事 if f[0] == '量' and f[4] == 物]
    if len(有) != 1 or f'填｜{有[0][3]}｜那裡｜' not in ''.join((x[:len(f'填｜{有[0][3]}｜那裡｜')] for x in 行們)) or any((處 in f[3:5] and f[0] == '移轉' and (f[3] != 處) for f in 事)):
        return 行們
    空 = 有[0][3]
    return [f'填｜{空}｜{處}｜後面說了他們在這裡、從這裡走出去｜｜讀者指揮' if x.startswith(f'填｜{空}｜那裡｜') else x for x in 行們]

def 箱子的主人(f: list, 表: list, 看, 問的人) -> str:
    箱 = f[3]
    if 箱 not in 看.提過 or 看.提過[箱].類 == '人' or 箱 in 問的人 or (not any((g[0] == '率' and g[4] == 箱 and (g[5] == f[5]) for g in 表))):
        return ''
    箱們 = {箱, *裝它的(表, [箱])}
    主們 = {p for g in 表 if g[0] in ('量', '移轉') and '裡' not in g[1] and (g[4 if g[0] == '量' else 5] in 箱們) and str(g[5 if g[0] == '量' else 6]).isdigit() and (int(g[5 if g[0] == '量' else 6]) > 1) for p in [g[3] if g[0] == '量' else g[4]] if p != '外'}
    return 主們.pop() if len(主們) == 1 and (not any((g[0] == '量' and g[3] == 箱 and (g[4] == f[5]) for g in 表))) else ''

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

def _跟店買(f: list, 表: list, 看, 問的人) -> list:
    from 基本.查 import 動作是
    from 常識.集合 import 屬於
    提過 = 看.提過
    是店 = lambda p: 屬於(提過[p].字, 'mercantile establishment')['值'] == 1
    if f[0] != '移轉' or f[3] != '外' or 看.動詞(f) not in 動作是('買') or (f[4] not in 提過) or 是店(f[4]):
        return f
    有的 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5] and (g[3] in 提過)}
    是人 = 提過[f[4]].類 == '人' and (not 機構主人.是機構(提過[f[4]].字))
    if not 是人 and (提過[f[4]].類 == '容器' or (not 機構主人.是機構(提過[f[4]].字) and 提過[f[4]].類 != '組織') or any((f[4] in 看.帳格(g)[0][:1] for g in 表 if g[0] == '量' and 看.帳格(g)))):
        return f
    店們 = {p for p in 有的 if 是店(p)} or {p for p in 有的 if 是人 and len(有的) == 1 and (p in 問的人 or (問的人 and (not {*問的人} & {*提過}) and 提過[p].字[:1].islower())) and (p != f[4]) and ('剩下' in 看.問法) and ('裡' not in f[1])}
    return [*f[:3], *店們, *f[4:]] if len(店們) == 1 else f

def 另外拿過(人: str, 表: list, 除了: str, 物: str) -> bool:
    from 事實種類 import 攤
    們 = {*str(人).split('+'), str(人)}
    return any((g[1] != 除了 and (not (g[0] == '移轉' and g[4] == '外')) and 們 & (格 := {y for x in 攤(g[3:]) for y in re.split('[.@+]', str(x))}) and (物 in 格) for g in 表))

def 先有才吃(主: str, f: list, 表: list) -> bool:
    幾時 = lambda g: int(g[2][1:])
    return any((g[0] == '量' and g[3] == 主 and (g[4] == f[5]) and (幾時(g) <= 幾時(f)) or (g[0] == '移轉' and g[4] == 主 and (g[5] == f[5]) and (幾時(g) < 幾時(f))) for g in 表))

def _吃別人那堆(f: list, 表: list, 看, 問的人) -> str:
    import 文法部件
    if f[0] != '移轉' or f[4] != '外' or '剩下' not in 看.問法 or (not 文法部件.弄掉東西(看.動詞(f))) or _自己帶的(f, 看) or ('裡' in f[1]):
        return ''
    有 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]} | {g[4] for g in 表 if g[0] == '移轉' and g[5] == f[5] and (g[1] != f[1])} - {'外'}
    處 = 有.pop() if len(有) == 1 else ''
    if 處 and (另外拿過(f[3], 表, f[1], f[5]) or not 先有才吃(處, f, 表)):
        return ''
    return 處 if 處 in 看.提過 and 看.提過[處].類 == '人' and ({*問的人} <= {處}) and (處 not in str(f[3]).split('+')) else ''

def _是還回去(g: list, 看) -> bool:
    import 移轉字
    return 看.動詞(g).replace('·', ' ') in 移轉字.字['還'] or 'back' in 看.動詞(g).split('·')

def 從哪拿(f: list, 表: list, 看, 問的人=()) -> list:
    提過, 動詞 = (看.提過, 看.動詞(f))
    if f[0] == '移轉' and f[5] in 提過 and (提過[f[5]].類 == '單位') and (' of ' not in 提過[f[5]].字):
        裝的 = {(g[3], g[4]) for g in 表 if g[0] == '量' and g[4] in 提過 and 提過[g[4]].字.lower().startswith(提過[f[5]].字.lower() + ' of ')}
        if len(裝的) == 1 and (not any((g[0] == '量' and g[4] == f[5] for g in 表))) and (next(iter(裝的))[0] not in f[3:5]):
            f = [*f[:5], next(iter(裝的))[1], *f[6:]]
    if f[0] == '移轉' and f[4] in 提過 and (提過[f[4]].類 == '人') and any((g[0] == '移轉' and (not _是還回去(g, 看)) and (g[3] == f[4]) and (g[5] == f[5]) and (int(g[2][1:]) > int(f[2][1:])) and (g[4] in 提過) and (提過[g[4]].類 != '人') and any((h[0] in ('量', '裝載') and h[3:5] == g[4:6] for h in 表)) for g in 表)):
        沒寫從哪 = 動詞 in __import__('移轉字').字['借'] and '來' not in {格 for 格, _, _ in 看.文們(f)} and any((g[0] == '移轉' and (not _是還回去(g, 看)) and (g[3:6] == [f[4], f[3], f[5]]) and (int(g[2][1:]) > int(f[2][1:])) for g in 表))
        return [*f[:3], '外', *f[4:]] if 沒寫從哪 else f
    if f[0] == '移轉' and (主 := 箱子的主人(f, 表, 看, 問的人)):
        f = [*f[:3], 主, *f[4:]]
    if f[0] == '移轉' and (主 := 箱子的主人([*f[:3], f[4], f[3], *f[5:]], 表, 看, 問的人)) and (not any((g[0] in ('量', '移轉') and g[1] != f[1] and ('裡' not in g[1]) and ((g[3] if g[0] == '量' else g[4]) == f[3]) and (g[4 if g[0] == '量' else 5] == f[5]) for g in 表))):
        f = [*f[:3], '外' if f[3] == 主 else f[3], 主, *f[5:]]
    if _加到自己帳上(f, 表, 看, 問的人):
        return [*f[:3], '外', f[3], *f[5:]]
    if (歸 := _歸那裡(f, 表, 看, 問的人)) != f:
        return 歸
    if (家 := _家人替他做(f, 表, 看, 問的人)) != f:
        return 家
    if (堆 := _只有一堆(f, 表, 看, 問的人)) != f:
        return 堆
    if (架 := _店裡架上的(f, 表, 看, 問的人)) != f:
        return 架
    if (中 := _中文那一堆(f, 表, 看, 問的人)) != f:
        return 中
    if (架 := _買新的補上(f, 表, 看, 問的人)) != f:
        return 架
    if (店 := _跟店買(f, 表, 看, 問的人)) != f:
        return 店
    if (主 := _吃別人那堆(f, 表, 看, 問的人)):
        return [*f[:3], 主, *f[4:]]
    if f[0] != '移轉' or f[4] != '外' or 動詞 not in 字表()['從地方拿的動作'] or (f[3] not in 提過) or (f[3] in 問的人) or _自己帶的(f, 看):
        return f
    位 = {格: p for 格, p, _ in 看.文們(f)}
    if 提過[f[3]].類 not in ('人', '動物') and 位.get('來', -1) > 位.get('值', 位.get('物', 10 ** 6)):
        return f
    有 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]} | {g[4] for g in 表 if g[0] == '移轉' and g[5] == f[5] and (g[1] != f[1])} - {'外'}
    if not 有 and f[5] in 提過:
        有 = {g[3] for g in 表 if g[0] == '量' and g[4] in 提過 and (小類(提過[f[5]].字, 提過[g[4]].字) or 說過在裡面(f[5], g[4], 看.帳))}
    處, = 有 if len(有) == 1 else (f[3],)
    return f if 處 == f[3] or 處 == '外' or (處 in 提過 and (提過[處].類 == '人' or (提過[處].類 == '未定' and 提過[處].多))) else [*f[:3], 處, *f[4:]]

def _不是他的(處: str, 提過: dict) -> bool:
    from 大類小類 import _是一種
    頭 = 詞頭(提過[處].字)
    return 提過[處].類 == '人' or _是一種(頭, 'institution') or (_是一種(頭, 'social group') and (not _是一種(頭, 'building')))

def 好幾個箱子放在(帳, 除了: str='', 箱: str='') -> list:
    填 = lambda x: 帳.填.get(x, x)
    箱們 = {填(g[4]) for g in 帳.事實 if g[0] == '率' and len(g) > 6 and (g[1] != 除了)}
    return sorted({填(g[3]) for g in 帳.事實 if g[0] == '量' and g[1] != 除了 and (填(g[4]) in 箱們) and (箱 in ('', 填(g[4]))) and str(g[5]).isdigit() and (int(g[5]) > 1) and (填(g[3]) == '那裡')})

def 箱子們就是那裡(表: list, 要: list, 帳) -> tuple:
    import 螺旋語 as 語
    from 事實種類 import 分不清
    if 要[0] != '量' or len(要) != 6:
        return (表, 要)
    if {x.號 for x in 帳.提到們[0][1] if x.類 in ('物品', '未定') and 補空格.是地方(詞頭(x.字))} - {*要}:
        return (表, 要)
    是群 = {d['代號']: d['值'] for d in 語.取欄(帳.行們, '歸') if d['哪種'] in ('裡的一個', '哪一群沒說')}
    if 要[3] in 是群 and (not any((x.號 == 要[3] for x in 帳.提到們[0][1]))):
        處們 = [好幾個箱子放在(帳, 箱=h) for h in 是群[要[3]].split('+')]
        if {len(x) for x in 處們} != {1} or len({x[0] for x in 處們}) != 1:
            return (表, 要)
        要 = [*要[:3], 處們[0][0], *要[4:]]
    裝們 = [f for f in 表 if f[0] == '率' and len(f) > 6 and (f[5] == 要[4])]
    if '+' in 要[3] and {*要[3].split('+')} == {f[4] for f in 裝們} and (len((共 := {x for f in 裝們 for x in 好幾個箱子放在(帳, 箱=f[4])})) == 1):
        要 = [*要[:3], *共, *要[4:]]
    問的 = 帳.提過.get(要[3])
    幾箱 = [f for f in 裝們 if f[4] != '外']
    if 問的 and 問的.多 and (' ' not in 問的.字) and 幾箱 and (要[3] not in {f[4] for f in 表 if f[0] == '率'}) and all((f[4] in 帳.提過 and 詞頭(帳.提過[f[4]].字) == 詞頭(問的.字) for f in 幾箱)) and (len((共 := {x for f in 幾箱 for x in 好幾個箱子放在(帳, 箱=f[4])})) == 1):
        另外 = {f[3] for f in 表 if f[0] in ('量', '裝載') and f[4] == 要[4] and (f[0] == '量' or not 好幾個箱子放在(帳, 箱=f[3])) and (f[3] not in 共) and (f[3] in 帳.提過) and (詞頭(帳.提過[f[3]].字) == 詞頭(問的.字))}
        要 = [*要[:3], '+'.join([*共, *sorted(另外)]), *要[4:]]
    for 率 in 裝們:
        箱 = 率[4]
        處 = 好幾個箱子放在(帳, 箱=箱)
        別箱 = {f[4] for f in 裝們 if f[4] != 箱 and 好幾個箱子放在(帳, 箱=f[4]) == 處}
        箱們 = {箱} | {h for h, g in 是群.items() if g == 箱}
        別們 = 別箱 | {h for h, g in 是群.items() if g in 別箱}
        箱們 = 箱們 | (別們 | {h for h, g in 是群.items() if {*g.split('+')} <= {箱, *別箱}} if 要[3] in 處 else set())
        搬 = [f for f in 表 if f[0] == '移轉' and f[5] == 要[4] and {*箱們, *處} & {*f[3:5]}]
        一個 = 帳.提過[箱].字.isascii() and {x.多 for x in 帳.提到們[0][1] if x.號 == 箱} == {False} if 箱 in 帳.提過 else True
        每個都搬 = any((isinstance(x, list) and x[1] == '每個' for f in 搬 for x in f))
        if len(處) != 1 or 要[3] not in (箱, *處) or 一個 or 每個都搬 or (not 搬 and (not str(率[3]).isdigit())):
            continue
        頭 = lambda h: 詞頭(帳.提過[h].字) if h in 帳.提過 and 帳.提過[h].類 != '人' else h
        if 要[3] == 箱 and any((頭(x) == 頭(箱) for f in 表 if f[0] == '移轉' and f[5] == 要[4] for x in f[3:5] if x not in 箱們 | 別們)) and (頭(箱) in {頭(x) for x in 別箱}):
            raise 分不清(f'{帳.提過[要[4]].字} 放進哪一種 {頭(箱)}，沒說')
        if 要[3] == 箱 and 別們:
            表 = [[*f[:3], *('外' if x in 別們 else x for x in f[3:5]), *f[5:]] if any((f is g for g in 搬)) else f for f in 表 if any((f is g for g in 搬)) or not 別們 & {str(x) for x in f[3:6]}]
            搬 = [f for f in 表 if f[0] == '移轉' and f[5] == 要[4] and {*箱們, *處} & {*f[3:5]}]
        換 = lambda x: 處[0] if x in 箱們 else x
        return ([[*f[:3], *map(換, f[3:5]), *f[5:]] if any((f is g for g in 搬)) else f for f in 表], [*要[:3], 處[0], *要[4:]])
    return (表, 要)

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

def _不知從哪拿的(人, 物, f, 事們, 提過, 有量, 看) -> bool:
    if not {人, 物, f[3], f[5]} <= {*提過} or 提過[f[5]].字.isascii() or 人 in f[3:5] or (提過[人].類 == '人') or (提過[f[3]].類 != '人') or ((人, 物) not in 有量):
        return False
    if f[5] != 物 and 詞頭(提過[f[5]].字) != 詞頭(提過[物].字) and (not _中文是一種(提過[f[5]].字, 提過[物].字)):
        return False
    if (f[3], f[5]) in 有量:
        return False
    from fractions import Fraction as F
    幾 = lambda g: F(str(g[6])) if re.fullmatch('\\d+(?:/\\d+)?', str(g[6])) else None
    前 = [g for g in 事們 if g[0] == '移轉' and g[5] == f[5] and (f[3] in g[3:5]) and (g[1] != f[1]) and (int(g[2][1:]) <= int(f[2][1:]))]
    if any((g[4] == f[3] for g in 前)) and (None in map(幾, [*前, f]) or sum((幾(g) if g[4] == f[3] else -幾(g) for g in 前)) >= 幾(f)):
        return False
    return f[4] == '外' or f[4] in 提過

def 說不清(問的: tuple, f: list, 事們: list, 看, 有量: set, 動詞: str, 兩頭=False):
    import 看表
    import 螺旋語 as 語
    from 基本.查 import 動作類
    (人, 物), 提過 = (問的, 看.提過)
    if any((d['代號'] in f[3:5] and d['哪種'] in ('裡的一個', '哪一群沒說') and (人 == '那裡' or 人 in d['值'].split('+')) for d in 語.取欄(看.帳.行們, '歸'))):
        return None
    if 人 in 提過 and 人 not in f[3:5] and (提過[人].類 != '人') and (f[3] == '外' and _在外面(f, 人, 看) or (f[3] in 提過 and f[4] != '外' and 補空格.是地方(詞頭(提過[f[3]].字)) and (詞頭(提過[f[3]].字) != 詞頭(提過[人].字)))):
        return None
    if (f[3] == '外' or (人 not in f[3:5] and f[3] in 提過 and (提過[f[3]].類 == '人') and (not any((g[0] == '移轉' and g[3:6] == [f[4], 人, f[5]] and _是還回去(g, 看) for g in 事們))))) and any((g[0] == '移轉' and g[3:6] == [f[4], 人, f[5]] and (int(g[2][1:]) > int(f[2][1:])) for g in 事們)):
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
    if 物 in 提過 and f[5] in 提過 and (人 in f[3:5]) and ((人, f[5]) not in 有量) and 算在裡面(物, f[5], 提過):
        return f'{提過[f[5]].字} 是哪一種，沒說'
    if _不知從哪拿的(人, 物, f, 事們, 提過, 有量, 看):
        return f'{提過[f[3]].字} 動的那些 {提過[f[5]].字} 是從哪裡來的，沒說'
    if f[3] == '外' and 人 in 提過 and (提過[人].類 != '人') and {(人, f[5]), (人, 物)} & 有量 and (f[4] in 提過) and (提過[f[4]].類 == '人') and (物 in 提過) and (f[5] in 提過) and (物 != f[5]) and 算在裡面(f[5], 物, 提過):
        return f'{提過[f[4]].字} 拿到的那些 {提過[f[5]].字} 算不算 {提過[人].字} 的，沒說'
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
    if f[3] == '外' and 人 in 提過 and (提過[人].類 != '人') and ((人, f[5]) in 有量 or ((人, 物) in 有量 and 提過[f[5]].字.lower() == 'new ' + 提過[物].字.lower())) and (f[4] in 提過) and (提過[f[4]].類 == '人'):
        return f'{提過[f[4]].字} 拿到的那些 {提過[f[5]].字} 是不是從 {提過[人].字} 來的，沒說'
    手上 = {*有量, *((g[4], g[5]) for g in 事們 if g[0] in ('移轉', '取分') and (g[3] == '外' or (g[1] != f[1] and g[2] < f[2])) and (g[4] in 提過) and 提過[g[4]].字[0].isupper())}
    if 人 not in f[3:5] and (f[4] == '外' or (f[4] in 提過 and 提過[f[4]].類 not in ('容器', '物品', '地方') and (not 看表._有編號(提過[f[4]].字)))) and (人 in 提過) and (提過[人].類 != '人') and ((人, f[5]) in 有量) and (f[3] in 提過) and (提過[f[3]].類 == '人') and ((f[3], f[5]) not in 手上):
        if any((g[0] == '量' and g[2] == f[2] and (g[3] == f[3]) and (g[4] == f[5]) and (看.角色(g) == '剩下') for g in 事們)):
            return f'剩下的 {提過[f[5]].字} 還不會算到 {提過[人].字}'
        return f"{提過[f[3]].字} {('不小心' if 看.動詞(f) in 字表()['不小心少掉的動作'] else '')}{少掉的說不清} {提過[f[5]].字} 是不是 {提過[人].字} 的，沒說"
    別人有 = [q for q, o in 手上 if o in 提過 and (o == f[5] or 小類(提過[o].字, 提過[f[5]].字))]
    動 = [p for p in f[3:5] if p in 提過]
    自己拿的 = lambda q: (拿 := [g for g in 事們 if g[0] in ('移轉', '取分') and g[4] == q and (g[5] == f[5])]) and all((g[3] == '外' and 看.動詞(g) in 字表()['從地方拿的動作'] for g in 拿)) and ((q, f[5]) not in 有量)
    付 = 提過[f[5]].類 == '錢' and f[1].endswith('錢')
    if 動 and (not 付) and (f[3] in 提過 and str(f[6]).startswith('k') or 動詞 in 字表()['從地方拿的動作']) and (動[0] != 人) and ((動[0], f[5]) not in 手上) and any((q != 動[0] and (not 自己拿的(q)) for q in 別人有)):
        return f'{提過[動[0]].字} 動的那些 {提過[f[5]].字} 是從哪裡來的，沒說'
    地 = ('物品', '容器', '地方')
    if f[0] in ('移轉', '取分') and f[4] == '外' and (f[3] in 提過) and (人 in 提過) and (人 != f[3]) and (提過[f[3]].類 in 地) and (提過[人].類 in 地) and (提過[f[5]].類 in ('人', '動物') or 動作類(看.動詞(f)) == '移動'):
        if any((g[0] == '率' and g[5] == f[5] and (g[4] in 提過) and (g[4] != f[3]) and (詞頭(提過[g[4]].字) == 詞頭(提過[f[3]].字)) for g in 看.帳.事實)):
            return f'{提過[f[3]].字} 是那幾個裡的一個，一共剩幾個這裡不會算'
        if (人, f[5]) in 有量:
            return None
        if (f[3], f[5]) not in 有量 and any((g[0] == f[0] and g[3] == 人 and (g[4] == '外') and (g[5] == f[5]) for g in 事們)):
            return f'{提過[f[5]].字} {兩個地方走的}，本來各有幾個，沒說'
    平分 = any((g[1] == f[1] and ['性質', '均分'] in g for g in 看.帳.事實))
    for p in () if 兩頭 or 平分 or (f[3] == '外' and 從地上撿(f, 看)) or (提過.get(人) and 提過[人].類 == '人' and _他自己的(f, 看)) else 動:
        if 提過[p].類 == '物品' and (not _像別家(詞頭(提過[p].字))) and (not (p == f[3] and f[4] == '外' and 看.角色(f).endswith('·off'))):
            continue
        if p == f[4] and f[3] in 提過 and (提過[f[3]].類 == '人') and ((f[3], f[5]) in 手上) and (人 not in f[3:5]) and (人 in 提過) and (提過[人].類 != '人') and any((g[0] == '移轉' and g[4] == f[3] and (g[5] == f[5]) for g in 事們)):
            continue
        if any(('+' in str(x) for x in 看.帳.填.values())) and (拿 := [g for g in 事們 if g[0] == '移轉' and g[4] == p and (g[5] == f[5])]) and all((g[3] == '外' for g in 拿)) and all((q in 提過 and 提過[q].類 == '人' for q, o in 手上 if o == f[5])):
            continue
        if 提過[p].字.islower() and (p, f[5]) not in 有量 and (p != 人 or 提過[p].字 in 字表()['泛稱的人']) and (人 not in f[3:5] or p == 人) and any((q != p and (o == f[5] or (o in 提過 and 小類(提過[f[5]].字, 提過[o].字))) for q, o in 手上)):
            return f'{提過[p].字} 那幾個 {提過[f[5]].字} 是誰的，沒說'
    return None
