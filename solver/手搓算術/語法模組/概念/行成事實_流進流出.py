# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本 import 查

def _名(寫, d):
    return 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))

def _往哪(料, 號: str, 量的: str) -> tuple:
    from . import 動作
    到, 從 = (料.誰(號, '到'), 料.誰(號, '從'))
    桶們 = [x for x in (*到, *從, *料.誰(號, '受'), *料.誰(號, '處')) if x in 料.詞 and 料.詞[x]['型別'] not in ('時間', '度量', '人') and (x != 量的) or x in 料.代]
    動 = 料.動[號]
    緊接 = [(int(d['位']), d['原字']) for d in 料.字.values()] + [(int(m['位']), m['修']) for m in 料.修 if m['號'] == 號 and m['位']]
    小 = list(dict.fromkeys(((位, 字) for 位, 字 in 緊接 if 位 == int(動['位']) + len(動['原字']) + 1 and {'流進去', '流出來'} & 查.字的用處(字.lower()))))
    介 = {r['依據'].lower() for r in 料.角 if r['號'] == 號 and r['誰'] in 桶們}
    桶 = 桶們[0] if len(set(桶們)) == 1 else None
    if len(set(桶們)) == 2 and len(到) == len(從) == 1 and ({*到, *從} == {*桶們}):
        return ('兩頭', (從[0], 到[0]), 小)
    if len(set(桶們)) > 1:
        return ('', None, [])
    if 小 and 'of' not in 介 and 桶 and (('流進去' in 查.字的用處(小[0][1].lower())) != (桶 in 到)) and (bool(桶 in 到) != bool(桶 in 從)):
        return ('兩頭', (None, 桶) if 桶 in 到 else (桶, None), 小)
    if 小 and 'of' not in 介:
        return ('進' if '流進去' in 查.字的用處(小[0][1].lower()) else '出', 桶, 小)
    if 到 and (not 從):
        return ('進', 桶, 小)
    if 從 and (not 到) or ('of' in 介 and 小):
        return ('出', 桶, 小)
    看, 用 = (動作.看(動['原形']), 查.字的用處(動['原形']))
    方 = {'進來': '進', '離開': '出'}.get(看.自己, '') or {'得': '進', '失': '出'}.get(看.手上, '') or ('出' if '抽走' in 用 else '進' if '灌進去' in 用 else '')
    return (方, 桶, 小)

def _在桶裡(寫, 號, 量, 時) -> bool:
    料 = 寫.料
    桶 = [r['誰'] for r in 料.角 if r['號'] == 號 and r['角色'] == '主' and (r['寫的'] == '那裡有') and (r['誰'] in 料.詞 or r['誰'] in 料.代)]
    if len(桶) != 1 or 料.誰(量['跟'], '內'):
        return False
    單 = 料.詞[量['跟']]
    寫.筆.寫('量', 寫.人(桶[0]), _名(寫, 單), 寫.數(量), 角色='持有')
    for n in 時:
        寫.筆.寫('做量', '無', 料.動[號]['原字'], 料.詞[n['跟']]['原字'], 寫.數(n), 角色='過了', 依=(_名(寫, 料.動[號]), _名(寫, 料.詞[n['跟']])))
    寫.筆.用到('動作', int(料.動[號]['位']), int(料.動[號]['位']) + len(料.動[號]['原字']))
    寫.用字(('in', 'after', 'the'), '在裡面')
    return True

def _機器做(寫, 號, 量, 時, 誰或什麼) -> bool:
    料 = 寫.料
    動, 主 = (料.動[號], [x for x in 料.誰(號, '主') if x in {**料.詞, **料.代}])
    if len(主) != 1 or 料.會做事(主[0]) or (料.類.get(號) not in ('移動', '放', '交出去', '用掉') and (not {'灌進去', '抽走', '流動'} & 查.字的用處(動['原形']))) or ('白白沒了' in 查.字的用處(動['原形'])) or (量['跟'] not in 料.誰(號, '受')) or 料.誰(號, '到') or 料.誰(號, '從'):
        return False
    誰, 共 = (誰或什麼(寫, 主[0]), [料.字[x] for x in 料.誰(號, '共') if x in 料.字])
    for n in (量, *時):
        d = 料.詞[n['跟']]
        寫.筆.寫('做量', 誰, 動['原字'], d['原字'], 寫.數(n), 角色='做·合計' if n is 量 and n['值'] == 'x' and 共 else '做', 依=(_名(寫, 動), _名(寫, d)))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    for d in 共:
        寫.筆.用到('合起來', int(d['位']), int(d['位']) + len(d['原字']))
    寫.用字(('in', 'for'), '做多久')
    return True

def _被灌(寫, 號, 量, 每) -> bool:
    料 = 寫.料
    動, 桶 = (料.動[號], [x for x in 料.誰(號, '受') if x in {**料.詞, **料.代} and x != 量['跟']])
    用 = 查.字的用處(動['原形'])
    if 料.誰(號, '主') != ['空'] or len(桶) != 1 or (not {'灌進去', '抽走'} & 用):
        return False
    做, 東 = (_名(寫, 動), _名(寫, 料.詞[量['跟']]))
    進 = '灌進去' in 用
    箱 = 寫.人(桶[0])
    每字 = tuple((x for x in 寫.筆.數 if any((x.位 == int(n['位']) for n in 料.數 if 查.數是(n, '每一個')))))
    寫.筆.寫('做率', '無', 動['原字'], 東.字, 料.照原句(每), 寫.數(量), 角色='做', 依=(做, 東, _名(寫, 每), *每字))
    寫.筆.寫('做流', '無', 動['原字'], 東, *(('外', 箱) if 進 else (箱, '外')), 角色='流進' if 進 else '流出', 依=(做,))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    寫.用字(('is', 'being', 'are', 'was', 'were', 'at', *查.用處的字('每一個')), '動作')
    寫.每過 = True
    return True

def 記流(寫, 誰或什麼) -> bool:
    from 事實_進出 import 是容量
    from .多久到幾公升 import 量水的
    料 = 寫.料
    if len(料.動) != 1:
        return False
    號, 動 = next(iter(料.動.items()))
    數們 = [n for n in 料.數 if n['跟'] in 料.詞 and (not 查.數是(n, '一個')) and (not 查.數是(n, '每一個'))]
    水 = lambda d: 是容量(d['原形']) or (量水的(d['原形']) and 料.誰(d['號'], '內') and (料.類.get(號) in ('放', '移動')))
    量 = [n for n in 數們 if 水(料.詞[n['跟']])]
    時 = [n for n in 數們 if 料.詞[n['跟']]['型別'] == '時間']
    每 = [料.詞[n['跟']] for n in 料.數 if n['跟'] in 料.詞 and 查.數是(n, '每一個') and (料.詞[n['跟']]['原形'] in 查.用處的字('一段時間'))] or [料.詞[r['誰']] for r in 料.角 if r['角色'] == '每' and r['誰'] in 料.詞]
    每 = list({d['號']: d for d in 每}.values())
    if len(量) != 1 or 量[0]['怎麼跟'] == '其中' or len(時) > 1 or (len(每) > 1) or (len(數們) != 1 + len(時)) or (每 and 時) or (動['情形'] not in ('發生', '還沒')):
        return False
    if not 每 and str(量[0]['值']) == 'x' and (int(動['位']) < int(量[0]['位'])):
        return _機器做(寫, 號, 量[0], 時, 誰或什麼)
    if 每 and (not 時) and (int(動['位']) < int(量[0]['位'])) and _被灌(寫, 號, 量[0], 每[0]):
        return True
    if not int(量[0]['位']) < int(動['位']):
        return False
    if not 每 and str(量[0]['值']) == 'x' and (動['原形'] == 'be'):
        return _在桶裡(寫, 號, 量[0], 時)
    方, 桶, 小 = _往哪(料, 號, 量[0]['跟'])
    一次 = not 每 and (not 時) and (桶 or 小 or str(量[0]['值']) != 'x' or ('白白沒了' not in 查.字的用處(動['原形'])))
    if not 每 and (not 一次) and (str(量[0]['值']) != 'x'):
        return False
    單 = 料.詞[量[0]['跟']]
    if any((x not in (單['號'], *(d['號'] for d in 每)) and x != '空' for x in 料.誰(號, '主'))):
        return False
    if not 方:
        return False
    if not 每 and 動['情形'] != '發生' or (一次 and 桶 and (料.誰(號, '主') == ['空'])):
        return False
    if 方 == '兩頭' and (not 每):
        return False
    做, 東 = (_名(寫, 動), 寫.一包(單['號']) if 料.誰(單['號'], '內') else _名(寫, 單))
    if 一次:
        端 = 寫.人(桶) if 桶 else 寫.筆.空('人')
        寫.筆.寫('移轉', *(('外', 端) if 方 == '進' else (端, '外')), 東, 寫.數(量[0]), 角色=動['原形'], 依=(做,))
    elif 每:
        端 = lambda x: 寫.人(x) if x else 寫.筆.空('東西')
        兩端 = tuple(map(端, 桶)) if 方 == '兩頭' else ('外', 端(桶)) if 方 == '進' else (端(桶), '外')
        每字 = tuple((x for x in 寫.筆.數 if any((x.位 == int(n['位']) for n in 料.數 if 查.數是(n, '每一個')))))
        寫.筆.寫('做率', '無', 動['原字'], 東.字.replace(' ', '·'), 料.照原句(每[0]), 寫.數(量[0]), 角色='做', 依=(做, 東, _名(寫, 每[0]), *每字))
        寫.筆.寫('做流', '無', 動['原字'], 東, *兩端, 角色='流進' if 方 == '進' or (方 == '兩頭' and (桶[1] is None or (桶[0] is not None and int(料.起迄(桶[1])[0]) < int(料.起迄(桶[0])[0])))) else '流出', 依=(做,))
        寫.每過 = True
    else:
        角 = '做' if '淨多出來' in 查.字的用處(動['原形']) else f'做·流{方}'
        寫.筆.寫('做量', '無', 動['原字'], 單['原字'], 寫.數(量[0]), 角色=角, 依=(做, 東))
        for n in 時:
            寫.筆.寫('做量', '無', 動['原字'], 料.詞[n['跟']]['原字'], 寫.數(n), 角色=角, 依=(做, _名(寫, 料.詞[n['跟']])))
        if 桶 in 料.詞:
            寫.筆.用到('流到哪裡', *料.起迄(桶))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    for 位, 字 in 小:
        寫.筆.用到('往哪裡流', 位, 位 + len(字))
    寫.用字(('into', 'out', 'of', 'in', 'from', 'after', 'are', 'is', 'were', 'was', 'will', *查.用處的字('每一個')), '往哪裡流')
    return True

def _動詞(w: str) -> str:
    import 詞形
    原 = 詞形.動詞原形(w.lower())
    return 原 if 原 and 詞形.查動詞(w.lower()) else ''

def 做(句: str, 動: dict, 同) -> list:
    import 文法部件
    起 = int(動['位'])
    return [*同(起), 'flows'] if 文法部件.動型(動['原形'])[0] == '放' else 同(起 + len(動['原字']))

def _兩條管子(句: str, 行: list) -> list:
    import 螺旋語 as 語
    import 詞形
    from 事實_進出 import 是容量
    from 拆兩句 import 寫
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    動 = [d for d in 語.取欄(行, '動') if d['位']]
    管 = [(m['修'], 詞[m['號']]) for m in 語.取欄(行, '修') if not m['位'] and m['號'] in 詞]
    量 = [(n, 詞[n['跟']]) for n in 語.取欄(行, '數') if n['位'] and n['跟'] in 詞 and 是容量(詞[n['跟']]['原形'])]
    if len(管) != 2 or len(動) != 2 or 動[0]['位'] != 動[1]['位'] or (管[0][1]['位'] != 管[1][1]['位']) or (len(量) != 2) or (量[0][1]['位'] != 量[1][1]['位']):
        return []
    單 = (詞形.動詞變化(動[0]['原形']) or {}).get('三')
    起, 迄, 尾 = (int(動[0]['位']), int(動[0]['位']) + len(動[0]['原字']), int(量[0][1]['位']))
    頭數 = min((int(n['位']) for n, _ in 量))
    if not 單 or 動[0]['時態'] != '現在' or (not 起 < 頭數 < 尾):
        return []
    return 寫(句, *([f"The {w} {管子['原形']} {單}", (迄, 頭數), (int(n['位']), int(n['位']) + len(n['原字'])), ' ', (尾, len(句) - 1)] for (w, 管子), (n, _) in zip(管, sorted(量, key=lambda x: int(x[0]['位'])))))

def _空桶(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    from .多久到幾公升 import 每多久
    from 拆兩句 import 寫
    if not 每多久(句):
        return []
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    空的 = [m for m in 語.取欄(行, '修') if m['位'] and '裡面沒東西' in 查.字的用處(m['修']) and (m['號'] in 詞) and (int(詞[m['號']]['位']) == int(m['位']) + len(m['修']) + 1)]
    冠們 = [n for n in 語.取欄(行, '數') if 空的 and n['跟'] == 空的[0]['號'] and 查.數是(n, '一個') and (int(n['位']) + len(n['原字']) + 1 == int(空的[0]['位']))]
    if len(空的) != 1 or len(冠們) != 1:
        return []
    桶, 冠 = (詞[空的[0]['號']], int(冠們[0]['位']))
    起 = int(桶['位'])
    return 寫(句, ['A ', (起, 起 + len(桶['原字'])), ' is empty.'], [*([(0, 冠), 'the '] if 冠 else ['The ']), (起, len(句))])

def _容桶(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    from 事實_進出 import 是容量
    from .多久到幾公升 import 每多久
    from 拆兩句 import 寫
    if not 每多久(句):
        return []
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    數們 = [n for n in 語.取欄(行, '數') if n['位']]
    每號 = {r['號'] for r in 語.取欄(行, '角') if r['角色'] == '每'}
    容們 = [(詞[r['號']], 詞[r['誰']], n) for r in 語.取欄(行, '角') if r['角色'] == '內' and r['依據'] == 'of' and (r['號'] in 詞) and (r['誰'] in 詞) and (r['誰'] not in 每號) and 是容量(詞[r['誰']]['原形']) for n in 數們 if n['跟'] == r['誰'] and n['怎麼跟'] == '幾個' and n['值'].replace('.', '', 1).isdigit()]
    if len(容們) != 1:
        return []
    桶, 單, n = 容們[0]
    桶起, 桶迄 = (int(桶['位']), int(桶['位']) + len(桶['原字']))
    數起, 單迄 = (int(n['位']), int(單['位']) + len(單['原字']))
    if 句[桶迄:數起] != ' of ':
        return []
    冠們 = [k for k in 數們 if k['跟'] == 桶['號'] and 查.數是(k, '一個') and (int(k['位']) + len(k['原字']) + 1 == 桶起)]
    冠 = int(冠們[0]['位']) if len(冠們) == 1 else None
    頭 = 'A ' if 冠 is not None else 'The '
    前 = [(0, 冠), 'the '] if 冠 else ['The '] if 冠 == 0 else [(0, 桶起)]
    return 寫(句, [頭, (桶起, 桶迄), ' holds ', (數起, 單迄), '.'], [*前, (桶起, 桶迄), (單迄, len(句))])

def 拆(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    from 事實_進出 import 是容量
    from 拆兩句 import 寫
    from 基本.共用 import 表
    if not 句.isascii() or not 句.endswith('.'):
        return []
    if (半 := 另一半沒說多快(句)):
        起 = len(句) - len(半)
        return 寫(句, [(0, 句.rindex(' ', 0, 起 - 1))], [(起, len(句) - 1)])
    if (空 := _空桶(句)):
        return 空
    if (容 := _容桶(句)):
        return 容
    if ' at ' not in 句:
        return []
    行 = 基本.讀(句)
    if (兩條 := _兩條管子(句, 行)):
        return 兩條
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    數 = [n for n in 語.取欄(行, '數') if n['位']]
    動們 = sorted((d for d in 語.取欄(行, '動') if d['位']), key=lambda d: int(d['位']))
    率 = [(n, 詞[n['跟']], 詞[r['誰']]) for n in 數 if n['跟'] in 詞 and 是容量(詞[n['跟']]['原形']) for r in 語.取欄(行, '角') if r['號'] == n['跟'] and r['角色'] == '每' and (r['誰'] in 詞)]
    if not 率 or not 動們:
        return []
    同 = lambda 迄: ['The ', (句.index(' ') + 1, 迄)] if 句.split(' ')[0] in ('A', 'An') else [(0, 迄)]
    n, 量, 時 = min(率, key=lambda x: int(x[0]['位']))
    頭, 尾, 前 = (int(動們[0]['位']), int(時['位']) + len(時['原字']), int(n['位']) - 4)
    if not 頭 < 前 or (句[前:前 + 4] != ' at ' and 句[前 + 1:前 + 4] != 'at '):
        return []
    餘 = 句[尾:-1]
    鐘 = [m for m in 數 if ':' in m['原字'] or 詞.get(m['跟'], {}).get('原形', '').lower().replace('.', '') in {w.replace('.', '') for w in 表()['時刻的字']}]
    if len(鐘) == 2 and (從 := 句.find(' from ', 頭)) > 0 and all((從 < int(m['位']) < 前 for m in 鐘)) and (not 餘):
        return 寫(句, [(0, 從), (前, 尾)], [*做(句, 動們[0], 同), (從, 前)])
    if 餘.startswith(' from ') and ' to ' in 餘 and (len(鐘) == 2):
        return 寫(句, [(0, 尾)], [*做(句, 動們[0], 同), (尾, len(句) - 1)])
    字 = 餘.split()
    if len(字) < 4 or 字[0] not in 查.用處的字('接兩件事'):
        return []
    if {'流進去', '流出來'} & 查.字的用處(字[1]) and 字[2] == 'at' and 字[3].replace('.', '', 1).isdigit() and (len(字) in (4, 7)):
        起 = 尾 + 餘.index(字[1])
        return 寫(句, [(0, 尾)], [*同(頭 + len(動們[0]['原字']) + 1), (起, len(句) - 1), *([' ', (int(量['位']), 尾)] if len(字) == 4 else [])])
    if not _動詞(字[1]):
        return []
    at = 餘.find(' at ')
    後 = 餘[at + 4:].split() if at > 0 else []
    if not 後 or not 後[0].replace('.', '', 1).isdigit() or any((c.isdigit() for c in 餘[:at])):
        return []
    起, 迄 = (尾 + 餘.index(字[1]), len(句) - 1)
    鐘句 = []
    if len(鐘) == 2 and ' from ' in 餘 and (' to ' in 餘[餘.index(' from '):]):
        迄 = 尾 + 餘.index(' from ')
        鐘句 = [[*做(句, 動們[0], 同), (迄, len(句) - 1)]]
        後 = 後[:後.index('from')]
    單位 = [' ', (int(量['位']), 尾)] if len(後) == 1 else []
    return 寫(句, [(0, 尾)], [*同(頭), (起, 迄), *單位], *鐘句)

def 還有一條沒說多快(句們: list) -> str:
    if (半 := next((x for s in 句們 if (x := 另一半沒說多快(s))), '')):
        return 半
    身, 問 = (句們[:-1], 句們[-1] if 句們 else '')
    有率 = [s for s in 身 if 率們(s)]
    return next((s for s in 身 if 有率 and (not any((c.isdigit() for c in s))) and 另一半沒說多快(f"{有率[0].rstrip('. ')} while {s[0].lower()}{s[1:]}")), '') if 問 else ''

def 率們(句: str) -> bool:
    import 基本
    import 螺旋語 as 語
    from 事實_進出 import 是容量
    if not any((c.isdigit() for c in 句)):
        return False
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    return any((r['角色'] == '每' and r['號'] in 詞 and 是容量(詞[r['號']]['原形']) for r in 語.取欄(行, '角')))

def 另一半沒說多快(句: str) -> str:
    import 基本
    import 螺旋語 as 語
    from . import 動作
    if not 句.isascii() or not any((c.isdigit() for c in 句)):
        return ''
    for w in 查.用處的字('接兩件事'):
        前, 有, 後 = 句.rstrip(' .').partition(f' {w} ')
        if not 有 or any((c.isdigit() for c in 後)) or (not any((c.isdigit() for c in 前))):
            continue
        行 = 基本.讀(f'{後[0].upper()}{後[1:]}.')
        if any((re.fullmatch('\\d[\\d./]*', n['值']) and (not 查.數是(n, '一個')) for n in 語.取欄(行, '數'))):
            continue
        動 = [d for d in 語.取欄(行, '動') if d['位'] and d['情形'] == '發生']
        物 = {d['原形'] for d in 語.取欄(行, '詞')} & {d['原形'] for d in 語.取欄(基本.讀(前 + '.'), '詞')}
        if len(動) == 1 and 物 and (動作.看(動[0]['原形']).自己 or '流動' in 查.字的用處(動[0]['原形']) or {'抽走', '灌進去'} & 查.字的用處(動[0]['原形'])):
            return f'{後[0].upper()}{後[1:]}.'
    return ''

def _自己有主詞(句: str) -> bool:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    動 = {d['號']: d for d in 語.取欄(行, '動') if d['位']}
    return any((r['號'] in 動 and r['誰'] in 詞 and (r['角色'] == '主') and (int(詞[r['誰']]['位']) < int(動[r['號']]['位'])) for r in 語.取欄(行, '角')))

def _本來是空的(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    from 拆兩句 import 寫
    行 = 基本.讀(句) if len(句.split()) <= 8 else []
    動 = [d for d in 語.取欄(行, '動') if d['位']]
    if len(動) != 1:
        return []
    起, 用, 是 = (int(動[0]['位']), 查.字的用處(動[0]['原形']), 'was' if 動[0]['時態'] == '過去' else 'is')
    if '起頭' in 用 and any((m['號'] == 動[0]['號'] and '裡面沒東西' in 查.字的用處(m['修']) for m in 語.取欄(行, '修'))):
        return 寫(句, [(0, 起), 是, (起 + len(動[0]['原字']), len(句))])
    水 = {d['號'] for d in 語.取欄(行, '詞') if 'liquid' in d['屬於'].split()} & {d['號'] for d in 語.取欄(行, '提到') if d['怎麼'] == '沒有'}
    if 動[0]['原形'] in ('have', 'contain', 'hold') and any((r['號'] == 動[0]['號'] and r['角色'] == '受' and (r['誰'] in 水) for r in 語.取欄(行, '角'))):
        return 寫(句, [(0, 起), 是 + ' empty.'])
    return []

def 又拆(句: str) -> list:
    import 數詞
    from 拆兩句 import 寫
    字 = 句.split(' ', 2)
    if len(字) == 3 and 字[0] == 'A' and (字[1] in 數詞.第幾) and 率們(句):
        return 寫(句, ['The ', (2, len(句) - 1)])
    if (出 := (_本來是空的(句) or 拆(句))):
        return 出
    for w in 查.用處的字('接兩件事'):
        前, 有, 後 = 句.partition(f' {w} ')
        if 有 and 率們(前 + '.') and 率們((新 := f'{後[0].upper()}{後[1:]}')) and _自己有主詞(新):
            起 = len(句) - len(後)
            return 寫(句, [(0, len(前.rstrip(',')))], [後[0].upper(), (起 + 1, len(句) - 1)])
    return []
