# -*- coding: utf-8 -*-
from __future__ import annotations
import 詞形
from 基本.查 import 數是, 用處的字
from 時間速度讀者 import 端 as 哪端

def _哪件(料, 號) -> tuple:
    if 號 not in 料.詞:
        return None
    原, 內 = (料.詞[號]['原形'].lower(), 料.誰(號, '內'))
    端 = 哪端(詞形.動詞原形(原) or 原)
    if 端 != '無' and len(內) == 1 and (內[0] in 料.詞 or 內[0] in 料.動):
        return (端, 內[0])
    if 端 != '無' and (not 內):
        尾 = 料.起迄(號)[1]
        後 = 料.句[尾:]
        if 後.lower().startswith(' of '):
            起位 = 尾 + 4 + (4 if 後[4:].lower().startswith('the ') else 0)
            if (動 := next((h for h, d in 料.動.items() if int(d['位']) == 起位), None)):
                return (端, 動)
    return ('無', 號) if not 內 else None

def _主是時間(料, 號, 單) -> bool:
    if (料.誰(號, '主') == [單] or (not 料.誰(號, '主') and 料.誰(號, '久') == [單])) and (not 料.誰(號, '受')):
        return True
    from 基本 import 語
    return not 料.誰(號, '主') and (not 料.誰(號, '受')) and any((d['號'] == 號 and d['誰'] == 單 and (d['關係'] == '形容') for d in 語.取欄(料.行, '連')))

def _件名(寫, 料, h):
    if h in 料.詞:
        from 概念.一趟 import 是停
        if 是停(料.詞[h]['原形'].lower(), 'n'):
            return 寫.筆.名(*料.起迄(h))
        return 寫.物(h)
    return 寫.筆.名(int(料.動[h]['位']), int(料.動[h]['位']) + len(料.動[h]['原字']))

def 問隔多久(寫) -> bool:
    料 = 寫.料
    問 = [n for n in 料.數 if n['值'] == 'x']
    if len(問) != 1 or 料.詞.get(問[0]['跟'], {}).get('型別') != '時間' or any((n['值'] not in ('x', '1') for n in 料.數)):
        return False
    單 = 問[0]['跟']
    主們 = [h for h in 料.動 if _主是時間(料, h, 單) and 料.誰(h, '從')]
    if len(主們) == 1 and len((從們 := 料.誰(主們[0], '從'))) == 1:
        主號 = 主們[0]
        甲件 = _哪件(料, 從們[0])
        到們 = 料.誰(主號, '到') or (料.誰(甲件[1], '到') if 甲件 else [])
        乙件 = _哪件(料, 到們[0]) if len(到們) == 1 else None
        if 甲件 and 乙件 and ({*料.動} <= {主號, 甲件[1], 乙件[1]}):
            寫.筆.寫('刻差', 甲件[0], _件名(寫, 料, 甲件[1]), 乙件[0], _件名(寫, 料, 乙件[1]), 寫.筆.名(*料.起迄(單)), 寫.數(問[0]), 角色='隔多久')
            寫.筆.用到('隔多久', 0, len(料.句))
            return True
    if len(料.動) == 2:
        雙 = list(料.動.items())
        甲動 = next(((h, d) for h, d in 雙 if 哪端(d['原形']) == '起' and len(料.誰(h, '到')) == 1 and (not 料.誰(h, '受'))), None)
        if not 甲動:
            return False
        主號 = next((h for h, _ in 雙 if h != 甲動[0]))
        if not _主是時間(料, 主號, 單) or not (乙件 := _哪件(料, 料.誰(甲動[0], '到')[0])):
            return False
        甲位 = int(甲動[1]['位'])
        寫.筆.寫('刻差', '起', 寫.筆.名(甲位, 甲位 + len(甲動[1]['原字'])), 乙件[0], _件名(寫, 料, 乙件[1]), 寫.筆.名(*料.起迄(單)), 寫.數(問[0]), 角色='隔多久')
        寫.筆.用到('隔多久', 0, len(料.句))
        return True
    if len(料.動) != 1:
        return False
    號, 動 = next(iter(料.動.items()))
    if 料.誰(號, '受') == [單] and len((主 := 料.誰(號, '主'))) == 1 and (哪端(動['原形']) != '無') and (len((時 := [r for r in 料.角 if r['號'] == 號 and r['角色'] == '時'])) == 1) and (時[0]['誰'] in 料.詞) and (料.詞[時[0]['誰']]['型別'] != '時間'):
        件們 = [(哪端(動['原形']), x) for x in (時[0]['誰'], 主[0]) if x in 料.詞]
        if 時[0]['依據'].lower() in 用處的字('往前'):
            件們.reverse()
        elif 時[0]['依據'].lower() not in 用處的字('往後'):
            return False
    else:
        return False
    if len(件們) != 2 or None in 件們:
        return False
    (甲端, 甲), (乙端, 乙) = 件們
    寫.筆.寫('刻差', 甲端, 寫.物(甲), 乙端, 寫.物(乙), 寫.筆.名(*料.起迄(單)), 寫.數(問[0]), 角色='隔多久')
    寫.筆.用到('隔多久', 0, len(料.句))
    return True

def 問多久以前(寫, 誰或什麼) -> bool:
    料 = 寫.料
    過們, 問 = (料.桌.取('過'), [n for n in 料.數 if n['值'] == 'x'])
    if len(過們) != 1 or len(料.動) != 1 or len(問) != 1 or (問[0]['跟'] not in 料.詞) or any((n['值'] != 'x' and (not 數是(n, '一個')) for n in 料.數)):
        return False
    from 事實_做量 import 換成
    d, (號, 動), 單 = (過們[0], next(iter(料.動.items())), 問[0]['跟'])
    主 = 料.誰(號, '主')
    if d['從哪'] != '現在' or d['方向'] != '往前' or (換成(d['單位']) or ('', 0))[0] != '時' or (換成(d['單位'])[1] >= 1440) or (料.詞[單]['原形'] != d['單位']) or (len(主) != 1) or (主[0] not in {**料.詞, **料.代}):
        return False
    寫.筆.寫('刻差', '無', 誰或什麼(寫, 主[0]), '現', '外', 寫.筆.名(*料.起迄(單)), 寫.數(問[0]), 角色='多久以前', 依=(寫.筆.名(int(動['位']), int(動['位']) + len(動['原字'])),))
    寫.筆.用到('隔多久', 0, len(料.句))
    return True

def 一段有幾天(寫) -> bool:
    from 事實_做量 import 換成
    料 = 寫.料
    數們 = [n for n in 料.數 if n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an', 'one')]
    if len(料.動) != 1 or len(數們) != 1 or any((n['跟'] not in 料.詞 or n['值'] in ('every', 'each') for n in 料.數)):
        return False
    (號, 動), 短 = (next(iter(料.動.items())), 數們[0]['跟'])
    長們 = [r['誰'] for r in 料.角 if r['號'] == 號 and r['角色'] in ('主', '時', '處') and (r['誰'] in 料.詞)]
    if 動['原形'] not in ('have', 'be') or 料.誰(號, '受') != [短] or len(長們) != 1 or (len(料.詞) != 2):
        return False
    長 = 料.詞[長們[0]]
    甲, 乙 = (換成(長['原形']), 換成(料.詞[短]['原形']))
    if not 甲 or not 乙 or 甲[0] != '時' or (乙[0] != '時') or (甲[1] <= 乙[1]):
        return False
    寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(長['號']), 寫.物(短), 寫.數(數們[0]), 角色='每一個')
    寫.筆.用到('一段有幾天', 0, len(料.句))
    寫.用字(('all',), '隨便一個')
    return True

def 蓋好幾年(寫, 誰或什麼) -> bool:
    料 = 寫.料
    過們 = [d for d in 料.桌.取('過') if d['從哪'] == '現在' and d['方向'] == '往前' and (d['單位'] == 'year')]
    if len(過們) != 1 or len(料.動) != 1 or 過們[0]['動'] not in 料.動:
        return False
    號 = 過們[0]['動']
    數們 = [n for n in 料.數 if n['原字'].lower() not in ('a', 'an', 'one')]
    受, 主 = (料.誰(號, '受'), 料.誰(號, '主'))
    是它 = lambda 號: 號 in 料.代 and 料.代[號]['原字'].lower() == 'it'
    什麼 = 受 if (主 == ['空'] or (主[:1] != ['空'] and 料.類.get(號) == '做出')) and 料.類.get(號) == '做出' else 主 if not 受 and 哪端(料.動[號]['原形']) == '起' else []
    if len(什麼) != 1 or (not 是它(什麼[0]) and (什麼[0] not in 料.詞 or 料.詞[什麼[0]]['型別'] == '人' or 料.詞[什麼[0]]['單複'] not in ('單', '沒說'))) or len(數們) != 1 or (數們[0]['跟'] not in 料.詞) or (料.詞[數們[0]['跟']]['原形'] != 'year'):
        return False
    寫.筆.寫('出生', 誰或什麼(寫, 什麼[0]), '往前', 寫.數(數們[0]), 角色='歲數', 依=(寫.筆.名(int(料.動[號]['位']), int(料.動[號]['位']) + len(料.動[號]['原字'])),))
    寫.筆.用到('蓋好多久', 0, len(料.句))
    return True

def 第幾週年(寫, 誰或什麼) -> bool:
    料 = 寫.料
    滿們 = [d for d in 料.詞.values() if d['原形'] in ('anniversary', 'birthday')]
    if len(滿們) != 1 or len(料.動) != 1:
        return False
    滿, 號 = (滿們[0]['號'], next(iter(料.動)))
    第 = [n for n in 料.數 if n['跟'] == 滿 and n['怎麼跟'] == '第幾']
    誰的 = 料.誰(滿, '屬')
    年們 = [n for n in 料.數 if n['跟'] in 料.詞 and 料.詞[n['跟']]['原形'] == 'year']
    那時 = [n for n in 年們 if any((r['誰'] == n['跟'] and (r['角色'] == '時' and r['依據'] in ('after', 'in')) for r in 料.角))]
    差們 = [n for n in 年們 if n not in 那時 and any((r['誰'] == n['跟'] and r['角色'] == '量' and (r['依據'] in ('before', 'after')) for r in 料.角))]
    非冠 = [n for n in 料.數 if n['原字'].lower() not in ('a', 'an')]
    if len(第) == 1 and (not 年們) and (len(非冠) == 1) and (料.動[號]['原形'] in ('celebrate', 'mark')):
        主們 = 料.誰(號, '主')
        if len(主們) == 1:
            寫.筆.寫('歲數', 誰或什麼(寫, 主們[0]), 寫.數(第[0]), '現在', '無', 角色='歲數')
            寫.筆.用到('第幾週年', 0, len(料.句))
            寫.用字(('its', 'his', 'her', 'their'), '哪一刻')
            寫.說過的動.add(號)
            return True
    if len(第) != 1 or len(誰的) != 1 or len(那時) != 1 or (len(那時) + len(差們) != len(年們)) or (len(差們) > 1) or (len(年們) + 1 != len(料.數)):
        return False
    前後 = '無' if not 差們 else '前' if any((r['誰'] == 差們[0]['跟'] and r['依據'] == 'before' for r in 料.角)) else '後'
    代 = 料.代.get(誰的[0])
    主 = 寫.筆.空('誰或什麼', int(代['位']), 代['原字']) if 代 and 代['原字'].lower() == 'its' else 誰或什麼(寫, 誰的[0])
    寫.筆.寫('週年', 主, 寫.數(第[0]), 前後, 寫.數(差們[0]) if 差們 else '無', '往後', 寫.數(那時[0]), 角色='歲數')
    寫.筆.用到('第幾週年', 0, len(料.句))
    寫.用字(('after', 'before', 'it', 'its', 'his', 'her', 'their'), '哪一刻')
    寫.說過的動.add(號)
    return True

def 活了幾年(寫, 誰或什麼) -> bool:
    料 = 寫.料
    活們 = [d for d in 料.動.values() if d['原形'] in ('exist', 'live')]
    慶們 = [d for d in 料.動.values() if d['原形'] in ('celebrate', 'mark')]
    if not 活們 and (not 慶們):
        return False
    if len(活們) > 1 or len(慶們) > 1 or len(活們) + len(慶們) != len(料.動):
        return False
    用數 = set()
    主 = None
    寫過 = False
    if 活們:
        動 = 活們[0]
        主們 = 料.誰(動['號'], '主')
        年 = [n for n in 料.數 if n['跟'] in 料.詞 and 料.詞[n['跟']]['原形'] == 'year' and any((r['號'] == 動['號'] and r['誰'] == n['跟'] and (r['依據'] == 'for') for r in 料.角))]
        if len(主們) != 1 or len(年) != 1:
            return False
        主 = 誰或什麼(寫, 主們[0])
        寫.筆.寫('歲數', 主, 寫.數(年[0]), '現在', '無', 角色='歲數')
        寫.說過的動.add(動['號'])
        用數.add(年[0]['位'])
        寫過 = True
    if 慶們:
        動 = 慶們[0]
        主們 = 料.誰(動['號'], '主')
        受們 = [x for x in 料.誰(動['號'], '受') if x in 料.詞 and 料.詞[x]['原形'] in ('anniversary', 'birthday')]
        數們 = [n for n in 料.數 if n['跟'] in 受們 and n['怎麼跟'] != '第幾']
        有more = any((m['對誰'] in 受們 and m['修'].lower() == 'more' for m in 料.桌.取('修'))) or ' more ' in 料.句.lower()
        if len(受們) != 1 or len(數們) != 1 or (not 有more):
            return False
        慶主 = 主 if 主 is not None else 誰或什麼(寫, 主們[0]) if len(主們) == 1 else None
        if 慶主 is None:
            return False
        寫.筆.寫('週年', 慶主, '再過', '無', '無', '往後', 寫.數(數們[0]), 角色='歲數')
        寫.說過的動.add(動['號'])
        用數.add(數們[0]['位'])
        寫過 = True
    非冠 = [n for n in 料.數 if n['原字'].lower() not in ('a', 'an')]
    if not 寫過 or len(用數) != len(非冠):
        return False
    寫.筆.用到('活了幾年', 0, len(料.句))
    寫.用字(('for', 'more', 'and'), '歲數')
    return True
