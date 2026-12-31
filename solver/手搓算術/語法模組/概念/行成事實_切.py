# -*- coding: utf-8 -*-
from 基本.查 import 用處的字
from .每一個裡面 import 字表

def 切成幾段(寫, d) -> bool:
    料, 底, 物 = (寫.料, d['底號'].split('@')[0], d['物號'].split('@')[0])
    卡, 幾 = (料.詞.get(物, {}), 料.跟的數(底))
    中 = any((r['號'] == 物 and r['誰'] == 底 and ((r['角色'], r['寫的']) == ('帶', '變成幾份')) for r in 料.角))
    if d['怎麼'] != '分成' or 幾 is None or (卡.get('單複') != '單' and (not 中)) or (卡.get('型別') in ('一群人', '容器', '錢', '人', '時間')) or (卡.get('型別') == '不明' and 卡.get('原形') not in 用處的字('說形狀')) or (料.詞.get(底, {}).get('型別') in ('容器', '人', '一群人')):
        return False
    if (一 := 料.跟的數(物)) is not None and 一['值'] != '1':
        return False
    做 = [v for v in 料.動 if 物 in 料.誰(v, '受')]
    修 = [m for m in 料.修 if m['號'] == 底 and m['位']]
    if len(做) != 1 or (not 中 and (not {m['修'].lower() for m in 修} & 字表['一樣的'])) or 料.誰(底, '內') or 料.誰(底, '帶'):
        return False
    寫.筆.寫('切', 寫.物(物), 寫.筆.名(int(料.代[底]['位']), int(料.代[底]['位']) + len(料.代[底]['原字'])) if 底 in 料.代 else 寫.筆.名(min([料.起迄(底)[0], *(int(m['位']) for m in 修)]), 料.起迄(底)[1]), '等分', 寫.數(幾), 角色='切成幾份', 依=(寫.數(一),) if 中 and 一 is not None else ())
    if 一 is not None and (not 中):
        寫.用過.add(int(一['位']))
        寫.筆.用到('一個', int(一['位']), int(一['位']) + len(一['原字']))
    for x in 料.誰(做[0], '主'):
        if x in 料.詞:
            寫.筆.用到('誰切的', *料.起迄(x))
    v = 料.動[做[0]]
    寫.說過的動.add(做[0])
    寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字(('into',), '切成')
    return True

def 分成幾份(寫, 算數的) -> set:
    料 = 寫.料
    份們 = [r for r in 料.角 if r['寫的'] == '變成幾份' and (數 := 料.跟的數(r['誰'])) and 數['值'].isdigit() and (數['值'] != '1')]
    if len(份們) != 1 or len(料.動) != 1 or 料.桌.取('每份'):
        return set()
    (動號, 動), 份 = (next(iter(料.動.items())), 份們[0]['誰'])
    物們 = [x for x in 料.誰(動號, '受') if x != 份]
    if 動['情形'] not in (*算數的, '沒說') or 份們[0]['號'] not in (動號, *物們) or any(((n := 料.跟的數(x)) and n['值'] != '1' for x in 物們)) or {r['角色'] for r in 料.角 if r['號'] == 動號} - {'主', '受', '處'}:
        return set()
    卡 = 料.詞.get(份) or 料.代[份]
    寫.筆.寫('量', 寫.筆.空('人'), 寫.筆.名(int(卡['位']), int(卡['位']) + len(卡['原字'])), 寫.數(料.跟的數(份)), 角色='分成幾份', 依=tuple((寫.數(n) for x in 物們 if (n := 料.跟的數(x)))))
    for x in {*物們, *料.誰(動號, '主')} - {'空'}:
        if x in 料.詞:
            寫.筆.用到('分的是什麼', *料.起迄(x))
    寫.說過的動.add(動號)
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    return {動號, *物們}
