# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 接基本行
import 數詞
import 螺旋語 as 語
from 基本.查 import 用處的字
from 讀者寫行 import 一句
_成 = {'be', 'make', 'total', 'equal', 'give'}
_到 = {'come', 'add', 'amount'}

def 讀(句: str) -> list:
    if 接基本行.是中文(句):
        return []
    行們 = 接基本行.基本行(句)
    動們, 數們 = (語.取欄(行們, '動'), 語.取欄(行們, '數'))
    if len(動們) != 1 or len(數們) != 1 or 動們[0]['原形'] not in _成 | _到 or (動們[0]['情形'] not in ('發生', '沒說')) or (數們[0]['怎麼跟'] != '幾個'):
        return []
    動, 數 = (動們[0]['號'], 數們[0])
    角 = {d['角色']: d['誰'] for d in 語.取欄(行們, '角') if d['號'] == 動}
    物 = 角.get('到') if 動們[0]['原形'] in _到 else 角.get('受') or 角.get('樣')
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞')}
    if 物 != 數['跟'] or 物 not in 詞們 or 詞們[物]['型別'] in ('時間', '度量', '錢', '人'):
        return []
    字們 = {d['號']: d for d in 語.取欄(行們, '字')}
    主 = 角.get('主', '')
    if 動們[0]['原形'] == 'give' and (主 not in 字們 or ('共' in 角 and '到' not in 角)):
        return []
    指 = 主 in 字們 and 字們[主]['原形'] in 用處的字('指前面那個') or any((d['號'] == 主 and d['原字'].lower() == 'it' for d in 語.取欄(行們, '代')))
    全 = 主 in 詞們 and 詞們[主]['原形'] in 用處的字('全部')
    她的 = 主 in 詞們 and any((d['號'] == 主 and d['角色'] == '屬' for d in 語.取欄(行們, '角')))
    if not (指 or 全 or (她的 and ('共' in 角 or 動們[0]['原形'] in _到 | {'total'}))) or (動們[0]['原形'] == 'be' and '共' not in 角 and (not 全)):
        return []
    筆 = 一句(句, '一共讀者')
    值 = next((d for d in 筆.數 if d.位 == int(數['位'])), None)
    if 值 is None or 值.值 is None:
        return []
    起 = int(詞們[物]['位'])
    筆.寫('一共', 筆.名(起, 起 + len(詞們[物]['原字'])), 值, 角色='一共', 依=tuple((d for d in 筆.數 if d is not 值 and d.字.lower() == 'all')))
    筆.用到('一共', 0, 值.位)
    筆.用到('一共', 起 + len(詞們[物]['原字']), len(句))
    return 筆.行們

def 一起多重(句: str) -> list:
    if 接基本行.是中文(句):
        return []
    import 每塊加起來
    行們 = 接基本行.基本行(句)
    動們, 數們, 詞們 = (語.取欄(行們, '動'), 語.取欄(行們, '數'), {d['號']: d for d in 語.取欄(行們, '詞')})
    if len(動們) != 1 or 動們[0]['原形'] != 'weigh' or 動們[0]['情形'] not in ('發生', '沒說') or (len(數們) != 1) or (數們[0]['怎麼跟'] != '幾個'):
        return []
    角們 = [(d['角色'], d['誰']) for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號']]
    誰們, 單 = ([x for 角, x in 角們 if 角 == '主'], 數們[0]['跟'])
    if len(誰們) < 2 or not any((角 == '共' for 角, _ in 角們)) or {角 for 角, _ in 角們} != {'主', '共', '受'} or (('受', 單) not in 角們) or (not {*誰們, 單} <= {*詞們}) or (not 每塊加起來.是重量(詞們[單]['原字'])):
        return []
    筆 = 一句(句, '一共讀者')
    值 = next((d for d in 筆.數 if d.位 == int(數們[0]['位'])), None)
    if 值 is None or any((d is not 值 and d.字.lower() not in ('all', 'a', 'an') for d in 筆.數)):
        return []
    名 = lambda 號: _全名(句, 行們, 詞們[號], 筆)
    單名 = 名(單)
    筆.寫('加總', 值, [(名(x), 單名) for x in 誰們], 角色='合計', 依=tuple((d for d in 筆.數 if d is not 值)))
    筆.用到('一共', int(動們[0]['位']), 值.位)
    筆.用到('一共', 單名.位 + len(詞們[單]['原字']), len(句))
    return 筆.行們

def 幾種合起來(句: str) -> list:
    if 接基本行.是中文(句):
        return []
    行們 = 接基本行.基本行(句)
    動們, 詞們 = (語.取欄(行們, '動'), {d['號']: d for d in 語.取欄(行們, '詞')})
    合 = [d for d in 語.取欄(行們, '數') if d['怎麼跟'] == '合起來']
    受 = [d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '受']
    共 = any((d['角色'] == '共' for d in 語.取欄(行們, '角')))
    if not 合 and 共 and (len(受) == 2) and ([d['跟'] for d in 語.取欄(行們, '數') if d['怎麼跟'] == '幾個' and d['跟'] in 受] == 受[:1]):
        合 = [{**d, '跟': x} for d in 語.取欄(行們, '數') if d['跟'] == 受[0] for x in 受]
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 動們[0]['原形'] in ('be', 'have') or (len({d['位'] for d in 合}) != 1) or (not {d['跟'] for d in 合} <= {*詞們}):
        return []
    角們 = [(d['角色'], d['誰']) for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號']]
    種們 = sorted((d['跟'] for d in 合), key=lambda x: int(詞們[x]['位']))
    if len(種們) == 3 and all((_是一種(詞們[x]['原形'], 詞們[種們[0]]['原形']) for x in 種們[1:])):
        種們 = 種們[1:]
    if len(種們) != 2 or {角 for 角, _ in 角們} - {'主', '受', '共'}:
        return []
    筆 = 一句(句, '一共讀者')
    值 = next((d for d in 筆.數 if d.位 == int(合[0]['位'])), None)
    if 值 is None or 值.值 is None or any((d is not 值 and d.字.lower() not in ('all', 'a', 'an') for d in 筆.數)):
        return []
    名 = lambda 號: _全名(句, 行們, 詞們[號], 筆)
    動位 = int(動們[0]['位'])
    誰們 = [x for 角, x in 角們 if 角 == '主' and x in 詞們]
    動手 = {'動手': 名(誰們[0])} if len(誰們) == 1 else {}
    筆.寫('一共', 名(種們[0]), 值, 角色='一共', 性質={'另一種': 名(種們[1]), '事': 筆.名(動位, 動位 + len(動們[0]['原字'])), **動手}, 依=(名(種們[1]), *(d for d in 筆.數 if d is not 值 and d.字.lower() == 'all')))
    筆.用到('一共', 0, len(句))
    return 筆.行們

def 是有(原形: str) -> bool:
    import 概念詞
    import 補空格
    return 原形 in {補空格.動詞原形(x) for x in 概念詞.說法('量·持有動詞')}

def 兩人一起做(句: str) -> list:
    if 接基本行.是中文(句):
        return []
    from 移轉字 import 得失
    行們 = 接基本行.基本行(句)
    動們, 詞們, 數們 = (語.取欄(行們, '動'), {d['號']: d for d in 語.取欄(行們, '詞')}, [d for d in 語.取欄(行們, '數') if d['原字'].lower() not in ('a', 'an', 'all')])
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 動們[0]['原形'] in ('be', 'have') or 是有(動們[0]['原形']) or 得失(動們[0]['原形']) or (len(數們) != 1) or (數們[0]['怎麼跟'] != '幾個'):
        return []
    角們 = [(d['角色'], d['誰']) for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號']]
    誰們, 物 = ([x for 角, x in 角們 if 角 == '主'], 數們[0]['跟'])
    if {角 for 角, _ in 角們} - {'時'} != {'主', '受', '共'} or ('受', 物) not in 角們 or len(誰們) < 2 or (not {*誰們, 物} <= {*詞們}) or any((詞們[x]['型別'] != '人' for x in 誰們)) or (詞們[物]['型別'] in ('度量', '時間', '錢')) or (not _是多個(詞們[物])):
        return []
    筆 = 一句(句, '一共讀者')
    值 = next((d for d in 筆.數 if d.位 == int(數們[0]['位'])), None)
    if 值 is None or 值.值 is None or any((d is not 值 and d.字.lower() not in ('all', 'a', 'an') for d in 筆.數)):
        return []
    兩人 = sorted((詞們[x] for x in 誰們), key=lambda d: int(d['位']))
    物名 = _全名(句, 行們, 詞們[物], 筆)
    動 = 筆.名(int(動們[0]['位']), int(動們[0]['位']) + len(動們[0]['原字']))
    筆.寫('做量', 筆.空('人', int(兩人[0]['位']), 句[int(兩人[0]['位']):int(兩人[-1]['位']) + len(兩人[-1]['原字'])]), 動.字, 物名.字, 值, 角色='做·合計', 依=(動, 物名, *(d for d in 筆.數 if d is not 值 and d.字.lower() == 'all')))
    筆.用到('一共', 0, len(句))
    return 筆.行們

def 只說有哪幾種(句: str) -> list:
    if 接基本行.是中文(句) or 句.endswith('?'):
        return []
    行們 = 接基本行.基本行(句)
    動們, 詞們 = (語.取欄(行們, '動'), {d['號']: d for d in 語.取欄(行們, '詞')})
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 動們[0]['原形'] != 'have' or any((d['原字'].lower() not in ('a', 'an', 'the') for d in 語.取欄(行們, '數'))):
        return []
    角們 = [(d['角色'], d['誰']) for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號']]
    誰們, 種們 = ([x for 角, x in 角們 if 角 == '主'], [x for 角, x in 角們 if 角 == '受'])
    if len(誰們) != 1 or len(種們) < 2 or {角 for 角, _ in 角們} != {'主', '受'} or (not {*種們} <= {*詞們}) or any((not _是多個(詞們[x]) for x in 種們)) or (len({詞們[x]['原形'] for x in 種們}) != 1):
        return []
    筆 = 一句(句, '一共讀者')
    if any((d.字.lower() not in ('a', 'an') for d in 筆.數)):
        return []
    主 = 詞們.get(誰們[0])
    誰 = _全名(句, 行們, 主, 筆) if 主 else 筆.空('人', *next(((int(d['位']), d['原字']) for d in 語.取欄(行們, '代') if d['號'] == 誰們[0]), (0, '')))
    for x in 種們:
        筆.寫('量', 誰, _全名(句, 行們, 詞們[x], 筆), 筆.空('數'), 角色='持有')
    筆.用到('一共', 0, len(句))
    return 筆.行們
_加起來是 = {'total', 'number', 'equal', 'make'}

def 兩種一共(句: str) -> list:
    if 接基本行.是中文(句):
        return []
    行們 = 接基本行.基本行(句)
    動們, 詞們, 數們 = (語.取欄(行們, '動'), {d['號']: d for d in 語.取欄(行們, '詞')}, [d for d in 語.取欄(行們, '數') if d['原字'].lower() not in ('a', 'an')])
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 動們[0]['原形'] not in _加起來是 | _到 or (len(數們) != 1):
        return []
    角們 = [(d['角色'], d['誰']) for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號']]
    誰們 = [x for 角, x in 角們 if 角 == '主']
    if len(誰們) != 2 or {角 for 角, _ in 角們} - {'主', '受', '到', '共', '量', '處'} or (not {*誰們} <= {*詞們}) or any((not _是多個(詞們[x]) or 詞們[x]['型別'] in ('度量', '時間') for x in 誰們)) or (數們[0]['怎麼跟'] not in ('省略', '幾個')):
        return []
    if 數們[0]['跟'] in 詞們 and (not all((_是一種(詞們[x]['原形'], 詞們[數們[0]['跟']]['原形']) for x in 誰們))):
        return []
    筆 = 一句(句, '一共讀者')
    值 = next((d for d in 筆.數 if d.位 == int(數們[0]['位'])), None)
    if 值 is None or 值.值 is None or any((d is not 值 and d.字.lower() not in ('a', 'an') for d in 筆.數)):
        return []
    處們 = [d['誰'] for d in 語.取欄(行們, '角') if d['角色'] == '處' and d['誰'] in 詞們]
    那 = _全名(句, 行們, 詞們[處們[0]], 筆) if len(處們) == 1 else 筆.空('人')
    筆.寫('加總', 值, [(那, _全名(句, 行們, 詞們[x], 筆)) for x in 誰們], 角色='持有')
    筆.用到('一共', 0, len(句))
    return 筆.行們

def 兩種比幾個(句: str) -> list:
    if 接基本行.是中文(句):
        return []
    行們 = 接基本行.基本行(句)
    動們, 詞們, 數們 = (語.取欄(行們, '動'), {d['號']: d for d in 語.取欄(行們, '詞')}, [d for d in 語.取欄(行們, '數') if d['原字'].lower() not in ('a', 'an')])
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or len(數們) != 1:
        return []
    角 = {d['角色']: d['誰'] for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號'] and d['角色'] != '處'}
    倍 = 數詞.倍數詞.get(數們[0]['原字'].lower()) or 數們[0]['怎麼跟'] == '倍'
    if 動們[0]['原形'] == 'outnumber' and {*角} == {'主', '受', '量'} and (not 倍):
        甲, 乙, 型 = (角['主'], 角['受'], '差')
    elif 動們[0]['原形'] == 'be' and {*角} == {'主', '樣'} and 倍 and (數們[0]['跟'] == 角['樣']):
        甲, 乙, 型 = (角['主'], 角['樣'], '倍')
    else:
        return []
    if not {甲, 乙} <= {*詞們} or any((not _是多個(詞們[x]) or 詞們[x]['型別'] in ('度量', '時間', '錢') for x in (甲, 乙))):
        return []
    筆 = 一句(句, '一共讀者')
    值 = next((d for d in 筆.數 if d.位 == int(數們[0]['位'])), None)
    if 值 is None or 值.值 is None or any((d is not 值 and d.字.lower() not in ('a', 'an') for d in 筆.數)):
        return []
    筆.寫('比物', 筆.空('人'), _全名(句, 行們, 詞們[甲], 筆), _全名(句, 行們, 詞們[乙], 筆), 型, 值, 角色='持有')
    筆.用到('比幾個', 0, len(句))
    return 筆.行們

def 兩種一起分(句: str) -> list:
    if 接基本行.是中文(句) or 句.endswith('?') or (not re.search('(?i)\\b(?:equally|evenly)\\b', 句)):
        return []
    from 補省略 import 段
    行們 = 接基本行.基本行(句)
    動們, 詞們, 數們 = (語.取欄(行們, '動'), {d['號']: d for d in 語.取欄(行們, '詞')}, {d['跟']: d for d in 語.取欄(行們, '數')})
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or (not any((d['號'] == 動們[0]['號'] for d in 語.取欄(行們, '修')))):
        return []
    物們 = [詞們.get(d['誰']) for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號'] and d['角色'] == '受' and (d['依據'] == '被動的主詞')]
    到們 = [d['誰'] for d in 語.取欄(行們, '角') if d['號'] == 動們[0]['號'] and d['角色'] in ('處', '到') and (d['誰'] in 數們)]
    if len(物們) != 2 or None in 物們 or len(到們) != 1 or (len(數們) != 3) or any((d['號'] not in 數們 or d['單複'] != '多' for d in 物們)):
        return []
    尾 = max((int(d['位']) + len(d['原字']) for d in 物們))
    if not re.fullmatch(' (?:were|are) ', 句[尾:int(動們[0]['位'])]) or min((int(數們[d['號']]['位']) for d in 物們)):
        return []
    名 = (物們[1]['原字'], int(物們[1]['位']))
    if 物們[0]['原形'] != 物們[1]['原形']:
        import 詞形通用
        from 常識 import 集合
        if not (大 := 集合.一起叫什麼(物們[0]['原形'], 物們[1]['原形'])):
            return []
        名 = (詞形通用.生(大, 'n', '複'), None)
    return [(段([('There are ', None), (句[:尾], 0), ('.', None)]), []), (段([('The ', None), 名, (句[尾:], 尾)]), [])]

def 整句一起說(句: str) -> list:
    return 幾種合起來(句) or 兩人一起做(句) or 一起多重(句) or 兩種一共(句) or 兩種比幾個(句)

def 是多個(詞: dict) -> bool:
    import 詞形通用
    return 詞['單複'] == '多' or 詞形通用.生(詞['原形'], 'n', '複') == 詞['原字'].lower()
_是多個 = 是多個

def _是一種(小: str, 大: str) -> bool:
    from 大類小類 import 是一種
    from 常識 import 集合
    return bool(是一種(小, 大)) or 集合.屬於(小, 大)['值'] == 1

def _全名(句: str, 行們: list, 詞: dict, 筆):
    起, 迄 = (int(詞['位']), int(詞['位']) + len(詞['原字']))
    樣 = {m['修'].lower() for m in 語.取欄(行們, '修') if m['號'] == 詞['號']}
    while (前 := 句[:起].rstrip().rsplit(' ', 1)[-1]).lower() in 樣:
        起 = 句[:起].rstrip().rfind(前)
    return 筆.名(起, 迄)
