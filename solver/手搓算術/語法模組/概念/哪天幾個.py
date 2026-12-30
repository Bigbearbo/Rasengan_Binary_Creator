# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
我 = '哪天幾個'

class _不會(ValueError):
    pass

def _天們(底: list, 文: str='') -> list:
    import 休息日
    import 螺旋語 as 語
    末 = 休息日.周末們()
    角們, 修們 = (語.取欄(底, '角'), 語.取欄(底, '修'))
    除外 = {d['誰'] for d in 角們 if d['角色'] == '除外'}
    介 = {d['誰']: d['依據'] for d in 角們 if d['角色'] == '時'}
    其餘 = {d['號'] for d in 語.取欄(底, '用處') if d['哪種'] == '其餘'}
    字位 = {d['位'] for d in 語.取欄(底, '字') if d['號'] in 其餘}
    出 = []
    for d in 語.取欄(底, '詞'):
        if d['型別'] != '時間':
            continue
        原, 飾 = (d['原形'].lower(), {x['修'].lower(): x['位'] for x in 修們 if x['號'] == d['號']})
        名 = 休息日.第幾天(原)
        if 名 is not None:
            天 = {名}
        elif 原 == 'weekend' or (原 == 'day' and 'weekend' in 飾):
            天 = 末
        elif 原 == 'weekday' or (原 == 'day' and 'week' in 飾):
            天 = set(range(7)) - 末
        elif 原 == 'day' and any((p in 字位 for p in 飾.values())):
            天 = None
        elif 原 == 'day':
            天 = set(range(7))
        else:
            continue
        出.append([int(d['位']), 天, d['號'] in 除外, 介.get(d['號'], ''), 名, int(d['位']) + len(d['原字'])])
    for d in 修們:
        if (名 := 休息日.第幾天(d['修'])) is not None:
            出.append([int(d['位']), {名}, False, '', None, 0])
    for d in 語.取欄(底, '字'):
        if d['原形'].lower() in ('except', 'excluding'):
            止 = min((int(x['位']) for x in 語.取欄(底, '動') if int(x['位']) > int(d['位'])), default=10 ** 9)
            出 = [[位, 天, 外 or int(d['位']) < 位 < 止, *餘] for 位, 天, 外, *餘 in 出]
    出.sort(key=lambda x: x[0])
    k = 1
    while k < len(出):
        前, 後 = (出[k - 1], 出[k])
        if (後[3] in ('to', 'through', 'until') or 文[前[5]:後[0]].strip() in ('to', 'through', 'until')) and 前[4] is not None and (後[4] is not None):
            前[1] = {(前[4] + i) % 7 for i in range((後[4] - 前[4]) % 7 + 1)}
            前[4] = None
            del 出[k]
        else:
            k += 1
    return [tuple(x[:3]) for x in 出]

def _併(們: list) -> tuple:
    if any((天 is None for _, 天, 外 in 們 if not 外)):
        return ('其他', '那天') if len([1 for _, 天, _ in 們 if 天 is None or len(天) < 7]) == 1 else ('', '')
    窄 = [天 for _, 天, 外 in 們 if not 外 and len(天) < 7]
    if not 窄 and (not any((not 外 for *_, 外 in 們))):
        return ('', '')
    天 = set().union(*窄) if 窄 else set(range(7))
    外 = set().union(*(天 for _, 天, 外 in 們 if 外))
    return (_寫(天 - 外), '那天' if 窄 or 外 else '平常')

def _寫(天: set) -> str:
    return ','.join(map(str, sorted(天)))

def _誰(底: list, 位: int=10 ** 9) -> str:
    import 螺旋語 as 語
    主 = {r['誰'] for r in 語.取欄(底, '角') if r['角色'] == '主'}
    們 = [(int(d['位']), d['原字']) for d in 語.取欄(底, '詞') if d['號'] in 主] + [(int(d['位']), '') for d in 語.取欄(底, '代') if d['號'] in 主]
    return max((x for x in 們 if x[0] < 位), default=(0, ''))[1]

def _做(底: list, 位: int=10 ** 9) -> str:
    import 螺旋語 as 語
    動們 = [d['原形'].lower() for d in sorted(語.取欄(底, '動'), key=lambda d: int(d['位'])) if int(d['位']) < 位]
    if 動們[-1:] == ['be']:
        return next((d['原形'].lower() for r in 語.取欄(底, '角') if r['角色'] == '樣' for d in 語.取欄(底, '字') if d['號'] == r['誰']), 'be')
    return 動們[-1] if 動們 else ''

def _物(底: list, 號: str) -> str:
    import 螺旋語 as 語
    return next((d['原形'].lower() for d in 語.取欄(底, '詞') if d['號'] == 號), '')

def 讀(句: str, 底=None) -> list:
    import 休息日
    import 先算再問
    import 接基本行
    import 拔問
    import 螺旋語 as 語
    底, 文 = (底 or 接基本行.基本行(句), ' '.join(先算再問.句們(句)))
    天們 = _天們(底, str(句))
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        return _求(底, 天們)
    詞們 = 語.取欄(底, '詞')
    時間 = {d['號'] for d in 詞們 if d['型別'] == '時間' and d['原形'].lower() not in ('minute', 'hour')}
    數們 = [d for _, d in sorted(((int(d['位']), d) for d in 語.取欄(底, '數') if d['跟'] not in 時間 and re.fullmatch('\\d+(?:\\.\\d+)?\\*?', d['值']) and (d['原字'].lower() not in ('a', 'an'))))]
    週 = [d for d in 詞們 if d['型別'] == '時間' and d['原形'].lower() == 'week']
    誰, 外 = (_誰(底, min((int(d['位']) for d in 數們), default=10 ** 9)), [x for x in 天們 if x[2]])
    寫 = lambda 多少, 哪, 物, 種, 做, 跟='', 數=None: 語.行('日量', 多少, 哪, 物, _誰(底, int(數['位'])) if 數 else 誰, 種, 做, 跟, *((數['原字'], 數['位']) if 數 else ('', '')))
    if not 數們:
        return [寫('0', _寫(set().union(*(x[1] for x in 天們))), '', '那天', '')] if 天們 and all((x[1] and len(x[1]) < 7 and (not x[2]) for x in 天們)) and 休息日.說休息(文) else []
    if not 天們:
        幾週 = {d['跟']: d['值'] for d in 語.取欄(底, '數')}
        if len(數們) == 1 and len(週) == 1 and (幾週.get(週[0]['號'], '1') == '1'):
            return [寫(數們[0]['值'], '', _物(底, 數們[0]['跟']), '整週', _做(底, int(數們[0]['位'])), '', 數們[0])]
        return []
    比 = {d['誰'] for d in 語.取欄(底, '角') if d['角色'] == '比'}
    if any((d['哪種'] in ('又一份', '沒說幾個', '比多少') for d in 語.取欄(底, '用處'))) and (not any((d['怎麼跟'] == '倍' for d in 數們))):
        比位 = {int(d['位']) for d in 詞們 if d['號'] in 比}
        甲, 乙 = ([x for x in 天們 if x[0] not in 比位], [x for x in 天們 if x[0] in 比位])
        if len(數們) == len(甲) == len(乙) == 1 and 甲[0][1] and 乙[0][1] and (len(乙[0][1]) == 1):
            號 = '-' if any((d['原形'].lower() in ('fewer', 'less') for d in 語.取欄(底, '字'))) else '+'
            return [寫(號 + 數們[0]['值'], _寫(甲[0][1]), _物(底, 數們[0]['跟']), '那天', _做(底, int(數們[0]['位'])), _寫(乙[0][1]), 數們[0])]
        return [語.行('不懂', 我, '那天多幾個還是一共幾個，不接', '')]
    界 = [0, *(int(d['位']) for d in 數們), 10 ** 9]
    格 = [[x for x in 天們 if 甲 <= x[0] < 乙] for 甲, 乙 in zip(界, 界[1:])]
    出 = []
    if 格[0] and all((x[1] and len(x[1]) < 7 and (not x[2]) for x in 格[0])) and 休息日.說休息(文[:界[1]]):
        出.append(寫('0', _寫(set().union(*(x[1] for x in 格[0]))), '', '那天', ''))
        格[0] = []
    if 格[0]:
        for i in range(1, len(格)):
            while 格[i] and 格[i][0][1] and (len(格[i][0][1]) == 7) and (not any((x[2] for x in 格[i]))):
                格[i].pop(0)
    用 = set()
    for k, d in enumerate(數們):
        選 = next((i for i in (k, k + 1) if 格[i] and i not in 用 and (i > 0 and (not 格[0]) and (i == k + 1) or 格[0])), None)
        旁 = 格[選] if 選 is not None else []
        用.add(選)
        哪, 種 = _併(旁)
        if k and 外 and (not 旁 or 哪 == _寫(set(range(7)))):
            哪, 種 = (_寫(set().union(*(x[1] for x in 外))), '那天')
        if not 哪 and k == len(數們) - 1 and any((int(w['位']) > int(d['位']) for w in 週)):
            種 = '整週'
        elif not 哪:
            return [語.行('不懂', 我, f"{d['原字']} 是哪一天的，沒說", '')]
        倍 = d['怎麼跟'] == '倍'
        出.append(寫(d['值'].rstrip('*') + ('*' if 倍 else ''), 哪, '' if 倍 else _物(底, d['跟']), 種, _做(底, int(d['位'])), '', d))
    if any((g and i not in 用 for i, g in enumerate(格))):
        return [語.行('不懂', 我, '有一天是哪個數的，沒對上', '')]
    if 外 and len(數們) == 1:
        動們 = 語.取欄(底, '動')
        if len(動們) > 1 and (not 休息日.說休息(文)):
            return [語.行('不懂', 我, '除外的那幾天多少，沒說', '')]
        出.append(寫('0', _寫(set().union(*(x[1] for x in 外))), '', '那天' if len(動們) > 1 else '沒做', ''))
    return 出

def _求(底: list, 天們: list) -> list:
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    詞們, 幾 = (語.取欄(底, '詞'), {d['跟']: d for d in 語.取欄(底, '數')})
    問們 = [k for k, d in 幾.items() if d['值'] == 'x' and d['原字'].lower() in ('how many', 'how much') and (d['怎麼跟'] in ('幾個', '省略'))]
    if len(問們) != 1:
        return []
    物 = _物(底, 問們[0])
    import 休息日
    期 = [d for d in 詞們 if d['型別'] == '時間' and d['原形'].lower() not in ('day', 'weekday', 'weekend') and (休息日.第幾天(d['原形']) is None) and (d['號'] != 問們[0])]
    週 = [d for d in 期 if d['原形'].lower() == 'week']
    if len(週) != len(期) or len(週) > 1 or any((x[2] for x in 天們)):
        return []
    誰 = _誰(底)
    比 = {d['誰'] for d in 語.取欄(底, '角') if d['角色'] == '比'}
    if 比:
        比位 = {int(d['位']) for d in 詞們 if d['號'] in 比}
        甲, 乙 = ([x for x in 天們 if x[0] not in 比位], [x for x in 天們 if x[0] in 比位])
        if 週 or len(甲) != 1 or len(乙) != 1 or (None in (甲[0][1], 乙[0][1])):
            return []
        return [語.行('求日量', '差', _寫(甲[0][1]), _寫(乙[0][1]), '1', 物, 誰, _做(底))]
    if any((d['哪種'] in ('又一份', '比多少', '其餘') for d in 語.取欄(底, '用處'))):
        return []
    n = '1'
    if 天們 and any((天 is None or len(天) == 7 for _, 天, _ in 天們)):
        多久 = [幾[d['號']]['值'] for d in 詞們 if d['原形'].lower() == 'day' and d['號'] in 幾]
        if len(天們) > 1 or len(多久) != 1 or (not 多久[0].isdigit()) or int(多久[0]) % 7 or (多久[0] == '0'):
            return []
        n, 天們 = (str(int(多久[0]) // 7), [(0, set(range(7)), False)])
    if 週:
        d = 幾.get(週[0]['號'])
        n = d['值'] if d and d['值'].isdigit() else '1' if d is None or d['值'] == '1' or '每一個' in 字的用處(d['原字'].lower()) else ''
    if not n or (not 週 and (not 天們)):
        return []
    哪 = _寫(set().union(*(x[1] for x in 天們))) if 天們 else _寫(set(range(7)))
    return [語.行('求日量', '共', 哪, '', n, 物, 誰, _做(底))]

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    try:
        值, 怎 = _算(語.取欄(行們, '日量'), 語.取欄(行們, '求日量')[0])
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求日量', str(值), 怎, 我)]

def _每天多少(量們: list) -> dict:
    if len({d['物'] for d in 量們 if d['物']}) > 1 or len({d['誰'] for d in 量們 if d['誰']}) > 1:
        raise _不會('不只一個人，或不只一種東西')
    平 = [d for d in 量們 if d['種'] == '平常']
    if len(平) > 1:
        raise _不會('平常一天多少，說了兩次')
    說了 = {x for d in 量們 if d['種'] != '沒做' for x in d['哪幾天'].split(',')}
    量們 = [d for d in 量們 if d['種'] != '沒做' or (not 平 and (not set(d['哪幾天'].split(',')) & 說了))]
    說過 = {int(x) for d in 量們 if d['種'] == '那天' and d['哪幾天'] != '其他' for x in d['哪幾天'].split(',')}
    表 = {}
    for d in sorted(量們, key=lambda d: (d['種'] != '平常', d['多少'].endswith('*'))):
        if d['跟哪天']:
            continue
        天 = set(range(7)) - 說過 if d['哪幾天'] == '其他' else {int(x) for x in d['哪幾天'].split(',')}
        if d['多少'].endswith('*'):
            原 = set(表.values())
            if len(原) != 1:
                raise _不會('是哪一天的幾倍，看不出來')
            值 = 原.pop() * F(d['多少'][:-1])
        else:
            值 = F(d['多少'])
        for x in 天:
            if d['種'] != '平常' and x in 表 and (表[x] != 值) and (not 平):
                raise _不會('同一天說了兩個數')
            表[x] = 值
    for d in 量們:
        if d['跟哪天']:
            if int(d['跟哪天']) not in 表 or (any((int(x) in 表 for x in d['哪幾天'].split(','))) and (not 平)):
                raise _不會('跟哪一天比，那天多少沒說')
            for x in d['哪幾天'].split(','):
                表[int(x)] = 表[int(d['跟哪天'])] + F(d['多少'])
                if 表[int(x)] < 0:
                    raise _不會('比出來是負的')
    return 表

def _算(量們: list, 求: dict) -> tuple:
    if len({(d['哪幾天'], d['種']) for d in 量們}) < 2 or not any((d['種'] != '整週' for d in 量們)):
        raise _不會('每天都一樣多，不歸這裡')
    誰 = ''
    for k, d in enumerate(量們):
        誰 = d['誰'] or 誰
        量們[k] = {**d, '誰': 誰}
    if 求['誰'] and any((d['誰'] == 求['誰'] for d in 量們)):
        量們 = [d for d in 量們 if d['誰'] == 求['誰']]
    物們 = {d['物'] for d in 量們 if d['物']}
    if 求['做'] not in {d['做'] for d in 量們 if d['做']}:
        raise _不會('問的不是每天做的那件事')
    if 求['物'] and 求['物'] not in 物們:
        raise _不會('問的東西沒說過')
    週們, 量們 = ([d for d in 量們 if d['種'] == '整週'], [d for d in 量們 if d['種'] != '整週'])
    問天 = {x for k in ('哪幾天', '跟哪幾天') for x in 求[k].split(',') if 求[k]}
    if 週們 or len(問天) < 7:
        量們 = [d for d in 量們 if d['種'] != '沒做']
    表 = _每天多少(量們)
    if 週們:
        缺 = set(range(7)) - set(表)
        if len(週們) != 1 or len(缺) != 1 or F(週們[0]['多少']) < sum(表.values()):
            raise _不會('整週說了，不知道的不只一天' if len(缺) != 1 else '整週說的跟一天一天的合不起來')
        表[缺.pop()] = F(週們[0]['多少']) - sum(表.values())
    要 = [{int(x) for x in 求[k].split(',')} for k in ('哪幾天', '跟哪幾天') if 求[k]]
    if not 週們 and len(問天) == 7 and all((d['種'] == '那天' and d['哪幾天'] != '其他' for d in 量們)):
        表 = {**dict.fromkeys(range(7), F(0)), **表}
    if any((x not in 表 for 天 in 要 for x in 天)):
        raise _不會('有一天多少，沒說')
    if 求['問'] == '差':
        甲, 乙 = (sum((表[x] for x in 天)) for 天 in 要)
        if 甲 < 乙:
            raise _不會('問多幾個，算出來是少')
        return (甲 - 乙, f'{甲} − {乙}')
    n = int(求['幾週'])
    同 = {}
    for x in sorted(要[0]):
        同[表[x]] = 同.get(表[x], 0) + 1
    式 = ' + '.join((f'{k}×{v}' for v, k in 同.items()))
    return (sum((表[x] for x in 要[0])) * n, 式 if n == 1 else f'({式})×{n}')

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))

def 會(題: str) -> bool:
    import 題文正規
    import 螺旋語 as 語
    行們 = [x for 句 in 題文正規.切句(題) for x in 讀(句)]
    return bool(語.取(行們, '日量') and 語.取(行們, '求日量') and 語.取欄(補(行們), '補好'))

def 有除外(題: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    return any((d['角色'] == '除外' and any((w['號'] == d['號'] and w['型別'] == '時間' for w in 語.取欄(底, '詞'))) for 句 in 題文正規.切句(題) for 底 in [接基本行.基本行(句)] for d in 語.取欄(底, '角')))
