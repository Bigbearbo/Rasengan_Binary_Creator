# -*- coding: utf-8 -*-
from __future__ import annotations

def _全名(底, 號: str) -> str:
    import 螺旋語 as 語
    詞們 = 語.取欄(底 or [], '詞')
    詞 = next((d for d in 詞們 if d['號'] == 號 and _是東西(d)), None)
    if not 詞:
        return ''
    修 = [d['修'].lower() for d in 語.取欄(底, '修') if d['號'] == 號] or [d['原字'].lower() for d in 詞們 if d['型別'] == '不明' and d['位'] and 詞['位'] and (int(d['位']) + len(d['原字']) + 1 == int(詞['位']))]
    return ' '.join([*修, 詞['原形'].lower()])

def _是東西(詞) -> bool:
    名字 = 詞['型別'] == '人' and 詞['原字'].islower() and 詞['原形'][:1].isupper()
    return 名字 or 詞['型別'] not in ('人', '錢', '度量', '時間', '地方', '組織')

def _跟(底, 位: int) -> set:
    import 螺旋語 as 語
    return {d['跟'] for d in 語.取欄(底 or [], '數') if d['位'].isdigit() and 位 - int(d['位']) in ((0, 1) if d['原字'][:1] == '$' else (0,))}

def 價是誰的(底, 位: int) -> str:
    import 螺旋語 as 語
    角們 = 語.取欄(底 or [], '角')
    錢 = {d['號'] for d in 語.取欄(底 or [], '詞') if d['型別'] == '錢'} & _跟(底, 位)
    動們 = {d['號'] for d in 角們 if d['角色'] in ('受', '樣', '價') and d['誰'] in 錢}
    if (名 := next((名 for d in 角們 if d['角色'] == '主' and d['號'] in 動們 and (名 := _全名(底, d['誰']))), '')):
        return 名
    值錢 = {d['號'] for d in 語.取欄(底, '動') if d['原形'] == 'cost'} & 動們
    if (字 := next((x['原字'].lower() for d in 角們 if d['角色'] == '主' and d['號'] in 值錢 for x in 語.取欄(底, '詞') if x['號'] == d['誰'] and x['型別'] == '人' and (x['位'] == '0') and (x['單複'] != '多')), '')):
        return 字
    受們 = {d['誰'] for d in 角們 if d['角色'] == '受' and d['號'] in 動們}
    前 = [d for d in 語.取欄(底 or [], '詞') if d['位'] and int(d['位']) < 位 and _是東西(d) and (d['型別'] != '不明')] if 受們 - 錢 else []
    return _全名(底, 前[-1]['號']) if 前 else ''

def 人的(底, 位: int=-1) -> str:
    import 螺旋語 as 語
    角們 = 語.取欄(底 or [], '角')
    人 = {d['號']: d['原字'] for d in 語.取欄(底 or [], '詞') if d['型別'] == '人' and d['單複'] != '多'}
    錢 = {d['號'] for d in 語.取欄(底 or [], '詞') if d['型別'] == '錢'} & _跟(底, 位)
    動們 = {d['號'] for d in 角們 if d['誰'] in 錢 and d['角色'] in ('受', '樣', '價')}
    們 = {人[d['誰']] for d in 角們 if (d['角色'] == '主' or (d['角色'], d['依據']) == ('到', '被動的主詞')) and d['誰'] in 人 and (位 < 0 or d['號'] in 動們)}
    return 們.pop().capitalize() if len(們) == 1 else ''

def _每什麼(底, 句: str, 錢) -> str:
    import 螺旋語 as 語
    尾 = max([int(錢['位']) + len(錢['原字']), *(int(d['位']) + len(d['原字']) for d in 語.取欄(底, '數') if d['跟'] == 錢['號'] and d['位'].isdigit())])
    後 = next((d for d in 語.取欄(底, '詞') if d['位'] and int(d['位']) > 尾 and (d['型別'] in ('度量', '容器'))), None)
    return 後['原字'] if 後 and 句[尾:int(後['位'])].split() in (['a'], ['an'], ['per'], ['each']) else ''

def 句首不是人(句: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    from 詞網帳 import wn
    if not 句[:1].isupper():
        return ''
    底 = 接基本行.基本行(句)
    頭 = next((d for d in 語.取欄(底, '詞') if d['位'] == '0' and d['型別'] == '人'), None)
    if not 頭 or not wn.synsets(頭['原字'].lower(), 'n') or any((d['號'] == 頭['號'] for d in 語.取欄(底, '修'))):
        return ''
    錢們 = {d['號']: d for d in 語.取欄(底, '詞') if d['型別'] == '錢' and d['位']}
    動 = {d['號'] for d in 語.取欄(底, '動') if d['原形'] in ('cost', 'be')}
    角 = 語.取欄(底, '角')
    中 = {d['號'] for d in 角 if d['角色'] == '主' and d['誰'] == 頭['號']} & 動
    if any((d['號'] in 中 and d['誰'] in 錢們 and _每什麼(底, 句, 錢們[d['誰']]) for d in 角)):
        return 'The ' + 句[0].lower() + 句[1:]
    return ''

def 一價一句(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    if ' and ' not in 句 and ' but ' not in 句 and (' while ' not in 句):
        return []
    底 = 接基本行.基本行(句)
    詞們 = [d for d in 語.取欄(底, '詞') if d['位']]
    數們 = [d for d in 語.取欄(底, '數') if d['位'].isdigit() and d['值'][:1].isdigit() and (d['原字'].lower() not in ('a', 'an'))]
    錢們 = {d['號']: d for d in 詞們 if d['型別'] == '錢'}
    if len(數們) < 2 or any((d['跟'] not in 錢們 for d in 數們)) or len(語.取欄(底, '動')) > len(數們):
        return []
    出, 用 = ([], set(錢們))
    for d in 數們:
        錢 = 錢們[d['跟']]
        名, 每 = (價是誰的(底, int(d['位'])), _每什麼(底, 句, 錢))
        東 = [x for x in 詞們 if int(x['位']) < int(d['位']) and 名 and (x['原形'].lower() == 名.split()[-1])]
        if not 東 or not 每:
            return []
        字 = ' '.join([*名.split()[:-1], 東[-1]['原字'].lower()])
        用 |= {東[-1]['號']}
        出.append((名, f"{('The ' + 字 if 東[-1]['型別'] == '人' else 字[0].upper() + 字[1:])} {('cost' if 東[-1]['單複'] == '多' else 'costs')} {d['原字']} {('' if d['原字'][:1] == '$' else 錢['原字'] + ' ')}a {每}."))
    剩 = [x for x in 詞們 if x['號'] not in 用 and x['型別'] not in ('度量', '容器', '不明')]
    主 = {d['誰'] for d in 語.取欄(底, '角') if d['角色'] == '主'}
    if len({名 for 名, _ in 出}) != len(出) or any((x['號'] not in 主 for x in 剩)):
        return []
    return [句 for _, 句 in 出]

def 量的是什麼(底, 位: int) -> str:
    import 螺旋語 as 語
    跟 = _跟(底, 位)
    return next((名 for d in 語.取欄(底 or [], '角') if d['角色'] == '內' and d['號'] in 跟 and (名 := _全名(底, d['誰']))), '')

def 只要其中一樣(價們, 要們) -> bool:
    價們 = set(價們) - {''}
    都是人的 = all((x[0].isupper() for x in 價們))
    要們 = {y for y in 要們 if y and (y in 價們 or 都是人的 or (not y[0].isupper()))}
    if len(價們) > 1 and any((y not in 價們 and sum((x.split()[-1] == y for x in 價們)) > 1 for y in 要們)):
        return True
    return len(價們) > 1 and bool(要們) and ({x for x in 價們 if any((x == y or x.split()[-1] == y for y in 要們))} != 價們)

def 題裡只要其中一樣(題: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    底們 = [接基本行.基本行(句) for 句 in 題文正規.切句(題)]
    位們 = [(底, int(d['位'])) for 底 in 底們 for d in 語.取欄(底, '數') if d['位'].isdigit()]
    要們 = [*(量的是什麼(*x) for x in 位們), 人的(底們[-1]) if 底們 else '']
    return 只要其中一樣([價是誰的(*x) or _句首的(x[0], 要們) or 人的(*x) for x in 位們], 要們)

def _句首的(底, 要們) -> str:
    import 螺旋語 as 語
    有錢 = any((d['型別'] == '錢' for d in 語.取欄(底, '詞')))
    return next((d['原字'].lower() for d in 語.取欄(底, '詞') if 有錢 and d['位'] == '0' and (d['型別'] == '人') and (d['原字'].lower() in 要們)), '')
