# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 大類小類
import 是誰的
import 詞形
import 螺旋語 as 語
from 事實種類 import 分不清, 性質, 拿, 攤
_不合 = ('錢', '時間', '單位', '地方')
_數得清 = ('量', '移轉')

def _數過(f: list) -> str:
    if f[0] == '量' or (f[0] == '移轉' and f[3] == '外'):
        物, 值 = (f[4], f[5]) if f[0] == '量' else (f[5], f[6])
        return 物 if str(值).replace('/', '').isdigit() else ''
    return ''

def _裝著(字: str) -> str:
    return 字.lower().partition(' of ')[2]
我 = '大類合起來'

@lru_cache(None)
def _有一個意思是(小: str, 大: str) -> bool:
    from 詞網帳 import wn
    上 = {x.name() for x in wn.synsets(大.split()[-1], 'n')[:1]}
    return bool(上) and any((上 & {y.name() for y in x.closure(lambda z: z.hypernyms())} for x in wn.synsets(小.split()[-1], 'n')))

def _小類們(大: str, 數的: list, 提過: dict) -> list:
    們 = [o for o in 數的 if 提過[o].類 not in _不合 and (是誰的.算在裡面(o, 大, 提過) or 是誰的.小類(提過[o].字, 提過[大].字))]
    if 們:
        們 += [o for o in 數的 if o not in 們 and 提過[o].類 not in _不合 and _有一個意思是(提過[o].字, 提過[大].字)]
    if any((o not in 們 and 是誰的.說不準在不在裡面(o, 大, 提過) for o in 數的)):
        return []
    if any((a != b and (是誰的.算在裡面(a, b, 提過) or 是誰的.小類(提過[a].字, 提過[b].字)) for a in 們 for b in 們)):
        return []
    return 們

def _併(事們: list, 小們: list, 大: str, 填: dict):
    有 = {}
    for f in 事們:
        if f[0] == '量' and f[4] in 小們:
            if 性質(f):
                return None
            有.setdefault(填.get(f[3], f[3]), []).append(f)
    和, 掉 = ({}, set())
    for 們 in 有.values():
        if len({f[2] for f in 們}) > 1 or (len(們) > 1 and (not all((str(f[5]).isdigit() for f in 們)))):
            return None
        和[們[0][1]] = str(sum((int(f[5]) for f in 們))) if len(們) > 1 else str(們[0][5])
        掉 |= {f[1] for f in 們[1:]}
    return (和, 掉)

def _裝別的(大: str, 小們: list, 題身: list, 帳) -> str:
    叫 = lambda o: 帳.提過[o].字.lower()
    裝們 = {帳.填.get(f[5], f[5]) for f in 題身 if f[0] == '率' and 帳.填.get(f[4], f[4]) == 大} | {帳.填.get(f[4], f[4]) for f in 題身 if f[0] == '量' and f[3] == 大}
    裝們 &= {*帳.提過}
    if not 叫(大).isascii():
        return ''
    裝們 = {o for o in 裝們 if 帳.提過[o].類 not in ('錢', '單位') and 叫(o) not in ('piece', 'pieces', 'item', 'items', 'one', 'ones')}
    for o in 小們 if len(裝們) == 1 else ():
        東西, (裝,) = (_裝著(叫(o)), 裝們)
        if 帳.提過[裝].類 == '人' and {*__import__('文法部件').型別(詞形.幹(東西.split()[-1]) or 東西.split()[-1])} & {'人', '一群人'} if 東西 else False:
            continue
        if 東西 and any((大類小類.屬於(子, 母) for 子, 母 in ((叫(裝).split()[-1], 詞形.幹(東西.split()[-1]) or 東西.split()[-1]), (東西.split()[-1], 詞形.幹(叫(裝).split()[-1]) or 叫(裝).split()[-1])))):
            continue
        if 東西 and (not {詞形.幹(w) or w for w in 東西.split()} & {詞形.幹(w) or w for w in 叫(裝).split()}) and (not 是誰的.小類(東西, 叫(裝))) and (not 是誰的.小類(叫(裝), 東西)):
            return f'{叫(大)} 裝的是 {叫(裝)}，{叫(o)} 沒說'
    return ''

def _另外裝好的(小: str, 大: str, 題身: list, 帳) -> bool:
    import 幾個配幾個
    盒們 = {f[4]: f[1].split('.')[0] for f in 題身 if f[0] == '率' and f[5] == 大 and str(f[6]).isdigit()}
    有盒 = {f[4]: f[1].split('.')[0] for f in 題身 if f[0] == '量' and f[4] in 盒們 and str(f[5]).isdigit()}
    return bool(有盒) and (帳.提過[小].字.lower().split()[0] in 幾個配幾個.字表()['只說是另外的'] or any((盒們[o] == 句 for o, 句 in 有盒.items())))

def 記(行們: list, 問行們: list) -> tuple:
    if any((str(x).startswith('(份 ') for x in 行們)):
        return (行們, 問行們)
    if any(('(文 乙物@' in str(x) and '"other ' in str(x) for x in 行們)):
        return (行們, 問行們)
    from 看表 import 拆, 指揮帳
    帳 = 指揮帳([*行們, *問行們])
    題身 = 指揮帳(行們).事實
    題身 = [f for f in 題身 if not 拿(f[0]).不進帳 or f[0] == '率']
    問的 = {x for f in 指揮帳(問行們).事實 for x in 攤(f[3:]) if x in 帳.提過}
    數的 = list(dict.fromkeys((o for f in 題身 if (o := _數過(f)) in 帳.提過)))
    本來有 = {f[4] for f in 題身 if f[0] == '量' and _數過(f)}
    來的 = {o for o in 數的 if o not in 本來有 and 帳.提過[o].類 == '人' and all((any((g[0] == '量' and 帳.填.get(g[3], g[3]) == 帳.填.get(f[4], f[4]) for g in 題身)) for f in 題身 if f[0] == '移轉' and _數過(f) == o))}
    說到 = list(dict.fromkeys((x for f in 題身 if f[0] != '做' for x in 攤(f[3:]) if x in 帳.提過 and (x not in 數的 or x in 來的))))
    出 = (行們, 問行們)
    for 大 in 說到:
        if 帳.提過[大].類 in _不合 or any((f[0] == '份' and 大 in f for f in 題身)):
            continue
        try:
            小們 = _小類們(大, [o for o in 數的 if o != 大], 帳.提過)
        except 分不清:
            continue
        if not 小們 and 大 not in 數的 and (len((裝的 := {f[5] for f in 題身 if f[0] == '率' and f[5] in 帳.提過 and (f[5] != 大) and (帳.提過[f[5]].類 not in _不合) and 帳.提過[f[5]].字.lower().endswith(' ' + 帳.提過[大].字.lower())})) == 1) and (not any((大 in f[4:6] for f in 題身 if f[0] == '率'))):
            小, = 裝的
            名 = lambda x: re.sub(f'(?<![\\w]){re.escape(小)}(?![\\w])', 大, x) if x.startswith('(') and (not x.startswith('(源 ')) else x
            return ([*map(名, 行們), 語.行('集', 大, '前面只說過這一種', 帳.提過[大].字, 小, '空')], [*map(名, 問行們)])
        if any((f[0] == '量' and 帳.填.get(f[3], f[3]) == 大 and (f[4] in 小們) for f in 題身)):
            continue
        if (說 := _裝別的(大, 小們, 題身, 帳)):
            return ([*行們, 語.行('不懂', 我, 說, '')], 問行們)
        同樣 = len(小們) == 1 and 大 not in 數的 and 帳.提過[小們[0]].字.lower().endswith(' ' + 帳.提過[大].字.lower())
        有的人 = {帳.填.get(f[3], f[3]) for f in 題身 if f[0] == '量' and f[4] in 小們}
        同樣 = 同樣 and (not any((f[0] == '移轉' and f[5] == 大 and (帳.填.get(f[4], f[4]) in 有的人) for f in 題身)))
        if not 小們 or (問的 & {*小們} and (not 同樣)) or any(({*小們} & {*攤(f[3:])} and f[0] not in (*_數得清, '做') for f in 題身)):
            continue
        if 同樣 and 問的 & {*小們} and _另外裝好的(小們[0], 大, 題身, 帳):
            continue
        裡 = {w for o in 小們 if (w := _裝著(帳.提過[o].字)) and ' of ' not in 帳.提過[大].字}
        if any((帳.提過[x].字.lower() in 裡 or 是誰的.小類(y, 帳.提過[x].字) for x in 問的 for y in 裡)) and (not any((f[0] == '率' and f[5] in 問的 for f in 題身))):
            continue
        併 = _併(題身, 小們, 大, 帳.填)
        if 併 is None:
            continue
        和, 掉 = 併

        def 換名(x):
            for o in 小們 if x.startswith('(') and (not x.startswith('(源 ')) else ():
                x = ' '.join((大 + w[len(o):] if w == o or w.startswith(o + ')') else w for w in x.split(' ')))
            return x

        def 改(x):
            if not x.startswith('(') or x.startswith('(源 '):
                return x
            f = 拆(x)
            if f[1] in 掉:
                return ''
            x = 換名(x)
            return x.replace(f' {大} {f[5]}', f' {大} {和[f[1]]}', 1) if f[1] in 和 else x
        總 = str(sum((int(v) for v in 和.values()))) if 和 and all((v.isdigit() for v in 和.values())) else '空'
        行們 = [*(y for x in 行們 if (y := 改(x))), 語.行('集', 大, '帳上只有小類，有一行說的是大類', 帳.提過[大].字, '、'.join(小們), 總)]
        出 = (行們, [*map(換名, 問行們)] if 同樣 else 問行們)
        return 出
    return 出

def _並排的(行們: list) -> list:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    數 = [d for d in 語.取欄(行們, '數') if d['原字'][:1].isdigit()]
    們 = [d['號們'].split('、') for d in 語.取欄(行們, '並列')]
    if len(們) != 1 or len(數) != len(們[0]) or (not all((h in 詞 for h in 們[0]))) or any((d['怎麼跟'] != '幾個' or not d['值'].isdigit() for d in 數)):
        return []
    跟 = {d['跟']: d for d in 數}
    return [(詞[h], 跟[h]) for h in 們[0]] if {*跟} == {*們[0]} else []

def _整群做事(行們: list) -> list:
    指前 = {d['號'] for d in 語.取欄(行們, '提到') if d['怎麼'] == '前面的'}
    主 = {d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '主' or d['依據'] == '被動的主詞'}
    有數 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] != 'all'} | {d['號'] for d in 語.取欄(行們, '修')}
    return [d for d in 語.取欄(行們, '詞') if d['單複'] == '多' and d['號'] in 指前 & 主 - 有數]

def _一起說的(行們: list, 們: list) -> str:
    主 = {d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '主' or d['依據'] == '被動的主詞'}
    if any((d['號'] in 主 and d['位'] == '0' and (d['原字'] == 'They') for d in 語.取欄(行們, '代'))):
        return 'They'
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    並 = [[詞[h] for h in d['號們'].split('、') if h in 詞] for d in 語.取欄(行們, '並列')]
    if len(並) == 1 and {d['號'] for d in 並[0]} <= 主 and (sorted((d['原形'] for d in 並[0])) == sorted((d['原形'] for d, _ in 們))) and (not {d['跟'] for d in 語.取欄(行們, '數')} & {d['號'] for d in 並[0]}):
        return ' and '.join((d['原字'] for d in 並[0]))
    return ''

def _都叫(們: list, 別句: list) -> str:
    from 大類小類 import 是一種
    from 基本 import 讀
    for 句 in reversed(別句):
        for d in 語.取欄(讀(句), '詞'):
            if d['單複'] == '多' and all((是一種(x['原形'], d['原形']) for x, _ in 們)):
                return d['原字'].lower()
    return {'人': 'people', '動物': 'animals'}.get(們[0][0]['型別'], '') if len({d['型別'] for d, _ in 們}) == 1 else ''

def _只數過一群人(句們: list, 主: dict) -> bool:
    from 基本 import 讀
    們 = [d for 句 in 句們 for 行 in [讀(句)] for d in 語.取欄(行, '詞') if d['型別'] == '人' and any((n['跟'] == d['號'] and n['怎麼跟'] == '幾個' and n['值'].isdigit() for n in 語.取欄(行, '數')))]
    return 主['型別'] == '人' and 主['單複'] == '多' and (len(們) == 1) and (們[0]['原形'] in ('person', 'people'))

def _全部就是那群(題: str) -> str:
    import 題文正規
    import 文法部件
    from 基本 import 讀
    句們 = 題文正規.切句(題)
    for i, 句 in enumerate(句們[1:-1], 1):
        頭 = next((x for x in ('All of the ', 'All the ') if 句.startswith(x)), '')
        行們 = 讀(句) if 頭 else []
        if any((d['原字'].lower() in ('but', 'except') for d in 語.取欄(行們, '字'))):
            continue
        if any((文法部件.自己走(d['原字'], [m['修'] for m in 語.取欄(行們, '修') if m['號'] == d['號']])[1] == '離開' for d in 語.取欄(行們, '動'))):
            continue
        走的 = {d['號'] for d in 語.取欄(行們, '類') if d['類'] in ('用錢換出去', '用錢換進來', '交出去', '用掉', '拿到', '移動')}
        if any((r['號'] in 走的 and r['角色'] == '受' and (r['寫的'] == '被動') for r in 語.取欄(行們, '角'))):
            continue
        有 = {d['號'] for d in 語.取欄(行們, '類') if d['類'] == '有'}
        if any((r['號'] in 有 and r['角色'] == '受' and any((n['跟'] == r['誰'] and n['值'][:1].isdigit() for n in 語.取欄(行們, '數'))) for r in 語.取欄(行們, '角'))):
            continue
        主 = [d for d in 語.取欄(行們, '詞') if int(d['位']) == len(頭)]
        if 主 and _只數過一群人(句們[:i], 主[0]) or (主 and any((d['原形'] == 主[0]['原形'] and any((n['跟'] == d['號'] and n['怎麼跟'] == '幾個' and n['值'].isdigit() for n in 語.取欄(行, '數'))) for x in 句們[:i] for 行 in [讀(x)] for d in 語.取欄(行, '詞')))):
            句們[i] = 'The ' + 句[len(頭):]
            return ' '.join(句們)
    return 題

def 照題(題: str) -> str:
    新 = _合成一群(題)
    return _全部就是那群(新) if 'All ' in 新 else 新

def _合成一群(題: str) -> str:
    import 接基本行
    import 題文正規
    from 大類小類 import 是一種
    from 基本 import 讀
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or 接基本行.中文題(題) or ' and ' not in 題:
        return 題
    for i, 句 in enumerate(句們[:-2]):
        們 = _並排的(讀(句))
        if not 們:
            continue
        起, 末 = (int(們[0][1]['位']), 們[-1][0])
        合 = lambda 叫: f"{句[:起]}{sum((int(n['值']) for _, n in 們))} {叫}{句[int(末['位']) + len(末['原字']):]}"
        下 = 句們[i + 1]
        if i + 2 < len(句們) and (字 := _一起說的(讀(下), 們)):
            換了 = [*句們[:i], 句, 下.replace(字, '', 1), *句們[i + 2:]]
            if not any((re.search(f"(?i)\\b(?:{re.escape(d['原字'])}|{re.escape(d['原形'])})\\b", 別) for d, _ in 們 for k, 別 in enumerate(換了) if k != i)) and (叫 := _都叫(們, 換了[i + 1:])):
                句們[i:i + 2] = [合(叫), 下 if 字 == 'They' else 下.replace(字, 叫, 1)]
                return ' '.join(句們)
        if any((re.search(f"(?i)\\b(?:{re.escape(d['原字'])}|{re.escape(d['原形'])})\\b", 別) for d, _ in 們 for k, 別 in enumerate(句們) if k != i)):
            continue
        for 後 in 句們[i + 1:-1]:
            大 = next((d for d in _整群做事(讀(後)) if all((是一種(x['原形'], d['原形']) for x, _ in 們))), None)
            if 大 and (not any((re.search(f"(?i)\\d (?:[a-z-]+ )?{re.escape(大['原字'])}\\b", x) for x in 句們[:-1]))):
                句們[i] = 合(大['原字'].lower())
                return ' '.join(句們)
    return 題
