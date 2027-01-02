# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查
from 時間速度讀者 import 端 as 哪端
from .時刻和編號 import 字們

def _是鐘點(料, n) -> bool:
    跟 = {**料.詞, **料.字}.get(n['跟'], {}).get('原字', '').lower().replace('.', '')
    return ':' in n['原字'] or 跟 in ('am', 'pm', "o'clock")

def _午(寫, n):
    w = {**寫.料.詞, **寫.料.字}.get(n['跟'])
    return 寫.筆.名(int(w['位']), int(w['位']) + len(w['原字'])) if w and w['原字'].lower().replace('.', '') in ('am', 'pm') else '無'

def _哪個鐘(寫, 號, 動=None):
    料 = 寫.料
    if 號 in 料.代:
        return '外' if 料.代[號]['原字'].lower() == 'it' else None
    d = 料.詞.get(號)
    if d is None or d['單複'] not in ('單', '沒說') or (料.跟的數(號) is not None and 料.跟的數(號)['原字'].lower() not in ('a', 'an', 'one')):
        return None
    if d['原形'].lower() != 'time':
        return 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字'])) if d['型別'] in ('地方', '東西', '穿戴', '人', '不明', '組織') else None
    在 = [x for x in (*料.誰(號, '處'), *料.誰(號, '屬')) if x in 料.詞]
    if len(在) == 1:
        return 寫.筆.名(int(料.詞[在[0]]['位']), int(料.詞[在[0]]['位']) + len(料.詞[在[0]]['原字']))
    修 = [m for m in 料.修 if m['號'] == 號 and m['位']]
    if 在 or len(修) > 1:
        return None
    if 修 and 修[0]['修'].lower() not in 字們('對的時間'):
        原 = 料.句[int(修[0]['位']):int(修[0]['位']) + len(修[0]['修'])]
        return 寫.筆.名(int(修[0]['位']), int(修[0]['位']) + len(原)) if 原[:1].isupper() else None
    return '外'

def _隔(寫, 號) -> tuple:
    料 = 寫.料
    們 = [n for n in 料.數 if 料.詞.get(n['跟'], {}).get('型別') == '時間' and (not _是鐘點(料, n)) and (n['原字'].lower() not in ('a', 'an'))]
    if not 們:
        return ()
    if len(們) != 1:
        return None
    單 = 料.詞[們[0]['跟']]
    角 = [r for r in 料.角 if r['號'] == 號 and r['誰'] == 單['號']]
    後 = [w['原字'].lower() for w in sorted((*料.字.values(), *料.詞.values()), key=lambda w: int(w['位'] or 0)) if w['位'] and int(w['位']) > int(單['位'])]
    if any((r['依據'] == 'in' for r in 角)):
        return (們[0], 單, 1)
    if 後[:1] == ['ago'] or 後[:1] == ['earlier']:
        return (們[0], 單, -1)
    return (們[0], 單, 1) if 後[:1] == ['later'] or 'now' in 後[:2] else None

def 反過來(值):
    return f'-{值}' if isinstance(值, str) else 值._replace(值=f'-{值.值}')

def _寫差(寫, 甲, 端, 乙, n, 單, 向, 依=()) -> None:
    值 = 寫.數(n)
    if 向 < 0 and n['值'] == 'x':
        甲, 乙 = (乙, 甲)
    elif 向 < 0:
        值 = 反過來(值)
    寫.筆.寫('鐘差', 甲, 端, 乙, 寫.筆.名(int(單['位']), int(單['位']) + len(單['原字'])), 值, 角色='鐘差', 依=依)

def 讀(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if len(料.動) != 1:
        return False
    號, 動 = next(iter(料.動.items()))
    主 = 料.誰(號, '主')
    if len(主) != 1 or 動['情形'] in ('沒做', '不能'):
        return False
    做 = (_離那一點, _幾點了, _差多少, _兩個差, _多久以後)
    if not any((f(寫, 號, 動, 主[0], 誰或什麼) for f in 做)):
        return False
    寫.筆.用到('鐘面', 0, len(料.句))
    寫.用字(('than',), '跟誰比')
    寫.用字(('another',), '隨便一個')
    return True

def _離那一點(寫, 號, 動, 主, 誰或什麼) -> bool:
    import 載入
    料, 表 = (寫.料, 載入.表('時間速度讀者.json'))
    幾 = [n for n in 料.數 if n['值'] == 'x' and n['跟'] in 料.詞 and ('一段時間' in 查.字的用處(料.詞[n['跟']]['原形']))]
    那 = [(r['依據'].lower(), 料.詞[r['誰']]) for r in 料.角 if r['號'] == 號 and r['角色'] == '時' and (r['依據'].lower() in ('after', 'past', 'before')) and (r['誰'] in 料.詞)]
    端 = next((k for k, 們 in (('起', 表['開始']), ('止', [*表['結束'], *表['到了才是結束']])) if 動['原形'] in 們), '刻')
    if len(幾) != 1 or len(那) != 1 or 動['情形'] != '發生':
        return False
    (向, 點), 單 = (那[0], 料.詞[幾[0]['跟']])
    鐘 = [n for n in 料.數 if n['跟'] == 點['號']]
    if 點['原形'] in ('noon', 'midnight'):
        幾點, 午 = ('無', 寫.筆.名(int(點['位']), int(點['位']) + len(點['原字'])))
    elif len(鐘) == 1 and _是鐘點(料, 鐘[0]):
        幾點, 午 = (寫.數(鐘[0]), _午(寫, 鐘[0]))
    else:
        return False
    if len([n for n in 料.數 if n['原字'].lower() not in ('a', 'an')]) != 1 + len(鐘):
        return False
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    寫.筆.寫('鐘差', 誰或什麼(寫, 主), 端, '外', 名(單), 寫.數(幾[0]) if 向 != 'before' else 反過來(寫.數(幾[0])), 角色='鐘差·離那一點', 依=(名(動),))
    寫.筆.寫('事刻', '外', 動['原字'], '鐘', 幾點, 午, 角色='時刻', 依=(名(動), 名(點), *((午,) if 午 != '無' else ())))
    return True

def _幾點了(寫, 號, 動, 主, 誰或什麼) -> bool:
    料 = 寫.料
    鐘 = [n for n in 料.數 if _是鐘點(料, n)] or [n for n in 料.數 if n['值'] == 'x' and 動['原形'] == 'be' and (料.詞.get(主, {}).get('原形', '').lower() == 'time') and (料.詞.get(n['跟'], {}).get('型別') != '時間')]
    if any((m['號'] == 主 and {'全部', '合起來'} & {*查.字的用處(m['修'].lower())} for m in 料.修)):
        return False
    if len(鐘) != 1 or any((料.角 and r['角色'] in ('從', '到') for r in 料.角 if r['號'] == 號)):
        return False
    寫的 = [r['誰'] for r in 料.角 if r['號'] == 號 and r['角色'] in ('樣', '受')]
    if not (動['原形'] == 'be' or 動['原形'] in 字們('鐘面的動作')) or (鐘[0]['跟'] not in 寫的 and (not (動['原形'] != 'be' and (not 鐘[0]['跟'] or (not 寫的 and int(鐘[0]['位']) > int(動['位'])))))):
        return False
    誰 = _哪個鐘(寫, 主) if 動['原形'] == 'be' or 主 not in 料.代 else 誰或什麼(寫, 主)
    處 = [x for x in 料.誰(號, '處') if x in 料.詞 and x != 鐘[0]['跟']]
    if 誰 is None or (動['原形'] == 'be' and 誰 != '外' and (料.詞.get(主, {}).get('原形', '').lower() != 'time')) or len(處) > 1 or (處 and 誰 != '外'):
        return False
    if 處:
        誰 = _哪個鐘(寫, 處[0])
    隔 = _隔(寫, 號)
    別的 = [n for n in 料.數 if n is not 鐘[0] and n['原字'].lower() not in ('a', 'an') and (not (處 and n['跟'] == 處[0] and (n['原字'].lower() == 'one'))) and (not (隔 and n is 隔[0]))]
    if 誰 is None or 隔 is None or 別的:
        return False
    寫.用字(('one',), '隨便一個')
    寫.筆.寫('事刻', 誰, 動['原字'], '現' if 誰 == '外' else '鐘', 寫.數(鐘[0]), _午(寫, 鐘[0]), 角色='時刻', 依=(寫.筆.名(int(動['位']), int(動['位']) + len(動['原字'])),))
    if 隔:
        _寫差(寫, '外', '無', '外', *隔)
    return True

def _差多少(寫, 號, 動, 主, 誰或什麼) -> bool:
    料 = 寫.料
    量 = [r for r in 料.角 if r['號'] == 號 and r['角色'] == '量' and (料.詞.get(r['誰'], {}).get('型別') == '時間')]
    if 動['原形'] not in ('be', 'run') or not 量 or len({r['誰'] for r in 量}) != 1:
        return False
    單 = 料.詞[量[0]['誰']]
    n = 料.跟的數(單['號'])
    字 = [w for w in 料.字.values() if w['原字'].lower() in 字們('鐘面比較多') | 字們('鐘面比較少')] or [{'原字': r['依據'], '位': str(料.句.lower().find(r['依據'].lower()))} for r in 量 if r['依據'].lower() in 字們('鐘面比較少')]
    if n is None or len({w['原字'].lower() for w in 字}) != 1 or len([m for m in 料.數 if m['原字'].lower() not in ('a', 'an')]) != 1:
        return False
    向 = 1 if 字[0]['原字'].lower() in 字們('鐘面比較多') else -1
    後 = [w for w in 料.詞.values() if w['位'] and int(w['位']) > int(字[0]['位'])]
    乙號 = [w['號'] for w in 後 if w['原形'].lower() == 'time'] or [w['號'] for w in 後]
    型 = 料.詞.get(主, {}).get('型別')
    甲 = _哪個鐘(寫, 主)
    是時間 = 料.詞.get(主, {}).get('原形', '').lower() == 'time'
    if 甲 in (None, '外') or len(乙號) > 1:
        return False
    if not 乙號:
        if 是時間 or 型 not in ('東西', '穿戴') or 字[0]['原字'].lower() not in ('fast', 'slow', 'ahead', 'behind'):
            return False
        _寫差(寫, 甲, '無', '外', n, 單, 向)
        return True
    乙 = _哪個鐘(寫, 乙號[0])
    if 乙 is None or 動['原形'] != 'be' or (not 是時間 and 型 not in ('地方', '組織')) or (not 是時間 and 字[0]['原字'].lower() not in ('ahead', 'behind')):
        return False
    _寫差(寫, 甲, '無', 乙, n, 單, 向)
    return True

def _兩個差(寫, 號, 動, 主, 誰或什麼) -> bool:
    料 = 寫.料
    問 = [n for n in 料.數 if n['值'] == 'x']
    d = 料.詞.get(主, {})
    單 = 料.詞.get(問[0]['跟'], {}) if len(問) == 1 else {}
    差 = d.get('原形', '').lower() == 'difference' and any((m['號'] == 主 and m['修'].lower() == 'time' for m in 料.修))
    開 = d.get('單複') == '多' and any((w['原字'].lower() == 'apart' for w in 料.字.values()))
    if 動['原形'] != 'be' or 單.get('型別') != '時間' or (not (差 or 開)) or any((n['值'] not in ('x', '2') for n in 料.數)):
        return False
    for n in 料.數:
        if n['值'] == '2':
            寫.用過.add(int(n['位']))
    兩 = [寫.筆.名(int(n['位']), int(n['位']) + len(n['原字'])) for n in 料.數 if n['值'] == '2']
    名 = [寫.筆.名(int(d['位']), int(d['位']) + len(d['原字'])), *(寫.筆.名(int(m['位']), int(m['位']) + len(m['修'])) for m in 料.修 if m['號'] == 主 and m['位'])] if 開 else []
    寫.筆.寫('鐘差', '無', '無', '無', 寫.筆.名(int(單['位']), int(單['位']) + len(單['原字'])), 寫.數(問[0]), 角色='鐘差·兩個' if 開 else '鐘差', 依=(*兩, *名))
    return True

def _多久以後(寫, 號, 動, 主, 誰或什麼) -> bool:
    料 = 寫.料
    端 = 哪端(動['原形'])
    隔 = _隔(寫, 號)
    if {'later', 'earlier'} & {*料.句.lower().rstrip('.').split()}:
        return False
    if 端 == '無' or not 隔 or 隔[0]['值'] == 'x' or (len([n for n in 料.數 if n['原字'].lower() not in ('a', 'an')]) != 1) or (隔[1]['原形'] == 'year'):
        return False
    if 料.誰(號, '受') or [x for x in 料.誰(號, '主') if 料.跟的數(x) is not None and 料.跟的數(x)['原字'].lower() not in ('a', 'an', 'one')] or 主 not in {**料.詞, **料.代}:
        return False
    _寫差(寫, 誰或什麼(寫, 主), 端, '外', *隔, 依=(寫.筆.名(int(動['位']), int(動['位']) + len(動['原字'])),))
    return True
