# -*- coding: utf-8 -*-
from __future__ import annotations
import 詞形
import 螺旋語 as 語
from 基本 import 多義的, 查

def _拆名(字: str) -> tuple:
    頭, _, 裡 = 字.lower().partition(' of ')
    return (頭, 裡.split())

def _一樣的叫法(甲: str, 乙: str) -> bool:
    (頭甲, 裡甲), (頭乙, 裡乙) = (_拆名(甲), _拆名(乙))
    if 詞形.單(頭甲) != 詞形.單(頭乙) or 甲.lower() == 乙.lower() or (not (裡甲 or 裡乙)):
        return False
    長, 短 = (裡甲, 裡乙) if len(裡甲) > len(裡乙) else (裡乙, 裡甲)
    return not 短 or 長[-len(短):] == 短

def 同一樣(前: dict, 後: dict) -> dict:
    出 = {}
    for h, x in 後.items():
        if h in 前 or any((y.字.lower() == x.字.lower() for y in 前.values())):
            continue
        像 = [g for g, y in 前.items() if _一樣的叫法(x.字, y.字) and (_拆名(y.字)[1] or not _拆名(x.字)[1])]
        同頭 = [g for g, y in 前.items() if 詞形.單(_拆名(y.字)[0].split()[-1]) == 詞形.單(_拆名(x.字)[0].split()[-1])]
        if len(像) == 1 and (len(同頭) == 1 or _拆名(x.字)[1]):
            出[h] = 像[0]
    return 出

def _第幾句(f: list) -> int:
    return int(f[1][1:].split('.')[0])

def _分的是同一樣(份: list, 名: str) -> bool:
    from 大類小類 import 屬於
    樣, 修 = (str(份[5]).strip('"').lower().split(), 名.lower().split()[:-1])
    return bool({*樣} & {*修}) or (any((屬於(w, 'color') for w in 樣)) and any((屬於(w, 'color') for w in 修)))

def 後面叫短了(行們: list) -> list:
    import re
    from 看表 import 指揮帳
    帳 = 指揮帳(行們)
    換 = {}
    for h, x in 帳.提過.items():
        像 = [g for g, y in 帳.提過.items() if g != h and _拆名(y.字)[0] == 詞形.單(x.字.lower()) and _拆名(y.字)[1] and (y.類 == x.類)]
        同頭 = [g for g, y in 帳.提過.items() if g != h and 詞形.單(_拆名(y.字)[0].split()[-1]) == 詞形.單(x.字.lower())]
        if ' ' in x.字 or len(像) != 1 or len(同頭) != 1:
            continue
        事們 = {k: {(f[0], f[3] == '外') for f in 帳.事實 if k in f[3:6]} for k in (h, 像[0])}
        先 = {k: min((int(f[1][1:].split('.')[0]) for f in 帳.事實 if k in f[3:6])) if 事們[k] else 0 for k in 事們}
        if 事們[h] and 事們[h] == 事們[像[0]] and (事們[h] <= {('移轉', True), ('量', False)}) and (len(事們[h]) == 1) and (先[像[0]] <= 先[h]):
            換[h] = 像[0]
    for h, x in 帳.提過.items():
        頭, 內 = _拆名(x.字)
        裝 = [f[4] for f in 帳.事實 if f[0] == '率' and f[4] in 帳.提過 and (f[5] in 帳.提過) and (f[4] != h) and (詞形.單(帳.提過[f[4]].字.lower()) == 頭) and (詞形.單(帳.提過[f[5]].字.lower()) == 詞形.單(' '.join(內)))] if 內 else []
        if h not in 換 and len({*裝}) == 1:
            換[h] = 裝[0]
    for h, x in 帳.提過.items():
        名 = x.字.lower()
        同頭 = [g for g, y in 帳.提過.items() if g != h and g not in 換 and (' of ' not in y.字) and (詞形.單(y.字.lower().split()[-1]) == 詞形.單(名))]
        if ' ' in 名 or h in 換 or len(同頭) != 1 or (' ' not in 帳.提過[同頭[0]].字) or (帳.提過[同頭[0]].類 != x.類):
            continue
        長, 短 = ([f for f in 帳.事實 if k in f[3:7]] for k in (同頭[0], h))
        if 短 and any((f[0] in ('量', '移轉') and str(f[5 if f[0] == '量' else 6]).isdigit() and (int(f[5 if f[0] == '量' else 6]) > 1) or (f[0] == '率' and f[5] == 同頭[0]) for f in 長)) and any((f[0] == '率' and f[4] == h for f in 短)) and (min(map(_第幾句, 長)) <= min(map(_第幾句, 短))):
            換[h] = 同頭[0]
    補主, 也叫 = ({}, [])
    for h, x in 帳.提過.items():
        有們 = [f for f in 帳.事實 if f[0] == '量' and f[4] != h and (f[4] in 帳.提過) and (' ' in (y := 帳.提過[f[4]].字.lower())) and (' of ' not in y) and (詞形.單(y.split()[-1]) in (詞形.單(x.字.lower()), x.字.lower()))]
        裡 = [f for f in 帳.事實 if h in f[3:6]]
        if ' ' not in x.字 and h not in 換 and (len(有們) == 1) and 裡 and all((f[0] == '份' and f[4] == h and (_第幾句(f) > _第幾句(有們[0])) and (not _分的是同一樣(f, 帳.提過[有們[0][4]].字)) for f in 裡)):
            換[h] = 有們[0][4]
            也叫.append(語.行('歸', 有們[0][4], '也叫', x.字.lower(), f'原來＝{h[:-1]}・{h[-1]}', '換個叫法'))
            補主 |= {f[3]: 有們[0][3] for f in 裡 if 帳.填.get(f[3]) == '那裡' and 有們[0][3] in 帳.提過}
    if 補主:
        行們 = [語.行('填', d['代號'], 補主[d['代號']], '分的就是前面說過有幾個的那一種', '', '讀者指揮') if y.startswith('填｜') and (d := 語.取欄([y], '填')[0])['代號'] in 補主 else y for y in 行們]
    return [re.sub('|'.join(map(re.escape, 換)) + '(?![A-Z0-9])', lambda m: 換[m[0]], y) for y in 行們] + 也叫 if 換 else 行們

def 都是那一種(行們: list, 問行們: list) -> list:
    行們 = 收在那裡的(行們, 問行們)
    import re
    from 大類小類 import 是一種
    from 看表 import 指揮帳, 換空格
    前, 帳 = (指揮帳(行們), 指揮帳([*行們, *問行們]))
    問 = [f for f in 指揮帳(問行們).事實 if f[0] == '量' and 'x' in f[5:6]]
    表 = [換空格(f, 前.填) for f in 前.事實]
    每 = [f for f in 表 if f[0] == '率' and f[4] in 前.提過 and 前.提過[f[4]].多 and (f[5] in 前.提過)]
    if len(問) != 1 or len(每) != 1 or 問[0][4] not in 帳.提過 or (問[0][4] in 前.提過):
        return 行們
    層, 物 = (每[0][4], 問[0][4])
    裝 = {f[4] for f in 表 if f[0] in ('裝載', '量') and f[3] in 前.提過 and (f[3] != 層) and (前.提過[f[3]].字.lower().split()[-1:] == [詞形.單(前.提過[層].字.split()[-1])])} | {每[0][5]}
    if len(裝) < 2 or not all((o in 前.提過 and 是一種(詞形.單(前.提過[o].字.split()[-1]), 詞形.單(帳.提過[物].字.split()[-1])) for o in 裝)):
        return 行們
    return [re.sub('|'.join(map(re.escape, sorted(裝))) + '(?![A-Z0-9])', 物, x) for x in 行們]

def 收在那裡的(行們: list, 問行們: list) -> list:
    from 看表 import 事實們, 指揮帳
    帳 = 指揮帳([*行們, *問行們])
    填 = 帳.填
    問 = [f for f in 事實們(問行們) if f[0] == '量' and 'x' in f]
    有 = [f for f in 事實們(行們) if f[0] == '量']
    收 = {d['代號'] for d in 語.取欄(行們, '歸') if d['哪種'] in ('收在', '在哪')}
    裡 = {f"S{d['號']}": d['提到'] for d in 語.取欄(行們, '句')}
    if len(問) != 1 or any((f[4] == 問[0][4] and f[1] not in 收 for f in 有)) or sum((f[4] == 問[0][4] for f in 有)) < 2:
        return 行們
    換 = {}
    for h in 填.get(問[0][3], 問[0][3]).split('+'):
        們 = [f for f in 有 if f[4] == 問[0][4] and f'{h}=' in 裡.get(f[1].split('.')[0], '')]
        if any((f[3] == h for f in 有)) or len(們) != 1 or 們[0][1] in 換 or (帳.提過[們[0][3]].類 == '人') if 們 and 們[0][3] in 帳.提過 else True:
            return 行們
        換[們[0][1]] = (們[0][3], h)
    return [y.replace(f' {換[k][0]} ', f' {換[k][1]} ', 1) if y.startswith('(量 ') and (k := y.split()[1]) in 換 else y for y in 行們]

def _複名(字: str) -> str:
    from 事實行說話 import 複
    頭, 中, 裡 = 字.partition(' of ')
    *前, 末 = 頭.split()
    return ' '.join([*前, 複(詞形.單(末))]) + 中 + 裡

def _脫掉(字: str, 前: dict, 表: list) -> str:
    from 常識 import 兩半
    頭, *後 = 字.lower().split()
    if not 後 or ' '.join(後) not in {y.字.lower() for y in 前.values()} or any(({*y.字.lower().split()} & {頭, *兩半.另一半(頭)} for y in 前.values())):
        return ''
    買來的 = 查.動作類(詞形.動詞原形(頭) or 頭) in ('拿到', '用錢換進來') and any((g[0] == '移轉' and g[3] == '外' for g in 表))
    if 頭 in 兩半.好的字() and (any((g[0] == '份' for g in 表)) or any((y.字.lower().endswith(' ' + ' '.join(後)) for y in 前.values()))):
        return ''
    return ' '.join(後) if 買來的 or 頭 in 兩半.好的字() else ''

def 問句改叫(空句: str, 前帳, 後帳) -> str:
    前, 後 = (前帳.提過, 後帳.提過)
    尾 = lambda 字: 詞形.單(字.lower().split()[-1])
    for h, g in 同一樣(前, 後).items():
        if len({x.字.lower().split(' of ')[-1] for x in 前.values() if ' ' in x.字.split(' of ')[-1] and 尾(x.字) == 尾(後[h].字)}) > 1 and ' ' not in 後[h].字.split(' of ')[-1]:
            continue
        空句 = 空句.replace(_複名(後[h].字), _複名(前[g].字), 1)
    for h, x in 後.items():
        if h not in 前 and ' ' in x.字 and (新 := _脫掉(x.字, 前, 前帳.事實)):
            空句 = 空句.replace(_複名(x.字), _複名(新), 1)
    return 空句

def _整數(x) -> bool:
    return str(x).isdigit()

def _是那群的(看, 種: str, 群: str) -> bool:
    from 大類小類 import 是一種
    頭, 大 = (詞形.單(種.lower().split()[-1]), 詞形.單(看.叫(群).lower().split()[-1]))
    return ' ' in 種 and 頭 in (大, 'one') or (頭 != 大 and (是一種(頭, 大) or 大 in 查.用處的字('沒說裡面是什麼')))

def _其餘那種(看, 人: str, 物: str) -> str:
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    群們 = [g for g in 表 if g[0] == '量' and _整數(g[5]) and (g[3] == 人 or 人 == '那裡') and (g[4] in 看.提過) and _是那群的(看, 看.叫(物), g[4])]
    if len(群們) != 1:
        return ''
    群 = 群們[0]
    份們 = [g for g in 表 if g[0] == '份' and g[3] == 群[3] and (g[4] == 群[4]) and _是那群的(看, str(g[5]).strip('"'), 群[4])]
    if not 份們 or not all((_整數(g[6]) for g in 份們)) or any((g[0] in ('移轉', '取分') for g in 表)) or (sum((int(g[6]) for g in 份們)) >= int(群[5])):
        return ''
    if any((詞形.單(str(g[5]).strip('"').lower()) == 詞形.單(看.叫(物).lower()) for g in 份們)):
        return ''
    看.當作.append((f'{看.叫(物)} 就是其餘的 {看.叫(群[4])}', '沒說還有別的種類，當作沒有'))
    return f'{群[3]}.{群[4]}@t{看.現} - ' + ' - '.join((str(g[6]) for g in 份們))

def _吃的(名: str) -> bool:
    from 大類小類 import 是一種
    return 是一種(詞形.單(名.lower().split()[-1]), 'food')

def 每樣都算(看, 人: str, 物: str, 格們: list) -> str:
    if 物 not in 看.提過:
        return ''
    頭, 裡 = _拆名(看.叫(物).lower())
    問的 = 詞形.單(裡[-1]) if 裡 and 詞形.單(頭) in 查.用處的字('隨便哪一樣') else 詞形.單(看.叫(物).lower())
    種 = next((k for k in ('隨便哪一樣', '用具的總稱', '點心的總稱') if 問的 in 查.用處的字(k)), '')
    if not 種:
        return ''
    有 = list(dict.fromkeys((o for p, o in 格們 if p == 人 and o in 看.提過)))
    if 種 != '隨便哪一樣' and len(有) > 1 and (不算 := [o for o in 有 if _吃的(看.叫(o)) != (種 == '點心的總稱') or (看.提過[o].類 in ('動物', '植物') and (not 多義的.有過(看.叫(o).split()[-1], '東西')))]):
        if len(不算) < len(有):
            from 事實種類 import 分不清
            raise 分不清(f'{看.叫(不算[0])} 算不算 {看.叫(物)}，說不準')
        return ''
    if 物 in 有 or len(有) < 2 or any((看.提過[o].類 in ('錢', '時間', '度量', '單位', '人') for o in 有)):
        return ''

    def 一樣(o):
        筆 = [f for f in 看.事們 if f[0] in ('量', '移轉', '取分', '變倍') and 人 in f[3:5] and (o in f[4:6])]
        return ' + '.join((f'({f[6]})' for f in 筆)) if 筆 and all((f[0] == '移轉' and f[3] == '外' and (f[4] == 人) for f in 筆)) else f'{人}.{o}@t{看.現}'
    return ' + '.join(map(一樣, 有))

def _幾樣合起來(看, 人: str, 物: str, 格們: list) -> str:
    from 大類小類 import 是一種
    頭, 裡 = _拆名(看.叫(物))
    if not 裡:
        return ''
    大 = 詞形.單(裡[-1])
    同單位 = {o for _, o in 格們 if o in 看.提過 and 詞形.單(_拆名(看.叫(o))[0]) == 詞形.單(頭) and _拆名(看.叫(o))[1]}
    合 = {o for o in 同單位 if 詞形.單(_拆名(看.叫(o))[1][-1]) == 大 and len(_拆名(看.叫(o))[1]) > len(裡) or (len(裡) == 1 and 詞形.單(_拆名(看.叫(o))[1][-1]) != 大 and 是一種(詞形.單(_拆名(看.叫(o))[1][-1]), 大))}
    處們 = [p for p in dict.fromkeys((p for p, _ in 格們)) if 人 in (p, '那裡') and p in 看.提過 and (看.提過[p].類 not in ('人', '一群人') or (p == 人 and all((詞形.單(_拆名(看.叫(o))[1][-1]) != 大 for o in 合)))) and (合 <= {o for q, o in 格們 if q == p})]
    if len(合) < 2 or 合 != 同單位 or len(處們) != 1:
        return ''
    裡面的 = [f for f in 看.事們 if f[0] in ('量', '移轉') and 處們[0] in f[3:5] and {*合} & {*map(str, f[4:6])}]
    if all((f[0] == '移轉' and f[4] == 處們[0] and str(f[6]).replace('/', '').isdigit() for f in 裡面的)):
        return ' + '.join((str(f[6]) for f in 裡面的))
    return ' + '.join((f'{處們[0]}.{o}@t{看.現}' for o in sorted(合)))
_兩個裡的 = __import__('re').compile('^(?P<前>(?:The|the) (?P<哪>[a-z]+er)) of (?:the )?(?P<二>two) (?P<物>[a-z]+)(?P<後> .+)$')

def 兩個裡比較的(句: str) -> list:
    import 拆兩句
    if not (m := _兩個裡的.match(句)) or 詞形.單(m['物']) == m['物']:
        return []
    (段, _), = 拆兩句.寫(句, [m.span('前'), f" {詞形.單(m['物'])}", m.span('後')])
    return [(段, [('塊數', '2', m.start('二'))])]
_又一份 = __import__('re').compile('^Another (?P<後>[a-z]+ of (?:the|it|its|his|her|their)\\b.*)$')

def 又用掉一份(句: str) -> list:
    import 拆兩句
    import 數詞
    m = _又一份.match(句)
    return 拆兩句.寫(句, ['One ', m.span('後')]) if m and m['後'].split()[0] in 數詞.分母值 else []

def _那種箱子裡的(看, 箱: str, 物: str) -> str:
    率們 = [f for f in 看.事們 if f[0] == '率' and len(f) > 8 and (f[5] == 物) and f[8]]
    多少 = lambda g: str(g[5] if g[0] == '量' else g[6])
    動們 = [g for g in 看.事們 if g[0] in ('量', '移轉') and len(g) > (5 if g[0] == '量' else 6) and (物 == (g[4] if g[0] == '量' else g[5]))]
    乘的 = {str(f[3]): f[7] for f in 率們}
    if '第一次' in 看.問法 or not any((f[7] == 箱 for f in 率們)) or any((多少(g) not in {*乘的, '0'} for g in 動們)) or any((g[0] in ('取分', '變倍') and 物 in g[3:6] for g in 看.事們)):
        return ''
    if not any((x.號 == 箱 and x.多 for x in 看.帳.提到們[0][1])) and any((f[7] == 箱 and str(f[4]) != '1' for f in 率們)):
        return ''
    句們 = [str(f[8]).split('.')[0] for f in 率們 if f[7] == 箱]
    if len(句們) != len(set(句們)):
        return ''
    我的 = [g for g in 動們 if 乘的.get(多少(g)) == 箱]
    是人 = lambda h: h in 看.提過 and 看.提過[h].類 == '人'
    人拿走 = lambda g: 是人(g[4]) and g[3] != '外' and (not 是人(g[3]))
    if any((g[0] == '移轉' and (g[3] == '外') == (g[4] == '外') and (not 人拿走(g)) for g in 我的)):
        return ''
    return ''.join((f" {('-' if g[0] == '移轉' and g[3] != '外' else '+')} ({多少(g)})" for g in 我的)).removeprefix(' + ')

def 湊出(看, 人: str, 物: str, 格們: list) -> str:
    if 物 not in 看.提過:
        return ''
    return _幾樣合起來(看, 人, 物, 格們) or _那種箱子裡的(看, 人, 物) or _其餘那種(看, 人, 物)

def 兩個都參加沒說(問底: list, 前底們: list) -> str:
    詞 = {d['號']: d for d in 語.取欄(問底, '詞')}
    問人 = any((n['值'] == 'x' and 詞.get(n['跟'], {}).get('型別') in ('人', '一群人') and (詞[n['跟']]['原形'] not in 查.用處的字('就是那一隊的人')) for n in 語.取欄(問底, '數')))
    團 = next((詞[n['跟']]['原形'] for n in 語.取欄(問底, '數') if n['值'] == 'both' and n['跟'] in 詞 and (詞[n['跟']]['原形'] in 查.用處的字('可以同時參加的'))), '')
    說過重疊 = any(({d.get('原字', '').lower(), d.get('原形', '')} & 查.用處的字('說了有沒有重疊') for 底 in 前底們 for 欄 in ('數', '字', '詞', '動') for d in 語.取欄(底, 欄)))
    return 團 if 問人 and (not 說過重疊) else ''
