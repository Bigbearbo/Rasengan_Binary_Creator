# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
_有 = ('有',)
換了 = '問的是換成另一種做法，這件不算'

class 換不了(Exception):
    pass

def _料(句: str):
    from .行成事實 import _料 as 料
    return 料(句)

def _那筆(料) -> list:
    return [(d['動'], d['值'], 料.詞.get(d['物'], {}).get('原形', '')) for d in 料.桌.取('進出') if d['情形'] in ('發生', '沒說')]

def _同一種(甲: str, 乙: str) -> bool:
    return 甲.split()[0] == 乙.split()[0]

def 一個都沒(料) -> bool:
    return any((d['值'] == 'any' for d in 語.取欄(料.行, '數'))) or any((d['原字'].lower() == 'any' for d in 語.取欄(料.行, '字')))

def 比真的(問句: str) -> tuple | None:
    import 共用線_價目 as 價
    料 = _料(問句)
    問的 = {d['跟'] for d in 語.取欄(料.行, '數') if d['值'] == 'x'}
    比 = [(m, 往) for m in 語.取欄(料.行, '修') if m['號'] in 問的 and (往 := 價._表['和差字']['向'].get(m['修'].lower()))]
    動 = sorted(料.動.values(), key=lambda d: int(d['位']))
    if len(比) != 1 or not 動 or 動[0]['情形'] != '不知道' or (料.類.get(動[0]['號']) not in _有) or any((d['情形'] != '發生' for d in 動[1:])):
        return None
    位 = int(比[0][0]['位'])
    return (當真(問句[:位] + 問句[位 + len(比[0][0]['修']):].lstrip()), 1 if 比[0][1] == 'more' else -1)

def 當真(問句: str) -> str:
    return 問句.replace(' would ', ' will ')

def 換掉那件(描述: list, 搬來: int) -> dict:
    出 = {}
    if not 搬來:
        return 出
    for i in range(len(描述) - 搬來, len(描述)):
        料 = _料(描述[i])
        if (沒 := ([v['原形'] for v in 料.動.values() if v['情形'] == '沒做'] if 一個都沒(料) else [])):
            中 = [k for k, s in enumerate(描述[:len(描述) - 搬來]) if any((_同一種(a, 沒[0]) for a, _, _ in _那筆(_料(s))))]
            if len(沒) != 1 or not 中 or any((len(_那筆(_料(描述[k]))) != 1 for k in 中)):
                raise 換不了('說一個都沒做的是哪一件，前面沒說')
            出.update(dict.fromkeys([*中, i], 換了))
            continue
        寫明 = bool(re.search('(?i)\\b(?:instead|rather than)\\b', 描述[i]))
        if not 寫明 and (not any((v['時態'] == '更早' and v['情形'] in ('發生', '沒說') for v in 料.動.values()))):
            continue
        新, 舊 = (_那筆(料), [(d['動'], d['值']) for d in 料.桌.取('進出') if d['情形'] == '沒做'])
        if not 寫明 and (not 新):
            continue
        if len(新) != 1 or len(舊) > 1:
            raise 換不了('換掉的是哪一件，沒讀清楚')
        動, _, 物 = 新[0]
        動, 值 = 舊[0] if 舊 else (動, None)
        們 = {k: _那筆(_料(s)) for k, s in enumerate(描述[:len(描述) - 搬來])}
        中 = [k for k, 筆 in 們.items() if any((_同一種(a, 動) and (值 is None or b == 值) and (not c or not 物 or c == 物) for a, b, c in 筆))]
        if not 寫明 and (not 中):
            continue
        if len(中) != 1 or len(們[中[0]]) != 1:
            raise 換不了('要換掉的那件事，前面沒說，或說了不只一次')
        出[中[0]] = 換了
    return 出

def _假如有幾個(料, 句: str):
    連 = [d for d in 語.取欄(料.行, '連') if d['怎麼連'] == '若']
    if len(連) != 1 or 料.動.get(連[0]['對誰'], {}).get('情形') != '不知道':
        return None
    果 = 連[0]['對誰']
    if 果 not in 料.動 or 料.類.get(果) not in _有 or len((主 := 料.誰(果, '主'))) != 1 or (len((受 := 料.誰(果, '受'))) != 1) or ((數 := (料.跟的數(受[0]) if 受[0] in 料.詞 else None)) is None):
        return None
    if not re.fullmatch('\\d+(?:/\\d+|\\.\\d+)?', str(數['值'])) or 主[0] not in {**料.詞, **料.代}:
        return None
    誰 = {**料.詞, **料.代}[主[0]]
    前 = 句[:int(誰['位'])].rstrip()
    if not 前.endswith(',') or 連[0]['號'] not in 料.動 or int(料.動[連[0]['號']]['位']) > int(誰['位']):
        return None
    return (f"{前} how many {料.詞[受[0]]['原字']} would {誰['原字']} have?", str(數['值']))

def 多餘的(描述: list, 算) -> dict:
    出 = {}
    for i, 句 in enumerate(描述):
        if (問 := _假如有幾個(_料(句), 句)) is None:
            continue
        得 = 算(' '.join([*(s for k, s in enumerate(描述[:i]) if k not in 出), 問[0]]))
        if 得 is not None and str(得) == 問[1]:
            出[i] = f'假設的，照前面說的算也是 {問[1]}，沒有多說什麼'
    return 出
