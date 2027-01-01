# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語

def _讀(句: str) -> dict:
    from 接基本行 import 基本行
    底 = list(基本行(句))
    return {k: 語.取欄(底, k) for k in ('詞', '動', '角', '數', '修', '提到', '用處', '字', '代', '類')}

def _問的(問: dict, 問句: str) -> tuple:
    from 基本.查 import 動作是, 用處的字
    詞 = {d['號']: d for d in 問['詞']}
    物 = next((詞[n['跟']] for n in 問['數'] if n['值'] == 'x' and n['跟'] in 詞), None)
    字們 = {*re.findall('[a-z]+', 問句.lower())}
    全 = bool(字們 & {*用處的字('合起來'), *用處的字('收場時還在的'), 'now', 'all', 'total', 'altogether', 'left'}) or (bool(問['動']) and all((d['原形'] in ('have', 'be', 'do', 'remain', 'hold', 'contain') for d in 問['動'])))
    錢 = 'how much' in 問句.lower() and (物 is None or 物['型別'] in ('錢', '不明')) or (物 is not None and 物['型別'] == '錢') or any((d['原形'] in 動作是('付錢') for d in 問['動']))
    return (物['原形'] if 物 is not None else '', 錢, 全)

def _沒寫數的那群(料: dict, 物: str) -> dict:
    from 基本.查 import 用處的字
    不清 = {*用處的字('沒說幾個'), *用處的字('又一份'), 'more'}
    有數 = {n['跟'] for n in 料['數'] if n['原字'].lower() not in 不清}
    又來的 = {r['號'] for r in 料['修'] if r['修'].lower() in {*用處的字('又一份'), 'more'}}
    說過 = {r['號'] for r in 料['提到'] if r['怎麼'] not in ('新的', '沒說', '另外')} - 又來的
    說過 |= {d['號'] for d in 料['詞'] for u in 料['用處'] if u['哪種'] == '其餘' and u['位'] and (0 < int(d['位']) - int(u['位']) <= len(u['原字']) + 1)} if 有數 else set()
    比 = {r['號'] for r in 料['角'] if r['角色'] == '比'} | {r['誰'] for r in 料['角'] if r['角色'] == '比'}
    比的動 = {r['號'] for r in 料['角'] if r['角色'] == '比'}
    比 |= {r['誰'] for r in 料['角'] if r['角色'] == '受' and r['號'] in 比的動}
    return next((d for d in 料['詞'] if d['原形'] == 物 and d['單複'] == '多' and (d['號'] not in 有數 | 說過 | 比)), {})

def _又來的(料: dict, 那群: dict) -> bool:
    from 基本.查 import 用處的字
    return any((r['號'] == 那群['號'] and r['修'].lower() in {*用處的字('又一份'), 'more'} for r in 料['修']))

def _動到(料: dict, 那群: dict) -> bool:
    import 移轉字
    from 基本.查 import 動作類
    動 = {d['號']: d for d in 料['動'] if d['情形'] == '發生'}
    for d in 動.values():
        在場 = [r for r in 料['角'] if r['號'] == d['號'] and r['誰'] == 那群['號'] and (r['角色'] in ('主', '受', '處'))]
        if 在場 and all((r['角色'] == '處' and (not _又來的(料, 那群)) for r in 在場)):
            continue
        if 在場 and (移轉字.得失(d['原形']) or 動作類(d['原形']) in ('拿到', '交出去', '用掉', '做出來') or (在場[0]['角色'] == '主' and 動作類(d['原形']) == '移動')):
            return True
    return False

def 別人的事(句: str, 問句的底: list, 描述: list=()) -> bool:
    問 = {k: 語.取欄(問句的底, k) for k in ('詞', '角')}
    料 = _讀(句)
    if not _別人的事(料, 問):
        return False
    人 = lambda 份: {d['原字'] for d in 份['詞'] if d['型別'] == '人' and d['原字'][:1].isupper()}
    前 = [*描述][:[*描述].index(句)] if 句 in 描述 else [*描述]
    return not any((人(x) & 人(料) and 人(x) & 人(問) for x in map(_讀, 前)))

def _別人的事(料: dict, 問: dict) -> bool:
    名 = lambda 份: {d['號']: d['原字'] for d in 份['詞'] if d['型別'] == '人' and d['原字'][:1].isupper()}
    問誰, 這裡 = ({*名(問).values()}, 名(料))
    主 = {這裡[r['誰']] for r in 料['角'] if r['角色'] == '主' and r['誰'] in 這裡}
    碰到 = any((r['角色'] in ('從', '到', '為', '受') and (r['誰'].startswith('代') or 這裡.get(r['誰']) in 問誰) for r in 料['角']))
    return bool(問誰 and 主) and (not 主 & 問誰) and (not 碰到)

def _自己人換手(料: dict, 問: dict, 前們: list, 物: str) -> bool:
    名 = lambda 份: {d['號']: d['原字'] for d in 份['詞'] if d['型別'] == '人' and d['原字'][:1].isupper()}
    這裡, 問誰 = (名(料), {*名(問).values()})
    兩人 = {這裡[r['誰']] for r in 料['角'] if r['角色'] in ('主', '從', '到', '受', '為') and r['誰'] in 這裡}
    那 = {d['號'] for d in 料['詞'] if d['原形'] == 物}
    有的 = {c['號'] for c in 料['類'] if c['類'] == '有'}
    if len(兩人) != 2 or sum((d['情形'] == '發生' and d['號'] not in 有的 and any((r['號'] == d['號'] and r['角色'] == '受' and (r['誰'] in 那) for r in 料['角'])) for d in 料['動'])) != 1 or (not {r['角色'] for r in 料['角']} & {'從', '到'}):
        return False
    說過 = {人 for 前 in 前們 if any((n['值'][:1].isdigit() and any((d['號'] == n['跟'] and d['原形'] == 物 for d in 前['詞'])) for n in 前['數'])) for 人 in 名(前).values()}
    數過 = {n['跟'] for n in 料['數'] if n['值'][:1].isdigit() and n['跟'] in 那}
    說過 |= {這裡[r['誰']] for r in 料['角'] if r['號'] in 有的 and r['角色'] == '主' and (r['誰'] in 這裡) and any((x['號'] == r['號'] and x['角色'] == '受' and (x['誰'] in 數過) for x in 料['角']))}
    都這樣叫 = {r['修'].lower() for 前 in [*前們, 料] for r in 前['修'] if r['號'] in {d['號'] for d in 前['詞'] if d['原形'] == 物}}
    主們 = {r['誰'] for r in 問['角'] if r['角色'] == '主'}
    代 = {d['號']: d['線索'] for d in 問['代']}
    大家 = any((代.get(x) == '多' for x in 主們)) or any((r['角色'] == '共' for r in 問['角'])) or any((u['哪種'] == '合起來' for u in 問['用處'])) or (len(問誰) == 2 and any((u['原字'].lower() == 'total' for u in 問['用處'])))
    if any((代.get(x, '多') != '多' for x in 主們)) or any((r['號'] in {d['號'] for d in 問['詞'] if d['原形'] == 物} and r['修'].lower() != 'total' and (r['修'].lower() not in 都這樣叫 or not all((any((y['修'].lower() == r['修'].lower() for y in 前['修'])) for 前 in 前們 if any((d['原形'] == 物 for d in 前['詞']))))) for r in 問['修'])):
        return False
    return 兩人 <= 說過 and 大家 and (not 問誰 or 兩人 <= 問誰)

def 在自己人中間(描述們: list, 問句: str, 句: str) -> bool:
    if 句 not in 描述們:
        return False
    問 = _讀(問句)
    物 = _問的(問, 問句)[0]
    return bool(物) and _自己人換手(_讀(句), 問, [_讀(x) for x in 描述們[:描述們.index(句)]], 物)

def _費用(描述們: list, 料們: list) -> tuple:
    是費 = lambda d: d['型別'] in ('不明', '東西', '錢') and d['單複'] != '多' and {'charge', 'levy', 'fixed_charge'} & {*d['屬於'].split()} and (d['原形'] not in ('charge', 'price', 'cost'))
    加上的 = lambda 句, 料, d: any((x['型別'] == '錢' for x in 料['詞'])) and d['單複'] != '多' and re.search('(?i)\\bplus (?:an?|the)(?: [a-z]+)?$', 句[:int(d['位'])].rstrip())
    費 = {}
    for 句, 料 in zip(描述們, 料們):
        for d in 料['詞']:
            if 是費(d) or 加上的(句, 料, d):
                費.setdefault(d['原形'], []).append((句, d, 料))
    for 名, 們 in 費.items():
        寫了 = False
        for 句, d, 料 in 們:
            起, 迄 = (int(d['位']), int(d['位']) + len(d['原字']))
            前, 後 = (re.split('[,;]|\\b(?:and|plus|but)\\b', 句[:起])[-1], re.split('[,;]|\\band\\b', 句[迄:])[0])
            名字 = {r['修'].lower() for r in 料['修'] if r['號'] == d['號']}
            寫了 |= any(({x['原形'].lower() for x in 別['詞']} & 名字 and any((n['原字'][:1] == '$' or any((x['號'] == n['跟'] and x['型別'] == '錢' for x in 別['詞'])) for n in 別['數'])) for 別 in 料們 if 別 is not 料))
            寫了 |= any((n['原字'].lower() not in ('a', 'an', 'the', 'one') and (起 - len(前) <= int(n['位']) < 起 or 迄 <= int(n['位']) < 迄 + len(後)) for n in 料['數'] if n['位']))
            寫了 |= bool(re.search('\\d|\\bno\\b|\\bfree\\b|\\binclud|\\bwithout\\b', 前 + ' ' + 後))
        if not 寫了:
            return (們[0][0], f'{名} 多少，題目沒說')
    from . import 收費
    if 收費.費沒說多少(' '.join(描述們)):
        return (next((x for x in 描述們 if 收費.費沒說多少(x)), 描述們[0]), 'fee 多少，題目沒說')
    return ('', '')

def _其餘幾個(描述們: list, 料們: list) -> tuple:
    from 基本.查 import 用處的字
    for 句, 料 in zip(描述們, 料們):
        有位 = [u for u in 料['用處'] if u['位']]
        群 = {d['原形'] for u in 有位 if u['哪種'] == '其餘' for d in 料['詞'] if d['位'] and int(d['位']) == int(u['位']) + len(u['原字']) + 1 and (d['單複'] == '多')}
        if 群 and any((u['哪種'] == '每一個' and 0 <= int(o['位']) - int(u['位']) - len(u['原字']) <= len(' of the ') for u in 有位 for o in 有位 if o['哪種'] == '其餘')) and (not any((n['值'].isdigit() and n['跟'] == d['號'] and (d['單複'] == '多') for x in 料們 for d in x['詞'] if d['原形'] in 群 for n in x['數']))):
            return (句, '其餘的有幾個，題目沒說')
    些 = None
    for 句, 料 in zip(描述們, 料們):
        其餘 = [n for n in 料['用處'] if n['哪種'] == '其餘']
        if 些 and 其餘:
            有數 = [n for n in 料['數'] if n['值'].isdigit() and abs(int(n['位']) - int(其餘[0]['位'])) < 12]
            if not 有數:
                return (些, '是這樣的有幾個，題目沒說，其餘的也就不知道幾個')
        if any((n['原字'].lower() in 用處的字('沒說幾個') for n in 料['數'])) and any((r['角色'] == '樣' for r in 料['角'])):
            些 = 句
    return ('', '')

def _各不一樣(描述們: list, 料們: list, 物: str) -> tuple:
    for 句, 料 in zip(描述們, 料們):
        不同 = [int(d['位']) for d in 料['字'] if d['原形'] == 'different']
        if not any((n['原字'].lower() in ('number', 'amount') and int(n['位']) - 10 == 位 for n in 料['數'] for 位 in 不同)) or not any((u['哪種'] == '每一個' for u in 料['用處'])):
            continue
        群 = {d['原形'] for d in 料['詞'] if d['原形'] != 物}
        幾個 = [int(n['值']) for x in 料們 for n in x['數'] if n['值'].isdigit() for d in x['詞'] if d['號'] == n['跟'] and d['原形'] in 群]
        說了 = sum((1 for x in 料們 for n in x['數'] if n['值'][:1].isdigit() for d in x['詞'] if d['號'] == n['跟'] and d['原形'] == 物))
        if 說了 < max(幾個, default=說了 + 1):
            return (句, '每一個都不一樣多，沒有全部說')
    return ('', '')

def _換了幾個人(描述們: list, 料們: list, 問: dict) -> tuple:
    幾 = lambda 料, 號: next((int(n['值']) for n in 料['數'] if n['跟'] == 號 and n['怎麼跟'] == '幾個' and n['值'].isdigit()), None)

    def 誰做(料) -> tuple:
        詞 = {d['號']: d for d in 料['詞']}
        動 = [d for d in 料['動'] if d['原形'] not in ('do', 'be', 'have')]
        主 = [詞[r['誰']] for r in 料['角'] if 動 and r['號'] == 動[0]['號'] and (r['角色'] == '主') and (r['誰'] in 詞)]
        受 = [詞[r['誰']]['原形'] for r in 料['角'] if 動 and r['號'] == 動[0]['號'] and (r['角色'] == '受') and (r['誰'] in 詞)]
        return (動[0]['原形'], 主[0], 受[0]) if len(動) == len(主) == len(受) == 1 and 主[0]['型別'] in ('人', '動物') else ()
    if not (q := 誰做(問)) or (n := 幾(問, q[1]['號'])) is None or any((d['型別'] == '時間' for 料 in [*料們, 問] for d in 料['詞'])) or any((u['哪種'] == '每一個' for 料 in [*料們, 問] for u in 料['用處'])):
        return ('', '')
    說 = [(句, 幾(料, d['號'])) for 句, 料 in zip(描述們, 料們) for d in 料['詞'] if d['原形'] == q[1]['原形']]
    一樣 = [句 for 句, 料 in zip(描述們, 料們) if (x := 誰做(料)) and (x[0], x[1]['原形'], x[2]) == (q[0], q[1]['原形'], q[2])]
    if len(說) == len(一樣) == 1 and 說[0][1] not in (None, 1, n):
        return (說[0][0], f"說的是 {說[0][1]} 個 {q[1]['原字']}，{n} 個的沒說")
    return ('', '')

def _變了多大沒說(描述們: list, 問: dict, 問句: str) -> str:
    import 尺寸句
    import 數詞
    from 事實_尺寸 import 會改大小
    from 基本.查 import 用處的字, 變哪邊
    from . import 接和剪
    from .只算幾邊 import 是長度
    字們 = lambda x: {*re.findall('[a-z]+', x.lower())}
    比大小 = {*尺寸句.說尺寸的字('比大小')}
    if len(描述們) < 2 or 字們(問句) & {*用處的字('一開始'), 'first', 'before', 'original', 'than'} or (not any((字們(x) & 比大小 or any((變哪邊(w) for w in 字們(x))) for x in 描述們[1:]))):
        return ''
    幾 = {n['跟'] for n in 問['數'] if n['值'] == 'x'}
    問的 = {d['原形'] for d in 問['詞'] if d['型別'] not in ('人', '度量') and d['號'] not in 幾}
    量過, 變句, 剛 = (False, '', False)
    for 句 in 描述們:
        料 = _讀(句)
        有數 = any((n['原字'].lower() not in 數詞.冠 for n in 料['數'])) or bool(字們(句) & {*數詞.倍數詞})
        提到 = bool({d['原形'] for d in 料['詞']} & 問的)
        說它 = 提到 or (剛 and bool(字們(句) & {'it', 'its'}))
        if 有數:
            量過, 變句 = (量過 or (說它 and any((d['型別'] == '度量' and 是長度(d['原形']) for d in 料['詞']))), '')
        elif 量過 and 說它:
            動們 = [d for d in 料['動'] if (d['情形'] == '發生' or (d['原形'] == 'make' and d['情形'] == '不知道' and (' to make ' in 句))) and (not 接和剪.是在剪(d['原形']))]
            修詞 = {r['修'].lower() for r in 料['修'] if any((d['號'] == r['號'] for d in 料['詞']))}
            成 = any((d['原形'] in ('make', 'become', 'get', 'turn', 'grow') or (d['原形'] == 'be' and 字們(句) & {'now', 'after'} and ('than' not in 字們(句))) for d in 動們)) and any((x['原字'].lower() in 比大小 - 修詞 for x in 料['字']))
            if 成 or any((變哪邊(d['原形']) and 會改大小(d['原形']) and (d['原形'] not in ('double', 'triple', 'halve')) for d in 動們)):
                變句 = 句
        剛 = 說它
    return 變句

def 哪一句(描述們: list, 問句: str) -> tuple:
    import 接基本行
    if 接基本行.中文題(問句) or not 描述們:
        return ('', '')
    問 = _讀(問句)
    料們 = [_讀(s) for s in 描述們]
    if (出 := _換了幾個人(描述們, 料們, 問))[0]:
        return 出
    if (句 := _變了多大沒說(描述們, 問, 問句)):
        return (句, '變了多少，題目沒說')
    物, 錢, 全 = _問的(問, 問句)
    if not 全 and (not 錢):
        return ('', '')
    if not 錢 and (句 := __import__('剪成段').沒說剪多長(描述們, 問句)):
        return (句, '剪掉多長，題目沒說')
    if 錢 and (not re.search('(?i)\\b(?:before|without|excluding|not including)\\b', 問句)):
        if (出 := _費用(描述們, 料們))[0]:
            return 出
        只問東西 = any((r['角色'] == '主' and any((d['號'] == r['誰'] and d['型別'] in ('東西', '物品', '食物', '未分類', '不明') for d in 問['詞'])) for r in 問['角']))
        from . import 收費
        if not 只問東西 and 收費.運費沒說多少(' '.join(描述們)):
            return (next((x for x in 描述們 if 收費.運費沒說多少(x)), 描述們[0]), '運費多少，題目沒說')
    if 全 and 物 and ((出 := _其餘幾個(描述們, 料們))[0] or (出 := _各不一樣(描述們, 料們, 物))[0]):
        return 出
    有數 = [any((n['值'][:1].isdigit() and n['跟'] == d['號'] for d in x['詞'] if d['原形'] == 物 for n in x['數'])) for x in 料們]
    後來比 = [any((r['角色'] == '比' for x in 料們[k + 1:] for r in x['角'])) for k in range(len(料們))]
    for k, (句, 料) in enumerate(zip(描述們, 料們)):
        說過幾個 = any(有數[:k]) and (not any(有數[k + 1:])) or (有數[k] and any((_又來的(料, d) for d in 料['詞'] if d['原形'] == 物)))
        if 錢:
            不知 = {r['修'] for r in 料['修']} & {'unknown', 'unspecified', 'undisclosed'}
            if 不知 and any((d['情形'] == '發生' for d in 料['動'])):
                return (句, '多少，題目明說不知道')
        elif 物 and 全 and 說過幾個 and (not 後來比[k]) and (那 := _沒寫數的那群(料, 物)) and _動到(料, 那) and (not _別人的事(料, 問)) and (not _自己人換手(料, 問, 料們[:k], 物)):
            return (句, f"{那['原字']} 動了幾個，題目沒說")
    return ('', '')
